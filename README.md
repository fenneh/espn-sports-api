# espn-sports-api

[![PyPI](https://img.shields.io/pypi/v/espn-sports-api)](https://pypi.org/project/espn-sports-api/)
[![CI](https://github.com/fenneh/espn-sports-api/actions/workflows/ci.yml/badge.svg)](https://github.com/fenneh/espn-sports-api/actions/workflows/ci.yml)
[![Python](https://img.shields.io/pypi/pyversions/espn-sports-api)](https://pypi.org/project/espn-sports-api/)
[![License](https://img.shields.io/pypi/l/espn-sports-api)](https://github.com/fenneh/espn-sports-api/blob/main/LICENSE)
[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/fenneh/espn-sports-api/blob/main/examples/notebooks/explore_sports_data.ipynb)
[![Deepnote](https://deepnote.com/buttons/launch-in-deepnote-small.svg)](https://deepnote.com/launch?url=https://github.com/fenneh/espn-sports-api/blob/main/examples/notebooks/explore_sports_data.ipynb)

A Python client for ESPN's public sports APIs. Its only dependency is `requests`, and you don't need an API key for any of the public endpoints (only private fantasy leagues need ESPN cookies).

Responses come back as the raw JSON dicts ESPN returns, with a few optional dataclass parsers and odds helpers included if you'd rather not dig through nested dicts yourself.

```bash
uv add espn-sports-api
# or
pip install espn-sports-api
```

```python
from espn_sports_api import NFL, NBA, Soccer, quick_scores

# Today's scores in one line
scores = quick_scores("nba")

# Or use a sport class directly
nfl = NFL()
today = nfl.today()

nba = NBA()
roster = nba.team_roster("lal")

epl = Soccer(league="epl")
table = epl.standings()
```

## Supported sports

| Sport | Classes | Coverage |
|-------|---------|----------|
| Football | `NFL`, `NCAAF`, `CFL`, `XFL` | NFL, College Football, CFL, XFL |
| Basketball | `NBA`, `NCAAB`, `WomensNCAAB`, `WNBA` | NBA, College Basketball, WNBA |
| Baseball | `MLB`, `CollegeBaseball` | MLB, College Baseball |
| Hockey | `NHL` | NHL |
| Soccer | `Soccer` | 89 leagues via friendly aliases (or any raw ESPN code like `eng.1`) |
| MMA | `UFC` | UFC |
| Golf | `Golf` | PGA, LPGA, European Tour, Champions |
| Racing | `Racing` | F1, NASCAR, IndyCar |
| Tennis | `Tennis` | ATP, WTA |
| Fantasy | `FantasyFootball`, `FantasyBasketball`, `FantasyBaseball`, `FantasyHockey` | Public and private ESPN fantasy leagues |

## Everyday usage

Every sport class inherits a common set of methods: `scoreboard()`, `today()`, `yesterday()`, `tomorrow()`, `on_date()`, `date_range()`, `live()`, `for_week()`, `standings()`, `teams()`, `team()`, `team_roster()`, `team_schedule()`, `injuries()`, `event()`, and `news()`.

```python
from datetime import date
from espn_sports_api import NCAAF, NCAAFConference, NFL, SeasonType, Soccer

# Filter scoreboards by week, season type, or college conference
nfl = NFL()
playoffs = nfl.scoreboard(season=2024, seasontype=SeasonType.POSTSEASON)

ncaaf = NCAAF()
sec_games = ncaaf.scoreboard(conference="SEC")
big_ten = ncaaf.scoreboard(conference=NCAAFConference.BIG_TEN)

# Soccer fixtures and date ranges
epl = Soccer(league="epl")
weekend = epl.date_range(date(2026, 10, 10), date(2026, 10, 12))
arsenal = epl.team_schedule("359", fixtures=True)
```

`date_range()` fetches one day at a time and stitches the events together because ESPN's scoreboard endpoint stopped accepting `YYYYMMDD-YYYYMMDD` ranges reliably.

If ESPN blocks a soccer scoreboard request with a 403, the client automatically retries via ESPN's CDN and returns the same scoreboard shape. Other HTTP errors raise as normal, and failed responses are never cached.

## Odds and models

Scoreboards include betting lines when available, and `Odds` pulls them out into simple dataclasses or dicts. There are also parsers (`parse_teams`, `parse_injuries`, `parse_transactions`, `parse_venues`, `parse_athletes`) for turning common responses into dataclasses, plus fantasy league classes (`FantasyFootball`, `FantasyBasketball`, `FantasyBaseball`, `FantasyHockey`).

```python
from espn_sports_api import FantasyFootball, NFL, Odds, parse_injuries

nfl = NFL()
for game in Odds.from_scoreboard(nfl.scoreboard()):
    print(f"{game.away_team} @ {game.home_team}", game.spread, game.total)

for injury in parse_injuries(nfl.injuries())[:5]:
    print(injury)

# Public fantasy league (pass swid and espn_s2 for private leagues)
league = FantasyFootball(league_id=123456, season=2024)
standings = league.standings()
```

## Caching and errors

Pass a shared `ESPNClient` if you want response caching or custom timeouts. Caching is off by default; set `cache_ttl` for an in-memory cache, and add `cache_dir` to keep it on disk between runs.

```python
from pathlib import Path
from espn_sports_api import ESPNClient, NFL

client = ESPNClient(cache_ttl=300, cache_dir=Path("./cache"))
with NFL(client=client) as nfl:
    scores = nfl.scoreboard()
```

GET requests retry up to 3 times with backoff on 429 and 5xx responses (pass `retries=0` to disable). Errors raise typed exceptions under `ESPNApiError`: `ESPNNotFoundError` (404), `ESPNRateLimitError` (429), `ESPNServerError` (5xx), `ESPNTimeoutError`, and `ESPNResponseError`.

Worth knowing up front: these are ESPN's unofficial public endpoints, so ESPN changes fields now and then and tends to return 403s to cloud and CI IP ranges.

## Examples

Runnable scripts and an exploratory notebook live in [`examples/`](examples/):

```bash
python examples/scripts/nfl_example.py
python examples/scripts/soccer_epl_example.py
```

## Docs & links

- [`llms.txt`](llms.txt) - full Python API, sport-specific methods, models, constants, and endpoint reference (written for agents, or if you just want the dry reference)
- [`AGENTS.md`](AGENTS.md) - repo layout, invariants, and dev commands for coding agents working in here

MIT licensed. See [`LICENSE`](LICENSE).
