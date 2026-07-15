from __future__ import annotations

import logging

import streamlit as st

from services.search_index import get_search_index

logger = logging.getLogger(__name__)


def _execute_action(action_key: str) -> None:
    """Execute a command bar action by its key.

    Action key formats:
      - "nav:<page_name>"  → Navigate to page
      - "ticker:<symbol>"  → Set ticker and navigate to Dashboard
      - "cmd:refresh:"     → Refresh all data
      - "cmd:export:<data>" → Export data as CSV
    """
    if not action_key:
        return

    if action_key.startswith("nav:"):
        page = action_key[4:]
        st.session_state.nav = page

    elif action_key.startswith("ticker:"):
        ticker = action_key[7:]
        st.session_state.ticker = ticker
        st.session_state.nav = "Dashboard"

    elif action_key.startswith("cmd:refresh"):
        st.cache_data.clear()
        st.toast("All data refreshed")

    elif action_key.startswith("cmd:export:watchlist"):
        st.session_state.export_watchlist = True

    elif action_key.startswith("cmd:"):
        parts = action_key.split(":")
        if len(parts) >= 2:
            action = parts[1]
            if action == "screener":
                st.session_state.nav = "Screeners"
            elif action == "portfolio":
                st.session_state.nav = "Portfolio"

    st.session_state.show_command_bar = False


def _render_result_row(
    result,
    index: int,
    selected_idx: int,
) -> None:
    """Render a single search result row."""
    is_selected = index == selected_idx
    bg = (
        "rgba(79,195,247,0.12)"
        if is_selected
        else "transparent"
    )
    border = (
        "1px solid rgba(79,195,247,0.3)"
        if is_selected
        else "1px solid transparent"
    )

    type_colors = {
        "page": "#4FC3F7",
        "ticker": "#00C853",
        "command": "#FFD600",
    }
    type_color = type_colors.get(result.type, "rgba(255,255,255,0.3)")

    st.markdown(
        f"""
        <div class="cb-result" style="background:{bg};border:{border};"
             onclick="document.querySelector('input[key=cb_select]').value='{index}';
                      document.querySelector('input[key=cb_select]').dispatchEvent(new Event('input', {{bubbles:true}}));">
            <span class="cb-type-badge" style="background:{type_color}22;color:{type_color};">
                {result.type.upper()}
            </span>
            <span class="cb-label">{result.label}</span>
            <span class="cb-sublabel">{result.sublabel}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_command_bar() -> None:
    """Render the command palette overlay.

    Triggered by st.session_state.show_command_bar = True.
    Displays a modal search interface over the current page content.
    Results are filtered in real-time as the user types.
    Escape is handled by the global ShortcutRegistry.
    """
    if not st.session_state.get("show_command_bar", False):
        return

    st.markdown(
        '<div class="cb-overlay" id="cb-overlay">'
        '<div class="cb-modal">',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="cb-header">'
        '<span class="cb-title">Commands</span>'
        '<span class="cb-hint">Type to search \u00b7 \u2191\u2193 navigate \u00b7 Enter select \u00b7 Esc close</span>'
        '</div>',
        unsafe_allow_html=True,
    )

    query = st.text_input(
        "Search",
        key="cb_input",
        placeholder="Search pages, tickers, or commands...",
        label_visibility="collapsed",
        autocomplete="off",
    )

    if query:
        index = get_search_index()
        results = index.search(query, max_results=12)

        if results:
            st.markdown(
                '<div class="cb-results">',
                unsafe_allow_html=True,
            )

            for i, result in enumerate(results):
                _render_result_row(result, i, -1)

                if st.button(
                    result.label,
                    key=f"cb_action_{i}",
                    help=f"{result.type}: {result.sublabel}",
                    use_container_width=True,
                ):
                    _execute_action(result.action_key)
                    st.rerun()

            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.markdown(
                '<div class="cb-empty">'
                "No results found. Try a ticker symbol, "
                "page name, or command."
                "</div>",
                unsafe_allow_html=True,
            )

    else:
        st.markdown(
            '<div class="cb-empty">'
            "Search pages, tickers, or commands"
            "</div>",
            unsafe_allow_html=True,
        )

    st.markdown(
        '<div class="cb-footer" style="padding:0.5rem 1rem;'
        'border-top:1px solid rgba(255,255,255,0.05);'
        'display:flex;justify-content:flex-end;">'
        '<button onclick="window.location.href=window.location.pathname'
        '+\'?shortcut=close\'" '
        'style="background:transparent;border:1px solid rgba(255,255,255,0.15);'
        'border-radius:6px;color:rgba(255,255,255,0.5);'
        'font-size:0.68rem;padding:0.2rem 0.6rem;cursor:pointer;">'
        'Esc  Close</button>'
        '</div>'
        '</div></div>',
        unsafe_allow_html=True,
    )
