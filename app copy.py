"""
University of Vienna - Admission Assessment Tool
A browser-based prototype for evaluating master program applications

Requirements:
    pip install streamlit openai python-dotenv

Usage:
    streamlit run app.py
"""

import streamlit as st
import os
from openai import OpenAI
from prompts import EMAIL_SUMMARIZER_PROMPT, ASSESSMENT_CHECKER_PROMPT, UPDATE_SUGGESTION_PROMPT

# Page configuration
st.set_page_config(
    page_title="UniVie Admission Assessment Tool",
    page_icon="🎓",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        color: #003366;
        text-align: center;
        margin-bottom: 1rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        margin: 1rem 0;
    }
    .accepted {
        background-color: #d4edda;
        border-left: 4px solid #28a745;
    }
    .conditional {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
    }
    .rejected {
        background-color: #f8d7da;
        border-left: 4px solid #dc3545;
    }
    .manual-review {
        background-color: #cce5ff;
        border-left: 4px solid #007bff;
    }
</style>
""", unsafe_allow_html=True)


def load_assessment_results(filepath: str) -> str:
    """Load the admission assessment results from markdown file."""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        st.error(f"Assessment results file not found: {filepath}")
        return ""


def call_openai_api(client: OpenAI, system_prompt: str, user_content: str, model: str = "gpt-4o") -> str:
    """Make an API call to OpenAI."""
    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.3,  # Lower temperature for more consistent results
            max_tokens=1500
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        return None


def determine_result_class(assessment_text: str) -> str:
    """Determine the CSS class based on the recommendation."""
    text_lower = assessment_text.lower()
    if "likely accepted" in text_lower:
        return "accepted"
    elif "likely conditional" in text_lower:
        return "conditional"
    elif "likely rejected" in text_lower:
        return "rejected"
    else:
        return "manual-review"


def main():
    # Header
    st.markdown('<h1 class="main-header">🎓 University of Vienna</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Master Program Admission Assessment Tool</p>', unsafe_allow_html=True)
    
    # Sidebar for API configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Key input
        api_key = st.text_input(
            "OpenAI API Key",
            type="password",
            help="Enter your OpenAI API key. It will not be stored.",
            placeholder="sk-..."
        )
        
        # Model selection
        model = st.selectbox(
            "Model",
            options=["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
            index=0,
            help="Select the OpenAI model to use"
        )
        
        # Assessment results file path
        results_file = st.text_input(
            "Assessment Results File",
            value="admission_assessment_results.md",
            help="Path to the markdown file containing past assessment results"
        )
        
        st.divider()
        
        st.header("📊 About")
        st.markdown("""
        This tool helps evaluate admission applications for the 
        **MA Sociology** program at University of Vienna.
        
        **Process:**
        1. Paste applicant email
        2. AI summarizes key information
        3. Checks against past decisions
        4. Provides recommendation
        5. Suggests database updates
        """)
    
    # Main content area
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.header("📧 Applicant Email")
        
        # Email input
        email_text = st.text_area(
            "Paste the applicant's email below:",
            height=400,
            placeholder="""Dear Admissions Committee,

My name is [Name] and I am writing to apply for the Master's program in Sociology at the University of Vienna...

[Paste the full email here]

Best regards,
[Name]"""
        )
        
        # Process button
        process_button = st.button(
            "🔍 Assess Application",
            type="primary",
            use_container_width=True,
            disabled=not (api_key and email_text.strip())
        )
        
        if not api_key:
            st.warning("⚠️ Please enter your OpenAI API key in the sidebar.")
        
        if not email_text.strip():
            st.info("📝 Paste an applicant email to begin assessment.")
    
    with col2:
        st.header("📋 Assessment Results")
        
        if process_button and api_key and email_text.strip():
            # Initialize OpenAI client
            client = OpenAI(api_key=api_key)
            
            # Load assessment results
            assessment_data = load_assessment_results(results_file)
            
            if not assessment_data:
                st.error("Could not load assessment results. Please check the file path.")
                return
            
            # Step 1: Summarize the email
            with st.spinner("Step 1/3: Summarizing applicant email..."):
                summary = call_openai_api(
                    client,
                    EMAIL_SUMMARIZER_PROMPT,
                    f"Please summarize this applicant email:\n\n{email_text}"
                )
            
            if summary:
                with st.expander("📝 Email Summary", expanded=True):
                    st.markdown(summary)
                
                # Step 2: Assessment check
                with st.spinner("Step 2/3: Checking against past assessments..."):
                    assessment_input = f"""
## APPLICANT SUMMARY:
{summary}

## ADMISSION ASSESSMENT RESULTS DATABASE:
{assessment_data}
"""
                    assessment = call_openai_api(
                        client,
                        ASSESSMENT_CHECKER_PROMPT,
                        assessment_input
                    )
                
                if assessment:
                    result_class = determine_result_class(assessment)
                    
                    with st.expander("🎯 Assessment Decision", expanded=True):
                        st.markdown(f'<div class="result-box {result_class}">', unsafe_allow_html=True)
                        st.markdown(assessment)
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Step 3: Database update suggestion
                    with st.spinner("Step 3/3: Generating database update suggestion..."):
                        update_input = f"""
## APPLICANT SUMMARY:
{summary}

## ASSESSMENT DECISION:
{assessment}

## CURRENT DATABASE:
{assessment_data}
"""
                        update_suggestion = call_openai_api(
                            client,
                            UPDATE_SUGGESTION_PROMPT,
                            update_input
                        )
                    
                    if update_suggestion:
                        with st.expander("📊 Database Update Suggestion", expanded=True):
                            st.markdown(update_suggestion)
                        
                        # Success message
                        st.success("✅ Assessment complete!")
                        
                        # Download results button
                        full_report = f"""# Admission Assessment Report
                        
## Email Summary
{summary}

## Assessment Decision
{assessment}

## Database Update Suggestion
{update_suggestion}

---
Generated by University of Vienna Admission Assessment Tool
"""
                        st.download_button(
                            "📥 Download Full Report",
                            data=full_report,
                            file_name="admission_assessment_report.md",
                            mime="text/markdown",
                            use_container_width=True
                        )
        else:
            # Show placeholder when no assessment has been run
            st.markdown("""
            <div class="result-box">
            <h4>How to use this tool:</h4>
            <ol>
                <li>Enter your OpenAI API key in the sidebar</li>
                <li>Paste the applicant's email in the text area</li>
                <li>Click "Assess Application"</li>
                <li>Review the AI-generated assessment</li>
            </ol>
            </div>
            """, unsafe_allow_html=True)
    
    # Footer
    st.divider()
    st.markdown("""
    <div style="text-align: center; color: #888; font-size: 0.8rem;">
        University of Vienna - Department of Sociology | Admission Assessment Tool (Prototype)<br>
        ⚠️ This tool provides preliminary assessments only. Final decisions require human review.
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()