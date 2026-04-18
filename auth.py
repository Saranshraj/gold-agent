import streamlit as st
import requests
import urllib.parse
import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_AUTH_URL  = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USER_URL  = "https://www.googleapis.com/oauth2/v2/userinfo"


def get_login_url():
    params = {
        "client_id":     os.getenv("GOOGLE_CLIENT_ID"),
        "redirect_uri":  os.getenv("REDIRECT_URI", "http://localhost:8501"),
        "response_type": "code",
        "scope":         "openid email profile",
        "access_type":   "offline",
        "prompt":        "select_account",
    }
    return GOOGLE_AUTH_URL + "?" + urllib.parse.urlencode(params)


def exchange_code_for_user(code):
    """Exchange OAuth code → access token → user info."""
    token_resp = requests.post(GOOGLE_TOKEN_URL, data={
        "client_id":     os.getenv("GOOGLE_CLIENT_ID"),
        "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
        "code":          code,
        "grant_type":    "authorization_code",
        "redirect_uri":  os.getenv("REDIRECT_URI", "http://localhost:8501"),
    })
    token_data = token_resp.json()
    if "access_token" not in token_data:
        return None

    user_resp = requests.get(GOOGLE_USER_URL,
        headers={"Authorization": f"Bearer {token_data['access_token']}"})
    return user_resp.json()


def is_paid(email: str) -> bool:
    paid_raw = os.getenv("PAID_EMAILS", "")
    paid_list = [e.strip().lower() for e in paid_raw.split(",") if e.strip()]
    return email.strip().lower() in paid_list


def handle_auth():
    """
    Call at top of every page.
    Returns: (logged_in: bool, user: dict, paid: bool)
    """
    # Step 1: Check if Google just redirected back with a code
    params = st.query_params
    if "code" in params and "user_email" not in st.session_state:
        user = exchange_code_for_user(params["code"])
        if user and "email" in user:
            st.session_state["user_email"]   = user["email"]
            st.session_state["user_name"]    = user.get("name", "")
            st.session_state["user_picture"] = user.get("picture", "")
        st.query_params.clear()
        st.rerun()

    # Step 2: Already logged in via session
    if "user_email" in st.session_state:
        email = st.session_state["user_email"]
        return True, {
            "email":   email,
            "name":    st.session_state.get("user_name", ""),
            "picture": st.session_state.get("user_picture", ""),
        }, is_paid(email)

    return False, {}, False


def logout():
    for k in ["user_email", "user_name", "user_picture"]:
        st.session_state.pop(k, None)
    st.rerun()
