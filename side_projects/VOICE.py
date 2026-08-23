import streamlit as st
from streamlit_mic_recorder import speech_to_text

st.title("Voice Catcher")

user_voice= speech_to_text(
    language='en',
    use_container_width=True,
    just_once=True,
    key='STT' #speech to text
)
if user_voice:
    st.write(user_voice)