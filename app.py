"""
app.py — CompeteTrack AI: Product Intelligence Analyzer

Main entry point and Dashboard home page.
Uses Streamlit multi-page architecture for navigation.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# Local modules
import db
from ui_components import (
    setup_page, render_sidebar, render_hero, render_footer,
    section_header, empty_state,
)
from auth import require_auth
from theme import get_current_theme, get_plotly_template
from utils import format_currency, format_price_change, truncate


# ─────────────────────────────────────────────────────────────────
# Page Config & Auth
# ─────────────────────────────────────────────────────────────────

setup_page(title="Dashboard", icon="🎯")
require_auth()
render_sidebar()


# ─────────────────────────────────────────────────────────────────
# Hero Banner
# ─────────────────────────────────────────────────────────────────

render_hero()

t = get_current_theme()


# ─────────────────────────────────────────────────────────────────
# Dashboard Metrics
# ─────────────────────────────────────────────────────────────────

products = db.get_all_products()
total_products = len(products)
prices = [p["latest_price"] for p in products if p.get("latest_price")]
avg_price = sum(prices) / len(prices) if prices else 0

# Count recent price changes
change_count = 0
for p in products:
    latest = db.get_latest_snapshot(p["id"])
    prev = db.get_previous_snapshot(p["id"])
    if latest and prev and latest.get("price") != prev.get("price"):
        change_count += 1

total_snapshots = sum(p.get("snapshot_count", 0) for p in products)

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Products", total_products)
with col2:
    st.metric("Avg Price", format_currency(avg_price) if prices else "N/A")
with col3:
    st.metric("Changes", change_count,
              delta=f"{total_products} tracked" if change_count else None)
with col4:
    st.metric("Snapshots", total_snapshots)


# ─────────────────────────────────────────────────────────────────
# Products Table
# ─────────────────────────────────────────────────────────────────

section_header("📦", "Tracked Products")

if not products:
    empty_state("📦", "No products tracked yet",
                "Enter a competitor product URL in the sidebar to start tracking.")
else:
    # Build DataFrame
    table_data = []
    for p in products:
        latest = db.get_latest_snapshot(p["id"])
        prev = db.get_previous_snapshot(p["id"])
        price_delta = ""
        if latest and prev and latest.get("price") and prev.get("price"):
            price_delta = format_price_change(prev["price"], latest["price"])

        table_data.append({
            "ID": p["id"],
            "Product": p["name"] or "Unknown",
            "Brand": p["brand"] or "—",
            "Current Price": format_currency(p.get("latest_price")),
            "Price Change": price_delta or "—",
            "Snapshots": p.get("snapshot_count", 0),
            "Last Scraped": (p.get("last_scraped_at") or "Never")[:19],
        })

    df = pd.DataFrame(table_data)

    st.dataframe(
        df.set_index("ID"),
        use_container_width=True,
        height=min(400, 60 + len(table_data) * 38),
        column_config={
            "Product": st.column_config.TextColumn("Product", width="large"),
            "Brand": st.column_config.TextColumn("Brand", width="medium"),
            "Current Price": st.column_config.TextColumn("Current Price", width="medium"),
            "Price Change": st.column_config.TextColumn("Price Change", width="medium"),
            "Snapshots": st.column_config.NumberColumn("Snapshots", width="small"),
            "Last Scraped": st.column_config.TextColumn("Last Scraped", width="medium"),
        },
    )

    # Product action row
    col_sel, col_scrape, col_del = st.columns([3, 1.2, 1])
    with col_sel:
        selected_id = st.selectbox(
            "Choose product for details:",
            options=[p["id"] for p in products],
            format_func=lambda pid: next(
                (p["name"] or p["url"][:50] for p in products if p["id"] == pid),
                str(pid)
            ),
            key="dashboard_product_select",
        )
        if selected_id:
            st.session_state.selected_product_id = selected_id

    with col_scrape:
        if st.button("Rescrape", use_container_width=True):
            if st.session_state.selected_product_id:
                import scraper
                prod = db.get_product(st.session_state.selected_product_id)
                if prod:
                    with st.spinner("Scraping..."):
                        data = scraper.scrape_product(prod["url"])
                        if data["success"]:
                            db.update_product(prod["id"], name=data["name"],
                                              brand=data["brand"],
                                              image_url=data["image_url"])
                            db.add_snapshot(prod["id"], data["price"],
                                            data["description"],
                                            data["features"])
                            st.success("Rescraped successfully!")
                            st.rerun()
                        else:
                            st.error(f"Scrape failed: {data.get('error')}")

    with col_del:
        if st.button("Delete", use_container_width=True):
            if st.session_state.selected_product_id:
                db.delete_product(st.session_state.selected_product_id)
                st.session_state.selected_product_id = None
                st.success("Product deleted.")
                st.rerun()


# ─────────────────────────────────────────────────────────────────
# Product Detail Preview
# ─────────────────────────────────────────────────────────────────

if st.session_state.selected_product_id and products:
    product = db.get_product(st.session_state.selected_product_id)

    if product:
        st.markdown("---")
        section_header("📋", f"Product Detail — {product['name'] or 'Unknown'}")

        info_col, img_col = st.columns([3, 1])
        with info_col:
            st.markdown(f"""
            <div class="glass-card">
                <div class="product-name">{product.get('name') or 'Unknown Product'}</div>
                <div class="product-brand">{product.get('brand') or 'Unknown brand'}</div>
                <div style="margin-top: 12px;">
                    <span style="color: {t.text_muted}; font-size: 13px;">URL: </span>
                    <a href="{product['url']}" target="_blank"
                       style="color: {t.accent}; font-size: 13px;">{truncate(product['url'], 80)}</a>
                </div>
            </div>
            """, unsafe_allow_html=True)

        with img_col:
            if product.get("image_url"):
                st.image(product["image_url"], width=160)
            else:
                st.markdown(f"""
                <div style="width:140px;height:140px;background:{t.bg_card};
                     border-radius:12px;display:flex;align-items:center;
                     justify-content:center;font-size:48px;color:{t.text_muted};">
                    📷
                </div>""", unsafe_allow_html=True)

        # Quick navigation links
        st.markdown("")
        st.info("Use the sidebar navigation to view **Price History**, "
                "**Change Detection**, **AI Insights**, and **Snapshot Timeline** "
                "for the selected product.")


# ─────────────────────────────────────────────────────────────────
# Global Price Overview
# ─────────────────────────────────────────────────────────────────

if len(products) > 1:
    st.markdown("---")
    section_header("📊", "Global Price Overview")

    all_traces = []
    colors = px.colors.qualitative.Set2
    plotly_base = get_plotly_template()

    for i, p in enumerate(products):
        snaps = db.get_snapshots(p["id"])
        price_points = [
            {"Date": s["scraped_at"][:19], "Price": s["price"]}
            for s in snaps if s.get("price") is not None
        ]
        if price_points:
            df_p = pd.DataFrame(price_points)
            df_p["Date"] = pd.to_datetime(df_p["Date"])
            all_traces.append((
                p["name"] or p["url"][:30],
                df_p,
                colors[i % len(colors)],
            ))

    if all_traces:
        fig_all = go.Figure()
        for name, df_t, color in all_traces:
            fig_all.add_trace(go.Scatter(
                x=df_t["Date"],
                y=df_t["Price"],
                mode="lines+markers",
                name=name[:30],
                line=dict(width=2, color=color),
                marker=dict(size=6, color=color),
                hovertemplate=f"<b>{name[:20]}</b><br>"
                              "Price: $%{y:,.2f}<extra></extra>",
            ))

        fig_all.update_layout(
            **plotly_base,
            title=dict(
                text="Price Comparison — All Products",
                font=dict(size=18, color=t.text_heading),
            ),
            xaxis=dict(showgrid=True, gridcolor=t.chart_grid),
            yaxis=dict(
                showgrid=True,
                gridcolor=t.chart_grid,
                tickprefix="$",
            ),
            height=400,
            margin=dict(l=60, r=20, t=50, b=40),
            legend=dict(
                bgcolor="rgba(0,0,0,0)",
                font=dict(size=12),
            ),
        )
        st.plotly_chart(fig_all, use_container_width=True)


# ─────────────────────────────────────────────────────────────────
# Footer
# ─────────────────────────────────────────────────────────────────

render_footer()
