# app.py
# Smart ATS Resume Tracking & Evaluation app using Google Gemini (google-genai) and PyPDF2.

import html
import json
import os
import random
import re
from pathlib import Path

import PyPDF2
import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types

# ======================================
# ENVIRONMENT & THEME TOKENS
# ======================================
ENV_PATH = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_PATH)

API_KEY = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

THEME = {
    "midnight": "#0A1F44",
    "navy": "#1E3A8A",
    "royal": "#1E40AF",
    "cobalt": "#2563EB",
    "sky_light": "#E0F2FE",
    "sky_tint": "#EFF6FF",
    "slate_dark": "#0F172A",
    "slate_body": "#334155",
    "slate_muted": "#64748B",
    "border": "#BFDBFE",
    "emerald": "#065F46",
    "emerald_accent": "#047857",
    "emerald_tint": "#ECFDF5",
    "amber": "#B45309",
    "amber_tint": "#FFFBEB",
    "crimson": "#9F1239",
    "crimson_tint": "#FFF1F2",
}


# ======================================
# PAGE CONFIGURATION
# ======================================
st.set_page_config(
    page_title="Smart ATS Resume Evaluator",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded",
)


# ======================================
# CORE PDF, PROMPT & GEMINI LOGIC
# ======================================
def input_pdf_text(uploaded_file):
    """Extract readable text and page count from an uploaded PDF file."""
    uploaded_file.seek(0)
    reader = PyPDF2.PdfReader(uploaded_file)

    if reader.is_encrypted:
        raise ValueError("This PDF is password-protected. Please upload an unlocked PDF.")

    pages_text = []
    for page in reader.pages:
        extracted = page.extract_text() or ""
        if extracted.strip():
            pages_text.append(extracted.strip())

    full_text = "\n\n".join(pages_text).strip()
    if not full_text:
        raise ValueError(
            "No extractable text was found in this PDF. Please upload a text-based PDF rather than a scanned image."
        )

    return full_text, len(reader.pages)


def build_ats_prompt(resume_text, jd):
    """Build a structured ATS evaluation prompt populated with resume and JD."""
    return f"""
Act as a skilled and experienced Application Tracking System (ATS) specialist
with deep expertise across software engineering, data science, data analytics,
and big data engineering.

Evaluate the candidate's resume against the target job description in a competitive
hiring market. Calculate an accurate JD match percentage, identify specific missing
skills or keywords from the job description, and provide a concise, actionable
profile summary to improve ATS compatibility.

Resume:
\"\"\"
{resume_text}
\"\"\"

Job Description:
\"\"\"
{jd}
\"\"\"

Respond ONLY with a valid JSON object matching this exact structure:
{{
  "JD Match": "85%",
  "MissingKeywords": ["keyword1", "keyword2"],
  "Profile Summary": "Concise evaluation and concrete improvement suggestions."
}}
""".strip()


def get_gemini_response(prompt, model_name=DEFAULT_MODEL):
    """Call Google Gemini via google-genai SDK and return response text."""
    if not API_KEY:
        raise RuntimeError(
            "API key is missing. Set GOOGLE_API_KEY (or GEMINI_API_KEY) in your .env file."
        )

    client = genai.Client(api_key=API_KEY)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=0.3,
            max_output_tokens=2048,
            response_mime_type="application/json",
        ),
    )
    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")
    return response.text


def parse_ats_response(raw_text):
    """Parse Gemini's JSON response cleanly, handling optional markdown code fences."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", cleaned, re.DOTALL)
    if fence_match:
        cleaned = fence_match.group(1)
    else:
        brace_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
        if brace_match:
            cleaned = brace_match.group(0)

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    raw_match = str(data.get("JD Match", "0%")).strip()
    score_search = re.search(r"(\d+(?:\.\d+)?)", raw_match)
    score_val = int(round(float(score_search.group(1)))) if score_search else 0
    score_val = max(0, min(100, score_val))

    keywords = data.get("MissingKeywords", [])
    if isinstance(keywords, str):
        keywords = [k.strip() for k in keywords.split(",") if k.strip()]
    elif isinstance(keywords, list):
        keywords = [str(k).strip() for k in keywords if str(k).strip()]
    else:
        keywords = []

    summary = str(data.get("Profile Summary", "")).strip()

    return {
        "match_pct": score_val,
        "match_label": f"{score_val}%",
        "missing_keywords": keywords,
        "profile_summary": summary,
        "raw_dict": {
            "JD Match": f"{score_val}%",
            "MissingKeywords": keywords,
            "Profile Summary": summary,
        },
    }


# ======================================
# BACKGROUND BUBBLES
# ======================================
def build_bubble_layer(count=22, seed=7):
    """Create a fixed, non-interactive layer of rising bubbles and soft glows."""
    rng = random.Random(seed)  # fixed seed keeps the layout identical on every rerun
    bubbles = []
    for _ in range(count):
        left = rng.randint(0, 98)
        size = rng.randint(12, 90)
        duration = rng.randint(16, 34)
        delay = -rng.randint(0, 34)  # negative delay: bubbles are already mid-rise on load
        bubbles.append(
            f'<span class="bubble" style="left:{left}%; width:{size}px; height:{size}px; '
            f'animation-duration:{duration}s; animation-delay:{delay}s;"></span>'
        )
    return (
        '<div class="bubble-layer" aria-hidden="true">'
        '<span class="glow glow-a"></span><span class="glow glow-b"></span>'
        + "".join(bubbles)
        + "</div>"
    )


BUBBLE_LAYER_HTML = build_bubble_layer()


# ======================================
# STYLES
# ======================================
APP_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

:root {
    --midnight: #0A1F44;
    --navy: #1E3A8A;
    --cobalt: #2563EB;
    --sky: #38BDF8;
    --ink: #0F172A;
    --body: #334155;
    --muted: #64748B;
    --line: #BFDBFE;
}

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', 'Segoe UI', sans-serif;
}

/* ---------- Light sky canvas ---------- */
html, body {
    background:
        radial-gradient(circle at 12% 8%, rgba(56, 189, 248, 0.38), transparent 42%),
        radial-gradient(circle at 92% 88%, rgba(30, 58, 138, 0.20), transparent 48%),
        linear-gradient(180deg, #F0F9FF 0%, #BAE6FD 55%, #7DD3FC 100%) fixed !important;
}

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"],
.main {
    background: transparent !important;
}

.block-container {
    max-width: 1240px;
    padding-top: 2.2rem;
    padding-bottom: 3rem;
}

h1, h2, h3, h4 {
    color: var(--midnight);
    letter-spacing: -0.01em;
}

/* ---------- Floating background bubbles ---------- */
.bubble-layer {
    position: fixed;
    inset: 0;
    overflow: hidden;
    pointer-events: none;
    z-index: -1;
}

.bubble {
    position: absolute;
    bottom: -180px;
    border-radius: 50%;
    background: radial-gradient(
        circle at 32% 28%,
        rgba(255, 255, 255, 0.95) 0%,
        rgba(186, 230, 253, 0.55) 28%,
        rgba(56, 189, 248, 0.22) 60%,
        rgba(30, 58, 138, 0.08) 100%
    );
    border: 1px solid rgba(255, 255, 255, 0.7);
    box-shadow:
        inset -4px -6px 14px rgba(30, 64, 175, 0.10),
        0 6px 18px rgba(30, 58, 138, 0.08);
    animation-name: bubble-rise;
    animation-timing-function: linear;
    animation-iteration-count: infinite;
    will-change: transform;
}

@keyframes bubble-rise {
    0%   { transform: translate3d(0, 0, 0) scale(0.9); opacity: 0; }
    10%  { opacity: 0.9; }
    50%  { transform: translate3d(18px, -55vh, 0) scale(1); }
    90%  { opacity: 0.8; }
    100% { transform: translate3d(-12px, -125vh, 0) scale(1.05); opacity: 0; }
}

.glow {
    position: absolute;
    border-radius: 50%;
    filter: blur(70px);
    animation: glow-drift 24s ease-in-out infinite alternate;
}

.glow-a {
    width: 420px; height: 420px;
    top: -120px; left: -100px;
    background: #38BDF8;
    opacity: 0.45;
}

.glow-b {
    width: 520px; height: 520px;
    bottom: -180px; right: -140px;
    background: #1E3A8A;
    opacity: 0.28;
    animation-duration: 30s;
}

@keyframes glow-drift {
    from { transform: translate(0, 0) scale(1); }
    to   { transform: translate(60px, 40px) scale(1.12); }
}

@keyframes float {
    0%, 100% { transform: translateY(0); }
    50%      { transform: translateY(-6px); }
}

/* ---------- Dark blue sidebar ---------- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0A1F44 0%, #1E3A8A 100%) !important;
    border-right: 1px solid rgba(186, 230, 253, 0.25);
}

[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p {
    color: #E0F2FE !important;
    font-weight: 600;
}

.side-card {
    background: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(186, 230, 253, 0.3);
    border-radius: 14px;
    padding: 0.95rem 1rem;
    margin-top: 0.9rem;
    color: #E0F2FE;
}

.side-title {
    font-size: 0.8rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #BAE6FD;
    margin-bottom: 0.55rem;
}

.side-text {
    font-size: 0.84rem;
    line-height: 1.55;
    color: #E0F2FE;
}

.tier-row {
    display: flex;
    align-items: center;
    gap: 0.6rem;
    font-size: 0.84rem;
    color: #E0F2FE;
    margin: 0.4rem 0;
}

.tier-dot {
    width: 9px;
    height: 9px;
    border-radius: 50%;
    display: inline-block;
    flex-shrink: 0;
}

/* ---------- Glass cards ---------- */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-radius: 18px !important;
    border: 1px solid rgba(255, 255, 255, 0.9) !important;
    box-shadow: 0 18px 40px -18px rgba(10, 31, 68, 0.30);
    transition: box-shadow 0.3s ease;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
    box-shadow: 0 26px 50px -18px rgba(10, 31, 68, 0.38);
}

/* ---------- Header band ---------- */
.hero {
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, #0A1F44 0%, #1E3A8A 55%, #0284C7 130%);
    border-radius: 22px;
    padding: 1.6rem 1.9rem;
    color: #FFFFFF;
    box-shadow: 0 22px 44px -18px rgba(10, 31, 68, 0.55);
    margin-bottom: 1.4rem;
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 1.2rem;
    animation: float 8s ease-in-out infinite;
}

.hero::before,
.hero::after {
    content: "";
    position: absolute;
    border-radius: 50%;
    border: 1px solid rgba(186, 230, 253, 0.25);
    pointer-events: none;
}

.hero::before { width: 240px; height: 240px; right: -70px; top: -100px; }
.hero::after  { width: 150px; height: 150px; right: 150px; bottom: -90px; }

.brand {
    display: flex;
    align-items: center;
    gap: 1rem;
    position: relative;
    z-index: 1;
}

.mark {
    width: 52px;
    height: 52px;
    border-radius: 14px;
    background: linear-gradient(135deg, #38BDF8, #2563EB);
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: 800;
    font-size: 0.92rem;
    letter-spacing: 0.04em;
    color: #FFFFFF;
    box-shadow: 0 8px 18px -6px rgba(56, 189, 248, 0.6);
    flex-shrink: 0;
}

.hero-title {
    margin: 0;
    font-size: 1.7rem;
    font-weight: 800;
    letter-spacing: -0.02em;
    color: #FFFFFF;
}

.hero-sub {
    margin: 0.25rem 0 0 0;
    font-size: 0.93rem;
    color: #BAE6FD;
}

.status {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    position: relative;
    z-index: 1;
}

.pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    background: rgba(255, 255, 255, 0.12);
    border: 1px solid rgba(186, 230, 253, 0.35);
    padding: 0.4rem 0.9rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    color: #FFFFFF;
}

.pill-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #34D399;
}

.pill-dot.off {
    background: #FBBF24;
}

/* ---------- Step headers ---------- */
.step {
    display: flex;
    gap: 0.85rem;
    align-items: flex-start;
    margin-bottom: 0.9rem;
}

.step-num {
    width: 30px;
    height: 30px;
    border-radius: 10px;
    background: linear-gradient(135deg, #0A1F44, #2563EB);
    color: #FFFFFF;
    font-weight: 800;
    font-size: 0.85rem;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
}

.step-title {
    font-weight: 800;
    font-size: 1.02rem;
    color: var(--midnight);
}

.step-desc {
    font-size: 0.85rem;
    color: var(--muted);
    margin-top: 0.15rem;
    line-height: 1.45;
}

.status-ok {
    background: #ECFDF5;
    border-left: 4px solid #047857;
    border-radius: 10px;
    padding: 0.6rem 0.85rem;
    color: #065F46;
    font-size: 0.85rem;
    font-weight: 700;
    margin-top: 0.6rem;
}

/* ---------- Results ---------- */
.section-head {
    display: flex;
    align-items: center;
    gap: 0.7rem;
    margin: 1.4rem 0 1rem 0;
}

.section-head h2 {
    margin: 0;
    font-size: 1.35rem;
    font-weight: 800;
}

.chip {
    display: inline-block;
    padding: 0.25rem 0.72rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
}

.chip-sky {
    background: #E0F2FE;
    color: #1E40AF;
}

.metric-grid {
    display: grid;
    grid-template-columns: 1.3fr 1fr 1.3fr;
    gap: 1rem;
    margin-bottom: 1rem;
}

.metric {
    background: rgba(255, 255, 255, 0.92);
    border: 1px solid rgba(255, 255, 255, 0.9);
    border-radius: 18px;
    padding: 1.1rem 1.25rem;
    box-shadow: 0 18px 36px -20px rgba(10, 31, 68, 0.35);
    animation: float 7s ease-in-out infinite;
}

.metric:nth-child(2) { animation-delay: -2.5s; }
.metric:nth-child(3) { animation-delay: -5s; }

.metric-label {
    font-size: 0.72rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted);
}

.metric-value {
    font-size: 2rem;
    font-weight: 800;
    color: var(--midnight);
    margin-top: 0.35rem;
}

.metric-text {
    font-size: 1rem;
    font-weight: 700;
    color: var(--midnight);
    margin-top: 0.5rem;
    line-height: 1.4;
}

.metric-hint {
    font-size: 0.8rem;
    color: var(--muted);
    margin-top: 0.35rem;
    line-height: 1.45;
}

.metric-body {
    display: flex;
    align-items: center;
    gap: 1rem;
    margin-top: 0.5rem;
}

.ring {
    width: 96px;
    height: 96px;
    border-radius: 50%;
    flex-shrink: 0;
    display: flex;
    align-items: center;
    justify-content: center;
}

.ring-inner {
    width: 76px;
    height: 76px;
    border-radius: 50%;
    background: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.2rem;
    font-weight: 800;
    color: var(--midnight);
}

.tier {
    font-size: 0.95rem;
    font-weight: 800;
}

.card-title {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 0.5rem;
    font-size: 0.95rem;
    font-weight: 800;
    color: var(--midnight);
}

.count-badge {
    display: inline-block;
    padding: 0.22rem 0.65rem;
    border-radius: 999px;
    font-size: 0.76rem;
    font-weight: 700;
    background: #FFFBEB;
    color: #B45309;
}

.keyword-wrap {
    display: flex;
    flex-wrap: wrap;
    gap: 0.45rem;
    margin-top: 0.7rem;
}

.kw {
    display: inline-block;
    padding: 0.28rem 0.75rem;
    border-radius: 999px;
    font-size: 0.8rem;
    font-weight: 700;
    background: #EFF6FF;
    color: #1E3A8A;
    border: 1px solid #BFDBFE;
}

.kw-ok {
    background: #ECFDF5;
    color: #065F46;
    border-color: #A7F3D0;
}

.summary-box {
    border-left: 4px solid var(--cobalt);
    background: #EFF6FF;
    border-radius: 12px;
    padding: 0.95rem 1.1rem;
    margin-top: 0.7rem;
}

.summary-label {
    font-size: 0.76rem;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: var(--navy);
    margin-bottom: 0.35rem;
}

.summary-text {
    font-size: 0.95rem;
    line-height: 1.65;
    color: var(--body);
}

/* ---------- Buttons ---------- */
.stButton > button,
.stDownloadButton > button {
    border-radius: 12px;
    font-weight: 700;
    padding: 0.6rem 1rem;
    transition: transform 0.16s ease, box-shadow 0.16s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 22px -8px rgba(30, 58, 138, 0.45);
}

.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, #0A1F44 0%, #1E40AF 60%, #0EA5E9 100%);
    color: #FFFFFF;
    border: none;
}

.stButton > button[kind="secondary"],
.stButton > button[data-testid="stBaseButton-secondary"] {
    background: #FFFFFF;
    color: var(--navy);
    border: 1px solid var(--line);
}

/* ---------- Inputs ---------- */
[data-testid="stTextArea"] textarea,
[data-testid="stTextInput"] input {
    background: #F8FBFF !important;
    border: 1px solid var(--line) !important;
    border-radius: 12px !important;
    color: var(--ink) !important;
}

[data-testid="stTextArea"] textarea:focus,
[data-testid="stTextInput"] input:focus {
    border-color: var(--cobalt) !important;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.18) !important;
}

[data-testid="stFileUploader"] section {
    background: #F0F9FF !important;
    border: 2px dashed #7DD3FC !important;
    border-radius: 14px !important;
}

[data-testid="stExpander"] {
    background: rgba(255, 255, 255, 0.75);
    border: 1px solid var(--line) !important;
    border-radius: 12px !important;
}

/* ---------- Responsive ---------- */
@media (max-width: 900px) {
    .metric-grid { grid-template-columns: 1fr; }
    .hero-title { font-size: 1.4rem; }
    .hero { padding: 1.2rem 1.2rem; }
}

@media (prefers-reduced-motion: reduce) {
    .bubble, .glow, .hero, .metric, [data-testid="stVerticalBlockBorderWrapper"] {
        animation: none !important;
        transition: none !important;
    }
}
</style>
"""


def inject_styles():
    """Inject the sky background, bubble layer, and component styles."""
    st.html(f"{APP_CSS}{BUBBLE_LAYER_HTML}")


def score_palette(score):
    """Return a tier label and matching colors for an ATS match score."""
    if score >= 75:
        return "Strong Match", THEME["emerald"], THEME["emerald_accent"], THEME["emerald_tint"]
    if score >= 50:
        return "Moderate Match", THEME["amber"], THEME["amber"], THEME["amber_tint"]
    return "Needs Alignment", THEME["crimson"], THEME["crimson"], THEME["crimson_tint"]


# ======================================
# LAYOUT SECTIONS
# ======================================
def render_sidebar():
    """Render model settings, scoring tiers, and usage steps in the sidebar."""
    with st.sidebar:
        st.html(
            """
<div>
  <div style="font-size:1.05rem; font-weight:800; color:#FFFFFF;">Settings</div>
  <div style="font-size:0.8rem; color:#BAE6FD; margin-top:0.15rem;">Model configuration and scoring guide</div>
</div>
            """
        )

        model_name = st.text_input(
            "Gemini model",
            value=DEFAULT_MODEL,
            help="Defaults to GEMINI_MODEL in .env, or gemini-3.5-flash.",
        ).strip() or DEFAULT_MODEL

        st.html(
            """
<div class="side-card">
  <div class="side-title">Match tiers</div>
  <div class="tier-row"><span class="tier-dot" style="background:#34D399;"></span>75% to 100%: Strong match</div>
  <div class="tier-row"><span class="tier-dot" style="background:#FBBF24;"></span>50% to 74%: Moderate match</div>
  <div class="tier-row"><span class="tier-dot" style="background:#F87171;"></span>0% to 49%: Needs alignment</div>
</div>
            """
        )

        st.html(
            """
<div class="side-card">
  <div class="side-title">How it works</div>
  <div class="side-text">
    1. Paste the job description.<br>
    2. Upload a text-based PDF resume.<br>
    3. Run the analysis to review the score, keyword gaps, and summary.
  </div>
</div>
            """
        )
        return model_name


def render_header(model_name, uploaded_file):
    """Render the header band with brand, API status, model, and resume name."""
    api_ok = bool(API_KEY)
    api_label = "API ready" if api_ok else "API key missing"
    dot_class = "pill-dot" if api_ok else "pill-dot off"
    resume_label = uploaded_file.name if uploaded_file is not None else "No resume uploaded"

    st.html(
        f"""
<div class="hero">
  <div class="brand">
    <div class="mark">ATS</div>
    <div>
      <h1 class="hero-title">Smart ATS Resume Evaluator</h1>
      <p class="hero-sub">Keyword gap and job match analysis powered by Gemini</p>
    </div>
  </div>
  <div class="status">
    <span class="pill"><span class="{dot_class}"></span>{html.escape(api_label)}</span>
    <span class="pill">Model: {html.escape(model_name)}</span>
    <span class="pill">Resume: {html.escape(resume_label)}</span>
  </div>
</div>
        """
    )


def render_step_header(number, title, description):
    """Render a numbered step heading inside a card."""
    st.html(
        f"""
<div class="step">
  <div class="step-num">{number}</div>
  <div>
    <div class="step-title">{html.escape(title)}</div>
    <div class="step-desc">{html.escape(description)}</div>
  </div>
</div>
        """
    )


def render_input_section():
    """Render the job description and resume cards and return their current values."""
    left, right = st.columns([1.15, 1], gap="large")

    with left:
        with st.container(border=True):
            render_step_header(
                1,
                "Job description",
                "Paste the role requirements you want the resume to be measured against.",
            )
            jd = st.text_area(
                "Paste the target job description",
                key="jd_input",
                height=240,
                placeholder="Paste the role requirements, skills, and qualifications here...",
                label_visibility="collapsed",
            )
            st.caption(f"{len(jd.strip()):,} characters entered")

    uploaded_file = None
    extracted_text = ""
    pdf_error = None

    with right:
        with st.container(border=True):
            render_step_header(
                2,
                "Resume",
                "Upload a text-based PDF. Scanned images cannot be read.",
            )
            uploaded_file = st.file_uploader(
                "Upload your resume in PDF format",
                type=["pdf"],
                help="Upload a text-based PDF resume for ATS keyword evaluation.",
                label_visibility="collapsed",
            )

            if uploaded_file is not None:
                try:
                    extracted_text, page_count = input_pdf_text(uploaded_file)
                    st.html(
                        f'<div class="status-ok">Parsed {page_count} page(s) and '
                        f"{len(extracted_text):,} characters</div>"
                    )
                    with st.expander("Preview extracted text", expanded=False):
                        st.text(extracted_text[:2500])
                except Exception as err:
                    pdf_error = str(err)
                    st.error(pdf_error)

    return jd, uploaded_file, extracted_text, pdf_error


def render_actions():
    """Render the analyze and reset buttons and return whether analysis was requested."""
    b1, b2, _ = st.columns([1.2, 0.8, 2])
    submit = b1.button("Analyze resume", type="primary", width="stretch")
    b2.button("Reset", width="stretch", on_click=clear_results)
    return submit


def render_results(result):
    """Render the match score, keyword gaps, and profile summary."""
    parsed = result["parsed"]
    raw_text = result["raw"]

    st.html(
        """
<div class="section-head">
  <h2>Evaluation report</h2>
  <span class="chip chip-sky">Structured analysis</span>
</div>
        """
    )

    if parsed is None:
        st.warning("Could not parse structured JSON from Gemini. Showing the raw output below.")
        st.markdown(raw_text)
        return

    score = parsed["match_pct"]
    tier_label, fg_color, bar_color, _ = score_palette(score)
    keywords = parsed["missing_keywords"]
    summary = parsed["profile_summary"] or "No summary returned."

    ring_style = (
        f"background: conic-gradient({bar_color} {score * 3.6:.1f}deg, #E2E8F0 0deg);"
    )
    next_step = (
        "Add the highlighted keywords where they are truthful and relevant."
        if keywords
        else "No critical keyword gaps were found."
    )

    st.html(
        f"""
<div class="metric-grid">
  <div class="metric">
    <div class="metric-label">JD match score</div>
    <div class="metric-body">
      <div class="ring" style="{ring_style}">
        <div class="ring-inner">{score}%</div>
      </div>
      <div>
        <div class="tier" style="color:{fg_color};">{tier_label}</div>
        <div class="metric-hint">Based on skills and keywords in the job description</div>
      </div>
    </div>
  </div>
  <div class="metric">
    <div class="metric-label">Missing keywords</div>
    <div class="metric-value">{len(keywords)}</div>
    <div class="metric-hint">Job description terms not found in the resume</div>
  </div>
  <div class="metric">
    <div class="metric-label">Recommended next step</div>
    <div class="metric-text">{html.escape(next_step)}</div>
  </div>
</div>
        """
    )

    left, right = st.columns([1, 1.2], gap="large")

    with left:
        with st.container(border=True):
            if keywords:
                chips = "".join(f'<span class="kw">{html.escape(kw)}</span>' for kw in keywords)
            else:
                chips = '<span class="kw kw-ok">No critical missing keywords detected</span>'

            st.html(
                f"""
<div>
  <div class="card-title">
    <span>Missing keywords</span>
    <span class="count-badge">{len(keywords)} found</span>
  </div>
  <div class="keyword-wrap">{chips}</div>
</div>
                """
            )

    with right:
        with st.container(border=True):
            st.html(
                f"""
<div>
  <div class="card-title"><span>Profile summary and recommendations</span></div>
  <div class="summary-box">
    <div class="summary-label">Assessment</div>
    <div class="summary-text">{html.escape(summary)}</div>
  </div>
</div>
                """
            )

    report_json = json.dumps(parsed["raw_dict"], indent=2)
    c1, c2 = st.columns([1, 3])
    c1.download_button(
        "Download report (JSON)",
        data=report_json,
        file_name="ats_evaluation_report.json",
        mime="application/json",
        width="stretch",
    )
    with c2.expander("View structured JSON output", expanded=False):
        st.json(parsed["raw_dict"])


# ======================================
# MAIN APPLICATION FLOW
# ======================================
def init_session_state():
    """Initialize persistent ATS session state keys."""
    if "ats_result" not in st.session_state:
        st.session_state.ats_result = None
    if "jd_input" not in st.session_state:
        st.session_state.jd_input = ""


def clear_results():
    """Reset job description and previous ATS analysis."""
    st.session_state.ats_result = None
    st.session_state.jd_input = ""


def main():
    init_session_state()
    inject_styles()
    model_name = render_sidebar()

    header_slot = st.empty()
    jd, uploaded_file, extracted_text, pdf_error = render_input_section()

    with header_slot:
        render_header(model_name, uploaded_file)

    submit = render_actions()

    if submit:
        if not jd.strip():
            st.warning("Please paste a job description before analyzing.")
        elif uploaded_file is None:
            st.warning("Please upload your resume PDF first.")
        elif pdf_error:
            st.error(pdf_error)
        else:
            prompt = build_ats_prompt(extracted_text, jd.strip())
            with st.spinner("Evaluating resume against the job description..."):
                try:
                    raw_response = get_gemini_response(prompt, model_name=model_name)
                    st.session_state.ats_result = {
                        "parsed": parse_ats_response(raw_response),
                        "raw": raw_response,
                    }
                except Exception as err:
                    st.error(f"Gemini error: {err}")

    if st.session_state.ats_result is not None:
        render_results(st.session_state.ats_result)


if __name__ == "__main__":
    main()