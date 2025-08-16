# run with "streamlit run app.py"

import streamlit as st
import pdfplumber
from docx import Document
import plotly.graph_objects as go
import math
from analyzer import analyze_resume, get_buzzwords_from_openai, get_personalized_suggestions, truncate_text, SECTION_EXPLANATIONS

# page colors
indigo = "#290052"
periwinkle = "#B0AED6"
periwinkle_rgb = "176, 174, 214"
lavender = "#EFEFF8"
lavender_rgb = "253,246,237"
creme = "#FDF6ED"
green = "#A5CE78"
green_rgb = "165,206,120"
yellow = "#EFBA6C"
red = "#F4989C"

# title and tagline
st.markdown(
    f"""
    <h1 style="text-align:center;">
        <span style="color:{creme};">Resume</span><span style="color:{periwinkle};">IQ</span>
    </h1>
    <h3 style="text-align:center; color:{lavender};">
        AI-powered resume analysis to get your resume noticed
    </h3>
    """,
    unsafe_allow_html=True
)

# change colors of background, input labels, boxes, and warnings
st.markdown(
    f"""
    <style>
    /* Background of entire page */
    .stApp {{
        background-color: {indigo};
    }}

    /* Change label text color for all widgets */
    label, .stTextInput label, .stFileUploader label {{
        color: {creme} !important;
        font-weight: bold;
    }}

    /* Change text input box background + text */
    [data-testid="stTextInput"] input {{
        background-color: rgba({periwinkle_rgb}, 0.7);
        color: {indigo};
        border-radius: 5px;
    }}

    /* Change file uploader box background + text */
    [data-testid="stFileUploader"] section {{
        background-color: rgba({periwinkle_rgb}, 0.9);
        color: {indigo};
        border-radius: 5px;
        padding: 10px;
    }}

    /* Change file uploader button color */
    [data-testid="stFileUploader"] button {{
        background-color: {lavender};
        color: {indigo};
        border-radius: 5px;
        transition: all 0.2s ease-in-out;
    }}

    /* Resume output styling */
    .resume-output {{
        background-color: rgba({periwinkle_rgb}, 0.5) !important; 
        color: {lavender} !important;
        padding: 12px 16px;
        border-radius: 8px;
        white-space: pre-wrap;
        font-size: 16px;
    }}

    .stButton > button {{
        background-color: {creme};
        color: {indigo};
        font-size: 20px;
        font-weight: bold;
        border-radius: 12px;
        padding: 12px 24px;
        border: 2px solid {periwinkle};
        box-shadow: 3px 3px 10px rgba(0, 0, 0, 0.3);
        transition: all 0.2s ease-in-out;
    }}

    .stButton > button:hover {{
        background-color: {periwinkle};
        color: {indigo};
        transform: scale(1.05);
        box-shadow: 5px 5px 15px rgba(0, 0, 0, 0.4);
        cursor: pointer;
    }}

    div.stAlert {{
        background-color: rgba({lavender_rgb},0.7) !important;
        color: black !important;
        border-radius: 6px;
        padding: 0px 0px !important;
        margin: 0px 0 !important;
        border-left: 6px solid transparent; /* default */
    }}

    /* Success: green stripe */
    div.stAlert.success {{
        border-left-color: {green} !important;
    }}

    /* Warning: yellow stripe */
    div.stAlert.warning {{
        border-left-color: {yellow} !important;
    }}

    /* Error: red stripe */
    div.stAlert.error {{
        border-left-color: {red} !important;
    }}

    /* Info: periwinkle stripe */
    div.stAlert.info {{
        border-left-color: {periwinkle} !important;
    }}

    .stSpinner > div > div {{
        color: {periwinkle} !important; 
        font-weight: bold;
    }}

    .stSpinner svg {{
        fill: {periwinkle} !important;
        stroke: {periwinkle} !important;
    }}

    </style>
    """,
    unsafe_allow_html=True
)

# function for colored subheaders
def colored_subheader(text):
    st.markdown(
        f"<h3 style='color:{lavender};'>{text}</h3>",
        unsafe_allow_html=True
    )

# ask for job field
job_field = st.text_input("Enter your job field (e.g., Data Science, Marketing, Nursing)")

# upload resume
uploaded_file = st.file_uploader("Upload your resume", type=["pdf", "docx", "txt"])

if uploaded_file:
    st.markdown(
        f"""
        <div style="
            background-color: rgba({periwinkle_rgb}, 0.5);
            color: {lavender};
            padding: 6px 12px;
            border-radius: 6px;
            display: inline-block;
        ">
            {uploaded_file.name}
        </div>
        """,
        unsafe_allow_html=True
    )

text = ""

if uploaded_file:
    if uploaded_file.name.lower().endswith(".pdf"):
        with pdfplumber.open(uploaded_file) as pdf:
            text = "".join(page.extract_text() or "" for page in pdf.pages)
    elif uploaded_file.name.lower().endswith(".docx"):
        doc = Document(uploaded_file)
        text = "\n".join(p.text for p in doc.paragraphs)
    else:
        text = uploaded_file.read().decode("utf-8", errors="ignore")

colored_subheader("Extracted Text (Preview)")
text_truncated = text[:1000] + ("..." if len(text) > 1000 else "")
st.markdown(f'<div class="resume-output">{text_truncated}</div>', unsafe_allow_html=True)
st.text("")

# analyze when user clicks button
if st.button("Analyze Resume"):
    if not uploaded_file:
        st.error("Please upload a resume first.")
    elif not job_field:
        st.error("Please enter a job field.")
    else:
        with st.spinner("Fetching buzzwords from AI..."):
            buzzwords = get_buzzwords_from_openai(job_field)

        with st.spinner("Analyzing resume..."):
            results = analyze_resume(text, buzzwords)

        # buzzwords section, color coded and bullet listed, pie chart
        colored_subheader("Buzzwords for Your Field")
        found_set = set(word.lower() for word in results["buzzwords_found"])

        found_count = sum(1 for bw in buzzwords if bw.lower() in found_set)
        missing_count = len(buzzwords) - found_count
        percent_found = round(found_count / len(buzzwords) * 100, 1)

        num_cols = 3
        per_col = math.ceil(len(buzzwords) / num_cols)
        buzzword_chunks = [buzzwords[i:i + per_col] for i in range(0, len(buzzwords), per_col)]

            # layout: 3 columns for buzzwords, 1 for chart
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

        for col, chunk in zip([col1, col2, col3], buzzword_chunks):
            with col:
                for buzzword in chunk:
                    color = green if buzzword.lower() in found_set else red
                    st.markdown(f"<span style='color:{color}'>• {buzzword}</span>", unsafe_allow_html=True)
            
            # buzzwords pie chart
        with col4:
            pie_fig = go.Figure(data=[go.Pie(
                labels=["Found", "Missing"],
                values=[found_count, missing_count],
                hole=0.65,
                marker=dict(colors=[green, red]),
                textinfo='label+percent'
            )])
            pie_fig.update_layout(
                plot_bgcolor = indigo,
                paper_bgcolor = indigo,
                font=dict(color=creme),
                showlegend=False,
                width=500,
                height=250,
                margin=dict(t=0, b=0, l=0, r=0),
                annotations=[dict(text=f"<b>Industry<br>Keyword<br>Alignment</b>", x=0.5, y=0.5, font_size=15, showarrow=False)]
            )
            st.plotly_chart(pie_fig, use_container_width=False)

        # mission sections with explanations
        colored_subheader("Missing Recommended Sections")
        missing_sections = results["missing_sections"]
        for section in missing_sections:
            explanation = SECTION_EXPLANATIONS.get(section, "")
            st.markdown(
                f"<span style='color:{periwinkle}'>• <b>{section}</b>{explanation}</span>",
                unsafe_allow_html=True
            )

        # readbility score with message depending on score
        colored_subheader("Readability Score (Flesch Reading Ease)")
        st.markdown(f"<span style= 'color: {periwinkle}'>ℹ️ Aim for 60-70 for the best results!*</span>",
            unsafe_allow_html=True  
        )
        readability = results["readability"]

        st.markdown(f"<span style='color:{creme}'><b>Score: {readability:.1f}</b></span>", 
            unsafe_allow_html=True
        )

            # readability bar graph
        if 60 <= readability <= 70:
            bar_color = green
        elif 50 <= readability < 60 or 70 < readability <= 80:
            bar_color = yellow
        else:
            bar_color = red

        bar_fig = go.Figure()

        bar_fig.add_trace(go.Bar(
            x=[100], y=[""],
            orientation="h",
            marker=dict(color=lavender),
            showlegend=False,
            hoverinfo="skip"
        ))

        bar_fig.add_trace(go.Bar(
            x=[readability], y=[""],
            orientation="h",
            marker=dict(color=bar_color),
            showlegend=False,
            hoverinfo="skip"
        ))

        bar_fig.add_shape(
            type="rect",
            x0=60, x1=70, y0=-0.39, y1=0.39,
            fillcolor=f"rgba({green_rgb},0.6)",
            line=dict(width=0),
            layer="above"
        )

        bar_fig.add_shape(
            type="line",
            x0=readability, x1=readability,
            y0=-0.5, y1=0.5,
            line=dict(color=periwinkle, width=3)
        )

        bar_fig.add_annotation(
            x=readability, y=0.7, 
            text="<b>Your score</b>",
            showarrow=False,
            font=dict(size=14, color=periwinkle)
        )

        bar_fig.add_annotation(
            x=65, y=-0.5,  
            text="Ideal range",
            showarrow=False,
            font=dict(size=14, color=green)
        )

        bar_fig.update_layout(
            barmode="overlay",
            xaxis=dict(range=[0, 100], visible=False),
            yaxis=dict(visible=False),
            width=500,
            height=100,
            margin=dict(t=0, b=0, l=0, r=0),
            plot_bgcolor= indigo,
            font=dict(color=creme),
        )

        bar_fig.update_traces(hoverinfo="skip", hovertemplate=None)
        st.plotly_chart(bar_fig, use_container_width=False)

        if readability >= 60 and readability <= 70:
            st.success("Your resume readability is great! Easy to read and professional.")
        elif readability > 70:
            st.info("✔️ Your resume is very easy to read, which is excellent.")
        elif readability >= 50:
            st.warning("⭐ Your resume readability is okay but could be clearer for recruiters.")
        else:
            st.error("❌ Your resume may be too complex or dense. Consider simplifying sentences and using bullet points.")

        # AI improvement suggestions formatted by section
        truncated_resume = truncate_text(text)
        suggestions = get_personalized_suggestions(truncated_resume, job_field)

        colored_subheader("Personalized Improvement Suggestions")

        lines = suggestions.splitlines()
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            if stripped.endswith(":") and not stripped.startswith("-"):
                st.markdown(
                    f"<span style='color:{creme}; font-weight:bold'>{stripped}</span>",
                    unsafe_allow_html=True
                )
            else:
                bullet_point = stripped.lstrip("- ").strip()
                st.markdown(
                    f"<span style='color:{periwinkle}'>• {bullet_point}</span>",
                    unsafe_allow_html=True
                )