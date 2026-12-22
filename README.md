# Moonmeadow

A peaceful, cozy RPG that runs in the browser. No battles and no game over.

- Make a character: skin tones, vitiligo, freckles, 17 hairstyles and hijabs, eyes, noses, expressions, five body shapes, and a wheelchair
- Dress up with 37 pieces of clothing you can recolor
- Do favors for Miso the cat, Bramble the bear and Pim the frog
- Grow a garden, fish, pick flowers, and decorate your house
- Play with other people, with name tags, chat bubbles and mute

## Run it

It's a static page with no build step:

    python3 -m http.server 8000

Then open http://localhost:8000. Opening `index.html` straight from disk may not load the art.

Progress is saved in the browser. Multiplayer and saving across devices use claude.ai's artifact features, so they only work on the claude.ai version. Everywhere else the game runs as single player.

## Files

- `index.html`: the whole game
- `art/`: the character art, packed into sheets
- `tools/art/`: the Python scripts that draw the sheets. Run `python3 build_art.py` from that folder (needs `skia-python`, `numpy`, `pillow`). It also writes `meta_flat.json`, which is the `META` table in `index.html`.
