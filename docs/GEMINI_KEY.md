# The Gemini key

Claude cannot listen to sound. Gemini does the listening: it turns the Bangla speech into a timed transcript, then checks the finished voice cut for clipped words.

## Get a key
1. An adult (18 or over) on the team signs in at https://aistudio.google.com/apikey. Google's terms do not allow anyone under 18 to use the API.
2. Choose **Create API key** and copy it.
3. Turn on billing for that key's project. AI Studio shows the option next to the key.
4. In this folder, copy `.env.example`, name the copy `.env`, and fill in two lines:
   ```
   GEMINI_API_KEY=the key you copied
   GEMINI_BILLING=yes
   ```
5. Run `python v2v.py doctor`. It tells you whether the kit can see the key. It never shows the key.

## Why billing must be on
These interviews are personal stories, often with teenagers in them. [Google's terms](https://ai.google.dev/gemini-api/terms) (effective 23 March 2026, read on 18 December 2026) treat the two kinds of key very differently:

| | Free key | Key with billing |
|---|---|---|
| Used to improve Google's products | Yes | No |
| People may read what you send | Yes, human reviewers may | Google logs it for a limited time, to detect abuse |
| Personal information | "Do not submit sensitive, confidential, or personal information" | Processed under a data processing agreement |

The free tier also has a small daily limit. One video needs about 8 requests.

`GEMINI_BILLING=yes` is your promise that billing is on. The kit cannot check it for you. Terms change, so read them yourself before you start.

## Keep the key safe
- Never paste it into the Claude chat, an email or a screenshot.
- `.env` is never uploaded to GitHub, and Claude is blocked from opening it in this project.
- If it leaks, delete it in AI Studio and create a new one.

## If something goes wrong
| Message | What to do |
|---|---|
| `Google rejected the Gemini key` | The line in `.env` is wrong. Copy the key again, with no spaces or quotes. |
| `HTTP 429` / the quota is used up | Wait, or check that billing is on. Finished parts are saved, so run the same command again. |
| `HTTP 503` | Gemini is busy. Try again in a few minutes. |
