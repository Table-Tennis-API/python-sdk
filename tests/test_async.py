from __future__ import annotations

import pytest

from tabletennisapi import QuotaExceededError


@pytest.mark.asyncio
async def test_pages_and_filters(att, q):
    q.page([1], next_cursor="c_2")
    q.page([2], next_cursor=None)
    page = await att.matches.list(league="setka-cup")
    assert [m async for m in page.items()] == [1, 2]
    assert q.query() == {"league": "setka-cup", "cursor": "c_2"}


@pytest.mark.asyncio
async def test_items_stop_at_max_without_fetching_more(att, q):
    q.page([1, 2, 3], next_cursor="c_2")
    page = await att.matches.yesterday()
    assert [m async for m in page.items(max=2)] == [1, 2] and len(q.requests) == 1
    assert page.has_more


@pytest.mark.asyncio
async def test_waits_out_the_minute_but_not_the_quota(att, q, slept):
    q.error(429, "rate_limited", {"retry-after": "2"})
    q.page({"name": "Wang Yidi"})
    assert (await att.players.get("pl_9gf3pw6t"))["name"] == "Wang Yidi"
    q.error(429, "quota_exceeded", {"retry-after": "2"})
    with pytest.raises(QuotaExceededError):
        await att.players.get("pl_9gf3pw6t")
    assert slept == [2.0]
