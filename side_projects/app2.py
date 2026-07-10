import streamlit as st
import os 
from google import genai
from dotenv import load_dotenv
load_dotenv()

if "chat_history" not in st.session_state:
    st.session_state["chat_history"]=[] #making permanent memory list


#making an display interface for displaying chat bot response at the same time making a list of dictionaries
for chat in st.session_state["chat_history"]:
    with st.chat_message(chat["role"]):  #define user or chatbot role
        st.write(chat["text"])           #beautifully write chat text in speechbubble yayayyy


#st.session_state["chat_history"] = [
    #{"role": "user", "text": "Hi"},                             # Dictionary 1 chat
    #{"role": "assistant", "text": "Hello! I am your bot."},     # Dictionary 2
    #{"role": "user", "text": "How are you?"}   }                 # Dictionary 3




client=genai.Client(api_key=os.getenv("API_KEY"))
st.markdown("MULTIVERSE OF CHATBOTS 🤖")

You_Tell="anyone you ask to be"
#adding sidebar
personality= st.sidebar.selectbox("Who do you want to talk too?",["God","A friend","A stress reliever",You_Tell,"PM Narendra Modi","A Pokemon","A cat","Loving person","Someone to mess with me"])

#temperature setter
mode=st.sidebar.slider("Set personality diver",min_value=1,max_value=10,value=5)


#to restart conversation
if st.sidebar.button("Start New conversation"):
    st.session_state["chat_history"]=[]
    st.rerun()



user_message= st.text_input("Start the conversation..")

if st.button("SEND"):
    if user_message:
        #save your message appending in list st.session_state and dictionary chat 
        st.session_state["chat_history"].append({"role": "user", "text": user_message}) #appending (adding chats at last) by making alist of user's chat history

        perm_memo="" #making string of chat_history to pass in prompt

        for chat in st.session_state["chat_history"]:
            perm_memo+= f"{chat['role']}: {chat['text']}\n"
    
        ai_inst= (f"You are acting as {personality}."
                  f"Stay completely in {personality} character with a level={mode} of character personality and respond in necessary tone to respond {user_message}."
                  f"Below is our clean conversation history so far. Read it to understand the context:\n"
                  f"{perm_memo}\n"
                  f"Now, generate the next response keeping this persona active.")
        with st.spinner(f"Calling {personality}"):
            response=client.models.generate_content(
                model="gemini-2.5-flash",
                contents= ai_inst
            )
            st.success("Calling Successfull!")
            #saving assissant chatbot data in specific dictionary item
            st.session_state["chat_history"].append({"role": "assistant", "text": response.text})
            st.rerun()

    else:
        st.error("Please Enter a Message!")








