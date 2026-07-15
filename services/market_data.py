from __future__ import annotations

import streamlit as st
import pandas as pd

from config import INDICES, WATCHLIST, MARKET_INTEL, SECTOR_MAP, TICKER_GLANCE
from services.data_pipeline import get_pipeline

_pipeline = get_pipeline()


@st.cache_data(ttl=60)
def get_index_data():
    names = list(INDICES.keys())
    syms = list(INDICES.values())
    try:
        result = _pipeline.fetch_prices(syms, period="1mo")
        if not result.success or result.data is None:
            return {n: None for n in names}
        d = result.data
        out = {}
        for name, sym in zip(names, syms):
            try:
                if sym not in d:
                    raise ValueError
                td = d[sym]
                cl = td["Close"].dropna()
                if len(cl) < 2:
                    raise ValueError
                cur, prev = cl.iloc[-1], cl.iloc[-2]
                pct = (cur - prev) / prev * 100
                hi = (
                    td["High"].dropna().iloc[-1]
                    if len(td["High"].dropna()) > 0
                    else cur
                )
                lo = (
                    td["Low"].dropna().iloc[-1]
                    if len(td["Low"].dropna()) > 0
                    else cur
                )
                out[name] = {
                    "price": cur,
                    "pct": pct,
                    "spark": cl.tail(20).values,
                    "high": hi,
                    "low": lo,
                }
            except Exception:
                out[name] = None
        return out
    except Exception:
        return {n: None for n in names}


@st.cache_data(ttl=60)
def get_ticker_glance():
    names = list(TICKER_GLANCE.keys())
    syms = list(TICKER_GLANCE.values())
    try:
        result = _pipeline.fetch_prices(syms, period="5d")
        if not result.success or result.data is None:
            return []
        d = result.data
        items = []
        for name, sym in zip(names, syms):
            try:
                if sym not in d:
                    continue
                td = d[sym]
                cl = td["Close"].dropna()
                if len(cl) < 2:
                    continue
                cur, prev = cl.iloc[-1], cl.iloc[-2]
                pct = (cur - prev) / prev * 100
                items.append({"name": name, "price": cur, "pct": pct})
            except Exception:
                continue
        return items
    except Exception:
        return []


@st.cache_data(ttl=300)
def get_watchlist_data():
    try:
        result = _pipeline.fetch_prices(WATCHLIST, period="1y")
        if not result.success:
            return None
        return result.data
    except Exception:
        return None


@st.cache_data(ttl=90)
def get_market_intel():
    syms = list(MARKET_INTEL.values())
    try:
        result = _pipeline.fetch_prices(syms, period="5d")
        if not result.success or result.data is None:
            return {n: None for n in MARKET_INTEL}
        d = result.data
        out = {}
        for name, sym in MARKET_INTEL.items():
            try:
                if sym not in d:
                    raise ValueError
                td = d[sym]
                cl = td["Close"].dropna()
                if len(cl) < 2:
                    raise ValueError
                cur, prev = cl.iloc[-1], cl.iloc[-2]
                out[name] = {
                    "price": cur,
                    "pct": (cur - prev) / prev * 100,
                }
            except Exception:
                out[name] = None

        vix = out.get("VIX")
        if vix and vix["price"]:
            vix_val = float(vix["price"])
            sp_data = None
            sp_result = _pipeline.fetch_prices(["^GSPC"], period="5d")
            if sp_result.success and sp_result.data:
                spd = sp_result.data.get("^GSPC")
                if spd is not None and not spd.empty:
                    sp_data = spd["Close"].dropna()
            sp_mom = 0
            if sp_data is not None and len(sp_data) >= 5:
                sp_mom = (
                    (sp_data.iloc[-1] / sp_data.iloc[-5] - 1) * 100
                )
            vix_comp = max(-40, min(40, (15 - vix_val) * 2))
            sp_comp = max(-15, min(15, sp_mom * 5))
            fg = max(0, min(100, 50 + vix_comp + sp_comp))
            out["Fear & Greed"] = {"price": fg, "pct": None}
        return out
    except Exception:
        return {n: None for n in MARKET_INTEL}


@st.cache_data(ttl=300)
def get_heatmap_data():
    try:
        result = _pipeline.fetch_prices(WATCHLIST, period="5d")
        if not result.success or result.data is None:
            return None
        d = result.data
        rows = []
        for sym in WATCHLIST:
            try:
                if sym not in d:
                    continue
                td = d[sym]
                cl = td["Close"].dropna()
                if len(cl) < 2:
                    continue
                cur, prev = cl.iloc[-1], cl.iloc[-2]
                pct = (cur - prev) / prev * 100
                rows.append({
                    "ticker": sym,
                    "price": round(float(cur), 2),
                    "pct": round(float(pct), 2),
                    "sector": SECTOR_MAP.get(sym, "Other"),
                })
            except Exception:
                continue
        return rows
    except Exception:
        return None


def get_sector_performance(wl):
    if wl is None:
        return {}
    perf = {}
    for sym in WATCHLIST:
        try:
            if sym not in wl:
                continue
            td = wl[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2:
                continue
            ct, cy = td["Close"].iloc[-1], td["Close"].iloc[-2]
            pct = (ct - cy) / cy * 100
            sec = SECTOR_MAP.get(sym, "Other")
            if sec not in perf:
                perf[sec] = []
            perf[sec].append(pct)
        except Exception:
            continue
    return {k: sum(v) / len(v) for k, v in perf.items()}


def get_sector_performance_enhanced(wl):
    if wl is None:
        return {}
    perf = {}
    for sym in WATCHLIST:
        try:
            if sym not in wl:
                continue
            td = wl[sym]
            if not isinstance(td, pd.DataFrame) or len(td) < 2:
                continue
            cl = td["Close"].dropna()
            ct = cl.iloc[-1]
            daily_pct = (ct - cl.iloc[-2]) / cl.iloc[-2] * 100
            weekly_pct = (
                (ct - cl.iloc[-6]) / cl.iloc[-6] * 100
                if len(cl) >= 6 else None
            )
            monthly_pct = (
                (ct - cl.iloc[-22]) / cl.iloc[-22] * 100
                if len(cl) >= 22 else None
            )
            sec = SECTOR_MAP.get(sym, "Other")
            if sec not in perf:
                perf[sec] = []
            perf[sec].append({
                "daily": daily_pct,
                "weekly": weekly_pct,
                "monthly": monthly_pct,
            })
        except Exception:
            continue

    out = {}
    for sec, vals in perf.items():
        d = [v["daily"] for v in vals]
        w = [v["weekly"] for v in vals if v["weekly"] is not None]
        m = [v["monthly"] for v in vals if v["monthly"] is not None]
        out[sec] = {
            "daily": sum(d) / len(d),
            "weekly": sum(w) / len(w) if w else None,
            "monthly": sum(m) / len(m) if m else None,
        }
    return out
