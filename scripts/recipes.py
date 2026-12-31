#!/usr/bin/env python3
"""Shared recipe parser. The Markdown files are the source of truth."""
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FOLDERS = [
    "starters", "soups_and_salads", "butchery", "mains", "seafood",
    "sides", "sauces_and_butters", "desserts", "cocktails",
]

# Keyword rules for the FDA's nine major allergens, plus mollusks and coconut.
# "drop" phrases are removed first so "peanut butter" does not count as milk.
ALLERGENS = {
    "milk": (r"butter(?!fl)\w*|cream\w*|cheese|milk|cheddar|gruy[eè]re|parmigiano|parmesan|"
             r"romano|pecorino|gouda|gorgonzola|mozzarella|burrata|ricotta|fontina|brie\b|"
             r"manchego|half-and-half|cr[eè]me|b[eé]arnaise|hollandaise|brioche|boursin|ghee|provolone|dairy|caramel sauce",
             r"peanut butter|butter lettuce|coconut milk|cream of coconut|coconut cream|creamy peanut|"
             r"bread-and-butter"),
    "egg": (r"eggs?\b|yolks?|mayonnaise|\bmayo\b|aioli|b[eé]arnaise|hollandaise|brioche|challah|"
            r"eggroll|remoulade", r"$^"),
    "wheat": (r"flour|panko|bread|breadcrumbs?|croutons?|pasta|linguine|tagliatelle|cavatappi|"
              r"\bbuns?\b|baguette|crackers?|cookie|soy sauce|light soy|ponzu|wrappers?|focaccia|gnocchi|"
              r"\bbeer\b|brioche|challah|pie crust",
              r"rice flour|flourless|bread-and-butter"),
    "soy": (r"\bsoy\b|miso|ponzu|teriyaki|chili crisp", r"$^"),
    "fish": (r"anchov\w*|worcestershire|salmon|tuna|sea bass|\bbass\b|grouper|branzino|\bsole\b|snapper|"
             r"mahi|hamachi|caviar|\broe\b|\bfish\b", r"$^"),
    "shellfish": (r"shrimp|lobsters?|crabs?\b", r"$^"),
    "mollusks": (r"oysters?|clams?|scallops?|squid|calamari",
                 r"oyster mushrooms?|oyster crackers?|(beech or )?oyster mushrooms?"),
    "peanuts": (r"peanuts?", r"$^"),
    "tree nuts": (r"pecans?|walnuts?|almonds?|cashews?|pistachios?|macadamia", r"$^"),
    "sesame": (r"sesame", r"$^"),
    "coconut": (r"coconut", r"$^"),
}
RE_LINK = re.compile(r"\]\(\.\./([\w/]+)\.md\)")
RE_ING = re.compile(r"^\* \*\*(.+?)\*\* (.+)$")
RE_META = re.compile(r"^\*(?:Serves|Makes) (\d+)[^·]*· (.+?) · Allergens: (.+)\*$", re.M)


def paths():
    return [p for f in FOLDERS for p in sorted((ROOT / f).glob("*.md"))]


def rel(path):
    return path.relative_to(ROOT).with_suffix("").as_posix()


def title(text):
    return text.splitlines()[0].lstrip("# ").strip()


def body(text):
    """Recipe text without the title, benchmark, and metadata lines."""
    return "\n".join(line for line in text.splitlines()
                     if not re.match(r"^(# |\*Benchmark|\*(Serves|Makes) )", line))


def allergens(text, _seen=frozenset()):
    """Allergens named in a recipe, plus those of every recipe it links to."""
    found = set()
    plain = body(text).lower()
    own = RE_LINK.sub("]", plain)
    for name, (pattern, drop) in ALLERGENS.items():
        if re.search(rf"\b(?:{pattern})", re.sub(drop, " ", own)):
            found.add(name)
    for link in RE_LINK.findall(body(text)):
        target = ROOT / f"{link}.md"
        if link not in _seen and target.exists():
            found |= set(allergens(target.read_text(encoding="utf-8"), _seen | {link}))
    return [a for a in ALLERGENS if a in found]


def meta(text):
    m = RE_META.search(text)
    if not m:
        return None
    return {"serves": int(m[1]), "time": m[2], "allergens": m[3]}


def ingredients(text):
    """[(quantity text, item)] from the bullet list."""
    out = []
    for line in text.splitlines():
        m = RE_ING.match(line)
        if m and not m[1].endswith(":"):
            out.append((m[1], m[2]))
    return out


def parse_qty(qty):
    """'1 1/2 cups' -> (Fraction(3, 2), 'cups'); (None, qty) if not numeric."""
    m = re.match(r"^(\d+ \d+/\d+|\d+/\d+|\d+(?:\.\d+)?)x?(?=\s|$)\s*(.*)$", qty)
    if not m:
        return None, qty
    return sum(Fraction(part) for part in m[1].split()), m[2]


def show_qty(value):
    """Kitchen-friendly fraction, rounded to the nearest eighth or third."""
    if value >= 20:
        return str(round(value))
    best = min((Fraction(round(value * d), d) for d in (1, 2, 3, 4, 8)),
               key=lambda f: (abs(f - value), f.denominator))
    if best == 0:
        return f"{float(value):.2g}"
    whole, part = divmod(best, 1)
    return " ".join(str(x) for x in (whole, part) if x)


def minutes(chunk):
    """Longest duration in '3 hr 30 min' style text, in minutes."""
    hours = re.search(r"([\d.]+)(?:–([\d.]+))? hr", chunk)
    mins = re.search(r"([\d.]+) min", chunk)
    days = re.search(r"([\d.]+)(?:–([\d.]+))? day", chunk)
    total = 0.0
    if hours:
        total += 60 * float(hours[2] or hours[1])
    if mins:
        total += float(mins[1])
    if days:
        total += 1440 * float(days[2] or days[1])
    if not total and "overnight" in chunk:
        total = 720
    if not total and "chill" in chunk or not total and "freeze" in chunk:
        total = 60
    return int(total)


def total_minutes(time_text):
    return sum(minutes(part) for part in time_text.split(" + "))


def find(query):
    """Resolve a recipe by path, file stem, or unique words in its title."""
    allp = paths()
    q = query.lower().removesuffix(".md")
    exact = [p for p in allp if q in (rel(p).lower(), p.stem.lower())]
    if exact:
        return exact[0]
    words = q.split()
    hits = [p for p in allp
            if all(w in f"{rel(p)} {title(p.read_text(encoding='utf-8'))}".lower() for w in words)]
    if len(hits) == 1:
        return hits[0]
    if not hits:
        raise SystemExit(f"No recipe matches '{query}'.")
    raise SystemExit(f"'{query}' matches {len(hits)} recipes:\n  " + "\n  ".join(rel(p) for p in hits))
