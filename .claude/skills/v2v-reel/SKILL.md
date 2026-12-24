---
name: v2v-reel
description: Turn an interview video in input/ into a finished 9:16 social media reel in the V2V Bridge torn-paper poster design, plus the post caption and a written story for statics. Also sets the kit up on a new computer. Use whenever the user asks for a reel, a video, "make the video", "go", "next one", "set up", "setup again", or asks to change a reel made here.
---

# V2V reel

One interview in, one 9:16 reel out: about 35 seconds, a real woman's story in her own voice. She talks as a moving paper cut-out in front of a torn blue photo, her words appear one after another on a pink note, a red strap names her, and the V2V and Plan International logos stay on top. The tool does the cutting, drawing, sound and checks the same way every time. Your work is judgement: what she says, what it means, which lines tell it truly.

`python v2v.py` lists the commands (use `python3` on Mac and Linux). Read `docs/CONSENT.md` before the first video and `docs/REEL_JSON.md` before writing a `reel.json`.

**You cannot hear.** Never say a reel sounds good. Gemini transcribes and checks; you measure; a person listens.

## Rules that never bend
1. **One video at a time.** Finish one draft, show it, and wait for the user's yes before starting or transcribing another, even if input/ holds six.
2. **Ask about consent before anything leaves the computer.** `transcribe` and `audit` send the voices to Google. Ask: "Has everyone seen or heard in this video agreed in writing to social media use and to their voice being sent to Google Gemini, and a guardian for anyone under 18?" Pass `--consent` only after a clear yes for this video. If the answer is no or not sure, stop there.
3. **Never open, print or ask for the key.** It lives in `.env`. If it is missing, point the user to `docs/GEMINI_KEY.md`; they type it in themselves. Never set `GEMINI_BILLING` for them.
4. **Only what she said.** No invented facts, numbers, names or quotes, on screen or in the post.
5. **Never post anything.** You hand over files. People post.

## The process

### 1. Set up or check
On a new computer, or when the user says "set up": run `python v2v.py setup`. It downloads the cut-out model, makes an empty `.env` if there is none, and checks everything. Then do the rest for them, one MISS line at a time:
- **A program is missing:** say what you will install and why, get a yes, run the command shown, and ask them to reopen the terminal if it is still not found. If Python itself is missing, install that first.
- **The key:** they move their old `.env` into this folder, or paste the key into the new one. You never open it.
- **The noise remover:** follow "Set up" in the `v2v-sound` skill. It tells you which file suits this computer.
- Run `doctor` until it says Ready, then tell them to put a video in `input/`.

On other days, `python v2v.py doctor` is enough.

### 2. Look
`python v2v.py prep <video>`, then open `work/<video>/sheet.jpg`. With several videos and no choice from the user, prep them all (this stays on the computer), pick the one with the clearest view of her face and footage of her at work, and say why.

Note who sits where, any black bars, and every stretch of working footage. Use `look <video> 262-284` for a closer view of a stretch.

### 3. Transcribe
Ask the consent question, then `python v2v.py transcribe <video> --consent`. Read all of `transcript.txt`. Then:
- **Check the translation yourself** against the Bangla. Machines turn "চলে গেল" (went away) into "died".
- **Correct what you find in `transcript.json`** (the `en` text, or `sure: false`), because the team receives it as a file.
- **Mark lines that could mean two things**, and lines marked UNSURE. Use them neutrally or not at all.
- If the tool says it fell back to a `-lite` model, trust the wording less.
- **Compare with any claims** the user or a press text makes (age at marriage, kind of business). If she says something different, tell the user and follow her.

### 4. Plan, then get a yes
Write the plan in plain language, in the user's language: the opening, the lines in order (Bangla and English), the graphics, the length, and anything you left out and why. **Wait for their yes** before building. Skip the wait only if they told you to just make it.

A story that works, 30 to 40 s of speech in 9 to 13 segments:

| Part | Seconds | What |
|---|---|---|
| Hook | 0-4 | Her strongest line, on her face: the first frame is the cover. No greeting |
| Turn | 4-12 | What she did about it |
| Struggle | 12-16 | The real obstacle, in her words |
| Change | 16-21 | What she does now, and how it is going |
| Ask | 21-31 | What would help her |
| Close | 31-34 | One line that stands for all of them |
| End card | +3.2 | Added by the tool |

- **The first caption is the cover line.** It must be her own words, make sense with the sound off, and be dignified. Say it aloud in Bangla: could it be misread about a woman? Then start with another line.
- **Two to four stretches of working footage** between her talking keep it moving.
- **Segments may come from anywhere** in the interview if the order of events stays true.
- **Leave some lines bare.** Two to four graphics in a reel is enough, each tied to a thing she names. Never decorate a painful line with a sound effect or a joke.

### 5. Write reel.json
- **Cut in pauses.** Run `pauses` around every in and out point and use the quietest moment. Gemini's times can be off by half a second; the sound level is right.
- **Trim the silence inside long lines** by splitting them into two segments.
- **Her picture:** one crop for the whole reel: full height, only her, reaching the edge of the frame on her side. The interviewer must be completely outside it, or half a face gets cut out too. Check with `look` at several moments, because people drift. The tool lines her head up by itself.
- **Working footage:** set `clean_until` before any passer-by, wobble or cut. Keep passers-by out, shoulders included.
- **Captions** are her words, lightly cleaned; keep dialect words. Two lines at most, as they must fit the note. The English is a plain translation.

- **The strap must name the person speaking.** If a line is the interviewer's, give that segment its own `strap`. Credit teenagers as a group or a role, never by name.
- **post**: two to four short sentences of plain Bangla, then two of English, only facts from the interview. **It must say the project is supported by Plan International Bangladesh**; the tool warns if it does not.
- **story**: everything the design team needs to make statics without watching the video. In this order: her name, trade and place; four short quotes in her exact words that would each fit on a poster; the full story in Bangla, start to end, including parts the reel left out; the same in English; and a "check before posting" list of anything unclear or easy to get wrong. Only what she said.

### 6. Build, check, render
**Sound is part of the build.** After the first `build`, follow the `v2v-sound` skill for this recording, before rendering.

1. `python v2v.py build <video>`. The first build cuts her out frame by frame, about 10 minutes for a 35-second reel (run it in the background and tell the user). It is saved, so later builds are quick. Fix every LINT and NOTE, or be able to say why it stays.
2. `python v2v.py audit <video> --consent` (the same consent). Compare every line with your captions. A clipped word or a stray syllable: move the cut and build again. One audit per version; it uses the quota.
3. `python v2v.py render <video>` takes a few minutes.
4. **Open `check_cuts.jpg` and `check_all.jpg` and look at every frame.** Look for: a passer-by, or a piece of the interviewer or curtain stuck to her cut-out; an arm or part of her head missing; text that leaves the note; a sticker touching her face; both logos clear; the cover: eyes open, a strong line on the note. If the first frame is not that, set `cover` to a better second of the reel. Fix and render again until it is clean.

Loudness should read -14 LUFS, with the peak at or below -1 dBFS.

### 7. Hand over
Say where the draft, cover, post text, story and transcript are (`output/<video>/`), what the reel says from start to end, and what the user must check: a Bangla speaker listens to all of it; she sees it and agrees; any line you were unsure about. Remind them to add music in the app when posting, since the reel has none. Then wait for changes or a yes, and only then offer the next video.

**Changes:** edit `reel.json`, then build and render again. If only the sound changed, `python v2v.py mix <video>` is enough. Never transcribe the same video twice; the transcript is saved.

## The look stays the same
Do not restyle. The design matches the team's static posters. Colours, logos, end card and hashtags live in `brand/`; change them only when the user asks. **Both logos must be on every reel**: V2V top left, Plan International top right, transparent, never recoloured or stretched.
