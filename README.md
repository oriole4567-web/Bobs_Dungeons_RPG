# No stairs up

A single-player dungeon crawler for phone or desktop, in one HTML file. Pick a fighter, ranger or wizard and go down through random maze floors hidden under cloud. Stairways only lead down.

## Play

Open `index.html` in a browser, or serve the folder (`python3 -m http.server`) and open it. The `portraits` folder must sit next to it for the monster pictures between floors.

Controls: tap a square to walk there, or use the arrow pad. On a keyboard: arrows or WASD to move, space to guard, F for your class attack, Q for magic, H to drink a healing potion, 1–9 to use magic directly, E to explore, M for the map, + and − (or the mouse wheel) to zoom, R for the rules, N for your numbers, L for the game log.

## How it works

- **Maps:** 25×25 to 99×99 squares in eight shapes, revealed as you explore. Each floor has one or more stairways down, never up.
- **Fighting:** walk into a monster. Roll a d20 plus your hit bonus against its armour; 20 is a critical, 1 always misses. Each class has a special attack that recharges.
- **Movement:** one square a turn. Each + on armour adds a 6% chance of a free extra square, for monsters too.
- **Growing:** experience gives levels and a boon each time. Chests hold weapons, armour, coins, potions and spell scrolls. Gear "of renewal" heals you with every move. A peddler between floors sells upgrades, potions, spellbooks and lives.
- **Magic:** eight spells (Mend, Far sight, Blink, Frost ring, Chain lightning, Stoneskin, Drain life, Meteor) and seven potions that unlock as you go deeper. Six rare potions (Phoenix draught, Titan’s brew, Shadow tonic, Seer’s eye, Dragon’s blood, Stilled hour) are found only in chests.
- **Animation:** sword swings, spell effects (lightning, meteors, frost rings and more) and monsters lunging when they attack. Torchlight and wall torches light the dungeon.
- **Lives:** start with 3, hold up to 5. Three soul shards from crowned champions make a life, and the lord on every fifth floor gives one.
- **Game log:** every run is recorded floor by floor with suggestions. Inside Claude the log is also saved where Claude can read it; elsewhere it stays in your browser, and the Copy log button exports it.

## Files

- `index.html` – the whole game: code, styles and pixel sprites.
- `portraits/` – monster pictures shown between floors.
- `tools/portraits/` – Blender scripts that model and render the portraits (`pip install bpy scikit-image`, then `python3 tools/portraits/make.py f goblin`).
- `tests/playtest.py` – an automated player used to tune difficulty.
