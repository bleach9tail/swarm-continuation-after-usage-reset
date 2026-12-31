# Sunny Family Islands

A 3D cartoon family life game for children. Build houses, go to school, look after a farm, fly to Hawaii, cook with a friend and change clothes a lot. It is made for a Windows PC on a big TV with a PS5 controller, and it also runs in a browser.

This is a draft that is still being worked on.

## What is in here

| Folder | What it is |
| --- | --- |
| `island-game` | The game itself: plain JavaScript and WebGL (three.js r147), pictures, voices and music. |
| `steam-parts` | Turns the game into a Windows program: window, saving to files, controller, TV settings. |
| `tests` | Scripts that play the game by themselves and report what broke. |
| `makers` | Scripts that made the bodies, hair, voices and music. `sounds/gen.cjs` makes the little sounds (coins, doors, steps) with [jsfxr](https://github.com/chr15m/jsfxr), which is public domain. `blend/cars.py` makes the toy cars and `blend/plants.py` the crowns of trees and bushes; both add to `furni.json`. The raw material they read is not in here. `bodies/toy.py` turns the bodies into the soft toy bodies and `bodies/toyclothes.py` cuts all clothes again to fit; both read `folk.json` and `wear.json` as they were in commit 851e608. `blend/furni.py` (furniture) and `blend/hair.py` (every hairstyle, lock by lock) model with Blender's Python package. |
| `ipad-app-parts` | The earlier iPad version. It is no longer worked on; the Windows version uses its icon. |

## Play it in a browser

```
cd island-game
python3 -m http.server 8000
```

Then open http://localhost:8000. It needs the internet once, for three.js and the letters.

## Make the Windows version

You need Node.js and Python 3 with Pillow.

```
cd steam-parts/deps
npm install
cd ..
python3 build.py win32
```

The finished game is in `steam-parts/build`. `START HERE.txt` in that folder explains how to play it on a TV.

## Run the tests

They need Playwright with Chromium, and `npm install` in `steam-parts/deps`.

```
sh tests/all.sh              # everything
node tests/play.js house     # one part
```

Pictures and results go to `tests/out`.

## Good to know when changing things

- All scripts in `island-game` share one global scope and load in the order given in `index.html`. Files that add to `MORE` load before `game.js`.
- Saved families from older versions must keep opening: `tests/bt/olds.js` checks that.
- Every button has to work with the controller, and words must be readable from a couch.
- Everything stays kind and suitable for small children.

## Credits

See `steam-parts/CREDITS.txt`.

## Movements

The walks, runs, dances and other moves in `island-game/moves.json` come from [Mesh2Motion](https://github.com/Mesh2Motion/mesh2motion-app). Its animations are CC0 (free for any use). `makers/moves/unpack.cjs` and `makers/moves/clips.py` turn them into the game's own small file. `tests/strip.js` draws eight moments of any movement side by side.
