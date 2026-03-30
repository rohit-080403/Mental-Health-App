"""
utils/helpers.py
Shared utility functions used across the app.
"""

import streamlit as st
from datetime import datetime
import re


def format_datetime(dt_str: str) -> str:
    """Converts DB datetime string to readable format."""
    try:
        dt = datetime.strptime(dt_str, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%b %d, %Y • %I:%M %p")
    except Exception:
        return dt_str


def mood_emoji(score: int) -> str:
    """Returns emoji for mood score 1–5."""
    return {1: "😔", 2: "😟", 3: "😐", 4: "🙂", 5: "😊"}.get(score, "😐")


def risk_color(level: str) -> str:
    """Returns hex color for burnout risk level."""
    return {"Low": "#22c55e", "Medium": "#f59e0b", "High": "#ef4444"}.get(level, "#gray")


def show_sidebar_user():
    """Displays logged-in user info in the sidebar."""
    if st.session_state.get("logged_in"):
        with st.sidebar:
            st.markdown("---")
            st.markdown(f"👤 **{st.session_state.get('full_name', 'Student')}**")
            st.caption(f"@{st.session_state.get('username', '')}")
            if st.button("🚪 Logout", use_container_width=True):
                from utils.auth import logout_user
                logout_user()
                st.rerun()


def validate_email(email: str) -> bool:
    """Validates if the email format is correct."""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password: str) -> tuple:
    """Validates password strength. Returns (is_valid, message)."""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long."
    if not any(c.isupper() for c in password):
        return False, "Password must contain at least one uppercase letter."
    if not any(c.isdigit() for c in password):
        return False, "Password must contain at least one digit."
    return True, "Password is strong!"