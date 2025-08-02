import streamlit as st
from deepseek_utils import call_deepseek, sanitize_deepseek_output
from session_context import get_context_prefix
import re


def clean_latex(text: str) -> str:
    text = re.sub(r"\\dfrac{(\d+){(\d+)}}", r"\\dfrac{\1}{\2}", text)
    text = re.sub(r"\\\((.*?)\\\)", r"$\1$", text)
    text = re.sub(r"\\\[(.*?)\\\]", r"$$\1$$", text)
    text = re.sub(r"\\boxed{(.*?)}", r"$$\1$$", text)
    text = re.sub(r"\(\s*(\\[a-zA-Z]+.*?)\s*\)", r"$\1$", text)
    text = re.sub(r"\[\s*(\\[a-zA-Z]+.*?)\s*\]", r"$$\1$$", text)
    return text


def generate_summary():
    prefix = get_context_prefix()
    prompt = f"""
{prefix}

You are an expert AI assistant.
Generate a concise educational summary on the selected topic for a high school student.
Use bullet points or short paragraphs.
You are an expert AI assistant.

// response rules when writing math formulas:
You have a MathJax render environment.
- Any LaTeX text between single dollar sign ($) will be rendered as a TeX formula;
- Use $(tex_formula)$ in-line delimiters to display equations instead of backslash;
- The render environment only uses $ (single dollarsign) as a container delimiter, never output $$.
Example: $x^2 + 3x$ is output for "x² + 3x" to appear as TeX.`
Output plain text only.
"""
    messages = [{"role": "user", "content": prompt}]
    return call_deepseek(messages)

def run_summary():
    st.subheader("📚 Topic Summary")

    if "summary" not in st.session_state:
        raw_summary = generate_summary()
        sanitized_summary = sanitize_deepseek_output(raw_summary)
        st.session_state.summary = clean_latex(sanitized_summary)

    st.markdown(st.session_state.summary, unsafe_allow_html=False)



