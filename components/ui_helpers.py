import streamlit as st

def context_form():
    with st.form("context_form"):
        st.write("### 🧠 Set Your Learning Context")
        country = st.text_input("Country", "Cameroon")
        grade = st.text_input("Grade", "Terminale C")
        subject = st.selectbox("Subject", ["Math", "Physics", "Chemistry", "English"])
        topic = st.text_input("Topic", "PGCD et PPCM")
        language = st.selectbox("Language", ["French", "English"])
        submitted = st.form_submit_button("✅ Set Context")

    if submitted:
        st.session_state.context = {
            "country": country,
            "grade": grade,
            "subject": subject,
            "topic": topic,
            "language": language
        }
        st.success("✅ Context set! You can now proceed.")

    return "context" in st.session_state
