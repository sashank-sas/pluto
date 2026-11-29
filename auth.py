"""
auth.py
Simple, safe accounts for Pluto: email + password sign-up / log-in, and auto-saved journeys.

- Passwords are never stored. Only a salted PBKDF2-SHA256 hash (200,000 rounds) is kept.
- Data lives in a local SQLite file (data/pluto.db). No API keys are ever saved.
"""

import hashlib
import hmac
import os
import re
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "data" / "pluto.db"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
ROUNDS = 200_000


def _db():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.execute(
        """CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            salt BLOB NOT NULL,
            pw_hash BLOB NOT NULL,
            created TEXT NOT NULL,
            journey TEXT,
            updated TEXT
        )"""
    )
    return con


def _hash(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ROUNDS)


def sign_up(email: str, name: str, password: str):
    """Returns (user_dict, None) on success or (None, error_message)."""
    email = (email or "").strip().lower()
    name = (name or "").strip() or email.split("@")[0]
    if not EMAIL_RE.match(email):
        return None, "Please enter a valid email address."
    if len(password or "") < 8:
        return None, "Use a password with at least 8 characters."
    salt = os.urandom(16)
    try:
        with _db() as con:
            cur = con.execute(
                "INSERT INTO users (email, name, salt, pw_hash, created) VALUES (?, ?, ?, ?, ?)",
                (email, name[:60], salt, _hash(password, salt), datetime.now().isoformat(timespec="seconds")),
            )
            return {"id": cur.lastrowid, "email": email, "name": name[:60]}, None
    except sqlite3.IntegrityError:
        return None, "An account with this email already exists. Try logging in."


def log_in(email: str, password: str):
    """Returns (user_dict, None) on success or (None, error_message)."""
    email = (email or "").strip().lower()
    with _db() as con:
        row = con.execute("SELECT id, name, salt, pw_hash FROM users WHERE email = ?", (email,)).fetchone()
    if not row or not hmac.compare_digest(_hash(password or "", row[2]), row[3]):
        return None, "Wrong email or password."
    return {"id": row[0], "email": email, "name": row[1]}, None


def save_journey(user_id: int, journey_json: str):
    with _db() as con:
        con.execute(
            "UPDATE users SET journey = ?, updated = ? WHERE id = ?",
            (journey_json, datetime.now().isoformat(timespec="seconds"), user_id),
        )


def load_saved(user_id: int):
    with _db() as con:
        row = con.execute("SELECT journey, updated FROM users WHERE id = ?", (user_id,)).fetchone()
    return (row[0], row[1]) if row and row[0] else (None, None)
