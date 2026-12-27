"""The table of a club league. Needs the Live or Archive plan.

Run: TABLE_TENNIS_API_KEY=... python examples/league_table.py t-league-men
"""

import sys

from tabletennisapi import Client, UpgradeRequiredError

league = sys.argv[1] if len(sys.argv) > 1 else "t-league-men"
with Client() as tt:
    seasons = tt.events.list(league=league)
    if not len(seasons):
        sys.exit(f"No season found for {league}")
    try:
        table = tt.events.standings(seasons[0]["id"])
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    print(f"{seasons[0]['name']}\n\n      {'':<30} P   W   D   L  Pts")
    for r in table:
        print(f"{r['rank']:>4}  {r['team']['name']:<28} {r['ties_played']:>3} {r['won']:>3} {r['drawn']:>3} {r['lost']:>3} {r['league_points']:>4}")
