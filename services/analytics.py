from __future__ import annotations

import streamlit as st
import pandas as pd

from config import WATCHLIST
from services.data_pipeline import get_pipeline

_pipeline = get_pipeline()


@st.cache_data(ttl=3600)
def _get_spy_data():
    try:
        result = _pipeline.fetch_prices(["SPY"], period="1y")
        if result.success and result.data and "SPY" in result.data:
            sp = result.data["SPY"]
            return sp["Close"].dropna()
        return None
    except Exception:
        return None


def compute_movers(wl):
    if wl is None:
        return None, None, None, None
    rows = []
    for sym in WATCHLIST:
        try:
            if sym not in wl:
                continue
            td = wl[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2:
                continue
            ct, cy = td["Close"].iloc[-1], td["Close"].iloc[-2]
            pct = (ct - cy) / cy * 100
            rows.append(
                {
                    "Ticker": sym,
                    "Price": round(float(ct), 2),
                    "Change %": round(float(pct), 2),
                    "Volume": td["Volume"].iloc[-1],
                    "Spark": td["Close"].tail(20).values,
                    "High52": td["High"].max(),
                }
            )
        except Exception:
            continue
    if not rows:
        return None, None, None, None
    df = pd.DataFrame(rows)
    df["PctHigh"] = ((df["Price"] / df["High52"]) - 1) * 100
    return (
        df.nlargest(5, "Change %"),
        df.nsmallest(5, "Change %"),
        df.nlargest(5, "Volume"),
        df[df["PctHigh"] >= -5].nsmallest(5, "PctHigh"),
    )


def compute_breadth(wl):
    if wl is None:
        return 0, 0, 0, 0
    adv = dec = nh = nl = 0
    for sym in WATCHLIST:
        try:
            if sym not in wl:
                continue
            td = wl[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2:
                continue
            ct, cy = td["Close"].iloc[-1], td["Close"].iloc[-2]
            pct = (ct - cy) / cy * 100
            if pct > 0:
                adv += 1
            elif pct < 0:
                dec += 1
            hi52, lo52 = td["High"].max(), td["Low"].min()
            if ct >= hi52 * 0.995:
                nh += 1
            if ct <= lo52 * 1.005:
                nl += 1
        except Exception:
            continue
    return adv, dec, adv / max(dec, 1), nh


def compute_risk_metrics(hist):
    if hist.empty or len(hist) < 20:
        return None
    close = hist["Close"]
    rets = close.pct_change().dropna()
    vol = rets.std() * (252**0.5)
    beta = None
    try:
        spy = _get_spy_data()
        if spy is not None and len(spy) > 5:
            spy_rets = spy.pct_change().dropna()
            common = rets.align(spy_rets, join="inner")
            if len(common[0]) > 5:
                cov = common[0].cov(common[1])
                var_spy = common[1].var()
                beta = cov / var_spy if var_spy > 0 else None
    except Exception:
        pass
    rf = 0.05
    ann_ret = rets.mean() * 252
    sharpe = (ann_ret - rf) / vol if vol > 0 else 0
    down_rets = rets[rets < 0]
    down_vol = down_rets.std() * (252**0.5)
    sortino = (ann_ret - rf) / down_vol if down_vol > 0 else 0
    cum = (1 + rets).cumprod()
    peak = cum.expanding().max()
    dd = ((cum - peak) / peak).min()
    var_95 = rets.quantile(0.05)
    return {
        "volatility": vol,
        "beta": beta,
        "sharpe": sharpe,
        "sortino": sortino,
        "max_drawdown": dd,
        "var_95": var_95,
    }
