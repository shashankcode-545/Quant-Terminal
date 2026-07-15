from __future__ import annotations

import logging
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional

import pandas as pd

logger = logging.getLogger(__name__)


class FetchError(Exception):
    """Base exception for data fetching failures."""


class SourceUnavailableError(FetchError):
    """Raised when a data source is temporarily unavailable."""


class RateLimitError(FetchError):
    """Raised when the source enforces a rate limit."""


class InvalidTickerError(FetchError):
    """Raised when a ticker symbol is invalid or not found."""


@dataclass
class FetchResult:
    """Typed result from a data fetch operation."""

    data: Any = None
    error: Optional[str] = None
    source_name: str = ""
    elapsed: float = 0.0

    @property
    def success(self) -> bool:
        return self.error is None


class DataSource(ABC):
    """Abstract base for all market data providers.

    Subclasses implement the fetch methods for a specific data source
    (e.g., YFinance, Polygon, IEX Cloud). Each method returns raw data
    that the pipeline wraps in a FetchResult with error handling.
    """

    name: str = "base"
    priority: int = 10

    @abstractmethod
    def fetch_prices(
        self,
        tickers: list[str],
        period: str = "1y",
        interval: str = "1d",
    ) -> dict[str, pd.DataFrame]:
        """Fetch OHLCV price data for one or more tickers.

        Returns a dict mapping ticker symbol -> DataFrame with columns
        Open, High, Low, Close, Volume.
        """

    @abstractmethod
    def fetch_info(self, ticker: str) -> dict[str, Any]:
        """Fetch fundamental/company info for a single ticker.

        Returns a flat dict of info fields.
        """

    def fetch_news(self, ticker: str, max_count: int = 10) -> list[dict[str, Any]]:
        """Fetch recent news articles for a ticker.

        Returns a list of dicts with keys: title, publisher, link, time.
        """
        return []

    def fetch_options(
        self, ticker: str
    ) -> tuple[Optional[pd.DataFrame], Optional[pd.DataFrame], list[str]]:
        """Fetch options chain for a ticker.

        Returns (calls_df, puts_df, expirations_list).
        """
        return None, None, []

    def fetch_earnings(self, ticker: str) -> Optional[pd.DataFrame]:
        """Fetch earnings calendar for a ticker."""
        return None


class DataPipeline:
    """Centralized data access layer for all market data.

    Responsibilities:
      - Route each request to the highest-priority registered source.
      - Apply retry logic with exponential backoff.
      - Collect timing and error metrics.
      - Provide a single interface that all services use.

    Usage:
        pipeline = get_pipeline()
        result = pipeline.fetch_prices(["AAPL", "MSFT"], period="1y")
        if result.success:
            df = result.data["AAPL"]
    """

    def __init__(self) -> None:
        self._sources: list[DataSource] = []
        self._max_retries: int = 2
        self._retry_delay: float = 1.0

    def register(self, source: DataSource) -> None:
        """Register a data source.

        Sources are tried in priority order (ascending).
        """
        self._sources.append(source)
        self._sources.sort(key=lambda s: s.priority)

    def _try_sources(
        self,
        method: str,
        *args: Any,
        **kwargs: Any,
    ) -> FetchResult:
        """Try each registered source in priority order.

        Returns the first successful result, or a FetchResult with
        an aggregated error message if all sources fail.
        """
        errors: list[str] = []
        start = time.monotonic()

        for source in self._sources:
            fetcher = getattr(source, method, None)
            if fetcher is None:
                continue

            for attempt in range(self._max_retries + 1):
                try:
                    data = fetcher(*args, **kwargs)
                    elapsed = time.monotonic() - start
                    return FetchResult(
                        data=data,
                        source_name=source.name,
                        elapsed=elapsed,
                    )
                except RateLimitError:
                    logger.warning(
                        "Rate limited on %s (attempt %d/%d)",
                        source.name,
                        attempt + 1,
                        self._max_retries + 1,
                    )
                    if attempt < self._max_retries:
                        time.sleep(self._retry_delay * (2**attempt))
                    else:
                        errors.append(f"{source.name}: rate limited")
                except (SourceUnavailableError, ConnectionError, TimeoutError) as e:
                    logger.warning(
                        "Source %s unavailable: %s", source.name, e
                    )
                    errors.append(f"{source.name}: {e}")
                    break
                except InvalidTickerError:
                    elapsed = time.monotonic() - start
                    return FetchResult(
                        data=None,
                        source_name=source.name,
                        elapsed=elapsed,
                    )
                except Exception as e:
                    logger.warning(
                        "Source %s failed: %s", source.name, e
                    )
                    if attempt < self._max_retries:
                        time.sleep(self._retry_delay * (2**attempt))
                    else:
                        errors.append(f"{source.name}: {e}")

        elapsed = time.monotonic() - start
        return FetchResult(
            data=None,
            error="; ".join(errors) if errors else "No sources registered",
            elapsed=elapsed,
        )

    def fetch_prices(
        self,
        tickers: list[str],
        period: str = "1y",
        interval: str = "1d",
    ) -> FetchResult:
        """Fetch OHLCV price data.

        Args:
            tickers: List of ticker symbols (e.g., ["AAPL", "MSFT"])
            period: Data period string (e.g., "1d", "1mo", "1y", "5y")
            interval: Data interval (e.g., "1d", "1wk", "1mo")

        Returns:
            FetchResult with data as dict[ticker -> DataFrame]
        """
        return self._try_sources("fetch_prices", tickers, period, interval)

    def fetch_info(self, ticker: str) -> FetchResult:
        """Fetch fundamental info for a ticker.

        Returns:
            FetchResult with data as dict of info fields
        """
        return self._try_sources("fetch_info", ticker)

    def fetch_news(self, ticker: str, max_count: int = 10) -> FetchResult:
        """Fetch recent news for a ticker.

        Returns:
            FetchResult with data as list of article dicts
        """
        return self._try_sources("fetch_news", ticker, max_count)

    def fetch_options(
        self, ticker: str
    ) -> FetchResult:
        """Fetch options chain for a ticker.

        Returns:
            FetchResult with data as (calls_df, puts_df, expirations)
        """
        return self._try_sources("fetch_options", ticker)

    def fetch_earnings(self, ticker: str) -> FetchResult:
        """Fetch earnings calendar for a ticker.

        Returns:
            FetchResult with data as DataFrame or None
        """
        return self._try_sources("fetch_earnings", ticker)


_pipeline: Optional[DataPipeline] = None


def get_pipeline() -> DataPipeline:
    """Get the shared DataPipeline singleton.

    On first call, creates the pipeline and registers the default
    YFinance source. Subsequent calls return the same instance.
    """
    global _pipeline
    if _pipeline is None:
        _pipeline = DataPipeline()
        from services.sources.yfinance_source import YFinanceSource

        _pipeline.register(YFinanceSource())
        logger.info("DataPipeline initialized with YFinanceSource")
    return _pipeline
