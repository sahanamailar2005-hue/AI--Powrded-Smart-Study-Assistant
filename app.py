import streamlit as st
import pdfplumber
import os
from dotenv import load_dotenv
import google.generativeai as genai
from pathlib import Path


# ============================================================
# LOAD CSS
# ============================================================

def load_css():
    css_file = Path("style.css")

    if css_file.exists():
        with open(css_file, encoding="utf-8") as f:
            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )


load_css()
load_dotenv()


# ============================================================
# LOAD GEMINI API KEY
# ============================================================

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error(
        "Gemini API key not found. Please check your .env file."
    )
    st.stop()

genai.configure(api_key=api_key)


# ============================================================
# SAFE GEMINI RESPONSE HANDLER
# ============================================================

def generate_ai_response(model, prompt):

    try:
        return model.generate_content(prompt)

    except Exception as e:

        error_message = str(e)

        # Handle quota / rate-limit errors
        if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:

            st.warning("⚠️ AI Request Limit Reached")

            st.info(
                "The Gemini API request limit has been reached "
                "temporarily. Your application is working correctly. "
                "Please try again later."
            )

            return None

        # Handle other Gemini errors
        st.error(
            "⚠️ The AI service could not process this request."
        )

        return None


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="AI Smart Study Assistant",
    page_icon="📚",
    layout="wide"
)


# ============================================================
# TITLE
# ============================================================

st.markdown(
    '<div class="main-title">📚 AI Smart Study Assistant</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    '🤖 Generative AI • 📄 Smart Notes • 🧠 Exam Preparation'
    '</div>',
    unsafe_allow_html=True
)


# ============================================================
# PDF UPLOAD
# ============================================================

uploaded_file = st.file_uploader(
    "📄 Upload your PDF notes",
    type=["pdf"]
)


# ============================================================
# PROCESS PDF
# ============================================================

if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    extracted_text = ""

    try:

        with pdfplumber.open(uploaded_file) as pdf:

            for page in pdf.pages:

                text = page.extract_text()

                if text:
                    extracted_text += text + "\n"

    except Exception as e:

        st.error(f"Error reading PDF: {e}")
        st.stop()


    # ========================================================
    # CHECK EXTRACTED TEXT
    # ========================================================

    if extracted_text.strip():

        st.subheader("📖 Extracted Text")

        st.text_area(
            "PDF Content",
            extracted_text,
            height=300
        )


        # ====================================================
        # GEMINI MODEL
        # ====================================================

        model = genai.GenerativeModel(
            "gemini-2.5-flash"
        )


        # ====================================================
        # SUMMARY
        # ====================================================

        st.subheader("📝 AI Summary")

        if st.button("Generate AI Summary"):

            with st.spinner("Generating summary..."):

                prompt = f"""
You are an AI study assistant.

Summarize the following study notes in a simple,
clear and student-friendly way.

Include:

1. Main concepts
2. Important points
3. Key definitions
4. Important facts

Do not add information that is not present
in the study notes.

Study Notes:

{extracted_text}
"""

                response = generate_ai_response(
                    model,
                    prompt
                )

                if response:
                    st.write(response.text)


        # ====================================================
        # IMPORTANT QUESTIONS
        # ====================================================

        st.subheader("❓ Important Questions")

        if st.button("Generate Important Questions"):

            with st.spinner(
                "Generating important questions..."
            ):

                prompt = f"""
You are an AI exam preparation assistant.

Read the following study notes and generate
10 important exam questions.

Include a mixture of:

- Short-answer questions
- Descriptive questions
- Concept-based questions

Do not provide answers.

Base all questions only on the uploaded notes.

Study Notes:

{extracted_text}
"""

                response = generate_ai_response(
                    model,
                    prompt
                )

                if response:
                    st.write(response.text)


        # ====================================================
        # MCQ GENERATOR
        # ====================================================

        st.subheader("🧠 MCQ Generator")

        if st.button("Generate MCQs"):

            with st.spinner(
                "Generating multiple-choice questions..."
            ):

                prompt = f"""
You are an AI exam preparation assistant.

Based only on the following study notes,
create 10 multiple-choice questions.

For each question provide:

Question:
Four options:
A.
B.
C.
D.

Correct Answer:
Explanation:

Make the questions clear and useful
for exam preparation.

Study Notes:

{extracted_text}
"""

                response = generate_ai_response(
                    model,
                    prompt
                )

                if response:
                    st.write(response.text)


        # ====================================================
        # ASK QUESTIONS
        # ====================================================

        st.subheader("💬 Ask Questions from Your Notes")

        user_question = st.text_input(
            "Enter your question:"
        )

        if st.button("🔍 Get Answer"):

            if user_question.strip():

                with st.spinner(
                    "Finding the answer..."
                ):

                    prompt = f"""
You are an AI study assistant.

Answer the student's question using ONLY
the information contained in the study notes.

If the answer cannot be found in the notes,
respond with:

"The answer is not available in the uploaded notes."

Give a clear and simple explanation.

Study Notes:

{extracted_text}

Student Question:

{user_question}
"""

                    response = generate_ai_response(
                        model,
                        prompt
                    )

                    if response:

                        st.subheader("💡 Answer")

                        st.write(response.text)

            else:

                st.warning(
                    "Please enter a question."
                )


    else:

        st.warning(
            "No readable text was found in this PDF."
        )