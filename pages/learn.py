import streamlit as st
# from session_context import set_context
# from components.ui_helpers import render_sidebar_inputs
from components.summary import run_summary
from components.quiz import run_quiz
from components.flashcards import run_flashcards
from components.chatbot import run_chatbot
from components.pdf_utils import extract_pdf_text
from components.ui_helpers import context_form
from components.pdf_viewer import show_pdf

st.set_page_config(layout="wide")

# Show context form and wait for user to submit
if not context_form():
    st.stop()

st.sidebar.markdown("## Learning Mode")
upload = st.sidebar.file_uploader("📎 Upload a course (optional PDF)", type="pdf")
topic = st.session_state.context["topic"]
pdf_context = None
if upload:
    file_bytes = upload.read()
    pdf_context = extract_pdf_text(file_bytes)

col1, col2 = st.columns([2, 3])

with col1:
    if pdf_context:
        st.subheader("📄 Uploaded Course Material")
        st.download_button("📥 Download PDF", upload.getvalue(), file_name=upload.name)
        #st.code(pdf_context[:1000])  # Optional preview
        show_pdf(file_bytes)
    else:
        run_summary()

with col2:
    tab1, tab2, tab3 = st.tabs(["💬 Chat", "🧪 Quiz", "Flashcards"])
    with tab1:
        run_chatbot(pdf_context=pdf_context)
    with tab2:
        run_quiz(topic, source_text=pdf_context)
    with tab3:
        run_flashcards(source_text=pdf_context)
