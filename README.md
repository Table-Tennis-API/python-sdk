# Table Tennis API: Python client

The official Python client for the [Table Tennis API](https://tabletennisapi.com): table tennis results with every game score, live scores, point by point, tournament draws, league tables, world rankings, players and head to head, from the world tour to the daily leagues.

[Website](https://tabletennisapi.com) · [Documentation](https://tabletennisapi.com/documentation) · [Get a free key](https://tabletennisapi.com/signup) · [Plans](https://tabletennisapi.com/pricing) · [Support](https://tabletennisapi.com/support)

```python
from tabletennisapi import Client

tt = Client("your key")

for match in tt.matches.yesterday().items():
    a, b = match["sides"]
    print(match["event"]["name"], a["name"], match["score"]["a"], match["score"]["b"], b["name"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find a player](#find-a-player) · [head to head](#head-to-head) · [a player's figures](#a-players-figures) · [a tournament draw](#a-tournament-draw) · [live scores](#live-scores) · [point by point](#point-by-point) · [world rankings](#world-rankings) · [a league table](#a-league-table) · [keep a copy current](#keep-a-copy-current) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **World tour** | Senior and youth events with players and every game score since December 2024, and the calendar back to November 2021 |
| **Daily leagues** | Setka Cup, TT Elite Series, TT Cup and Czech Liga Pro, some of them since 2018 |
| **Club leagues** | The T.League for men and women, the Bundesliga and the German Cup, with league tables |
| **Points** | Every score in every game with who served, for matches that hold it |
| **Live** | Matches in play with the game in progress, read about every 10 seconds |
| **Draws** | Knockout brackets with byes and next matches, group tables and qualifying |
| **Rankings** | World rankings by week for singles, doubles, youth and para lists |
| **Players** | Profiles, records by discipline, figures over any set of matches, and head to head |

How much a match holds differs from league to league. `tt.database.coverage()` counts it, for a league, a season, an event or a range of dates.

## Install

```bash
pip install tabletennisapi
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://tabletennisapi.com/signup). No card is needed.
2. Set it as `TABLE_TENNIS_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from tabletennisapi import Client

with Client() as tt:
    for m in tt.matches.list("2026-12-24", league="setka-cup").items():
        print(m["start_time"], m["status"], m["sides"][0]["name"], "v", m["sides"][1]["name"], m["score"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
player = tt.players.get("pl_9gf3pw6t")
player["name"]                              # "Wang Yidi"
player.data                                 # the plain dict
player.meta                                 # paging, and notes on the answer
player.rate_limit.quota_remaining           # calls left today
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Free** in [the table below](#every-endpoint), at 50 calls a day and 10 a minute. Matches on it run from yesterday to the calendar ahead, and some details of a match may be left empty. World rankings, player profiles and events are open too.

A call your plan does not reach raises `UpgradeRequiredError`, which says what opens it.

## Recipes

### Find a player

```python
for p in tt.players.list("wang", country="CHN").items(max=10):
    print(p["id"], p["name"], p["country"])
```

Every match gives the same ids, so you only look one up once.

### Head to head

```python
meetings = tt.players.head_to_head("pl_9gf3pw6t", "pl_ccrw3f2k")
print(meetings.meta["summary"])                                 # {"played": 9, "wins_a": 1, "wins_b": 8, ...}
for m in meetings.items():
    print(m["date"], m["event"]["name"], m["round_name"], m["score"], [(g["a"], g["b"]) for g in m["games"]])
```

### A player's figures

```python
stats = tt.players.stats("pl_9gf3pw6t", last_n=50)
print(stats["matches"]["won"], "of", stats["matches"]["played"], "matches")
print(stats["deciding_games_won"], "of", stats["deciding_games_played"], "deciding games")

tt.players.stats("pl_9gf3pw6t", opponent_id="pl_ccrw3f2k")      # against one player
tt.players.stats("pl_9gf3pw6t", discipline="WS", tier=1)        # singles at the top events
```

### A tournament draw

```python
draw = tt.events.draw("ev_rfbr6jms", "WS", player_id="pl_9gf3pw6t")
for m in draw["knockout"]:
    names = [side["name"] for side in m["sides"]]
    print(m["round_name"], *names, m["score"])
for step in draw["path"]:                                       # her way through it
    print(step["round"], step["result"])
```

### Live scores

```python
for m in tt.matches.live():
    a, b = m["sides"]
    print(a["name"], m["score"]["a"], m["score"]["b"], b["name"], m["current_game"])
```

`meta["seconds_behind"]` says how old the scores are.

### Point by point

```python
for m in tt.matches.list("2026-12-23", has_points=True).items(max=3):
    for p in tt.matches.points(m["id"]):
        print(m["id"], "game", p["game"], p["a"], p["b"], "served by", p["server"])
```

### World rankings

```python
for row in tt.rankings.list("WS")[:10]:
    print(row["rank"], row["player"]["name"], row["points"], row["movement"])

tt.rankings.list("MS", date="2026-12-01")                       # the list that stood that day
tt.rankings.list("XD", doubles="pair")                          # pairs ranked together

for week in tt.players.rankings("pl_9gf3pw6t", discipline="WS").items(max=52):
    print(week["week"], week["rank"])
```

### A league table

```python
season = tt.events.list(league="t-league-men")[0]
for row in tt.events.standings(season["id"]):
    print(row["rank"], row["team"]["name"], row["league_points"], row["won"], row["lost"])
```

### Keep a copy current

```python
from datetime import datetime, timedelta, timezone

an_hour_ago = datetime.now(timezone.utc) - timedelta(hours=1)
for page in tt.database.changes(an_hour_ago, type="match").pages():
    for c in page:
        print(c["changed_at"], c["action"], c["id"])
since = page.meta["next_since"]                                 # ask again from here
```

Each page says how far it goes, so the time to ask from next is the one on the last page.

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(tt.players.matches("pl_9gf3pw6t", discipline="WS").items()))
df.groupby("event.name")["id"].count()
```

## Every endpoint

The 21 endpoints here each link to their own page in the documentation, with every parameter. **Live or Archive** is either paid plan, for the dates it reads. Complete opens everything.

### Matches and live scores

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `matches.list()` | [`GET /v1/matches`](https://tabletennisapi.com/documentation/endpoints/matches) | Matches on a day, or between two days up to 31 apart | Free |
| `matches.get()` | [`GET /v1/matches/{id}`](https://tabletennisapi.com/documentation/endpoints/match) | One match: players, every game, length, table, timeouts and cards, each side's world rank that day and its form | Free |
| `matches.points()` | [`GET /v1/matches/{id}/points`](https://tabletennisapi.com/documentation/endpoints/match-points) | Every score in every game, with who served | Free |
| `matches.statistics()` | [`GET /v1/matches/{id}/statistics`](https://tabletennisapi.com/documentation/endpoints/match-statistics) | Points won on serve and return, the longest run and games won from 10-10, over the match or one game | Live or Archive |
| `matches.yesterday()` | [`GET /v1/results/yesterday`](https://tabletennisapi.com/documentation/endpoints/results-yesterday) | Every match finished yesterday | Free |
| `matches.live()` | [`GET /v1/live`](https://tabletennisapi.com/documentation/endpoints/live) | Matches being played now, with the game in progress, read about every 10 seconds | Live |

### Events

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `events.list()` | [`GET /v1/events`](https://tabletennisapi.com/documentation/endpoints/events) | Past, running and scheduled events, newest first | Free |
| `events.get()` | [`GET /v1/events/{id}`](https://tabletennisapi.com/documentation/endpoints/event) | One event: dates, venue, and its disciplines with match counts | Free |
| `events.matches()` | [`GET /v1/events/{id}/matches`](https://tabletennisapi.com/documentation/endpoints/event-matches) | An event's matches, in order of play | Free |
| `events.draw()` | [`GET /v1/events/{id}/draw`](https://tabletennisapi.com/documentation/endpoints/event-draw) | One draw: the knockout bracket, the group tables and any qualifying | Live or Archive |
| `events.standings()` | [`GET /v1/events/{id}/standings`](https://tabletennisapi.com/documentation/endpoints/event-standings) | The table of a club league season | Live or Archive |

### Players

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `players.list()` | [`GET /v1/players`](https://tabletennisapi.com/documentation/endpoints/players) | Players by part of a name, by country, or all of them | Free |
| `players.get()` | [`GET /v1/players/{id}`](https://tabletennisapi.com/documentation/endpoints/player) | A player's country, birth date, record by discipline and world ranks | Free |
| `players.matches()` | [`GET /v1/players/{id}/matches`](https://tabletennisapi.com/documentation/endpoints/player-matches) | A player's matches, newest first, singles and doubles | Live or Archive |
| `players.stats()` | [`GET /v1/players/{id}/stats`](https://tabletennisapi.com/documentation/endpoints/player-stats) | Matches, games and points won and lost, over any set of matches | Live or Archive |
| `players.rankings()` | [`GET /v1/players/{id}/rankings`](https://tabletennisapi.com/documentation/endpoints/player-rankings) | A player's world ranking week by week, newest first | Live or Archive |
| `players.head_to_head()` | [`GET /v1/h2h/{a}/{b}`](https://tabletennisapi.com/documentation/endpoints/h2h) | Every meeting of two players, with the record in `meta["summary"]` | Live or Archive |

### World rankings

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `rankings.list()` | [`GET /v1/rankings`](https://tabletennisapi.com/documentation/endpoints/rankings) | The top 100 of a list, with points and movement: this week's, or by `week` (`2026-41`) or `date` | Free |

### Coverage and changes

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `database.coverage()` | [`GET /v1/coverage`](https://tabletennisapi.com/documentation/endpoints/coverage) | How many matches a league, season, event or range of dates holds, and how many have game scores and points | Free |
| `database.changes()` | [`GET /v1/changes`](https://tabletennisapi.com/documentation/endpoints/changes) | What was added, finished, moved, corrected or removed since a time, oldest first | Live or Archive |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://tabletennisapi.com/documentation/endpoints/usage) | The plan, calls used today, the limits and the dates it reads | Free |

## Paging

Lists come up to 50 rows a page. `items()` walks all of them, fetching as it goes:

```python
for m in tt.players.matches("pl_9gf3pw6t").items():          # every match
    ...
for m in tt.players.matches("pl_9gf3pw6t").items(max=100):  # the last 100
    ...
for page in tt.players.rankings("pl_9gf3pw6t").pages():
    print(page.meta["count"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from tabletennisapi import AsyncClient

async def main():
    async with AsyncClient() as tt:
        a, b = await asyncio.gather(tt.players.get("pl_9gf3pw6t"), tt.players.get("pl_ccrw3f2k"))
        print(a["name"], b["name"])
        page = await tt.matches.yesterday()
        async for m in page.items():
            print(m["sides"][0]["name"], m["score"]["a"], m["score"]["b"], m["sides"][1]["name"])

asyncio.run(main())
```

## Errors

Every error extends `TableTennisAPIError`. Those the API sends also carry `status`, `code`, a more exact `reason`, and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the dates are on a bigger plan |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls are spent. They start again at 00:00 UTC |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from tabletennisapi import NotFoundError, UpgradeRequiredError

try:
    match = tt.matches.get("mt_aw2ty7yt")
except NotFoundError:
    print("No such match")
except UpgradeRequiredError as e:
    print(e)
```

The API's own list is on the [errors page](https://tabletennisapi.com/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `tt.last_rate_limit` holds the limits from the last answer, and `tt.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://tabletennisapi.com/pricing).

## Settings

```python
Client(
    api_key=None,          # or TABLE_TENNIS_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `tt.get("/v1/players/{id}/stats", {"id": "pl_9gf3pw6t"})`.

## Questions

**Is there a free table tennis API?** Yes. A [free key](https://tabletennisapi.com/signup) reads yesterday's results, today's matches and the calendar ahead, with the world rankings and player profiles, and no card.

**Does it have live table tennis scores?** Yes, on the Live and Complete plans, through `tt.matches.live()`.

**Does it cover Setka Cup, TT Cup and Czech Liga Pro?** Yes, with TT Elite Series, the T.League and the Bundesliga. Pass `league="setka-cup"` and so on.

**Does it cover women's and doubles events?** Yes. `discipline` is `WS`, `WD` or `XD`, and `MS` or `MD` for the men.

**Does it have youth and para table tennis?** Yes. Youth matches carry an age group from U11 to U19, and para matches a class.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://tabletennisapi.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://tabletennisapi.com/support). For this client, open an [issue](https://github.com/Table-Tennis-API/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://tabletennisapi.com/terms).
