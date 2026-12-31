#!/usr/bin/env python3
"""Browse, scale, and shop for the diner's recipes.

  menu_cli.py list [folder]
  menu_cli.py find lobster --without milk
  menu_cli.py scale warm_butter_cake 12
  menu_cli.py shop steakhouse_wedge:4 sizzling_500f_filet_mignon:4
  menu_cli.py house            rebuild menus/HOUSE_MENU.md
"""
import argparse
from collections import defaultdict
from fractions import Fraction

import recipes as r

HEADINGS = {
    "starters": "Starters and Raw Bar", "soups_and_salads": "Soups and Salads",
    "butchery": "Steaks", "mains": "Chops, Birds, Pasta, and Burgers", "seafood": "Seafood",
    "sides": "Sides", "sauces_and_butters": "Butters and Sauces",
    "desserts": "Desserts", "cocktails": "Cocktails",
}


def scaled(path, guests):
    text = path.read_text(encoding="utf-8")
    info = r.meta(text)
    factor = Fraction(guests, info["serves"]) if guests else Fraction(1)
    rows = []
    for qty, item in r.ingredients(text):
        value, unit = r.parse_qty(qty)
        rows.append((None if value is None else value * factor, unit, item))
    return text, info, rows


def line(value, unit, item):
    amount = unit if value is None else f"{r.show_qty(value)} {unit}".strip()
    return f"{amount:>12}  {r.RE_LINK.sub(']', item).replace('[', '').replace(']', '')}"


def house_menu():
    out = ["# House Menu", "",
           "Every dish this kitchen can put out, under its own name. Built by "
           "`python3 scripts/menu_cli.py house`; do not edit by hand.", "",
           "Steaks, burgers, eggs, and seafood may be served raw or undercooked. "
           "See [food safety](../docs/FOOD_SAFETY.md).", ""]
    for folder in r.FOLDERS:
        out += [f"## {HEADINGS[folder]}", "", "| Dish | Serves | Time | Allergens |", "|---|---|---|---|"]
        for p in r.paths():
            if p.parent.name != folder:
                continue
            text = p.read_text(encoding="utf-8")
            m = r.meta(text)
            out.append(f"| [{r.title(text)}](../{r.rel(p)}.md) | {m['serves']} | {m['time']} | {m['allergens']} |")
        out.append("")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list")
    s.add_argument("folder", nargs="?", choices=r.FOLDERS)
    s = sub.add_parser("find")
    s.add_argument("words", nargs="*")
    s.add_argument("--without", action="append", default=[], choices=list(r.ALLERGENS), metavar="ALLERGEN")
    s = sub.add_parser("scale")
    s.add_argument("recipe")
    s.add_argument("guests", type=int)
    s = sub.add_parser("shop")
    s.add_argument("items", nargs="+", metavar="recipe[:guests]")
    sub.add_parser("house")
    a = ap.parse_args(argv)

    if a.cmd in ("list", "find"):
        for p in r.paths():
            text = p.read_text(encoding="utf-8")
            if a.cmd == "list" and a.folder and p.parent.name != a.folder:
                continue
            if a.cmd == "find":
                if not all(w.lower() in f"{r.rel(p)} {text}".lower() for w in a.words):
                    continue
                if set(a.without) & set(r.allergens(text)):
                    continue
            print(f"{r.rel(p):58} {r.title(text)}")
    elif a.cmd == "scale":
        if a.guests < 1:
            ap.error("guests must be at least 1")
        text, info, rows = scaled(r.find(a.recipe), a.guests)
        print(f"{r.title(text)}: {info['serves']} -> {a.guests} servings")
        for row in rows:
            print(line(*row))
        print("Cook times and pan sizes do not scale in step. Cook to temperature.")
    elif a.cmd == "shop":
        need, loose = defaultdict(Fraction), []
        for spec in a.items:
            name, _, guests = spec.partition(":")
            if guests and (not guests.isdigit() or guests == "0"):
                ap.error(f"bad guest count in '{spec}'")
            for value, unit, item in scaled(r.find(name), int(guests or 0))[2]:
                if value is None:
                    loose.append((None, unit, item))
                else:
                    need[(item, unit)] += value
        for (item, unit), value in sorted(need.items(), key=lambda kv: kv[0][0].lower()):
            print(line(value, unit, item))
        for row in loose:
            print(line(*row))
    else:
        target = r.ROOT / "menus" / "HOUSE_MENU.md"
        target.write_text(house_menu(), encoding="utf-8")
        print(f"Wrote {target.relative_to(r.ROOT)}")


if __name__ == "__main__":
    main()
