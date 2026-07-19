import streamlit as st
import os
import time
from google import genai
from dotenv import load_dotenv
load_dotenv()
st.title("AI chatting with Chat history")
@st.cache_resource
def get_ai_client():
    return genai.Client(api_key=os.getenv("API_KEY")) 

client= get_ai_client()

if "msg_count" not in st.session_state:
    st.session_state.msg_count=0

if "cooldown_start" not in st.session_state: #when lock start time
    st.session_state.cooldown_start = None


is_locked = False
remaining = 0

if st.session_state.cooldown_start is not None:
    elapsed = time.time() - st.session_state.cooldown_start  #time.time() grabs the current exact time #calculating time left
    if elapsed < 15: #if time of lock is less than 15 sec keep it locked
            is_locked = True
            remaining = int(15 - elapsed) #lock time remaining
    else:
        st.session_state.cooldown_start = None  # Reset lock
        st.session_state.msg_count = 0          # Reset counter

placeholder = f"Limit reached! Wait {remaining}s" if is_locked else "Say something"






if "messages" not in st.session_state:
    st.session_state.messages=[]                     #initializing/storing messages

if "gemini_chat" not in st.session_state:
    st.session_state.gemini_chat=client.chats.create(model="gemini-2.5-flash")     #initializing chats calling gemini one time only

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"]) 

if user_message := st.chat_input(placeholder, disabled=is_locked):


    #check if locked or not and running live timer!
    if is_locked:
        timer_space = st.empty() # st.empty() -lets you constantly overwrite and erase the content inside it.
        while remaining > 0:
            timer_space.error(f"🚨 Limit finished! Please wait **{remaining}** seconds before typing again.")
            time.sleep(1) #tells the Python interpreter engine to freeze and do absolutely nothing for exactly one second therefore 1 sec spend
            remaining -= 1 #update remain variable that 1sec is passed
            #Once the countdown hits 0, instantly refresh the page to unlock the text box!
        st.rerun()




    with st.chat_message("user"):
        st.write(user_message)

    st.session_state.messages.append({"role":"user", "content":user_message})
    st.session_state.msg_count += 1

    with st.spinner("Processing...."):
        response=st.session_state.gemini_chat.send_message(user_message)

    with st.chat_message("AI"):
        st.write(response.text)


    st.session_state.messages.append({"role":"assistant", "content":response.text})
    

    #for download button first create  string
    #iterate over chats using loop
    CHATS= "YOUR CHAT HISTORY :"
    for msg in st.session_state.messages:
        CHATS+=f"{msg['role']}...{msg['content']}\n"


    st.download_button(
                        label="Download Chat",
                        data=CHATS,
                        file_name="chats.txt",
                         mime="text/plain"
    )

    if st.session_state.msg_count >=5:
        st.session_state.cooldown_start = time.time()  # when limit hit take that current time
        st.rerun()  # Force page refresh to instantly lock out the user

#Blue print of data structure
#st.session_state = {
#"gemini_chat": <Active Live Call Object>,
#"messages": [
#{"role": "user", "content": "Hello AI"},
#{"role": "assistant", "content": "Hello Human!"}
#]
#}
