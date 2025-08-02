import streamlit as st
from deepseek_utils import call_deepseek
from session_context import get_context_prefix
import re

def clean_latex(text):
    text = re.sub(r"\\\((.*?)\\\)", r"$\1$", text)
    return text

def parse_flashcards(raw):
    cards = []
    for block in raw.strip().split("\n\n"):
        if "Q:" in block and "A:" in block:
            q = re.search(r"Q:\s*(.*)", block)
            a = re.search(r"A:\s*(.*)", block)
            if q and a:
                cards.append({
                    "question": clean_latex(q.group(1).strip()),
                    "answer": clean_latex(a.group(1).strip())
                })
    return cards

def generate_flashcards(topic, source_text=None):
    prefix = get_context_prefix()
    prompt = f"""
{prefix}

Generate 3 flashcards for this topic: "{topic}".
Use this format (no markdown, no commentary):

Q: [short question]
A: [short answer]

Use LaTeX with \\( \\) for math expressions.
"""
    if source_text:
        prompt += f"\n\nReference this material:\n{source_text[:2000]}"
    return call_deepseek([{"role": "user", "content": prompt}])

def run_flashcards(source_text=None):
    st.subheader("🧠 Flashcards")

    if "flashcards" not in st.session_state:
        raw = generate_flashcards(st.session_state.context["topic"], source_text)
        st.session_state.flashcards = parse_flashcards(raw)

    for i, card in enumerate(st.session_state.flashcards):
        with st.expander(f"🔹 Q{i+1}: {card['question']}"):
            st.markdown(f"**Answer:** {card['answer']}")
