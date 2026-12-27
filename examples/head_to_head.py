"""Two players' record against each other. Needs the Live or Archive plan.

Run: TABLE_TENNIS_API_KEY=... python examples/head_to_head.py "Wang Yidi" "Sun Yingsha"
"""

import sys

from tabletennisapi import Client, UpgradeRequiredError


def find(tt: Client, name: str) -> dict:
    return next(iter(tt.players.list(name)), None) or sys.exit(f"No player found for {name}")


names = sys.argv[1:3] if len(sys.argv) > 2 else ["Wang Yidi", "Sun Yingsha"]
with Client() as tt:
    a, b = (find(tt, n) for n in names)
    try:
        meetings = tt.players.head_to_head(a["id"], b["id"])
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    s = meetings.meta["summary"]
    print(f"{a['name']} {s['wins_a']} - {s['wins_b']} {b['name']}, games {s['games_a']} - {s['games_b']}\n")
    for m in meetings.items(max=20):
        games = " ".join(f"{g['a']}-{g['b']}" for g in m["games"] or [])
        print(f"{m['date']}  {m['sides'][0]['name']} {m['score']['a']} - {m['score']['b']} {m['sides'][1]['name']}  {games}  {m['event']['name']}")
