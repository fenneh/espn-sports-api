"""Data models for ESPN API responses."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class Venue:
    """Stadium/venue information."""

    id: str
    name: str
    city: str
    state: str
    country: str
    capacity: int | None = None
    indoor: bool = False
    grass: bool = True

    def __str__(self) -> str:
        location = f"{self.city}, {self.state}" if self.state else self.city
        cap = f" ({self.capacity:,} capacity)" if self.capacity else ""
        return f"{self.name} - {location}{cap}"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Venue":
        """Create Venue from API response dict."""
        address = data.get("address") or {}
        venue_id = data.get("id")
        return cls(
            id="" if venue_id is None else str(venue_id),
            name=data.get("fullName") or data.get("name") or "",
            city=address.get("city", ""),
            state=address.get("state", ""),
            country=address.get("country", ""),
            capacity=data.get("capacity"),
            indoor=data.get("indoor", False),
            grass=data.get("grass", True),
        )


@dataclass
class Broadcast:
    """TV broadcast information."""

    network: str
    market: str
    language: str
    region: str

    def __str__(self) -> str:
        return self.network

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Broadcast":
        """Create Broadcast from API response dict."""
        return cls(
            network=data.get("names", [""])[0] if data.get("names") else "",
            market=data.get("market", ""),
            language=data.get("lang", "en"),
            region=data.get("region", ""),
        )


@dataclass
class Weather:
    """Game weather conditions."""

    temperature: int
    conditions: str
    high_temp: int | None = None
    low_temp: int | None = None

    def __str__(self) -> str:
        return f"{self.temperature}°F, {self.conditions}"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Weather":
        """Create Weather from API response dict."""
        return cls(
            temperature=data.get("temperature", 0),
            conditions=data.get("displayValue") or data.get("conditionId") or "",
            high_temp=data.get("highTemperature"),
            low_temp=data.get("lowTemperature"),
        )


@dataclass
class Injury:
    """Player injury information."""

    athlete_id: str
    athlete_name: str
    team: str
    position: str
    status: str
    injury_type: str
    body_part: str
    description: str
    return_date: str | None = None

    def __str__(self) -> str:
        injury = self.injury_type or self.body_part
        return f"{self.athlete_name} ({self.position}, {self.team}): {self.status} - {injury}"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Injury":
        """Create Injury from API response dict."""
        athlete = data.get("athlete") or {}
        details = data.get("details") or {}
        athlete_id = athlete.get("id")
        return cls(
            athlete_id="" if athlete_id is None else str(athlete_id),
            athlete_name=athlete.get("displayName", ""),
            team=(athlete.get("team") or {}).get("displayName", ""),
            position=(athlete.get("position") or {}).get("abbreviation", ""),
            status=data.get("status", ""),
            injury_type=details.get("type", ""),
            body_part=details.get("location", ""),
            description=data.get("longComment") or data.get("shortComment") or "",
            return_date=details.get("returnDate"),
        )


@dataclass
class Transaction:
    """Player transaction (trade, signing, etc.)."""

    id: str
    date: str
    transaction_type: str
    description: str
    team: str
    athlete_name: str | None = None

    def __str__(self) -> str:
        player = f"{self.athlete_name} - " if self.athlete_name else ""
        return f"{self.date}: {player}{self.team} - {self.transaction_type}"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Transaction":
        """Create Transaction from API response dict."""
        txn_id = data.get("id")
        return cls(
            id="" if txn_id is None else str(txn_id),
            date=data.get("date", ""),
            transaction_type=(data.get("type") or {}).get("text", ""),
            description=data.get("description", ""),
            team=(data.get("team") or {}).get("displayName", ""),
            athlete_name=(data.get("athlete") or {}).get("displayName"),
        )


@dataclass
class Athlete:
    """Athlete/player information."""

    id: str
    name: str
    first_name: str
    last_name: str
    jersey: str | None = None
    position: str | None = None
    team: str | None = None
    height: str | None = None
    weight: int | None = None
    age: int | None = None
    college: str | None = None
    birthplace: str | None = None
    experience: int | None = None
    headshot_url: str | None = None

    def __str__(self) -> str:
        jersey = f"#{self.jersey} " if self.jersey else ""
        pos_team = f"({self.position}, {self.team})" if self.position and self.team else ""
        return f"{jersey}{self.name} {pos_team}".strip()

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Athlete":
        """Create Athlete from API response dict."""
        birthplace = data.get("birthPlace")
        bp_str = ""
        if isinstance(birthplace, dict):
            city = birthplace.get("city") or ""
            state_or_country = birthplace.get("state") or birthplace.get("country") or ""
            bp_str = ", ".join(part for part in (city, state_or_country) if part)

        position_data = data.get("position")
        position = position_data.get("abbreviation") if isinstance(position_data, dict) else None

        team_data = data.get("team")
        team = team_data.get("displayName") if isinstance(team_data, dict) else None

        college_data = data.get("college")
        college = college_data.get("name") if isinstance(college_data, dict) else None

        experience_data = data.get("experience")
        experience = experience_data.get("years") if isinstance(experience_data, dict) else None

        headshot_data = data.get("headshot")
        headshot_url = headshot_data.get("href") if isinstance(headshot_data, dict) else None

        athlete_id = data.get("id")
        return cls(
            id="" if athlete_id is None else str(athlete_id),
            name=data.get("displayName") or data.get("fullName") or "",
            first_name=data.get("firstName", ""),
            last_name=data.get("lastName", ""),
            jersey=data.get("jersey"),
            position=position,
            team=team,
            height=data.get("displayHeight"),
            weight=data.get("weight"),
            age=data.get("age"),
            college=college,
            birthplace=bp_str or None,
            experience=experience,
            headshot_url=headshot_url,
        )


@dataclass
class Team:
    """Team information."""

    id: str
    name: str
    abbreviation: str
    location: str
    nickname: str
    color: str
    alternate_color: str
    logo_url: str | None = None
    record: str = ""
    standing: str = ""

    def __str__(self) -> str:
        record = f" ({self.record})" if self.record else ""
        return f"{self.name} ({self.abbreviation}){record}"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Team":
        """Create Team from API response dict."""
        logos = data.get("logos") or []
        logo_url = logos[0].get("href") if logos and isinstance(logos[0], dict) else None

        record = ""
        record_items = (data.get("record") or {}).get("items") or []
        if record_items and isinstance(record_items[0], dict):
            record = record_items[0].get("summary", "")

        team_id = data.get("id")
        return cls(
            id="" if team_id is None else str(team_id),
            name=data.get("displayName", ""),
            abbreviation=data.get("abbreviation", ""),
            location=data.get("location", ""),
            nickname=data.get("nickname") or data.get("name") or "",
            color=data.get("color", ""),
            alternate_color=data.get("alternateColor", ""),
            logo_url=logo_url,
            record=record,
            standing=data.get("standingSummary", ""),
        )


def parse_injuries(response: dict[str, Any]) -> list[Injury]:
    """Parse injuries from API response.

    Args:
        response: Injuries API response.

    Returns:
        List of Injury objects.
    """
    items = response.get("items")
    if items:
        return [Injury.from_dict(item) for item in items]

    # NFL/NBA injuries API returns nested structure: teams -> injuries
    team_injuries = response.get("injuries") or []
    result = []
    for team_data in team_injuries:
        team_name = team_data.get("displayName", "")
        for injury in team_data.get("injuries") or []:
            parsed = Injury.from_dict(injury)
            if not parsed.team and team_name:
                parsed.team = team_name
            result.append(parsed)
    return result


def parse_transactions(response: dict[str, Any]) -> list[Transaction]:
    """Parse transactions from API response.

    Args:
        response: Transactions API response.

    Returns:
        List of Transaction objects.
    """
    items = response.get("items") or response.get("transactions") or []
    return [Transaction.from_dict(item) for item in items]


def parse_venues(response: dict[str, Any]) -> list[Venue]:
    """Parse venues from API response.

    Args:
        response: Venues API response.

    Returns:
        List of Venue objects.
    """
    items = response.get("items") or response.get("venues") or []
    return [Venue.from_dict(item) for item in items]


def parse_athletes(response: dict[str, Any]) -> list[Athlete]:
    """Parse athletes from API response.

    Args:
        response: Athletes API response.

    Returns:
        List of Athlete objects.
    """
    items = response.get("items") or response.get("athletes") or []
    return [Athlete.from_dict(item) for item in items]


def parse_teams(response: dict[str, Any]) -> list[Team]:
    """Parse teams from API response.

    Args:
        response: Teams API response.

    Returns:
        List of Team objects.
    """
    sports = response.get("sports") or []
    teams = []
    for sport in sports:
        for league in sport.get("leagues") or []:
            for team in league.get("teams") or []:
                team_data = team.get("team", team) if isinstance(team, dict) else None
                if isinstance(team_data, dict):
                    teams.append(Team.from_dict(team_data))
    return teams
