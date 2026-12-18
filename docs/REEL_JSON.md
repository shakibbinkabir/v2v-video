# reel.json

One file per video, at `work/<video>/reel.json`. It holds every editing decision. `docs/example-reel.json` uses every setting.

All times are in seconds. `in`, `out`, `from` and `clean_until` are times **in the interview**. `at` is counted **from the start of its segment**.

```jsonc
{
  "place": "সাতক্ষীরা",                              // small text beside the series name; default in brand/brand.json
  "hook": { "lines": ["...", "..."], "until": 2.9 },  // opening title, on screen from the first frame
  "name": { "title": "her name", "sub": "what she does, where", "from": ["segment id", 0.1], "to": ["segment id", 1.3] },
  "segments": [ ... ],                                // in the order they play
  "post": "text for the post",
  "hashtags": "#...",                                 // optional; default in brand/brand.json
  "sfx": [{ "sound": "paper-flip", "at": ["segment id", 0], "db": -15 }]   // optional; leave out for the automatic ones, [] for none
}
```

## A segment
```jsonc
{
  "id": "start",                // short and unique
  "in": 12.40, "out": 15.10,    // the voice; cut in a pause (python v2v.py pauses)
  "picture": [
    { "from": 262.8, "crop": [600, 478, 248, 0], "for": 1.75, "clean_until": 265.1 },   // other footage under her voice
    { "from": null, "crop": [518, 412, 330, 62] }                                       // null = her own picture, in sync
  ],
  "captions": [{ "at": 0, "bn": "প্রথম লাইন|*জোর দেওয়া* শব্দ", "en": "English line" }],
  "graphic": { "type": "..." }, // optional
  "shade": true                 // optional: darken the left side
}
```
- **crop** is `[width, height, x, y]` in the interview's own pixels. The window is 1080x860, so width = 1.256 x height.
- **for**: how many seconds this shot lasts. The last shot takes the rest.
- **clean_until**: the last second of usable footage in that shot (before a passer-by, a wobble or a cut). If the voice is longer, the shot is slowed down to fit.
- **captions**: `*word*` turns orange, `|` starts a new line. At most two lines of about 24 characters. A caption stays until the next one, so a segment with no captions keeps the last one on screen.

## Graphics
| type | What it shows | Use it for | Settings |
|---|---|---|---|
| `route` | goods above a road that runs past three houses (covers the picture) | walking to sell, travelling, deliveries; needs about 2.7 s | `items`: `bangles`, `ribbon` or any icon below |
| `stack` | a word above bars that pile up | something growing: debt, orders, savings | `label`, `count` |
| `swap` | one label, an arrow, another label | a change: old trade to new | `a`, `b` |
| `icon` | a line drawing that draws itself | one concrete thing she names | `icon`: `house` `shop` `book` `coin` `plant` `phone` `cart` `thread`, or your own `paths` (SVG, 200x200 box, `*` first = orange) |
| `bigtext` | very large words over a dark picture; captions hide | the closing line | `lines`: `[{ "text", "at" }]`, `en` |

`stack`, `icon` and `swap` use the left side, so keep her on the right.
