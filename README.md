# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun competition](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/imusic-487/deny-everything-golden-sofa/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/imusic-487/deny-everything-golden-sofa/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon drawn entirely in pure Python 3 standard library:
a golden retriever sits proudly in the middle of a sofa cushion that has
exploded, white stuffing everywhere — on the sofa, on the floor, still
airborne, and perched on his head like a wig. Half-lidded side-glance,
one eyebrow raised, paws placed neatly like a dog at a press conference,
he insists: "I have no idea what happened."

`main.py` implements its own raster canvas (ellipses, polygons, thick
strokes, a tiny stroke font for the speech bubble) and its own PNG
encoder (`zlib`/`struct`). No third-party dependencies, fully
deterministic. It writes a single 1024x1024 `entry.png` to
`$MAKEFUN_OUTPUT_DIR` (default `/output`).

Run it:

```sh
python3 main.py
```
