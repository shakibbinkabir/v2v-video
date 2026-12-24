"""reel.json + cut.json -> index.html: the torn-paper poster, with her talking in it."""
import html, json, math, random, shutil
from pathlib import Path
from .icons import ICONS
from .util import FPS, ROOT, WIN_H, WIN_W, die, load

EPS = .002                                  # graphics change 2 ms before the frame, so they always change with the picture
HEAD_Y, ZOOM = 688, 1.12                     # where the top of her head sits, and her final size
def rich(s): return html.escape(s).replace('*', '').replace('|', '<br>')

def torn(w, h, seed, rough=5, step=13, notch=False):
    """a torn paper edge as a CSS polygon; the same seed always tears the same way"""
    r = random.Random(seed); pts = []; j = lambda: r.uniform(0, rough) + (r.random() < .12) * r.uniform(0, rough)
    corners = [(0, 0), (w, 0), (w, h * .8), (w * .76, h * .8), (w * .76, h), (0, h)] if notch else [(0, 0), (w, 0), (w, h), (0, h)]
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        d = math.hypot(x1 - x0, y1 - y0); nx, ny = -(y1 - y0) / d, (x1 - x0) / d; n = max(2, int(d / step))
        for i in range(n):
            k = j(); t = i / n; pts.append(f'{x0 + (x1 - x0) * t + nx * k:.1f}px {y0 + (y1 - y0) * t + ny * k:.1f}px')
    return f'polygon({",".join(pts)})'

def frame(f): return f'{math.floor(f / FPS * 1e6) / 1e6:.6f}'      # truncated, so the renderer never shows a clip one frame late

def compose(d):
    reel, C = load(d / 'reel.json'), load(d / 'cut.json', 'Run build.'); B = load(ROOT / 'brand/brand.json'); c = B['colors']; e = html.escape; A = d / 'assets'
    S = {x['id']: x for x in C['segs']}; T = C['total']; END = round(C['speech'] - EPS, 3); warn = []; js = []; stickers = []; vids = {'photo': '', 'her': ''}
    at = lambda k, off=0: max(0, round(S[k]['t'] + off - EPS, 3)); fin = lambda k: round(S[k]['t'] + S[k]['d'] - EPS, 3)
    # photos play inside the torn frame; she stands in front of it
    for i, p in enumerate(C['pics']):
        kind = 'photo' if 'photo' in p else 'her'; place = ''
        if kind == 'her': p = {**p, **{x: round(p[x] * ZOOM) for x in ('w', 'h', 'top')}}
        if kind == 'her': place = f'left:{1080 - p["w"] + 8}px;top:{HEAD_Y - p["top"]}px;width:{p["w"]}px;height:{p["h"]}px'
        if kind == 'her' and HEAD_Y - p['top'] + p['h'] < 1560: warn.append('her cut-out ends above the bottom paper: use a taller crop')
        vids[kind] += f'<video id="v{i}" src="assets/{p[kind]}" style="{place}" data-start="{frame(p["f"])}" data-duration="{frame(p["n"])}" data-media-start="0" data-track-index="{1 if kind == "photo" else 2}" muted playsinline></video>'
    # the note: one caption at a time, each until the next one
    marks = sorted([(at(s['id'], x.get('at', 0)), x) for s in reel['segments'] for x in s.get('captions', [])], key=lambda m: m[0]); caps = ''
    for i, (a, x) in enumerate(marks):
        b = marks[i + 1][0] if i + 1 < len(marks) else END; lines = x['bn'].replace('*', '').split('|')
        if len(lines) > 2 or max(map(len, lines)) > 28: warn.append(f'caption may not fit the note (two lines of about 24 characters): {x["bn"]}')
        if len(x.get('en', '')) > 84: warn.append(f'English line is too long: {x["en"]}')
        if b - a < .8: warn.append(f'caption is on screen for only {b - a:.1f}s: {x["bn"]}')
        caps += f'<div class="cap" id="c{i}"><div class="bn">{rich(x["bn"])}</div><div class="en">{e(x.get("en", ""))}</div></div>'; js.append(f'show("#c{i}",{a},{b},{i});')
    for i, s in enumerate(reel['segments']):
        k, g = s['id'], s.get('graphic') or {}; kind = g.get('type'); a, b = at(k), fin(k); q = f'#g{i}'
        if not kind: continue
        if kind == 'icon':
            ps = g.get('paths') or ICONS.get(g.get('icon')) or die(f'segment {k}: unknown icon. Use {", ".join(ICONS)}, or give "paths"')
            line = lambda col, w: ''.join(f'<path class="draw" pathLength="1" d="{e(p.lstrip("*"))}" stroke="{col or (c["accent"] if p[0] == "*" else c["ink"])}" stroke-width="{w}"/>' for p in ps)
            stickers.append(f'<svg class="icon" id="g{i}" viewBox="-14 -14 228 228" fill="none" stroke-linecap="round" stroke-linejoin="round"><g>{line("#fff", 30)}</g><g>{line("", 9)}</g></svg>'); step = min(.4, 1.2 / len(ps)); js.append(f'draw("{q} g:first-child .draw",{round(a + .15, 3)},.55,{step:.2f});draw("{q} g:last-child .draw",{round(a + .15, 3)},.55,{step:.2f});')
        elif kind == 'stack':
            n = g.get('count', 5); gap = min(.45, (S[k]['d'] - .8) / n)
            stickers.append(f'<div class="stack" id="g{i}"><h2 style="clip-path:{torn(250, 130, i)}">{e(g["label"])}</h2>' + ''.join(f'<div class="brick" id="g{i}b{j}" style="bottom:{j * 60}px;left:{(j * 37) % 17}px;clip-path:{torn(250, 54, i * 10 + j, 4, 11)}"></div>' for j in range(n)) + '</div>')
            for j in range(n): js.append(f'ft("{q}b{j}",{{y:-50,autoAlpha:0}},{{y:0,autoAlpha:1,duration:.2,ease:"steps(3)"}},{round(a + .35 + j * gap, 3)});')
        else: die(f'segment {k}: unknown graphic "{kind}". Use icon or stack')
        js.append(f'on("{q}",{a},{b});wiggle("{q}",{a},{b});')
    # the red strap names whoever is speaking: her, unless a segment has its own "strap"
    straps = f'<div class="strap" id="s">{e(reel["name"])}</div>'
    for i, s in enumerate(reel['segments']):
        if s.get('strap'): straps += f'<div class="strap" id="s{i}">{e(s["strap"])}</div>'; js.append(f'on("#s{i}",{at(s["id"])},{fin(s["id"])});tl.set("#s",{{autoAlpha:0}},{at(s["id"])});tl.set("#s",{{autoAlpha:1}},{fin(s["id"])});')
    for f in ('logo', 'partner_logo'): shutil.copy(ROOT / 'brand' / B[f], A / B[f])
    shutil.copy(ROOT / 'brand/paper.jpg', A / 'paper.jpg'); [shutil.copy(f, A / f.name) for f in (ROOT / 'fonts').glob('*.ttf')]
    css = (Path(__file__).parent / 'style.css').read_text(encoding='utf-8'); E = B['end']
    for k, v in {**c, 'torn-out': torn(WIN_W + 28, WIN_H + 28, 1, 9), 'torn-in': torn(WIN_W, WIN_H, 2, 7), 'note-out': torn(690, 330, 3, 8, 12, True), 'note-in': torn(668, 308, 4, 6, 12, True), 'floor': torn(1140, 420, 5, 12, 14), 'strap-t': torn(1000, 86, 6, 2, 30)}.items(): css = css.replace(f'var(--{k})', v)
    logos = f'<img class="v2v" src="assets/{e(B["logo"])}"><img class="partner" src="assets/{e(B["partner_logo"])}">'; run = (Path(__file__).parent / 'runtime.js').read_text(encoding='utf-8')
    (d / 'index.html').write_text(f'''<!doctype html><html lang="bn"><head><meta charset="utf-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{T}" data-fps="30">
<div id="photo"><div class="edge"></div><div class="in"><img src="assets/halftone.png">{vids['photo']}</div></div>
<div id="stickers">{''.join(stickers)}</div><div id="her">{vids['her']}</div>
<div id="floor"><div></div></div>{straps}
<div id="note"><div class="out"></div><div class="in"></div>{caps}</div>{logos}
<div id="end">{logos}<p class="cr">{rich(reel.get('credit', E['credit']))}</p><p class="by">{e(E['partner'])}: {e(B['partner_name'])}</p><b>{e(E['cta'])}</b></div>
</div><script>
const TOTAL={T},END={END};
{run}
{chr(10).join(js)}
window.__timelines["main"]=tl;
</script></body></html>''', encoding='utf-8')
    sfx = [[x['sound'], at(*x['at']), x.get('db', -17)] for x in reel['sfx']] if 'sfx' in reel else [['paper-flip', END, -16]]
    (d / 'sfx.json').write_text(json.dumps(sfx), encoding='utf-8')
    for f in ('post', 'story'):
        if not reel.get(f): warn.append(f'reel.json has no "{f}" text yet')
    if reel.get('post') and 'plan international' not in reel['post'].lower(): warn.append('the post text must mention Plan International Bangladesh')
    return warn
