import streamlit as st

def set_context(country, grade, subject, topic, language):
    st.session_state.context = {
        "country": country,
        "grade": grade,
        "subject": subject,
        "topic": topic,
        "language": language
    }

def get_context_prefix():
    ctx = st.session_state.get("context", {})
    return f"""
        You are an expert tutor helping a student from {ctx.get('country', 'a country')} who is in grade {ctx.get('grade', 'unknown')}.
        The subject is {ctx.get('subject', 'General')} and the topic is "{ctx.get('topic', '')}".
        The student speaks {ctx.get('language', 'English')} and needs appropriate level explanations.
        """

