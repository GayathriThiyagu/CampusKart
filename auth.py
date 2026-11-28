import hashlib
import hmac
import secrets
from database import get_connection

def _hash_password(password, salt=None):
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 240000).hex()
    return f"{salt}${digest}"

def _verify_password(password, stored):
    try:
        salt, digest = stored.split("$", 1)
        candidate = _hash_password(password, salt).split("$", 1)[1]
        return hmac.compare_digest(candidate, digest)
    except ValueError:
        return False

def register_user(name, email, student_id, password):
    email = email.strip().lower()
    with get_connection() as conn:
        try:
            conn.execute(
                "INSERT INTO users(name,email,student_id,password_hash) VALUES(?,?,?,?)",
                (name.strip(), email, student_id.strip(), _hash_password(password))
            )
            return True, "Account created successfully."
        except Exception as exc:
            if "UNIQUE" in str(exc):
                return False, "That email or student ID is already registered."
            return False, "Could not create account. Please try again."

def login_user(email, password):
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
        if row and _verify_password(password, row["password_hash"]):
            return {"id": row["id"], "name": row["name"], "email": row["email"], "role": row["role"]}
    return None

def logout_user():
    import streamlit as st
    st.session_state.user = None
