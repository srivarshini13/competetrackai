"""
ui_components.py — Shared UI components for CompeteTrack AI.

Provides reusable elements used across all pages:
sidebar, headers, metric cards, product selectors, etc.
"""

import os
import streamlit as st
from theme import (
    get_theme_css, get_current_theme, set_theme,
    THEMES, init_theme,
)
from auth import is_authenticated, logout, get_greeting, get_current_user
import db
from utils import format_currency, has_api_key, validate_url, clean_url, truncate, get_env
import scraper


# ──────────────────────  Page Setup  ──────────────────────

def setup_page(title: str = "CompeteTrack AI", icon: str = "🎯",
               layout: str = "wide"):
    """Configure page settings and inject theme CSS. Call first on every page."""
    st.set_page_config(
        page_title=f"{title} — Product Intelligence",
        page_icon=icon,
        layout=layout,
        initial_sidebar_state="expanded",
    )
    init_theme()
    db.init_db()

    # Session defaults
    if "selected_product_id" not in st.session_state:
        st.session_state.selected_product_id = None
    if "insights_cache" not in st.session_state:
        st.session_state.insights_cache = {}

    # Inject theme CSS
    st.markdown(get_theme_css(), unsafe_allow_html=True)


# ──────────────────────  Sidebar  ──────────────────────

def render_sidebar():
    """Render the full application sidebar."""
    t = get_current_theme()

    with st.sidebar:
        # ── Branding ──
        st.markdown(f"""
        <div style="text-align:center; padding: 16px 0 8px 0;">
            <div style="font-size: 40px; margin-bottom: 4px;">🎯</div>
            <div class="sidebar-brand-title">CompeteTrack AI</div>
            <div style="color: {t.text_muted}; font-size: 12px; margin-top: 4px;
                 letter-spacing: 1px; text-transform: uppercase;">
                Product Intelligence
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Show logged-in user with greeting
        if is_authenticated():
            greeting = get_greeting()
            st.markdown(f"""
            <div style="text-align: center; padding: 4px 0 12px 0;">
                <div style="color: {t.text_secondary}; font-size: 13px;
                     font-weight: 500; margin-bottom: 4px;">
                    {greeting}
                </div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("---")

        # ── Add Product Section ──
        st.markdown("### Track New Product")
        new_url = st.text_input(
            "Product URL",
            placeholder="https://www.example.com/product/...",
            label_visibility="collapsed",
            key="sidebar_new_url",
        )

        col_add, col_clear = st.columns(2)
        with col_add:
            add_btn = st.button("Add & Scrape", use_container_width=True,
                                type="primary")
        with col_clear:
            clear_btn = st.button("Clear", use_container_width=True)

        if add_btn and new_url:
            url = clean_url(new_url)
            if not validate_url(url):
                st.error("Invalid URL.")
            else:
                with st.spinner("Scraping product page..."):
                    data = scraper.scrape_product(url)
                if data["success"]:
                    pid = db.add_product(
                        url=url, name=data["name"],
                        brand=data["brand"], image_url=data["image_url"],
                    )
                    db.update_product(pid, name=data["name"],
                                      brand=data["brand"],
                                      image_url=data["image_url"])
                    db.add_snapshot(pid, data["price"],
                                    data["description"], data["features"])
                    st.session_state.selected_product_id = pid
                    st.success(f"**{data['name'] or 'Product'}** added!")
                    st.rerun()
                else:
                    pid = db.add_product(url=url, name=url[:60])
                    st.warning("Scrape partially failed. URL saved.")
                    st.rerun()

        if clear_btn:
            st.session_state.selected_product_id = None
            st.rerun()

        st.markdown("---")

        # ── Product Selector ──
        st.markdown("### Tracked Products")
        products = db.get_all_products()

        if products:
            product_options = {
                f"{p['name'] or p['url'][:40]}  ({format_currency(p.get('latest_price'))})": p["id"]
                for p in products
            }
            selected_label = st.selectbox(
                "Select product",
                options=list(product_options.keys()),
                label_visibility="collapsed",
                key="sidebar_product_selector",
            )
            if selected_label:
                st.session_state.selected_product_id = product_options[selected_label]
        else:
            st.caption("No products yet. Add a URL above to start tracking.")

        st.markdown("---")

        # ── Quick Actions ──
        st.markdown("### Quick Actions")
        if st.button("Rescrape All Products", use_container_width=True):
            if products:
                progress = st.progress(0)
                for i, p in enumerate(products):
                    with st.spinner(f"Scraping {p['name'] or p['url'][:30]}..."):
                        data = scraper.scrape_product(p["url"])
                        if data["success"]:
                            db.update_product(p["id"], name=data["name"],
                                              brand=data["brand"],
                                              image_url=data["image_url"])
                            db.add_snapshot(p["id"], data["price"],
                                            data["description"],
                                            data["features"])
                    progress.progress((i + 1) / len(products))
                st.success(f"Rescraped {len(products)} products!")
                st.rerun()
            else:
                st.info("No products to rescrape.")

        st.markdown("---")

        # ── Theme Switcher ──
        st.markdown("### Theme")
        theme_keys = list(THEMES.keys())
        current_idx = theme_keys.index(st.session_state.get("app_theme", "dark"))

        selected_theme = st.radio(
            "Choose theme",
            options=theme_keys,
            format_func=lambda k: f"{THEMES[k].icon} {THEMES[k].name}",
            index=current_idx,
            label_visibility="collapsed",
            key="theme_radio",
            horizontal=True,
        )
        if selected_theme != st.session_state.get("app_theme"):
            set_theme(selected_theme)
            st.rerun()

        st.markdown("---")


        # ── Logout ──
        if is_authenticated():
            if st.button("Logout", use_container_width=True):
                logout()
                st.rerun()


# ──────────────────────  Reusable Components  ──────────────────────

def section_header(icon: str, title: str):
    """Render a styled section header."""
    st.markdown(
        f'<div class="section-header">'
        f'<span class="icon">{icon}</span>'
        f'<span class="title">{title}</span>'
        f'</div>',
        unsafe_allow_html=True,
    )


def page_header(icon: str, title: str, description: str = ""):
    """Render a page-level header banner."""
    desc_html = (f'<div class="page-desc">{description}</div>'
                 if description else "")
    st.markdown(f"""
    <div class="page-header">
        <div class="page-icon">{icon}</div>
        <div class="page-title">{title}</div>
        {desc_html}
    </div>
    """, unsafe_allow_html=True)


def render_hero():
    """Render the main dashboard hero banner with greeting."""
    t = get_current_theme()
    greeting = get_greeting() if is_authenticated() else ""

    # Build HTML as a plain Python string — avoids nested f-string
    # indentation bug where Streamlit treats indented HTML as a code block
    if greeting:
        greeting_part = (
            '<p style="font-size:16px;color:' + t.text_secondary + ';'
            'margin-bottom:8px;font-weight:500;">' + greeting + ' 👋</p>'
        )
    else:
        greeting_part = ""

    html = (
        '<div class="hero-banner">'
        + greeting_part
        + '<p class="hero-title">CompeteTrack AI</p>'
        '<p class="hero-subtitle">'
        'Real-time competitive product intelligence — track prices, '
        'detect changes, and generate AI-powered insights.'
        '</p>'
        '</div>'
    )
    st.markdown(html, unsafe_allow_html=True)


def render_footer():
    """Render the application footer."""
    st.markdown("""
    <div class="app-footer">
        <span class="brand-text">CompeteTrack AI</span>
        &nbsp;•&nbsp; Product Intelligence Analyzer &nbsp;•&nbsp;
        Built with Streamlit & Python
    </div>
    """, unsafe_allow_html=True)


def empty_state(icon: str, title: str, desc: str):
    """Render an empty state placeholder."""
    st.markdown(f"""
    <div class="empty-state">
        <div class="icon">{icon}</div>
        <div class="title">{title}</div>
        <div class="desc">{desc}</div>
    </div>
    """, unsafe_allow_html=True)


def product_selector(key_suffix: str = "page"):
    """
    Render a product selector and return the selected product dict.
    Returns None if no products exist or none selected.
    """
    products = db.get_all_products()
    if not products:
        empty_state("📦", "No Products Tracked",
                     "Add a product URL in the sidebar to get started.")
        return None

    product_options = {
        f"{p['name'] or p['url'][:50]}  ({format_currency(p.get('latest_price'))})": p["id"]
        for p in products
    }

    selected_label = st.selectbox(
        "Select Product",
        options=list(product_options.keys()),
        key=f"product_select_{key_suffix}",
    )

    if selected_label:
        pid = product_options[selected_label]
        st.session_state.selected_product_id = pid
        return db.get_product(pid)

    return None
