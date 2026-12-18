"""Gemini calls: the timed transcript and the check of the finished voice cut. Saves every answer, so nothing is paid for twice."""
import base64, json, re, tempfile, time, urllib.error, urllib.request
from pathlib import Path
from .util import DEFAULT_MODELS, die, env, ff, ff_log, gemini_key, probe, save

API = 'https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent'
STR, NUM = {'type': 'STRING'}, {'type': 'NUMBER'}
def _list(**f): return {'type': 'ARRAY', 'items': {'type': 'OBJECT', 'required': list(f), 'properties': f}}

TRANSCRIBE = """This is part of an interview: an interviewer talks with a woman who runs a small business. They speak Bangla, possibly in a local dialect.
Transcribe it verbatim as short caption phrases.
- One entry per phrase of 2 to 7 words; start a new entry at every pause and every change of speaker.
- "s" and "e": start and end of the phrase in SECONDS from the start of this clip, as decimals (for example 12.4). Be exact.
- "who": "interviewer" or "woman".
- "bn": exactly what is said, in Bangla script, keeping dialect forms. Words spoken in another language stay in that language; never translate them here. Do not correct, summarise or skip anything.
- "en": a plain, faithful English translation. Where the Bangla can mean two things, give both with a slash.
- "sure": false if you are not confident of the words. Write [অস্পষ্ট] for parts you cannot make out. Never guess or invent."""
T_SCHEMA = _list(s=NUM, e=NUM, who={'type': 'STRING', 'enum': ['interviewer', 'woman']}, bn=STR, en=STR, sure={'type': 'BOOLEAN'})
AUDIT = """This is an edited voice track for a short video, cut together from a Bangla interview (possibly in dialect). Transcribe it verbatim, one entry per sentence or fragment, in order, in Bangla script.
For each give start and end in decimal seconds, a plain literal English translation, and "problem": describe any word that sounds cut off at its start or end, any stray syllable from a neighbouring sentence, or any click; otherwise an empty string.
Write [অস্পষ্ট] where you cannot make it out. Never guess."""
A_SCHEMA = _list(s=NUM, e=NUM, bn=STR, en=STR, problem=STR)

def ask(mp3, prompt, schema):
    key = gemini_key() or die('no Gemini key. Copy .env.example to .env and paste the key there (see docs/GEMINI_KEY.md).')
    body = json.dumps({'contents': [{'parts': [{'inline_data': {'mime_type': 'audio/mp3', 'data': base64.b64encode(Path(mp3).read_bytes()).decode()}}, {'text': prompt}]}],
                       'generationConfig': {'responseMimeType': 'application/json', 'responseSchema': schema, 'maxOutputTokens': 65536, 'temperature': 0}}).encode()
    limited = []
    for model in [m.strip() for m in env('GEMINI_MODELS', DEFAULT_MODELS).split(',') if m.strip()]:
        for attempt in range(2):                       # two tries per model, then the next one: hammering only burns the daily quota
            try:
                q = urllib.request.Request(API.format(model), body, {'Content-Type': 'application/json', 'x-goog-api-key': key})
                c = json.load(urllib.request.urlopen(q, timeout=240))['candidates'][0]
                if c.get('finishReason') != 'STOP': raise ValueError(c.get('finishReason'))
                return model, json.loads(''.join(p.get('text', '') for p in c['content']['parts'] if not p.get('thought')))
            except urllib.error.HTTPError as e:
                msg = ' '.join(e.read().decode('utf-8', 'ignore').split())
                if e.code in (401, 403) or (e.code == 400 and 'API key' in msg): die('Google rejected the Gemini key. Check the line in .env (docs/GEMINI_KEY.md).')
                print(f'  {model}: HTTP {e.code}', flush=True)
                if e.code == 429: limited.append(model); break
                if e.code in (400, 404): break
            except Exception as e: print(f'  {model}: {type(e).__name__} {e}', flush=True)
            time.sleep(8)
    die('Gemini did not answer. ' + (f'The quota is used up for {", ".join(limited)}. Wait until tomorrow, or turn on billing for the key (docs/GEMINI_KEY.md). ' if limited else 'Try again in a few minutes. ') + 'Finished parts are saved; run the same command again to continue.')

def borders(wav, dur, step=45):
    """cut the audio for Gemini in the middle of a pause near every `step` seconds"""
    log = ff_log('-i', wav, '-af', 'loudnorm=I=-16,silencedetect=noise=-32dB:d=0.25', '-f', 'null', '-')
    mids = [(float(a) + float(b)) / 2 for a, b in zip(re.findall(r'silence_start: ([\d.]+)', log), re.findall(r'silence_end: ([\d.]+)', log))]; out = [0.0]
    while dur - out[-1] > step * 1.4:
        want = out[-1] + step; near = [m for m in mids if abs(m - want) < 12]; out.append(min(near, key=lambda m: abs(m - want)) if near else want)
    return out + [dur]

def transcribe(d):
    wav = d / 'audio.wav'; cache = d / 'gemini'; cache.mkdir(exist_ok=True); b = borders(wav, json.loads((d / 'info.json').read_text())['dur']); rows = []
    for i, (a, z) in enumerate(zip(b, b[1:])):
        part = cache / f'{i:02d}_{a:.1f}-{z:.1f}.json'
        if part.exists(): es = json.loads(part.read_text(encoding='utf-8'))
        else:
            with tempfile.TemporaryDirectory() as t:
                mp3 = Path(t, 'p.mp3'); ff('-ss', a, '-t', z - a, '-i', wav, '-af', 'loudnorm=I=-16', '-b:a', '64k', mp3); m, es = ask(mp3, TRANSCRIBE, T_SCHEMA)
            save(part, es); print(f'{a:.0f}-{z:.0f}s: {len(es)} phrases via {m}', flush=True)
        rows += [{**e, 's': round(a + e['s'], 2), 'e': round(a + e['e'], 2)} for e in es]
    save(d / 'transcript.json', rows)
    (d / 'transcript.txt').write_text('\n'.join(f"[{r['s']:6.1f}-{r['e']:6.1f}] {'Q' if r['who'] == 'interviewer' else 'W'} {r['bn']}  || {r['en']}{'' if r['sure'] else '   (UNSURE)'}" for r in rows) + '\n', encoding='utf-8')
    return rows

def audit(d):
    with tempfile.TemporaryDirectory() as t:
        mp3 = Path(t, 'v.mp3'); ff('-i', d / 'assets/voice.wav', '-ar', 24000, '-b:a', '96k', mp3); m, es = ask(mp3, AUDIT, A_SCHEMA)
    save(d / 'audit.json', es); return m, es
