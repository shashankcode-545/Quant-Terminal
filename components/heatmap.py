from __future__ import annotations

import streamlit as st
import plotly.graph_objects as go

from services.market_data import get_heatmap_data


def _rows_set(rows):
    return {r["ticker"] for r in rows}


def render_heatmap() -> None:
    rows = get_heatmap_data()
    if not rows:
        st.markdown(
            '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;'
            'padding:0.5rem;">No data available</div>',
            unsafe_allow_html=True,
        )
        return

    labels = [r["ticker"] for r in rows]
    parents = [r["sector"] for r in rows]
    values = [abs(r["pct"]) + 0.1 for r in rows]
    colors = ["#00C853" if r["pct"] >= 0 else "#FF5252" for r in rows]

    customdata = [
        [r["ticker"], r["price"], f'{r["pct"]:+.2f}%']
        for r in rows
    ]

    sector_labels = sorted(set(parents))
    sector_vals = [1] * len(sector_labels)

    all_labels = sector_labels + labels
    all_parents = [""] * len(sector_labels) + parents
    all_values = sector_vals + values

    hover_texts = (
        [f"<b>{s}</b>" for s in sector_labels]
        + [
            f"<b>{r['ticker']}</b><br>${r['price']:.2f}<br>{r['pct']:+.2f}%"
            for r in rows
        ]
    )

    marker_colors = (
        ["rgba(255,255,255,0.08)"] * len(sector_labels) + colors
    )

    fig = go.Figure(go.Treemap(
        labels=all_labels,
        parents=all_parents,
        values=all_values,
        text=hover_texts,
        hovertemplate="%{text}<extra></extra>",
        marker=dict(
            colors=marker_colors,
            line=dict(width=1, color="rgba(255,255,255,0.05)"),
        ),
        textinfo="label+value",
        texttemplate=(
            '<b>%{label}</b><br>'
            '<span style="font-size:10px">%{customdata[1]:$,.2f}</span><br>'
            '<span style="font-size:11px">%{customdata[2]}</span>'
        ),
        customdata=customdata,
        pathbar=dict(visible=False),
        tiling=dict(packing="squarify", squarifyratio=1.618),
    ))

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0),
        height=500,
        hovermode="closest",
        font=dict(size=11, color="rgba(255,255,255,0.7)"),
    )

    fig.update_traces(marker=dict(depthfade=False, showscale=False))

    ticker_set = _rows_set(rows)

    ev = st.plotly_chart(
        fig,
        use_container_width=True,
        config={"displayModeBar": False, "scrollZoom": True},
        key="mi_heatmap",
        on_select="rerun",
    )

    if ev and "selection" in ev and ev["selection"]:
        pts = ev["selection"].get("points", [])
        for pt in pts:
            label = pt.get("label", "")
            if label in ticker_set:
                st.session_state.ticker = label
                st.session_state.nav = "Analysis"
                st.rerun()
