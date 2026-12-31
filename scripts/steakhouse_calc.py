#!/usr/bin/env python3
import sys

DONENESS = {
    "rare": (125, "120°F pull -> 125°F rest"),
    "medium-rare": (131, "126°F pull -> 131°F rest (Recommended)"),
    "medium": (138, "133°F pull -> 138°F rest"),
    "medium-well": (145, "140°F pull -> 145°F rest"),
}

def main():
    print("=== BDESurfAndTurfDiner Thermal & Cost Calculator ===")
    cut_oz = float(input("Steak weight (oz) [default 16]: ") or 16)
    thickness_in = float(input("Thickness (inches) [default 2.0]: ") or 2.0)
    doneness = (input("Doneness (rare/medium-rare/medium) [default medium-rare]: ") or "medium-rare").lower()

    temp_f, note = DONENESS.get(doneness, DONENESS["medium-rare"])
    sv_mins = int(thickness_in * 65)
    steakhouse_est = round((cut_oz / 16.0) * 88.0, 2)
    home_prime_est = round((cut_oz / 16.0) * 26.0, 2)

    print(f"\n[Target Core Temp]: {temp_f}°F ({note})")
    print(f"[Sous-Vide Bath]:   {temp_f - 1.5}°F for ~{sv_mins} mins before 60s/side 550°F sear")
    print(f"[Steakhouse Price]: ~${steakhouse_est:.2f} (before tax/tip)")
    print(f"[Home Prime Cost]:  ~${home_prime_est:.2f} (Savings: ${steakhouse_est - home_prime_est:.2f})")

if __name__ == "__main__":
    main()
