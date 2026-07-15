import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from config import INDICES, WATCHLIST, MARKET_INTEL, POPULAR_TICKERS, TICKER_DEFAULT, NAV_ITEMS
from utils.formatting import _mc, _dy, _vol, _sf, _usd, _pct, _cls, _arrow, _sign
from utils.market_status import market_status_detailed
from components.charts import sparkline
from indicators.technical import _rsi, _macd, _atr, _adx, _bb


def hdr():
    now_et, us_open, now_ist, in_open = market_status_detailed()
    us_c = "on" if us_open else "off"
    in_c = "on" if in_open else "off"
    st.markdown(f"""
    <div class="hdr">
        <div class="hdr-l">
            <div><div class="hdr-t">Quant <span>Terminal</span></div><div class="hdr-sub">Live Market Intelligence Dashboard</div></div>
        </div>
        <div class="hdr-r">
            <div class="ms"><div class="ms-d {us_c}"></div><div><div class="ms-l {us_c}">{'Open' if us_open else 'Closed'}</div><div class="ms-m">US Markets</div></div></div>
            <div class="ms"><div class="ms-d {in_c}"></div><div><div class="ms-l {in_c}">{'Open' if in_open else 'Closed'}</div><div class="ms-m">India Markets</div></div></div>
            <div class="hdr-clock">{now_ist.strftime("%H:%M")}<div class="d">{now_ist.strftime("%a, %b %d, %Y")}</div></div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def sidebar_ui():
    with st.sidebar:
        st.markdown('<div style="font-size:0.85rem;font-weight:700;color:#FFF;padding:0.4rem 0.5rem;">Quant <span style="color:#4FC3F7;">Terminal</span></div>', unsafe_allow_html=True)
        if st.button("🔍 Search (Ctrl+K)", key="cmd_palette_btn",
                     use_container_width=True,
                     help="Open command palette"):
            st.session_state.show_command_bar = True
            st.rerun()

        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

        nav = st.session_state.get("nav", "Dashboard")
        for ico, label in NAV_ITEMS:
            cls = "active" if nav == label else ""
            if st.button(f"{ico} {label}", key=f"nav_{label}", use_container_width=True,
                         help=f"Go to {label}"):
                st.session_state.nav = label
                st.rerun()

        st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

        with st.expander("Quick Watchlist", expanded=True):
            wl = st.session_state.get("user_watchlist", WATCHLIST)
            for sym in wl[:10]:
                if st.button(sym, key=f"qwl_{sym}", use_container_width=True):
                    st.session_state.ticker = sym
                    st.rerun()

        with st.expander("Recent Searches"):
            recents = st.session_state.get("recents", [])
            if recents:
                for sym in recents[:5]:
                    if st.button(sym, key=f"qrec_{sym}", use_container_width=True):
                        st.session_state.ticker = sym
                        st.rerun()

        with st.expander("Quick Links"):
            st.markdown('<div style="font-size:0.6rem;color:rgba(255,255,255,0.3);">Use the nav buttons above or Settings page for full preferences.</div>', unsafe_allow_html=True)


def search_area():
    ticker = st.text_input("Ticker", value=st.session_state.get("ticker", TICKER_DEFAULT),
                           key="tkr", label_visibility="collapsed",
                           placeholder="Search ticker symbol...").upper().strip()
    st.session_state.ticker = ticker if ticker else TICKER_DEFAULT
    ticker = st.session_state.ticker
    recents = st.session_state.setdefault("recents", [])
    if ticker and ticker not in recents and ticker != TICKER_DEFAULT:
        recents.insert(0, ticker)
        st.session_state.recents = recents[:10]

    sugg_html = '<div style="margin-bottom:0.3rem;">'
    for s in POPULAR_TICKERS[:8]:
        active = 'style="color:#4FC3F7;background:rgba(79,195,247,0.15);"' if s == ticker else ""
        sugg_html += f'<span class="sugg" {active} onclick="navigator.clipboard.writeText(\'{s}\').then(()=>{{document.querySelector(\'input[placeholder*=\'Search\']\').value=\'{s}\';document.querySelector(\'input[placeholder*=\'Search\']\').dispatchEvent(new Event(\'input\',{{bubbles:true}}));}})" style="cursor:pointer">{s}</span>'
    sugg_html += '</div>'
    st.markdown(sugg_html, unsafe_allow_html=True)
    return ticker


def kpi_cards(data):
    st.markdown('<div class="sec-t">Market Snapshot</div>', unsafe_allow_html=True)
    cols = st.columns(len(INDICES))
    for col, name in zip(cols, INDICES):
        with col:
            d = data.get(name)
            if d is None:
                st.markdown(f'<div class="kpi"><div class="kpi-n">{name}</div><div class="kpi-p" style="font-size:0.85rem;color:rgba(255,255,255,0.15);">N/A</div></div>', unsafe_allow_html=True)
            else:
                cls = "bull" if d["pct"] >= 0 else "bear"
                p = f"{d['price']:,.2f}" if d["price"] >= 1 else f"{d['price']:.4f}"
                st.markdown(f'<div class="kpi {cls}"><div class="kpi-n">{name}</div><div class="kpi-p">{p}</div><div class="kpi-c {_cls(d["pct"])}">{_arrow(d["pct"])} {_sign(d["pct"])}{d["pct"]:.2f}%</div><div class="kpi-hl">H {d["high"]:,.2f} &nbsp; L {d["low"]:,.2f}</div></div>', unsafe_allow_html=True)
                sp = d.get("spark")
                if sp is not None and len(sp) > 1:
                    fig = sparkline(sp, color="#00C853" if d["pct"] >= 0 else "#FF5252")
                    if fig: st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def info_card(info, ticker):
    if info is None:
        st.markdown(f'<div class="card"><div class="info-t">{ticker}</div><div style="color:rgba(255,255,255,0.15);font-size:0.7rem;text-align:center;padding:0.5rem 0;">No data</div></div>', unsafe_allow_html=True)
        return
    pct = info.get("pct")
    pct_s = f'<span class="{_cls(pct)}" style="font-size:0.8rem;font-weight:600;">{_arrow(pct)} {_sign(pct)}{pct:.2f}%</span>' if pct is not None else ""
    rec = info.get("rec")
    badge = ""
    if rec:
        rc = rec.lower()
        if rc in ("buy","strong_buy"): badge = f'<span class="badge {"strong-buy" if rc=="strong_buy" else "buy"}">{rec.replace("_"," ")}</span>'
        elif rc in ("sell","strong_sell"): badge = f'<span class="badge sell">{rec.replace("_"," ")}</span>'
        else: badge = f'<span class="badge hold">{rec.replace("_"," ")}</span>'
    price = info.get("price")
    price_s = f"${price:,.2f}" if price is not None else "N/A"
    emp = info.get('employees')
    emp_s = f"{emp:,}" if emp else "N/A"
    loc = ', '.join(filter(None, [info.get('city'), info.get('state'), info.get('country')])) or "N/A"
    st.markdown(f"""
    <div class="card" style="padding:0.75rem;">
        <div style="display:flex;align-items:center;gap:0.5rem;margin-bottom:0.4rem;">
            <div style="flex:1;"><div class="info-t">{info.get('name')}</div><div style="font-size:0.55rem;color:rgba(255,255,255,0.2);">{info.get('exchange','')} · {ticker} · {info.get('currency','')}</div></div>
            {badge}
        </div>
        <div style="display:flex;align-items:baseline;gap:0.5rem;margin-bottom:0.4rem;padding-bottom:0.35rem;border-bottom:1px solid rgba(255,255,255,0.05);">
            <span style="font-size:1.1rem;font-weight:700;color:#FFF;">{price_s}</span>{pct_s}
        </div>
        <div class="info-r"><span class="info-l">Sector</span><span class="info-v">{info.get('sector') or 'N/A'}</span></div>
        <div class="info-r"><span class="info-l">Industry</span><span class="info-v">{info.get('industry') or 'N/A'}</span></div>
        <div class="info-r"><span class="info-l">CEO</span><span class="info-v">{info.get('ceo') or 'N/A'}</span></div>
        <div class="info-r"><span class="info-l">Employees</span><span class="info-v">{emp_s}</span></div>
        <div class="info-r"><span class="info-l">HQ</span><span class="info-v">{loc}</span></div>
        <div class="info-r"><span class="info-l">Website</span><span class="info-v" style="font-size:0.6rem;">{info.get('website') or 'N/A'}</span></div>
        <div style="margin:0.35rem 0;border-top:1px solid rgba(255,255,255,0.05);"></div>
        <div class="info-r"><span class="info-l">Market Cap</span><span class="info-v">{_mc(info.get('market_cap'))}</span></div>
        <div class="info-r"><span class="info-l">Enterprise Val</span><span class="info-v">{_mc(info.get('enterprise_value'))}</span></div>
        <div class="info-r"><span class="info-l">P/E</span><span class="info-v">{_sf(info.get('pe'))}</span></div>
        <div class="info-r"><span class="info-l">Fwd P/E</span><span class="info-v">{_sf(info.get('forward_pe'))}</span></div>
        <div class="info-r"><span class="info-l">PEG</span><span class="info-v">{_sf(info.get('peg'))}</span></div>
        <div class="info-r"><span class="info-l">EPS</span><span class="info-v">{_sf(info.get('eps'))}</span></div>
        <div class="info-r"><span class="info-l">Book Value</span><span class="info-v">{_sf(info.get('book_value'))}</span></div>
        <div class="info-r"><span class="info-l">Div Yield</span><span class="info-v">{_dy(info.get('div_yield'))}</span></div>
        <div class="info-r"><span class="info-l">Beta</span><span class="info-v">{_sf(info.get('beta'))}</span></div>
        <div class="info-r"><span class="info-l">52W High</span><span class="info-v">{_usd(info.get('high_52w'))}</span></div>
        <div class="info-r"><span class="info-l">52W Low</span><span class="info-v">{_usd(info.get('low_52w'))}</span></div>
        <div class="info-r"><span class="info-l">Avg Volume</span><span class="info-v">{_vol(info.get('avg_volume'))}</span></div>
        <div class="info-r"><span class="info-l">Target</span><span class="info-v">{_usd(info.get('target'))}</span></div>
        <div style="margin:0.35rem 0;border-top:1px solid rgba(255,255,255,0.05);"></div>
        <div class="info-r"><span class="info-l">ROE</span><span class="info-v">{_pct(info.get('roe'))}</span></div>
        <div class="info-r"><span class="info-l">ROA</span><span class="info-v">{_pct(info.get('roa'))}</span></div>
        <div class="info-r"><span class="info-l">D/E</span><span class="info-v">{_sf(info.get('debt_to_equity'))}</span></div>
        <div class="info-r"><span class="info-l">Current Ratio</span><span class="info-v">{_sf(info.get('current_ratio'))}</span></div>
        <div class="info-r"><span class="info-l">Profit Margin</span><span class="info-v">{_pct(info.get('profit_margin'))}</span></div>
        <div class="info-r" style="border-bottom:none;"><span class="info-l">Op. Margin</span><span class="info-v">{_pct(info.get('op_margin'))}</span></div>
    </div>
    """, unsafe_allow_html=True)


def _mover_html(title, df, show_vol=False):
    html = f'<div class="card card-sm"><div class="sec-t">{title}</div>'
    if df is not None and not df.empty:
        for idx, row in df.iterrows():
            rank = int(df.index.get_loc(idx)) + 1
            html += f'<div class="mr"><span class="mr-r">{rank}</span><span class="mr-t">{row["Ticker"]}</span>'
            if show_vol:
                html += f'<span class="mr-v">{_vol(row["Volume"])}</span>'
            html += f'<span class="mr-p">${row["Price"]:.2f}</span><span class="mr-c {_cls(row["Change %"])}">{_arrow(row["Change %"])} {_sign(row["Change %"])}{row["Change %"]:.2f}%</span></div>'
    else:
        html += '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;padding:0.35rem 0;">No data</div>'
    html += "</div>"
    return html


def movers(gainers, losers, active, breakouts):
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(_mover_html("Top Gainers", gainers), unsafe_allow_html=True)
    with c2: st.markdown(_mover_html("Top Losers", losers), unsafe_allow_html=True)
    with c3: st.markdown(_mover_html("Most Active", active, show_vol=True), unsafe_allow_html=True)
    b_html = f'<div class="card card-sm"><div class="sec-t">52W Breakouts</div>'
    if breakouts is not None and not breakouts.empty:
        for idx, row in breakouts.iterrows():
            rank = int(breakouts.index.get_loc(idx)) + 1
            b_html += f'<div class="mr"><span class="mr-r">{rank}</span><span class="mr-t">{row["Ticker"]}</span><span class="mr-p">${row["Price"]:.2f}</span><span class="mr-c {_cls(row["PctHigh"])}">{_sign(row["PctHigh"])}{row["PctHigh"]:.2f}%</span></div>'
    else:
        b_html += '<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;padding:0.35rem 0;">No data</div>'
    b_html += "</div>"
    with c4: st.markdown(b_html, unsafe_allow_html=True)


def breadth(adv, dec, ratio, nh):
    c1, c2, c3, c4 = st.columns(4)
    with c1: st.markdown(f'<div class="card card-sm bc"><div class="bc-v up">{adv}</div><div class="bc-l">Advancers</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="card card-sm bc"><div class="bc-v dn">{dec}</div><div class="bc-l">Decliners</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if ratio>=1 else "dn"}">{ratio:.2f}</div><div class="bc-l">A/D Ratio</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="card card-sm bc"><div class="bc-v up">{nh}</div><div class="bc-l">New Highs</div></div>', unsafe_allow_html=True)


def tech_indicators(hist):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Technical Indicators</div></div>', unsafe_allow_html=True)
    if hist.empty or len(hist) < 50:
        return
    close, high, low = hist['Close'], hist['High'], hist['Low']
    rsi_s = _rsi(close); macd_l, sig_l, _ = _macd(close); atr_s = _atr(high, low, close)
    adx_s, pdi, mdi = _adx(high, low, close); bb_u, bb_m, bb_l = _bb(close)
    rsi_v = rsi_s.iloc[-1] if not rsi_s.empty else 50
    macd_v = macd_l.iloc[-1] if not macd_l.empty else 0
    sig_v = sig_l.iloc[-1] if not sig_l.empty else 0
    atr_v = atr_s.iloc[-1] if not atr_s.empty else 0
    adx_v = adx_s.iloc[-1] if not adx_s.empty else 0
    pdi_v = pdi.iloc[-1] if not pdi.empty else 0
    mdi_v = mdi.iloc[-1] if not mdi.empty else 0
    last_c = close.iloc[-1]
    bb_pos = ((last_c - bb_m.iloc[-1]) / ((bb_u.iloc[-1] - bb_l.iloc[-1]) / 2) * 100) if not bb_u.empty and not bb_l.empty and bb_m.iloc[-1] else 0
    rsi_color = "#00C853" if rsi_v <= 30 else ("#FF5252" if rsi_v >= 70 else "#FFD600")
    macd_dir = "Bullish" if macd_v > sig_v else "Bearish"
    adx_label = "Strong" if adx_v >= 25 else "Weak"
    bb_pct = min(max(bb_pos, -100), 100)
    bar_pct = (bb_pct + 100) / 2
    bb_bar_color = "#00C853" if abs(bb_pct) < 30 else ("#FFD600" if abs(bb_pct) < 70 else "#FF5252")
    bb_label = "Upper" if bb_pct > 50 else ("Lower" if bb_pct < -50 else "Middle")
    trend_str = "Strong ↑" if adx_v >= 30 and pdi_v > mdi_v else ("Strong ↓" if adx_v >= 30 and mdi_v > pdi_v else ("Weak ↑" if pdi_v > mdi_v else "Weak ↓"))

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-v" style="color:{rsi_color};">{rsi_v:.1f}</div><div class="gauge-l">RSI</div><div style="margin-top:4px;height:3px;background:rgba(255,255,255,0.05);border-radius:2px;overflow:hidden;"><div style="height:100%;width:{min(rsi_v,100)}%;background:linear-gradient(90deg,#00C853,#FFD600,#FF5252);border-radius:2px;"></div></div><div style="font-size:0.5rem;color:rgba(255,255,255,0.2);margin-top:2px;">{"Oversold" if rsi_v<=30 else "Overbought" if rsi_v>=70 else "Neutral"}</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-v {_cls(macd_v-sig_v)}">{macd_v:.2f}</div><div class="gauge-l">MACD</div><div style="font-size:0.55rem;margin-top:2px;"><span class="{_cls(macd_v-sig_v)}">{macd_dir}</span></div><div style="font-size:0.5rem;color:rgba(255,255,255,0.2);margin-top:1px;">Signal {sig_v:.2f}</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-v">{atr_v:.2f}</div><div class="gauge-l">ATR</div><div style="font-size:0.5rem;color:rgba(255,255,255,0.2);margin-top:2px;">Volatility</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-v {_cls(adx_v-25)}">{adx_v:.1f}</div><div class="gauge-l">ADX</div><div style="margin-top:4px;height:3px;background:rgba(255,255,255,0.05);border-radius:2px;overflow:hidden;"><div style="height:100%;width:{min(adx_v*2,100)}%;background:linear-gradient(90deg,#FF5252,#FFD600,#00C853);border-radius:2px;"></div></div><div style="font-size:0.5rem;color:rgba(255,255,255,0.2);margin-top:2px;">{adx_label} Trend</div></div>', unsafe_allow_html=True)
    with c5: st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-v {_cls(bb_pct)}">{bb_pct:.0f}%</div><div class="gauge-l">Bollinger</div><div style="margin-top:4px;height:3px;background:rgba(255,255,255,0.05);border-radius:2px;overflow:hidden;position:relative;"><div style="height:100%;width:100%;border-radius:2px;background:linear-gradient(90deg,#FF5252,#FFD600,#00C853);"></div><div style="position:absolute;top:-2px;left:{bar_pct}%;width:6px;height:6px;border-radius:50%;background:{bb_bar_color};transform:translateX(-50%);box-shadow:0 0 6px {bb_bar_color};"></div></div><div style="font-size:0.5rem;color:rgba(255,255,255,0.2);margin-top:2px;">{bb_label}</div></div>', unsafe_allow_html=True)
    with c6: st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-v {_cls(0 if "↓" in trend_str else 1)}">{trend_str.split()[-1]}</div><div class="gauge-l">Trend</div><div style="font-size:0.5rem;color:rgba(255,255,255,0.2);margin-top:2px;">{trend_str}</div></div>', unsafe_allow_html=True)


def watchlist_table(wl_data):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Watchlist</div></div>', unsafe_allow_html=True)
    if wl_data is None:
        return
    rows = []
    wl = st.session_state.get("user_watchlist", WATCHLIST)
    for sym in wl:
        try:
            if sym not in wl_data: continue
            td = wl_data[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2: continue
            ct, cy = td['Close'].iloc[-1], td['Close'].iloc[-2]
            pct = (ct - cy) / cy * 100
            rsi_s = _rsi(td['Close'])
            rsi_v = rsi_s.iloc[-1] if not rsi_s.empty else 50
            rows.append({'Ticker': sym, 'Price': round(float(ct), 2),
                         'Change %': round(float(pct), 2), 'Volume': td['Volume'].iloc[-1],
                         'RSI': round(float(rsi_v), 1)})
        except Exception: continue
    if not rows: return
    df = pd.DataFrame(rows)
    df['Trend'] = df['Change %'].apply(lambda x: "↑" if x > 0 else "↓")
    def sig(r):
        sc = (1 if r['Change %'] > 0 else 0)+(1 if r['RSI']<40 else 0)-(1 if r['RSI']>70 else 0)+(1 if r['Change %']>2 else 0)-(1 if r['Change %']<-2 else 0)
        return "BUY" if sc>=2 else ("SELL" if sc<=-2 else "HOLD")
    df['Signal'] = df.apply(sig, axis=1)

    col_csv, _ = st.columns([1, 5])
    with col_csv:
        csv = df.to_csv(index=False).encode()
        st.download_button("📥 CSV", csv, "watchlist.csv", "text/csv", key="wl_csv")

    html = '<div class="card" style="padding:0;overflow-x:auto;"><table style="width:100%;border-collapse:collapse;font-size:0.65rem;">'
    html += '<thead><tr style="border-bottom:1px solid rgba(255,255,255,0.07);background:rgba(255,255,255,0.015);">'
    for col in ["Ticker","Price","Chg %","Volume","RSI","Trend","Signal"]:
        al = "left" if col in ("Ticker","Signal") else "right"
        html += f'<th style="text-align:{al};padding:0.4rem 0.45rem;color:rgba(255,255,255,0.25);font-weight:600;font-size:0.55rem;text-transform:uppercase;letter-spacing:0.5px;">{col}</th>'
    html += "</tr></thead><tbody>"
    for _, r in df.iterrows():
        is_up = r['Change %'] >= 0
        bg = "rgba(0,200,83,0.035)" if is_up else "rgba(255,82,82,0.035)"
        cs = "+" if is_up else ""
        sig_s = r['Signal']
        sig_cls = "buy" if sig_s=="BUY" else ("sell" if sig_s=="SELL" else "hold")
        html += f'<tr style="background:{bg};border-bottom:1px solid rgba(255,255,255,0.02);">'
        html += f'<td style="text-align:left;padding:0.35rem 0.45rem;color:#FFF;font-weight:600;">{r["Ticker"]}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:#FFF;">{r["Price"]:.2f}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:{"#00C853" if is_up else "#FF5252"};font-weight:600;">{cs}{r["Change %"]:.2f}%</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:rgba(255,255,255,0.35);">{_vol(r["Volume"])}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:#FFF;">{r["RSI"]}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:{"#00C853" if is_up else "#FF5252"};">{r["Trend"]}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;"><span class="badge {sig_cls}">{sig_s}</span></td></tr>'
    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)


def ohlc_table(hist):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Recent OHLC</div></div>', unsafe_allow_html=True)
    if hist.empty:
        return
    df = hist.copy()
    df["Chg %"] = df["Close"].pct_change() * 100
    df = df.dropna().tail(20).iloc[::-1]

    col_csv, _ = st.columns([1, 5])
    with col_csv:
        csv = df.reset_index()[["Date" if "Date" in df.reset_index() else df.index.name or "Date",
                                "Open","High","Low","Close","Volume","Chg %"]].to_csv(index=False).encode()
        st.download_button("📥 CSV", csv, "ohlc.csv", "text/csv", key="ohlc_csv")

    html = '<div class="card" style="padding:0;overflow-x:auto;"><table style="width:100%;border-collapse:collapse;font-size:0.65rem;">'
    html += '<thead><tr style="border-bottom:1px solid rgba(255,255,255,0.07);background:rgba(255,255,255,0.015);position:sticky;top:0;">'
    for col in ["Date","Open","High","Low","Close","Vol","Chg %"]:
        al = "left" if col=="Date" else "right"
        html += f'<th style="text-align:{al};padding:0.4rem 0.45rem;color:rgba(255,255,255,0.25);font-weight:600;font-size:0.55rem;text-transform:uppercase;letter-spacing:0.5px;">{col}</th>'
    html += "</tr></thead><tbody>"
    for idx in range(len(df)):
        row = df.iloc[idx]; chg = row["Chg %"]; is_up = chg >= 0
        bg = "rgba(0,200,83,0.045)" if is_up else "rgba(255,82,82,0.045)"
        cc = "#00C853" if is_up else "#FF5252"; cs = "+" if is_up else ""
        html += f'<tr style="background:{bg};border-bottom:1px solid rgba(255,255,255,0.02);">'
        html += f'<td style="text-align:left;padding:0.35rem 0.45rem;color:rgba(255,255,255,0.45);font-weight:500;">{row.name.strftime("%b %d, %Y")}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:#FFF;">{row["Open"]:.2f}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:#FFF;">{row["High"]:.2f}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:#FFF;">{row["Low"]:.2f}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:#FFF;font-weight:600;">{row["Close"]:.2f}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:rgba(255,255,255,0.35);">{_vol(row["Volume"])}</td>'
        html += f'<td style="text-align:right;padding:0.35rem 0.45rem;color:{cc};font-weight:600;">{cs}{chg:.2f}%</td></tr>'
    html += "</tbody></table></div>"
    st.markdown(html, unsafe_allow_html=True)


def market_intel_ui(mi):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Market Intelligence</div></div>', unsafe_allow_html=True)
    cols = st.columns(len(MARKET_INTEL) + 1)
    items = list(MARKET_INTEL.items()) + [("Fear & Greed", None)]
    for col, (name, _) in zip(cols, items):
        with col:
            d = mi.get(name)
            if d is None:
                st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-l" style="font-size:0.65rem;">{name}</div><div style="color:rgba(255,255,255,0.12);font-size:0.7rem;margin-top:3px;">N/A</div></div>', unsafe_allow_html=True)
            else:
                p = f"{d['price']:,.2f}" if d['price'] >= 1 else f"{d['price']:.4f}"
                if name == "Fear & Greed":
                    fg = float(d['price'])
                    fg_cls = "up" if fg >= 50 else "dn"
                    fg_lbl = "Greed" if fg >= 50 else "Fear"
                    st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-l" style="font-size:0.65rem;">{name}</div><div class="gauge-v {fg_cls}" style="font-size:1.3rem;">{fg:.0f}</div><div style="font-size:0.6rem;font-weight:600;margin-top:1px;"><span class="{fg_cls}">{fg_lbl}</span></div><div style="margin-top:4px;height:3px;background:rgba(255,255,255,0.05);border-radius:2px;overflow:hidden;"><div style="height:100%;width:{fg}%;background:linear-gradient(90deg,#FF5252,#FFD600,#00C853);border-radius:2px;"></div></div></div>', unsafe_allow_html=True)
                else:
                    pct = d.get('pct')
                    pct_s = f'<span class="{_cls(pct)}" style="font-size:0.6rem;font-weight:600;">{_arrow(pct)} {_sign(pct)}{pct:.2f}%</span>' if pct is not None else ""
                    st.markdown(f'<div class="card card-sm" style="text-align:center;"><div class="gauge-l" style="font-size:0.65rem;">{name}</div><div style="font-size:0.9rem;font-weight:700;color:#FFF;margin-top:2px;">{p}</div>{pct_s}</div>', unsafe_allow_html=True)


def news_panel(articles):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Latest News</div></div>', unsafe_allow_html=True)
    if not articles:
        st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;padding:0.35rem 0;">No recent news</div>', unsafe_allow_html=True)
        return
    html = '<div class="card" style="padding:0.5rem 0.75rem;">'
    for a in articles:
        dt = a.get('time')
        ts = dt.strftime("%H:%M") if dt else ""
        html += f'<div style="padding:0.35rem 0;border-bottom:1px solid rgba(255,255,255,0.03);"><div style="display:flex;justify-content:space-between;align-items:flex-start;gap:0.5rem;"><div style="flex:1;"><a href="{a.get("link","#")}" target="_blank" style="text-decoration:none;"><div style="font-size:0.72rem;font-weight:500;color:rgba(255,255,255,0.85);line-height:1.3;">{a["title"]}</div></a><div style="font-size:0.55rem;color:rgba(255,255,255,0.25);margin-top:2px;">{a.get("source","")}</div></div><div style="font-size:0.55rem;color:rgba(255,255,255,0.2);white-space:nowrap;">{ts}</div></div></div>'
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)


def ai_signal_panel():
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">AI Signal · CreditSentinel</div></div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="card" style="text-align:center;">
        <div style="display:flex;justify-content:center;gap:2rem;margin-bottom:0.6rem;">
            <div><div style="font-size:1.1rem;font-weight:700;color:#00C853;">BUY</div><div class="gauge-l">Signal</div></div>
            <div><div style="font-size:1.1rem;font-weight:700;color:#FFF;">87%</div><div class="gauge-l">Confidence</div></div>
            <div><div style="font-size:1.1rem;font-weight:700;color:#FFD600;">18</div><div class="gauge-l">Risk Score</div></div>
        </div>
        <div style="margin:0.35rem 0;"><div style="display:flex;justify-content:space-between;font-size:0.55rem;color:rgba(255,255,255,0.25);margin-bottom:2px;"><span>Expected Drawdown</span><span style="color:#FF5252;font-weight:600;">4.2%</span></div></div>
        <div style="margin:0.35rem 0;"><div class="gauge-l" style="margin-bottom:3px;">Confidence Meter</div><div style="height:4px;background:rgba(255,255,255,0.05);border-radius:2px;overflow:hidden;"><div style="height:100%;width:87%;background:linear-gradient(90deg,#FFD600,#00C853);border-radius:2px;"></div></div></div>
        <div style="margin-top:0.4rem;"><span class="badge strong-buy">BUY</span> <span style="font-size:0.55rem;color:rgba(255,255,255,0.2);margin-left:0.3rem;">Recommendation</span></div>
        <div style="font-size:0.5rem;color:rgba(255,255,255,0.12);margin-top:0.5rem;">AI model will be powered by CreditSentinel</div>
    </div>
    """, unsafe_allow_html=True)


def risk_analytics(risk):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Risk Analytics</div></div>', unsafe_allow_html=True)
    if risk is None:
        st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;padding:0.35rem 0;">Not enough data</div>', unsafe_allow_html=True)
        return
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if risk["volatility"]<0.3 else "dn"}">{risk["volatility"]*100:.1f}%</div><div class="bc-l">Volatility</div></div>', unsafe_allow_html=True)
    with c2: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if risk.get("beta") and risk["beta"]<1.2 else "dn"}">{_sf(risk.get("beta"))}</div><div class="bc-l">Beta</div></div>', unsafe_allow_html=True)
    with c3: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if risk["sharpe"]>1 else "dn"}">{risk["sharpe"]:.2f}</div><div class="bc-l">Sharpe</div></div>', unsafe_allow_html=True)
    with c4: st.markdown(f'<div class="card card-sm bc"><div class="bc-v {"up" if risk["sortino"]>1 else "dn"}">{risk["sortino"]:.2f}</div><div class="bc-l">Sortino</div></div>', unsafe_allow_html=True)
    with c5: st.markdown(f'<div class="card card-sm bc"><div class="bc-v dn">{risk["max_drawdown"]*100:.1f}%</div><div class="bc-l">Max DD</div></div>', unsafe_allow_html=True)
    with c6: st.markdown(f'<div class="card card-sm bc"><div class="bc-v dn">{risk["var_95"]*100:.2f}%</div><div class="bc-l">VaR 95%</div></div>', unsafe_allow_html=True)


def sector_heatmap(sec_perf):
    st.markdown('<div style="margin-top:0.6rem;"><div class="sec-t">Sector Performance</div></div>', unsafe_allow_html=True)
    if not sec_perf:
        st.markdown('<div style="color:rgba(255,255,255,0.12);font-size:0.65rem;padding:0.35rem 0;">No data</div>', unsafe_allow_html=True)
        return

    sorted_sec = sorted(sec_perf.items(), key=lambda x: x[1], reverse=True)
    fig = go.Figure()
    colors = ['#00C853' if v >= 0 else '#FF5252' for _, v in sorted_sec]
    alphas = [min(abs(v)/max(abs(s[1]) for s in sorted_sec)*0.8+0.2, 1) if max(abs(s[1]) for s in sorted_sec) > 0 else 0.5 for _, v in sorted_sec]
    fig.add_trace(go.Bar(
        x=[v for _, v in sorted_sec],
        y=[k for k, _ in sorted_sec],
        orientation='h',
        marker=dict(color=colors, opacity=alphas, line=dict(width=0)),
        text=[f'{v:+.2f}%' for _, v in sorted_sec],
        textposition='outside',
        textfont=dict(size=9, color='rgba(255,255,255,0.7)'),
        showlegend=False,
    ))
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=80, r=60, t=6, b=6), height=200,
        xaxis=dict(visible=False, fixedrange=True),
        yaxis=dict(showgrid=False, zeroline=False, tickfont=dict(size=8, color='rgba(255,255,255,0.5)'), fixedrange=True),
    )
    st.plotly_chart(fig, width='stretch', config={'displayModeBar': False})


def ftr():
    st.markdown('<div class="ftr">Powered by Python <span>•</span> Streamlit <span>•</span> Plotly <span>•</span> yfinance</div>', unsafe_allow_html=True)
