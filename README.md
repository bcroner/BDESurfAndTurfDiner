# BDESurfAndTurfDiner

**Big Dinner Energy: Ultra-High-End Steakhouse & Surf-and-Turf Engineering at Home.**

This repository reverse-engineers the signature dishes of America's top steakhouse and seafood chains, the tier just below the world's best restaurants. It uses superior prime and Wagyu sourcing, precise thermal control, and house-made reductions at a fraction of restaurant markup.

**164 recipes. 18 restaurants. 458 of their menu items matched to a recipe here.** Start with the [House Menu](menus/HOUSE_MENU.md).

## Knockoff Menus

| Restaurant | Items matched | Source |
|---|---|---|
| [Fleming's Prime Steakhouse & Wine Bar](menus/flemings.md) | 48 | Restaurant site |
| [Ruth's Chris Steak House](menus/ruths_chris.md) | 36 | Restaurant site |
| [Morton's The Steakhouse](menus/mortons.md) | 43 | Restaurant site |
| [Mastro's Steakhouse / Mastro's Ocean Club](menus/mastros.md) | 46 | Restaurant site and listings |
| [The Capital Grille](menus/capital_grille.md) | 22 | Menu listings |
| [Del Frisco's Double Eagle Steakhouse](menus/del_friscos.md) | 28 | Restaurant site |
| [Eddie V's Prime Seafood](menus/eddie_vs.md) | 18 | Restaurant site and listings |
| [Ocean Prime](menus/ocean_prime.md) | 28 | Restaurant site |
| [Smith & Wollensky](menus/smith_and_wollensky.md) | 23 | Restaurant site |
| [The Palm](menus/the_palm.md) | 19 | Restaurant site |
| [STK Steakhouse](menus/stk.md) | 22 | Menu listings |
| [Perry's Steakhouse & Grille](menus/perrys.md) | 10 | Restaurant site and listings |
| [Lawry's The Prime Rib](menus/lawrys.md) | 11 | Menu listings |
| [Wolfgang's Steakhouse](menus/wolfgangs.md) | 25 | Restaurant site |
| [Truluck's Ocean's Finest Seafood & Crab](menus/trulucks.md) | 31 | Restaurant site |
| [Steak 48](menus/steak_48.md) | 25 | Restaurant site and listings |
| [Chart House](menus/chart_house.md) | 17 | Restaurant site |
| [Fogo de Chão](menus/fogo_de_chao.md) | 6 | Restaurant site and listings |

Every menu was checked on December 31, 2026. Each page names its sources and gives prices where found. Steak 48 has no prices because only older menus were available.

**These recipes are reconstructions.** They were worked out from menu descriptions and standard kitchen technique, not from any restaurant's own recipes, and they have not been test-cooked. Cook each one once before serving it to guests, and correct the card.

## Thermal & Hardware Standards
* **Primary Sear:** Sous-vide edge-to-edge precision (`129°F`–`133°F`) finished under a `1,500°F` overhead infrared broiler or heavy-gauge carbon steel pan with clarified tallow.
* **Sizzling Plate Protocol:** Preheated `500°F` cast-iron platters finished with foaming compound butter at the moment of plating. Use porcelain only if its maker rates it for that heat.
* **Cold Chain:** Crushed-ice service vessels maintained at `32°F`–`34°F` for raw bar towers.
* **Food Safety:** Read [docs/FOOD_SAFETY.md](docs/FOOD_SAFETY.md) before serving rare meat, raw seafood, cured pork, flambé, or dry ice.

## Repository Architecture
* `starters/`: raw bar, crab, calamari, bacon steak, meatballs, tartare, ravioli, and breads.
* `soups_and_salads/`: bisque, onion soup, chowder, wedge, Caesar, and spinning bowl salad.
* `butchery/`: USDA Prime, dry-aged, and A5 Wagyu cuts, from filet to porterhouse to prime rib.
* `mains/`: smoked pork chop, lamb, veal, chicken, short rib, pasta, and the burger.
* `seafood/`: sea bass four ways, lobster, crab, scallops, salmon, sole, and seafood towers.
* `sides/`: potatoes, corn, mac and cheese, creamed spinach, onion rings, and crab fried rice.
* `sauces_and_butters/`: béarnaise, au poivre, bordelaise, butter flight, steak sauces, and seasoning blends.
* `desserts/`: butter cake, molten chocolate cake, lemon layer cake, carrot cake, and pies.
* `cocktails/`: dry-ice martinis, Old Fashioneds, tableside Manhattan, and zero-proof drinks.
* `menus/`: one page per restaurant, plus the House Menu.
* `scripts/`: the tools below. They need only Python 3.9 or later.

## Tools

```bash
python3 scripts/steakhouse_calc.py --oz 22 --thickness 2.25 --doneness medium-rare
python3 scripts/menu_cli.py find lobster --without egg
python3 scripts/menu_cli.py scale warm_butter_cake 12
python3 scripts/menu_cli.py shop steakhouse_wedge:4 lobster_mashed_potatoes:4
python3 scripts/prep_timer.py "2027-02-14 19:00" sizzling_500f_filet_mignon creme_brulee
python3 scripts/dry_age_tracker.py add ribeye.csv --weight 18.4 --temp 36 --rh 80
python3 scripts/check_repo.py
python3 -m unittest discover tests
```

After editing a recipe, run `menu_cli.py house` and then `check_repo.py`.

## Independence

Restaurant and dish names belong to their owners and appear only to say which dish a recipe imitates. This project is not affiliated with or endorsed by any of them. If you sell this food, use the names on the House Menu, not theirs.

Licensed under the [GNU AGPL v3.0](LICENSE).
