#!/usr/bin/env python3
"""Check every recipe and menu for missing parts, broken links, and safety lines."""
import re
import sys

import menu_cli
import recipes as r


def problems():
    out = []
    texts = {r.rel(p): p.read_text(encoding="utf-8") for p in r.paths()}
    for name, text in texts.items():
        m = r.meta(text)
        if not m:
            out.append(f"{name}: no 'Serves / time / Allergens' line")
            continue
        want = ", ".join(r.allergens(text)) or "none listed"
        if m["allergens"] != want:
            out.append(f"{name}: allergens say '{m['allergens']}', ingredients say '{want}'")
        if not r.total_minutes(m["time"]):
            out.append(f"{name}: cannot read time '{m['time']}'")
        if "*Benchmark:" not in text:
            out.append(f"{name}: no benchmark line")
        items = " ".join(re.sub(r"\(?\[.*?\)+", "", i) for _, i in r.ingredients(text)).lower()
        if re.search(r"chicken (breast|cutlet)|\d lb chicken", items) and "165°F" not in text:
            out.append(f"{name}: poultry without 165°F")
        if re.search(r"ground (beef|pork|wagyu|veal)", items) and "160°F" not in text:
            out.append(f"{name}: ground meat without 160°F")
    for folder in r.FOLDERS + ["menus", "docs", "."]:
        for p in sorted((r.ROOT / folder).glob("*.md")):
            for link in re.findall(r"\]\((?!https?:|#)([^)#]+)", p.read_text(encoding="utf-8")):
                if not (p.parent / link).exists():
                    out.append(f"{p.relative_to(r.ROOT)}: broken link {link}")
    house = r.ROOT / "menus" / "HOUSE_MENU.md"
    if not house.exists() or house.read_text(encoding="utf-8") != menu_cli.house_menu():
        out.append("menus/HOUSE_MENU.md is out of date: run menu_cli.py house")
    return out, len(texts)


if __name__ == "__main__":
    found, count = problems()
    print("\n".join(found) if found else f"OK: {count} recipes checked, no problems")
    sys.exit(bool(found))
