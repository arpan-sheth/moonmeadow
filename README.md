# Moonmeadow

A peaceful, cozy RPG that runs in the browser. No battles and no game over.

- Start as a blank grey sprout and make a character: skin tones, vitiligo, freckles, 17 hairstyles and hijabs, eyes, noses, expressions, five body shapes, and a wheelchair
- Dress up with 75 pieces of clothing you can recolor, and set your hair length
- Do favors for Miso the cat and your neighbors: one story favor each day (60 in all), and you can say "maybe another day." Ask a neighbor if they need help for a little favor, up to two a day. Find lost things, make deliveries, cook, grow, fish and gather
- Hatch the mysterious egg
- Walk into Marigold's shop. Try clothes on in the trial room before you buy, and sell flowers, fish, food, clothes and furniture you don't need at the counter. Her stock goes around in a circle: Bunch one, Bunch two, Bunch three, Bunch four, then Bunch one again. Clothes change every Monday, furniture and the basket change every day
- Mind the rain: stay out too long and you catch a cold. An umbrella and a raincoat together keep you dry (U opens the umbrella)
- Pick what you say to neighbors: sweet, silly or grumpy. They remember, and it changes how they talk to you
- Open the phone to play Petal Catch, Cat Hop, Cake Stack and Match Up, to rename any character, and to call the bus
- Ride the bus between Home, Windmill Hill, Lily Pond, Picnic Glade, Sunny Shore, Maple Hollow and Cloudtop
- Walk with the joystick, the arrow keys or a tap
- Play with no internet after opening the website once
- Grow a garden, fish, pick flowers, and decorate your house. Tap a piece in Decorate and press Turn (or R) to turn it
- Find the secret door in the woods and visit Sunny Shore, Maple Hollow and Cloudtop, each with a new neighbor
- Cook 23 treats at home and share them with the neighbors
- Design your own clothes with patterns, or draw your own pixel by pixel
- Hunt for nine hidden secrets, including a warm egg that hatches into your own pet
- Crawl into a realistic blanket fort where your pet is asleep, and peek at what it's dreaming about
- Play with other people, with name tags, chat bubbles and mute

## Run it

It's a static page with no build step:

    python3 -m http.server 8000

Then open http://localhost:8000. Opening `index.html` straight from disk may not load the art.

Progress is saved in the browser.

## Playing together

Say yes to chat when the game starts and you join everyone else who is playing. For just your friends, open Chat, press Private rooms, make one, and send them the code. Anyone in a private room can rename it for everyone there, and the game remembers your last six rooms.

On the plain website, players' browsers connect straight to each other (WebRTC, using [Trystero](https://github.com/dmotz/trystero)), so there is no server or account to set up. Some school and work networks block this, and because players connect directly, their IP addresses are visible to each other. The shared chat is not moderated beyond a word filter and mute.

The claude.ai version uses claude.ai's own multiplayer instead, and can also save across devices.

## Files

- `index.html`: the whole game
- `art6/`: the character art, packed into sheets
- `fort/`: the blanket fort pictures, rendered with Blender from the scripts in `tools/fort/`
- `sw.js`, `manifest.webmanifest`: save the game on the device for offline play. If you add a new art file, add its name to `FILES` in `sw.js`
- `vendor/`: Trystero 0.27.0, bundled (MIT license)
- `tools/art/`: the Python scripts that draw the sheets. `hair.py` draws the hairstyles, `closet.py` the newer clothes and shoes, and `pose.py` (run it after `closet.py`) makes the arms-down pose. Run `python3 build_art.py` from that folder (needs `skia-python`, `numpy`, `pillow`). It also writes `meta_flat.json`, which is the `META` table in `index.html`.
