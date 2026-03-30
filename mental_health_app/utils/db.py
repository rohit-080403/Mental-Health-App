"""
utils/db.py
Handles all SQLite database operations — creating tables, inserting and fetching data.
"""

import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()
DB_PATH = os.getenv("DB_PATH", "data/students.db")


def get_connection():
    """Returns a connection to the SQLite database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row  # allows dict-like access
    return conn


def initialize_db():
    """Creates all required tables if they don't already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    # ── Users table ──────────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    UNIQUE NOT NULL,
            email       TEXT    UNIQUE NOT NULL,
            password    TEXT    NOT NULL,
            full_name   TEXT,
            college     TEXT,
            year        TEXT,
            created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ── Mood logs table ───────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mood_logs (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            mood_score  INTEGER NOT NULL,          -- 1 (very bad) to 5 (great)
            mood_label  TEXT,                      -- Happy, Sad, Anxious, etc.
            note        TEXT,                      -- optional journal note
            logged_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # ── Chat history table ────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chat_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            role        TEXT NOT NULL,             -- 'user' or 'assistant'
            message     TEXT NOT NULL,
            sent_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # ── Burnout assessments table ─────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS burnout_assessments (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            sleep_hours     REAL,
            study_hours     REAL,
            social_score    INTEGER,               -- 1–5
            stress_level    INTEGER,               -- 1–10
            missed_classes  INTEGER,
            assignments_done INTEGER,
            risk_level      TEXT,                  -- Low / Medium / High
            assessed_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # ── Peer support table ────────────────────────────────────────
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS peer_support (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL UNIQUE,
            is_helper   INTEGER DEFAULT 0,         -- 0 = seeking help, 1 = offering help
            issues      TEXT,                      -- comma-separated tags
            availability TEXT,
            bio         TEXT,
            registered_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    conn.commit()
    conn.close()
    print("✅ Database initialized successfully.")


# ── Generic helpers ───────────────────────────────────────────────────────────

def fetch_one(query: str, params: tuple = ()):
    conn = get_connection()
    row = conn.execute(query, params).fetchone()
    conn.close()
    return dict(row) if row else None


def fetch_all(query: str, params: tuple = ()):
    conn = get_connection()
    rows = conn.execute(query, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def execute_query(query: str, params: tuple = ()):
    conn = get_connection()
    cursor = conn.execute(query, params)
    conn.commit()
    last_id = cursor.lastrowid
    conn.close()
    return last_id