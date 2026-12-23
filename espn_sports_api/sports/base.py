"""Base class for sport-specific modules."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any

from ..client import ESPNClient
from ..constants import SeasonType

STANDINGS_LEVELS = {"league": 1, "conference": 2, "division": 3}


class BaseSport:
    """Base class for sport-specific API access."""

    SPORT: str = ""
    LEAGUE: str = ""

    def __init__(self, client: ESPNClient | None = None):
        """Initialize sport module.

        Args:
            client: ESPN client instance. Creates new one if not provided.
        """
        self.client = client or ESPNClient()
        self._owns_client = client is None

    def _endpoint(self, path: str = "") -> str:
        """Build endpoint path for this sport (site API)."""
        base = f"{self.SPORT}/{self.LEAGUE}"
        return f"{base}/{path}" if path else base

    def _core_endpoint(self, path: str = "") -> str:
        """Build endpoint path for core API (uses /leagues/ format)."""
        base = f"{self.SPORT}/leagues/{self.LEAGUE}"
        return f"{base}/{path}" if path else base

    def scoreboard(
        self,
        dates: str | None = None,
        limit: int | None = None,
        groups: int | None = None,
        calendar: bool = False,
        season: int | None = None,
        seasontype: int | SeasonType | None = None,
        week: int | None = None,
    ) -> dict[str, Any]:
        """Get scoreboard data.

        Args:
            dates: Date filter (YYYYMMDD or YYYYMMDD-YYYYMMDD range).
            limit: Maximum number of results.
            groups: Conference/league group ID.
            calendar: Include calendar data.
            season: Season year (e.g., 2025).
            seasontype: Season type (1=preseason, 2=regular, 3=postseason, 4=offseason).
            week: Week number (1-18 for NFL regular season).

        Returns:
            Scoreboard data.
        """
        params = {}
        if dates:
            params["dates"] = dates
        if limit:
            params["limit"] = limit
        if groups:
            params["groups"] = groups
        if calendar:
            params["calendar"] = "true"
        if season:
            params["season"] = season
        if seasontype is not None:
            params["seasontype"] = int(seasontype)
        if week:
            params["week"] = week
        return self.client.get(f"{self._endpoint()}/scoreboard", params or None)

    def news(self, limit: int | None = None) -> dict[str, Any]:
        """Get news articles.

        Args:
            limit: Maximum number of articles.

        Returns:
            News data.
        """
        params = {"limit": limit} if limit else None
        return self.client.get(f"{self._endpoint()}/news", params)

    def teams(self) -> dict[str, Any]:
        """Get all teams.

        Returns:
            Teams data.
        """
        return self.client.get(f"{self._endpoint()}/teams")

    def team(self, team_id: str) -> dict[str, Any]:
        """Get team details.

        Args:
            team_id: Team ID or abbreviation.

        Returns:
            Team data.
        """
        return self.client.get(f"{self._endpoint()}/teams/{team_id}")

    def team_roster(self, team_id: str) -> dict[str, Any]:
        """Get team roster.

        Args:
            team_id: Team ID or abbreviation.

        Returns:
            Roster data.
        """
        return self.client.get(f"{self._endpoint()}/teams/{team_id}/roster")

    def team_schedule(
        self,
        team_id: str,
        season: int | None = None,
        *,
        seasontype: int | SeasonType | None = None,
    ) -> dict[str, Any]:
        """Get team schedule.

        Args:
            team_id: Team ID or abbreviation.
            season: Season year.
            seasontype: Season type (1=preseason, 2=regular, 3=postseason).

        Returns:
            Schedule data.
        """
        params = {}
        if season:
            params["season"] = season
        if seasontype is not None:
            params["seasontype"] = int(seasontype)
        return self.client.get(f"{self._endpoint()}/teams/{team_id}/schedule", params or None)

    def standings(
        self,
        season: int | None = None,
        group: str | int | None = None,
    ) -> dict[str, Any]:
        """Get standings.

        Args:
            season: Season year.
            group: 'league', 'conference' or 'division' to set how deep the
                standings are split, or a numeric group ID (e.g., 8 for the
                AFC) to filter to one group.

        Returns:
            Standings data.
        """
        params: dict[str, Any] = {}
        if season:
            params["season"] = season
        if group in STANDINGS_LEVELS:
            params["level"] = STANDINGS_LEVELS[group]
        elif group is not None:
            params["group"] = group
        return self.client.get_standings(f"{self._endpoint()}/standings", params or None)

    def event(self, event_id: str) -> dict[str, Any]:
        """Get event/game details.

        Args:
            event_id: Event ID.

        Returns:
            Event data.
        """
        return self.client.get(f"{self._endpoint()}/summary", {"event": event_id})

    def athletes(self, limit: int | None = None) -> dict[str, Any]:
        """Get athletes.

        Args:
            limit: Maximum number of results.

        Returns:
            Athletes data.
        """
        params = {"limit": limit} if limit else None
        return self.client.get_core(f"{self._core_endpoint()}/athletes", params)

    def athlete(self, athlete_id: str) -> dict[str, Any]:
        """Get athlete details.

        Args:
            athlete_id: Athlete ID.

        Returns:
            Athlete data.
        """
        return self.client.get_core(f"{self._core_endpoint()}/athletes/{athlete_id}")

    def athlete_stats(self, athlete_id: str) -> dict[str, Any]:
        """Get athlete statistics.

        Args:
            athlete_id: Athlete ID.

        Returns:
            Athlete stats.
        """
        return self.client.get_web(f"{self._core_endpoint()}/athletes/{athlete_id}/stats")

    def team_injuries(self, team_id: str) -> dict[str, Any]:
        """Get team injury report.

        Args:
            team_id: Team ID.

        Returns:
            Injury data.
        """
        return self.client.get_core(f"{self._core_endpoint()}/teams/{team_id}/injuries")

    def seasons(self, year: int | None = None) -> dict[str, Any]:
        """Get season information.

        Args:
            year: Season year.

        Returns:
            Season data.
        """
        endpoint = f"{self._core_endpoint()}/seasons"
        if year:
            endpoint = f"{endpoint}/{year}"
        return self.client.get_core(endpoint)

    def injuries(self) -> dict[str, Any]:
        """Get league-wide injury report.

        Returns:
            All injuries across the league.
        """
        return self.client.get(f"{self._endpoint()}/injuries")

    def transactions(self, limit: int | None = None) -> dict[str, Any]:
        """Get recent transactions (trades, signings, IR moves).

        Args:
            limit: Maximum number of results.

        Returns:
            Transaction data.
        """
        params = {"limit": limit} if limit else None
        return self.client.get(f"{self._endpoint()}/transactions", params)

    def statistics(self, category: str | None = None) -> dict[str, Any]:
        """Get league statistics and leaders.

        Args:
            category: Stat category to filter by.

        Returns:
            Statistics data.
        """
        endpoint = f"{self._endpoint()}/statistics"
        if category:
            endpoint = f"{endpoint}/{category}"
        return self.client.get(endpoint)

    def venues(self, limit: int | None = None) -> dict[str, Any]:
        """Get stadium/venue information.

        Args:
            limit: Maximum number of results.

        Returns:
            Venue data with capacity, location, indoor/outdoor.
        """
        params = {"limit": limit} if limit else None
        return self.client.get_core(f"{self._core_endpoint()}/venues", params)

    def franchises(self) -> dict[str, Any]:
        """Get franchise information.

        Returns:
            Franchise history and metadata.
        """
        return self.client.get_core(f"{self._core_endpoint()}/franchises")

    def events(
        self,
        dates: str | None = None,
        limit: int | None = None,
    ) -> dict[str, Any]:
        """Get all events/games.

        Args:
            dates: Date filter (YYYYMMDD format).
            limit: Maximum number of results.

        Returns:
            Events data.
        """
        params = {}
        if dates:
            params["dates"] = dates
        if limit:
            params["limit"] = limit
        return self.client.get_core(f"{self._core_endpoint()}/events", params or None)

    def playbyplay(self, event_id: str) -> dict[str, Any]:
        """Get play-by-play data for a game.

        Args:
            event_id: Event ID.

        Returns:
            Play-by-play data with drives and plays.
        """
        return self.event(event_id)

    def box_score(self, event_id: str) -> dict[str, Any]:
        """Get box score for a game.

        Args:
            event_id: Event ID.

        Returns:
            Box score with team and player statistics.
        """
        return self.event(event_id)

    def positions(self) -> dict[str, Any]:
        """Get all positions for this sport.

        Returns:
            Position data.
        """
        return self.client.get_core(f"{self._core_endpoint()}/positions")

    def leaders(self, category: str | None = None) -> dict[str, Any]:
        """Get statistical leaders.

        Args:
            category: Stat category to filter by.

        Returns:
            Leaders data.
        """
        endpoint = f"{self._core_endpoint()}/leaders"
        if category:
            endpoint = f"{endpoint}/{category}"
        return self.client.get_core(endpoint)

    # -------------------------------------------------------------------------
    # Convenience methods for common operations
    # -------------------------------------------------------------------------

    def today(self) -> dict[str, Any]:
        """Get today's games.

        Returns:
            Scoreboard data for today.

        Example:
            >>> nfl = NFL()
            >>> games = nfl.today()
            >>> for event in games.get("events", []):
            ...     print(event["name"])
        """
        return self.scoreboard(dates=date.today().strftime("%Y%m%d"))

    def yesterday(self) -> dict[str, Any]:
        """Get yesterday's games.

        Returns:
            Scoreboard data for yesterday.
        """
        d = date.today() - timedelta(days=1)
        return self.scoreboard(dates=d.strftime("%Y%m%d"))

    def tomorrow(self) -> dict[str, Any]:
        """Get tomorrow's games.

        Returns:
            Scoreboard data for tomorrow.
        """
        d = date.today() + timedelta(days=1)
        return self.scoreboard(dates=d.strftime("%Y%m%d"))

    def on_date(self, d: date | str) -> dict[str, Any]:
        """Get games for a specific date.

        Args:
            d: A date object or string in YYYYMMDD format.

        Returns:
            Scoreboard data for the specified date.

        Example:
            >>> from datetime import date
            >>> nfl = NFL()
            >>> games = nfl.on_date(date(2024, 12, 25))
            >>> games = nfl.on_date("20241225")  # also works
        """
        if isinstance(d, date):
            d = d.strftime("%Y%m%d")
        return self.scoreboard(dates=d)

    def date_range(self, start: date | str, end: date | str) -> dict[str, Any]:
        """Get games within a date range.

        Fetches one day at a time and merges the events, since ESPN's
        scoreboard endpoint no longer accepts a `YYYYMMDD-YYYYMMDD` range.

        Args:
            start: Start date (inclusive).
            end: End date (inclusive).

        Returns:
            Scoreboard data for the date range, with events from every day merged.

        Example:
            >>> from datetime import date
            >>> nfl = NFL()
            >>> games = nfl.date_range(date(2024, 12, 20), date(2024, 12, 31))
        """
        if isinstance(start, str):
            start = datetime.strptime(start, "%Y%m%d").date()
        elif isinstance(start, datetime):
            start = start.date()
        if isinstance(end, str):
            end = datetime.strptime(end, "%Y%m%d").date()
        elif isinstance(end, datetime):
            end = end.date()

        data: dict[str, Any] = {}
        events: list[Any] = []
        d = start
        while d <= end:
            data = self.on_date(d)
            events.extend(data.get("events", []))
            d += timedelta(days=1)
        return {**data, "events": events}

    def live(self) -> dict[str, Any]:
        """Get currently live/in-progress games.

        Returns:
            Scoreboard data filtered to only in-progress games.

        Example:
            >>> nfl = NFL()
            >>> live_games = nfl.live()
            >>> print(f"{len(live_games['events'])} games in progress")
        """
        data = self.today()
        events = data.get("events", [])
        live_events = [
            e for e in events if ((e.get("status") or {}).get("type") or {}).get("state") == "in"
        ]
        return {**data, "events": live_events}

    def for_week(self, week_num: int, season: int | None = None) -> dict[str, Any]:
        """Get games for a specific week (for weekly sports like NFL/NCAAF).

        Args:
            week_num: Week number (e.g., 1-18 for NFL regular season).
            season: Season year. Defaults to current season.

        Returns:
            Scoreboard data for the specified week.

        Example:
            >>> nfl = NFL()
            >>> week10 = nfl.for_week(10, 2024)
        """
        return self.scoreboard(week=week_num, season=season)

    def close(self) -> None:
        """Close client if we own it."""
        if self._owns_client:
            self.client.close()

    def __enter__(self) -> "BaseSport":
        return self

    def __exit__(self, *args) -> None:
        self.close()


class DraftTransactionsMixin(BaseSport):
    """Shared draft/free-agent/transaction endpoints for the core `/leagues/` API."""

    def draft(self, year: int | None = None) -> dict[str, Any]:
        """Get league draft data.

        Args:
            year: Draft year.

        Returns:
            Draft data.
        """
        params = {"year": year} if year else None
        return self.client.get_core(f"{self._core_endpoint()}/draft", params)

    def free_agents(self) -> dict[str, Any]:
        """Get free agents.

        Returns:
            Free agent data.
        """
        return self.client.get_core(f"{self._core_endpoint()}/freeagents")

    def transactions(self, limit: int | None = None) -> dict[str, Any]:
        """Get transactions.

        Args:
            limit: Maximum number of results.

        Returns:
            Transaction data.
        """
        params = {"limit": limit} if limit else None
        return self.client.get_core(f"{self._core_endpoint()}/transactions", params)
