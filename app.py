import streamlit as st
import streamlit_authenticator as stauth
import google.generativeai as genai
import yaml
from yaml.loader import SafeLoader

# --- 1. SETUP & BRAIN ---
st.set_page_config(page_title="Tira", page_icon="🌙")
api_key = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=api_key)
model = genai.GenerativeModel("gemini-2.5-flash")

# --- 2. USER AUTHENTICATION SETUP ---
# In a real app, this 'config.yaml' would hold your users
with open('config.yaml') as file:
    config = yaml.load(file, Loader=SafeLoader)

authenticator = stauth.Authenticate(
    config['credentials'],
    config['cookie']['name'],
    config['cookie']['key'],
    config['cookie']['expiry_days']
)

# --- 3. THE LOGIN PAGE ---
name, authentication_status, username = authenticator.login('main')

if authentication_status == False:
    st.error('Username/password is incorrect')
elif authentication_status == None:
    st.warning('Please enter your username and password')
    # You can add a "Sign Up" button logic here later!

# --- 4. THE PRIVATE ASSET (If logged in) ---
if authentication_status:
    authenticator.logout('Logout', 'sidebar')
    st.write(f'Welcome back, *{name}*')
    
    # Use the username to create a UNIQUE chat history for THIS person
    if f"messages_{username}" not in st.session_state:
        st.session_state[f"messages_{username}"] = []

    # Display only THIS user's history
    for message in st.session_state[f"messages_{username}"]:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat Input logic (same as before, but saving to st.session_state[f"messages_{username}"])
    if prompt := st.chat_input("What's on your mind?"):
        # ... (Insert your AI response logic here) ...

