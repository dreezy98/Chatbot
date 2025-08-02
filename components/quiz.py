import streamlit as st
import re
from deepseek_utils import call_deepseek
from session_context import get_context_prefix

# --- Clean math expressions like \( x^2 \) → $x^2$
def clean_latex(text):
    return re.sub(r"\\\((.*?)\\\)", r"$\1$", text)

# --- Fix: more robust quiz parser
def parse_quiz(text):
    lines = text.strip().split("\n")
    quizzes = []
    question, options, answer = "", [], ""

    for line in lines:
        line = line.strip()

        # Match question lines (Q1:, Q:, **Q1:**, etc.)
        if re.match(r"(\*\*)?Q\d*[:：]", line):
            if question and options and answer:
                quizzes.append({
                    "question": question,
                    "options": options,
                    "answer": answer
                })
            question = re.sub(r"^(\*\*)?Q\d*[:：]", "", line).strip("*: ")
            question = clean_latex(question)
            options = []
            answer = ""

        # Match options A. / A) / A:
        elif re.match(r"^[A-D][\.\):]", line):
            options.append(clean_latex(line[2:].strip()))

        # Match answer line (Answer: B or **Answer: B**)
        elif "Answer" in line:
            match = re.search(r"Answer[:：] ?([A-D])", line)
            if match:
                idx = "ABCD".index(match.group(1))
                if 0 <= idx < len(options):
                    answer = options[idx]

    if question and options and answer:
        quizzes.append({
            "question": question,
            "options": options,
            "answer": answer
        })

    return quizzes

# --- Better prompt for generating structured quiz
def generate_quiz(topic, source_text=None):
    prefix = get_context_prefix()
    prompt = f"""
{prefix}

Generate exactly 20 multiple choice questions on the topic: "{topic}".
Target audience: Terminale C student in Cameroon.

Use this **exact format** with no bolding, markdown, or commentary:

Q: [Your question]
A. Option A
B. Option B
C. Option C
D. Option D
Answer: B

Rules:
- Use LaTeX syntax inside \\( \\) for math expressions (e.g., \\( x^2 \\))
- Do NOT include "**", "---", explanations, or extra formatting
- Just plain text as above
"""
    if source_text:
        prompt += f"\n\nReference this content:\n{source_text[:2000]}"
    return call_deepseek([{"role": "user", "content": prompt}])

# --- Main function to render the quiz
def run_quiz(topic, source_text=None):
    st.subheader("📝 Quiz")

    if "quiz_data" not in st.session_state:
        quiz_text = generate_quiz(topic, source_text)
        st.session_state.quiz_data = parse_quiz(quiz_text)
        st.session_state.quiz_scores = [None] * len(st.session_state.quiz_data)

    quizzes = st.session_state.quiz_data

    if not quizzes:
        st.warning("⚠️ Could not parse quiz questions. Please try again.")
        return

    for i, q in enumerate(quizzes):
        st.markdown(f"**Q{i+1}:** {q['question']}")
        answer = st.radio("", q["options"], key=f"q_{i}")
        if st.button(f"Submit Q{i+1}", key=f"submit_{i}"):
            correct = q["answer"]
            if answer == correct:
                st.success("✅ Correct!")
                st.session_state.quiz_scores[i] = 1
            else:
                st.error(f"❌ Correct answer: {correct}")
                st.session_state.quiz_scores[i] = 0

    if all(v is not None for v in st.session_state.quiz_scores):
        score = sum(st.session_state.quiz_scores)
        st.markdown(f"### 🏁 Final Score: {score} / {len(quizzes)}")