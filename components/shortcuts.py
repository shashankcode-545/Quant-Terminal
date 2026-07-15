from __future__ import annotations

import logging
from typing import Optional

import streamlit as st

logger = logging.getLogger(__name__)


class ShortcutRegistry:
    """Manages keyboard shortcut bindings for the terminal.

    Shortcuts are rendered as a single block of JavaScript that
    intercepts keydown events and triggers actions via URL query
    parameters (the standard Streamlit-compatible pattern for
    keyboard interaction).

    Usage:
        registry = ShortcutRegistry()
        registry.register("ctrl+k", "open_command_bar")
        registry.register("ctrl+r", "refresh_data")
        registry.inject()  # Renders the JS into the page
    """

    def __init__(self) -> None:
        self._shortcuts: dict[str, str] = {}

    def register(
        self,
        key_combo: str,
        action: str,
        description: str = "",
    ) -> None:
        """Register a keyboard shortcut.

        Args:
            key_combo: Key combination, e.g. "ctrl+k", "escape", "ctrl+1"
            action: Action identifier, e.g. "open_command_bar"
            description: Human-readable description for display
        """
        self._shortcuts[key_combo] = action
        logger.debug("Shortcut registered: %s -> %s", key_combo, action)

    def inject(self) -> None:
        """Inject keyboard shortcut JavaScript into the page.

        Must be called within a Streamlit app context (after
        st.set_page_config).  JS is injected only once per session
        to avoid accumulating duplicate keydown listeners that
        can interfere with subsequent interactions.
        """
        if not self._shortcuts:
            return
        if st.session_state.get("_shortcuts_js_injected", False):
            return
        st.session_state._shortcuts_js_injected = True

        js_lines = [
            """
        <script>
        document.addEventListener('keydown', function(e) {
            var key = '';
            if (e.ctrlKey || e.metaKey) key += 'ctrl+';
            if (e.shiftKey) key += 'shift+';
            if (e.altKey) key += 'alt+';
            key += e.key.toLowerCase();

            var actions = {
        """
        ]

        for combo, action in self._shortcuts.items():
            js_lines.append(f'        "{combo}": "{action}",')

        js_lines.append(
            """
            };

            if (actions[key]) {
                e.preventDefault();
                window.location.href = window.location.pathname
                    + '?shortcut=' + encodeURIComponent(actions[key]);
            }
        });
        </script>
        """
        )

        st.markdown("\n".join(js_lines), unsafe_allow_html=True)

    def handle_shortcut(self) -> Optional[str]:
        """Check if a shortcut was triggered via query parameters.

        Call this in app.py's main() to process any pending shortcut.
        Uses a deduplication guard in session state so the same
        action is not re-processed on consecutive reruns (which
        can happen when st.query_params.clear() and st.rerun()
        race against each other).

        Returns:
            The action string if a shortcut was triggered, None otherwise
        """
        params = st.query_params
        action = params.get("shortcut")
        if action:
            st.query_params.clear()
            last = st.session_state.get("_last_shortcut_action")
            if last == action:
                return None
            st.session_state._last_shortcut_action = action
            return action
        else:
            st.session_state._last_shortcut_action = None
        return None


_shortcut_registry: Optional[ShortcutRegistry] = None


def get_shortcut_registry() -> ShortcutRegistry:
    """Get the shared ShortcutRegistry singleton."""
    global _shortcut_registry
    if _shortcut_registry is None:
        _shortcut_registry = ShortcutRegistry()
    return _shortcut_registry


def setup_default_shortcuts() -> ShortcutRegistry:
    """Register all default terminal shortcuts.

    Returns:
        The ShortcutRegistry with defaults registered.
    """
    registry = get_shortcut_registry()

    registry.register(
        "ctrl+k", "open_command_bar", "Open command palette"
    )
    registry.register(
        "ctrl+r", "refresh", "Refresh all market data"
    )
    registry.register(
        "ctrl+1", "nav_Dashboard", "Go to Dashboard"
    )
    registry.register(
        "ctrl+2", "nav_Markets", "Go to Markets"
    )
    registry.register(
        "ctrl+3", "nav_Watchlist", "Go to Watchlist"
    )
    registry.register(
        "ctrl+4", "nav_Portfolio", "Go to Portfolio"
    )
    registry.register(
        "ctrl+5", "nav_Analysis", "Go to Analysis"
    )
    registry.register(
        "ctrl+6", "nav_Screeners", "Go to Screeners"
    )
    registry.register(
        "ctrl+7", "nav_Settings", "Go to Settings"
    )
    registry.register(
        "escape", "close", "Close overlay / deselect"
    )

    return registry


def process_shortcut_action(action: str) -> None:
    """Execute the action associated with a keyboard shortcut.

    Args:
        action: The action string from the shortcut registry
    """
    if not action:
        return

    if action == "open_command_bar":
        st.session_state.show_command_bar = True
        st.rerun()

    elif action == "refresh":
        st.cache_data.clear()
        st.toast("All data refreshed")
        st.rerun()

    elif action == "close":
        st.session_state.show_command_bar = False
        st.rerun()

    elif action.startswith("nav_"):
        page = action[4:]
        st.session_state.nav = page
        st.rerun()
