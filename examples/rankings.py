"""The top of the world ranking. Works on the free key.

Run: TABLE_TENNIS_API_KEY=... python examples/rankings.py WS
"""

import sys

from tabletennisapi import Client

discipline = sys.argv[1] if len(sys.argv) > 1 else "WS"
with Client() as tt:
    table = tt.rankings.list(discipline)
    print(f"{table.meta['discipline']}, week {table.meta['week']}\n")
    for r in table[:20]:
        moved = f"{r['movement']:+d}" if r["movement"] else ""
        print(f"{r['rank']:>3} {moved:>4}  {r['player']['name']:<28} {r['player']['country'] or '':<4} {r['points']}")
