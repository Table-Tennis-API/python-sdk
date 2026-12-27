"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~tabletennisapi.Client` a call returns a :class:`~tabletennisapi.Response`, on
:class:`~tabletennisapi.AsyncClient` an awaitable :class:`~tabletennisapi.AsyncResponse`.

Each description ends with the plan that opens it: https://tabletennisapi.com/pricing

Ids never change: ``ev_`` is an event, ``mt_`` a match, ``pl_`` a player and ``tm_`` a club. ``discipline`` is ``MS``,
``WS``, ``MD``, ``WD`` or ``XD``, and ``MT``, ``WT`` or ``XT`` for teams. ``league`` is ``setka-cup``, ``setka-cup-women``,
``tt-elite-series``, ``tt-cup``, ``czech-liga-pro``, ``t-league-men``, ``t-league-women``, ``bundesliga-men`` or
``german-cup-men``. ``country`` is three letters, such as ``CHN``. A page holds up to 50 rows.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Matches(_Resource[R]):
    """Results, game scores, points and live scores."""

    def list(self, date: Optional[Day] = None, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
             league: Optional[str] = None, season: Optional[str] = None, round: Optional[str] = None,
             discipline: Optional[str] = None, age_group: Optional[str] = None, tier: Optional[int] = None,
             status: Optional[str] = None, has_points: Optional[bool] = None, country: Optional[str] = None,
             sort: Optional[str] = None, updated_since: Optional[Union[str, datetime]] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/matches``: matches on a day, or between two days up to 31 apart. Today when no day is
        given. ``updated_since`` gives only what changed. Plan: Free."""
        return self._get("/v1/matches", date=date, date_from=date_from, date_to=date_to, league=league, season=season,
                         round=round, discipline=discipline, age_group=age_group, tier=tier, status=status,
                         has_points=has_points, country=country, sort=sort, updated_since=updated_since,
                         per_page=per_page, page=page, cursor=cursor)

    def get(self, match_id: str) -> R:  # noqa: A002
        """``GET /v1/matches/{id}``: one match: players, every game, length, table, timeouts and cards, each
        side's world rank that day and its form. Plan: Free."""
        return self._get("/v1/matches/{id}", id=match_id)

    def points(self, match_id: str) -> R:  # noqa: A002
        """``GET /v1/matches/{id}/points``: every score in every game, with who served. Plan: Free."""
        return self._get("/v1/matches/{id}/points", id=match_id)

    def statistics(self, match_id: str, game: Optional[int] = None) -> R:  # noqa: A002
        """``GET /v1/matches/{id}/statistics``: points won on serve and return, the longest run and games won
        from 10-10, over the match or one game. Plan: Live or Archive."""
        return self._get("/v1/matches/{id}/statistics", id=match_id, game=game)

    def yesterday(self, *, league: Optional[str] = None, discipline: Optional[str] = None,
                  per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/yesterday``: every match finished yesterday. Plan: Free."""
        return self._get("/v1/results/yesterday", league=league, discipline=discipline, per_page=per_page, page=page,
                         cursor=cursor)

    def live(self, *, league: Optional[str] = None, discipline: Optional[str] = None) -> R:
        """``GET /v1/live``: matches being played now, with the game in progress, read about every 10 seconds.
        Plan: Live."""
        return self._get("/v1/live", league=league, discipline=discipline)


class Events(_Resource[R]):
    """Tournaments and league seasons."""

    def list(self, q: Optional[str] = None, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
             league: Optional[str] = None, season: Optional[str] = None, country: Optional[str] = None,
             tier: Optional[int] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/events``: past, running and scheduled events, newest first. ``tier`` runs from 1, the top
        senior events, to 5. Plan: Free."""
        return self._get("/v1/events", q=q, date_from=date_from, date_to=date_to, league=league, season=season,
                         country=country, tier=tier, per_page=per_page, page=page, cursor=cursor)

    def get(self, event_id: str) -> R:  # noqa: A002
        """``GET /v1/events/{id}``: one event: dates, venue, and its disciplines with match counts. Plan:
        Free."""
        return self._get("/v1/events/{id}", id=event_id)

    def matches(self, event_id: str, *, discipline: Optional[str] = None, age_group: Optional[str] = None,
                para_class: Optional[str] = None, round: Optional[str] = None, status: Optional[str] = None,
                has_points: Optional[bool] = None, updated_since: Optional[Union[str, datetime]] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{id}/matches``: an event's matches, in order of play. Plan: Free."""
        return self._get("/v1/events/{id}/matches", id=event_id, discipline=discipline, age_group=age_group,
                         para_class=para_class, round=round, status=status, has_points=has_points,
                         updated_since=updated_since, per_page=per_page, page=page, cursor=cursor)

    def draw(self, event_id: str, discipline: Optional[str] = None, *, age_group: Optional[str] = None,  # noqa: A002
             para_class: Optional[str] = None, player_id: Optional[str] = None) -> R:
        """``GET /v1/events/{id}/draw``: one draw: the knockout bracket, the group tables and any qualifying.
        ``player_id`` adds that player's path. Plan: Live or Archive."""
        return self._get("/v1/events/{id}/draw", id=event_id, discipline=discipline, age_group=age_group,
                         para_class=para_class, player_id=player_id)

    def standings(self, event_id: str, team_id: Optional[str] = None) -> R:  # noqa: A002
        """``GET /v1/events/{id}/standings``: the table of a club league season. ``team_id`` adds the results
        behind one club's place. Plan: Live or Archive."""
        return self._get("/v1/events/{id}/standings", id=event_id, team_id=team_id)


class Players(_Resource[R]):
    """Players: search, results, figures, rankings and head to head."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: players by part of a name, by country, or all of them. Plan: Free."""
        return self._get("/v1/players", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, player_id: str) -> R:  # noqa: A002
        """``GET /v1/players/{id}``: a player's country, birth date, record by discipline and world ranks.
        Plan: Free."""
        return self._get("/v1/players/{id}", id=player_id)

    def matches(self, player_id: str, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
                discipline: Optional[str] = None, opponent_id: Optional[str] = None,
                opponent_country: Optional[str] = None, league: Optional[str] = None, season: Optional[str] = None,
                event_id: Optional[str] = None, tier: Optional[int] = None, round: Optional[str] = None,
                status: Optional[str] = None, has_points: Optional[bool] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/matches``: a player's matches, newest first, singles and doubles. Plan: Live
        or Archive."""
        return self._get("/v1/players/{id}/matches", id=player_id, date_from=date_from, date_to=date_to,
                         discipline=discipline, opponent_id=opponent_id, opponent_country=opponent_country,
                         league=league, season=season, event_id=event_id, tier=tier, round=round, status=status,
                         has_points=has_points, per_page=per_page, page=page, cursor=cursor)

    def stats(self, player_id: str, *, last_n: Optional[int] = None, opponent_id: Optional[str] = None,  # noqa: A002
              league: Optional[str] = None, tier: Optional[int] = None, discipline: Optional[str] = None,
              date_from: Optional[Day] = None, date_to: Optional[Day] = None) -> R:
        """``GET /v1/players/{id}/stats``: matches, games and points won and lost, over any set of matches.
        ``last_n`` takes only the newest. Plan: Live or Archive."""
        return self._get("/v1/players/{id}/stats", id=player_id, last_n=last_n, opponent_id=opponent_id,
                         league=league, tier=tier, discipline=discipline, date_from=date_from, date_to=date_to)

    def rankings(self, player_id: str, *, discipline: Optional[str] = None, doubles: Optional[str] = None,
                 list: Optional[str] = None, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
                 per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players/{id}/rankings``: a player's world ranking week by week, newest first. Plan: Live
        or Archive."""
        return self._get("/v1/players/{id}/rankings", id=player_id, discipline=discipline, doubles=doubles, list=list,
                         date_from=date_from, date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def head_to_head(self, player_a: str, player_b: str, *, per_page: Optional[int] = None,
                     page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/h2h/{a}/{b}``: every meeting of two players, with the record in ``meta["summary"]``.
        Plan: Live or Archive."""
        return self._get("/v1/h2h/{a}/{b}", a=player_a, b=player_b, per_page=per_page, page=page, cursor=cursor)


class Rankings(_Resource[R]):
    """The world rankings."""

    def list(self, discipline: Optional[str] = None, *, doubles: Optional[str] = None, list: Optional[str] = None,
             week: Optional[str] = None, date: Optional[Day] = None, para_class: Optional[str] = None,
             country: Optional[str] = None) -> R:
        """``GET /v1/rankings``: the top 100 of a list, with points and movement: this week's, or by ``week``
        (``2026-41``) or ``date``. ``list`` is ``senior``, ``youth`` or ``para``. Plan: Free."""
        return self._get("/v1/rankings", discipline=discipline, doubles=doubles, list=list, week=week, date=date,
                         para_class=para_class, country=country)


class Database(_Resource[R]):
    """What is held, and what changed."""

    def coverage(self, *, league: Optional[str] = None, season: Optional[str] = None, event_id: Optional[str] = None,
                 discipline: Optional[str] = None, date_from: Optional[Day] = None,
                 date_to: Optional[Day] = None) -> R:
        """``GET /v1/coverage``: how many matches a league, season, event or range of dates holds, and how
        many have game scores and points. Plan: Free."""
        return self._get("/v1/coverage", league=league, season=season, event_id=event_id, discipline=discipline,
                         date_from=date_from, date_to=date_to)

    def changes(self, since: Optional[Union[str, datetime]] = None, *, type: Optional[str] = None,  # noqa: A002
                event_id: Optional[str] = None, league: Optional[str] = None, per_page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/changes``: what was added, finished, moved, corrected or removed since a time, oldest
        first. The last 24 hours when left out. Plan: Live or Archive."""
        return self._get("/v1/changes", since=since, type=type, event_id=event_id, league=league, per_page=per_page,
                         cursor=cursor)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used today, the limits and the dates it reads. Not counted as a
        call. Plan: Free."""
        return self._get("/v1/usage")
