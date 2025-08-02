# pages/practice.py
import streamlit as st
import io
from components.pdf_utils import extract_pdf_text
from components.practice_quiz import run_practice_quiz
from components.chatbot import run_chatbot
from components.pdf_viewer import show_pdf
# from session_context import set_context
# from components.ui_helpers import render_sidebar_inputs
from components.ui_helpers import context_form

st.title("📄 Practice from Uploaded Exam")
st.set_page_config(layout="wide")

# Show context form and wait for user to submit
if not context_form():
    st.stop()

st.sidebar.markdown("## Practice Mode")
pdf_file = st.sidebar.file_uploader("📎 Upload a practice exam (PDF)", type="pdf")
topic = st.session_state.context["topic"]

if pdf_file:
    # 🔁 Cache the bytes once
    file_bytes = pdf_file.read()

    # Display two columns
    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown("### 📄 Uploaded Exam")
        st.download_button("Download PDF", file_bytes, file_name="exam.pdf")
        show_pdf(file_bytes)

    with col2:
        tab1, tab2 = st.tabs(["💬 Chat", "🧪 Quiz" ])
        # Reuse bytes for text extraction
        pdf_text = extract_pdf_text(io.BytesIO(file_bytes))
        with tab1:
            run_chatbot(pdf_context=pdf_text)
        with tab2:
            run_practice_quiz(pdf_text)
