"""
auth.py — Session-based authentication for CompeteTrack AI.

Supports multiple user accounts. Credentials are defined below
or can be overridden via environment variables.
"""

import streamlit as st
from datetime import datetime
from utils import get_env


# ──────────────────────  User Accounts  ──────────────────────

USERS = {
    "yasaswini": "teamwork1234",
    "varshini":  "teamwork1234",
    "bhanu":     "teamwork1234",
    "narasimha": "teamwork1234",
    "raviteja":  "ravi",
}


# ──────────────────────  Session Management  ──────────────────────

def is_authenticated() -> bool:
    """Check if the current session is authenticated."""
    return st.session_state.get("authenticated", False)


def get_current_user() -> str:
    """Return the logged-in username, or empty string."""
    return st.session_state.get("auth_user", "")


def logout():
    """Clear authentication state."""
    st.session_state.authenticated = False
    st.session_state.auth_user = None


def get_greeting() -> str:
    """Return a time-based greeting string with the user's name."""
    hour = datetime.now().hour
    if hour < 12:
        period = "Good Morning"
    elif hour < 17:
        period = "Good Afternoon"
    else:
        period = "Good Evening"

    user = get_current_user()
    name = user.capitalize() if user else "User"
    return f"{period}, {name}"


# ──────────────────────  Login Form  ──────────────────────

def require_auth():
    """
    Gate function — call at the top of every page.
    If not authenticated, shows the login form and stops execution.
    Returns True if authenticated.
    """
    if is_authenticated():
        return True

    _show_login_page()
    st.stop()
    return False


def _show_login_page():
    """Render the premium login page — no sidebar, clean full-screen."""
    from theme import get_theme_css, get_current_theme

    # Inject theme CSS
    st.markdown(get_theme_css(), unsafe_allow_html=True)

    t = get_current_theme()

    # ── Hide sidebar, page nav, and header completely on login ──
    st.markdown("""
    <style>
        /* Hide sidebar entirely */
        [data-testid="stSidebar"], 
        section[data-testid="stSidebar"],
        .st-emotion-cache-16788r0 { 
            display: none !important; 
            width: 0 !important;
        }
        /* Hide the sidebar collapse/expand button */
        [data-testid="collapsedControl"] { display: none !important; }
        /* Hide the main header bar */
        header[data-testid="stHeader"] { display: none !important; }
        /* Remove sidebar width from main content */
        .stApp [data-testid="stAppViewBlockContainer"] {
            margin-left: 0 !important;
            width: 100% !important;
        }
        /* Remove top padding so login card is centered vertically */
        .block-container {
            padding-top: 80px !important;
            max-width: 500px !important;
            margin: 0 auto;
        }
    </style>
    """, unsafe_allow_html=True)

    # ── Branding card ──
    st.markdown(f"""
    <div class="login-container">
        <div class="login-card">
            <div class="login-logo">
                <div class="icon">🎯</div>
                <div class="brand">CompeteTrack AI</div>
                <div class="tagline">Product Intelligence Platform</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")

    # ── Login form ──
    with st.form("login_form", clear_on_submit=False):
        st.markdown(f"""
        <p style="font-size: 18px; font-weight: 600; color: {t.text_heading};
           text-align: center; margin-bottom: 4px;">
            Welcome Back Team
        </p>
        <p style="font-size: 13px; color: {t.text_muted};
           text-align: center; margin-bottom: 20px;">
            Please sign in with your credentials
        </p>
        """, unsafe_allow_html=True)

        username = st.text_input(
            "Username",
            placeholder="Enter your name",
            key="login_username",
        )
        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter teamwork password",
            key="login_password",
        )

        st.markdown("")
        submitted = st.form_submit_button(
            "Sign In",
            use_container_width=True,
            type="primary",
        )

        if submitted:
            username_lower = username.strip().lower()
            if username_lower in USERS and password == USERS[username_lower]:
                st.session_state.authenticated = True
                st.session_state.auth_user = username_lower
                st.rerun()
            else:
                st.error("Invalid username or password. Please try again.")

    # Team Hint
    st.markdown(f"""
    <div style="text-align: center; margin-top: 24px; color: {t.text_muted};
         font-size: 11px; opacity: 0.7;">
        Authorized Users: yasaswini, varshini, bhanu, narasimha
    </div>
    """, unsafe_allow_html=True)
