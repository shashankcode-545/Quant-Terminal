from __future__ import annotations

import streamlit as st

from services.market_data import get_ticker_glance
from utils.formatting import _cls


def render_ticker() -> None:
    items = get_ticker_glance()
    if not items:
        return

    parts: list[str] = []
    for item in items:
        cls = _cls(item["pct"])
        pct = item["pct"]
        price = item["price"]
        price_s = f"${price:,.2f}" if price >= 1 else f"${price:.4f}"
        parts.append(
            f'<span class="tk-item">'
            f'<span class="tk-sym">{item["name"]}</span> '
            f'<span class="tk-p">{price_s}</span> '
            f'<span class="tk-c {cls}">{pct:+.2f}%</span>'
            f'</span>'
        )

    row = '<span class="tk-sep">\u00b7\u00b7\u00b7</span>'.join(parts)
    html = f'<div class="tk-wrap"><div class="tk-track">{row}<span class="tk-sep">\u00b7\u00b7\u00b7</span>{row}</div></div>'
    st.markdown(html, unsafe_allow_html=True)
