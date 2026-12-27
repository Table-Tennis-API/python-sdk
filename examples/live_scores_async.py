"""Matches in play, printed as their score changes. Needs the Live plan.

Run: TABLE_TENNIS_API_KEY=... python examples/live_scores_async.py
"""

import asyncio

from tabletennisapi import AsyncClient


async def main() -> None:
    seen = {}
    async with AsyncClient() as tt:
        while True:
            for m in await tt.matches.live():
                now = m["current_game"] or {}
                line = f"{m['sides'][0]['name']} {m['score']['a']} - {m['score']['b']} {m['sides'][1]['name']}  {now.get('a', '')}-{now.get('b', '')}"
                if seen.get(m["id"]) != line:
                    seen[m["id"]] = line
                    print(line)
            await asyncio.sleep(10)          # the scores are read about every 10 seconds


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
