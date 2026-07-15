import streamlit as st
import pandas as pd
import plotly.express as px

from services.portfolio import get_portfolio_data, compute_portfolio_pnl
from utils.formatting import _sign


DEFAULT_HOLDINGS = [
    {"ticker": "AAPL", "shares": 50, "avg_price": 175.0},
    {"ticker": "MSFT", "shares": 30, "avg_price": 330.0},
    {"ticker": "NVDA", "shares": 20, "avg_price": 450.0},
    {"ticker": "JPM",  "shares": 40, "avg_price": 155.0},
    {"ticker": "V",    "shares": 25, "avg_price": 260.0},
]


def _holding_editor():
    st.markdown('<div class="sec-t">Holding Editor</div>', unsafe_allow_html=True)
    holdings = st.session_state.get("portfolio_holdings", DEFAULT_HOLDINGS)
    df = pd.DataFrame(holdings)
    edited = st.data_editor(
        df, use_container_width=True, hide_index=True, num_rows="dynamic",
        column_config={
            "ticker": st.column_config.TextColumn("Ticker", width="small", required=True),
            "shares": st.column_config.NumberColumn("Shares", width="small", required=True, min_value=0, format="%.0f"),
            "avg_price": st.column_config.NumberColumn("Avg Price", width="small", required=True, min_value=0, format="$%.2f"),
        },
    )
    if st.button("📊 Update Portfolio", key="pf_update"):
        st.session_state.portfolio_holdings = edited.to_dict("records")
        st.rerun()
    if st.button("🔄 Reset Demo Holdings"):
        st.session_state.portfolio_holdings = DEFAULT_HOLDINGS
        st.rerun()
    return st.session_state.get("portfolio_holdings", DEFAULT_HOLDINGS)


def _pnl_dashboard(holdings):
    if not holdings:
        st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;">Add holdings above</div>', unsafe_allow_html=True)
        return

    tickers = [h['ticker'] for h in holdings]
    with st.spinner(""):
        prices = get_portfolio_data(tickers)
    details, total_cost, total_value = compute_portfolio_pnl(holdings, prices)
    total_pnl = total_value - total_cost
    total_pnl_pct = (total_pnl / total_cost * 100) if total_cost > 0 else 0

    c1, c2, c3 = st.columns(3)
    with c1: st.markdown(f'<div class="card card-sm bc"><div class="bc-v" style="color:#FFF;">${total_value:,.2f}</div><div class="bc-l">Portfolio Value</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if total_pnl>=0 else "dn"}">{"+" if total_pnl>=0 else "-"}${abs(total_pnl):,.2f}</div><div class="bc-l">Total P&L</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if total_pnl_pct>=0 else "dn"}">{_sign(total_pnl_pct)}{total_pnl_pct:.2f}%</div><div class="bc-l">Return</div></div>', unsafe_allow_html=True)

    if details:
        st.markdown('<div class="sec-t">Holdings Detail</div>', unsafe_allow_html=True)
        detail_df = pd.DataFrame(details)
        st.data_editor(
            detail_df, use_container_width=True, hide_index=True, disabled=True,
            column_config={
                "Ticker": st.column_config.TextColumn("Ticker", width="small", pinned=True),
                "Shares": st.column_config.NumberColumn("Shares", format="%.0f", width="small"),
                "Avg Price": st.column_config.NumberColumn("Avg Price", format="$%.2f", width="small"),
                "Current": st.column_config.NumberColumn("Current", format="$%.2f", width="small"),
                "Cost": st.column_config.NumberColumn("Cost", format="$%.2f", width="small"),
                "Value": st.column_config.NumberColumn("Value", format="$%.2f", width="small"),
                "P&L": st.column_config.NumberColumn("P&L", format="$%.2f", width="small"),
                "P&L %": st.column_config.NumberColumn("P&L %", format="%.2f%%", width="small"),
            },
        )

        fig = px.pie(detail_df, values='Value', names='Ticker',
                     color_discrete_sequence=px.colors.sequential.Viridis,
                     hole=0.4)
        fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=10, r=10, t=10, b=10),
                          legend=dict(font=dict(size=9, color='rgba(255,255,255,0.5)')))
        st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def render():
    holdings = _holding_editor()
    st.markdown('<div style="margin:0.5rem 0;"></div>', unsafe_allow_html=True)
    _pnl_dashboard(holdings)
