# AGENTS.md

Guide for coding agents working in the `espn-sports-api` repository.
For library usage and public API documentation, see `llms.txt`.

## Dev commands

```bash
uv sync --dev
uv run pytest tests/ -m "not integration" -q --tb=short
uvx ruff check .
uvx ruff format --check .
uv run ty check --ignore unresolved-import espn_sports_api/
```

Integration tests hit the live ESPN API:

```bash
uv run pytest tests/ -m integration -v --tb=short
```

CI (`.github/workflows/ci.yml`) runs ruff format check, ruff lint, `ty` typecheck (Python 3.12), and unit tests across Python 3.10, 3.11, 3.12, 3.13, and 3.14 (with coverage on 3.12). Integration tests run weekly via `.github/workflows/integration.yml`.

`tests/conftest.py` installs a `pytest_runtest_makereport` hook that turns live-API HTTP 403 (`ESPNApiError(status_code=403)`) into a skip because ESPN blocks GitHub Actions runner IP ranges. Any other status code or schema error still fails the test.

## Repository layout

```text
espn_sports_api/
  __init__.py          # Public exports, quick_scores(), __version__
  client.py            # ESPNClient, Cache, retry setup, soccer 403 CDN fallback
  exceptions.py        # ESPNApiError hierarchy
  constants.py         # SeasonType, conference/division IntEnums, Conferences lookup
  models.py            # Venue, Broadcast, Weather, Injury, Transaction, Athlete, Team + parse_*
  odds.py              # Odds, GameOdds, Spread, Moneyline, Total
  fantasy.py           # FantasyLeague + Football/Basketball/Baseball/Hockey subclasses
  sports/
    __init__.py        # Re-exports all 16 sport classes
    base.py            # BaseSport, DraftTransactionsMixin, STANDINGS_LEVELS
    nfl.py             # NFL (draft, depth_charts)
    nba.py             # NBA (DraftTransactionsMixin)
    mlb.py             # MLB (DraftTransactionsMixin)
    nhl.py             # NHL (DraftTransactionsMixin)
    wnba.py            # WNBA (draft, transactions on core API)
    cfl.py             # CFL (grey_cup)
    xfl.py             # XFL
    college.py         # NCAAF, NCAAB, WomensNCAAB, CollegeBaseball
    soccer.py          # Soccer (90 aliases for 89 leagues, team_schedule fixtures, table, transfers)
    ufc.py             # UFC (rankings, events, event_details, fighter)
    golf.py            # Golf (tours, leaderboard, rankings, schedule, player)
    racing.py          # Racing (series, schedule, results, driver)
    tennis.py          # Tennis (tours, rankings, schedule, tournament, player)
tests/                 # Unit tests (mocked via `responses`) + `@pytest.mark.integration` tests
examples/
  scripts/             # nfl_example.py, soccer_epl_example.py
  notebooks/           # explore_sports_data.ipynb
.github/workflows/     # ci.yml, integration.yml, publish.yml
```

## Critical invariants (do not break)

1. **Soccer scoreboard 403 CDN fallback (`espn_sports_api/client.py`)**:
   - `ESPNClient.get()` MUST only fall back to `cdn.espn.com/core/soccer/scoreboard` when the primary request returns HTTP 403 AND the endpoint has exactly 3 path segments matching `soccer/<league>/scoreboard`. Any other status code (404, 500, etc.) must raise immediately without calling CDN.
   - `_soccer_scoreboard()` splits `YYYYMMDD-YYYYMMDD` ranges into per-day CDN requests and merges `events`.
   - CDN responses MUST validate that `response["content"]["sbData"]` is a dict containing a `list` under `"events"`, raising `ESPNResponseError` otherwise.
   - Failed primary or CDN requests MUST NOT be cached; successful CDN responses are cached under the primary site API URL key.
2. **Per-day `date_range()` (`espn_sports_api/sports/base.py`)**:
   - `BaseSport.date_range()` fetches each day individually via `on_date()` and merges `events` because ESPN's scoreboard endpoint stopped accepting `YYYYMMDD-YYYYMMDD` ranges reliably. Do not collapse it into a single range query parameter.
3. **ESPN host and path routing (`client.py`, `sports/`)**:
   - Site API (`BASE_URL`, `site.api.espn.com/apis/site/v2/sports/`) uses `{sport}/{league}/...` (`_endpoint()`).
   - Standings API (`STANDINGS_URL`, `site.api.espn.com/apis/v2/sports/`) uses `{sport}/{league}/standings` (note `/apis/v2/`, not `/apis/site/v2/`).
   - Core API (`CORE_URL`, `sports.core.api.espn.com/v2/sports/`) and Web API (`WEB_URL`, `site.web.api.espn.com/apis/common/v3/sports/`) use `{sport}/leagues/{league}/...` (`_core_endpoint()`).
   - `Soccer.team_schedule()` MUST hit `soccer/all/teams/{team_id}/schedule` (not `self.LEAGUE`) and pass `fixture="true"` when `fixtures=True`.
4. **Shared client ownership (`sports/base.py`, `fantasy.py`)**:
   - Sport and fantasy classes accept an optional `client: ESPNClient | None`. Keep `self._owns_client = client is None` so `close()` and `__exit__()` only close sessions they created and never close a caller-owned shared client.
5. **Typed exceptions with retries (`client.py`, `exceptions.py`)**:
   - All custom exceptions inherit from `ESPNApiError` and expose `status_code: int | None`.
   - `urllib3.util.retry.Retry` MUST keep `raise_on_status=False` so exhausted retries on 429/5xx reach `_raise_for_status()` and raise `ESPNRateLimitError` / `ESPNServerError` rather than `requests.exceptions.RetryError`.
6. **Version fallback sync (`pyproject.toml`, `espn_sports_api/__init__.py`, `tests/test_version.py`)**:
   - `espn_sports_api/__init__.py` falls back to a hardcoded version string when package metadata is missing, and `tests/test_version.py` asserts that exact fallback. Always update all three files together on version bumps.
7. **Unit test network isolation (`tests/`)**:
   - Unit tests MUST stay completely offline using `responses` (`@responses.activate`). Any test that makes live HTTP calls to ESPN MUST be marked `@pytest.mark.integration`.

## Style & conventions

- Python 3.10+, `from __future__ import annotations`. Keep runtime dependencies minimal (only `requests>=2.28.0`).
- Ruff config in `pyproject.toml`: `line-length = 100`, `target-version = "py310"`, rules `E, F, W, I`, double quotes, `examples/` excluded.
- Type checking runs `uv run ty check --ignore unresolved-import espn_sports_api/`.
- Keep `__all__` in `espn_sports_api/__init__.py` and `espn_sports_api/sports/__init__.py` updated whenever adding public classes or helpers.
- Releases: bump version in `pyproject.toml`, `espn_sports_api/__init__.py`, and `tests/test_version.py`, then publish a GitHub Release to trigger `.github/workflows/publish.yml` (`uv build` + PyPI OIDC publish).
