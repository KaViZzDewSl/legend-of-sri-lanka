# Legend of Sri Lanka

A 3D fighting game with 36 fighters from Sri Lankan legend. It's free and runs in the browser on phones and PCs.

**[Play it](https://legendofsrilanka.pages.dev)** · [Trailer and more](https://legendofsrilanka.pages.dev/about/)

![Legend of Sri Lanka](docs/cover.jpg)

## What's in it

- 36 fighters, each with three supers and their own moves
- A story of 60 fights in 12 places, from Sigiriya to the Ella bridge
- Online rooms for up to four people, two against two
- TV mode: one phone runs the game and sends the picture to the TV, a second phone is a gamepad
- English menus, Sinhala voices and subtitles

## Run it yourself

You need Node 22 or newer.

```
npm install
npm run build
npm start
```

Then open http://localhost:5210. The terminal also prints an address for phones on the same Wi-Fi.

## Where things are

| Folder | What it does |
|---|---|
| `src/sim.js`, `src/phys.js` | The fight itself: hits, throws, falls |
| `src/rig.js`, `src/joints.js`, `src/anim.js` | Movement and joint limits |
| `src/cine.js`, `src/sig.js`, `src/fatal.js` | Supers and finishing scenes |
| `src/net.js`, `server/relay` | Online play |
| `src/cast.js`, `src/tv.js` | Phone to TV |
| `src/lite.js`, `src/swift.js` | Keeping weak phones fast |
| `tools/` | Python and Node scripts that made the bodies, textures, music and voices |
| `dist/` | Models, textures, sounds and art. The build writes the rest here |

Some scripts in `tools/` and `dev/` need source downloads that are too big for this repo, so they won't run from a fresh copy. The home screen music here is a different track from the one on the live site.

## How it was made

I'm Yuwan Kavindu, from Sri Lanka, and I'm not a game developer. I had the idea, chose the fighters, played it on my own phone and said what to change. Claude wrote the code in Claude Code. The first public version took three days in December 2026.

Code is MIT. Art, voices and models have their own terms in [CREDITS.md](CREDITS.md).
