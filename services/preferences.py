from __future__ import annotations

import json
import logging
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class UserPreferences:
    """Persistent user preferences for the Quant Terminal.

    All fields have sensible defaults so the terminal works out of the box.
    Fields are extensible — new settings can be added without breaking
    existing saved preferences.
    """

    chart_period: str = "5y"
    theme: str = "dark"
    refresh_interval: int = 60
    watchlist: Optional[list[str]] = None

    def __post_init__(self) -> None:
        if self.watchlist is None:
            from config import WATCHLIST as default_wl
            self.watchlist = list(default_wl)


class PreferencesService:
    """Manages reading and writing user preferences to a JSON file.

    Preferences are loaded once per session and cached in memory.
    Writes are atomic (write to temp, rename) to avoid corruption.
    """

    def __init__(self, path: str = "data/preferences.json") -> None:
        self._path = Path(path)
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._prefs: Optional[UserPreferences] = None

    def load(self) -> UserPreferences:
        """Load preferences from disk or return defaults.

        Results are cached in memory for the lifetime of the process.
        """
        if self._prefs is not None:
            return self._prefs

        if not self._path.exists():
            self._prefs = UserPreferences()
            return self._prefs

        try:
            raw = self._path.read_text(encoding="utf-8")
            data = json.loads(raw)
            self._prefs = UserPreferences(**data)
            logger.info("Preferences loaded from %s", self._path)
        except Exception as e:
            logger.warning(
                "Failed to load preferences, using defaults: %s", e
            )
            self._prefs = UserPreferences()

        return self._prefs

    def save(self) -> None:
        """Save current preferences to disk atomically."""
        if self._prefs is None:
            return

        tmp = self._path.with_suffix(".tmp")
        try:
            tmp.write_text(
                json.dumps(asdict(self._prefs), indent=2, default=str),
                encoding="utf-8",
            )
            tmp.replace(self._path)
            logger.info("Preferences saved to %s", self._path)
        except Exception as e:
            logger.error("Failed to save preferences: %s", e)

    def update(self, **kwargs) -> UserPreferences:
        """Update one or more preference fields and persist.

        Args:
            **kwargs: Field names and values to update
                (e.g., chart_period="1y", theme="light")

        Returns:
            The updated UserPreferences instance
        """
        prefs = self.load()
        changed = False
        for key, value in kwargs.items():
            if hasattr(prefs, key) and getattr(prefs, key) != value:
                setattr(prefs, key, value)
                changed = True
        if changed:
            self.save()
        return prefs

    def get(self) -> UserPreferences:
        """Get current preferences (shorthand for load)."""
        return self.load()

    def reset(self) -> UserPreferences:
        """Reset preferences to factory defaults."""
        self._prefs = UserPreferences()
        self.save()
        return self._prefs


_prefs_service: Optional[PreferencesService] = None


def get_preferences() -> PreferencesService:
    """Get the shared PreferencesService singleton.

    Creates the service on first call; returns cached instance thereafter.
    """
    global _prefs_service
    if _prefs_service is None:
        _prefs_service = PreferencesService()
    return _prefs_service
