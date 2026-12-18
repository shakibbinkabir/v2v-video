---
name: v2v-reel
description: Turn an interview video in input/ into a finished 9:16 social media reel with Bangla captions, English subtitles, motion graphics and mastered sound, in the V2V Bridge format. Use whenever the user asks for a reel, a video, "make the video", "go", "next one", or asks to change a reel made here.
---

# V2V reel

One interview in, one 9:16 reel out: about 35 seconds, a real woman's story in her own voice. The tool does the cutting, drawing, sound and checks the same way every time. Your work is judgement: what she says, what it means, which lines tell it truly.

`python v2v.py` lists the commands (use `python3` on Mac and Linux). Read `docs/CONSENT.md` before the first video and `docs/REEL_JSON.md` before writing a `reel.json`.

**You cannot hear.** Never say a reel sounds good. Gemini transcribes and checks; you measure; a person listens.

## Rules that never bend
1. **One video at a time.** Finish one draft, show it, and wait for the user's yes before starting or transcribing another, even if input/ holds six.
2. **Ask about consent before anything leaves the computer.** `transcribe` and `audit` send the voices to Google. Ask: "Has everyone seen or heard in this video agreed in writing to social media use and to their voice being sent to Google Gemini, and a guardian for anyone under 18?" Pass `--consent` only after a clear yes for this video. If the answer is no or not sure, stop there.
3. **Never open, print or ask for the key.** It lives in `.env`. If it is missing, point the user to `docs/GEMINI_KEY.md`; they type it in themselves. Never set `GEMINI_BILLING` for them.
4. **Only what she said.** No invented facts, numbers, names or quotes, on screen or in the post.
5. **Never post anything.** You hand over files. People post.

## The process

### 1. Check
`python v2v.py doctor`. Fix what is missing with the user. Ask before installing anything.

### 2. Look
`python v2v.py prep <video>`, then open `work/<video>/sheet.jpg`. With several videos and no choice from the user, prep them all (this stays on the computer), pick the one with the best footage of her at work, and say why.

Note who sits where, any black bars, and every stretch of working footage. Use `look <video> 262-284` for a closer view of a stretch.

### 3. Transcribe
Ask the consent question, then `python v2v.py transcribe <video> --consent`. Read all of `transcript.txt`. Then:
- **Check the translation yourself** against the Bangla. Machines turn "চলে গেল" (went away) into "died".
- **Mark lines that could mean two things**, and lines marked UNSURE. Use them neutrally or not at all.
- If the tool says it fell back to a `-lite` model, trust the wording less.
- **Compare with any claims** the user or a press text makes (age at marriage, kind of business). If she says something different, tell the user and follow her.

### 4. Plan, then get a yes
Write the plan in plain language, in the user's language: the opening, the lines in order (Bangla and English), the graphics, the length, and anything you left out and why. **Wait for their yes** before building. Skip the wait only if they told you to just make it.

A story that works, 30 to 40 s of speech in 9 to 13 segments:

| Part | Seconds | What |
|---|---|---|
| Hook | 0-4 | Her strongest line, over footage of her working if there is any, then her face. No greeting, no logo |
| Turn | 4-12 | What she did about it. The name strap goes here |
| Struggle | 12-16 | The real obstacle, in her words |
| Change | 16-21 | What she does now, and how it is going |
| Ask | 21-31 | What would help her |
| Close | 31-34 | One line that stands for all of them, as `bigtext` |
| End card | +2.9 | Added by the tool |

- **The opening title** is two very short facts that pull against each other ("Never went to school." / "Runs a business."). It must be true, dignified, and make sense with the sound off. Say it aloud in Bangla: could it be misread about a woman? Then change it.
- **Segments may come from anywhere** in the interview if the order of events stays true.
- **Leave some lines bare.** Three to five graphics in a reel is enough, each tied to a thing she names. Never decorate a painful line with a sound effect or a joke.

### 5. Write reel.json
- **Cut in pauses.** Run `pauses` around every in and out point and use the quietest moment. Gemini's times can be off by half a second; the sound level is right.
- **Trim the silence inside long lines** by splitting them into two segments.
- **Her picture:** crop so her face sits in the right half, with her whole head in frame and the interviewer out of it. Her position drifts during an interview, so check the crop for each part with `look`.
- **Working footage:** set `clean_until` before any passer-by, wobble or cut. Keep passers-by out, shoulders included.
- **Captions** are her words, lightly cleaned; keep dialect words. Two lines at most. Colour the one or two words that carry the line. The English is a plain translation.

### 6. Build, check, render
1. `python v2v.py build <video>`. Fix every LINT and NOTE, or be able to say why it stays.
2. `python v2v.py audit <video> --consent` (the same consent). Compare every line with your captions. A clipped word or a stray syllable: move the cut and build again. One audit per version; it uses the quota.
3. `python v2v.py render <video>` takes a few minutes.
4. **Open `check_cuts.jpg` and `check_all.jpg` and look at every frame.** Look for: a passer-by or the interviewer's half face; her head cut off; a graphic that stays a frame too long; text that wraps, collides or leaves the frame; the first frame, because it becomes the cover. Fix and render again until it is clean.

Loudness should read -14 LUFS, with the peak at or below -1 dBFS.

### 7. Hand over
Say where the draft, cover and post text are (`output/<video>/`), what the reel says from start to end, and what the user must check: a Bangla speaker listens to all of it; she sees it and agrees; any line you were unsure about. Remind them to add music in the app when posting, since the reel has none. Then wait for changes or a yes, and only then offer the next video.

**Changes:** edit `reel.json`, then build and render again. Never transcribe the same video twice; the transcript is saved.

## The look stays the same
Do not restyle. Colours, logo, series name, end card and hashtags live in `brand/brand.json`; change them only when the user asks. Post text: two to four short sentences of plain Bangla, then two of English, only facts from the interview.
