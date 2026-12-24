"""Shared helpers: paths, .env, ffmpeg. Standard library only."""
import json, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS, W, H, WIN_W, WIN_H = 30, 1080, 1920, 980, 900           # the torn-paper photo inside the 9:16 frame
HYPERFRAMES = 'hyperframes@0.8.159'                           # pinned: every machine renders the same way
VIDEO_EXT = {'.mp4', '.mov', '.m4v', '.mkv', '.webm', '.avi'}
MATTE_FILE = Path.home() / '.cache/hyperframes/background-removal/models/u2net_human_seg.onnx'      # where the renderer looks for it
MATTE_URL = 'https://github.com/danielgatis/rembg/releases/download/v0.0.0/u2net_human_seg.onnx'
MATTE_SHA = '01eb6a29a5c4d8edb30b56adad9bb3a2a0535338e480724a213e0acfd2d1c73c'
DEFAULT_MODELS = 'gemini-3.8-flash,gemini-3.5-flash,gemini-3.5-flash-lite'

def die(msg):
    sys.exit(f'STOP: {msg}')

def env(name, default=''):
    """.env first, then the real environment. Never print the result."""
    f = ROOT / '.env'
    if f.exists():
        for line in f.read_text(encoding='utf-8-sig').splitlines():
            k, _, v = line.partition('=')
            if k.strip() == name and v.strip().strip('"\''): return v.strip().strip('"\'')
    return os.environ.get(name, default).strip()

def gemini_key():
    k = env('GEMINI_API_KEY')
    return '' if k.lower().startswith(('paste', 'your', '<')) else k

def ff(*a):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.returncode: die('ffmpeg failed: ' + r.stderr.strip()[-600:])

def ff_log(*a):
    return subprocess.run(['ffmpeg', '-hide_banner', '-nostats', *map(str, a)], capture_output=True, text=True, encoding='utf-8', errors='replace').stderr

def probe(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)], capture_output=True, text=True, encoding='utf-8')
    if r.returncode: die(f'cannot read {path}')
    j = json.loads(r.stdout); v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    if not v: die(f'{path} has no picture')
    rot = next((abs(int(d['rotation'])) for d in v.get('side_data_list', []) if 'rotation' in d), 0)
    w, h = (v['height'], v['width']) if rot in (90, 270) else (v['width'], v['height'])
    n, d = map(int, v['r_frame_rate'].split('/'))
    return {'w': w, 'h': h, 'fps': round(n / max(d, 1), 3), 'rot': rot, 'codec': v['codec_name'], 'hdr': v.get('color_transfer') in ('smpte2084', 'arib-std-b67'),
            'dur': float(j['format']['duration']), 'audio': any(s['codec_type'] == 'audio' for s in j['streams'])}

def hyperframes(args, cwd):
    npx = shutil.which('npx') or die('Node.js is missing. Install it from https://nodejs.org, then run: python v2v.py doctor')
    return subprocess.run([npx, '-y', HYPERFRAMES, *args], cwd=cwd, capture_output=True, text=True, encoding='utf-8', errors='replace')

def slugs():
    """input videos -> {slug: path}, in name order"""
    out = {}
    for p in sorted((ROOT / 'input').iterdir()):
        if p.suffix.lower() in VIDEO_EXT:
            s = ''.join(c.lower() if c.isascii() and c.isalnum() else '-' for c in p.stem); s = '-'.join(x for x in s.split('-') if x) or 'video'
            base, i = s, 2
            while s in out: s = f'{base}-{i}'; i += 1
            out[s] = p
    return out

def work(slug):
    d = ROOT / 'work' / slug
    if slug not in slugs() and not d.exists(): die(f'no video called "{slug}". Found: {", ".join(slugs()) or "nothing in input/"}')
    d.mkdir(parents=True, exist_ok=True); return d

def load(p, hint=''):
    if not p.exists(): die(f'{p.relative_to(ROOT)} is missing. {hint}')
    try: return json.loads(p.read_text(encoding='utf-8'))
    except json.JSONDecodeError as e: die(f'{p.relative_to(ROOT)} is not valid JSON: {e}')

def save(p, data):
    p.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding='utf-8')
