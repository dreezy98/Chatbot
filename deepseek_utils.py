import requests
from langchain_community.chat_models import ChatOpenAI
from langchain.schema import HumanMessage
import re
import streamlit as st

DEEPSEEK_API_KEY = st.secrets["DEEPSEEK_API_KEY"]
DEEPSEEK_URL = st.secrets["DEEPSEEK_API_BASE"]

# Create LLM instance (can reuse)
llm = ChatOpenAI(
    openai_api_key=DEEPSEEK_API_KEY,
    openai_api_base=DEEPSEEK_URL,
    model_name="deepseek-chat",
    temperature=0.5
)

def call_deepseek(messages):
    """
    Accepts a list of dicts like:
    [{"role": "user", "content": "Your question"}]
    and returns a string response from DeepSeek.
    """
    langchain_messages = [HumanMessage(content=msg["content"]) for msg in messages if msg["role"] == "user"]

    # System prompts are not directly supported in langchain chat unless you use SystemMessage
    # Optional: parse system role if needed using SystemMessage

    response = llm(langchain_messages)
    return response.content

def sanitize_deepseek_output(text):
    # Fix malformed \dfrac{7{8}} → \dfrac{7}{8}
    text = re.sub(r"\\dfrac{(\d+){(\d+)}}", r"\\dfrac{\1}{\2}", text)

    # Fix triple or more dollar signs $$$ → $$
    text = re.sub(r"\${3,}", r"$$", text)

    # Remove commas at start of lines inside align* environment
    def fix_align_commas(match):
        content = match.group(1)
        # Remove commas at line starts (e.g. ", PPP \")
        fixed = re.sub(r"^\s*,\s*", "", content, flags=re.MULTILINE)
        return r"\begin{align*}" + fixed + r"\end{align*}"

    text = re.sub(r"\\begin{align\*}(.*?)\\end{align\*}", fix_align_commas, text, flags=re.DOTALL)

    return text
