#!/usr/bin/env python3
"""Steak thermal and cost calculator.

Run with no arguments for prompts, or pass flags:
  steakhouse_calc.py --oz 22 --thickness 2.25 --doneness medium-rare
"""
import argparse
import math

# final temperature after rest, pull temperature, in °F
DONENESS = {
    "rare": (125, 120),
    "medium-rare": (131, 126),
    "medium": (138, 133),
    "medium-well": (145, 140),
}
ALPHA = 1.4e-7          # thermal diffusivity of lean beef, m²/s
FRIDGE_F = 38.0
SAFE_HOLD_F = 130.0     # below this, keep total bath time under 4 hours


def bath_minutes(thickness_in, bath_f, start_f=FRIDGE_F, within_f=3.0):
    """Minutes for the core of a slab to come within `within_f` of the bath.

    First term of the infinite-slab conduction series. Time grows with the
    square of thickness, so a steak twice as thick takes four times as long.
    """
    if thickness_in <= 0 or bath_f - start_f <= within_f:
        raise ValueError("thickness and bath temperature must be positive and above the start temperature")
    half = thickness_in * 0.0254 / 2
    theta = within_f / (bath_f - start_f)
    fourier = math.log((4 / math.pi) / theta) / (math.pi ** 2 / 4)
    return fourier * half ** 2 / ALPHA / 60


def report(oz, thickness, doneness, menu_price, raw_lb):
    final, pull = DONENESS[doneness]
    bath = final - 1.5
    mins = 5 * math.ceil(bath_minutes(thickness, bath) / 5)
    home = oz / 16 * raw_lb
    menu = oz / 16 * menu_price
    lines = [
        f"[Target Core Temp]: {final}°F ({pull}°F pull -> {final}°F rest)",
        f"[Sous-Vide Bath]:   {bath}°F for about {mins} min, then a 60 s/side sear at 550°F",
        f"[Steakhouse Price]: ~${menu:.2f} (before tax and tip)",
        f"[Home Prime Cost]:  ~${home:.2f} (difference: ${menu - home:.2f})",
    ]
    if bath < SAFE_HOLD_F:
        lines.append("[Safety]: this bath is under 130°F. Keep total time in it under 4 hours.")
        if mins > 240:
            lines.append("[Safety]: this steak is too thick for that limit. Reverse-sear it instead.")
    if final < 145:
        lines.append("[Safety]: USDA's minimum for whole steaks is 145°F plus a 3-minute rest.")
    return "\n".join(lines)


def ask(prompt, default, cast):
    try:
        return cast(input(f"{prompt} [default {default}]: ").strip() or default)
    except EOFError:
        return default


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--oz", type=float)
    ap.add_argument("--thickness", type=float, help="inches")
    ap.add_argument("--doneness", choices=DONENESS)
    ap.add_argument("--menu-price", type=float, default=88.0, help="restaurant price per 16 oz (default 88)")
    ap.add_argument("--raw-price", type=float, default=26.0, help="your butcher's price per lb (default 26)")
    a = ap.parse_args(argv)
    print("=== BDESurfAndTurfDiner Thermal & Cost Calculator ===")
    if a.oz is None and a.thickness is None and a.doneness is None:
        try:
            a.oz = ask("Steak weight (oz)", 16.0, float)
            a.thickness = ask("Thickness (inches)", 2.0, float)
        except ValueError:
            ap.error("weight and thickness must be numbers")
        a.doneness = ask("Doneness (rare/medium-rare/medium/medium-well)", "medium-rare", str).lower()
        if a.doneness not in DONENESS:
            ap.error(f"doneness must be one of: {', '.join(DONENESS)}")
        print()
    oz = 16.0 if a.oz is None else a.oz
    thickness = 2.0 if a.thickness is None else a.thickness
    if oz <= 0 or thickness <= 0:
        ap.error("weight and thickness must be above zero")
    print(report(oz, thickness, a.doneness or "medium-rare", a.menu_price, a.raw_price))


if __name__ == "__main__":
    main()
