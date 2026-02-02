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
import re
from openai import OpenAI
from prompts import (
    ANONYMIZATION_PROMPT,
    EMAIL_SUMMARIZER_PROMPT, 
    ASSESSMENT_CHECKER_PROMPT, 
    UPDATE_SUGGESTION_PROMPT
)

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


def call_local_llm(endpoint: str, prompt: str, user_content: str, model: str = "local-model") -> str:
    """Make an API call to local LLM (LM Studio or Ollama)."""
    try:
        # Both LM Studio and Ollama use OpenAI-compatible API
        client = OpenAI(
            base_url=endpoint,
            api_key="not-needed"  # Local LLMs don't require API key
        )
        
        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": prompt},
                {"role": "user", "content": user_content}
            ],
            temperature=0.1,  # Very low temperature for consistent anonymization
            max_tokens=3000
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Local LLM Error: {str(e)}")
        return None


def parse_anonymization_response(response: str) -> tuple:
    """Parse the anonymization response into anonymized text and mapping."""
    if "---MAPPING---" in response:
        parts = response.split("---MAPPING---")
        anonymized_email = parts[0].strip()
        mapping_text = parts[1].strip() if len(parts) > 1 else ""
        
        # Parse the mapping
        mapping = {}
        for line in mapping_text.split('\n'):
            line = line.strip()
            if line and ':' in line:
                # Handle format like "[NAME_1]: John Smith"
                match = re.match(r'\[([^\]]+)\]:\s*(.+)', line)
                if match:
                    placeholder = f"[{match.group(1)}]"
                    original = match.group(2).strip()
                    mapping[placeholder] = original
        
        return anonymized_email, mapping
    else:
        # If no mapping delimiter found, return original with empty mapping
        return response.strip(), {}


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
        
        st.subheader("🔒 Privacy Layer (Local LLM)")
        
        use_local_anonymization = st.toggle(
            "Enable Local Anonymization",
            value=True,
            help="Use a local LLM to remove personal data before sending to OpenAI"
        )
        
        if use_local_anonymization:
            local_llm_provider = st.selectbox(
                "Local LLM Provider",
                options=["LM Studio", "Ollama", "Custom"],
                index=0
            )
            
            if local_llm_provider == "LM Studio":
                local_endpoint = st.text_input(
                    "LM Studio Endpoint",
                    value="http://127.0.0.1:1234/v1",
                    help="Default LM Studio endpoint"
                )
                local_model = st.text_input(
                    "Model Name",
                    value="local-model",
                    help="LM Studio uses 'local-model' or the loaded model name"
                )
            elif local_llm_provider == "Ollama":
                local_endpoint = st.text_input(
                    "Ollama Endpoint",
                    value="http://127.0.0.1:11434/v1",
                    help="Default Ollama endpoint (with /v1 for OpenAI compatibility)"
                )
                local_model = st.text_input(
                    "Model Name",
                    value="llama3.2",
                    help="e.g., llama3.2, mistral, gemma2"
                )
            else:
                local_endpoint = st.text_input(
                    "Custom Endpoint",
                    value="http://127.0.0.1:8000/v1",
                    help="OpenAI-compatible API endpoint"
                )
                local_model = st.text_input(
                    "Model Name",
                    value="model",
                    help="Model identifier"
                )
            
            st.caption("✅ Personal data stays on your machine")
        else:
            local_endpoint = None
            local_model = None
            st.caption("⚠️ Full email will be sent to OpenAI")
        
        st.divider()
        
        st.subheader("☁️ OpenAI API")
        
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
        
        st.divider()
        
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
        1. 🔒 Local LLM anonymizes email
        2. ☁️ OpenAI summarizes (anonymized)
        3. 📋 Checks against past decisions
        4. ✅ Provides recommendation
        5. 📊 Suggests database updates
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
            
            # Track what we'll send to OpenAI
            email_for_processing = email_text
            anonymization_mapping = {}
            
            # Step 0: Anonymization with local LLM (if enabled)
            if use_local_anonymization and local_endpoint:
                with st.spinner("Step 0/4: Anonymizing with local LLM..."):
                    anonymization_response = call_local_llm(
                        local_endpoint,
                        ANONYMIZATION_PROMPT,
                        email_text,
                        model=local_model
                    )
                
                if anonymization_response:
                    email_for_processing, anonymization_mapping = parse_anonymization_response(
                        anonymization_response
                    )
                    
                    with st.expander("🔒 Anonymization Result", expanded=False):
                        st.markdown("**Anonymized Email (sent to OpenAI):**")
                        st.text_area(
                            "Anonymized content",
                            value=email_for_processing,
                            height=200,
                            disabled=True,
                            label_visibility="collapsed"
                        )
                        
                        if anonymization_mapping:
                            st.markdown("**Mapping (stored locally only):**")
                            mapping_display = "\n".join(
                                f"{k} → {v}" for k, v in anonymization_mapping.items()
                            )
                            st.code(mapping_display, language=None)
                        
                        st.success("✅ Personal data removed before sending to OpenAI")
                else:
                    st.warning("⚠️ Local anonymization failed. Proceeding with original email.")
            
            # Step 1: Summarize the email
            step_prefix = "Step 2/4" if use_local_anonymization else "Step 1/3"
            with st.spinner(f"{step_prefix}: Summarizing applicant email..."):
                summary = call_openai_api(
                    client,
                    EMAIL_SUMMARIZER_PROMPT,
                    f"Please summarize this applicant email:\n\n{email_for_processing}",
                    model=model
                )
            
            if summary:
                with st.expander("📝 Email Summary", expanded=True):
                    st.markdown(summary)
                
                # Step 2: Assessment check
                step_prefix = "Step 3/4" if use_local_anonymization else "Step 2/3"
                with st.spinner(f"{step_prefix}: Checking against past assessments..."):
                    assessment_input = f"""
## APPLICANT SUMMARY:
{summary}

## ADMISSION ASSESSMENT RESULTS DATABASE:
{assessment_data}
"""
                    assessment = call_openai_api(
                        client,
                        ASSESSMENT_CHECKER_PROMPT,
                        assessment_input,
                        model=model
                    )
                
                if assessment:
                    result_class = determine_result_class(assessment)
                    
                    with st.expander("🎯 Assessment Decision", expanded=True):
                        st.markdown(f'<div class="result-box {result_class}">', unsafe_allow_html=True)
                        st.markdown(assessment)
                        st.markdown('</div>', unsafe_allow_html=True)
                    
                    # Step 3: Database update suggestion
                    step_prefix = "Step 4/4" if use_local_anonymization else "Step 3/3"
                    with st.spinner(f"{step_prefix}: Generating database update suggestion..."):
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
                            update_input,
                            model=model
                        )
                    
                    if update_suggestion:
                        with st.expander("📊 Database Update Suggestion", expanded=True):
                            st.markdown(update_suggestion)
                        
                        # Success message
                        st.success("✅ Assessment complete!")
                        
                        # Build report content
                        report_parts = ["# Admission Assessment Report\n"]
                        
                        if use_local_anonymization and anonymization_mapping:
                            report_parts.append("## Privacy Note")
                            report_parts.append("This assessment was performed on anonymized data.")
                            report_parts.append("Personal identifiers were processed locally and not sent to external APIs.\n")
                        
                        report_parts.append("## Email Summary")
                        report_parts.append(summary)
                        report_parts.append("\n## Assessment Decision")
                        report_parts.append(assessment)
                        report_parts.append("\n## Database Update Suggestion")
                        report_parts.append(update_suggestion)
                        report_parts.append("\n---")
                        report_parts.append("Generated by University of Vienna Admission Assessment Tool")
                        
                        full_report = "\n".join(report_parts)
                        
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
                <li>Configure local LLM for anonymization (recommended)</li>
                <li>Enter your OpenAI API key in the sidebar</li>
                <li>Paste the applicant's email in the text area</li>
                <li>Click "Assess Application"</li>
                <li>Review the AI-generated assessment</li>
            </ol>
            <p><strong>Privacy:</strong> With local anonymization enabled, personal data (names, emails, phone numbers) 
            is replaced with placeholders before being sent to OpenAI.</p>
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