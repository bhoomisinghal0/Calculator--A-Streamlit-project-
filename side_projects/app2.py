import streamlit as st
import os 
from google import genai
from dotenv import load_dotenv
load_dotenv()


client=genai.Client(api_key=os.getenv("API_KEY"))
st.markdown("MULTIVERSE OF CHATBOTS 🤖")

You_Tell="anyone you ask to be"
personality= st.selectbox("Who do you want to talk too?",["God","A friend","A stress reliever",You_Tell,"PM Narendra Modi","A Pokemon","A cat","Loving person","Someone to mess with me"])
user_message= st.text_input("Start the conversation..")

if st.button("SEND"):
    if user_message:
        ai_inst= f"You are acting as {personality}. Stay completely in {personality} character and respond in necessary tone to respond {user_message}"
        with st.spinner(f"Calling {personality}"):
            response=client.models.generate_content(
                model="gemini-2.5-flash",
                contents= ai_inst
            )
            st.success("Calling Successfull!")
            st.write(response.text)

    else:
        st.error("Please Enter a Message!")




