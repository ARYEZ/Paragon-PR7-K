# SLINGBLADE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (Mars low on the left, the sickle sword behind the title, iron rain falling, wolves at the
# foot of a pyramid of rank with a glowing apex, the forge's light), with its centrepiece now built in depth
# (neon3d.py): the pyramid a real four-sided one, turned so two faces show, its tiers stepping in at each level, the
# upper tiers cut into triangular cells on both faces, the lower tier in three, a radiant capstone. Everything else is
# the approved scene's own drawing: this script swaps only the pyramid's block in art.py's slingblade() (and the wide
# picture's, through wide.py's slingblade(), which runs the same function). Line work only, as approved: never the
# books' own sigils or winged emblem.
#
#   python3 -I tools/expansion_art/slingblade3d.py <fonts folder> <out folder> [tall|wide]
import sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'tall'
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
a = src.index("    ax, ay, bl, br_ = wx, 330, 150, 950")
b = src.index("    for y in range(hz, H): sc.d.line([(0, y), (W, y)], fill=mix((50, 10, 4), (6, 1, 1), (y - hz) / (H - hz)))")
src = src[:a] + "    skyExtras(sc, hz)\n    pyramid3d(sc, hz)\n" + src[b:]

PYRAMID = r'''
def pyramid3d(sc, hz):
    # The pyramid of rank in 3D, drawn into the scene's layers (tall picture coordinates): a stepped pyramid seen from
    # far off (a long lens, so it keeps the approved footprint), turned so two faces show (the owner: no triangles in the tiers, cleaner); the face towards Mars lit,
    # the other in shadow; each tier stepping in with a shadow under its ledge; a glowing capstone whose light runs
    # down the edges; iron drops striking its faces in sparks. pyramidReflection() then mirrors it in the ground.
    sys.path.insert(0, HERE)
    from neon3d import View
    S = 2; ns = globals()
    D, Hp, half, turn, st = 260.0, 67.3, 34.0, math.radians(22), 1.3
    v = View(ns, W, H, S, (0.0, 0.0, 0.3), (0.0, 100.0, 0.3), 2600, W / 2, hz)
    c0 = np.array((0.0, D, 0.0))
    def at(i, f, rad):                                  # corner i at height share f, its half-width rad
        a_ = turn + math.pi / 4 + i * math.pi / 2 + math.pi
        r_ = rad * math.sqrt(2)
        return c0 + np.array((r_ * math.sin(a_), r_ * math.cos(a_), Hp * f))
    levels = [0.0, 0.21, 0.42, 0.6, 0.79, 0.9, 1.0]
    def wallR(lo, hi, f):                               # the tier's wall leans in, its top a step wider than the next
        top = half * (1 - hi) + (st if hi < 1 else 0)
        return half * (1 - lo) + (top - half * (1 - lo)) * (f - lo) / (hi - lo)
    def pt(i, lo, hi, f, s):
        a0, a1 = at(i, f, wallR(lo, hi, f)), at((i + 1) % 4, f, wallR(lo, hi, f))
        return a0 + (a1 - a0) * s
    Ldir = np.array((-0.85, -0.35, 0.4)); Ldir /= np.linalg.norm(Ldir)        # the light from Mars, on the left
    def normal(i, lo, hi):
        n = np.cross(pt(i, lo, hi, lo, 1) - pt(i, lo, hi, lo, 0), pt(i, lo, hi, hi, 0.5) - pt(i, lo, hi, lo, 0.5))
        return n / np.linalg.norm(n)
    def seen(i):
        return normal(i, 0, 0.21) @ (v.C - pt(i, 0, 0.21, 0.1, 0.5)) > 0
    for lo, hi in zip(levels[:-1], levels[1:]):
        for i in range(4):
            pts = [pt(i, lo, hi, lo, 0), pt(i, lo, hi, lo, 1), pt(i, lo, hi, hi, 1), pt(i, lo, hi, hi, 0)]
            if hi == 1.0: pts = pts[:3]
            lam = max(0.0, float(normal(i, lo, hi) @ Ldir))
            fill = mix((7, 2, 2), (60, 18, 11), lam ** 0.8)
            if hi == 1.0: fill = mix(fill, (150, 62, 26), 0.6)                  # the capstone, glowing from within
            v.face(3, pts, fill=fill)
            if hi < 1.0:                                # the ledge where the next tier steps in
                j = (i + 1) % 4
                v.face(3, [at(i, hi, wallR(lo, hi, hi)), at(j, hi, wallR(lo, hi, hi)),
                           at(j, hi, half * (1 - hi)), at(i, hi, half * (1 - hi))], fill=fill)
    A = v.render_faces()
    for i in range(4):                                  # a shadow under each ledge, on the faces we see
        if not seen(i): continue
        for lo, hi in zip(levels[:-2], levels[1:-1]):
            band = [pt(i, lo, hi, hi - 0.006, 0.01), pt(i, lo, hi, hi - 0.006, 0.99),
                    pt(i, lo, hi, hi - 0.04, 0.99), pt(i, lo, hi, hi - 0.04, 0.01)]
            v.ad.polygon([v.proj(p) for p in band], fill=(3, 1, 1))
    hot = (255, 196, 130)
    for i in range(4):                                  # the capstone's edges white-hot, its light running down
        top = at(i, 0.9, half * 0.1)
        v.line3d(top, c0 + (0, 0, Hp), hot, 1.4, 8)
        for (lo, hi), fade in zip(reversed(list(zip(levels[:-2], levels[1:-1]))), (0.6, 0.42, 0.3, 0.2, 0.12)):
            v.line3d(at(i, hi, wallR(lo, hi, hi)), at(i, lo, wallR(lo, hi, lo)), dim(hot, fade), 1.2, 7, dimGlow=fade)
    ap = v.proj(c0 + (0, 0, Hp))
    v.gd.ellipse([ap[0] - 22, ap[1] - 22, ap[0] + 22, ap[1] + 22], fill=(255, 200, 140))
    art = v.art.resize((W, H), Image.LANCZOS); glow = v.glow.resize((W, H), Image.LANCZOS)
    m = A.resize((W, H), Image.LANCZOS)
    sc.art.paste(art, (0, 0), m)
    G = np.asarray(sc.glow, np.float32) * (1 - np.asarray(m, np.float32)[..., None] / 255) + np.asarray(glow, np.float32)
    sc.glow.paste(Image.fromarray(np.clip(G, 0, 255).astype(np.uint8)), (0, 0))
    apS = (ap[0] / S, ap[1] / S)
    sc.h.polygon([(p[0] / S, p[1] / S) for p in [v.proj(at(i, 0, half)) for i in range(4)]], fill=(40, 10, 6))
    sc.g.ellipse([apS[0] - 11, apS[1] - 11, apS[0] + 11, apS[1] + 11], fill=(255, 205, 150))
    sc.h.ellipse([apS[0] - 150, apS[1] - 150, apS[0] + 150, apS[1] + 150], fill=(140, 58, 22))   # the apex glowing
    # iron drops striking the faces: a short fall of fire into a burst of sparks where each hits
    rs = random.Random(31)
    vis = [i for i in range(4) if seen(i)]
    for (i, lo, hi, f, s_, sz) in ((vis[0], 0.42, 0.6, 0.5, 0.35, 0.9), (vis[-1], 0.21, 0.42, 0.33, 0.62, 1.1),
                                   (vis[-1], 0.6, 0.79, 0.7, 0.4, 0.7)):
        hx, hy = (q / S for q in v.proj(pt(i, lo, hi, f, s_)))
        ironRain(sc, [(hx, hy, 150 * sz, sz)])
        for _ in range(16):
            ang = rs.uniform(math.pi * 0.95, math.pi * 2.05); ln = rs.uniform(10, 36) * sz
            ex, ey = hx + math.cos(ang) * ln, hy + math.sin(ang) * ln * 0.8 - 4
            sc.d.line([(hx, hy), (ex, ey)], fill=mix(WHITE, ORANGE, rs.random()), width=1)
            sc.g.line([(hx, hy), (ex, ey)], fill=dim(ORANGE, 0.6), width=3)
        sc.g.ellipse([hx - 9 * sz, hy - 9 * sz, hx + 9 * sz, hy + 9 * sz], fill=(255, 225, 180))
        sc.h.ellipse([hx - 55 * sz, hy - 55 * sz, hx + 55 * sz, hy + 55 * sz], fill=(150, 60, 20))
    globals()['PYRAMID_LAYERS'] = (np.asarray(sc.art, np.float32) * (np.asarray(m, np.float32)[..., None] / 255),
                                   np.asarray(glow, np.float32), np.asarray(m, np.float32) / 255)

def pyramidReflection(sc, hz):
    # the pyramid mirrored faintly in the glossy ground under it, fading with distance from the horizon
    art, glow, m = PYRAMID_LAYERS
    L = H - hz
    src_ = slice(max(0, hz - L), hz)
    ra, rg = art[src_][::-1], glow[src_][::-1]
    n = ra.shape[0]
    t = np.arange(n, dtype=np.float32)[:, None, None] / max(1, n)
    fade = 0.75 * np.clip(1 - t / 0.8, 0, 1) ** 1.4
    A_ = np.asarray(sc.art, np.float32); G_ = np.asarray(sc.glow, np.float32)
    A_[hz:hz + n] = np.clip(A_[hz:hz + n] + ra * fade, 0, 255)
    G_[hz:hz + n] = np.clip(G_[hz:hz + n] + rg * fade * 1.1, 0, 255)
    sc.art.paste(Image.fromarray(A_.astype(np.uint8))); sc.glow.paste(Image.fromarray(G_.astype(np.uint8)))
'''

EXTRAS = r"""
def lumpyMoon(sc, x, y, r, seed):
    # a small moon, lumpy and cratered, lit from the upper left as Mars is
    rm = random.Random(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v_ = (xx - x) / r, (yy - y) / (r * 0.82); ang = np.arctan2(v_, u)
    edge = 1 + 0.08 * np.sin(3 * ang + rm.random() * 6) + 0.05 * np.sin(5 * ang + rm.random() * 6)
    rr = (u * u + v_ * v_) / (edge * edge); inside = rr < 1
    nz = np.sqrt(np.clip(1 - rr, 0, 1)); lit = np.clip(-0.5 * u - 0.3 * v_ + 0.8 * nz, 0, 1) ** 0.8
    mk = np.zeros_like(u)
    for _ in range(6):
        cu, cv, cr = rm.uniform(-0.6, 0.6), rm.uniform(-0.6, 0.6), rm.uniform(0.1, 0.25)
        mk += np.exp(-((u - cu) ** 2 + (v_ - cv) ** 2) / (cr * cr)) * 0.5
    col = np.stack([175 - 70 * mk, 112 - 50 * mk, 92 - 45 * mk], -1) * (0.05 + 0.95 * lit[..., None])
    art = np.asarray(sc.art, np.float32).copy(); art[inside] = np.clip(col[inside], 0, 255)
    sc.art.paste(Image.fromarray(art.astype(np.uint8)))
    gm = Image.fromarray((inside * 255).astype(np.uint8)); sc.glow.paste((0, 0, 0), (0, 0), gm)
    sc.h.ellipse([x - r * 2, y - r * 2, x + r * 2, y + r * 2], fill=(50, 16, 10))

def warship(sc, x, y, L, angDeg=-7, seed=0):
    # a dark warship of our own high in orbit, its belly lit red by Mars, its engines glowing
    a_ = math.radians(angDeg); ca, sa = math.cos(a_), math.sin(a_)
    P = lambda pts: [(x + (px * ca - py * sa) * L, y + (px * sa + py * ca) * L) for px, py in pts]
    hull = P([(0.5, 0.0), (0.1, -0.07), (-0.05, -0.08), (-0.12, -0.17), (-0.24, -0.17), (-0.28, -0.09),
              (-0.5, -0.1), (-0.5, 0.09), (-0.15, 0.1), (0.2, 0.05)])
    sc.d.polygon(hull, fill=(5, 1, 2)); sc.g.polygon(hull, fill=(0, 0, 0))
    sc.d.line(hull + [hull[0]], fill=dim(ORANGE, 0.55), width=1); sc.g.line(hull + [hull[0]], fill=dim(ORANGE, 0.22), width=3)
    belly = P([(-0.5, 0.09), (-0.15, 0.1), (0.2, 0.05), (0.5, 0.0)])
    sc.d.line(belly, fill=dim(RED, 0.9), width=max(1, int(L / 60))); sc.g.line(belly, fill=dim(RED, 0.5), width=max(3, int(L / 25)))
    for k in range(int(L / 14)):                         # a row of tiny lit ports
        px_ = -0.42 + 0.8 * k / max(1, int(L / 14))
        q = P([(px_, -0.02)])[0]; sc.d.point(q, fill=(255, 170, 110))
    for py_ in (-0.05, 0.03):                            # engines at the stern
        ex, ey = P([(-0.52, py_)])[0]
        sc.g.ellipse([ex - L * 0.05, ey - L * 0.03, ex + L * 0.05, ey + L * 0.03], fill=(255, 150, 90))
        sc.h.ellipse([ex - L * 0.25, ey - L * 0.2, ex + L * 0.25, ey + L * 0.2], fill=(90, 30, 12))

"""
PYRAMID = PYRAMID + EXTRAS + r'''
def skyExtras(sc, hz):
    if globals().get('WIDE_CROP'): return
    lumpyMoon(sc, 160, 300, 26, 3)                       # the bigger moon, by Mars
    lumpyMoon(sc, 992, 418, 12, 9)                       # the smaller, further off
    warship(sc, 950, 318, 160, -7); warship(sc, 1045, 372, 80, -7); warship(sc, 830, 398, 58, -7)

'''
FAR_WOLVES = '''    for x, kk, d, howl in ((118, 0.8, 1, False), (438, 0.62, 1, True), (520, 0.5, -1, False), (612, 0.55, 1, False),
                           (668, 0.7, -1, True), (1010, 0.85, -1, False)):       # more of the pack, further back
        wolf(x, hz - 4 * kk, kk, d, howl)
'''
src = src.replace("def slingblade():", PYRAMID + "\ndef slingblade():", 1)
hl = "    sc.tube([(0, hz), (W, hz)], dim(ORANGE, 0.6), 2, 8)\n"
i_ = src.index(hl, src.index("def slingblade():")); src = src[:i_ + len(hl)] + "    pyramidReflection(sc, hz)\n" + src[i_ + len(hl):]
wl = "    for x, kk, d, howl in ((205, 2.3, 1, True)"
i_ = src.index(wl); src = src[:i_] + FAR_WOLVES + src[i_:]

if MODE == 'tall':
    g = {'__file__': os.path.join(HERE, 'art.py')}
    sys.argv = ['art.py', FONTS, OUT]
    exec(compile(src, 'art.py', 'exec'), g)
    g['slingblade']()
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    hl = "    sc.tube([(0, hz), (WW, hz)], dim(ORANGE, 0.6), 2, 8)\n    wide = np.asarray(sc.render(), np.float32)"
    assert hl in wsrc
    wsrc = wsrc.replace(hl, hl.split("\n")[0] + "\n    wideExtras(sc, hz)\n" + hl.split("\n")[1])
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    exec(EXTRAS, w['g'])
    def wideExtras(sc, hz):
        G = w['g']
        G['lumpyMoon'](sc, 1690, 95, 24, 3); G['lumpyMoon'](sc, 1560, 230, 11, 9)
        G['warship'](sc, 2660, 70, 150, -7); G['warship'](sc, 2790, 150, 70, -7); G['warship'](sc, 2520, 175, 50, -7)
    w['wideExtras'] = wideExtras
    w['src'] = src                                      # its slingblade() runs art.py's scene from this source
    w['slingblade']()
