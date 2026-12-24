---
name: v2v-sound
description: Clean, repair and design the sound of a V2V reel - remove noise, traffic, horns and hum, level the voices, add natural street or shop sound and soft paper sounds. Also installs the noise remover during set up. Use for every reel after the lines are chosen, and whenever the user says the sound is noisy, unclear, muffled, too quiet, too loud, flat or needs sound design.
---

# V2V sound

Every interview is recorded somewhere else, so there is no standard treatment. **Measure this recording, decide what each line needs, change it, measure again.** The tools do what `reel.json` says and choose nothing for you.

**You cannot hear.** You work from numbers and pictures. Never say it sounds good; say what you measured, and ask the user to listen.

## Set up (once per computer)
Part of "set up". The noise remover is DeepFilterNet 0.5.6 (free, MIT or Apache 2.0). It runs on this computer; no voice is uploaded.

1. Look at which computer this is, and pick the file. All are at `https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/`

| Computer | File | Size |
|---|---|---|
| Windows | `deep-filter-0.5.6-x86_64-pc-windows-msvc.exe` | 27 MB |
| Mac, Apple chip | `deep-filter-0.5.6-aarch64-apple-darwin` | 28 MB |
| Mac, Intel | `deep-filter-0.5.6-x86_64-apple-darwin` | 30 MB |
| Linux, Intel or AMD | `deep-filter-0.5.6-x86_64-unknown-linux-musl` | 36 MB |
| Linux, ARM | `deep-filter-0.5.6-aarch64-unknown-linux-gnu` | 39 MB |

2. Tell the user the name, size and source, and download it after their yes ("set up" with this explained counts). Only from that address.
3. Save it as `.cache/v2v/deep-filter.exe` in the user's home folder (`deep-filter` without `.exe` on Mac and Linux, then `chmod +x`). It stays there when they get a new copy of the kit.
4. Windows only: check its SHA-256 is `75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915`. If not, delete it and stop.
5. Run it with `--version`, then `python v2v.py doctor`.

If it cannot run here, do not fight it: leave `denoise` out and use FFmpeg's `afftdn` in `filter` instead, and tell the user noisy lines will improve less.

## The commands
- `python v2v.py sound <video>`: a table for every line (as recorded, fully cleaned, in the reel now), the level of every added sound, and `check_sound.png`. Works before the first build too.
- `python v2v.py mix <video>`: redoes only the sound, under a minute. No need to render the picture again unless a line's `in`, `out`, picture or caption changed.
- For a closer look at one line, make a spectrogram with ffmpeg (`showspectrumpic`) from `work/<video>/raw48.wav` and `clean48.wav`, the whole interview before and after cleaning.

## 1. Clean
In `reel.json`, for the whole reel and, where a line differs, inside its segment:
```jsonc
"sound": { "denoise": 20, "filter": "highpass=f=85,equalizer=f=3200:t=q:w=1.2:g=2.5" }
```
**denoise** is how many dB of noise to take out: 0 is off, 100 is everything. Pick it from the `gap` as recorded:
- Aim for a gap of 30 to 40 in the reel. A good first value is 40 minus the recorded gap.
- **Use no more than the line needs.** Too much makes a voice thin and watery. If "fully cleaned" speech is more than 4 dB below "recorded", the tool is eating the voice: use less.
- Lines with no pause in them never show a big gap. Judge those by "fully cleaned", not by 30.
- **Compare neighbours.** Noise that jumps at a cut is heard more than steady noise. Bring the "noise" of lines next to each other within about 10 dB.

**filter** is any ffmpeg audio filter chain, run after cleaning. Look at the spectrogram first, then use only what this voice needs:

| You see or are told | Try |
|---|---|
| rumble, wind, handling, below the voice | `highpass=f=80` to `120` |
| boomy, close to a wall | `equalizer=f=280:t=q:w=1:g=-2` |
| muffled phone recording | `equalizer=f=3200:t=q:w=1.2:g=2.5` |
| harsh or shouting | `equalizer=f=3000:t=q:w=1:g=-2` |
| sharp "s" | `deesser` |
| mains hum: thin steady lines at 50, 100, 150 Hz | `bandreject=f=50:w=4` and its multiples |
| a horn or whistle: steady level stripes | see "A horn behind the voice" |
| the end of someone else's word at the start of a line | move `in`, or silence it: `afade=t=in:st=0.22:d=0.05` |
| crackle, clipped peaks | `adeclick`, `adeclip` |

**A horn behind the voice.** A horn holds one pitch; a voice moves. So it can be cut out almost without touching her:
1. Raise `denoise` on that line only.
2. From `raw48.wav`, find the horn's pitch, its overtones (even steps, for example 232, 464, 696 Hz) and when it starts and stops in the line.
3. Cut only the overtones where the horn is louder than she is, usually above 1800 Hz, very narrowly, and only while it sounds. One of these for each overtone, joined with commas:
   `equalizer=f=2552:t=h:w=50:g=-20:enable='between(t,0.55,2.0)'`
4. Check that her voice between 100 and 1700 Hz changed by less than 0.2 dB, and that no other line changed at all.

If a line is still poor, look for the same thought said in a cleaner moment. A better take beats any filter.

The tool then makes every line equally loud and masters the reel to -14 LUFS. Do not add loudness in `filter`.

## 2. Design
Restraint: her voice is the reel. Everything added must have a reason on screen.

**Natural sound**, from the same interview, under footage of her working:
```jsonc
"ambience": [{ "from": 264.4, "to": 265.5, "at": ["van", 0], "for": 4.4, "db": -37 }]
```
- `from`, `to`: seconds in the interview, 1 second or more, with **nobody talking**. Check `transcript.json`, then check that stretch in `clean48.wav` is silent: anything left there is a voice, and passers-by did not agree to be heard.
- `at`: segment and seconds into it. `db`: its level. Keep it 18 to 25 below the voice.
- It must be honest: the sound of the place we see. No usable stretch means no ambience.

**Paper sounds**, for the note and stickers:
```jsonc
"sfx": [{ "sound": "paper-flip", "at": ["debt", 0], "lead": 0.1, "db": -27, "pitch": 1.05 }]
```
- `at` can be `["end", 0]` for the end card. `lead` starts it earlier, so the hit lands on the movement (0.1 suits both paper sounds).
- `paper-flip` for a new note (`db` about -27), `paper-riffle` for a sticker (about -25), the end card about -18 because nobody is speaking.
- Vary `pitch` (0.9 to 1.1), so it is never the same sound twice in a row. Leave some notes silent if they change fast.
- A sad line may need silence. Decide by what she is saying.

**Music** is added in the app when posting. Do not put music in the reel unless the user asks and gives you a track they may use.

## 3. Check
**Before you change a version the user likes, copy its `output/<video>/`, `reel.json`, `cut.json`, `picture.mp4` and `assets/` to a backup folder outside the kit**, so you can go back.

1. `mix`, then `sound`. Every line: is the gap better than recorded, are neighbours close, is every added sound well below the voice?
2. Look at `check_sound.png` for anything that stands out between words.
3. Make a short before and after clip of the worst line, and ask the user to listen with headphones: does her voice sound natural, is any word damaged, are the paper sounds too much? Change what they say and run `mix` again.
