#!/usr/bin/env python3
"""Dry-age weight-loss tracker. Keeps a CSV log per roast.

  dry_age_tracker.py add ribeye.csv --weight 18.4 --temp 36 --rh 80 [--date 2027-01-05]
  dry_age_tracker.py report ribeye.csv [--trim 15] [--price 19.50]
"""
import argparse
import csv
from datetime import date
from pathlib import Path

FIELDS = ["date", "weight_lb", "temp_f", "rh_pct"]
TEMP_OK = (33.0, 38.0)
RH_OK = (75.0, 85.0)


def load(path):
    if not Path(path).exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        rows = [(date.fromisoformat(x["date"]), float(x["weight_lb"]), float(x["temp_f"]), float(x["rh_pct"]))
                for x in csv.DictReader(f)]
    return sorted(rows)


def summarize(rows, trim_pct=15.0, price_lb=None):
    if not rows:
        raise SystemExit("No entries yet.")
    first, last = rows[0], rows[-1]
    days = (last[0] - first[0]).days
    loss = 100 * (1 - last[1] / first[1])
    usable = last[1] * (1 - trim_pct / 100)
    out = [f"Day {days}: {last[1]:.2f} lb, {loss:.1f}% lost since {first[0]}",
           f"Usable after {trim_pct:g}% trim: {usable:.2f} lb ({100 * usable / first[1]:.0f}% of the start)"]
    if price_lb:
        out.append(f"True cost: ${price_lb * first[1] / usable:.2f} per usable lb")
    for day, _, temp, rh in rows:
        if not TEMP_OK[0] <= temp <= TEMP_OK[1]:
            out.append(f"WARNING {day}: {temp:g}°F is outside {TEMP_OK[0]:g}–{TEMP_OK[1]:g}°F")
        if not RH_OK[0] <= rh <= RH_OK[1]:
            out.append(f"WARNING {day}: {rh:g}% humidity is outside {RH_OK[0]:g}–{RH_OK[1]:g}%")
    if any(row[2] > 40 for row in rows):
        out.append("STOP: the chamber went above 40°F. If you cannot show it was brief, discard the roast.")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("log")
    s.add_argument("--weight", type=float, required=True, help="pounds")
    s.add_argument("--temp", type=float, required=True, help="chamber °F")
    s.add_argument("--rh", type=float, required=True, help="relative humidity, percent")
    s.add_argument("--date", type=date.fromisoformat, default=None)
    s = sub.add_parser("report")
    s.add_argument("log")
    s.add_argument("--trim", type=float, default=15.0, help="percent trimmed away (default 15)")
    s.add_argument("--price", type=float, help="price paid per lb")
    a = ap.parse_args(argv)
    if a.cmd == "add":
        if a.weight <= 0:
            ap.error("weight must be above zero")
        new = not Path(a.log).exists()
        with open(a.log, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(FIELDS)
            w.writerow([a.date or date.today(), a.weight, a.temp, a.rh])
        print(summarize(load(a.log)))
    else:
        if not 0 <= a.trim < 100:
            ap.error("trim must be from 0 to under 100")
        print(summarize(load(a.log), a.trim, a.price))


if __name__ == "__main__":
    main()
