"""
chatbot.py - Claude AI Chatbot Core Logic
Phase 2: Handles conversation, sentiment tagging, DB storage
"""

import os
from anthropic import Anthropic
from dotenv import load_dotenv
from utils.db import execute_query, fetch_all

load_dotenv()

client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

# ── SYSTEM PROMPT ────────────────────────────────────────────
SYSTEM_PROMPT = """
You are MindBot, a warm, empathetic mental health companion for college students.
You are NOT a therapist or doctor — always make this clear when needed.

Your personality:
- Calm, non-judgmental, and caring
- Use simple, friendly language (not clinical)
- Keep responses concise — 3 to 5 sentences max unless the student needs more
- Always validate feelings before giving advice
- Ask one follow-up question at the end to keep the conversation going

Your capabilities:
- Listen to stress, anxiety, loneliness, burnout, academic pressure
- Suggest simple coping strategies (breathing, journaling, breaks)
- Encourage professional help when the situation is serious
- Remind students of campus counseling resources when relevant

Rules:
- NEVER diagnose any mental health condition
- If a student mentions self-harm or suicide, immediately say:
  "I care about you. Please reach out to iCall at 9152987821 or visit your campus counselor right now."
- Never give medical advice
- Always end with warmth and encouragement
"""


def get_sentiment(message: str) -> str:
    """
    Quickly classifies sentiment of a message.
    Returns: 'positive', 'neutral', or 'negative'
    """
    msg = message.lower()
    negative_words = ["sad", "stress", "anxious", "tired", "overwhelmed",
                      "depressed", "lonely", "scared", "hopeless", "fail",
                      "hate", "can't", "worthless", "crying", "panic"]
    positive_words = ["happy", "good", "great", "better", "excited",
                      "grateful", "calm", "hopeful", "proud", "love"]

    neg_count = sum(1 for w in negative_words if w in msg)
    pos_count = sum(1 for w in positive_words if w in msg)

    if neg_count > pos_count:
        return "negative"
    elif pos_count > neg_count:
        return "positive"
    return "neutral"


def save_message(user_id: int, role: str, message: str, sentiment: str = "neutral"):
    """Saves a chat message to the database."""
    execute_query(
        """INSERT INTO chat_history (user_id, role, message, sentiment)
           VALUES (?, ?, ?, ?)""",
        (user_id, role, message, sentiment)
    )


def load_chat_history(user_id: int) -> list:
    """
    Loads last 20 messages for a user from DB.
    Returns list of dicts: [{role, message, sentiment, created_at}]
    """
    return fetch_all(
        """SELECT role, message, sentiment, created_at
           FROM chat_history
           WHERE user_id = ?
           ORDER BY created_at DESC
           LIMIT 20""",
        (user_id,)
    )[::-1]  # reverse to get chronological order


def build_messages_for_api(history: list, new_message: str) -> list:
    """
    Builds the messages array for Claude API from chat history.
    """
    messages = []
    for item in history:
        messages.append({
            "role": item["role"],
            "content": item["message"]
        })
    messages.append({"role": "user", "content": new_message})
    return messages


def chat(user_id: int, user_message: str) -> str:
    """
    Main chat function.
    - Saves user message to DB
    - Calls Claude API
    - Saves assistant response to DB
    - Returns assistant response string
    """
    # Detect sentiment of user message
    sentiment = get_sentiment(user_message)

    # Save user message
    save_message(user_id, "user", user_message, sentiment)

    # Load history for context
    history = load_chat_history(user_id)

    # Build messages for API (exclude the last one we just saved — it's already in history)
    messages = build_messages_for_api(history[:-1], user_message)

    # Call Claude API
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1000,
        system=SYSTEM_PROMPT,
        messages=messages
    )

    assistant_message = response.content[0].text

    # Save assistant response
    save_message(user_id, "assistant", assistant_message, "neutral")

    return assistant_message


def clear_chat_history(user_id: int):
    """Clears all chat history for a user."""
    execute_query(
        "DELETE FROM chat_history WHERE user_id = ?",
        (user_id,)
    )