import streamlit as st

from config import CHART_PERIODS, CHART_PERIOD_LABELS
from services.market_data import get_index_data, get_watchlist_data, get_market_intel, get_sector_performance
from services.stock_data import get_stock_history, get_stock_info, enrich_info, get_news
from services.analytics import compute_movers, compute_breadth, compute_risk_metrics
from components.charts import chart
from components.cards import (
    search_area, kpi_cards, info_card, movers, breadth,
    tech_indicators, watchlist_table, ohlc_table, market_intel_ui,
    news_panel, ai_signal_panel, risk_analytics, sector_heatmap, ftr,
)


def render():
    with st.spinner(""):
        idx_data = get_index_data()
    kpi_cards(idx_data)
    st.markdown('<div style="margin:0.6rem 0 0.2rem;"></div>', unsafe_allow_html=True)

    ticker_col, period_col, compare_col = st.columns([3, 1, 1])
    with ticker_col:
        ticker = search_area()
    with period_col:
        period = st.selectbox("Period", CHART_PERIODS,
                              format_func=lambda x: CHART_PERIOD_LABELS.get(x, x),
                              index=6, key="chart_period", label_visibility="collapsed")
    with compare_col:
        compare_tickers = st.text_input("Compare (comma-sep)", key="compare_tickers",
                                        label_visibility="collapsed",
                                        placeholder="Compare: AAPL,MSFT...").upper().replace(" ", "")

    with st.spinner(""):
        hist = get_stock_history(ticker, period)
        info = get_stock_info(ticker)
        info = enrich_info(info, hist)

    col_chart, col_info = st.columns([0.75, 0.25])
    with col_chart:
        comparison_data = {}
        if compare_tickers:
            for ct in compare_tickers.split(","):
                ct = ct.strip()
                if ct and ct != ticker:
                    ch = get_stock_history(ct, period)
                    if not ch.empty:
                        comparison_data[ct] = ch['Close']
        fig = chart(hist, comparison_data)
        st.plotly_chart(fig, width='stretch', config={
            "displayModeBar": True, "displaylogo": False,
            "modeBarButtonsToRemove": ["lasso2d", "select2d"],
            "modeBarButtonsToAdd": ["drawline", "eraseshape"],
            "scrollZoom": True, "responsive": True})
    with col_info:
        info_card(info, ticker)

    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)

    with st.spinner(""):
        wl = get_watchlist_data()
        gainers, losers, active, breakouts = compute_movers(wl)
    movers(gainers, losers, active, breakouts)
    st.markdown('<div style="margin:0.6rem 0;"></div>', unsafe_allow_html=True)
    adv, dec, ratio, nh = compute_breadth(wl)
    breadth(adv, dec, ratio, nh)
    tech_indicators(hist)
    watchlist_table(wl)
    ohlc_table(hist)

    with st.spinner(""):
        mi = get_market_intel()
    market_intel_ui(mi)

    with st.spinner(""):
        articles = get_news(ticker)
    news_panel(articles)
    ai_signal_panel()

    risk = compute_risk_metrics(hist)
    risk_analytics(risk)
    sec_perf = get_sector_performance(wl)
    sector_heatmap(sec_perf)
    ftr()
