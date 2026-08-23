import streamlit as st

st.title("MCO-004 a Message Collector")
st.write("Welcome to MCO-004, enter the required information below, and then click the 'Send' button")

user_name= st.text_input("Enter Your Name",placeholder="Your Name")
user_message=st.text_input("Enter your Message",placeholder="Message")


if st.button("Send"):
    if (not user_name and not user_message):
        st.error("Please provide your name.")
        st.warning("Please type a message to transmit.")
    elif not user_name :
        st.error("Please provide your name.")
    elif not user_message:
        st.warning("Please type a message to transmit.")
    else:
        #Challenge:
        total_character=len(user_message)
        token_count=total_character/4

        st.success(f"Transmission Successful!\n Greetings, {user_name}.\nWe Recieved Your Message:\n {user_message}")
        st.info(f"System Check: Your message will consume approximately {token_count} tokens from our context window.")
    
    
    

    