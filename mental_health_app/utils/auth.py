"""
utils/auth.py
Handles user registration, login, and session management using bcrypt + Streamlit session state.
"""

import bcrypt
import streamlit as st
from utils.db import fetch_one, execute_query


# ── Password helpers ──────────────────────────────────────────────────────────

def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode(), bcrypt.gensalt()).decode()


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode(), hashed.encode())


# ── Register ──────────────────────────────────────────────────────────────────

def register_user(username: str, email: str, password: str,
                  full_name: str = "", college: str = "", year: str = "") -> dict:
    """
    Creates a new user. Returns {'success': True} or {'success': False, 'error': '...'}.
    """
    if fetch_one("SELECT id FROM users WHERE username = ?", (username,)):
        return {"success": False, "error": "Username already taken."}
    if fetch_one("SELECT id FROM users WHERE email = ?", (email,)):
        return {"success": False, "error": "Email already registered."}

    hashed = hash_password(password)
    execute_query(
        """INSERT INTO users (username, email, password, full_name, college, year)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (username, email, hashed, full_name, college, year)
    )
    return {"success": True}


# ── Login ─────────────────────────────────────────────────────────────────────

def login_user(username: str, password: str) -> dict:
    """
    Verifies credentials. Returns user dict on success or error message on failure.
    """
    user = fetch_one("SELECT * FROM users WHERE username = ?", (username,))
    if not user:
        return {"success": False, "error": "User not found."}
    if not verify_password(password, user["password"]):
        return {"success": False, "error": "Incorrect password."}

    # Store in session
    st.session_state["logged_in"] = True
    st.session_state["user_id"]   = user["id"]
    st.session_state["username"]  = user["username"]
    st.session_state["full_name"] = user["full_name"]
    return {"success": True, "user": user}


# ── Logout ────────────────────────────────────────────────────────────────────

def logout_user():
    for key in ["logged_in", "user_id", "username", "full_name"]:
        st.session_state.pop(key, None)


# ── Guard ─────────────────────────────────────────────────────────────────────

def require_login():
    """Call at the top of any page that needs authentication."""
    if not st.session_state.get("logged_in"):
        st.warning("🔒 Please log in to access this page.")
        st.stop()