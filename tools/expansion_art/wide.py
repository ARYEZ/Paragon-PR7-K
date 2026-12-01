# The expansions' wide pictures for the synth's faceplate (1.32.0, the owner's design and approval): where THE GRID is
# drawn, an expansion preset shows its bank's picture laid out wide. Each bank's own scene from art.py (its title
# off), cropped round its heart and set on the right; the scene's own sky, stars and grid floor carried across the
# panel; the bank's own title, in its own font and style, as large as fits on the left. SLINGBLADE's has a layout of
# its own (the owner's mock-up): a big Mars in the middle of the sky, the pyramid, blade and wolves on the right.
#
#   python3 -I tools/expansion_art/wide.py <fonts folder> <out folder> [bank functions...]
#
# Writes wide_<code>.jpg (2130 x 428: the panel at 1.5x) next to the tall pictures in resources/expansion-art.
import sys, os, math, random
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[3:] or None
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]                          # art.py's functions, not its main loop
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
realTitle, realForged = g['title'], g['forgedTitle']
WW, HH = 2840, 570                                                        # drawn at 2x, saved at 1.5x
SAVE = (2130, 428)

# function, code, the crop's top and bottom in the tall scene, its grid floor's horizon there (-1: none), stars;
# OPTIONS: sky (how bright the carried sky is, 0.8), fade (the scene's left fade, 220), lines (the title over lines),
# x0 / x1 (the crop's left and right in the tall scene)
SPEC = [
    ('neonrain', 'NR', 130, 860, 820, True), ('hellforge', 'HF', 100, 950, -1, False), ('starcourt', 'SC', 330, 900, 820, True),
    ('sandsea', 'SS', 280, 900, -1, True), ('lightcycle', 'LC', 640, 1120, 780, True), ('lastlight', 'LL', 380, 1150, -1, True),
    ('hardwired', 'HW', 300, 1000, 760, False), ('dreamstate', 'DR', 320, 1000, 800, True),
    ('negativespace', 'NS', 450, 1050, -1, False), ('nightdrive', 'ND', 200, 950, 640, True), ('unspoken', 'UN', 200, 1050, -1, False),
    ('cybershrine', 'CS', 150, 950, -1, True), ('stowaway', 'SW', 180, 1050, -1, False), ('chromefury', 'CF', 250, 1100, -1, False),
    ('ascension', 'AS', 300, 1000, -1, True), ('refraction', 'RF', 300, 1000, -1, True),
    ('psistorm', 'PS', 150, 1000, 600, True), ('bloodwave', 'BW', 150, 1100, -1, False), ('dustfall', 'DF', 80, 1100, -1, False),
    ('superposition', 'SP', 200, 1150, -1, False), ('severed', 'SV', 100, 1050, -1, False), ('slingblade', 'SB', 0, 0, -1, True),
    ('paradox', 'PX', 150, 1150, -1, False), ('meltdown', 'MD', 100, 1000, -1, True),
    ('atomicage', 'AA', 250, 950, 900, True), ('hyperdrive', 'HD', 100, 1000, -1, False), ('epic88', 'EP', 300, 1050, -1, False),
    ('maestro', 'MA', 300, 1200, -1, False), ('hextech', 'HX', 200, 1000, -1, False), ('stolensky', 'SK', 150, 1050, -1, False),
    ('drowneddeco', 'DD', 300, 1200, -1, False), ('neweden', 'NE', 200, 1150, -1, False),
    ('gunslinger', 'GS', 250, 1000, -1, False), ('machinesupremacy', 'MS', 80, 1000, -1, False), ('lastday', 'LD', 300, 1050, 900, True),
    ('playground', 'PG', 250, 1150, -1, False), ('finaldivide', 'FD', 150, 1100, -1, False), ('darkdescent', 'DK', 150, 1100, -1, False),
    ('highnoon', 'HN', 250, 1250, -1, False), ('origin', 'OG', 300, 1050, 820, True),
    ('offworld', 'OW', 250, 950, 850, True), ('steeltitans', 'ST', 280, 1100, -1, False), ('wickedgame', 'WG', 250, 1150, -1, False),
    ('ronin', 'RN', 150, 1100, -1, False), ('nightreign', 'NG', 150, 1200, -1, True), ('sunthrone', 'SU', 150, 1220, -1, False),
    ('gameover', 'GO', 250, 950, -1, False), ('sanctum', 'SN', 200, 1200, -1, False),
]
OPTIONS = {
    'playground': dict(sky=0.3),                                          # its left edge is the red light's glare
    'machinesupremacy': dict(lines=['MACHINE', 'SUPREMACY']),             # one line came out small
    'finaldivide': dict(fade=90, y=(330, 1000)),                          # more of the dawn farmland on the left
}

DRAWN_TITLES = {'refraction', 'playground', 'highnoon'}

def tallScene(fn, ns=None):
    """The bank's tall scene with its title off, and the title call it makes (ns: art.py's names to run it in)."""
    ns = g if ns is None else ns
    ns['W'], ns['H'] = 1100, 1260
    cap, calls = {}, []
    t, f = ns['title'], ns['forgedTitle']
    ns['title'] = lambda *a, **k: (calls.append(('title', a, k)), t(*a, **k))[1]
    ns['forgedTitle'] = lambda *a, **k: (calls.append(('forged', a, k)), f(*a, **k))[1]
    ns['compose'] = lambda bank, scene, sign, alpha, shade, *a, **k: cap.update(scene=scene, drawn=(sign, alpha))
    ns[fn]()
    ns['title'], ns['forgedTitle'] = t, f
    # a title styled after the shared helper (REFRACTION's three colours, PLAYGROUND's drips, HIGHNOON's scan-line
    # break) is carried over as drawn; the rest are drawn again, larger and sharp
    call = calls[-1] if calls and fn not in DRAWN_TITLES else ('drawn', cap['drawn'], {})
    return cap['scene'].convert('RGB'), call

def wideTitle(call, centreX=820, lines=None):
    """The bank's title, its own font and style, as large as fits on the left of the wide panel."""
    g['W'], g['H'] = WW, HH
    kind, a, k = call
    if kind == 'drawn':                                                  # the tall picture's own title, scaled
        sign, alpha = a
        ys, xs = np.nonzero(alpha > 0.6)
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        f = min(1300 / (x1 - x0), 250 / (y1 - y0))
        m = 70
        X0, X1, Y0, Y1 = max(0, x0 - m), min(sign.shape[1], x1 + m), max(0, y0 - m), min(sign.shape[0], y1 + m)
        w, h = int((X1 - X0) * f), int((Y1 - Y0) * f)
        sg = np.asarray(Image.fromarray(np.clip(sign[Y0:Y1, X0:X1], 0, 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32)
        al = np.asarray(Image.fromarray((np.clip(alpha[Y0:Y1, X0:X1], 0, 1) * 255).astype(np.uint8)).resize((w, h), Image.LANCZOS), np.float32) / 255
        S = np.zeros((HH, WW, 3), np.float32); A = np.zeros((HH, WW), np.float32)
        cx = int(centreX - ((x0 + x1) / 2 - X0) * f); cy = int(HH / 2 - ((y0 + y1) / 2 - Y0) * f)
        ty0, tx0 = max(0, cy), max(0, cx); ty1, tx1 = min(HH, cy + h), min(WW, cx + w)
        S[ty0:ty1, tx0:tx1] = sg[ty0 - cy:ty1 - cy, tx0 - cx:tx1 - cx]; A[ty0:ty1, tx0:tx1] = al[ty0 - cy:ty1 - cy, tx0 - cx:tx1 - cx]
        sh = np.zeros((HH, WW), np.float32); sh[max(0, cy):min(HH, cy + h), :] = 0.3
        sh = np.asarray(Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(40)), np.float32) / 255
        return S, A, sh
    a = list(a)
    def make(size, text=None):
        a[2] = size; a[3] = 0
        if text is not None: a[0] = text
        return (realTitle if kind == 'title' else realForged)(*a, **k)
    if lines:                                                            # stacked, each line as wide as fits
        size = a[2] * 1.6
        for _ in range(4):
            boxes = []
            for t in lines:
                s_, al_, _ = make(size, t); ys, xs = np.nonzero(al_ > 0.9); boxes.append((xs.max() - xs.min(), ys.max() - ys.min()))
            f = min(1.25, 1300 / max(b[0] for b in boxes), 200 / max(b[1] for b in boxes)); size *= f
            if abs(f - 1) < 0.03: break
        parts = [make(size, t) for t in lines]
        heights = []
        for s_, al_, _ in parts:
            ys, xs = np.nonzero(al_ > 0.9); heights.append((ys.min(), ys.max(), xs.min(), xs.max()))
        gap = 0.28 * max(h[1] - h[0] for h in heights)
        total = sum(h[1] - h[0] for h in heights) + gap * (len(lines) - 1)
        S = np.zeros((HH, WW, 3), np.float32); A = np.zeros((HH, WW), np.float32); SH = np.zeros((HH, WW), np.float32)
        top = HH / 2 - total / 2
        for (s_, al_, sh_), (y0, y1, x0, x1) in zip(parts, heights):
            dy = int(top - y0); dx = int(centreX - (x0 + x1) / 2)
            roll = lambda x: np.roll(np.roll(x, dy, 0), dx, 1)
            S = np.maximum(S, roll(s_)); A = np.maximum(A, roll(al_)); SH = np.maximum(SH, roll(sh_) * 0.5)
            top += (y1 - y0) + gap
        return S, A, SH
    size = a[2] * 1.6
    for _ in range(4):
        s, al, sh = make(size); ys, xs = np.nonzero(al > 0.9)
        f = min(1.25, 1300 / (xs.max() - xs.min()), 250 / (ys.max() - ys.min())); size *= f
        if abs(f - 1) < 0.03: break
    s, al, sh = make(size); ys, xs = np.nonzero(al > 0.9)
    dy = int(HH * 0.5 - (ys.min() + ys.max()) / 2); dx = int(centreX - (xs.min() + xs.max()) / 2)
    roll = lambda x: np.roll(np.roll(x, dy, 0), dx, 1)
    return roll(s), roll(al), roll(sh) * 0.5

def finish(back, title, code):
    s, al, sh = title
    g['W'], g['H'] = WW, HH
    bg = np.zeros((HH, WW, 3), np.float32) + 14
    res = g['blend'](bg, Image.fromarray(np.clip(back, 0, 255).astype(np.uint8)), s, al, sh, 0.95)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).resize(SAVE, Image.LANCZOS).save(
        f'{OUT}/wide_{code}.jpg', quality=88, optimize=True, progressive=True)

def stars(sc, r, n, bottom, avoid=None, bright=0.35):
    for _ in range(n):
        x, y, b = r.randint(0, WW), r.randint(0, max(1, bottom)), r.random()
        if avoid and avoid(x, y): continue
        c = g['mix']((0, 0, 0), g['mix'](g['WHITE'], g['hue'](x / WW), 0.4), bright + (1 - bright) * b * b); sc.d.point((x, y), fill=c)
        if b > 0.94: sc.d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=c); sc.g.ellipse([x - 3, y - 3, x + 3, y + 3], fill=c)

def generic(fn, code, y0, y1, hzT, withStars):
    opt = OPTIONS.get(fn, {})
    y0, y1 = opt.get('y', (y0, y1))
    scene, call = tallScene(fn)
    crop = scene.crop((0, y0, 1100, y1)); cw = int(1100 * HH / (y1 - y0))
    sharp = np.asarray(crop.resize((cw, HH), Image.LANCZOS), np.float32)
    blur = np.asarray(crop.resize((WW, HH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(50)), np.float32)
    prof = np.asarray(crop, np.float32)[:, :160].mean(axis=1)           # the scene's own sky, from its left edge
    prof = np.asarray(Image.fromarray(prof[:, None, :].astype(np.uint8)).resize((1, HH), Image.LANCZOS), np.float32)[:, 0]
    g['W'], g['H'] = WW, HH
    sc = g['Scene'](); r = random.Random(7)
    for y in range(HH): sc.d.line([(0, y), (WW, y)], fill=tuple(int(c * opt.get('sky', 0.8)) for c in prof[y]))
    hzW = HH
    if hzT >= 0:                                                         # its grid floor carried across
        hzW = int((hzT - y0) * HH / (y1 - y0)); sc.floor(hzW, rows=10, spread=260)
    if withStars:
        stars(sc, r, 1400, hzW - 8)
    back = np.maximum(np.asarray(sc.render(), np.float32), blur * 0.25 * opt.get('sky', 0.8) / 0.8)
    x0 = WW - cw - 90
    xs = np.arange(cw); fx = np.clip(np.minimum(xs / opt.get('fade', 220), (cw - 1 - xs) / 70), 0, 1)[None, :, None]
    part = back[:, x0:x0 + cw]
    back[:, x0:x0 + cw] = np.maximum(sharp * fx + part * (1 - fx), part * (1 - fx))
    finish(back, wideTitle(call, lines=opt.get('lines')), code)

def slingblade():
    # The approved SLINGBLADE scene with its own Mars taken out, cropped tight round the pyramid, blade and wolves on
    # the right; a big Mars of its own in the middle of a wide starfield; the title on the left.
    g2 = {'__file__': g['__file__']}
    old = "    mcx, mcy, mr = W // 2 - 150, 300, 300"
    assert src.count(old) == 1
    exec(compile(src.replace(old, "    mcx, mcy, mr = -5000, 300, 300"), 'art.py', 'exec'), g2)
    scene, call = tallScene('slingblade', g2)
    hz = 520
    g['W'], g['H'] = WW, HH
    mix, dim, ORANGE = g['mix'], g['dim'], g['ORANGE']
    sc = g['Scene'](); r = random.Random(5)
    sc.sky(hz, low=(30, 7, 8), high=(3, 1, 4), power=2.2)
    mcx, mcy, mr = 1830, 262, 236   # (1.36.0, the owner's ask) small enough to show the whole planet
    stars(sc, r, 2600, hz - 10, avoid=lambda x, y: (x - mcx) ** 2 + (y - mcy) ** 2 < (mr + 12) ** 2, bright=0.45)
    # (1.36.0, the owner's ask) Mars as neon line art: a dark face, a faint grid of latitude and longitude and the
    # polar cap (no markings: the owner's word), the rim lit in the family's colours.
    RED, PINK, hueF = g['RED'], g['PINK'], g['hue']
    tilt, spin = math.radians(-24), math.radians(-20)
    def P(lat, lon):                                   # a point on the sphere, or None round the back
        la, lo = math.radians(lat), math.radians(lon) + spin
        x, y, z = math.cos(la) * math.sin(lo), -math.sin(la), math.cos(la) * math.cos(lo)
        y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
        return (mcx + mr * x, mcy + mr * y) if z > 0.02 else None
    def path(pts, col, w, gw):                         # draw the visible runs of a path on the sphere
        run = []
        for p in pts + [None]:
            if p is None:
                if len(run) > 1: sc.tube(run, col, w, gw)
                run = []
            else: run.append(p)
    sc.d.ellipse([mcx - mr, mcy - mr, mcx + mr, mcy + mr], fill=(22, 5, 4))
    sc.h.ellipse([mcx - mr - 40, mcy - mr - 40, mcx + mr + 40, mcy + mr + 40], fill=(90, 22, 10))
    for lat in (-60, -30, 0, 30, 60):
        path([P(lat, lo) for lo in range(-180, 181, 4)], dim(RED, 0.22), 1, 3)
    for lon in range(-180, 180, 30):
        path([P(la, lon) for la in range(-88, 89, 4)], dim(RED, 0.22), 1, 3)
    path([P(76, lo) for lo in range(-180, 181, 4)], (255, 205, 200), 2, 8)        # the polar cap
    path([P(70 + 3 * math.sin(lo * 0.07), lo) for lo in range(-180, 181, 4)], dim(PINK, 0.6), 1, 4)
    n = 120                                            # the rim, lit pink to red to orange round the planet
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        sc.tube([(mcx + mr * math.cos(t0), mcy + mr * math.sin(t0)), (mcx + mr * math.cos(t1), mcy + mr * math.sin(t1))],
                hueF(0.5 + 0.5 * math.sin(t0 - 0.8)), 3, 12)
    g['khopesh'](sc, mcx + 30, mcy + 10, 2.05 * mr)   # (1.36.0, the owner's ask) the sickle sword across the face of Mars
    for y in range(hz, HH): sc.d.line([(0, y), (WW, y)], fill=mix((50, 10, 4), (6, 1, 1), (y - hz) / (HH - hz)))
    for gl in (sc.glow, sc.halo): gl.paste((0, 0, 0), (0, hz, WW, HH))
    sc.tube([(0, hz), (WW, hz)], dim(ORANGE, 0.6), 2, 8)
    wide = np.asarray(sc.render(), np.float32)
    top, s = 140, 510 / (1000 - 140)
    crop = scene.crop((110, top, 990, 1070)); cw, ch = int(880 * s), int((1070 - top) * s)
    crop = np.asarray(crop.resize((cw, ch), Image.LANCZOS), np.float32)
    x0, y0 = WW - cw - 170, 10
    fx = np.clip(np.minimum(np.arange(cw) / 60, (cw - 1 - np.arange(cw)) / 60), 0, 1)[None, :, None]
    part = wide[y0:y0 + ch, x0:x0 + cw]
    wide[y0:y0 + ch, x0:x0 + cw] = np.maximum(part, crop * fx + part * (1 - fx))
    finish(wide, wideTitle(call, centreX=760), 'SB')

for fn, code, y0, y1, hzT, withStars in SPEC:
    if ONLY and fn not in ONLY:
        continue
    slingblade() if fn == 'slingblade' else generic(fn, code, y0, y1, hzT, withStars)
    print('done', fn)
