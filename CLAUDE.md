# V2V video kit

This folder turns interview videos into 9:16 social media reels in one fixed format.

- For anything about making or changing a reel, use the `v2v-reel` skill (`.claude/skills/v2v-reel/SKILL.md`) and follow it step by step.
- For anything about sound, noise or voice quality, use the `v2v-sound` skill. Each recording needs its own treatment; there is no fixed one.
- The user says "set up", or this computer is new: run `python v2v.py setup` (`python3` on Mac and Linux) and take them all the way to Ready, as the skill says.
- Something is broken: run `python v2v.py doctor` and help the user fix each MISS line, one at a time. Many users are not programmers: plain words, in the language they write in, Bangla or English.
- Never open, print or ask for the contents of `.env`. The user fills it in.
- Interviews, transcripts and reels are private. They live in `input/`, `work/` and `output/`, which git ignores. Never force-add them, and never put a real person's story in the docs or the code.
- Work on one video at a time.
