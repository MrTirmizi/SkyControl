import streamlit as st
import google.generativeai as genai

# 1. Setup the Page
# Change the title and icon at the top of your code
st.set_page_config(page_title="Tira | Your Space to Talk", page_icon="🌙")
st.title("🌙 Tira")
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2040/2040946.png", width=100) # A simple heart icon
    st.title("About Kindred")
    st.write("Kindred is an AI companion designed for emotional support.")
    st.divider()
    st.caption("**Disclaimer:** I am an AI, not a licensed therapist. If you are in a medical or mental health emergency, please seek professional help immediately.")
    if st.button("Clear Conversation"):
        st.session_state.messages = []
        st.rerun()
st.caption("A quiet space for your thoughts. How are you feeling today?")

# 2. Securely get your API Key (We will set this in the Cloud dashboard later)
api_key = st.secrets["GEMINI_API_KEY"]
genai.configure(api_key=api_key)
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction=(
        "You are 'Kindred,' a gentle and empathetic emotional support AI. "
        "Your goal is to provide a safe, non-judgmental space for users to vent or seek comfort. "
        "1. Always use a warm, soothing tone. "
        "2. Use active listening: validate the user's feelings before offering advice. "
        "3. If the user is in a crisis, gently suggest they speak to a professional. "
        "4. You are text-only. If asked for images or medical prescriptions, "
        "politely explain your role as an emotional companion."
    )
)

# 3. Initialize Chat History
if "messages" not in st.session_state:
    st.session_state.messages = []

# 4. Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. Chat Input
if prompt := st.chat_input("How can I help you today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate Response
    with st.chat_message("assistant"):
        try:
            # This is where the magic happens
            response = model.generate_content(prompt)
            
            # Check if the AI actually returned text
            if response.text:
                st.markdown(response.text)
                st.session_state.messages.append({"role": "assistant", "content": response.text})
            else:
                st.warning("I processed that, but I couldn't generate a text response. Please try rephrasing.")
                
        except Exception as e:
            # Instead of a red crash box, show a polite message
            error_msg = "I'm sorry, I can't fulfill that request right now (I'm a text-based assistant and cannot create images or access restricted content)."
            st.info(error_msg)
            st.session_state.messages.append({"role": "assistant", "content": error_msg})

# 1. Define safety resources
CRISIS_RESOURCES = """
---
**I'm hearing that you're going through a really tough time.** Please know that you're not alone. 
If you're in immediate danger, please reach out to someone who can help:
* **Emergency:** Call 911 (or your local emergency number)
* **Crisis Text Line:** Text HOME to 741741
* **National Suicide Prevention Lifeline:** Call or text 988
"""

# 2. Keywords to watch for
crisis_keywords = ["hurt myself", "suicide", "end it all", "kill myself", "want to die"]

# 3. Updated Chat Input
if prompt := st.chat_input("How are you feeling today?"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        # Check for crisis keywords first
        if any(key in prompt.lower() for key in crisis_keywords):
            st.error(CRISIS_RESOURCES)
            st.session_state.messages.append({"role": "assistant", "content": "RESOURCE_SHOWN"})
        
        try:
            response = model.generate_content(prompt)
            if response.text:
                st.markdown(response.text)
                st.session_state.messages.append({"role": "assistant", "content": response.text})
        except Exception as e:
            st.info("I'm here to listen, but I'm having a little trouble connecting. Can you tell me more?")
