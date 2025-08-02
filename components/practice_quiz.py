import streamlit as st
import re
from deepseek_utils import call_deepseek
from session_context import get_context_prefix

def clean_latex(text):
    return re.sub(r"\\\((.*?)\\\)", r"$\1$", text)

def parse_quiz(text):
    lines = text.strip().split("\n")
    quizzes = []
    question, options, answer = "", [], ""

    for line in lines:
        line = line.strip()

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

        elif re.match(r"^[A-D][\.\):]", line):
            options.append(clean_latex(line[2:].strip()))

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

def generate_similar_quiz(pdf_text):
    prefix = get_context_prefix()
    prompt = f"""
{prefix}

You are a teacher. Based on the structure and content of the following exam questions, generate  new practice questions.

Keep the structure and topic consistent. Follow this exact format (no bold or markdown):

🧠 INSTRUCTIONS:
- Follow this **exact format**:
Q: [Question]
A. Option A
B. Option B
C. Option C
D. Option D

Answer: B

Rules:
- Keep difficulty and style consistent with the sample.
- Use LaTeX math inside \\( \\)
- Do not provide explanations, just the questions and correct answers.
    
Uploaded exam snippet:
\"\"\"
{pdf_text[:1500]}
\"\"\"
"""
    messages = [{"role": "user", "content": prompt}]
    return call_deepseek(messages)

def run_practice_quiz(pdf_text):
    st.subheader("🧪 Practice Exam")

    if "practice_quiz" not in st.session_state:
        quiz_text = generate_similar_quiz(pdf_text)
        st.session_state.practice_quiz = parse_quiz(quiz_text)
        st.session_state.practice_scores = [None] * len(st.session_state.practice_quiz)

        with st.expander("📄 Generated Practice Quiz"):
            st.code(quiz_text)

        if not st.session_state.practice_quiz:
            st.warning("⚠️ Failed to generate valid practice questions.")
            return

    quizzes = st.session_state.practice_quiz

    for i, q in enumerate(quizzes):
        st.markdown(f"**Q{i+1}:**")
        st.markdown(clean_latex(q["question"]))
        answer = st.radio("Choose one:", q["options"], key=f"practice_q_{i}")
        if st.button(f"Submit Practice Q{i+1}", key=f"submit_practice_{i}"):
            correct = q["answer"]
            if answer == correct:
                st.success("✅ Correct!")
                st.session_state.practice_scores[i] = 1
            else:
                st.error(f"❌ Incorrect. Correct answer: {correct}")
                st.session_state.practice_scores[i] = 0

    if all(v is not None for v in st.session_state.practice_scores):
        score = sum(st.session_state.practice_scores)
        st.markdown(f"### 🏁 Final Score: {score} / {len(quizzes)}")
