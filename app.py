from __future__ import annotations

import streamlit as st

from styles.css import _css
from components.cards import sidebar_ui, hdr, ftr
from components.command_bar import render_command_bar
from components.shortcuts import (
    setup_default_shortcuts,
    process_shortcut_action,
)
from components.ticker import render_ticker
from pages.dashboard import render as render_dashboard
from pages.markets import render as render_markets
from pages.watchlist import render as render_watchlist
from pages.portfolio import render as render_portfolio
from pages.analysis import render as render_analysis
from pages.screeners import render as render_screeners
from pages.settings import render as render_settings

st.set_page_config(
    page_title="Quant Terminal",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGES = {
    "Dashboard": render_dashboard,
    "Markets": render_markets,
    "Watchlist": render_watchlist,
    "Portfolio": render_portfolio,
    "Analysis": render_analysis,
    "Screeners": render_screeners,
    "Settings": render_settings,
}


def _about():
    st.markdown(
        '<div class="sec-t">About Quant Terminal</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        """
    <div class="card" style="padding:1.5rem;max-width:600px;margin:0 auto;text-align:center;">
        <div style="font-size:1.4rem;font-weight:700;color:#FFF;margin-bottom:0.5rem;">Quant <span style="color:#4FC3F7;">Terminal</span></div>
        <div style="font-size:0.75rem;color:rgba(255,255,255,0.35);margin-bottom:1rem;">Live Market Intelligence Dashboard</div>
        <div style="font-size:0.65rem;color:rgba(255,255,255,0.5);line-height:1.6;text-align:left;">
        A professional Bloomberg-class multi-page terminal built with Streamlit, Plotly, and yfinance.
        Features include real-time market data, technical indicators, portfolio tracking, stock screening,
        options analysis, and AI-powered signals.
        </div>
        <div style="margin-top:1rem;font-size:0.55rem;color:rgba(255,255,255,0.2);">
        Powered by Python · Streamlit · Plotly · yfinance
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )


def _initialize_session_state():
    """Initialize default session state values on first load."""
    if "nav" not in st.session_state:
        st.session_state.nav = "Dashboard"
    if "show_command_bar" not in st.session_state:
        st.session_state.show_command_bar = False
    if "ticker" not in st.session_state:
        from config import TICKER_DEFAULT

        st.session_state.ticker = TICKER_DEFAULT


def main():
    _initialize_session_state()

    _css()

    shortcuts = setup_default_shortcuts()
    shortcuts.inject()
    action = shortcuts.handle_shortcut()
    if action:
        process_shortcut_action(action)

    sidebar_ui()
    hdr()
    render_ticker()

    nav = st.session_state.get("nav", "Dashboard")
    page = PAGES.get(nav)
    if page is not None:
        page()
    else:
        _about()

    render_command_bar()

    ftr()


if __name__ == "__main__":
    main()
