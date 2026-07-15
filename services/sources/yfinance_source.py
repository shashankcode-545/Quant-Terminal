from __future__ import annotations

import logging
from typing import Any, Optional

import pandas as pd
import yfinance as yf

from services.data_pipeline import DataSource

logger = logging.getLogger(__name__)


class YFinanceSource(DataSource):
    """Data source implementation backed by the yfinance library.

    Handles all yfinance API patterns: single/multi-ticker downloads,
    info dicts, news, options chains, and earnings calendars.
    """

    name: str = "yfinance"
    priority: int = 10

    def fetch_prices(
        self,
        tickers: list[str],
        period: str = "1y",
        interval: str = "1d",
    ) -> dict[str, pd.DataFrame]:
        """Fetch OHLCV data via yfinance.

        For a single ticker uses the Ticker API directly.
        For multiple tickers uses the batch download API with
        multi-level column handling.
        """
        if not tickers:
            return {}

        if len(tickers) == 1:
            t = tickers[0]
            try:
                h = yf.Ticker(t).history(period=period, interval=interval)
                return {t: h} if not h.empty else {}
            except Exception as e:
                logger.warning("yfinance fetch_prices(%s) failed: %s", t, e)
                return {}
        try:
            d = yf.download(
                tickers,
                period=period,
                interval=interval,
                group_by="ticker",
                progress=False,
                threads=True,
            )
        except Exception as e:
            logger.warning("yfinance download(%s) failed: %s", tickers, e)
            return {}

        if d is None or d.empty:
            return {}

        result: dict[str, pd.DataFrame] = {}
        for t in tickers:
            try:
                if isinstance(d.columns, pd.MultiIndex):
                    result[t] = d[t]
                else:
                    result[t] = d
            except (KeyError, Exception):
                continue

        return result

    def fetch_info(self, ticker: str) -> dict[str, Any]:
        """Fetch company info via yfinance Ticker.info."""
        try:
            return yf.Ticker(ticker).info
        except Exception as e:
            logger.warning("yfinance info(%s) failed: %s", ticker, e)
            return {}

    def fetch_news(
        self, ticker: str, max_count: int = 10
    ) -> list[dict[str, Any]]:
        """Fetch recent news via yfinance Ticker.news."""
        try:
            articles = yf.Ticker(ticker).news
            return (articles or [])[:max_count]
        except Exception as e:
            logger.warning("yfinance news(%s) failed: %s", ticker, e)
            return []

    def fetch_options(
        self, ticker: str
    ) -> tuple[Optional[pd.DataFrame], Optional[pd.DataFrame], list[str]]:
        """Fetch options chain via yfinance."""
        try:
            tk = yf.Ticker(ticker)
            expirations = tk.options
            if not expirations:
                return None, None, []
            nearest = expirations[0]
            chain = tk.option_chain(nearest)

            for df in [chain.calls, chain.puts]:
                df["IV %"] = (df["impliedVolatility"] * 100).round(1)
                df["Delta"] = df.get("delta", 0).round(3)
                df["Gamma"] = df.get("gamma", 0).round(4)
                df["Theta"] = df.get("theta", 0).round(3)
                df["Vega"] = df.get("vega", 0).round(3)
                df["Volume"] = df["volume"].fillna(0).astype(int)
                df["Open Int"] = df["openInterest"].fillna(0).astype(int)

            return chain.calls, chain.puts, expirations
        except Exception as e:
            logger.warning(
                "yfinance options(%s) failed: %s", ticker, e
            )
            return None, None, []

    def fetch_earnings(self, ticker: str) -> Optional[pd.DataFrame]:
        """Fetch earnings calendar via yfinance."""
        try:
            tk = yf.Ticker(ticker)
            if hasattr(tk, "get_earnings_dates"):
                return tk.get_earnings_dates(limit=4)
            return None
        except Exception as e:
            logger.warning(
                "yfinance earnings(%s) failed: %s", ticker, e
            )
            return None
