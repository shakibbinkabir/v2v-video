"""The reel's sound: clean the voice, level it, add natural sound and paper sounds, master, and measure all of it.
Nothing here decides how much to clean. reel.json says so, line by line; the v2v-sound skill explains how to choose."""
import json, math, shutil, subprocess, tempfile
from pathlib import Path
from .cut import db, rms, samples
from .util import ROOT, die, ff, ff_log, load

FILTER = 'highpass=f=80'                    # when reel.json gives no filter: only remove rumble below any voice
SPEECH = -17                                # dBFS: every line's loud part is brought here, so nobody is louder than anybody else

def tool():
    """DeepFilterNet's own program, wherever the set-up step put it"""
    for p in (Path.home() / '.cache/v2v/deep-filter.exe', Path.home() / '.cache/v2v/deep-filter'):
        if p.exists(): return p
    return shutil.which('deep-filter')

def sources(d):
    """the whole interview, as recorded and with all noise removed. Cleaned in one go, so the tool hears the room first."""
    raw, clean = d / 'raw48.wav', d / 'clean48.wav'; src = ROOT / load(d / 'info.json', 'Run prep first.')['source']
    if not raw.exists(): ff('-i', src, '-vn', '-ac', 1, '-ar', 48000, '-c:a', 'pcm_s16le', raw)
    if not clean.exists() and tool():
        print('  cleaning the whole interview (once)...', flush=True)
        with tempfile.TemporaryDirectory() as t:
            r = subprocess.run([str(tool()), '-D', '-o', t, str(raw)], capture_output=True, text=True, errors='replace'); f = Path(t, raw.name)
            if r.returncode or not f.exists(): die('the noise remover failed: ' + (r.stderr or r.stdout)[-400:])
            shutil.copy(f, clean)
    return raw, clean

def settings(reel, sg): return {'denoise': 0, 'filter': FILTER, **reel.get('sound', {}), **sg.get('sound', {})}

def voice(d, reel, c):
    """assets/voice.wav: every line cleaned as reel.json asks, equally loud, exactly on the cut"""
    raw, clean = sources(d); S = d / 'parts'; S.mkdir(exist_ok=True); names = []; at = {x['id']: x for x in c['segs']}
    for sg in reel['segments']:
        o = settings(reel, sg); k = sg['id']; dur = at[k]['d']; w, f = S / f'{k}_clean.wav', S / f'{k}.wav'; n = min(100, max(0, o['denoise'])); g = 10 ** (-n / 20); cut = ['-ss', f"{sg['in']:.4f}", '-t', f'{dur:.4f}']
        if n and not clean.exists(): die(f'segment {k} asks for denoise, but the noise remover is not installed. See "Set up" in .claude/skills/v2v-sound/SKILL.md')
        if n: ff(*cut, '-i', clean, *cut, '-i', raw, '-filter_complex', f'[0]volume={1 - g:.5f}[a];[1]volume={g:.5f}[b];[a][b]amix=2:normalize=0,{o["filter"]}', w)
        else: ff(*cut, '-i', raw, '-af', o['filter'], w)
        s, _ = samples(w); b = sorted(rms(s[i:i + 960]) for i in range(0, len(s) - 960, 960)); loud = b[int(len(b) * .6):] or [1]; gain = max(-12, min(30, SPEECH - db(sum(loud) / len(loud))))
        ff('-i', w, '-af', f'volume={gain:.2f}dB,acompressor=threshold=-18dB:ratio=2:attack=10:release=150,alimiter=limit=0.85:level=0,afade=t=in:d=0.03,afade=t=out:st={dur - .04:.4f}:d=0.04,apad,atrim=0:{dur:.5f}', f); names.append(f)
    tail = c['total'] - c['speech']; ff('-f', 'lavfi', '-t', f'{tail:.4f}', '-i', 'anullsrc=r=48000:cl=mono', S / 'tail.wav')
    (S / 'a.txt').write_text(''.join(f"file '{f.name}'\n" for f in names + [S / 'tail.wav']), encoding='utf-8'); ff('-f', 'concat', '-safe', 0, '-i', S / 'a.txt', '-c:a', 'pcm_s16le', d / 'assets/voice.wav')

def mix(d, reel, c):
    """voice + natural sound + paper sounds -> assets/master.wav at -14 LUFS"""
    A = d / 'assets'; start = {x['id']: x['t'] for x in c['segs']} | {'end': c['speech']}; raw = d / 'raw48.wav'; T = c['total']; ins = []; fs = []
    when = lambda x: start[x['at'][0]] + (x['at'][1] if len(x['at']) > 1 else 0) if x['at'][0] in start else die(f'sound at "{x["at"][0]}": no such segment (or use "end")')
    for a in reel.get('ambience', []):                                       # real sound from the interview, played forwards then backwards so the loop has no seam
        t, n, L = when(a), a['for'], a['to'] - a['from']; fade = min(.35, n / 3); j = len(ins) // 2; p = d / 'parts' / f'amb{j}.wav'
        if L < 1: die('ambience needs at least 1 second of source')
        ff('-ss', a['from'], '-t', L, '-i', raw, '-af', a.get('filter', 'highpass=f=120,lowpass=f=7000'), p); s, _ = samples(p); lift = a['db'] - db(rms(s))
        ins += ['-i', p]; fs.append(('amb', f"asplit[p{j}][q{j}];[q{j}]areverse[r{j}];[p{j}][r{j}]concat=n=2:v=0:a=1,aloop=-1:size={int(L * 96000)},atrim=0:{n},volume={lift:.2f}dB,afade=t=in:d={fade:.2f},afade=t=out:st={n - fade:.3f}:d={fade:.2f},adelay={round(t * 1000)}:all=1"))
    for x in reel.get('sfx', [{'sound': 'paper-flip', 'at': ['end', 0], 'db': -16}]):
        f = ROOT / 'sounds' / f"{x['sound']}.wav"; f.exists() or die(f"no sound called {x['sound']}"); ins += ['-i', f]; fs.append(('sfx', f"aformat=channel_layouts=mono,asetrate={round(48000 * x.get('pitch', 1))},aresample=48000,volume={x.get('db', -20)}dB,adelay={max(0, round((when(x) - x.get('lead', 0)) * 1000))}:all=1"))
    for bus in ('amb', 'sfx'):                                               # one file per kind, so each can be measured on its own
        ks = [i for i, (b, _) in enumerate(fs) if b == bus]
        if ks: ff(*ins, '-filter_complex', ';'.join(f'[{i}]{fs[i][1]}[o{i}]' for i in ks) + ';' + ''.join(f'[o{i}]' for i in ks) + f'amix={len(ks)}:normalize=0:duration=longest,apad,atrim=0:{T}[o]', '-map', '[o]', '-ar', 48000, A / f'{bus}.wav')
        else: ff('-f', 'lavfi', '-t', T, '-i', 'anullsrc=r=48000:cl=mono', A / f'{bus}.wav')
    ff('-i', A / 'voice.wav', '-i', A / 'amb.wav', '-i', A / 'sfx.wav', '-filter_complex', 'amix=3:normalize=0:duration=first,aformat=channel_layouts=stereo', '-ar', 48000, A / 'mix.wav')
    N = 'loudnorm=I=-14:TP=-1.5:LRA=9'; log = ff_log('-i', A / 'mix.wav', '-af', N + ':print_format=json', '-f', 'null', '-'); m = json.loads(log[log.rindex('{'):log.rindex('}') + 1])
    ff('-i', A / 'mix.wav', '-af', f"{N}:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', 48000, A / 'master.wav')

def levels(s, a, n):
    """(speech, noise) in dBFS for a stretch: its loud moments, and the quiet between the words"""
    x = s[int(a * 48000):int((a + n) * 48000)]; b = sorted(db(rms(x[i:i + 1200])) for i in range(0, len(x) - 1200, 600)); at = lambda p: b[min(len(b) - 1, int(len(b) * p))]
    return (at(.9), at(.08)) if b else (-99, -99)

def report(d, reel, c):
    """what was recorded, what removing all noise would leave, and what is in the reel now"""
    raw, clean = sources(d); R = samples(raw)[0]; X = samples(clean)[0] if clean.exists() else None; A = d / 'assets'; V, B, F = (samples(A / f'{n}.wav')[0] if c and (A / f'{n}.wav').exists() else None for n in ('voice', 'amb', 'sfx')); at = {x['id']: x for x in (c or {}).get('segs', [])}
    print('dBFS. "noise" is the quiet between words; "gap" is how far the voice stands above it.\n\nline        recorded             fully cleaned        in the reel now      denoise\n            speech noise  gap    speech noise  gap    speech noise  gap'); left = []
    for sg in reel['segments']:
        k = sg['id']; n = sg['out'] - sg['in']; cols = [levels(R, sg['in'], n), levels(X, sg['in'], n) if X else None, levels(V, at[k]['t'] + .04, at[k]['d'] - .08) if V and k in at else None]
        print(f'{k:12}' + '  '.join(f'{v[0]:6.0f} {v[1]:5.0f} {v[0] - v[1]:4.0f}  ' if v else ' ' * 19 for v in cols) + f"  {settings(reel, sg)['denoise']}")
        if cols[2]: left.append((k, cols[2][1]))
    if left: lo, hi = min(left, key=lambda x: x[1]), max(left, key=lambda x: x[1]); print(f'\nnoise left in the reel: {hi[1]:.0f} dB at its worst ({hi[0]}), {lo[1]:.0f} dB at its best ({lo[0]})')
    for name, s, plan in (('natural sound', B, reel.get('ambience', [])), ('paper sounds', F, reel.get('sfx', []))):
        for x in plan if s else []:
            k = x['at'][0]; t = (at[k]['t'] if k in at else c['speech']) + (x['at'][1] if len(x['at']) > 1 else 0); n = x.get('for', .5); w = s[int(t * 48000):int((t + n) * 48000)]; v = levels(V, t, max(n, 1))[0]
            q = db(rms(w)) if name[0] == 'n' else db(max(map(abs, w), default=1)); print(f"{name}: {t:5.1f}s {x.get('sound', '')} {'level' if name[0] == 'n' else 'peak'} {q:.0f} dB" + (f', voice {v:.0f} dB' if v > -60 else ', no voice here'))
    if (A / 'master.wav').exists(): ff('-i', A / 'master.wav', '-lavfi', 'showspectrumpic=s=1600x500:legend=1:scale=log:drange=80:stop=12000', '-frames:v', 1, d / 'check_sound.png'); print(f'\npicture of the sound: work/{d.name}/check_sound.png')
