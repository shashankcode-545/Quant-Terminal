import streamlit as st
import pandas as pd

from config import WATCHLIST, SECTOR_MAP
from services.market_data import get_watchlist_data
from indicators.technical import _rsi


def _manage_watchlist():
    st.markdown('<div class="sec-t">Manage Watchlist</div>', unsafe_allow_html=True)
    c1, c2 = st.columns([3, 1])
    with c1:
        new = st.text_input("Add ticker", key="wl_add", label_visibility="collapsed",
                            placeholder="Add ticker symbol...").upper().strip()
    with c2:
        if st.button("➕ Add", key="wl_add_btn", use_container_width=True):
            if new and new not in st.session_state.get("user_watchlist", []):
                wl = list(st.session_state.get("user_watchlist", WATCHLIST))
                wl.append(new)
                st.session_state.user_watchlist = wl
                st.rerun()

    current = st.session_state.get("user_watchlist", WATCHLIST)
    if current:
        to_remove = st.multiselect("Select tickers to remove", current, key="wl_remove",
                                   label_visibility="collapsed", placeholder="Remove tickers...")
        if to_remove and st.button("🗑️ Remove Selected", key="wl_rm_btn"):
            st.session_state.user_watchlist = [t for t in current if t not in to_remove]
            st.rerun()
    if st.button("🔄 Reset to default"):
        st.session_state.user_watchlist = WATCHLIST
        st.rerun()


def _watchlist_view():
    wl_list = st.session_state.get("user_watchlist", WATCHLIST)
    st.markdown('<div class="sec-t">Live Watchlist</div>', unsafe_allow_html=True)

    with st.spinner(""):
        full = get_watchlist_data()
        if full is None:
            st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;">No data</div>', unsafe_allow_html=True)
            return

    rows = []
    for sym in wl_list:
        try:
            if sym not in full: continue
            td = full[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2: continue
            ct, cy = td['Close'].iloc[-1], td['Close'].iloc[-2]
            pct = (ct - cy) / cy * 100
            rsi_s = _rsi(td['Close'])
            rsi_v = round(float(rsi_s.iloc[-1]), 1) if not rsi_s.empty else 50
            rows.append({
                'Ticker': sym, 'Sector': SECTOR_MAP.get(sym, 'Other'),
                'Price': round(float(ct), 2), 'Change %': round(float(pct), 2),
                'Volume': td['Volume'].iloc[-1], 'RSI': rsi_v,
            })
        except Exception: continue

    if not rows: return
    df = pd.DataFrame(rows)
    sort_by = st.selectbox("Sort by", ["Ticker", "Change %", "Price", "Volume", "RSI"],
                           index=1, key="wl_sort", label_visibility="collapsed")
    ascending = st.toggle("Ascending", value=False, key="wl_asc")
    df = df.sort_values(by=sort_by, ascending=ascending)

    st.data_editor(
        df,
        column_config={
            "Ticker": st.column_config.TextColumn("Ticker", width="small", pinned=True),
            "Sector": st.column_config.TextColumn("Sector", width="small"),
            "Price": st.column_config.NumberColumn("Price", format="$%.2f", width="small"),
            "Change %": st.column_config.NumberColumn("Chg %", format="%.2f%%", width="small"),
            "Volume": st.column_config.NumberColumn("Volume", format="%.0f", width="small"),
            "RSI": st.column_config.NumberColumn("RSI", format="%.1f", width="small"),
        },
        use_container_width=True, hide_index=True, disabled=True,
        height=min(45 * len(df) + 38, 600),
    )


def render():
    _manage_watchlist()
    st.markdown('<div style="margin:0.5rem 0;"></div>', unsafe_allow_html=True)
    _watchlist_view()
