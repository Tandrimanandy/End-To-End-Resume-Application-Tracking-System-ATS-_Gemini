# End-To-End-Resume-Application-Tracking-System-ATS-_Gemini

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.46%2B-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-API-4285F4?style=for-the-badge&logo=google&logoColor=white)
![PyPDF2](https://img.shields.io/badge/PyPDF2-PDF%20Parsing-1E3A8A?style=for-the-badge)
![dotenv](https://img.shields.io/badge/python--dotenv-Configuration-0F172A?style=for-the-badge)

# Smart ATS Resume Evaluator

Smart ATS Resume Evaluator is a web application that compares a candidate's resume against a job description and reports how well the two match. It uses Google Gemini to calculate a match percentage, identify missing keywords and skills, and produce a concise improvement summary. The application is built with Streamlit and runs locally in the browser.

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Screenshots](#screenshots)
- [Application Workflow](#application-workflow)
- [Technology Stack](#technology-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage](#usage)
- [How the Project Works](#how-the-project-works)
- [Limitations](#limitations)
- [Future Improvements](#future-improvements)
- [License](#license)
- [Author](#author)

## Overview

Many employers use Applicant Tracking Systems (ATS) to filter resumes before a recruiter reads them. These systems look for specific keywords and skills that appear in the job description. This application helps candidates check their resume in the same way before they apply.

The user pastes a job description and uploads a text-based PDF resume. The application extracts the text from the resume, sends both documents to the Gemini model with a structured instruction, and displays the result as a readable report. The report can also be downloaded as a JSON file.

## Key Features

- Accepts a job description as free text.
- Extracts text from text-based PDF resumes, including multi-page files.
- Calculates a JD match percentage from 0 to 100.
- Lists missing keywords and skills that appear in the job description but not in the resume.
- Provides a profile summary with concrete improvement suggestions.
- Classifies the score into three tiers: Strong Match, Moderate Match, and Needs Alignment.
- Displays the structured output as a JSON view and offers a JSON download.
- Allows the Gemini model to be changed from the sidebar.
- Handles common errors, including missing API keys, password-protected PDFs, scanned PDFs without text, and malformed model responses.

## Screenshots

**Resume upload and input**

<img width="1920" height="1080" alt="uploading_resume (1)" src="https://github.com/user-attachments/assets/58a2bdec-4f6f-4bd5-bb6c-f3b237c042a9" />


**Evaluation report**

<img width="1920" height="1080" alt="checking_ATS_Scroe" src="https://github.com/user-attachments/assets/035439ca-9765-459a-9043-79f151de6c5e" />


**Missing keyword analysis**

<img width="1920" height="1080" alt="finding_skills" src="https://github.com/user-attachments/assets/e9d241c5-a9e0-40ab-8752-51b909e5f39d" />


**Structured JSON output**
<img width="1920" height="1080" alt="given_JSON_file" src="https://github.com/user-attachments/assets/4149c77d-c09d-4221-9583-1a63d15756fd" />


## Application Workflow

The flowchart below shows how the application processes a request from the first user action to the final report.

```mermaid
flowchart TD
    A([User opens the application]) --> B[Paste job description]
    A --> C[Upload resume PDF]
    C --> D{"Is the PDF encrypted or empty?"}
    D -- Yes --> E[Show error message]
    D -- No --> F[Extract text using PyPDF2]
    F --> G[Show page count, character count, and preview]
    B --> H{"Are both inputs provided?"}
    G --> H
    H -- No --> I[Show warning and wait for input]
    H -- Yes --> J[Build structured ATS prompt]
    J --> K[Send prompt to Gemini with JSON response mode]
    K --> L{"Was the API call successful?"}
    L -- No --> M[Show Gemini error message]
    L -- Yes --> N[Parse the JSON response]
    N --> O{"Is the response valid JSON?"}
    O -- No --> P[Show raw model output]
    O -- Yes --> Q[Render score, keywords, and summary]
    Q --> R[Download JSON report or view JSON output]
```

## Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| User interface | Streamlit | Builds the web interface using Python only |
| AI analysis | Google Gemini via `google-genai` | Scores the resume and generates the analysis |
| Document parsing | PyPDF2 | Extracts text from the uploaded PDF |
| Configuration | python-dotenv | Loads the API key and model name from a `.env` file |
| Standard library | `json`, `re`, `os`, `html`, `random`, `pathlib` | Data handling, pattern matching, environment access, safe HTML output, and file paths |

## Project Structure

```text
smart-ats-resume-evaluator/
├── app.py                  # Main application: logic, styles, and user interface
├── requirements.txt        # Python dependencies
├── .env.example            # Template for environment variables
├── .gitignore              # Excludes .env and cache files from version control
├── README.md               # Project documentation
└── assets/                 # Screenshots used in this README
    ├── uploading_resume.png
    ├── checking_ATS_Score.png
    ├── finding_skills.png
    └── given_JSON_file.png
```

## Getting Started

### Prerequisites

- Python 3.10 or higher
- A Google Gemini API key, which can be created at [Google AI Studio](https://aistudio.google.com/app/apikey)
- A modern web browser

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/<your-username>/smart-ats-resume-evaluator.git
   cd smart-ats-resume-evaluator
   ```

2. Create and activate a virtual environment:

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

### Configuration

Create a file named `.env` in the project root folder and add your API key:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash
```

The application accepts either `GOOGLE_API_KEY` or `GEMINI_API_KEY`. The `GEMINI_MODEL` value is optional; if it is not set, the application uses `gemini-3.5-flash`. The model can also be changed from the sidebar at runtime.

Never commit the `.env` file to GitHub. Add it to `.gitignore`.

### Running the Application

```bash
streamlit run app.py
```

Streamlit displays the local address in the terminal. The default address is `http://localhost:8501`.

## Usage

1. Paste the target job description into the **Job description** panel.
2. Upload a text-based PDF resume in the **Resume** panel. The application displays the number of pages and characters it extracted.
3. Select **Analyze resume**.
4. Review the **Evaluation report**, which includes the JD match score, the number of missing keywords, the recommended next step, the keyword list, and the profile summary.
5. Optionally, select **Download report (JSON)** to save the results, or open **View structured JSON output** to inspect the raw data.
6. Select **Reset** to clear the job description and the previous results.

## How the Project Works

The application is a single file, `app.py`, which is organized into four sections: configuration, core logic, styling, and interface components. The sections below explain each important function, what it does, and why it is used.

### Core Logic

| Function | What it does | Why it is used |
|---|---|---|
| `input_pdf_text(uploaded_file)` | Reads every page of the uploaded PDF and returns the combined text and the page count. | The AI model can only analyze text, so the resume must first be converted from a PDF into plain text. The function also checks for password protection and empty output, so the user receives a clear message instead of a confusing failure. |
| `build_ats_prompt(resume_text, jd)` | Combines the resume, the job description, and the instructions into one prompt. | The model needs a clear role, the source material, and the exact format for its answer. A structured prompt produces consistent results that the application can read reliably. |
| `get_gemini_response(prompt, model_name)` | Sends the prompt to the Gemini API and returns the text of the response. | This function connects the application to the AI service. It sets the temperature to 0.3, which keeps the answers focused and repeatable. It also limits the response length and requests JSON output. It stops with a clear error if the API key is missing or the response is empty. |
| `parse_ats_response(raw_text)` | Converts the model's text reply into a Python dictionary and cleans the values. | AI models sometimes add extra text or wrap JSON in code fences. This function extracts the JSON block, parses it, keeps the score between 0 and 100, and converts the keyword field into a clean list. If parsing fails, it returns `None`, and the application displays the raw output instead of crashing. |

### Streamlit Interface Functions

| Function or component | What it does | Why it is used |
|---|---|---|
| `st.set_page_config()` | Sets the browser title, page layout, and sidebar state. | It must be the first Streamlit command. The wide layout gives the report enough space to display side by side. |
| `inject_styles()` | Adds the custom CSS, background, and animations to the page. | Streamlit's default styling is limited. Custom CSS gives the application its professional appearance. |
| `build_bubble_layer()` | Creates the decorative bubble and glow elements for the background. | It adds visual depth without loading image files. A fixed random seed keeps the bubble positions the same on every refresh. |
| `render_sidebar()` | Displays the model field, the match tier guide, and the usage steps. | Settings and reference information are kept apart from the main workflow, and the user can change the model without editing the code. |
| `render_header()` | Displays the title banner with status indicators for the API key, model, and resume. | The user can see the current state of the application at a glance. |
| `render_input_section()` | Creates the two side-by-side input cards for the job description and the resume. | Dividing the inputs into numbered steps makes the workflow easy to follow. |
| `render_actions()` | Displays the **Analyze resume** and **Reset** buttons. | Grouping the actions in one row makes the next step clear. |
| `render_results(result)` | Displays the score, keyword count, next step, keyword chips, summary, and download options. | It turns the structured data into a readable report. |
| `score_palette(score)` | Returns the tier label and colors that match a score. | It keeps the color logic in one place, so the same score always receives the same label and color. |
| `init_session_state()` | Creates the stored values the application needs. | Streamlit runs the script again after every interaction. Session state preserves the analysis result between those runs. |
| `clear_results()` | Clears the stored result and the job description. | It runs as a button callback, so the state is cleared before the page refreshes. |
| `main()` | Calls the other functions in the correct order. | It controls the overall flow of the application and keeps the main logic easy to follow. |

### Supporting Methods

| Method | Purpose |
|---|---|
| `load_dotenv()` | Loads the values from the `.env` file into the environment. This keeps the API key out of the source code. |
| `os.getenv()` | Reads the API key and the model name from the environment. |
| `html.escape()` | Converts special characters in resume text and model output into safe text before they are placed in HTML. This prevents broken layouts and unintended markup. |
| `json.loads()` and `json.dumps()` | Convert the model's reply into a dictionary and convert the report back into text for the download file. |
| `re.search()` | Finds the JSON block and the numeric score within the model's reply. |
| `random.Random(seed)` | Generates repeatable random values for the background bubbles. |

### Why These Technologies Were Chosen

- **Streamlit** allows the entire interface to be written in Python. It handles the web server, the browser updates, and the form controls, so the project can focus on the analysis rather than on web development.
- **PyPDF2** extracts text from PDF files using pure Python code. It requires no additional system software, which keeps installation simple.
- **Google Gemini** provides a fast model with a JSON response mode, which makes the output easy for the application to read. The API also has a free tier that is suitable for development and personal use.
- **google-genai** is Google's current official Python SDK for Gemini. It is the recommended library for new projects.
- **python-dotenv** keeps the API key separate from the source code, which is an important security practice before sharing a project on GitHub.

## Limitations

- The application supports text-based PDFs only. Scanned resumes are rejected because the application does not include optical character recognition (OCR).
- Resumes with multi-column layouts or heavy graphics may produce text in an unexpected order.
- The match score is an AI-generated estimate. It can vary slightly between runs and should be treated as guidance rather than an exact measurement.
- The application does not replace a real Applicant Tracking System. It only approximates keyword matching.
- The application requires an internet connection and a valid Gemini API key. Usage is subject to the quota of the API plan.
- PyPDF2 is no longer actively developed. Its maintained successor is `pypdf`, which provides a similar `PdfReader` interface and can be adopted with minimal changes.

## Future Improvements

- Add OCR support for scanned resumes.
- Support DOCX resumes in addition to PDF files.
- Save analysis history so candidates can compare several job descriptions.
- Export the report as a formatted PDF.
- Add a side-by-side view that highlights matched and unmatched keywords within the resume text.
- Replace PyPDF2 with `pypdf` to follow the actively maintained library.

## Dependencies

The following packages are listed in `requirements.txt`:

```text
streamlit
PyPDF2
python-dotenv
google-genai
```

The minimum Streamlit version is required because the application uses `st.html`, `st.container(border=True)`, and `width="stretch"`.

## License

This project is released under the MIT License. See the `LICENSE` file for details.

## Author

**Tandrima Nnady**
Email: nandytandrima@gmail.com
