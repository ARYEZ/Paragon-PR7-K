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
from PIL import Image, ImageFilter, ImageChops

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
    ('cyberdyne', 'CY', 470, 1200, 860, False),
]
OPTIONS = {
    'playground': dict(sky=0.3),                                          # its left edge is the red light's glare
    'machinesupremacy': dict(lines=['MACHINE', 'SUPREMACY']),             # one line came out small
    'finaldivide': dict(fade=90, y=(330, 1000)),                          # more of the dawn farmland on the left
    'cyberdyne': dict(sky=0.45),                                          # the smoke's bands across the sky
    'negativespace': dict(smoothSky=True, noShade=True),                 # an even darkness: no band behind the title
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

def wideTitle(call, centreX=820, lines=None, centreY=None):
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
    dy = int((centreY if centreY is not None else HH * 0.5) - (ys.min() + ys.max()) / 2); dx = int(centreX - (xs.min() + xs.max()) / 2)
    roll = lambda x: np.roll(np.roll(x, dy, 0), dx, 1)
    if 'LAST_TITLE_MASK' in g: g['WIDE_TITLE_MASK'] = roll(g['LAST_TITLE_MASK'])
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
    if fn == 'neonrain' and os.environ.get('NR_VARIANT', 'B') in ('A', 'B'):   # (1.37.0) the new scenes: no grid or stars, rain
        opt = dict(opt, rain=True, fade=300, sky=1.0, y=((300, 1090) if os.environ.get('NR_VARIANT') == 'A' else (260, 960))); hzT, withStars = -1, False
    y0, y1 = opt.get('y', (y0, y1))
    scene, call = tallScene(fn)
    crop = scene.crop((0, y0, 1100, y1)); cw = int(1100 * HH / (y1 - y0))
    sharp = np.asarray(crop.resize((cw, HH), Image.LANCZOS), np.float32)
    blur = np.asarray(crop.resize((WW, HH), Image.LANCZOS).filter(ImageFilter.GaussianBlur(50)), np.float32)
    prof = np.asarray(crop, np.float32)[:, :160].mean(axis=1)           # the scene's own sky, from its left edge
    prof = np.asarray(Image.fromarray(prof[:, None, :].astype(np.uint8)).resize((1, HH), Image.LANCZOS), np.float32)[:, 0]
    if opt.get('smoothSky'):                                             # the sky as one even darkness
        prof = prof * 0 + np.median(prof, axis=0)
    if opt.get('rain'):                                                  # a plain rainy night behind the title (the scene's
        yy_ = np.arange(HH)[:, None] / HH                                  # edge, carried across, smeared its lights into lines)
        prof = (np.array([5, 1, 4], np.float32) * (1 - yy_) + np.array([46, 10, 22], np.float32) * yy_) * (0.75 + 0.25 * np.sin(yy_ * math.pi))
        blur = blur * 0
    g['W'], g['H'] = WW, HH
    sc = g['Scene'](); r = random.Random(7)
    for y in range(HH): sc.d.line([(0, y), (WW, y)], fill=tuple(int(c * opt.get('sky', 0.8)) for c in prof[y]))
    hzW = HH
    if hzT >= 0:                                                         # its grid floor carried across
        hzW = int((hzT - y0) * HH / (y1 - y0)); sc.floor(hzW, rows=10, spread=260)
    if withStars:
        stars(sc, r, 1400, hzW - 8)
    if opt.get('rain'):                                                  # rain across the whole sky, lit faintly by the neon
        rr = random.Random(12)
        for _ in range(5200):
            x, y, L, b = rr.randint(-150, WW), rr.randint(-60, HH), rr.randint(24, 80), rr.random()
            sc.t.line([(x, y), (x + L * 0.14, y + L)], fill=g['dim'](g['mix'](g['hue'](x / WW), g['WHITE'], 0.3), 0.08 + 0.32 * b * b), width=1)
    back = np.maximum(np.asarray(sc.render(), np.float32), blur * 0.25 * opt.get('sky', 0.8) / 0.8)
    x0 = WW - cw - 90
    xs = np.arange(cw); fx = np.clip(np.minimum(xs / opt.get('fade', 220), (cw - 1 - xs) / 70), 0, 1)[None, :, None]
    part = back[:, x0:x0 + cw]
    back[:, x0:x0 + cw] = np.maximum(sharp * fx + part * (1 - fx), part * (1 - fx))
    S_, A_, SH_ = wideTitle(call, lines=opt.get('lines'))
    if opt.get('noShade'): SH_ = SH_ * 0                              # no dark strip behind the title
    finish(back, (S_, A_, SH_), code)

def slingblade():
    # The approved SLINGBLADE scene with its own Mars taken out, cropped tight round the pyramid, blade and wolves on
    # the right; a big Mars of its own in the middle of a wide starfield; the title on the left.
    g2 = {'__file__': g['__file__']}
    exec(compile(src, 'art.py', 'exec'), g2)
    g2['WIDE_CROP'] = True                             # the tall scene without its Mars, rain or sword: drawn here
    scene, call = tallScene('slingblade', g2)
    hz = 546   # (1.36.0) the ground a little lower, room under the title for the sword
    g['W'], g['H'] = WW, HH
    mix, dim, ORANGE = g['mix'], g['dim'], g['ORANGE']
    sc = g['Scene'](); r = random.Random(5)
    sc.sky(hz, low=(30, 7, 8), high=(3, 1, 4), power=2.2)
    # (1.36.0, the owner's design) no Mars: the sickle sword, large, runs under the right half of the title like an
    # underline, the pyramid and wolves after it on the right
    # (1.36.0, the owner's ask) the soft Mars back, partly behind the pyramid and to its left
    mcx, mcy, mr = 1985, 225, 205
    stars(sc, r, 2600, hz - 10, avoid=lambda x, y: (x - mcx) ** 2 + (y - mcy) ** 2 < (mr + 12) ** 2, bright=0.45)
    yy, xx = np.mgrid[0:HH, 0:WW].astype(np.float32)
    u, v = (xx - mcx) / mr, (yy - mcy) / mr; rr = u * u + v * v; inside = rr < 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1)); lit = np.clip(-0.45 * u - 0.25 * v + 0.86 * nz, 0, 1) ** 0.7
    mk = np.zeros_like(u); rm = random.Random(76)
    for _ in range(9):
        cu, cv, sz = rm.uniform(-0.8, 0.8), rm.uniform(-0.6, 0.7), rm.uniform(0.12, 0.35)
        mk += np.exp(-(((u - cu) ** 2) / (sz * sz * 1.8) + ((v - cv) ** 2) / (sz * sz * 0.5))) * rm.uniform(0.45, 0.8)
    mk += 0.12 * np.sin(u * 13 + 2.1) * np.sin(v * 9 + 0.7); mk = np.clip(mk, 0, 1.2)
    cap = np.exp(-((u + 0.12) ** 2 / 0.08 + (v + 0.93) ** 2 / 0.005))
    base = np.stack([245 - 120 * mk, 95 - 55 * mk, 52 - 32 * mk], -1)
    base = base * (1 - cap[..., None]) + np.array([235, 200, 190], np.float32) * cap[..., None]
    col = base * (0.06 + 0.94 * lit[..., None])
    art = np.asarray(sc.art, np.float32).copy(); art[inside] = np.clip(col[inside], 0, 255); sc.art.paste(Image.fromarray(art.astype(np.uint8)))
    sc.h.ellipse([mcx - mr - 30, mcy - mr - 30, mcx + mr + 30, mcy + mr + 30], fill=(110, 30, 14))
    sc.tube([(mcx + mr * math.cos(t), mcy + mr * math.sin(t)) for t in np.linspace(2.3, 5.0, 60)], dim(ORANGE, 0.45), 1, 8)
    # (1.36.0) three ways to place the sword, for the owner to choose between (SB_VARIANT):
    #   A: behind the title on a diagonal, metal in the title's gradient, darker, the letters over it
    #   B: a swash under the title: the blade's curve alone, stretched long and lettered like the title
    #   C: in the scene, planted point-down before the pyramid, gold like the reference; the title alone
    VARIANT = os.environ.get('SB_VARIANT', 'A')
    # (1.36.0, the owner's ask) a rain of iron: a volley of drop capsules falling together out of the sky over Mars and
    # the pyramid, each a white-hot head and a long trail of fire behind it, all at one angle; drawn before the pyramid
    # goes on, so those behind it are hidden by it, and after Mars, so those over it fall in front of it
    fall = math.radians(62)                            # the angle they fall at, from the upper right
    dxF, dyF = -math.cos(fall), math.sin(fall)
    rr_ = random.Random(1109)
    for hx, hy, ln, sz in ((1830, 120, 300, 1.0), (1985, 260, 360, 1.3), (2120, 70, 240, 0.8), (2390, 190, 330, 1.1),
                           (2560, 330, 420, 1.5), (2690, 110, 260, 0.9), (2250, 360, 280, 1.0), (1700, 300, 220, 0.7),
                           (2480, 40, 180, 0.6), (2770, 260, 300, 1.0)):
        tx, ty = hx - dxF * ln, hy - dyF * ln          # the trail runs back up the way it came
        px, py = -dyF, dxF                             # across the trail
        trail = []
        for k in range(11):                            # widest just behind the head, thinning to nothing
            t = k / 10; wdt = 6 * sz * (1 - t) ** 1.4 + 0.5
            trail.append((hx + (tx - hx) * t + px * wdt, hy + (ty - hy) * t + py * wdt))
        for k in range(10, -1, -1):
            t = k / 10; wdt = 6 * sz * (1 - t) ** 1.4 + 0.5
            trail.append((hx + (tx - hx) * t - px * wdt, hy + (ty - hy) * t - py * wdt))
        sc.g.polygon(trail, fill=dim(ORANGE, 0.55))
        for k in range(8):                             # the fire hotter towards the head: red, orange, then white
            t0, t1 = k / 8, (k + 1) / 8
            col = mix(g['WHITE'], mix(ORANGE, g['RED'], k / 7), min(1, k / 2.5))
            sc.d.line([(hx + (tx - hx) * t0 * 0.9, hy + (ty - hy) * t0 * 0.9), (hx + (tx - hx) * t1 * 0.9, hy + (ty - hy) * t1 * 0.9)],
                      fill=dim(col, 1 - 0.85 * t0), width=max(1, int(3 * sz * (1 - t0))))
        sc.h.ellipse([hx - 40 * sz, hy - 40 * sz, hx + 40 * sz, hy + 40 * sz], fill=(120, 50, 18))
        sc.g.ellipse([hx - 6 * sz, hy - 6 * sz, hx + 6 * sz, hy + 6 * sz], fill=(255, 220, 170))
        sc.d.ellipse([hx - 3 * sz, hy - 3 * sz, hx + 3 * sz, hy + 3 * sz], fill=(255, 255, 255))
    if VARIANT == 'A':
        sword = g['khopesh'](sc, 770, 280, 1100, angleDeg=25, mirror=True, shapes=True)
    elif VARIANT == 'B':
        sword = g['khopesh'](sc, 515, 402, 1040, angleDeg=3.46, mirror=True, shapes=True, stretch=(1.75, 0.48), drawHandle=False)
    else:
        sword = None
    if sword is not None:
        gx, gy = sword['tip']                          # a spark where the hook comes to its point
        sc.h.ellipse([gx - 90, gy - 90, gx + 90, gy + 90], fill=(140, 70, 24)); sc.g.ellipse([gx - 7, gy - 7, gx + 7, gy + 7], fill=(255, 230, 190))
        for ang, ln in ((0, 46), (90, 46), (45, 18), (135, 18)):
            dx, dy = math.cos(math.radians(ang)) * ln, math.sin(math.radians(ang)) * ln
            sc.g.line([(gx - dx, gy - dy), (gx + dx, gy + dy)], fill=(255, 200, 140), width=2)
    for y in range(hz, HH): sc.d.line([(0, y), (WW, y)], fill=mix((50, 10, 4), (6, 1, 1), (y - hz) / (HH - hz)))
    for gl in (sc.glow, sc.halo): gl.paste((0, 0, 0), (0, hz, WW, HH))
    sc.tube([(0, hz), (WW, hz)], dim(ORANGE, 0.6), 2, 8)
    wide = np.asarray(sc.render(), np.float32)
    # (1.36.0) the pyramid and wolves 15% bigger, standing on the ground line
    top, s = 200, 1.15 * 510 / (1000 - 140); bottom = int(1000 + (HH - hz) / s)
    crop = scene.crop((110, top, 990, bottom)); cw, ch = int(880 * s), int((bottom - top) * s)
    crop = np.asarray(crop.resize((cw, ch), Image.LANCZOS), np.float32)
    x0, y0 = 2249 - cw // 2, hz - int((1000 - top) * s)
    fx = np.clip(np.minimum(np.arange(cw) / 60, (cw - 1 - np.arange(cw)) / 60), 0, 1)[None, :, None]
    part = wide[y0:y0 + ch, x0:x0 + cw]
    blend = np.maximum(part, crop * fx + part * (1 - fx))
    from PIL import ImageDraw as _D                    # the pyramid solid in front of Mars
    tri = Image.new('L', (cw, ch)); apexY = (330 - top) * s
    _D.Draw(tri).polygon([((550 - 110) * s, apexY), ((950 - 110) * s, (1000 - top) * s), ((150 - 110) * s, (1000 - top) * s)], fill=255)
    tri = np.asarray(tri.filter(ImageFilter.GaussianBlur(1.5)), np.float32)[..., None] / 255
    wide[y0:y0 + ch, x0:x0 + cw] = crop * tri + blend * (1 - tri)

    if VARIANT == 'C':
        # the sword planted point-down a little left of the pyramid's middle, drawn gold like the reference (black
        # handle with gold inlay, the blade a dark-to-bright gold, its edge lit), in front of the pyramid and Mars
        g['W'], g['H'] = WW, HH
        sc2 = g['Scene']()
        m2 = g['khopesh'](sc2, 2249, 287, 520, angleDeg=-84, glint=True)   # its point on the ground before the pyramid
        sw = np.asarray(sc2.render(), np.float32); mk2 = np.asarray(m2, np.float32)[..., None] / 255
        wide = wide * (1 - mk2) + sw * mk2; wide = np.maximum(wide, sw * (1 - mk2))
        finish(wide, wideTitle(call, centreX=760), 'SB')
        return

    S, A, SH = wideTitle(call, centreX=760, centreY=HH * 0.5 - (32 if VARIANT == 'B' else 0))
    ys, xs = np.nonzero(A > 0.9); left, right = xs.min(), xs.max()
    m = np.asarray(ImageChops.lighter(sword['blade'], sword['handle']), np.float32) / 255
    cuts = np.asarray(sword['cuts'], np.float32) / 255 * m
    grad = g['gradient'](left, right)
    pts = sword['bladePath'] + sword['handlePath']     # an even outline from the smooth shapes at 4x
    X0, Y0 = int(min(p[0] for p in pts)) - 30, int(min(p[1] for p in pts)) - 30
    X1, Y1 = int(max(p[0] for p in pts)) + 30, int(max(p[1] for p in pts)) + 30
    SS = 4; U4 = Image.new('L', ((X1 - X0) * SS, (Y1 - Y0) * SS)); ud = _D.Draw(U4)
    for poly in (sword['bladePath'], sword['handlePath']):
        if poly: ud.polygon([((x - X0) * SS, (y - Y0) * SS) for x, y in poly], fill=255)
    def band(size): return ImageChops.subtract(U4.filter(ImageFilter.MaxFilter(size)), U4.filter(ImageFilter.MinFilter(size)))
    def place(img):
        out = np.zeros((HH, WW), np.float32); small = np.asarray(img.resize((X1 - X0, Y1 - Y0), Image.LANCZOS), np.float32) / 255
        y0c, y1c, x0c, x1c = max(0, Y0), min(HH, Y1), max(0, X0), min(WW, X1)
        out[y0c:y1c, x0c:x1c] = small[y0c - Y0:y1c - Y0, x0c - X0:x1c - X0]; return out
    rim, core = place(band(13)), place(band(5))
    lines = ((np.arange(HH) % 4) < 3).astype(np.float32)[:, None]
    white = np.array(g['WHITE'], np.float32)[None, None, :]
    if VARIANT == 'A':                                 # metal, darker than the letters, a bright rim
        body = grad * (m * 0.62 * (0.85 + 0.15 * lines))[..., None] * (1 - cuts * 0.6)[..., None]
        lit = grad * np.clip(rim * 1.1, 0, 1)[..., None]
        sign = np.maximum(body, lit); sign = 255 - (255 - sign) * (255 - white * (core * 0.5)[..., None]) / 255
    else:                                              # lettered exactly as the title (its metal style)
        body = grad * (m * (0.55 + 0.45 * lines))[..., None]
        sign = 255 - (255 - body) * (255 - white * np.clip(m * lines * 0.35 + core * 0.5, 0, 1)[..., None]) / 255
    glowSrc = Image.fromarray(np.clip(grad * np.clip(m + rim, 0, 1)[..., None], 0, 255).astype(np.uint8))
    g1 = np.asarray(glowSrc.filter(ImageFilter.GaussianBlur(22)), np.float32); g2 = np.asarray(glowSrc.filter(ImageFilter.GaussianBlur(7)), np.float32)
    k_ = 0.35 if VARIANT == 'A' else 0.55
    sign = np.clip(sign + (g1 + g2) * k_ * (1 - m[..., None]), 0, 255)
    mm = Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8))
    alpha = np.clip(np.maximum(m, np.asarray(mm.filter(ImageFilter.GaussianBlur(30)), np.float32) / 255 * 3), 0, 1)
    if VARIANT == 'A':                                 # behind the letters: the letters (and a thin dark gap) over it
        tm = Image.fromarray((np.clip(g['WIDE_TITLE_MASK'], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1.5))
        letters = (np.asarray(tm, np.float32) / 255)[..., None]   # the letters and a thin gap round them
        S = S * letters + np.maximum(S, sign) * (1 - letters)
        wide = wide * (1 - (np.clip(m * 1.2, 0, 1)[..., None] * (1 - letters)))
    else:
        inside = np.clip(m * 1.2, 0, 1)[..., None]
        S = S * (1 - inside) + sign * inside; S = np.maximum(S, sign * (1 - inside))
        wide = wide * (1 - inside)
    A = np.maximum(A, alpha)
    finish(wide, (S, A, SH), 'SB')

for fn, code, y0, y1, hzT, withStars in SPEC:
    if ONLY and fn not in ONLY:
        continue
    if fn == 'chromefury':                                               # (1.46.0) drawn by chase_wide.py
        import subprocess
        subprocess.run([sys.executable, '-I', os.path.join(HERE, 'chase_wide.py'), FONTS, OUT], check=True)
    elif os.path.exists(os.path.join(HERE, fn + '3d.py')):              # (1.47.0) a bank redrawn in 3D: its own script
        import subprocess
        subprocess.run([sys.executable, '-I', os.path.join(HERE, fn + '3d.py'), FONTS, OUT, 'wide'], check=True)
    else:
        slingblade() if fn == 'slingblade' else generic(fn, code, y0, y1, hzT, withStars)
    print('done', fn)
