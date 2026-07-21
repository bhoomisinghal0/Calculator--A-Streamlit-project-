import streamlit as st
import json
import os
import requests
import urllib.parse #for generating safe image url
from gtts import gTTS
from google import genai
from dotenv import load_dotenv
load_dotenv()


st.title("🎭 WELCOME TO THE MULTI-MODAL VISUAL NOVEL")
st.write("An AI-driven interactive narrative engine.")

@st.cache_resource
def get_ai_client():
    return genai.Client(api_key=os.getenv("API_KEY2")) 

client=get_ai_client()

#intializing st.session_state for storing data permanently and data stays visible...
if "story_text" not in st.session_state:
    st.session_state.story_text=""           #intialize as string story data visible

if "image_url" not in st.session_state:
    st.session_state.image_url= None         #initializing url storing key in session state dictionary for making image visible

if "options" not in st.session_state:
    st.session_state.options=[]              #initializing option list in session state dictionary for storing and making chosen opton visible

if "audio_bytes" not in st.session_state:
    st.session_state.audio_bytes= None       #initializing audio_bytes for storing audio data 

# Creating the rigid instructions (System Prompt) instructing Gemini to speak ONLY in JSON
system_instruction = """
**CRITICAL COMMANDS MUST TO FOLLOW**: [1)You are the narrative engine for an interactive Visual Novel.
2)You must return your entire response as a strictly formatted JSON object. 
3)Do NOT include any introduction, explanation, markdown formatting (like ```json), or extra text outside of the JSON object.

4)The JSON object must contain exactly these three keys:
1. "story_text": A string containing the narrative paragraph.
2. "image_prompt": A highly engineered prompt for the Pollinations API, describing the scene visually.
3. "options": A Python list containing 2 to 3 distinct string choices for the user's next action.]
"""

if "gemini_chat" not in st.session_state:
    st.session_state.gemini_chat=client.chats.create(model="gemini-2.5-flash",
                                                     config={"system_instruction": system_instruction,  #
                                                             "response_mime_type": "application/json" }) # Forces Gemini to output strictly valid JSON syntax 

st.sidebar.title("Story Settings:")
Story= st.sidebar.selectbox("Story Genre",['Fantasy','Science-Fiction','Mystery','Thriller','Romance','Horror','Historical'])
Style= st.sidebar.selectbox("Art Style",['Photorealistic','3D render','Pixer style','Ghibli','Sketch','Manga','Anime','Cartoon'])
Language= st.sidebar.selectbox("Language",['Hindi','English'])

# Add this code block directly after your Language selectbox in the sidebar
st.sidebar.write("---")
if st.sidebar.button("🔄 Reset Game Session", use_container_width=True):
    # Clear out all stored narrative text and media variables
    st.session_state.story_text = ""
    st.session_state.image_url = None
    st.session_state.options = []
    st.session_state.audio_bytes = None
    
    # Re-initialize the Gemini chat session to clear memory locks
    system_instruction = (
        "You are the narrative engine for an interactive Visual Novel. "
        "You must return your entire response as a strictly formatted JSON object. "
        "Do NOT include any introduction, explanation, markdown formatting (like json), "
        "or extra text outside of the JSON object. "
        "The JSON object must contain exactly these three keys:\n"
        "1. story_text : A string containing the narrative paragraph.\n"
        "2. image_prompt : A highly engineered prompt for the Pollinations API, describing the scene visually.\n"
        "3. options : A Python list containing 2 to 3 distinct string choices for the user's next action."
    )
    st.session_state.gemini_chat = client.chats.create(
        model="gemini-2.5-flash", 
        config={
            "system_instruction": system_instruction,
            "response_mime_type": "application/json"
        }
    )
    st.toast("Session cleared successfully! Start a new adventure.", icon="🧼")
    st.rerun()


#creating language dictionary
lang={
    "Hindi":"hi",
    "English":"en"
}
chosen_lang=lang.get(Language,"en") #if something went wrong turn to english
# workin of above code :
#If the user picks "Hindi" in the sidebar, this line looks inside lang_code_map, 
# finds "Hindi", grabs the value "hi", and saves it into chosen_lang_code.Result:
#  chosen_lang_code becomes "hi".



def advance_story(user_selected_choice,lang_code="en"):
    #Handles sending prompts, JSON parsing, Image generation, and TTS audio.


    #1. handel text first
    try:
        #addin reminder for languages
        language_reminder = f"(Respond strictly using {Language} language for story_text and options, but ALWAYS keep image_prompt and JSON Object keys in English words only. Return pure JSON.)"
        response=st.session_state.gemini_chat.send_message(user_selected_choice + language_reminder)
        raw_text = response.text.strip() #

        parsed_data=json.loads(raw_text) #make the string change to python dictionary

        #now that I created this python dictionary now I will safely safe the key value in the seesion_state

        st.session_state.story_text =parsed_data["story_text"]
        st.session_state.options =parsed_data["options"]

        #storing image_prompt 
        generate_image_prompt=parsed_data["image_prompt"]
        

    except Exception as e:
        print(e)
        st.error("The Story Engine encountered an error parsing JSON. Please try again!")
        return
    
    #2. working for image generation
    #generating MULTI-MEDIA 
    #API calling for image
    try:
        #formating url for pollination AI so no space shuld be in url as space will create error in url
        safe_prompt = urllib.parse.quote(generate_image_prompt)

        pollinations_url = f"https://image.pollinations.ai/prompt/{safe_prompt}"
        

        #verifying if status code is right 200 no error
        img_check = requests.get(pollinations_url, timeout=10) #
        if img_check.status_code==200:
            st.session_state.image_url= pollinations_url

        else:
            st.session_state.image_url= None
            st.toast("Image server is busy, Skipping Visuals....", icon="⚠️")

    except Exception:
        st.session_state.image_url= None
        st.toast("Image server is busy, Skipping Visuals....", icon="⚠️")

    #now working for audio  :D
    # TTS via gtts
    try:
        tts=gTTS(text=st.session_state.story_text, lang=lang_code)

        #save audio temporarily as file
        tts.save("temp_voice.mp3")

        #reading file as streamlite bytes
        with open("temp_voice.mp3","rb") as f:
            st.session_state.audio_bytes= f.read()

        #clean up the file after loading from memory
        if os.path.exists("temp_voice.mp3"):
            os.remove("temp_voice.mp3")
    except Exception:
        st.session_state.audio_bytes= None
        st.error("Audio narration generation failed, skipping sound...", icon="🔊")



#Novel starting button Yay!!!
if not st.session_state.story_text:
   if st.button("Begin you Adventure! 🚀"):
       start_trigger = f"""Start a brand new visual novel adventure. The genre is {Story} and the art style is {Style}.
                        CRITICAL: You must write the 'story_text' and all string items inside the 'options' list entirely in the {Language} language."""
       advance_story(start_trigger,chosen_lang)
       st.rerun()

if st.session_state.story_text:

    if st.session_state.image_url:
        st.image(st.session_state.image_url,caption=f"Visual Style:{Style}") #display image

    st.markdown(f"### 📖 Narrative")
    st.write(st.session_state.story_text) #display text

    if st.session_state.audio_bytes:
        st.audio(st.session_state.audio_bytes,format="audio/mp3")

    st.write("---")
    st.markdown("### 🎛️ Choose your path")

    #choices
    for choice in st.session_state.options:
        if st.button(choice,key=choice):
            advance_story(choice,chosen_lang)
            st.rerun()

       

        