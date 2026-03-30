"""
Home.py - Main entry point for MindCampus Streamlit App
Phase 1: Landing page with Login / Signup
"""

import streamlit as st
from dotenv import load_dotenv
from utils.db import initialize_db
from utils.auth import login_user, register_user, logout_user
from utils.helpers import validate_email, validate_password

load_dotenv()

# ── PAGE CONFIG ──────────────────────────────────────────────
st.set_page_config(
    page_title="MindCampus",
    page_icon="🧠",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ── LOAD CSS ─────────────────────────────────────────────────
with open("assets/style.css", encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── INIT DATABASE ────────────────────────────────────────────
initialize_db()

# ── SESSION STATE DEFAULTS ───────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state["logged_in"] = False
if "user" not in st.session_state:
    st.session_state["user"] = None
if "full_name" not in st.session_state:
    st.session_state["full_name"] = ""

# ── SIDEBAR ──────────────────────────────────────────────────
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/brain.png", width=80)
    st.title("MindCampus 🧠")
    st.caption("Your mental health companion for college life.")
    st.divider()

    if st.session_state["logged_in"]:
        st.success(f"👋 Welcome, {st.session_state['full_name']}!")
        st.divider()
        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()
    else:
        st.info("Please log in or sign up to continue.")

# ── MAIN CONTENT ─────────────────────────────────────────────
if st.session_state["logged_in"]:
    st.title(f"Hello, {st.session_state['full_name']}! 👋")
    st.subheader("What would you like to do today?")
    st.divider()

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 💬 Chat Support")
        st.write("Talk to our AI chatbot anytime you feel stressed or overwhelmed.")
        st.page_link("pages/1_Chat_Support.py", label="Open Chat →")

    with col2:
        st.markdown("### 📊 Mood Tracker")
        st.write("Log your daily mood and visualize emotional trends over time.")
        st.page_link("pages/2_Mood_Tracker.py", label="Track Mood →")

    with col3:
        st.markdown("### 🔥 Burnout Check")
        st.write("Take a quick assessment to see your burnout risk level.")
        st.page_link("pages/3_Burnout_Check.py", label="Check Now →")

    st.divider()
    col4, col5 = st.columns(2)

    with col4:
        st.markdown("### 🤝 Peer Support")
        st.write("Connect with a trained peer counselor who understands you.")
        st.page_link("pages/4_Peer_Support.py", label="Find a Peer →")

    with col5:
        st.markdown("### 📋 Resources")
        st.write("Campus helplines, national hotlines, and self-help guides.")
        st.page_link("pages/5_Resources.py", label="View Resources →")

# ── LOGIN / SIGNUP FORM ──────────────────────────────────────
else:
    st.title("🧠 MindCampus")
    st.subheader("Mental Health & Stress Management for College Students")
    st.write("A safe space to talk, track, and take control of your wellbeing.")
    st.divider()

    tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])

    # LOGIN TAB
    with tab1:
        st.subheader("Welcome back!")
        username = st.text_input("Username", placeholder="rahul_sharma", key="login_username")
        password = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login", use_container_width=True, type="primary"):
            if not username or not password:
                st.error("Please fill in all fields.")
            else:
                result = login_user(username, password)
                if result["success"]:
                    st.session_state["logged_in"] = True
                    st.session_state["user"] = result["user"]
                    st.session_state["full_name"] = result["user"]["name"]
                    st.success("✅ Logged in successfully!")
                    st.rerun()
                else:
                    st.error(result["error"])

    # SIGNUP TAB
    with tab2:
        st.subheader("Create your account")

        col_a, col_b = st.columns(2)
        with col_a:
            name = st.text_input("Full Name", placeholder="Rahul Sharma")
            email_s = st.text_input("Email", placeholder="you@college.edu", key="signup_email")
            password_s = st.text_input("Password", type="password", key="signup_pass")
        with col_b:
            username_s = st.text_input("Username", placeholder="rahul_sharma", key="signup_username")
            college = st.text_input("College Name", placeholder="MIT, COEP, VIT...")
            year = st.selectbox("Year of Study", [1, 2, 3, 4, 5])

        if st.button("Create Account", use_container_width=True, type="primary"):
            if not all([username_s, name, email_s, password_s, college]):
                st.error("Please fill in all fields.")
            elif not validate_email(email_s):
                st.error("Please enter a valid email address.")
            else:
                valid, msg = validate_password(password_s)
                if not valid:
                    st.error(msg)
                else:
                    result = register_user(username_s, email_s, password_s, name, college, str(year))
                    if result["success"]:
                        st.success("✅ Account created! Please log in.")
                    else:
                        st.error(result["error"])

# ── FOOTER ───────────────────────────────────────────────────
st.divider()
st.caption("🧠 MindCampus • Built with ❤️ for students, by students • Hackathon 2026")