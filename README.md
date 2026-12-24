# V2V video kit

Put an interview in a folder, open Claude Code, and get a finished 9:16 reel in the team's torn-paper poster design: she talks as a moving cut-out, her words appear on the note, and both logos are in place. You also get a cover picture, the caption for the post, the transcript, and her whole story in writing, for making statics.

![An example reel, made with a drawn person](docs/example.jpg)
*The format, shown with an invented story and a drawn person.*

Made for [Voice to Venture Bridge](https://v2vbridge.capec.consulting/), where young people in Satkhira, Bangladesh interview women entrepreneurs, supported by Plan International Bangladesh.

## Set up on a new computer

1. **Get this folder.** Use the green **Code** button above, then **Download ZIP**, and unzip it.
2. **Install [Claude Code](https://code.claude.com/docs/en/setup).**
3. **Add the key.** Used the kit before? Move your old `.env` file into the folder. New? Skip this; Claude will show you. [How to get a Gemini key, and why billing must be on](docs/GEMINI_KEY.md).
4. **Open a terminal in the folder, type `claude`, then type: set up**

Claude checks the computer, asks before installing whatever is missing (Python, Node.js, FFmpeg), downloads the tools that cut her out of the background (176 MB) and remove noise from her voice (about 30 MB), once, and tells you when it is ready.

<details><summary>Set up without Claude</summary>

Install [Python](https://python.org) 3.9 or newer, [Node.js](https://nodejs.org) 22 or newer and [FFmpeg](https://ffmpeg.org), then:
```
python v2v.py setup
```
The noise remover is a separate download: see "Set up" in `.claude/skills/v2v-sound/SKILL.md`.

On Mac and Linux, type `python3` instead of `python`.
</details>

## Make a reel

1. Put the interview video in the `input` folder.
2. Open a terminal in this folder and type `claude`.
3. Type: **make a reel**

Claude looks at the footage, asks about consent, transcribes the interview and shows you a plan. Say yes, or say what to change. The first draft takes about 15 minutes, because she is cut out of the background frame by frame. Then it is in `output/`:

- `..._DRAFT.mp4`: the reel
- `..._cover.jpg`: the cover picture
- `..._post.txt`: the caption for the post, with Plan International Bangladesh mentioned
- `..._transcript.txt`: every line of the reel with times, then the full interview, in Bangla and English
- `..._story.txt`: her whole story and short quotes, for making statics

To change something, just say it: "start with a different line", "leave out the line about the loan", "the sound is noisy". For the next video, say **next one**.

## Before you post

- Everyone in the video has agreed in writing, and a guardian has agreed for anyone under 18. [The consent rules](docs/CONSENT.md).
- A Bangla speaker has watched it with sound. Automatic transcripts get dialect wrong, and Claude cannot hear.
- Add music in Facebook or Instagram when you post. The reel has none.

## বাংলায় সংক্ষেপে

1. ZIP ডাউনলোড করে আনজিপ করুন, আর Claude Code ইনস্টল করুন।
2. পুরোনো `.env` ফাইল থাকলে এই ফোল্ডারে রাখুন। তারপর ফোল্ডারে টার্মিনাল খুলে `claude` লিখুন, আর লিখুন: **setup করো**। বাকিটা Claude করে দেবে। Gemini key-তে billing চালু থাকতে হবে, কারণ এগুলো মানুষের ব্যক্তিগত গল্প।
3. সাক্ষাৎকারের ভিডিও `input` ফোল্ডারে রাখুন।
4. লিখুন: **একটা রিল বানাও**
5. `output` ফোল্ডারে পাবেন রিল, কভার ছবি, পোস্টের ক্যাপশন, ট্রান্সক্রিপ্ট আর পুরো গল্প।

পোস্ট করার আগে: ভিডিওর সবার লিখিত সম্মতি নিন (১৮ বছরের কম হলে অভিভাবকেরও), আর বাংলা জানেন এমন কাউকে শব্দসহ পুরো রিলটি দেখিয়ে ক্যাপশন মিলিয়ে নিন।

## Change the look

The logos, colours, end card and hashtags are in `brand/`. Every reel uses them.

## What goes where

| Folder | What | Uploaded to GitHub? |
|---|---|---|
| `input/`, `work/`, `output/`, `.env` | your videos, transcripts, reels and key | never |
| `.claude/skills/` | the instructions Claude follows: `v2v-reel` for the reel, `v2v-sound` for the sound | yes |
| `docs/` | guides: key, consent, the settings file | yes |
| `v2v.py`, `lib/` | the tool | yes |
| `brand/`, `sounds/`, `fonts/` | logos and colours, three sound effects, three free fonts | yes |

The sound of each interview is sent to Google Gemini for the transcript. Claude Code sends Anthropic the frames and text it reads. Everything else happens on your computer.

## Credits

Graphics are rendered with [HyperFrames](https://www.npmjs.com/package/hyperframes) and [GSAP](https://gsap.com). The background is removed with [U²-Net](https://github.com/xuebinqin/U-2-Net) through [rembg](https://github.com/danielgatis/rembg)'s model file. Noise is removed with [DeepFilterNet](https://github.com/Rikorose/DeepFilterNet). Sounds and fonts are listed in `sounds/CREDITS.md` and `fonts/CREDITS.md`.

The Plan International logo belongs to Plan International and the V2V logo to CapeC. They are here for this project's reels only. The way of working draws on two open-source Claude skills, video-use and ghost-editor (both MIT).
