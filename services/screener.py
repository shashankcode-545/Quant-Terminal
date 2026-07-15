from __future__ import annotations

import streamlit as st
import pandas as pd

from config import WATCHLIST, SECTOR_MAP
from indicators.technical import _rsi
from services.data_pipeline import get_pipeline

_pipeline = get_pipeline()


@st.cache_data(ttl=600)
def get_screener_data():
    rows = []
    for sym in WATCHLIST:
        try:
            info_result = _pipeline.fetch_info(sym)
            if not info_result.success or not info_result.data:
                continue
            info = info_result.data

            hist_result = _pipeline.fetch_prices([sym], period="1y")
            if not hist_result.success or not hist_result.data:
                continue
            hist = hist_result.data.get(sym)
            if hist is None or hist.empty:
                continue

            ct = hist["Close"].iloc[-1]
            cy = (
                hist["Close"].iloc[-2]
                if len(hist) >= 2
                else ct
            )
            chg = (ct - cy) / cy * 100
            rsi_s = _rsi(hist["Close"])
            rsi_v = (
                round(float(rsi_s.iloc[-1]), 1)
                if not rsi_s.empty
                else 50
            )

            rows.append(
                {
                    "Ticker": sym,
                    "Name": info.get("longName", sym),
                    "Sector": SECTOR_MAP.get(sym, "Other"),
                    "Price": round(float(ct), 2),
                    "Change %": round(float(chg), 2),
                    "Market Cap": info.get("marketCap"),
                    "P/E": info.get("trailingPE"),
                    "Fwd P/E": info.get("forwardPE"),
                    "EPS": info.get("trailingEps"),
                    "Div Yield": info.get("dividendYield", 0) or 0,
                    "Beta": info.get("beta"),
                    "RSI": rsi_v,
                    "Volume": hist["Volume"].iloc[-1],
                    "Avg Volume": info.get("averageVolume"),
                    "52W High": info.get("fiftyTwoWeekHigh"),
                    "52W Low": info.get("fiftyTwoWeekLow"),
                }
            )
        except Exception:
            continue
    if not rows:
        return pd.DataFrame()
    return pd.DataFrame(rows)


def filter_screeners(
    df,
    sector,
    min_pe,
    max_pe,
    min_mcap,
    max_mcap,
    min_div,
    max_div,
    min_rsi,
    max_rsi,
    min_chg,
    max_chg,
):
    if df.empty:
        return df
    result = df.copy()
    if sector != "All":
        result = result[result["Sector"] == sector]
    if min_pe is not None:
        result = result[
            result["P/E"].notna() & (result["P/E"] >= min_pe)
        ]
    if max_pe is not None:
        result = result[
            result["P/E"].notna() & (result["P/E"] <= max_pe)
        ]
    if min_mcap is not None:
        result = result[
            result["Market Cap"].notna()
            & (result["Market Cap"] >= min_mcap)
        ]
    if max_mcap is not None:
        result = result[
            result["Market Cap"].notna()
            & (result["Market Cap"] <= max_mcap)
        ]
    if min_div is not None:
        result = result[result["Div Yield"] >= min_div]
    if max_div is not None:
        result = result[result["Div Yield"] <= max_div]
    if min_rsi is not None:
        result = result[result["RSI"] >= min_rsi]
    if max_rsi is not None:
        result = result[result["RSI"] <= max_rsi]
    if min_chg is not None:
        result = result[result["Change %"] >= min_chg]
    if max_chg is not None:
        result = result[result["Change %"] <= max_chg]
    return result
