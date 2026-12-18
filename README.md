# V2V video kit

Put an interview in a folder, open Claude Code, and get a finished 9:16 reel: her own voice, Bangla captions, English subtitles, motion graphics, balanced sound, a cover picture and the post text. Every reel comes out in the same format.

![An example reel, made from sample footage](docs/example.jpg)
*The format, shown with an invented story and sample footage.*

Made for [Voice to Venture Bridge](https://v2vbridge.capec.consulting/), where young people in Satkhira, Bangladesh interview women entrepreneurs.

## Set up once

**1. Install four things**

| | Windows | Mac |
|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/setup) | see the link | see the link |
| [Python](https://python.org) 3.9 or newer | `winget install Python.Python.3.13` | `brew install python` |
| [Node.js](https://nodejs.org) 22 or newer | `winget install OpenJS.NodeJS.LTS` | `brew install node` |
| [FFmpeg](https://ffmpeg.org) | `winget install Gyan.FFmpeg` | `brew install ffmpeg` |

Close the terminal and open a new one afterwards.

**2. Get this folder**
```
git clone https://github.com/shakibbinkabir/v2v-video.git
cd v2v-video
```
No git? Use the green **Code** button above, then **Download ZIP**.

**3. Add your Gemini key.** Copy `.env.example`, name the copy `.env`, and paste your key into it. **The key must have billing turned on**, because these are personal stories. [How, and why](docs/GEMINI_KEY.md).

**4. Check**
```
python v2v.py doctor
```
On Mac and Linux, type `python3` instead of `python`.

## Make a reel

1. Put the interview video in the `input` folder.
2. Open a terminal in this folder and type `claude`.
3. Type: **make a reel**

Claude looks at the footage, asks about consent, transcribes the interview and shows you a plan. Say yes, or say what to change. A few minutes later the draft is in `output/`:

- `..._DRAFT.mp4`: the reel
- `..._cover.jpg`: the cover picture
- `..._post.txt`: the text for the post

To change something, just say it: "make the opening title shorter", "leave out the line about the loan". For the next video, say **next one**.

## Before you post

- Everyone in the video has agreed in writing, and a guardian has agreed for anyone under 18. [The consent rules](docs/CONSENT.md).
- A Bangla speaker has watched it with sound. Automatic transcripts get dialect wrong, and Claude cannot hear.
- Add music in Facebook or Instagram when you post. The reel has none.

## বাংলায় সংক্ষেপে

1. উপরের চারটি প্রোগ্রাম ইনস্টল করুন, তারপর নতুন করে টার্মিনাল খুলুন।
2. `.env.example` ফাইলটি কপি করে নাম দিন `.env`, আর তার ভেতরে আপনার Gemini key বসান। key-তে billing চালু থাকতে হবে, কারণ এগুলো মানুষের ব্যক্তিগত গল্প।
3. সাক্ষাৎকারের ভিডিও `input` ফোল্ডারে রাখুন।
4. এই ফোল্ডারে টার্মিনাল খুলে `claude` লিখুন, তারপর লিখুন: **একটা রিল বানাও**
5. তৈরি রিল পাবেন `output` ফোল্ডারে।

পোস্ট করার আগে: ভিডিওর সবার লিখিত সম্মতি নিন (১৮ বছরের কম হলে অভিভাবকেরও), আর বাংলা জানেন এমন কাউকে শব্দসহ পুরো রিলটি দেখিয়ে ক্যাপশন মিলিয়ে নিন।

## Change the look

The logo, colours, series name, end card and hashtags are in `brand/`. Every reel uses them.

## What goes where

| Folder | What | Uploaded to GitHub? |
|---|---|---|
| `input/`, `work/`, `output/`, `.env` | your videos, transcripts, reels and key | never |
| `.claude/skills/v2v-reel/` | the instructions Claude follows | yes |
| `docs/` | guides: key, consent, the settings file | yes |
| `v2v.py`, `lib/` | the tool | yes |
| `brand/`, `sounds/`, `fonts/` | logo and colours, two sound effects, optional font | yes, except fonts you add |

The sound of each interview is sent to Google Gemini for the transcript. Claude Code sends Anthropic the frames and text it reads. Everything else happens on your computer.

## Credits

Graphics are rendered with [HyperFrames](https://www.npmjs.com/package/hyperframes) and [GSAP](https://gsap.com). Sound effects are CC0, listed in `sounds/CREDITS.md`. The way of working draws on two open-source Claude skills, video-use and ghost-editor (both MIT).
