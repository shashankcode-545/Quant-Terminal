from __future__ import annotations

from datetime import datetime

import streamlit as st
import pandas as pd

from services.data_pipeline import get_pipeline

_pipeline = get_pipeline()


@st.cache_data(ttl=120)
def get_stock_history(ticker, period="5y"):
    try:
        result = _pipeline.fetch_prices([ticker], period=period)
        if result.success and result.data and ticker in result.data:
            h = result.data[ticker]
            return h if not h.empty else pd.DataFrame()
        return pd.DataFrame()
    except Exception:
        return pd.DataFrame()


@st.cache_data(ttl=300)
def get_stock_info(ticker):
    try:
        result = _pipeline.fetch_info(ticker)
        if not result.success or not result.data:
            return None
        i = result.data
        return {
            "name": i.get("longName") or i.get("shortName") or ticker.upper(),
            "exchange": i.get("exchange"),
            "currency": i.get("currency"),
            "sector": i.get("sector"),
            "industry": i.get("industry"),
            "price": i.get("currentPrice") or i.get("regularMarketPrice"),
            "pct": None,
            "market_cap": i.get("marketCap"),
            "enterprise_value": i.get("enterpriseValue"),
            "pe": i.get("trailingPE") or i.get("forwardPE"),
            "forward_pe": i.get("forwardPE"),
            "eps": i.get("trailingEps"),
            "peg": i.get("pegRatio"),
            "book_value": i.get("bookValue"),
            "div_yield": i.get("dividendYield"),
            "beta": i.get("beta"),
            "high_52w": i.get("fiftyTwoWeekHigh"),
            "low_52w": i.get("fiftyTwoWeekLow"),
            "avg_volume": i.get("averageVolume"),
            "rec": i.get("recommendationKey"),
            "target": i.get("targetMeanPrice"),
            "ceo": i.get("ceo"),
            "employees": i.get("fullTimeEmployees"),
            "city": i.get("city"),
            "state": i.get("state"),
            "country": i.get("country"),
            "website": i.get("website"),
            "roe": i.get("returnOnEquity"),
            "roa": i.get("returnOnAssets"),
            "debt_to_equity": i.get("debtToEquity"),
            "current_ratio": i.get("currentRatio"),
            "profit_margin": i.get("profitMargins"),
            "op_margin": i.get("operatingMargins"),
        }
    except Exception:
        return None


def enrich_info(info, hist):
    if info is None or hist.empty:
        return info
    if len(hist) >= 2:
        cur, prev = hist["Close"].iloc[-1], hist["Close"].iloc[-2]
        info["pct"] = (cur - prev) / prev * 100
    else:
        info["pct"] = 0.0
    return info


@st.cache_data(ttl=300)
def get_news(ticker):
    try:
        result = _pipeline.fetch_news(ticker, max_count=8)
        if not result.success or not result.data:
            return []
        articles = result.data
        out = []
        for a in articles:
            ts = a.get("providerPublishTime")
            dt = datetime.fromtimestamp(ts) if ts else None
            title = a.get("title", "")
            src = a.get("publisher", "")
            link = a.get("link", "")
            out.append(
                {
                    "title": title,
                    "source": src,
                    "time": dt,
                    "link": link,
                }
            )
        return out
    except Exception:
        return []
