from __future__ import annotations

import statistics

import streamlit as st
import plotly.graph_objects as go
import pandas as pd

from config import INDICES, WATCHLIST
from services.market_data import (
    get_index_data,
    get_market_intel,
    get_watchlist_data,
    get_sector_performance_enhanced,
)
from services.analytics import compute_breadth
from utils.formatting import _vol, _cls, _arrow, _sign
from components.charts import sparkline
from components.heatmap import render_heatmap
from components.sentiment import render_sentiment
from components.cards import market_intel_ui


def _index_card(name: str, data: dict | None) -> str:
    if data is None:
        return (
            '<div class="kpi"><div class="kpi-n">'
            f'{name}</div><div class="kpi-p" '
            'style="font-size:0.85rem;color:rgba(255,255,255,0.15);">N/A</div></div>'
        )
    cls = "bull" if data["pct"] >= 0 else "bear"
    p = f"{data['price']:,.2f}" if data["price"] >= 1 else f"{data['price']:.4f}"
    return (
        f'<div class="kpi {cls}">'
        f'<div class="kpi-n">{name}</div>'
        f'<div class="kpi-p">{p}</div>'
        f'<div class="kpi-c {_cls(data["pct"])}">'
        f'{_arrow(data["pct"])} {_sign(data["pct"])}{data["pct"]:.2f}%</div>'
        f'<div class="kpi-hl">H {data["high"]:,.2f} &nbsp; L {data["low"]:,.2f}</div>'
        f'</div>'
    )


def _compute_nl(wl):
    nl = 0
    for sym in WATCHLIST:
        try:
            if sym not in wl:
                continue
            td = wl[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2:
                continue
            ct = td["Close"].iloc[-1]
            lo52 = td["Low"].min()
            if ct <= lo52 * 1.005:
                nl += 1
        except Exception:
            continue
    return nl


def _world_indices():
    st.markdown('<div class="sec-t">Global Market Dashboard</div>', unsafe_allow_html=True)
    index_data = get_index_data()
    if not index_data:
        st.markdown(
            '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;'
            'padding:0.5rem;">Loading...</div>',
            unsafe_allow_html=True,
        )
        return

    cols = st.columns(4)
    for i, (name, info) in enumerate(index_data.items()):
        with cols[i % 4]:
            st.markdown(_index_card(name, info), unsafe_allow_html=True)
            if info and info.get("spark") is not None and len(info["spark"]) > 1:
                fig = sparkline(
                    info["spark"],
                    color="#00C853" if info["pct"] >= 0 else "#FF5252",
                )
                if fig:
                    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def _breadth_panel():
    st.markdown('<div class="sec-t">Market Breadth</div>', unsafe_allow_html=True)
    wl = get_watchlist_data()
    if wl is None:
        st.markdown(
            '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;'
            'padding:0.5rem;">Loading breadth data...</div>',
            unsafe_allow_html=True,
        )
        return

    adv, dec, ratio, nh = compute_breadth(wl)
    total = adv + dec
    heat = (adv / total * 100) if total > 0 else 50
    nl = _compute_nl(wl)

    vols = []
    for sym in WATCHLIST:
        try:
            if sym not in wl:
                continue
            td = wl[sym]
            if isinstance(td, pd.DataFrame) and len(td) > 1:
                vols.append(float(td["Volume"].iloc[-1]))
        except Exception:
            continue
    avg_vol = statistics.mean(vols) if vols else 0
    vol_score = min(100, statistics.stdev(vols) / avg_vol * 200) if len(vols) > 1 and avg_vol > 0 else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(
            f'<div class="card card-sm bc"><div class="bc-v up">{adv}</div>'
            f'<div class="bc-l">Advancers</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        st.markdown(
            f'<div class="card card-sm bc"><div class="bc-v dn">{dec}</div>'
            f'<div class="bc-l">Decliners</div></div>',
            unsafe_allow_html=True,
        )
    with c3:
        cls_r = "up" if ratio >= 1 else "dn"
        st.markdown(
            f'<div class="card card-sm bc"><div class="bc-v {cls_r}">{ratio:.2f}</div>'
            f'<div class="bc-l">A/D Ratio</div></div>',
            unsafe_allow_html=True,
        )
    with c4:
        st.markdown(
            f'<div class="card card-sm bc"><div class="bc-v up">{nh}</div>'
            f'<div class="bc-l">New Highs</div></div>',
            unsafe_allow_html=True,
        )
    with c5:
        st.markdown(
            f'<div class="card card-sm bc"><div class="bc-v dn">{nl}</div>'
            f'<div class="bc-l">New Lows</div></div>',
            unsafe_allow_html=True,
        )
    with c6:
        h_cls = "up" if heat >= 50 else "dn"
        st.markdown(
            f'<div class="card card-sm bc"><div class="bc-v {h_cls}">{heat:.0f}</div>'
            f'<div class="bc-l">Market Heat</div></div>',
            unsafe_allow_html=True,
        )

    c1, c2 = st.columns(2)
    with c1:
        st.markdown(
            f'<div class="card card-sm" style="text-align:center;">'
            f'<div class="gauge-l" style="font-size:0.6rem;">Avg Volume</div>'
            f'<div class="gauge-v" style="font-size:0.9rem;color:#FFF;">{_vol(avg_vol)}</div></div>',
            unsafe_allow_html=True,
        )
    with c2:
        vs_cls = "up" if vol_score < 40 else ("dn" if vol_score > 70 else "")
        st.markdown(
            f'<div class="card card-sm" style="text-align:center;">'
            f'<div class="gauge-l" style="font-size:0.6rem;">Volatility Score</div>'
            f'<div class="gauge-v {vs_cls}" style="font-size:0.9rem;">{vol_score:.0f}</div>'
            f'<div class="sg-bar-bg" style="margin:0.2rem 2rem;">'
            f'<div class="sg-bar-fill" style="width:{vol_score:.0f}%;'
            f'background:linear-gradient(90deg,#00C853,#FFD600,#FF5252);"></div></div></div>',
            unsafe_allow_html=True,
        )


def _sector_performance():
    st.markdown('<div class="sec-t">Sector Performance</div>', unsafe_allow_html=True)
    wl = get_watchlist_data()
    if wl is None:
        st.markdown(
            '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;'
            'padding:0.5rem;">Loading...</div>',
            unsafe_allow_html=True,
        )
        return

    perf = get_sector_performance_enhanced(wl)
    if not perf:
        st.markdown(
            '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;'
            'padding:0.5rem;">No sector data</div>',
            unsafe_allow_html=True,
        )
        return

    sort_key = st.selectbox(
        "Sort by", ["Daily", "Weekly", "Monthly"],
        key="sector_sort", label_visibility="collapsed",
    )
    key_map = {"Daily": "daily", "Weekly": "weekly", "Monthly": "monthly"}
    sk = key_map[sort_key]

    sorted_sec = sorted(
        perf.items(),
        key=lambda x: (x[1].get(sk) or 0),
        reverse=True,
    )

    cols = st.columns(4)
    for i, (sec, vals) in enumerate(sorted_sec):
        d = vals.get("daily")
        w = vals.get("weekly")
        m = vals.get("monthly")

        def _fmt(v):
            if v is None:
                return '<span style="color:rgba(255,255,255,0.15);">N/A</span>'
            return f'<span class="{_cls(v)}">{_arrow(v)} {_sign(v)}{v:.2f}%</span>'

        with cols[i % 4]:
            st.markdown(
                f'<div class="card card-sm" style="text-align:center;">'
                f'<div class="gauge-l" style="font-size:0.7rem;margin-bottom:0.2rem;">{sec}</div>'
                f'<div style="font-size:0.75rem;font-weight:700;margin-bottom:0.25rem;">{_fmt(d)}</div>'
                f'<div class="info-r" style="padding:0.15rem 0;font-size:0.6rem;">'
                f'<span class="info-l">Weekly</span><span class="info-v">{_fmt(w)}</span></div>'
                f'<div class="info-r" style="padding:0.15rem 0;font-size:0.6rem;">'
                f'<span class="info-l">Monthly</span><span class="info-v">{_fmt(m)}</span></div>'
                f'</div>',
                unsafe_allow_html=True,
            )


def _sector_rotator():
    st.markdown('<div class="sec-t">Sector Rotator</div>', unsafe_allow_html=True)
    wl = get_watchlist_data()
    if wl is None:
        return
    perf = get_sector_performance_enhanced(wl)
    if not perf:
        return

    sorted_sec = sorted(perf.items(), key=lambda x: x[1]["daily"], reverse=True)
    labels = [s[0] for s in sorted_sec]
    values = [s[1]["daily"] for s in sorted_sec]
    colors = ["#00C853" if v >= 0 else "#FF5252" for v in values]
    mx = max(abs(v) for v in values) if values else 1
    alphas = [min(abs(v) / mx * 0.8 + 0.2, 1) if mx > 0 else 0.5 for v in values]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=values, y=labels, orientation="h",
        marker=dict(color=colors, opacity=alphas, line=dict(width=0)),
        text=[f"{v:+.2f}%" for v in values],
        textposition="outside",
        textfont=dict(size=9, color="rgba(255,255,255,0.7)"),
        showlegend=False,
    ))
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=80, r=60, t=6, b=6),
        height=220,
        xaxis=dict(visible=False, fixedrange=True),
        yaxis=dict(
            showgrid=False, zeroline=False,
            tickfont=dict(size=9, color="rgba(255,255,255,0.5)"),
            fixedrange=True,
        ),
    )
    st.plotly_chart(fig, width="stretch", config={"displayModeBar": False})


def _market_intel_view():
    mi = get_market_intel()
    market_intel_ui(mi)


def _sentiment_view():
    st.markdown('<div class="sec-t">Market Sentiment</div>', unsafe_allow_html=True)
    mi = get_market_intel()
    wl = get_watchlist_data()
    adv, dec, _ratio, _nh = compute_breadth(wl) if wl is not None else (0, 0, 0, 0)
    breadth_data = {"advancers": adv, "decliners": dec}
    render_sentiment(mi, breadth_data)


def render():
    _world_indices()
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    _breadth_panel()
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    _sector_performance()
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    _sector_rotator()
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-t">Market Heat Map</div>', unsafe_allow_html=True)
    render_heatmap()
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    _sentiment_view()
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    _market_intel_view()
