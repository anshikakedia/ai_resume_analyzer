import textstat
import openai
import streamlit as st

openai.api_key = st.secrets["OPENAI_API_KEY"]

# Common resume sections to check for
SECTION_HEADERS = [
    "Education", "Experience", "Skills", "Projects",
    "Certifications", "Contact"
]

SECTION_EXPLANATIONS = {
    "Education": ": Shows your academic background and qualifications.",
    "Experience": ": Highlights your relevant work history and skills.",
    "Skills": ": Lists your technical and soft skills applicable to the job.",
    "Projects": ": Demonstrates practical experience and achievements.",
    "Certifications": ": Validates your professional credentials and training.",
    "Contact": ": Provides ways for recruiters to reach you easily.",
}

def find_missing_sections(text):
    text_lower = text.lower()
    missing = [section for section in SECTION_HEADERS if section.lower() not in text_lower]
    return missing

def find_buzzwords(text, buzzwords):
    text_lower = text.lower()
    found = [word for word in buzzwords if word.lower() in text_lower]
    return found

def readability_score(text):
    return textstat.flesch_reading_ease(text)

@st.cache_data(show_spinner=False)
def get_buzzwords_from_openai(field):
    prompt = (
        f"List 15 important resume keywords or skills for someone applying in the field of '{field}'. "
        "Return them as a comma-separated list without explanations."
    )
    
    resp = openai.chat.completions.create(
        model = "gpt-4o-mini",
        messages = [{"role": "user", "content": prompt}],
        temperature = 0.3,
        max_tokens = 100
    )
    
    text = resp.choices[0].message.content
    buzzwords = [w.strip() for w in text.split(",") if w.strip()]
    return buzzwords

def analyze_resume(text, buzzwords):
    return {
        "missing_sections": find_missing_sections(text),
        "buzzwords_found": find_buzzwords(text, buzzwords),
        "readability": readability_score(text),
    }

MAX_CHARS = 3000

def truncate_text(text, max_chars=MAX_CHARS):
    if len(text) > max_chars:
        return text[:max_chars] + "\n\n[Text truncated for brevity]"
    return text

@st.cache_data(show_spinner=False)
def get_personalized_suggestions(resume_text, field):
    prompt = (
        f"Here is the full resume text for someone applying in '{field}':\n"
        f"'''{resume_text}'''\n"
        "Please provide concise, personalized, friendly, and actionable suggestions to improve this resume in the form of bullet points,"
        "including missing sections, language clarity, formatting tips, and relevant keywords to add."
        "only include the suggestions, do not put an intro such as 'Here are somesuggestions to improve the resume:'"
        "if grouping suggestions by resume section, keep the section on a separate line as the suggestions, do not put a dash before it, and put a colon at the end of the section name"
        "also make a suggestion section at the end for formatting suggestions"
    )

    try:
        resp = openai.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=300
        )
        return resp.choices[0].message.content.strip()
    except openai.error.OpenAIError as e:
        return f"OpenAI API error: {e}"