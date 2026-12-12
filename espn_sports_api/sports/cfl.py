"""CFL (Canadian Football League) API module."""

from __future__ import annotations

from typing import Any

from ..constants import SeasonType
from .base import BaseSport


class CFL(BaseSport):
    """Canadian Football League API access."""

    SPORT = "football"
    LEAGUE = "cfl"

    def grey_cup(self, season: int | None = None) -> dict[str, Any]:
        """Get the Grey Cup, the last game of the CFL postseason.

        Args:
            season: Season year. Defaults to the latest season ESPN has.

        Returns:
            Postseason scoreboard data with events narrowed to the Grey Cup.
        """
        data = self.scoreboard(season=season, seasontype=SeasonType.POSTSEASON)
        events = sorted(data.get("events", []), key=lambda e: e.get("date", ""))
        return {**data, "events": events[-1:]}
