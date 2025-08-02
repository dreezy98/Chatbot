import streamlit as st

st.set_page_config(layout="wide", page_title="AI Tutor", initial_sidebar_state="expanded")
st.title("📚 AI Tutor Platform")

st.markdown("Welcome! Use the sidebar to get started with **Learn** or **Practice** mode.")


# import streamlit as st

# st.set_page_config(page_title="AI Tutor", layout="wide")
# st.switch_page("pages/landing.py")


# import streamlit as st
# from session_context import save_user_context

# st.set_page_config(page_title="AI Tutor Onboarding", page_icon="🎓")

# st.title("🎓 Welcome to AI Tutor")

# with st.form("user_info_form"):
#     country = st.selectbox("🌍 Your Country", ["USA", "UK", "Cameroon", "India", "France", "Other"])
#     grade = st.text_input("🎓 Your Current Grade Level (e.g., Grade 9, Terminale, Class 10)")
#     subject = st.selectbox("📘 Subject", ["Mathematics", "English", "Physics", "Chemistry", "Biology", "History"])
#     topic = st.text_input("🎯 Topic you want to study (e.g., Pythagorean Theorem, Present Perfect...)")
#     language = st.selectbox("🗣️ Preferred Language", ["English", "French", "Spanish"])
#     submitted = st.form_submit_button("Start Learning")

#     if submitted:
#         save_user_context(country, grade, subject, topic, language)
#         st.switch_page("pages/tutor.py")  # Moves to main tutor interface

