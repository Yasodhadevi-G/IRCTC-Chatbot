import streamlit as st
from google import genai
import time

# ── CONFIG ────────────────────────────────────────────────
st.set_page_config(page_title="IRCTC AI", page_icon="🚆", layout="wide")

# ── API KEY ───────────────────────────────────────────────
API_KEY = "AIzaSyD2dTxpYUlrvVbpIEG_d3t9J0s-a5dST_c"
client = genai.Client(api_key=API_KEY)

# ── CSS (FULL VISIBILITY + CHATGPT STYLE) ─────────────────
st.markdown("""
<style>

/* Background */
.stApp {
    background: #0f172a !important;
    color: #ffffff !important;
}

/* Force text visibility */
* {
    color: #ffffff !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #020617 !important;
}

/* Chat bubbles */
[data-testid="stChatMessageUser"] .stChatMessageContent {
    background: #2563eb !important;
    border-radius: 15px;
    font-size: 16px;
}

[data-testid="stChatMessageAssistant"] .stChatMessageContent {
    background: rgba(255,255,255,0.2) !important;
    border-radius: 15px;
    font-size: 16px;
}

/* Input */
textarea {
    color: #ffffff !important;
    font-size: 16px !important;
}

textarea::placeholder {
    color: #ffffff !important;
    opacity: 0.7;
}

/* Input box */
.stChatInputContainer {
    background: rgba(255,255,255,0.1) !important;
    border: 1px solid rgba(255,255,255,0.3);
}

/* Buttons */
button {
    background: #2563eb !important;
    color: white !important;
    border-radius: 8px;
}

</style>
""", unsafe_allow_html=True)

# ── SIDEBAR CHAT HISTORY ──────────────────────────────────
st.sidebar.title("💬 Chats")

if "chats" not in st.session_state:
    st.session_state.chats = {"Chat 1": []}
    st.session_state.current = "Chat 1"

# New Chat
if st.sidebar.button("➕ New Chat"):
    name = f"Chat {len(st.session_state.chats) + 1}"
    st.session_state.chats[name] = []
    st.session_state.current = name

# Show chats
for name in st.session_state.chats:
    if st.sidebar.button(name):
        st.session_state.current = name

# Delete chat
if st.sidebar.button("🗑 Delete Chat"):
    del st.session_state.chats[st.session_state.current]
    if not st.session_state.chats:
        st.session_state.chats = {"Chat 1": []}
    st.session_state.current = list(st.session_state.chats.keys())[0]

# Clear chat
if st.sidebar.button("🧹 Clear Messages"):
    st.session_state.chats[st.session_state.current] = []

messages = st.session_state.chats[st.session_state.current]

# ── HEADER ───────────────────────────────────────────────
st.title("🚆 IRCTC AI Assistant")

# ── KNOWLEDGE BASE ───────────────────────────────────────
try:
    with open("irctc document.txt", "r", encoding="utf-8") as f:
        kb = f.read()
except:
    kb = "IRCTC help for booking, refund, cancellation."

SYSTEM_PROMPT = f"""
You are an IRCTC support agent.
Answer politely using this:
{kb}
"""

# ── WELCOME ──────────────────────────────────────────────
if not messages:
    st.chat_message("assistant").markdown(
        "👋 Welcome! Ask me about booking, refund, PNR, Tatkal etc."
    )

# ── DISPLAY MESSAGES ─────────────────────────────────────
for msg in messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── INPUT ────────────────────────────────────────────────
user_input = st.chat_input("💬 Ask your question...")

# ── FUNCTION: STREAM TEXT ─────────────────────────────────
def stream_text(text):
    placeholder = st.empty()
    full = ""
    for word in text.split():
        full += word + " "
        placeholder.markdown(full)
        time.sleep(0.02)
    return full

# ── CHAT LOGIC ───────────────────────────────────────────
if user_input:
    messages.append({"role": "user", "content": user_input})
    st.chat_message("user").markdown(user_input)

    # Build prompt
    history = ""
    for msg in messages:
        role = "User" if msg["role"] == "user" else "Assistant"
        history += f"{role}: {msg['content']}\n"

    prompt = f"{SYSTEM_PROMPT}\n\n{history}\nAssistant:"

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt
                )
                reply = response.text.strip()
            except Exception as e:
                reply = f"❌ Error: {str(e)}"

        # STREAM EFFECT
        final_text = stream_text(reply)

        # Copy button
        if st.button("📋 Copy"):
            st.write("Copied!")

        # Regenerate
        if st.button("🔄 Regenerate"):
            st.rerun()

    messages.append({"role": "assistant", "content": final_text})

# ── FOOTER ───────────────────────────────────────────────
st.markdown("---")
st.caption("🚆 IRCTC AI · ChatGPT Style")
