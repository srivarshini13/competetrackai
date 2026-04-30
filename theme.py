"""
theme.py — Theme engine for CompeteTrack AI.

Provides three built-in themes (Dark, Light, Ocean) with a complete
CSS generator that adapts all UI elements to the chosen palette.
Theme state persists in st.session_state across page navigations.
"""

from dataclasses import dataclass
from typing import Dict

import streamlit as st


# ──────────────────────  Theme Definitions  ──────────────────────

@dataclass
class ThemeColors:
    """Complete colour palette for a single theme."""
    name: str
    icon: str
    # Backgrounds
    bg_primary: str
    bg_secondary: str
    bg_card: str
    bg_card_end: str
    bg_sidebar: str
    bg_sidebar_end: str
    bg_hero: str
    bg_hero_end: str
    bg_hero_third: str
    # Text
    text_primary: str
    text_secondary: str
    text_muted: str
    text_heading: str
    # Accent
    accent: str
    accent_secondary: str
    accent_tertiary: str
    # Borders
    border_color: str
    border_hover: str
    # Charts
    chart_grid: str
    # Header
    header_bg: str
    # Scrollbar
    scrollbar_thumb: str
    scrollbar_hover: str


THEMES: Dict[str, ThemeColors] = {
    "dark": ThemeColors(
        name="Dark",
        icon="🌙",
        bg_primary="#07070e",
        bg_secondary="#0c0c18",
        bg_card="#13132a",
        bg_card_end="#10101e",
        bg_sidebar="#0a0a16",
        bg_sidebar_end="#0a0a14",
        bg_hero="#1a103a",
        bg_hero_end="#0a1628",
        bg_hero_third="#0f1a3a",
        text_primary="#e8e8f0",
        text_secondary="#a0a4c0",
        text_muted="#6b7090",
        text_heading="#d0d4e8",
        accent="#667eea",
        accent_secondary="#a78bfa",
        accent_tertiary="#f093fb",
        border_color="rgba(102,126,234,0.12)",
        border_hover="rgba(102,126,234,0.35)",
        chart_grid="rgba(102,126,234,0.08)",
        header_bg="rgba(7,7,14,0.85)",
        scrollbar_thumb="rgba(102,126,234,0.2)",
        scrollbar_hover="rgba(102,126,234,0.4)",
    ),
    "light": ThemeColors(
        name="Light",
        icon="☀️",
        bg_primary="#f4f6fb",
        bg_secondary="#eaecf4",
        bg_card="#ffffff",
        bg_card_end="#f7f8fc",
        bg_sidebar="#ffffff",
        bg_sidebar_end="#f0f2f9",
        bg_hero="#ede8ff",
        bg_hero_end="#e8eeff",
        bg_hero_third="#edefff",
        text_primary="#11131f",
        text_secondary="#2e3255",
        text_muted="#5a5f7d",
        text_heading="#1a1d35",
        accent="#4c3fd1",
        accent_secondary="#6c5ce7",
        accent_tertiary="#a855f7",
        border_color="rgba(76,63,209,0.18)",
        border_hover="rgba(76,63,209,0.45)",
        chart_grid="rgba(76,63,209,0.08)",
        header_bg="rgba(244,246,251,0.95)",
        scrollbar_thumb="rgba(76,63,209,0.22)",
        scrollbar_hover="rgba(76,63,209,0.42)",
    ),
    "ocean": ThemeColors(
        name="Ocean",
        icon="🌊",
        bg_primary="#0a192f",
        bg_secondary="#0d1f3c",
        bg_card="#112240",
        bg_card_end="#0e1c36",
        bg_sidebar="#0a192f",
        bg_sidebar_end="#071225",
        bg_hero="#112240",
        bg_hero_end="#0d1f3c",
        bg_hero_third="#0f2038",
        text_primary="#ccd6f6",
        text_secondary="#8892b0",
        text_muted="#5a6a8a",
        text_heading="#e6f1ff",
        accent="#64ffda",
        accent_secondary="#57cbff",
        accent_tertiary="#a78bfa",
        border_color="rgba(100,255,218,0.10)",
        border_hover="rgba(100,255,218,0.30)",
        chart_grid="rgba(100,255,218,0.06)",
        header_bg="rgba(10,25,47,0.88)",
        scrollbar_thumb="rgba(100,255,218,0.15)",
        scrollbar_hover="rgba(100,255,218,0.30)",
    ),
}


# ──────────────────────  State Management  ──────────────────────

def init_theme():
    """Initialise theme in session state if not already set."""
    if "app_theme" not in st.session_state:
        st.session_state.app_theme = "dark"


def get_current_theme() -> ThemeColors:
    """Return the currently active theme palette."""
    init_theme()
    return THEMES.get(st.session_state.app_theme, THEMES["dark"])


def set_theme(theme_key: str):
    """Switch to a different theme."""
    if theme_key in THEMES:
        st.session_state.app_theme = theme_key


# ──────────────────────  CSS Generator  ──────────────────────

def get_theme_css() -> str:
    """Generate complete CSS for the active theme."""
    t = get_current_theme()
    css = f"""
<style>
    /* ── Google Font ── */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* ── Global ── */
    *, .stApp, .stMarkdown, p, span, label, li {{
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }}
    .stApp {{
        background: linear-gradient(160deg, {t.bg_primary} 0%, {t.bg_secondary} 40%, {t.bg_primary} 100%);
        color: {t.text_primary};
    }}

    /* ── Header Bar ── */
    header[data-testid="stHeader"] {{
        background: {t.header_bg};
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        z-index: 999;
    }}

    /* ── Hero Banner ── */
    .hero-banner {{
        background: linear-gradient(135deg, {t.bg_hero} 0%, {t.bg_hero_third} 50%, {t.bg_hero_end} 100%);
        border: 1px solid {t.border_color};
        border-radius: 16px;
        padding: 28px 36px;
        margin-bottom: 28px;
        position: relative;
        overflow: hidden;
    }}
    .hero-banner::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, {t.accent}, {t.accent_secondary}, {t.accent_tertiary}, {t.accent});
        background-size: 200% 100%;
        animation: shimmer 3s ease-in-out infinite;
    }}
    @keyframes shimmer {{
        0%, 100% {{ background-position: 0% 0; }}
        50% {{ background-position: 200% 0; }}
    }}
    .hero-title {{
        font-size: 32px;
        font-weight: 800;
        background: linear-gradient(135deg, {t.accent} 0%, {t.accent_secondary} 50%, {t.accent_tertiary} 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
        letter-spacing: -0.5px;
    }}
    .hero-subtitle {{
        color: {t.text_muted};
        font-size: 15px;
        margin-top: 6px;
        font-weight: 400;
    }}

    /* ── Metric Cards ── */
    [data-testid="stMetric"] {{
        background: linear-gradient(145deg, {t.bg_card} 0%, {t.bg_card_end} 100%);
        border: 1px solid {t.border_color};
        border-radius: 14px;
        padding: 22px 16px;
        transition: all 0.3s cubic-bezier(0.4,0,0.2,1);
        box-shadow: 0 4px 20px rgba(0,0,0,0.15);
        overflow: visible;
    }}
    [data-testid="stMetric"]:hover {{
        border-color: {t.border_hover};
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.2);
    }}
    [data-testid="stMetricValue"] {{
        font-size: 26px !important;
        font-weight: 700 !important;
        color: {t.text_primary} !important;
        white-space: nowrap;
    }}
    [data-testid="stMetricLabel"] {{
        font-size: 11px !important;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        color: {t.text_muted} !important;
        font-weight: 600 !important;
        white-space: nowrap;
        overflow: visible !important;
        text-overflow: unset !important;
    }}
    [data-testid="stMetricLabel"] > div,
    [data-testid="stMetricLabel"] p {{
        overflow: visible !important;
        text-overflow: unset !important;
        white-space: nowrap !important;
    }}
    [data-testid="stMetricDelta"] > div {{
        font-weight: 600 !important;
        font-size: 12px !important;
    }}

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {t.bg_sidebar} 0%, {t.bg_sidebar_end} 100%);
        border-right: 1px solid {t.border_color};
    }}
    [data-testid="stSidebar"] [data-testid="stMarkdown"] h3 {{
        color: {t.accent_secondary};
        font-size: 13px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 700;
        margin-top: 24px;
    }}

    /* Sidebar brand title — solid gradient text */
    .sidebar-brand-title {{
        font-size: 20px !important;
        font-weight: 800 !important;
        color: {t.accent} !important;
        background: linear-gradient(135deg, {t.accent}, {t.accent_secondary}) !important;
        -webkit-background-clip: text !important;
        background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
        display: block;
    }}

    /* Keep sidebar nav rows stable and rename first item to Dashboard */
    [data-testid="stSidebarNav"] ul li a {{
        overflow: visible !important;
        display: flex !important;
        align-items: center !important;
        min-height: 2.1rem !important;
    }}
    [data-testid="stSidebarNav"] ul li:first-child a {{
        position: relative !important;
    }}
    [data-testid="stSidebarNav"] ul li:first-child a span {{
        visibility: hidden !important;
    }}
    [data-testid="stSidebarNav"] ul li:first-child a::before {{
        content: "Dashboard";
        color: {t.text_primary} !important;
        font-size: 16px !important;
        font-weight: 500 !important;
        line-height: 1.4 !important;
        display: inline-block !important;
        white-space: nowrap !important;
    }}

    /* Multipage nav: space under sidebar chrome so first item is fully visible */
    [data-testid="stSidebarNav"] {{
        padding-top: 6px !important;
        position: relative;
        z-index: 1;
    }}


    /* Fix sidebar selectbox / dropdown z-index */
    [data-testid="stSidebar"] [data-baseweb="select"] {{
        z-index: 9999 !important;
    }}
    [data-testid="stSidebar"] [data-baseweb="popover"] {{
        z-index: 99999 !important;
    }}

    /* ── Section Headers ── */
    .section-header {{
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 32px 0 18px 0;
        padding-bottom: 12px;
        border-bottom: 1px solid {t.border_color};
    }}
    .section-header .icon {{
        font-size: 22px;
    }}
    .section-header .title {{
        font-size: 20px;
        font-weight: 700;
        color: {t.text_heading};
        letter-spacing: -0.3px;
    }}

    /* ── Glass Cards ── */
    .glass-card {{
        background: linear-gradient(145deg, {t.bg_card} 0%, {t.bg_card_end} 100%);
        border: 1px solid {t.border_color};
        border-radius: 14px;
        padding: 24px;
        margin-bottom: 16px;
        box-shadow: 0 4px 24px rgba(0,0,0,0.12);
        transition: border-color 0.3s ease;
    }}
    .glass-card:hover {{
        border-color: {t.border_hover};
    }}

    /* ── Change Badges ── */
    .change-badge {{
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 13px;
        font-weight: 600;
        margin: 3px 4px 3px 0;
    }}
    .badge-increase {{
        background: rgba(255,82,82,0.12);
        color: #ff5252;
        border: 1px solid rgba(255,82,82,0.2);
    }}
    .badge-decrease {{
        background: rgba(0,200,83,0.12);
        color: #00c853;
        border: 1px solid rgba(0,200,83,0.2);
    }}
    .badge-added {{
        background: rgba(0,210,255,0.12);
        color: #00d2ff;
        border: 1px solid rgba(0,210,255,0.2);
    }}
    .badge-removed {{
        background: rgba(255,171,0,0.12);
        color: #ffab00;
        border: 1px solid rgba(255,171,0,0.2);
    }}
    .badge-neutral {{
        background: rgba(160,160,180,0.10);
        color: {t.text_secondary};
        border: 1px solid rgba(160,160,180,0.15);
    }}

    /* ── Product Elements ── */
    .product-name {{
        font-size: 16px;
        font-weight: 600;
        color: {t.text_heading};
    }}
    .product-brand {{
        font-size: 13px;
        color: {t.text_muted};
        margin-top: 2px;
    }}
    .product-price {{
        font-size: 22px;
        font-weight: 700;
        background: linear-gradient(135deg, {t.accent}, {t.accent_secondary});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}

    /* ── AI Insight Box ── */
    .insight-box {{
        background: linear-gradient(145deg, {t.bg_card} 0%, {t.bg_card_end} 100%);
        border: 1px solid {t.border_color};
        border-left: 4px solid {t.accent};
        border-radius: 12px;
        padding: 20px 24px;
        margin: 12px 0;
        line-height: 1.7;
        color: {t.text_primary};
    }}

    /* ── Buttons ── */
    .stButton > button {{
        border-radius: 10px;
        font-weight: 600;
        font-size: 13px;
        padding: 8px 16px;
        transition: all 0.3s ease;
        border: 1px solid {t.border_color};
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        min-height: 42px;
    }}
    .stButton > button:hover {{
        box-shadow: 0 4px 20px rgba(0,0,0,0.2);
        transform: translateY(-1px);
    }}

    /* ── Tabs ── */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        background: rgba(0,0,0,0.15);
        border-radius: 12px;
        padding: 4px;
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 10px;
        font-weight: 600;
        font-size: 14px;
        letter-spacing: 0.3px;
        color: {t.text_secondary};
    }}

    /* ── Empty State ── */
    .empty-state {{
        text-align: center;
        padding: 60px 40px;
        color: {t.text_muted};
    }}
    .empty-state .icon {{
        font-size: 56px;
        margin-bottom: 16px;
    }}
    .empty-state .title {{
        font-size: 20px;
        font-weight: 600;
        color: {t.text_secondary};
        margin-bottom: 8px;
    }}
    .empty-state .desc {{
        font-size: 14px;
        color: {t.text_muted};
    }}

    /* ── Scrollbar ── */
    ::-webkit-scrollbar {{ width: 6px; }}
    ::-webkit-scrollbar-track {{ background: transparent; }}
    ::-webkit-scrollbar-thumb {{
        background: {t.scrollbar_thumb};
        border-radius: 3px;
    }}
    ::-webkit-scrollbar-thumb:hover {{
        background: {t.scrollbar_hover};
    }}

    /* ── DataFrames ── */
    [data-testid="stDataFrame"] {{
        border-radius: 12px;
        overflow: auto;
    }}
    [data-testid="stDataFrame"] table {{
        width: 100%;
        table-layout: auto !important;
    }}
    [data-testid="stDataFrame"] th {{
        white-space: nowrap !important;
        padding: 8px 12px !important;
        font-size: 13px !important;
        font-weight: 600 !important;
        color: {t.text_secondary} !important;
        min-width: 100px;
    }}
    [data-testid="stDataFrame"] td {{
        padding: 8px 12px !important;
        font-size: 13px !important;
        white-space: nowrap;
    }}
    [data-testid="stDataFrame"] [role="columnheader"] {{
        overflow: visible !important;
        text-overflow: unset !important;
        white-space: nowrap !important;
        min-width: 120px !important;
    }}
    [data-testid="stDataFrame"] canvas + div {{
        z-index: 10;
    }}
    .dvn-scroller {{
        overflow: auto !important;
    }}

    /* ── Expander ── */
    [data-testid="stExpander"] {{
        background: {t.bg_card};
        border: 1px solid {t.border_color};
        border-radius: 12px;
    }}

    /* ── Selectbox / Dropdown Fix ── */
    [data-baseweb="select"] {{
        z-index: 100 !important;
    }}
    [data-baseweb="popover"] {{
        z-index: 10000 !important;
    }}
    [data-baseweb="menu"] {{
        background: {t.bg_card} !important;
        border: 1px solid {t.border_color} !important;
        border-radius: 10px !important;
    }}

    /* ── Text Input ── */
    [data-testid="stTextInput"] input {{
        background: {t.bg_card} !important;
        color: {t.text_primary} !important;
        border: 1px solid {t.border_color} !important;
        border-radius: 10px !important;
    }}
    [data-testid="stTextInput"] input:focus {{
        border-color: {t.accent} !important;
        box-shadow: 0 0 0 1px {t.accent} !important;
    }}

    /* ── Login Specific ── */
    .login-container {{
        max-width: 440px;
        margin: 0 auto;
        padding: 40px 0;
    }}
    .login-card {{
        background: linear-gradient(145deg, {t.bg_card} 0%, {t.bg_card_end} 100%);
        border: 1px solid {t.border_color};
        border-radius: 20px;
        padding: 40px 36px;
        box-shadow: 0 8px 40px rgba(0,0,0,0.25);
        position: relative;
        overflow: hidden;
    }}
    .login-card::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, {t.accent}, {t.accent_secondary}, {t.accent_tertiary}, {t.accent});
        background-size: 200% 100%;
        animation: shimmer 3s ease-in-out infinite;
    }}
    .login-logo {{
        text-align: center;
        margin-bottom: 28px;
    }}
    .login-logo .icon {{
        font-size: 48px;
        margin-bottom: 8px;
    }}
    .login-logo .brand {{
        font-size: 24px;
        font-weight: 800;
        background: linear-gradient(135deg, {t.accent}, {t.accent_secondary});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }}
    .login-logo .tagline {{
        font-size: 13px;
        color: {t.text_muted};
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 1.5px;
    }}

    /* ── Page Header ── */
    .page-header {{
        background: linear-gradient(135deg, {t.bg_hero} 0%, {t.bg_hero_end} 100%);
        border: 1px solid {t.border_color};
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }}
    .page-header::before {{
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, {t.accent}, {t.accent_secondary});
    }}
    .page-header .page-icon {{
        font-size: 28px;
        margin-bottom: 4px;
    }}
    .page-header .page-title {{
        font-size: 26px;
        font-weight: 800;
        background: linear-gradient(135deg, {t.accent}, {t.accent_secondary});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0;
    }}
    .page-header .page-desc {{
        color: {t.text_muted};
        font-size: 14px;
        margin-top: 4px;
    }}

    /* ── Footer ── */
    .app-footer {{
        text-align: center;
        padding: 24px 0;
        color: {t.text_muted};
        font-size: 13px;
        margin-top: 40px;
        border-top: 1px solid {t.border_color};
    }}
    .app-footer .brand-text {{
        background: linear-gradient(135deg, {t.accent}, {t.accent_secondary});
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 700;
    }}

    /* ── Theme Selector Buttons ── */
    .theme-btn {{
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 6px 14px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s ease;
        border: 1px solid {t.border_color};
        margin: 2px;
    }}
    .theme-btn:hover {{
        border-color: {t.accent};
    }}
    .theme-btn-active {{
        border-color: {t.accent} !important;
        background: {t.bg_card} !important;
        box-shadow: 0 0 12px rgba(0,0,0,0.15);
    }}

    /* ── Hide Streamlit Branding ── */
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; }}

    /* ── Fix Material Icon Text Rendering ── */
    /* Load Material Symbols so icon names don't show as raw text */
    @import url('https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL,GRAD@24,400,0,0');

    /* Sidebar collapse/expand button — hide fallback text */
    [data-testid="collapsedControl"] button {{
        font-size: 0 !important;
        line-height: 0 !important;
        overflow: hidden !important;
    }}
    [data-testid="collapsedControl"] button span {{
        font-size: 24px !important;
        font-family: 'Material Symbols Rounded' !important;
    }}
    /* Fallback: fully hide the raw icon-name text if font fails */
    [data-testid="collapsedControl"] button [data-testid="stIconMaterial"],
    [data-testid="collapsedControl"] span[class*="material"] {{
        font-size: 24px !important;
        font-family: 'Material Symbols Rounded' !important;
    }}

    /* Expander arrow icon fix */
    [data-testid="stExpander"] summary span[data-testid="stIconMaterial"],
    [data-testid="stExpander"] details summary span {{
        font-family: 'Material Symbols Rounded' !important;
        font-size: 20px !important;
    }}

    /* Generic: any element using Material Symbols that renders as text */
    .material-symbols-rounded,
    span[data-testid="stIconMaterial"] {{
        font-family: 'Material Symbols Rounded' !important;
        font-feature-settings: 'liga';
        -webkit-font-feature-settings: 'liga';
    }}

    /* Last resort: if icon font still fails, hide the collapse control text */
    [data-testid="collapsedControl"] {{
        width: 36px !important;
        height: 36px !important;
        overflow: hidden !important;
    }}

</style>
"""
    # Append Light-theme-specific CSS as a separate block (avoids nested f-string issues)
    if t.name == "Light":
        css += """
<style>
    /* ══════════════════════════════════════════════
       LIGHT THEME — Full Visibility Overrides
       All UI elements get dark-on-light treatment
       ══════════════════════════════════════════════ */

    /* Global text */
    .stApp { color: #11131f !important; }
    .stMarkdown, .stMarkdown p, .stMarkdown div,
    .stMarkdown span, .stMarkdown li { color: #11131f !important; }

    /* Sidebar — full visibility */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #ffffff 0%, #f0f2f9 100%) !important;
        border-right: 1px solid rgba(76,63,209,0.18) !important;
    }
    [data-testid="stSidebar"] * { color: #11131f !important; }
    [data-testid="stSidebar"] .stMarkdown h3 { color: #4c3fd1 !important; }
    [data-testid="stSidebar"] hr { border-color: rgba(76,63,209,0.15) !important; }
    [data-testid="stSidebar"] .stCaption { color: #5a5f7d !important; }

    /* Sidebar Nav links */
    [data-testid="stSidebarNav"] a span { color: #2e3255 !important; }
    [data-testid="stSidebarNav"] a:hover span { color: #4c3fd1 !important; }
    [data-testid="stSidebarNav"] [aria-selected="true"] span { color: #4c3fd1 !important; }
    [data-testid="stSidebarNav"] ul li:first-child a::before { color: #2e3255 !important; }
    [data-testid="stSidebarNav"] ul li:first-child a:hover::before { color: #4c3fd1 !important; }

    /* Buttons — dark text on light background */
    .stButton > button {
        background: #ffffff !important;
        color: #2e3255 !important;
        border: 1.5px solid rgba(76,63,209,0.35) !important;
    }
    .stButton > button:hover {
        background: #ede8ff !important;
        color: #4c3fd1 !important;
        border-color: #4c3fd1 !important;
    }
    /* Primary button */
    .stButton > button[kind="primary"],
    [data-testid="stFormSubmitButton"] > button {
        background: linear-gradient(135deg, #4c3fd1, #6c5ce7) !important;
        color: #ffffff !important;
        border: none !important;
    }
    .stButton > button[kind="primary"]:hover,
    [data-testid="stFormSubmitButton"] > button:hover {
        background: linear-gradient(135deg, #3d31b8, #5b4ed0) !important;
        color: #ffffff !important;
    }

    /* Metric cards */
    [data-testid="stMetricLabel"] > div { color: #5a5f7d !important; }
    [data-testid="stMetricValue"] > div { color: #11131f !important; }
    [data-testid="stMetricDelta"] > div { color: #5a5f7d !important; }

    /* Text inputs */
    [data-testid="stTextInput"] input {
        background: #ffffff !important;
        color: #11131f !important;
        border: 1.5px solid rgba(76,63,209,0.30) !important;
    }
    [data-testid="stTextInput"] label { color: #2e3255 !important; }

    /* Selectbox / dropdown */
    [data-baseweb="select"] > div {
        background: #ffffff !important;
        color: #11131f !important;
        border: 1.5px solid rgba(76,63,209,0.30) !important;
    }
    [data-baseweb="select"] [data-testid="stMarkdown"] { color: #11131f !important; }
    [data-baseweb="menu"] {
        background: #ffffff !important;
        color: #11131f !important;
    }
    [data-baseweb="menu"] li { color: #11131f !important; }
    [data-baseweb="menu"] li:hover { background: #ede8ff !important; }

    /* Radio buttons */
    .stRadio label { color: #2e3255 !important; }
    .stRadio [data-testid="stMarkdown"] p { color: #2e3255 !important; }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] { background: rgba(76,63,209,0.07) !important; }
    .stTabs [data-baseweb="tab"] { color: #5a5f7d !important; }
    .stTabs [aria-selected="true"] { color: #4c3fd1 !important; }

    /* Expander */
    [data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid rgba(76,63,209,0.18) !important;
    }
    [data-testid="stExpander"] summary,
    [data-testid="stExpander"] summary p { color: #2e3255 !important; }

    /* DataFrames */
    [data-testid="stDataFrame"] td { color: #2e3255 !important; }
    [data-testid="stDataFrame"] th { color: #5a5f7d !important; }

    /* Captions / small text */
    .stCaption, .stCaption p { color: #5a5f7d !important; }

    /* Info / warning / error boxes */
    .stAlert { color: #11131f !important; }

    /* Change badges — accessible on light bg */
    .badge-increase { color: #b71c1c !important; background: rgba(183,28,28,0.09) !important; border-color: rgba(183,28,28,0.2) !important; }
    .badge-decrease { color: #1b5e20 !important; background: rgba(27,94,32,0.09) !important; border-color: rgba(27,94,32,0.2) !important; }
    .badge-added    { color: #01579b !important; background: rgba(1,87,155,0.09) !important; border-color: rgba(1,87,155,0.2) !important; }
    .badge-removed  { color: #bf360c !important; background: rgba(191,54,12,0.09) !important; border-color: rgba(191,54,12,0.2) !important; }
    .badge-neutral  { color: #37474f !important; background: rgba(55,71,79,0.09) !important; border-color: rgba(55,71,79,0.2) !important; }

    /* Glass cards */
    .glass-card {
        background: #ffffff !important;
        border: 1px solid rgba(76,63,209,0.15) !important;
        box-shadow: 0 2px 16px rgba(76,63,209,0.07) !important;
    }
    .glass-card * { color: #11131f; }

    /* Section header */
    .section-header .title { color: #1a1d35 !important; }
    .section-header { border-color: rgba(76,63,209,0.18) !important; }

    /* Page header */
    .page-header {
        background: linear-gradient(135deg, #ede8ff 0%, #e8eeff 100%) !important;
        border-color: rgba(76,63,209,0.20) !important;
    }

    /* Footer */
    .app-footer { color: #5a5f7d !important; border-color: rgba(76,63,209,0.15) !important; }

    /* Spinner / progress */
    .stProgress > div > div { background: #4c3fd1 !important; }
</style>
"""
    return css



def get_plotly_template(theme: ThemeColors = None):
    """Return Plotly layout defaults for the active theme."""
    t = theme or get_current_theme()
    return dict(
        template="plotly_dark" if t.name != "Light" else "plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter", color=t.text_secondary),
    )
