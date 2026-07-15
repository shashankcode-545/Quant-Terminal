import streamlit as st
import pandas as pd

from config import SECTOR_MAP
from services.screener import get_screener_data, filter_screeners
from utils.formatting import _mc, _vol


def render():
    st.markdown('<div class="sec-t">Stock Screener</div>', unsafe_allow_html=True)

    sectors = ["All"] + sorted(set(SECTOR_MAP.values()))
    with st.expander("🔍 Filter Criteria", expanded=True):
        c1, c2, c3 = st.columns(3)
        with c1:
            sector = st.selectbox("Sector", sectors, key="scr_sector")
            min_pe = st.number_input("Min P/E", value=None, step=1.0, key="scr_min_pe")
            max_pe = st.number_input("Max P/E", value=None, step=1.0, key="scr_max_pe")
        with c2:
            min_mcap = st.number_input("Min Market Cap ($)", value=None, step=1e9, format="%.0f", key="scr_min_mcap")
            max_mcap = st.number_input("Max Market Cap ($)", value=None, step=1e9, format="%.0f", key="scr_max_mcap")
            min_div = st.slider("Min Div Yield", 0.0, 10.0, 0.0, 0.1, key="scr_min_div", format="%.1f%%")
        with c3:
            min_rsi = st.slider("Min RSI", 0, 100, 0, 1, key="scr_min_rsi")
            max_rsi = st.slider("Max RSI", 0, 100, 100, 1, key="scr_max_rsi")
            min_chg = st.number_input("Min Change %", value=None, step=1.0, key="scr_min_chg")
            max_chg = st.number_input("Max Change %", value=None, step=1.0, key="scr_max_chg")

    if st.button("🔍 Run Screener", type="primary", key="scr_run"):
        with st.spinner("Loading screener data..."):
            df = get_screener_data()
            if df.empty:
                st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;">No data available</div>', unsafe_allow_html=True)
                return

            min_div_val = min_div / 100 if min_div > 0 else None
            filtered = filter_screeners(
                df, sector,
                min_pe if min_pe else None, max_pe if max_pe else None,
                min_mcap if min_mcap else None, max_mcap if max_mcap else None,
                min_div_val, None,
                min_rsi if min_rsi > 0 else None, max_rsi if max_rsi < 100 else None,
                min_chg if min_chg else None, max_chg if max_chg else None,
            )
            st.success(f"Found {len(filtered)} matching tickers")

            display = filtered.copy()
            display['Market Cap'] = display['Market Cap'].apply(lambda x: _mc(x) if pd.notna(x) else "N/A")
            display['Volume'] = display['Volume'].apply(lambda x: _vol(x) if pd.notna(x) else "N/A")
            display['Div Yield'] = display['Div Yield'].apply(lambda x: f"{x*100:.2f}%" if pd.notna(x) else "N/A")

            st.data_editor(
                display[['Ticker', 'Name', 'Sector', 'Price', 'Change %', 'Market Cap',
                         'P/E', 'EPS', 'Div Yield', 'Beta', 'RSI', 'Volume']],
                use_container_width=True, hide_index=True, disabled=True,
                column_config={
                    "Ticker": st.column_config.TextColumn("Ticker", pinned=True, width="small"),
                    "Name": st.column_config.TextColumn("Name", width="medium"),
                    "Sector": st.column_config.TextColumn("Sector", width="small"),
                    "Price": st.column_config.NumberColumn("Price", format="$%.2f", width="small"),
                    "Change %": st.column_config.NumberColumn("Chg %", format="%.2f%%", width="small"),
                    "Market Cap": st.column_config.TextColumn("Mkt Cap", width="small"),
                    "P/E": st.column_config.NumberColumn("P/E", format="%.1f", width="small"),
                    "EPS": st.column_config.NumberColumn("EPS", format="%.2f", width="small"),
                    "Div Yield": st.column_config.TextColumn("Div Yld", width="small"),
                    "Beta": st.column_config.NumberColumn("Beta", format="%.2f", width="small"),
                    "RSI": st.column_config.NumberColumn("RSI", format="%.1f", width="small"),
                    "Volume": st.column_config.TextColumn("Volume", width="small"),
                },
                height=500,
            )

            csv = filtered.to_csv(index=False).encode()
            st.download_button("📥 Download CSV", csv, "screener_results.csv", "text/csv")
