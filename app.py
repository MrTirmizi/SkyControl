import streamlit as st
import google.generativeai as genai

# 1. Setup the Page
# Change the title and icon at the top of your code
st.set_page_config(page_title="Tira | Your Space to Talk", page_icon="🌙")
st.title("🌙 Tira")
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
