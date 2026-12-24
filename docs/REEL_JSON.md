# reel.json

One file per video, at `work/<video>/reel.json`. It holds every editing decision. `docs/example-reel.json` is a complete one.

`in`, `out`, `from` and `clean_until` are seconds **in the interview**. `at` is counted **from the start of its segment**.

```jsonc
{
  "name": "নাম, পেশা",                               // the red strap, on screen throughout
  "backdrop": { "at": 268.2, "crop": [521, 478, 300, 0] },   // the still behind her, turned into blue dots
  "segments": [ ... ],                               // in the order they play
  "post": "...",                                     // caption for the post; must mention Plan International Bangladesh
  "story": "...",                                    // the whole story, for making statics
  "cover": 18.0,                                     // second of the finished reel to use as the cover; default 0
  "credit": "...", "hashtags": "#...",               // optional; defaults are in brand/brand.json
  "sound": { "denoise": 20, "filter": "highpass=f=85" },   // cleaning; a segment can have its own
  "ambience": [ ... ], "sfx": [ ... ]                      // natural and paper sounds; all three: .claude/skills/v2v-sound/SKILL.md
}
```

## A segment
```jsonc
{
  "id": "start",                // short and unique
  "in": 12.40, "out": 15.10,    // the voice; cut in a pause (python v2v.py pauses)
  "picture": [{ "from": null, "crop": [518, 478, 330, 0] }],                               // null = she talks, as a cut-out
  "captions": [{ "at": 0, "bn": "প্রথম লাইন|দ্বিতীয় লাইন", "en": "English line" }],
  "graphic": { "type": "icon", "icon": "house" },                                         // optional
  "strap": "কিশোরী নির্মাতার কণ্ঠে"                                                          // only when someone else is speaking
}
```
To show her at work instead, use other footage. It plays inside the torn photo:
```jsonc
"picture": [{ "from": 262.8, "crop": [521, 478, 248, 0], "clean_until": 265.1 }]
```
- **crop** is `[width, height, x, y]` in the interview's own pixels.
  - **Her cut-out** (`from: null`): the area with only her in it. Use the full height, reach to the edge of the frame on her side, and leave the interviewer out completely. Use the same crop for the whole reel.
  - **Working footage and backdrop:** the photo's shape, width = 1.09 x height.
- **for**: seconds this shot lasts, when a segment has more than one. The last shot takes the rest.
- **clean_until**: the last usable second of that shot (before a passer-by, a wobble or a cut). If the voice is longer, the shot is slowed to fit.
- **captions**: `|` starts a new line. At most two lines of about 24 characters. Each caption stays until the next one.

## Graphics
Paper stickers on the left, beside her head. Only over her cut-out, never over working footage.

| type | What it shows | Settings |
|---|---|---|
| `icon` | a line drawing that draws itself | `icon`: `house` `shop` `book` `coin` `plant` `phone` `cart` `thread` `bangles` `ribbon`, or your own `paths` (SVG, 200x200 box, `*` first = orange) |
| `stack` | a word above paper strips that pile up: debt, orders, savings | `label` (one short word), `count` |
