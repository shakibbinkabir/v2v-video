"""reel.json + cut.json -> index.html: captions, title, name strap, graphics, voice bars, end card."""
import html, json, re, shutil
from pathlib import Path
from .icons import ICONS, goods
from .util import ROOT, WIN_H, die, load

EPS = .002            # graphics change 2 ms before the frame, so they always change with the picture, never a frame late
def rich(s):          # "*word*" = accent colour, "|" = new line
    return re.sub(r'\*(.+?)\*', r'<b>\1</b>', html.escape(s)).replace('|', '<br>')

def faces():
    fs = sorted((ROOT / 'fonts').glob('*.[tow][tof]*')); out = []
    for wght, words, loc in ((400, ('regular',), ('Nirmala UI', 'Noto Sans Bengali', 'Kohinoor Bangla', 'Bangla Sangam MN', 'Vrinda')),
                             ('600 900', ('bold',), ('Nirmala UI Bold', 'NirmalaUI-Bold', 'Noto Sans Bengali Bold', 'NotoSansBengali-Bold', 'Kohinoor Bangla Bold', 'KohinoorBangla-Bold', 'Bangla Sangam MN Bold', 'Vrinda Bold'))):
        own = next((f for f in fs if any(w in f.stem.lower() for w in words)), None)
        src = ([f'url("assets/{own.name}")'] if own else []) + [f'local("{n}")' for n in loc]
        out.append(f'@font-face{{font-family:"V2V Bangla";font-weight:{wght};src:{",".join(src)}}}')
    return ''.join(out), fs

def compose(d):
    reel, C = load(d / 'reel.json'), load(d / 'cut.json', 'Run build.'); B = load(ROOT / 'brand/brand.json'); c = B['colors']; e = html.escape
    S = {x['id']: x for x in C['segs']}; T = C['total']; END = round(C['speech'] - EPS, 3)
    def at(k, off=0):
        if k not in S: die(f'reel.json points to a segment "{k}" that does not exist')
        return max(0, round(S[k]['t'] + off - EPS, 3))
    fin = lambda k: round(S[k]['t'] + S[k]['d'] - EPS, 3)
    body, js, warn = [], [], []
    on = lambda sel, a, b: js.append(f'on("{sel}",{a},{b});')
    ft = lambda sel, f, t, a: js.append(f'ft("{sel}",{f},{t},{a});')
    # captions: each stays until the next one, a big-text graphic, or the end of the speech
    marks = sorted([(at(s['id'], x.get('at', 0)), x) for s in reel['segments'] for x in s.get('captions', [])] + [(at(s['id']), None) for s in reel['segments'] if s.get('graphic', {}).get('type') == 'bigtext'], key=lambda m: m[0]); caps = ''
    for i, (a, x) in enumerate(marks):
        if not x: continue
        b = marks[i + 1][0] if i + 1 < len(marks) else END
        if x['bn'].count('|') > 1 or max(len(l.replace('*', '')) for l in x['bn'].split('|')) > 27: warn.append(f'caption may wrap to three lines, split it with "|": {x["bn"]}')
        if b - a < .8: warn.append(f'caption is on screen for only {b - a:.1f}s: {x["bn"]}')
        caps += f'<div class="cap" id="c{i}"><div class="bn">{rich(x["bn"])}</div><div class="en">{e(x.get("en", ""))}</div></div>'; js.append(f'show("#c{i}",{a},{b});')
    if reel.get('hook'):
        h = reel['hook']; body.append('<div id="hook">' + ''.join(f'<span>{e(l)}</span>' for l in h['lines']) + '</div>'); js.append(f'tl.set("#hook",{{autoAlpha:0}},{h.get("until", 2.9)});')
    if reel.get('name'):
        n = reel['name']; a, b = at(*n['from']), at(*n['to'])
        if reel.get('hook') and a < reel['hook'].get('until', 2.9): die(f"the name strap starts at {a:.1f}s, on top of the opening title (until {reel['hook'].get('until', 2.9)}s). Start it later")
        if b <= a: die('name: "to" must be after "from"')
        for s in reel['segments']:
            if s.get('graphic') and at(s['id']) < b and fin(s['id']) > a: warn.append(f"the name strap is on screen during the graphic in \"{s['id']}\"; they may overlap")
        body.append(f'<div id="low"><h2>{e(n["title"])}</h2><p>{e(n["sub"])}</p></div>'); on('#low', a, b); ft('#low', '{xPercent:-100}', '{xPercent:0,duration:.45,ease:"power3.out"}', a)
    sfx = []
    for i, s in enumerate(reel['segments']):
        k, g = s['id'], s.get('graphic') or {}; kind = g.get('type'); a, b = at(k), fin(k); q = f'#g{i}'
        if s.get('shade') or kind in ('stack', 'icon'): body.insert(0, f'<div class="shade" id="s{i}"></div>'); on(f'#s{i}', a, b)
        if kind == 'route':
            items = [goods(n, c) or die(f'unknown item "{n}". Use: bangles, ribbon, {", ".join(ICONS)}') for n in g.get('items', ['bangles'])]; x = (1080 - sum(w for w, _, _ in items) - 10 * (len(items) - 1)) / 2; row = ''
            for w, _, svg in items: row += f'<g transform="translate({x:.0f} 105)">{svg}</g>'; x += w + 10
            hut = ''.join(f'<path class="hut" d="M{x} {y} h120 v-70 l-60 -52 -60 52z"/>' for x, y in ((60, 560), (462, 520), (900, 470)))
            body.append(f'<div class="panel" id="g{i}"><svg viewBox="0 0 1080 {WIN_H}" fill="none" stroke-linecap="round" stroke-linejoin="round">{row}<path class="way" pathLength="1" d="M90 640 C 260 480 330 760 520 600 S 780 420 990 560" stroke="{c["ink"]}" stroke-width="10"/><g stroke="{c["ink"]}" stroke-width="9" fill="#fff">{hut}</g><circle class="dot" r="22" fill="{c["accent"]}"/></svg></div>')
            d1 = max(.8, min(1.25, S[k]['d'] - 1.45)); on(q, a, b); ft(q, '{yPercent:100}', '{yPercent:0,duration:.32,ease:"power3.out"}', a)
            if 'class="pop"' in row: ft(q + ' .pop', '{scale:0,transformOrigin:"50% 50%"}', '{scale:1,duration:.4,stagger:.12,ease:"back.out(1.6)"}', round(a + .3, 3))
            if 'class="draw"' in row: js.append(f'draw("{q} .draw",{round(a + (.75 if "pop" in row else .3), 3)},.6,.08);')
            js.append(f'draw("{q} .way",{round(a + 1.25, 3)},{d1:.2f},0);travel("{q}",{round(a + 1.25, 3)},{d1:.2f});'); ft(q + ' .hut', '{scale:0,transformOrigin:"50% 100%"}', f'{{scale:1,duration:.3,stagger:{d1 / 3:.2f},ease:"back.out(1.5)"}}', round(a + 1.2, 3)); sfx.append(['paper-flip', a, -15])
        elif kind == 'stack':
            n = g.get('count', 6); body.append(f'<div class="stack" id="g{i}"><h2>{e(g["label"])}</h2>' + ''.join(f'<div class="brick" id="g{i}b{j}" style="bottom:{j * 74}px;opacity:{1 - .1 * (n - 1 - j):.1f}"></div>' for j in range(n)) + '</div>'); on(q, a, b); gap = min(.42, (S[k]['d'] - .8) / n)
            for j in range(n): ft(f'{q}b{j}', '{y:-60,scaleX:0}', '{y:0,scaleX:1,duration:.3,ease:"power3.out"}', round(a + .35 + j * gap, 3))
        elif kind == 'swap':
            body.append(f'<div class="swap" id="g{i}"><span>{e(g["a"])}</span><svg width="70" height="40" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"><path class="arr" pathLength="1" d="M5 20 h56 m-18 -15 l18 15 -18 15"/></svg><span class="to">{e(g["b"])}</span></div>'); on(q, a, b); js.append(f'draw("{q} .arr",{round(a + .3, 3)},.35,0);'); ft(q + ' .to', '{autoAlpha:0,x:-30}', '{autoAlpha:1,x:0,duration:.3,ease:"power3.out"}', round(a + .5, 3))
        elif kind == 'icon':
            ps = g.get('paths') or ICONS.get(g.get('icon')) or die(f'segment {k}: unknown icon. Use {", ".join(ICONS)}, or give "paths"')
            body.append(f'<svg class="icon" id="g{i}" viewBox="0 0 200 200" fill="none" stroke-linecap="round" stroke-linejoin="round">' + ''.join(f'<path class="draw" pathLength="1" d="{e(p.lstrip("*"))}" stroke="{c["accent"] if p[0] == "*" else "#fff"}" stroke-width="6.5"/>' for p in ps) + '</svg>'); on(q, a, b); step = min(.45, 1.35 / len(ps)); js.append(f'draw("{q} .draw",{round(a + .15, 3)},.7,{step:.2f});')
        elif kind == 'bigtext':
            ls = g['lines']; body.append(f'<div class="big" id="g{i}">' + ''.join(f'<div class="l{j}">{rich(l["text"])}</div>' for j, l in enumerate(ls)) + f'<p>{e(g.get("en", ""))}</p></div>'); on(q, a, b)
            for j, l in enumerate(ls): ft(f'{q} .l{j}', '{autoAlpha:0,y:50}', '{autoAlpha:1,y:0,duration:.35,ease:"power3.out"}', at(k, l['at']))
            ft(q + ' p', '{autoAlpha:0}', '{autoAlpha:1,duration:.3}', at(k, ls[-1]['at'] + .25)); sfx.append(['swell', max(0, at(k, ls[-1]['at']) - 1.55), -19])
        elif kind: die(f'segment {k}: unknown graphic "{kind}". Use route, stack, swap, icon or bigtext')
    E = B['end']; bars = ''.join(f'<rect x="{i * 15}" y="{30 - v * 30:.1f}" width="8" height="{v * 60:.1f}" rx="2" fill="{c["accent"] if i == 3 else "#fff"}"/>' for i, v in enumerate([.42, .62, .82, 1, .82, .62, .42])); ff_css, own = faces()
    shutil.copy(ROOT / 'brand' / B['logo'], d / 'assets' / Path(B['logo']).name); [shutil.copy(f, d / 'assets' / f.name) for f in own]
    place = reel.get('place', B['tag'].get('place', '')); push = json.dumps([[max(0, round(s['t'] - EPS, 3)), s['d'], 1.05 if all(p.get('from') is None for p in r['picture']) else 1.03] for s, r in zip(C['segs'], reel['segments'])])
    css = (Path(__file__).parent / 'style.css').read_text(encoding='utf-8')
    for name, v in c.items(): css = css.replace(f'var(--{name})', v)
    run = (Path(__file__).parent / 'runtime.js').read_text(encoding='utf-8')
    (d / 'index.html').write_text(f'''<!doctype html><html lang="bn"><head><meta charset="utf-8"><script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script><style>{ff_css}
{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-width="1080" data-height="1920" data-duration="{T}" data-fps="30">
<div id="tag"><svg width="98" height="60">{bars}</svg><span>{e(B['tag']['series'])} <i>{e(place)}</i></span></div>
<div id="win"><div id="push"><video id="plate" src="assets/plate.mp4" data-start="0" data-duration="{T}" data-media-start="0" data-track-index="0" muted playsinline></video></div>{''.join(body)}</div>
<div id="bar"></div>{caps}<canvas id="wave" width="1080" height="330"></canvas>
<div id="end"><img src="assets/{e(Path(B['logo']).name)}"><h1>{e(E['title'])}</h1><p>{rich(reel.get('credit', E['credit']))}</p><a>{e(E['cta'])}</a></div>
</div><script>
const ENV={json.dumps(C['env'])},TOTAL={T},END={END},PUSH={push},COL={json.dumps([c['accent'], c['bars']])};
{run}
{chr(10).join(js)}
window.__timelines["main"]=tl;
</script></body></html>''', encoding='utf-8')
    if 'sfx' in reel: sfx = [[x['sound'], at(*x['at']), x.get('db', -17)] for x in reel['sfx']]
    (d / 'sfx.json').write_text(json.dumps(sfx), encoding='utf-8'); return warn
