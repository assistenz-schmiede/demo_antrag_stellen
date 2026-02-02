# University of Vienna - Admission Assessment Tool

A browser-based Python prototype for evaluating master program admission applications using OpenAI's API.

## Features

- **Email Summarization**: Extracts key information from applicant emails (removing personal identifiers)
- **Historical Comparison**: Checks against past admission decisions from similar universities/degrees
- **Automated Assessment**: Provides preliminary recommendation (Accepted/Conditional/Rejected)
- **Database Update Suggestions**: Recommends how to update assessment records

## Installation

1. Clone or download this folder
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   streamlit run app.py
   ```

4. Open your browser to `http://localhost:8501`

## Usage

1. Enter your OpenAI API key in the sidebar
2. Paste an applicant's email into the text area
3. Click "Assess Application"
4. Review the three-part assessment:
   - Email Summary
   - Assessment Decision
   - Database Update Suggestion

## File Structure

```
admission_tool/
├── app.py                          # Main Streamlit application
├── prompts.py                      # AI prompts configuration
├── admission_assessment_results.md # Historical assessment database
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

## Sample Test Emails

### Sample 1: Strong Candidate (Expected: Accepted)
```
Dear Admissions Committee,

My name is Anna Schmidt and I am writing to express my interest in the Master of Arts in 
Sociology program at the University of Vienna, starting in the Winter Semester 2025/26.

I recently completed my Bachelor of Arts in Sociology at Ludwig-Maximilians-Universität 
München with a final grade of 1.3 (German scale). My program comprised 240 ECTS credits 
and included extensive coursework in both quantitative and qualitative research methods, 
classical sociological theory (Marx, Weber, Durkheim), and contemporary theory (Bourdieu, 
Giddens, Habermas).

During my studies, I completed a research internship at the Max Planck Institute for the 
Study of Societies and co-authored a paper on social inequality in urban settings. My 
bachelor thesis examined the relationship between social capital and educational mobility 
using multivariate regression analysis.

I am fluent in German (native), English (C1), and French (B2). I have advanced skills in 
SPSS, R, and Atlas.ti.

Could you please confirm my eligibility for the program and inform me about any 
additional documents required?

Best regards,
Anna Schmidt
anna.schmidt@email.com
+49 123 456789
```

### Sample 2: Conditional Candidate (Expected: Conditional)
```
Dear Sir/Madam,

I am writing to apply for the MA Sociology at your university for Fall 2025.

I have completed my BA in Political Science and Sociology (Double Major) from the 
National University of Singapore with 160 credit units (approximately 240 ECTS equivalent). 
My GPA was 3.8/4.0.

My coursework included Introduction to Sociology, Social Theory, Research Methods, and 
Political Analysis. I took one statistics course covering basic regression analysis. 
My thesis explored voting behavior in Southeast Asian democracies.

I have worked as a research assistant for 6 months and have intermediate proficiency in 
SPSS. I speak English fluently and have basic German (A2 level).

Would my background qualify me for direct admission, or would I need to complete 
additional courses?

Thank you for your time.

Best,
Wei Chen
```

### Sample 3: Likely Rejection (Expected: Rejected)
```
Hello,

I want to apply for the Sociology Master at University of Vienna.

I finished my Bachelor in Sociology from Cairo University in Egypt last year with 
150 ECTS. My grades were very good. I studied sociology theory and some statistics.

I work now as social worker and have 2 years experience. I want to start studying 
in March 2025.

Please tell me what documents I need and if I can be accepted.

Thank you,
Ahmed
```

### Sample 4: New University (Expected: Needs Manual Review)
```
Dear Admissions Team,

I am interested in applying for the Master's program in Sociology at the University 
of Vienna for the 2025-2026 academic year.

I hold a Bachelor of Social Sciences from the University of Cape Town, South Africa, 
with a major in Sociology (210 ECTS equivalent). I graduated with First Class Honours 
and a GPA equivalent to 1.5 on the German scale.

My studies included:
- Classical Sociological Theory (12 ECTS)
- Contemporary Social Theory (12 ECTS)
- Quantitative Research Methods I & II (18 ECTS)
- Qualitative Research Methods (12 ECTS)
- African Social Structures (12 ECTS)
- Urban Sociology (6 ECTS)
- Sociology of Development (6 ECTS)

I also completed a Bachelor thesis on migration patterns in Southern Africa using 
mixed methods (15 ECTS).

I am proficient in SPSS, Stata, and NVivo. I speak English (native) and German (B1).

Could you advise on my eligibility?

Kind regards,
Thabo Mbeki
```

## Customization

### Modifying Prompts
Edit `prompts.py` to adjust how the AI summarizes emails or performs assessments.

### Updating Assessment Database
Edit `admission_assessment_results.md` to add new entries or modify existing decisions.

### Changing the Model
Use the sidebar dropdown to select different OpenAI models (GPT-4o recommended for best results).

## Important Notes

⚠️ **This is a prototype tool.** All assessments should be reviewed by human admissions staff before final decisions.

⚠️ **Privacy:** The tool is designed to strip personal identifiers from summaries. However, do not share sensitive applicant data.

⚠️ **API Costs:** Each assessment makes 3 API calls to OpenAI. Monitor your usage.

## License

Internal use only - University of Vienna, Department of Sociology
