import streamlit as st
import google.generativeai as genai
import PIL.Image

# --- THIS MUST BE THE FIRST 'st.' COMMAND ---
st.set_page_config(
    page_title="Viann 2.0",  # This is what the tab text will say
    page_icon="favicon.jpeg", # The exact filename of your image
    layout="centered"        # Optional: 'centered' or 'wide'
)
# ---------------------------------------------

# The rest of your existing code starts down here...
# st.sidebar.title("Settings")
# st.title("Viann 2.0 ⚡")

# --- PASTE YOUR API KEY HERE ---
# Securely access the key from Streamlit Secrets
import os
try:
    genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])
except:
    st.error("Error: API Key not found. Please set it in Streamlit Secrets.")
# -------------------------------

# --- 1. DESIGN SETTINGS (Dark Blue Theme + Blue Bubbles) ---
page_bg_img = """
<style>
/* 1. Main Background */
[data-testid="stAppViewContainer"] {
    background-image: linear-gradient(to right top, #0d0d0d, #1a1a1a, #2c2c2c, #1f1f2e, #0d0d1a);
}

/* 2. Sidebar - FORCE DARK BLUE */
[data-testid="stSidebar"] {
    background-color: #050526 !important;
}

/* 3. Top Header - FORCE DARK BLUE */
header[data-testid="stHeader"] {
    background-color: #050526 !important;
}

/* 4. Bottom Block - FORCE DARK BLUE */
[data-testid="stBottom"] {
    background-color: #050526 !important;
    border-top: 1px solid #3B82F6;
}

/* 5. Input Box - LIGHTER BLUE */
textarea[data-testid="stChatInputTextArea"] {
    color: white !important;
}

/* 6. Remove default padding for custom bubbles */
.stMarkdown {
    padding: 0px;
}
</style>
"""
st.markdown(page_bg_img, unsafe_allow_html=True)

# Initialize Chat
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 2. SIDEBAR ---
with st.sidebar:
    st.title("Settings ⚙️")
    
    mood = st.selectbox("Viann's Mood:", 
        ["Helpful Assistant", "Cyberpunk Hacker", "Sarcastic Friend", "Poet"])
    
    creativity = st.slider("Creativity", 0.0, 1.0, 0.7)
    
    uploaded_image = st.file_uploader("Upload Image 👁️", type=["jpg", "png"])
    if uploaded_image:
        st.image(uploaded_image, caption="Vision Active", use_container_width=True)
        
    if st.button("Clear Chat 🗑️"):
        st.session_state.messages = []
        st.rerun()

# --- 3. HELPER FUNCTION (Makes the Bubbles) ---
def format_message(role, content):
    if role == "user":
        # Blue Bubble for YOU
        return f"""
        <div style="background-color: #172554; color: white; padding: 10px 15px; border-radius: 15px; margin-bottom: 10px; display: inline-block; border: 1px solid #3B82F6;">
            {content}
        </div>
        """
    else:
        # Normal Text for AI
        return content

# --- 4. MAIN CHAT INTERFACE ---
st.title("Viann 2.0 ⚡")
st.caption(f"Mode: {mood}")

# Display History
for message in st.session_state.messages:
    if message["role"] == "user":
        with st.chat_message("user", avatar="😎"):
            st.markdown(format_message("user", message["content"]), unsafe_allow_html=True)
    else:
        with st.chat_message("assistant", avatar="⚡"):
            st.markdown(message["content"])

# --- 5. HANDLING INPUT (THE FIX IS HERE) ---
if prompt := st.chat_input("Type a message..."):
    # 1. Show User Message (Blue Bubble)
    with st.chat_message("user", avatar="😎"):
        st.markdown(format_message("user", prompt), unsafe_allow_html=True)
    st.session_state.messages.append({"role": "user", "content": prompt})

    # AI Setup
    system_prompts = {
        "Helpful Assistant": "You are Viann, a helpful assistant.",
        "Cyberpunk Hacker": "You are Viann, a hacker from 2077. Slang: 'choom', 'preem'.",
        "Sarcastic Friend": "You are Viann, a sarcastic friend.",
        "Poet": "You are Viann, a poet. Rhyme your answers."
    }
    
    model = genai.GenerativeModel(
        "gemini-2.5-flash", 
        system_instruction=system_prompts[mood],
        generation_config={"temperature": creativity}
    )
    
    # 2. Generate and Show AI Message
    try:
        if uploaded_image:
            img = PIL.Image.open(uploaded_image)
            response = model.generate_content([prompt, img])
        else:
            response = model.generate_content(prompt)
            
        # *** THE FIX: We specifically ask for response.text ***
        ai_text = response.text 
        
        with st.chat_message("assistant", avatar="⚡"):
            st.markdown(ai_text)
            
        st.session_state.messages.append({"role": "assistant", "content": ai_text})
        
    except Exception as e:
        st.error(f"Detailed error :{e}")