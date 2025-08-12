import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import datetime

# Load environment variables
load_dotenv()

# Configure Gemini API
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Create model
model = genai.GenerativeModel("gemini-1.5-flash")

# Set your free-tier daily limit (50 for free tier)
DAILY_LIMIT = 50

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat" not in st.session_state:
    st.session_state.chat = model.start_chat(history=[])
if "usage_count" not in st.session_state:
    st.session_state.usage_count = 0
if "usage_date" not in st.session_state:
    st.session_state.usage_date = datetime.date.today()

# Reset usage count each day
if st.session_state.usage_date != datetime.date.today():
    st.session_state.usage_count = 0
    st.session_state.usage_date = datetime.date.today()

# Streamlit UI settings
st.set_page_config(page_title="Gemini Chatbot", layout="centered")
st.title("💬 Gemini Chatbot")

# Quota warning
remaining = DAILY_LIMIT - st.session_state.usage_count
if remaining <= 5:
    st.warning(f"⚠️ You have {remaining} message(s) left for today before hitting the free-tier limit.")

# Display chat history
for msg in st.session_state.messages:
    role = "You" if msg["role"] == "user" else "Gemini"
    st.markdown(f"**{role}:** {msg['text']}")

# Input form
with st.form(key="chat_form", clear_on_submit=True):
    user_input = st.text_input("You:", placeholder="Type your message here...")
    send_button = st.form_submit_button("Send")

# When user sends a message
if send_button and user_input.strip():
    if st.session_state.usage_count >= DAILY_LIMIT:
        st.error("🚫 You've reached the daily limit for free-tier Gemini API usage.")
    else:
        # Save user message
        st.session_state.messages.append({"role": "user", "text": user_input})

        try:
            response = st.session_state.chat.send_message(user_input)
            bot_reply = response.text
            st.session_state.usage_count += 1
        except Exception as e:
            bot_reply = f"⚠️ Error: {str(e)}"

        # Save bot reply
        st.session_state.messages.append({"role": "assistant", "text": bot_reply})
