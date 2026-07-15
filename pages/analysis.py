import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from config import TICKER_DEFAULT, CHART_PERIODS, CHART_PERIOD_LABELS
import yfinance as yf

from services.stock_data import get_stock_history, get_stock_info, enrich_info
from services.options_data import get_options_chain, get_earnings_calendar
from components.charts import chart
from components.cards import info_card, tech_indicators, risk_analytics
from services.analytics import compute_risk_metrics
from utils.formatting import _sf, _mc


def _fundamentals_charts(ticker):
    info = get_stock_info(ticker)
    hist = get_stock_history(ticker)
    if info is None or hist.empty: return

    st.markdown('<div class="sec-t">Fundamental Data</div>', unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("pe"))}</div><div class="bc-l">P/E</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("forward_pe"))}</div><div class="bc-l">Fwd P/E</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("eps"))}</div><div class="bc-l">EPS</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("peg"))}</div><div class="bc-l">PEG</div></div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_mc(info.get("market_cap"))}</div><div class="bc-l">Market Cap</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("beta"))}</div><div class="bc-l">Beta</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("roe"), "{:.1f}%")}</div><div class="bc-l">ROE</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="card card-sm bc"><div class="bc-v">{_sf(info.get("profit_margin"), "{:.1f}%")}</div><div class="bc-l">Profit Margin</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-t">Revenue & Earnings (Annual)</div>', unsafe_allow_html=True)
    try:
        tk = yf.Ticker(ticker)
        financials = tk.financials
        if financials is not None and not financials.empty:
            rev = financials.loc["Total Revenue"] if "Total Revenue" in financials.index else None
            if rev is not None:
                fig = go.Figure()
                fig.add_trace(go.Bar(x=rev.index.astype(str), y=rev.values / 1e9,
                    name="Revenue ($B)", marker=dict(color="#4FC3F7", line=dict(width=0)),
                    text=[f"${v:.1f}B" for v in rev.values / 1e9],
                    textposition='outside', textfont=dict(size=8, color='rgba(255,255,255,0.6)')))
                fig.update_layout(
                    template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    margin=dict(l=10, r=10, t=6, b=6), height=250,
                    xaxis=dict(showgrid=False, tickfont=dict(size=9, color='rgba(255,255,255,0.4)')),
                    yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.03)", title="$B",
                               tickfont=dict(size=9, color='rgba(255,255,255,0.4)')),
                    showlegend=False)
                st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})
    except Exception:
        pass


def _options_chain_analyzer(ticker):
    st.markdown('<div class="sec-t">Options Chain</div>', unsafe_allow_html=True)
    with st.spinner(""):
        calls, puts, expirations = get_options_chain(ticker)

    if calls is None:
        st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;">No options data available</div>', unsafe_allow_html=True)
        return

    tab_calls, tab_puts = st.tabs(["Calls", "Puts"])
    with tab_calls:
        cols = ['strike', 'lastPrice', 'bid', 'ask', 'IV %', 'Delta', 'Gamma', 'Theta', 'Vega', 'Volume', 'Open Int']
        display = calls[[c for c in cols if c in calls.columns]].copy()
        st.data_editor(display, use_container_width=True, hide_index=True, disabled=True, height=350)
    with tab_puts:
        display = puts[[c for c in cols if c in puts.columns]].copy()
        st.data_editor(display, use_container_width=True, hide_index=True, disabled=True, height=350)


def _earnings_calendar(ticker):
    st.markdown('<div class="sec-t">Earnings Calendar</div>', unsafe_allow_html=True)
    cal = get_earnings_calendar(ticker)
    if cal is not None and not cal.empty:
        st.dataframe(cal, use_container_width=True)
    else:
        st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;">No earnings data available</div>', unsafe_allow_html=True)


def render():
    ticker = st.text_input("Ticker", value=st.session_state.get("ticker", TICKER_DEFAULT),
                           key="analysis_ticker", label_visibility="collapsed",
                           placeholder="Search ticker...").upper().strip()
    st.session_state.ticker = ticker if ticker else TICKER_DEFAULT
    ticker = st.session_state.ticker

    period = st.selectbox("Chart Period", CHART_PERIODS,
                          format_func=lambda x: CHART_PERIOD_LABELS.get(x, x),
                          index=6, key="analysis_period", label_visibility="collapsed")

    tab1, tab2, tab3, tab4 = st.tabs(["Chart", "Fundamentals", "Options", "Earnings"])
    with st.spinner(""):
        hist = get_stock_history(ticker, period)
        info = get_stock_info(ticker)
        info = enrich_info(info, hist)

    with tab1:
        fig = chart(hist)
        st.plotly_chart(fig, width='stretch', config={
            "displayModeBar": True, "displaylogo": False,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
            "scrollZoom": True, "responsive": True})
        tech_indicators(hist)
        risk = compute_risk_metrics(hist)
        risk_analytics(risk)

    with tab2:
        _fundamentals_charts(ticker)

    with tab3:
        _options_chain_analyzer(ticker)

    with tab4:
        _earnings_calendar(ticker)
