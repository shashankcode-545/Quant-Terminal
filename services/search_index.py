from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """A single search result from the index."""

    type: str = ""  # "page", "ticker", "command"
    label: str = ""
    sublabel: str = ""
    score: float = 0.0
    action_key: str = ""


@dataclass
class Command:
    """A registered command that appears in search results."""

    label: str
    keywords: str
    action: str = ""
    action_data: str = ""


class SearchIndex:
    """In-memory search index for pages, tickers, and commands.

    Built once at startup from config constants and registered commands.
    Supports prefix and substring scoring for fuzzy matching.
    Used by the Command Bar and future NLP intent parser.

    Usage:
        index = get_search_index()
        results = index.search("AAPL")
    """

    def __init__(self) -> None:
        self._pages: list[dict[str, str]] = []
        self._tickers: list[str] = []
        self._commands: list[Command] = []
        self._built: bool = False

    def build(self) -> None:
        """Build the search index from config and registered items."""
        from config import NAV_ITEMS, WATCHLIST, POPULAR_TICKERS

        self._pages = [
            {"label": label, "icon": ico, "keywords": label.lower()}
            for ico, label in NAV_ITEMS
        ]

        all_tickers = set(WATCHLIST + POPULAR_TICKERS)
        self._tickers = sorted(all_tickers)

        self._commands = [
            Command("Refresh All Data", "refresh reload update", "refresh"),
            Command(
                "Export Watchlist CSV",
                "export csv download watchlist",
                "export",
                "watchlist",
            ),
            Command(
                "Go to Dashboard",
                "home dashboard main",
                "nav",
                "Dashboard",
            ),
            Command(
                "Run Screener",
                "screener filter scan stocks",
                "nav",
                "Screeners",
            ),
            Command(
                "View Portfolio",
                "portfolio holdings pnl",
                "nav",
                "Portfolio",
            ),
            Command(
                "View Markets",
                "markets world global indices",
                "nav",
                "Markets",
            ),
            Command(
                "Analysis",
                "analysis fundamentals options earnings",
                "nav",
                "Analysis",
            ),
        ]

        self._built = True
        logger.info(
            "SearchIndex built: %d pages, %d tickers, %d commands",
            len(self._pages),
            len(self._tickers),
            len(self._commands),
        )

    def search(self, query: str, max_results: int = 15) -> list[SearchResult]:
        """Search the index for a query string.

        Results are scored and sorted by relevance. Scoring tiers:
          - Exact match:     100
          - Prefix match:     90
          - Substring match:  70
          - Partial word:     40

        Args:
            query: The search string
            max_results: Maximum number of results to return

        Returns:
            List of SearchResult sorted by score descending
        """
        if not self._built:
            self.build()

        q = query.lower().strip()
        if not q:
            return []

        results: list[SearchResult] = []

        for page in self._pages:
            score = self._score(page["keywords"], q)
            if score > 0:
                results.append(
                    SearchResult(
                        type="page",
                        label=f"{page['icon']} {page['label']}",
                        sublabel="Navigate to page",
                        score=score,
                        action_key=f"nav:{page['label']}",
                    )
                )

        for ticker in self._tickers:
            score = self._score(ticker.lower(), q)
            if score > 0:
                results.append(
                    SearchResult(
                        type="ticker",
                        label=ticker.upper(),
                        sublabel="View ticker",
                        score=score,
                        action_key=f"ticker:{ticker}",
                    )
                )

        for cmd in self._commands:
            score = self._score(cmd.keywords, q)
            if score > 0:
                results.append(
                    SearchResult(
                        type="command",
                        label=cmd.label,
                        sublabel="Run command",
                        score=score * 0.9,
                        action_key=f"cmd:{cmd.action}:{cmd.action_data}",
                    )
                )

        results.sort(key=lambda r: r.score, reverse=True)
        return results[:max_results]

    def register_command(self, command: Command) -> None:
        """Register a new command for search."""
        self._commands.append(command)

    def _score(self, keywords: str, query: str) -> float:
        """Compute a relevance score for a keyword string against a query.

        Returns 0.0 if no match, or a positive float for matches.
        """
        if not query or not keywords:
            return 0.0

        if keywords == query:
            return 100.0

        if keywords.startswith(query):
            return 90.0

        if query in keywords:
            return 70.0

        kw_parts = keywords.split()
        query_parts = query.split()
        if not query_parts:
            return 0.0

        match_count = sum(
            1
            for qp in query_parts
            if any(qp in kp for kp in kw_parts)
        )
        if match_count > 0:
            return 40.0 * (match_count / len(query_parts))

        return 0.0


_index: Optional[SearchIndex] = None


def get_search_index() -> SearchIndex:
    """Get the shared SearchIndex singleton."""
    global _index
    if _index is None:
        _index = SearchIndex()
    return _index
