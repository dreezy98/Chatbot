import streamlit as st
import re
from deepseek_utils import call_deepseek, sanitize_deepseek_output
from session_context import get_context_prefix

def clean_latex(text: str) -> str:
    text = re.sub(r"\\dfrac{(\d+){(\d+)}}", r"\\dfrac{\1}{\2}", text)
    text = re.sub(r"\\\((.*?)\\\)", r"$\1$", text)
    text = re.sub(r"\\\[(.*?)\\\]", r"$$\1$$", text)
    text = re.sub(r"\\boxed{(.*?)}", r"$$\1$$", text)
    text = re.sub(r"\(\s*(\\[a-zA-Z]+.*?)\s*\)", r"$\1$", text)
    text = re.sub(r"\[\s*(\\[a-zA-Z]+.*?)\s*\]", r"$$\1$$", text)
    return text


def generate_chatbot_response(messages, pdf_context=None):
    base_context = get_context_prefix()
    pdf_snippet = f"\nHere is the document context:\n{pdf_context[:1500]}" if pdf_context else ""
    
    system_prompt = {
        "role": "system",
        "content": f"""
            You are a helpful and expert AI tutor assisting a high school student with math problems.
            Use simple, clear explanations with step-by-step reasoning.
            You have a MathJax render environment.
            Any LaTeX text between single dollar sign ($) will be rendered as a TeX formula.
            Use $(tex_formula)$ in-line delimiters to display equations instead of backslash.
            The render environment only uses $ (single dollarsign) as a container delimiter, never output $$.
            Only use $...$ for math — do not use $$...$$ or \\( \\) or \\[ \\].
            Example: Write $x^2 + 3x$ for 'x squared plus 3x'.
            Always include math formatting where appropriate.
            {base_context}
            {pdf_snippet}
        """
    }

    # Combine system prompt + user messages
    new_messages = [system_prompt] + messages

    return call_deepseek(new_messages)


def run_chatbot(pdf_context= None):
    st.subheader("💬 AI Tutor Chatbot")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    context_prefix = get_context_prefix()
    user_input = st.text_input("Ask a question about your topic:")

    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})

        # Build prompt with injected context
        context_prefix = get_context_prefix()

        system_prompt = f"""
            You are an expert AI tutor helping a high school student.

            You must use the pdf content below to answer any question the student asks.
            If the student references "Question 1", "question 3", or any number, assume it's from the exam context below.
            Use step-by-step explanations.
            Render math using $...$ for inline TeX equations.
            """

        messages = [{"role": "system", "content": system_prompt}]
        # ✅ Inject exam content as USER message so model reads it
        if pdf_context:
            messages.append({
                "role": "user",
                "content": (
                    f"Here is the content of my uploaded exam. Keep this in mind when I ask about any questions in the exam:\n\n{pdf_context[:3000]}"
                )
            })

        # ✅ Inject student profile/context
        messages.append({
            "role": "user",
            "content": context_prefix
        })

        # ✅ Add chat history
        messages += st.session_state.chat_history

        # Get model response
        response = generate_chatbot_response(messages)
        sanitized_response = sanitize_deepseek_output(response)
        response_clean = clean_latex(sanitized_response)

        st.session_state.chat_history.append({"role": "assistant", "content": response_clean})

    if pdf_context:
        with st.expander("📄 Exam context used by the chatbot"):
            st.code(pdf_context[:1000])

    # Display conversation
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.chat_message("user").markdown(clean_latex(msg["content"]))
        else:
            st.chat_message("assistant").markdown(clean_latex(msg["content"]))





