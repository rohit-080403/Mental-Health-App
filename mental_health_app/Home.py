"""
Home.py — MindCampus entry point.
Handles login / registration and shows the main dashboard after login.
"""

import streamlit as st

# Load custom CSS
with open("assets/style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
from utils.db   import initialize_db
from utils.auth import login_user, register_user
from utils.helpers import show_sidebar_user

# ── Page config (must be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title  = "MindCampus",
    page_icon   = "🧠",
    layout      = "wide",
    initial_sidebar_state = "expanded",
)

# ── Load custom CSS ───────────────────────────────────────────────────────────
def load_css():
    with open("assets/style.css", encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ── Initialize DB on first run ────────────────────────────────────────────────
initialize_db()

# ── Sidebar navigation hint ───────────────────────────────────────────────────
show_sidebar_user()

# ══════════════════════════════════════════════════════════════════════════════
# NOT LOGGED IN → Show Login / Register
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.get("logged_in"):

    col1, col2 = st.columns([1.2, 1], gap="large")

    with col1:
        st.markdown("""
        <div style='padding-top:3rem'>
            <h1 style='font-size:3rem;font-family:Sora,sans-serif;color:#0f172a;line-height:1.2'>
                🧠 MindCampus
            </h1>
            <p style='font-size:1.2rem;color:#475569;margin-top:0.5rem'>
                Your personal mental wellness companion for college life.
            </p>
            <br>
            <div style='display:flex;gap:1rem;flex-wrap:wrap'>
                <div class='card' style='flex:1;min-width:140px'>💬 <b>AI Chat Support</b><br><small>Talk anytime, 24/7</small></div>
                <div class='card' style='flex:1;min-width:140px'>📊 <b>Mood Tracker</b><br><small>Understand your patterns</small></div>
            </div>
            <div style='display:flex;gap:1rem;flex-wrap:wrap;margin-top:0.5rem'>
                <div class='card' style='flex:1;min-width:140px'>🔥 <b>Burnout Predictor</b><br><small>Catch it before it hits</small></div>
                <div class='card' style='flex:1;min-width:140px'>🤝 <b>Peer Support</b><br><small>You're not alone</small></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown("<div style='padding-top:3rem'>", unsafe_allow_html=True)
        tab_login, tab_register = st.tabs(["🔑 Login", "📝 Register"])

        # ── LOGIN ─────────────────────────────────────────────────
        with tab_login:
            with st.form("login_form"):
                st.subheader("Welcome back 👋")
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", use_container_width=True)

            if submitted:
                if not username or not password:
                    st.error("Please fill in all fields.")
                else:
                    result = login_user(username, password)
                    if result["success"]:
                        st.success(f"Welcome back, {st.session_state['full_name'] or username}! 🎉")
                        st.rerun()
                    else:
                        st.error(result["error"])

        # ── REGISTER ──────────────────────────────────────────────
        with tab_register:
            with st.form("register_form"):
                st.subheader("Join MindCampus 🌱")
                full_name = st.text_input("Full Name")
                reg_username = st.text_input("Username")
                email    = st.text_input("Email")
                college  = st.text_input("College / University")
                year     = st.selectbox("Year of Study", ["1st Year", "2nd Year", "3rd Year", "4th Year", "Postgraduate"])
                reg_pass = st.text_input("Password", type="password")
                reg_pass2= st.text_input("Confirm Password", type="password")
                reg_submitted = st.form_submit_button("Create Account", use_container_width=True)

            if reg_submitted:
                if not all([full_name, reg_username, email, college, reg_pass]):
                    st.error("Please fill in all required fields.")
                elif reg_pass != reg_pass2:
                    st.error("Passwords do not match.")
                elif len(reg_pass) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    result = register_user(
                        username  = reg_username,
                        email     = email,
                        password  = reg_pass,
                        full_name = full_name,
                        college   = college,
                        year      = year,
                    )
                    if result["success"]:
                        st.success("Account created! Please login. ✅")
                    else:
                        st.error(result["error"])

        st.markdown("</div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# LOGGED IN → Show Dashboard
# ══════════════════════════════════════════════════════════════════════════════
else:
    name = st.session_state.get("full_name") or st.session_state.get("username")
    st.title(f"Hello, {name} 👋")
    st.caption("How are you feeling today? Navigate using the sidebar.")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("💬 Chat Sessions", "—")
    col2.metric("📊 Mood Logs", "—")
    col3.metric("🔥 Burnout Risk", "—")
    col4.metric("🤝 Peer Matches", "—")

    st.markdown("---")
    st.info("👈 Use the **sidebar** to navigate to Chat Support, Mood Tracker, Burnout Check, Peer Support, or Resources.")

    st.markdown("""
    ### 🗺️ Quick Guide
    | Page | What it does |
    |---|---|
    | 💬 Chat Support | Talk to your AI mental health companion anytime |
    | 📊 Mood Tracker | Log your daily mood and view trends over time |
    | 🔥 Burnout Check | Answer a few questions and get your burnout risk score |
    | 🤝 Peer Support | Connect with fellow students who understand |
    | 📚 Resources | Find campus counseling contacts and helplines |
    """)