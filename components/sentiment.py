from __future__ import annotations

import streamlit as st

def render_sentiment(mi: dict, breadth: dict | None = None) -> None:
    if not mi:
        st.markdown(
            '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;'
            'padding:0.5rem;">Sentiment data loading...</div>',
            unsafe_allow_html=True,
        )
        return

    cols = st.columns(5)

    fg = mi.get("Fear & Greed")
    fg_val = float(fg["price"]) if fg and fg["price"] else 50
    fg_color = "#00C853" if fg_val >= 60 else ("#FFD600" if fg_val >= 40 else "#FF5252")
    fg_label = "Greed" if fg_val >= 60 else ("Neutral" if fg_val >= 40 else "Fear")

    vix_raw = mi.get("VIX")
    vix_val = float(vix_raw["price"]) if vix_raw and vix_raw["price"] else 15
    vix_cls = "up" if vix_val < 15 else ("dn" if vix_val > 25 else "neutral")
    vix_label = "Low Vol" if vix_val < 15 else ("High Vol" if vix_val > 25 else "Moderate")
    vix_color = "#00C853" if vix_val < 15 else ("#FFD600" if vix_val <= 25 else "#FF5252")
    vix_bar = max(0, min(100, (30 - vix_val) / 25 * 100))

    adv = breadth.get("advancers", 0) if breadth else 0
    dec = breadth.get("decliners", 0) if breadth else 0
    total = adv + dec
    breadth_pct = (adv / total * 100) if total > 0 else 50
    br_color = "#00C853" if breadth_pct >= 55 else ("#FFD600" if breadth_pct >= 45 else "#FF5252")
    br_label = "Strong" if breadth_pct >= 60 else ("Weak" if breadth_pct <= 40 else "Moderate")

    sp500 = mi.get("S&P 500") or {}
    sp_mom = sp500.get("pct", 0) or 0
    mom_score = max(0, min(100, 50 + sp_mom * 5))
    mom_color = "#00C853" if mom_score >= 60 else ("#FFD600" if mom_score >= 40 else "#FF5252")

    overall = (fg_val * 0.3 + vix_bar * 0.25 + breadth_pct * 0.2 + mom_score * 0.25)
    overall = max(0, min(100, overall))
    ov_color = "#00C853" if overall >= 60 else ("#FFD600" if overall >= 40 else "#FF5252")

    with cols[0]:
        st.markdown(
            f'<div class="sg-card">'
            f'<div class="sg-label">Fear & Greed</div>'
            f'<div class="sg-value" style="color:{fg_color};">{fg_val:.0f}</div>'
            f'<div class="sg-sub">{fg_label}</div>'
            f'<div class="sg-bar-bg"><div class="sg-bar-fill" style="width:{fg_val:.0f}%;background:linear-gradient(90deg,#FF5252,#FFD600,#00C853);"></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with cols[1]:
        st.markdown(
            f'<div class="sg-card">'
            f'<div class="sg-label">VIX</div>'
            f'<div class="sg-value" style="color:{vix_color};">{vix_val:.1f}</div>'
            f'<div class="sg-sub">{vix_label}</div>'
            f'<div class="sg-bar-bg"><div class="sg-bar-fill" style="width:{vix_bar:.0f}%;background:{vix_color};"></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with cols[2]:
        st.markdown(
            f'<div class="sg-card">'
            f'<div class="sg-label">Breadth</div>'
            f'<div class="sg-value" style="color:{br_color};">{breadth_pct:.0f}%</div>'
            f'<div class="sg-sub">{br_label}</div>'
            f'<div class="sg-bar-bg"><div class="sg-bar-fill" style="width:{breadth_pct:.0f}%;background:{br_color};"></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with cols[3]:
        st.markdown(
            f'<div class="sg-card">'
            f'<div class="sg-label">Momentum</div>'
            f'<div class="sg-value" style="color:{mom_color};">{mom_score:.0f}</div>'
            f'<div class="sg-sub">{ "Bullish" if mom_score >= 60 else ("Bearish" if mom_score <= 40 else "Neutral") }</div>'
            f'<div class="sg-bar-bg"><div class="sg-bar-fill" style="width:{mom_score:.0f}%;background:{mom_color};"></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with cols[4]:
        st.markdown(
            f'<div class="sg-card sg-card-accent" style="border-color:{ov_color}40;">'
            f'<div class="sg-label">Market Score</div>'
            f'<div class="sg-value" style="color:{ov_color};">{overall:.0f}</div>'
            f'<div class="sg-sub" style="color:{ov_color};">{ "Bullish" if overall >= 60 else ("Bearish" if overall <= 40 else "Neutral") }</div>'
            f'<div class="sg-bar-bg"><div class="sg-bar-fill" style="width:{overall:.0f}%;background:linear-gradient(90deg,#FF5252,#FFD600,#00C853);"></div></div>'
            f'</div>',
            unsafe_allow_html=True,
        )
