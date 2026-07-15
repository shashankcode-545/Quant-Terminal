from __future__ import annotations

import streamlit as st
import pandas as pd

from services.data_pipeline import get_pipeline

_pipeline = get_pipeline()


@st.cache_data(ttl=300)
def get_portfolio_data(tickers, period="1y"):
    if not tickers:
        return {}
    result = {}
    try:
        fetch_result = _pipeline.fetch_prices(tickers, period=period)
        if not fetch_result.success or not fetch_result.data:
            return {}
        d = fetch_result.data

        for t in tickers:
            try:
                if t not in d:
                    continue
                td = d[t]
                if not isinstance(td, pd.DataFrame):
                    continue
                if "Close" not in td.columns and isinstance(
                    td.columns, pd.MultiIndex
                ):
                    cl = td.iloc[
                        :,
                        td.columns.get_level_values(0) == "Close",
                    ]
                    if not cl.empty:
                        cl = cl.iloc[:, 0].dropna()
                    else:
                        continue
                else:
                    cl = td["Close"].dropna()

                if len(cl) < 2:
                    continue

                result[t] = {
                    "price": float(cl.iloc[-1]),
                    "prev_close": float(cl.iloc[-2]),
                    "change": float(cl.iloc[-1] - cl.iloc[-2]),
                    "change_pct": float(
                        (cl.iloc[-1] - cl.iloc[-2])
                        / cl.iloc[-2]
                        * 100
                    ),
                    "high": float(cl.max()),
                    "low": float(cl.min()),
                    "spark": cl.tail(60).values,
                }
            except Exception:
                continue
    except Exception:
        pass
    return result


def compute_portfolio_pnl(holdings, prices):
    total_cost = 0
    total_value = 0
    details = []
    for h in holdings:
        t = h["ticker"]
        if t not in prices:
            continue
        p = prices[t]
        cost = h["shares"] * h["avg_price"]
        value = h["shares"] * p["price"]
        pnl = value - cost
        pnl_pct = (p["price"] - h["avg_price"]) / h["avg_price"] * 100
        total_cost += cost
        total_value += value
        details.append(
            {
                "Ticker": t,
                "Shares": h["shares"],
                "Avg Price": h["avg_price"],
                "Current": round(p["price"], 2),
                "Cost": round(cost, 2),
                "Value": round(value, 2),
                "P&L": round(pnl, 2),
                "P&L %": round(pnl_pct, 2),
            }
        )
    return details, total_cost, total_value
