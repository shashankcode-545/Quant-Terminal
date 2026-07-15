import streamlit as st


def _css():
    st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:opsz@14..32&display=swap');
    * { font-family: 'Inter', -apple-system, sans-serif; }
    .stApp { background-color: #0E1117; }
    .main > div { padding: 0 1.25rem; }
    section[data-testid="stSidebar"] { background:linear-gradient(180deg,rgba(14,17,23,0.98),rgba(22,27,34,0.95))!important; border-right:1px solid rgba(255,255,255,0.05)!important; }

    .hdr { display:flex; justify-content:space-between; align-items:center; padding:0.6rem 0; border-bottom:1px solid rgba(255,255,255,0.06); margin-bottom:0.85rem; }
    .hdr-l { display:flex; align-items:center; gap:1rem; }
    .hdr-t { font-size:1.25rem; font-weight:700; color:#FFF; letter-spacing:-0.3px; }
    .hdr-t span { color:#4FC3F7; }
    .hdr-sub { font-size:0.65rem; color:rgba(255,255,255,0.3); margin-top:1px; letter-spacing:0.2px; }
    .hdr-r { display:flex; align-items:center; gap:1.25rem; }
    .hdr-clock { font-size:0.75rem; color:rgba(255,255,255,0.45); font-variant-numeric:tabular-nums; text-align:right; line-height:1.3; }
    .hdr-clock .d { font-size:0.65rem; color:rgba(255,255,255,0.25); }
    .ms { display:flex; align-items:center; gap:0.35rem; }
    .ms-d { width:7px; height:7px; border-radius:50%; }
    .ms-d.on { background:#00C853; box-shadow:0 0 8px rgba(0,200,83,0.6); }
    .ms-d.off { background:#FF5252; box-shadow:0 0 8px rgba(255,82,82,0.3); }
    .ms-l { font-size:0.6rem; font-weight:600; letter-spacing:0.2px; text-transform:uppercase; }
    .ms-l.on { color:#00C853; }
    .ms-l.off { color:#FF5252; }
    .ms-m { font-size:0.5rem; color:rgba(255,255,255,0.2); text-transform:uppercase; letter-spacing:0.3px; margin-top:1px; }

    .card { background:linear-gradient(145deg,rgba(22,27,34,0.95),rgba(22,27,34,0.85)); backdrop-filter:blur(12px); border-radius:10px; padding:1rem; border:1px solid rgba(255,255,255,0.06); box-shadow:0 4px 16px rgba(0,0,0,0.25); transition:all .3s cubic-bezier(.4,0,.2,1); height:100%; }
    .card:hover { transform:translateY(-1px); border-color:rgba(79,195,247,0.15); box-shadow:0 8px 28px rgba(0,0,0,0.35); }
    .card-sm { padding:0.7rem; }
    .card-flat { background:transparent; border:none; box-shadow:none; padding:0; }

    .kpi { background:linear-gradient(145deg,rgba(22,27,34,0.95),rgba(22,27,34,0.85)); backdrop-filter:blur(12px); border-radius:10px; padding:0.75rem 0.6rem; border:1px solid rgba(255,255,255,0.06); box-shadow:0 4px 16px rgba(0,0,0,0.25); text-align:center; transition:all .3s cubic-bezier(.4,0,.2,1); height:100%; border-left:3px solid rgba(255,255,255,0.1); }
    .kpi.bull { border-left-color:#00C853; }
    .kpi.bear { border-left-color:#FF5252; }
    .kpi:hover { transform:translateY(-2px); border-color:rgba(79,195,247,0.2); box-shadow:0 8px 28px rgba(0,0,0,0.35); }
    .kpi-n { font-size:0.58rem; font-weight:600; color:rgba(255,255,255,0.38); text-transform:uppercase; letter-spacing:0.7px; margin-bottom:0.2rem; }
    .kpi-p { font-size:1rem; font-weight:700; color:#FFF; margin-bottom:0.1rem; letter-spacing:-0.2px; }
    .kpi-c { font-size:0.68rem; font-weight:600; font-variant-numeric:tabular-nums; }
    .kpi-hl { font-size:0.5rem; color:rgba(255,255,255,0.2); margin-top:0.12rem; }
    .up { color:#00C853; }
    .dn { color:#FF5252; }

    .sec-t { font-size:0.68rem; font-weight:700; color:rgba(255,255,255,0.4); text-transform:uppercase; letter-spacing:1px; margin-bottom:0.5rem; padding-bottom:0.35rem; border-bottom:1px solid rgba(255,255,255,0.05); }

    .mr { display:flex; align-items:center; padding:0.3rem 0; border-bottom:1px solid rgba(255,255,255,0.03); }
    .mr:last-child { border-bottom:none; }
    .mr-r { width:1.1rem; font-size:0.55rem; color:rgba(255,255,255,0.18); font-weight:600; }
    .mr-t { flex:1; font-size:0.7rem; font-weight:600; color:#FFF; letter-spacing:0.15px; }
    .mr-p { font-size:0.65rem; color:rgba(255,255,255,0.4); margin-right:0.4rem; min-width:2.8rem; text-align:right; }
    .mr-c { font-size:0.68rem; font-weight:600; min-width:3.5rem; text-align:right; }
    .mr-v { font-size:0.6rem; color:rgba(255,255,255,0.25); min-width:2.5rem; text-align:right; }

    .info-t { font-size:0.8rem; font-weight:700; color:#FFF; margin-bottom:0.4rem; }
    .info-r { display:flex; justify-content:space-between; padding:0.25rem 0; border-bottom:1px solid rgba(255,255,255,0.03); }
    .info-r:last-child { border-bottom:none; }
    .info-l { font-size:0.63rem; color:rgba(255,255,255,0.32); font-weight:500; }
    .info-v { font-size:0.67rem; font-weight:600; color:#FFF; }

    .bc { text-align:center; padding:0.4rem; }
    .bc-v { font-size:1.3rem; font-weight:700; }
    .bc-l { font-size:0.55rem; color:rgba(255,255,255,0.28); text-transform:uppercase; letter-spacing:0.5px; margin-top:0.1rem; }
    .gauge-v { font-size:1.1rem; font-weight:700; }
    .gauge-l { font-size:0.55rem; color:rgba(255,255,255,0.3); text-transform:uppercase; letter-spacing:0.5px; }
    .badge { display:inline-block; padding:0.08rem 0.35rem; border-radius:4px; font-size:0.5rem; font-weight:700; text-transform:uppercase; letter-spacing:0.3px; }
    .badge.buy { background:rgba(0,200,83,0.15); color:#00C853; }
    .badge.sell { background:rgba(255,82,82,0.15); color:#FF5252; }
    .badge.hold { background:rgba(255,193,7,0.15); color:#FFD600; }
    .badge.strong-buy { background:rgba(0,200,83,0.22); color:#00E676; }

    .wl-r { display:flex; align-items:center; padding:0.3rem 0.35rem; border-bottom:1px solid rgba(255,255,255,0.03); border-radius:4px; cursor:pointer; transition:background .15s; }
    .wl-r:hover { background:rgba(79,195,247,0.06); }
    .wl-r:last-child { border-bottom:none; }
    .wl-s { font-size:0.65rem; font-weight:600; color:#FFF; width:4rem; }
    .wl-p { font-size:0.65rem; color:rgba(255,255,255,0.45); width:3.2rem; text-align:right; }
    .wl-c { font-size:0.65rem; font-weight:600; width:2.8rem; text-align:right; }

    .ftr { text-align:center; padding:0.85rem 0; border-top:1px solid rgba(255,255,255,0.04); margin-top:0.85rem; color:rgba(255,255,255,0.18); font-size:0.65rem; letter-spacing:0.5px; }
    .ftr span { margin:0 0.3rem; color:rgba(255,255,255,0.08); }

    .stTextInput>div>div>input { background-color:rgba(22,27,34,0.9)!important; border:1px solid rgba(255,255,255,0.08)!important; border-radius:8px!important; color:#FFF!important; font-size:0.75rem!important; padding:0.35rem 0.6rem!important; }
    .stTextInput>div>div>input:focus { border-color:#4FC3F7!important; box-shadow:0 0 0 1px rgba(79,195,247,0.2)!important; }
    .stButton>button { background:transparent!important; border:1px solid rgba(255,255,255,0.08)!important; border-radius:6px!important; color:rgba(255,255,255,0.4)!important; font-size:0.68rem!important; font-weight:500!important; padding:0.18rem 0.35rem!important; transition:all .2s!important; }
    .stButton>button:hover { border-color:rgba(79,195,247,0.3)!important; color:rgba(255,255,255,0.7)!important; }
    .stButton>button[kind="primary"] { background:rgba(79,195,247,0.1)!important; border-color:rgba(79,195,247,0.3)!important; color:#4FC3F7!important; }
    #MainMenu,#stFooter,header[data-testid="stHeader"],.stDeployButton { display:none; }
    .streamlit-expanderHeader { font-size:0.7rem!important; font-weight:600!important; color:rgba(255,255,255,0.5)!important; background:rgba(22,27,34,0.5)!important; border-radius:6px!important; }
    .streamlit-expanderContent { background:rgba(22,27,34,0.25)!important; border-radius:0 0 6px 6px!important; border:1px solid rgba(255,255,255,0.03)!important; }
    div[data-testid="stSidebarNav"] { display:none; }
    section[data-testid="stSidebar"] > div:first-child { padding-top:0.5rem!important; }

    .nav-item { display:flex; align-items:center; gap:0.5rem; padding:0.4rem 0.6rem; border-radius:6px; cursor:pointer; transition:all .15s; font-size:0.72rem; font-weight:500; color:rgba(255,255,255,0.45); margin-bottom:2px; text-decoration:none; }
    .nav-item:hover { background:rgba(79,195,247,0.08); color:rgba(255,255,255,0.7); }
    .nav-item.active { background:rgba(79,195,247,0.12); color:#4FC3F7; }
    .nav-item .ico { font-size:0.85rem; width:1.2rem; text-align:center; }
    .nav-divider { height:1px; background:rgba(255,255,255,0.05); margin:0.4rem 0; }

    .sugg { display:inline-block; padding:0.15rem 0.45rem; margin:0.15rem; border-radius:4px; font-size:0.65rem; font-weight:600; color:rgba(255,255,255,0.5); background:rgba(79,195,247,0.08); cursor:pointer; transition:all .15s; border:1px solid rgba(255,255,255,0.05); }
    .sugg:hover { background:rgba(79,195,247,0.15); color:#4FC3F7; }

    .cb-overlay { position:fixed; top:0; left:0; right:0; bottom:0; background:rgba(0,0,0,0.65); backdrop-filter:blur(4px); z-index:9999; display:flex; align-items:flex-start; justify-content:center; padding-top:6vh; }
    .cb-modal { width:540px; max-width:90vw; max-height:70vh; background:linear-gradient(145deg,rgba(22,27,34,0.98),rgba(22,27,34,0.92)); backdrop-filter:blur(12px); border-radius:12px; border:1px solid rgba(255,255,255,0.08); box-shadow:0 16px 48px rgba(0,0,0,0.5); display:flex; flex-direction:column; overflow:hidden; }
    .cb-header { display:flex; justify-content:space-between; align-items:center; padding:0.75rem 1rem 0.5rem; border-bottom:1px solid rgba(255,255,255,0.05); }
    .cb-title { font-size:0.75rem; font-weight:700; color:rgba(255,255,255,0.5); text-transform:uppercase; letter-spacing:1px; }
    .cb-hint { font-size:0.55rem; color:rgba(255,255,255,0.2); }
    .cb-results { padding:0.25rem 0; overflow-y:auto; flex:1; }
    .cb-result { display:flex; align-items:center; gap:0.5rem; padding:0.4rem 0.75rem; margin:1px 0.4rem; border-radius:6px; cursor:pointer; transition:all .1s; font-size:0.72rem; }
    .cb-result:hover { background:rgba(79,195,247,0.08); }
    .cb-type-badge { display:inline-block; padding:0.08rem 0.35rem; border-radius:4px; font-size:0.48rem; font-weight:700; text-transform:uppercase; letter-spacing:0.3px; min-width:3.2rem; text-align:center; }
    .cb-label { flex:1; color:#FFF; font-weight:500; }
    .cb-sublabel { font-size:0.6rem; color:rgba(255,255,255,0.25); }
    .cb-empty { padding:1.5rem 1rem; text-align:center; font-size:0.65rem; color:rgba(255,255,255,0.2); }

    .tk-wrap { width:100%; overflow:hidden; background:rgba(22,27,34,0.9); border-bottom:1px solid rgba(255,255,255,0.05); height:1.6rem; position:relative; margin-bottom:0; }
    .tk-track { display:inline-flex; align-items:center; gap:1.2rem; white-space:nowrap; animation:tk-scroll 60s linear infinite; padding:0 0.5rem; height:100%; }
    @keyframes tk-scroll { 0% { transform:translateX(0); } 100% { transform:translateX(-50%); } }
    .tk-item { display:inline-flex; align-items:center; gap:0.3rem; font-size:0.62rem; }
    .tk-sym { font-weight:600; color:rgba(255,255,255,0.5); }
    .tk-p { font-weight:500; color:#FFF; font-variant-numeric:tabular-nums; }
    .tk-c { font-weight:600; font-variant-numeric:tabular-nums; min-width:2.8rem; text-align:right; }
    .tk-sep { color:rgba(255,255,255,0.08); font-size:0.4rem; }

    .sg-card { background:linear-gradient(145deg,rgba(22,27,34,0.95),rgba(22,27,34,0.85)); backdrop-filter:blur(12px); border-radius:10px; padding:0.7rem; border:1px solid rgba(255,255,255,0.06); box-shadow:0 4px 16px rgba(0,0,0,0.25); text-align:center; height:100%; }
    .sg-card-accent { border-width:1px; border-style:solid; }
    .sg-label { font-size:0.55rem; color:rgba(255,255,255,0.3); text-transform:uppercase; letter-spacing:0.5px; margin-bottom:0.15rem; }
    .sg-value { font-size:1.3rem; font-weight:700; line-height:1.2; }
    .sg-sub { font-size:0.55rem; font-weight:600; margin-bottom:0.3rem; color:rgba(255,255,255,0.4); }
    .sg-bar-bg { height:3px; background:rgba(255,255,255,0.05); border-radius:2px; overflow:hidden; margin-top:0.1rem; }
    .sg-bar-fill { height:100%; border-radius:2px; transition:width .3s; }
</style>
""", unsafe_allow_html=True)
