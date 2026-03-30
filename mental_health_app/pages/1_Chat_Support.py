
"""
1_Chat_Support.py - Chat UI Page
Phase 2: Real-time chat with MindBot
"""

import streamlit as st
from utils.auth import require_login, get_session
from app.chatbot import chat, load_chat_history, clear_chat_history
from utils.helpers import format_datetime

# ── PAGE CONFIG ──────────────────────────────────────────────
st.set_page_config(page_title="Chat Support", page_icon="💬", layout="centered")

# ── LOAD CSS ─────────────────────────────────────────────────
with open("assets/style.css") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── AUTH GUARD ───────────────────────────────────────────────
require_login()
user = get_session()
user_id = user["id"]

# ── SESSION STATE ────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state["messages"] = []

if "chat_loaded" not in st.session_state:
    # Load history from DB on first visit
    history = load_chat_history(user_id)
    st.session_state["messages"] = history
    st.session_state["chat_loaded"] = True

# ── SIDEBAR ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### 💬 Chat Support")
    st.caption("Talk to MindBot anytime, 24/7.")
    st.divider()

    st.markdown("**💡 You can talk about:**")
    st.markdown("- 😰 Exam stress & pressure")
    st.markdown("- 😔 Loneliness or homesickness")
    st.markdown("- 😤 Conflicts with roommates")
    st.markdown("- 😴 Sleep & exhaustion")
    st.markdown("- 🌀 Feeling overwhelmed")
    st.divider()

    st.markdown("**🆘 Crisis Helplines**")
    st.markdown("📞 iCall: `9152987821`")
    st.markdown("📞 Vandrevala: `1860-2662-345`")
    st.divider()

    if st.button("🗑️ Clear Chat History", use_container_width=True):
        clear_chat_history(user_id)
        st.session_state["messages"] = []
        st.session_state["chat_loaded"] = False
        st.success("Chat cleared!")
        st.rerun()

# ── HEADER ───────────────────────────────────────────────────
st.title("💬 Chat Support")
st.caption(f"Hi {user['name']}! MindBot is here to listen. Everything is confidential.")
st.divider()

# ── CHAT MESSAGES ─────────────────────────────────────────────
if not st.session_state["messages"]:
    # Welcome message
    st.markdown("""
    <div class="bot-bubble">
        👋 Hey there! I'm <strong>MindBot</strong>, your mental health companion.<br><br>
        I'm here to listen — no judgment, no pressure. Whether you're stressed about 
        exams, feeling lonely, or just having a rough day, you can talk to me.<br><br>
        <em>How are you feeling today?</em> 😊
    </div>
    """, unsafe_allow_html=True)

else:
    for msg in st.session_state["messages"]:
        role = msg["role"]
        content = msg["message"] if "message" in msg else msg.get("content", "")

        if role == "user":
            st.markdown(f"""
            <div class="user-bubble">{content}</div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="bot-bubble">{content}</div>
            """, unsafe_allow_html=True)

# ── QUICK PROMPTS ─────────────────────────────────────────────
if not st.session_state["messages"]:
    st.markdown("#### 💭 Quick starters")
    col1, col2, col3 = st.columns(3)

    quick_prompts = [
        "😰 I'm stressed about exams",
        "😔 I feel lonely on campus",
        "😴 I can't sleep due to anxiety"
    ]

    for i, (col, prompt) in enumerate(zip([col1, col2, col3], quick_prompts)):
        with col:
            if st.button(prompt, use_container_width=True, key=f"quick_{i}"):
                st.session_state["pending_message"] = prompt.split(" ", 1)[1]
                st.rerun()

st.divider()

# ── CHAT INPUT ────────────────────────────────────────────────
with st.form("chat_form", clear_on_submit=True):
    col_input, col_send = st.columns([5, 1])

    with col_input:
        user_input = st.text_input(
            "Message",
            placeholder="Type how you're feeling...",
            label_visibility="collapsed",
            value=st.session_state.pop("pending_message", "")
        )

    with col_send:
        submitted = st.form_submit_button("Send 💬", use_container_width=True, type="primary")

if submitted and user_input.strip():
    with st.spinner("MindBot is thinking..."):
        response = chat(user_id, user_input.strip())

    # Reload history from DB
    st.session_state["messages"] = load_chat_history(user_id)
    st.rerun()

elif submitted and not user_input.strip():
    st.warning("Please type a message first.")

# ── FOOTER ───────────────────────────────────────────────────
st.markdown("""
<div class="mind-footer">
    🧠 MindBot is an AI companion, not a licensed therapist. 
    For serious concerns, please reach out to a professional.
</div>
""", unsafe_allow_html=True)