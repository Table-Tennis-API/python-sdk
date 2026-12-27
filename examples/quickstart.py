"""Yesterday's table tennis results, event by event. Works on the free key.

Run: TABLE_TENNIS_API_KEY=... python examples/quickstart.py
"""

from tabletennisapi import Client

with Client() as tt:
    by_event = {}
    for m in tt.matches.yesterday().items(max=200):
        by_event.setdefault(m["event"]["name"], []).append(m)
    for name, matches in by_event.items():
        print(f"{name}: {len(matches)} matches")
        for m in matches[:10]:
            a, b = m["sides"]
            print(f"  {a['name'] or '?':>28} {m['score']['a']} - {m['score']['b']} {b['name'] or '?'}")
