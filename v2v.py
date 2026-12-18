#!/usr/bin/env python3
"""V2V video kit. One interview in, one 9:16 reel out.

  python v2v.py doctor                     check this computer, the key and the videos
  python v2v.py prep <video>               sound, contact sheets and facts about the video
  python v2v.py transcribe <video> --consent   timed Bangla + English transcript (sends the sound to Gemini)
  python v2v.py look <video> 12 80 262-284     bigger frames at these seconds, or across a stretch
  python v2v.py pauses <video> 17.8-18.3 ...   quiet moments: safe places to cut
  python v2v.py build <video>              cut picture and voice, write the graphics (reads work/<video>/reel.json)
  python v2v.py audit <video> --consent    Gemini listens to the finished voice cut and reports clipped words
  python v2v.py render <video>             the finished draft, cover, post text and check sheets
"""
import json, re, shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
for s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8', errors='replace')          # Bangla prints on Windows too
from lib import compose as C, cut as K, gemini as G
from lib.util import FPS, ROOT, HYPERFRAMES, die, env, ff, ff_log, gemini_key, hyperframes, load, probe, save, slugs, work

def doctor(*_):
    ok = True
    def row(good, what, fix=''):
        nonlocal ok; ok &= bool(good); print(('  ok    ' if good else '  MISS  ') + what + ('' if good else f'  ->  {fix}'))
    print('Programs'); row(sys.version_info >= (3, 9), f'Python {sys.version.split()[0]}', 'install Python 3.9 or newer from https://python.org')
    for t in ('ffmpeg', 'ffprobe'): row(shutil.which(t), t, 'Windows: winget install Gyan.FFmpeg | Mac: brew install ffmpeg | Linux: sudo apt install ffmpeg. Then open a new terminal')
    n = shutil.which('node'); v = subprocess.run([n, '--version'], capture_output=True, text=True).stdout.strip() if n else ''
    row(n and int(re.sub(r'\D.*', '', v.lstrip('v')) or 0) >= 22, f'Node.js {v}', 'install Node.js 22 or newer from https://nodejs.org')
    if n and shutil.which('npx'): row(hyperframes(['--version'], ROOT).returncode == 0, f'renderer ({HYPERFRAMES}; downloads itself the first time)', 'check the internet connection and run doctor again')
    print('Gemini key'); row(gemini_key(), '.env has a key', 'copy .env.example to .env and paste the key after GEMINI_API_KEY= (docs/GEMINI_KEY.md)')
    row(env('GEMINI_BILLING').lower() in ('yes', 'true', '1'), 'GEMINI_BILLING=yes (billing is on for this key)', 'a free key must not be used for personal stories; see docs/GEMINI_KEY.md')
    print('Bangla font')
    own = list((ROOT / 'fonts').glob('*.[tow][tof]*')); dirs = [Path('C:/Windows/Fonts'), Path('/System/Library/Fonts'), Path('/Library/Fonts'), Path('/usr/share/fonts'), Path.home() / '.fonts', Path.home() / '.local/share/fonts', Path.home() / 'Library/Fonts']
    hit = own or [f for x in dirs if x.exists() for f in x.rglob('*') if re.search(r'nirmala|bengali|kohinoorbangla|bangla sangam|bangla mn', f.name, re.I)][:1]
    row(hit, 'Bangla font: ' + (hit[0].name if hit else 'none'), 'put a Regular and a Bold Bangla .ttf in fonts/ (fonts/README.md)')
    print('Videos'); vs = slugs(); row(vs, f'{len(vs)} in input/', 'put interview videos in the input folder'); [print(f'          {s}   ({p.name})') for s, p in vs.items()]
    print('\nReady.' if ok else '\nFix the MISS lines, then run doctor again.'); sys.exit(0 if ok else 1)

def prep(slug, *_):
    d = work(slug); src = slugs().get(slug) or die('put the video in input/'); i = probe(src)
    if not i['audio']: die(f'{src.name} has no sound')
    use = src
    if i['rot'] or i['hdr'] or i['codec'] != 'h264' or abs(i['fps'] - FPS) > .01 or max(i['w'], i['h']) > 1920:      # one clean 30 fps copy, so every time in reel.json means the same frame
        use = d / 'source.mp4'; tone = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,' if i['hdr'] else ''
        if tone and ' zscale ' not in subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout: tone = ''; print('NOTE this video is HDR and this FFmpeg cannot convert it properly: colours may look washed out. Film with HDR off, or install a full FFmpeg build.')
        if not use.exists(): print('making a 30 fps working copy...', flush=True); ff('-i', src, '-vf', f"{tone}scale='min(1920,iw)':'min(1920,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,fps={FPS},format=yuv420p", '-c:v', 'libx264', '-crf', 14, '-g', 30, '-c:a', 'aac', '-b:a', '256k', use)
        i = probe(use)
    ff('-i', use, '-vn', '-ac', 1, '-ar', 16000, d / 'audio.wav')
    save(d / 'info.json', {'source': use.relative_to(ROOT).as_posix(), 'file': src.name, 'w': i['w'], 'h': i['h'], 'dur': round(i['dur'], 2)})
    n = 24; cols = 6 if i['w'] >= i['h'] else 8; ff('-i', use, '-vf', f"fps={n}/{i['dur']:.3f},scale={1800 // cols}:-2,tile={cols}x{n // cols}:padding=4", '-frames:v', 1, d / 'sheet.jpg')
    cuts = re.findall(r'pts_time:([\d.]+)', ff_log('-i', use, '-vf', "select='gt(scene,0.12)',showinfo", '-an', '-f', 'null', '-')); loud = re.findall(r'I:\s+(-?[\d.]+) LUFS', ff_log('-i', use, '-af', 'ebur128', '-f', 'null', '-'))
    print(f"{slug}: {src.name}, {i['w']}x{i['h']}, {i['dur']:.1f}s, sound {loud[-1] if loud else '?'} LUFS\nsheet: work/{slug}/sheet.jpg ({n} frames, one every {i['dur'] / n:.1f}s)\nvisible cuts at: {' '.join(f'{float(c):.2f}' for c in cuts) or 'none'}")

def consent(flags):
    if '--consent' not in flags: die('this sends the interview sound to Google Gemini. Ask the user whether everyone in it (and a guardian for anyone under 18) has agreed, then run it again with --consent.')
    if env('GEMINI_BILLING').lower() not in ('yes', 'true', '1'): die("Google's terms say not to send personal information through a free Gemini key, and people may read what is sent there. Turn on billing for the key, then set GEMINI_BILLING=yes in .env (docs/GEMINI_KEY.md).")

def transcribe(slug, *flags):
    consent(flags); d = work(slug); load(d / 'info.json', 'Run prep first.'); rows = G.transcribe(d)
    print(f"{len(rows)} phrases, {sum(not r['sure'] for r in rows)} unsure -> work/{slug}/transcript.txt")

def look(slug, *ts):
    d = work(slug); i = load(d / 'info.json', 'Run prep first.'); src = ROOT / i['source']; L = d / 'look'; shutil.rmtree(L, ignore_errors=True); L.mkdir(); k = 0
    for t in ts:
        a, _, b = t.partition('-'); a = float(a); times = [a] if not b else [a + (float(b) - a) * j / 15 for j in range(16)]
        for x in times: ff('-ss', f'{min(x, i["dur"] - .1):.3f}', '-i', src, '-frames:v', 1, '-vf', f"scale=480:-2", L / f'{k:03d}.png'); k += 1
    cols = min(4, k); ff('-start_number', 0, '-i', L / '%03d.png', '-vf', f'tile={cols}x{-(-k // cols)}:padding=4', '-frames:v', 1, d / 'look.jpg'); print(f'work/{slug}/look.jpg: {k} frames, left to right. Full picture is {i["w"]}x{i["h"]}; each tile is 480 wide, so multiply x and y by {i["w"] / 480:.2f}')

def pauses(slug, *rs):
    d = work(slug)
    for r in rs: a, _, b = r.partition('-'); print(f'{r}:  ' + '  '.join(f'{t:.2f}s ({v} dB)' for v, t in K.pauses(d / 'audio.wav', float(a), float(b))))

def build(slug, *_):
    d = work(slug); c = K.cut(d); warn = C.compose(d); print(f"speech {c['speech']:.1f}s + end card = {c['total']:.1f}s"); [print(f"  {s['t']:6.2f}s  {s['d']:5.2f}s  {s['id']}") for s in c['segs']]
    if not 20 <= c['speech'] <= 60: warn.append(f"speech is {c['speech']:.0f}s; 30 to 45 s works best")
    r = hyperframes(['lint'], d); bad = [l for l in (r.stdout + r.stderr).splitlines() if '✗' in l]; [print('  LINT ' + l.strip()) for l in bad]; [print('  NOTE ' + w) for w in warn]
    if bad: die('fix the LINT lines before rendering')

def audit(slug, *flags):
    consent(flags); d = work(slug); (d / 'assets/voice.wav').exists() or die('run build first'); m, es = G.audit(d); print(f'checked by {m}')
    for x in es: print(f"{x['s']:5.1f}-{x['e']:5.1f}  {x['bn']} || {x['en']}" + (f"   !! {x['problem']}" if x['problem'] else ''))

def render(slug, *_):
    d = work(slug); cutd = load(d / 'cut.json', 'Run build first.'); reel = load(d / 'reel.json'); print('rendering, this takes a few minutes...', flush=True); pic = d / 'picture.mp4'; pic.unlink(missing_ok=True)
    r = hyperframes(['render', '-o', 'picture.mp4'], d)
    if not pic.exists(): die('the render failed:\n' + (r.stdout + r.stderr)[-1500:])
    O = ROOT / 'output' / slug; O.mkdir(parents=True, exist_ok=True); out = O / f'{slug}_DRAFT.mp4'; sfx = json.loads((d / 'sfx.json').read_text()); ins = []; fs = ['[0]aformat=channel_layouts=stereo[v]']
    for j, (n, t, db) in enumerate(sfx, 1):
        f = ROOT / 'sounds' / f'{n}.wav'; f.exists() or die(f'no sound called {n}'); ins += ['-i', f]; fs.append(f'[{j}]aformat=channel_layouts=stereo,volume={db}dB,adelay={round(t * 1000)}:all=1[s{j}]')
    ff('-i', d / 'assets/voice.wav', *ins, '-filter_complex', ';'.join(fs) + ';[v]' + ''.join(f'[s{j}]' for j in range(1, len(sfx) + 1)) + f'amix=inputs={len(sfx) + 1}:duration=first:normalize=0[o]', '-map', '[o]', '-ar', 48000, d / 'assets/mix.wav')
    log = ff_log('-i', d / 'assets/mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9:print_format=json', '-f', 'null', '-'); m = json.loads(log[log.rindex('{'):log.rindex('}') + 1])
    ff('-i', d / 'assets/mix.wav', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', 48000, d / 'assets/master.wav')
    ff('-i', pic, '-i', d / 'assets/master.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-crf', 17, '-maxrate', '12M', '-bufsize', '24M', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-r', FPS, '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out)
    ff('-i', out, '-frames:v', 1, '-q:v', 2, O / f'{slug}_cover.jpg')
    if reel.get('post'): (O / f'{slug}_post.txt').write_text(reel['post'].rstrip() + '\n\n' + reel.get('hashtags', load(ROOT / 'brand/brand.json').get('hashtags', '')) + '\n', encoding='utf-8')
    total = round(cutd['total'] * FPS); starts = [round(s['t'] * FPS) for s in cutd['segs'][1:]] + [round(cutd['speech'] * FPS)]
    def sheet(frames, name, cols):
        fr = sorted({min(max(0, f), total - 1) for f in frames}); sel = '+'.join(rf'eq(n\,{f})' for f in fr); ff('-i', out, '-vf', f'select={sel},scale=250:-2,crop=250:365:0:45,tile={cols}x{-(-len(fr) // cols)}:padding=4', '-fps_mode', 'passthrough', '-frames:v', 1, d / name)
    sheet([0] + [x for s in starts for x in (s - 1, s, s + 2)], 'check_cuts.jpg', 8); sheet(range(0, total, max(1, total // 40)), 'check_all.jpg', 8)
    log = ff_log('-i', out, '-af', 'ebur128=peak=true', '-vf', 'blackdetect=d=0.1:pix_th=0.05', '-f', 'null', '-'); i = probe(out); black = re.findall(r'black_start:([\d.]+)', log)
    print(f"{i['w']}x{i['h']}, {i['dur']:.1f}s, {out.stat().st_size / 1e6:.0f} MB, loudness {re.findall(r'I:\s+(-?[\d.]+) LUFS', log)[-1]} LUFS (target -14), peak {re.findall(r'Peak:\s+(-?[\d.]+)', log)[-1]} dBFS" + (f', BLACK at {black}' if black else ''))
    print(f'look at these before showing the user:\n  work/{slug}/check_cuts.jpg  (the frame before, on and after every cut)\n  work/{slug}/check_all.jpg   (the whole reel)\nfiles: ' + ', '.join(p.relative_to(ROOT).as_posix() for p in sorted(O.iterdir())))

CMDS = {f.__name__: f for f in (doctor, prep, transcribe, look, pauses, build, audit, render)}
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in CMDS: sys.exit(__doc__)
    if a[0] != 'doctor' and len(a) < 2: die(f'which video? Found: {", ".join(slugs()) or "nothing in input/"}')
    CMDS[a[0]](*a[1:])
