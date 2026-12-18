"""Line icons that draw themselves. 200x200 box; a path starting with '*' is drawn in the accent colour."""
ICONS = {
 'house':  ['*M18 98 L100 28 L182 98', 'M38 86 V178 H162 V86', 'M82 178 V124 H118 V178'],
 'shop':   ['*M24 84 L40 34 H160 L176 84 Z', 'M24 84 a19 19 0 0 0 38 0 a19 19 0 0 0 38 0 a19 19 0 0 0 38 0 a19 19 0 0 0 38 0', 'M36 112 V178 H164 V112', 'M112 178 V130 H144 V178'],
 'book':   ['M100 52 C78 34 46 34 22 44 V162 C46 152 78 152 100 170 C122 152 154 152 178 162 V44 C154 34 122 34 100 52 Z', '*M100 52 V170'],
 'coin':   ['M100 26 a74 74 0 1 0 .1 0 Z', '*M72 64 q24 -10 24 16 V118 q0 28 26 22 q18 -6 14 -30', '*M70 98 H126'],
 'plant':  ['M100 178 V88', '*M100 112 C58 112 38 86 36 50 C78 50 100 74 100 112', 'M100 92 C102 52 130 30 168 30 C168 70 140 92 100 92', 'M52 178 H148'],
 'phone':  ['M62 22 H138 a12 12 0 0 1 12 12 V166 a12 12 0 0 1 -12 12 H62 a12 12 0 0 1 -12 -12 V34 a12 12 0 0 1 12 -12 Z', '*M88 156 H112'],
 'cart':   ['*M34 108 V62 H136 V108', 'M18 108 H172 L190 76', 'M58 128 a22 22 0 1 0 .1 0 Z', 'M136 128 a22 22 0 1 0 .1 0 Z'],
 'thread': ['M54 34 H146', 'M54 166 H146', 'M70 34 V166', 'M130 34 V166', '*M70 64 L130 78', '*M70 92 L130 106', '*M70 120 L130 134'],
}
# goods shown above the road in the "route" graphic: (width, height, svg)
def goods(name, c):
    a, i, g = c['accent'], c['ink'], c['gold']
    if name == 'bangles':
        return 492, 250, ''.join(f'<circle class="pop" cx="{x}" cy="125" r="112" stroke="{col}" stroke-width="26"/>' for x, col in ((126, a), (246, i), (366, g)))
    if name == 'ribbon':
        return 370, 250, f'<path class="draw" pathLength="1" d="M14 145 c 60 -120 130 110 190 0 s 110 -70 150 -20" stroke="{a}" stroke-width="30"/>'
    if name in ICONS:
        return 250, 250, '<g transform="scale(1.25)">' + ''.join(f'<path class="draw" pathLength="1" d="{p.lstrip("*")}" stroke="{a if p[0] == "*" else i}" stroke-width="11"/>' for p in ICONS[name]) + '</g>'
    return None
