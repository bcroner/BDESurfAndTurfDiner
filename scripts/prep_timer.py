#!/usr/bin/env python3
"""Work back from service time to a start time for each dish.

  prep_timer.py "2027-02-14 19:00" sizzling_500f_filet_mignon lobster_mashed_potatoes warm_butter_cake

Each start time assumes one cook on that dish alone, using the longest time on
its card, plus a buffer. Cooking several dishes yourself takes longer.
"""
import argparse
from datetime import datetime, timedelta

import recipes as r


def schedule(service, paths, buffer_min=15):
    rows = []
    for p in paths:
        text = p.read_text(encoding="utf-8")
        need = r.total_minutes(r.meta(text)["time"]) + buffer_min
        rows.append((service - timedelta(minutes=need), need, r.title(text), r.meta(text)["time"]))
    return sorted(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("service", type=datetime.fromisoformat, help='"YYYY-MM-DD HH:MM"')
    ap.add_argument("recipes", nargs="+")
    ap.add_argument("--buffer", type=int, default=15, help="spare minutes per dish (default 15)")
    a = ap.parse_args(argv)
    for start, _, name, time in schedule(a.service, [r.find(x) for x in a.recipes], a.buffer):
        print(f"{start:%a %b %d %H:%M}  start {name}  ({time})")
    print(f"{a.service:%a %b %d %H:%M}  SERVICE")


if __name__ == "__main__":
    main()
