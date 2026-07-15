import streamlit as st


def render():
    st.markdown('<div class="sec-t">Settings</div>', unsafe_allow_html=True)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="card" style="padding:1rem;">', unsafe_allow_html=True)
        st.markdown("#### ⚙️ Dashboard")
        st.toggle("Auto Refresh Data", value=st.session_state.get("auto_refresh", False),
                  key="auto_refresh", help="Auto-refresh market data every 30s")
        refresh_rate = st.slider("Refresh Rate (s)", 10, 120, 30, 10,
                                 key="refresh_rate", disabled=not st.session_state.get("auto_refresh", False))
        st.selectbox("Default Market Focus", ["Global", "US", "India"],
                     key="mkt_focus")
        st.markdown('</div>', unsafe_allow_html=True)

    with c2:
        st.markdown('<div class="card" style="padding:1rem;">', unsafe_allow_html=True)
        st.markdown("#### 📊 Display")
        st.selectbox("Default Chart Period",
                     ["1mo", "3mo", "6mo", "ytd", "1y", "2y", "5y", "max"],
                     index=6, key="default_period")
        st.toggle("Show Sparklines", value=True, key="show_sparklines")
        st.toggle("Compact Mode", value=False, key="compact_mode",
                  help="Reduce spacing between sections")
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown('<div style="margin:0.5rem 0;"></div>', unsafe_allow_html=True)

    st.markdown('<div class="sec-t">Data Management</div>', unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("🗑️ Clear All Cache", use_container_width=True):
            st.cache_data.clear()
            st.rerun()
    with c2:
        if st.button("🔄 Reset Session State", use_container_width=True):
            for k in list(st.session_state.keys()):
                if k not in ("nav",):
                    del st.session_state[k]
            st.rerun()
    with c3:
        if st.button("🔄 Reset Watchlist", use_container_width=True):
            if "user_watchlist" in st.session_state:
                del st.session_state.user_watchlist
            st.rerun()

    st.markdown('<div style="margin:0.5rem 0;"></div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-t">About</div>', unsafe_allow_html=True)
    st.markdown(f"""
    <div class="card">
        <div style="font-size:0.8rem;color:rgba(255,255,255,0.6);line-height:1.6;">
            <strong style="color:#FFF;">Quant Terminal</strong> v2.0<br><br>
            A professional-grade financial intelligence dashboard built with Streamlit and yfinance.<br><br>
            <strong>Data Sources:</strong> Yahoo Finance (yfinance)<br>
            <strong>Framework:</strong> Streamlit + Plotly<br>
            <strong>Features:</strong> Real-time market data, technical indicators, options chain,
            portfolio tracking, stock screener, fundamentals analysis<br><br>
            <span style="color:rgba(255,255,255,0.2);font-size:0.65rem;">
            Disclaimer: For educational purposes only. Not financial advice.
            </span>
        </div>
    </div>
    """, unsafe_allow_html=True)
