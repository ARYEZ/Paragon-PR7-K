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
    for i in range(4):                                  # (preview) plain war banners hanging from the third ledge
        if not seen(i): continue
        n_ = normal(i, 0.42, 0.6) * 0.35
        for sc_ in (0.3, 0.7):
            q = [pt(i, 0.42, 0.6, 0.59, sc_ - 0.035), pt(i, 0.42, 0.6, 0.59, sc_ + 0.035),
                 pt(i, 0.42, 0.6, 0.47, sc_ + 0.035), pt(i, 0.42, 0.6, 0.445, sc_), pt(i, 0.42, 0.6, 0.47, sc_ - 0.035)]
            v.face(4, [p_ + n_ for p_ in q], normal=normal(i, 0.42, 0.6), fill=(30, 6, 7))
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
    fade = 0.75 * np.clip(1 - t / 0.5, 0, 1) ** 1.4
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

def domes(sc, x0, x1, base, k, seed):
    # a terraformer's settlement on the horizon: domes with lattices, a tower with a beacon
    rd = random.Random(seed); x = x0
    while x < x1:
        rw = rd.uniform(18, 34) * k; cx = x + rw
        arc = [(cx + rw * math.cos(t), base - rw * 0.9 * math.sin(t)) for t in np.linspace(0, math.pi, 30)]
        sc.d.polygon(arc, fill=(8, 2, 2)); sc.g.polygon(arc, fill=(0, 0, 0))
        sc.tube(arc, dim(hue((cx % W) / W), 0.55), 1, 5)
        for m in (0.35, 0.65):                          # its lattice
            mer = [(cx + rw * math.cos(t) * (1 - 2 * abs(m - 0.5)) , base - rw * 0.9 * math.sin(t)) for t in np.linspace(0.1, math.pi - 0.1, 14)]
        for f in (0.45, 0.8):
            sc.d.line([(cx - rw * math.sqrt(1 - f * f), base - rw * 0.9 * f), (cx + rw * math.sqrt(1 - f * f), base - rw * 0.9 * f)], fill=dim(ORANGE, 0.35))
        for _ in range(3):
            wx_, wy_ = cx + rd.uniform(-0.5, 0.5) * rw, base - rd.uniform(0.1, 0.5) * rw
            sc.d.point((wx_, wy_), fill=(255, 180, 120)); sc.g.point((wx_, wy_), fill=(200, 110, 60))
        sc.h.ellipse([cx - rw * 1.5, base - rw * 1.4, cx + rw * 1.5, base + rw * 0.4], fill=(45, 14, 8))
        x += rw * 2 + rd.uniform(2, 10) * k
    tx = x0 + (x1 - x0) * 0.62; th = 110 * k
    sc.d.polygon([(tx - 4 * k, base), (tx - 1.5 * k, base - th), (tx + 1.5 * k, base - th), (tx + 4 * k, base)], fill=(6, 1, 1))
    sc.tube([(tx - 4 * k, base), (tx - 1.5 * k, base - th)], dim(ORANGE, 0.45), 1, 4); sc.tube([(tx + 4 * k, base), (tx + 1.5 * k, base - th)], dim(ORANGE, 0.45), 1, 4)
    sc.g.ellipse([tx - 4 * k, base - th - 4 * k, tx + 4 * k, base - th + 4 * k], fill=(255, 70, 70)); sc.h.ellipse([tx - 30 * k, base - th - 30 * k, tx + 30 * k, base - th + 30 * k], fill=(90, 18, 18))
"""
PYRAMID = PYRAMID + EXTRAS + r'''
def skyExtras(sc, hz):
    if globals().get('WIDE_CROP'): return
    lumpyMoon(sc, 160, 300, 26, 3)                       # the bigger moon, by Mars
    lumpyMoon(sc, 992, 418, 12, 9)                       # the smaller, further off
    warship(sc, 950, 318, 160, -7); warship(sc, 1045, 372, 80, -7); warship(sc, 830, 398, 58, -7)

def horizonDomes(sc, hz):
    if globals().get('WIDE_CROP'): return
    domes(sc, 10, 240, 1068, 1.35, 4); domes(sc, 880, 1100, 1062, 1.35, 8)

def mines(sc, hz):
    # the mines under the ground, cut away: a rock face, two lit tunnels, a shaft, miners with lamps, a great drill
    if globals().get('WIDE_CROP'): return
    rk = random.Random(41); top = 1132
    edge = [(x, top + 6 * math.sin(x / 47.0) + 3 * math.sin(x / 13.0)) for x in range(0, W + 10, 10)]
    sc.d.polygon(edge + [(W, H), (0, H)], fill=(13, 3, 2))
    for gl in (sc.glow, sc.halo): gl.paste((0, 0, 0), (0, top + 8, W, H))
    sc.tube(edge, dim(RED, 0.55), 1, 5)
    for k in range(40):                                 # strata
        x = rk.randint(0, W); y = rk.randint(top + 14, H - 4); l = rk.randint(20, 90)
        sc.d.line([(x, y), (x + l, y + rk.randint(-2, 2))], fill=(26, 6, 4))
    tunnels = [(40, 1060, 1168, 1202), (190, 880, 1222, 1252)]
    for x0, x1, y0, y1 in tunnels:
        sc.d.rectangle([x0, y0, x1, y1], fill=(2, 0, 0))
        sc.tube([(x0, y0), (x1, y0)], dim(ORANGE, 0.45), 1, 4); sc.tube([(x0, y1), (x1, y1)], dim(ORANGE, 0.55), 1, 4)
        for lx in range(x0 + 30, x1 - 10, 70):              # lamps along the roof
            sc.g.ellipse([lx - 2, y0 + 2, lx + 2, y0 + 6], fill=(255, 190, 120)); sc.h.ellipse([lx - 26, y0 - 6, lx + 26, y1 + 4], fill=(70, 26, 10))
        for _ in range(6 if y0 < 1200 else 5):              # miners, each with a lamp on his helmet
            mx = rk.randint(x0 + 40, x1 - 60); fy = y1 - 1; hgt = 26
            d_ = rk.choice((-1, 1)); mc = (215, 60, 85)
            for seg in ([(mx, fy - hgt + 6), (mx, fy - 9)], [(mx, fy - 9), (mx - 4, fy)], [(mx, fy - 9), (mx + 4, fy)],
                        [(mx, fy - hgt + 9), (mx + 9 * d_, fy - hgt + 14), (mx + 13 * d_, fy - hgt + 6)]):
                sc.d.line(seg, fill=mc, width=2); sc.g.line(seg, fill=dim(mc, 0.45), width=4)
            sc.d.ellipse([mx - 3, fy - hgt, mx + 3, fy - hgt + 6], outline=mc, width=2)
            lx_, ly_ = mx + 2 * d_, fy - hgt + 1
            sc.g.ellipse([lx_ - 2, ly_ - 2, lx_ + 2, ly_ + 2], fill=(255, 225, 180))
    sx0, sx1 = 118, 142                                  # the shaft down from the surface
    sc.d.rectangle([sx0, top - 2, sx1, 1252], fill=(2, 0, 0))
    sc.tube([(sx0, top), (sx0, 1252)], dim(ORANGE, 0.45), 1, 4); sc.tube([(sx1, top), (sx1, 1252)], dim(ORANGE, 0.45), 1, 4)
    for y in range(top + 6, 1250, 8): sc.d.line([(sx0 + 4, y), (sx1 - 4, y)], fill=(70, 22, 10))
    dx0, dy = 880, 1237                                  # the drill boring on at the lower tunnel's end
    cone = [(dx0, dy - 15), (dx0 + 62, dy), (dx0, dy + 15)]
    sc.d.polygon(cone, fill=(10, 2, 2)); sc.tube(cone + [cone[0]], dim(ORANGE, 0.7), 1, 6)
    for k in range(5):
        x_ = dx0 + 10 * k + 4; h_ = 15 * (1 - (x_ - dx0) / 62)
        sc.tube([(x_, dy - h_), (x_ + 6, dy + h_)], dim(ORANGE, 0.5), 1, 3)
    sc.d.rectangle([dx0 - 46, dy - 12, dx0, dy + 12], fill=(8, 2, 2)); sc.tube([(dx0 - 46, dy - 12), (dx0, dy - 12), (dx0, dy + 12), (dx0 - 46, dy + 12), (dx0 - 46, dy - 12)], dim(RED, 0.6), 1, 4)
    sc.h.ellipse([dx0 + 30, dy - 40, dx0 + 110, dy + 40], fill=(140, 60, 20))
    for _ in range(14):
        ang = rk.uniform(-1.2, 1.2); l = rk.uniform(6, 22)
        sc.g.line([(dx0 + 62, dy), (dx0 + 62 + math.cos(ang) * l, dy + math.sin(ang) * l)], fill=(255, 180, 110), width=1)

def foreground(sc, hz):
    # a single red flower, and a broken chain lying in the dust
    if globals().get('WIDE_CROP'): return
    fx, fy = 452, 1086
    sc.d.line([(fx, 1124), (fx + 2, fy + 6)], fill=(95, 20, 16), width=2)
    sc.d.line([(fx + 1, 1112), (fx - 9, 1102)], fill=(95, 20, 16), width=2)
    rf = random.Random(5)
    for k in range(34):                                 # a ball of fine red threads, a bead at each tip
        ang = k / 34 * math.tau + rf.uniform(-0.1, 0.1); l = rf.uniform(9, 16)
        ex, ey = fx + math.cos(ang) * l, fy + math.sin(ang) * l * 0.9
        sc.d.line([(fx, fy), (ex, ey)], fill=(205, 22, 40)); sc.d.point((ex, ey), fill=(255, 140, 120))
        sc.g.line([(fx, fy), (ex, ey)], fill=(120, 10, 24))
    sc.h.ellipse([fx - 46, fy - 46, fx + 46, fy + 46], fill=(110, 10, 26))
    cx0, cx1 = 610, 905                                  # the chain
    pts = [(cx0 + (cx1 - cx0) * t, 1094 + 16 * math.sin(math.pi * t) - 6 * t) for t in np.linspace(0, 1, 15)]
    for k, (x, y) in enumerate(pts[:-2]):
        col = dim(ORANGE, 0.75)
        if k % 2 == 0:
            sc.d.ellipse([x - 13, y - 7, x + 13, y + 7], outline=(0, 0, 0), width=5)
            sc.d.ellipse([x - 13, y - 7, x + 13, y + 7], outline=mix(col, WHITE, 0.2), width=2); sc.g.ellipse([x - 13, y - 7, x + 13, y + 7], outline=dim(col, 0.6), width=4)
        else:
            sc.d.line([(x - 12, y), (x + 12, y)], fill=(0, 0, 0), width=6); sc.d.line([(x - 12, y), (x + 12, y)], fill=mix(col, WHITE, 0.2), width=2); sc.g.line([(x - 12, y), (x + 12, y)], fill=dim(col, 0.6), width=4)
    bx, by = pts[-2]                                     # the last link burst open, its pieces thrown clear
    sc.d.arc([bx - 13, by - 7, bx + 13, by + 7], 200, 520 - 110, fill=mix(dim(ORANGE, 0.75), WHITE, 0.2), width=2)
    sc.g.ellipse([bx + 8, by - 6, bx + 16, by + 2], fill=(255, 200, 140)); sc.h.ellipse([bx - 30, by - 30, bx + 30, by + 30], fill=(120, 50, 18))
    for (ox, oy, rot) in ((30, 4, 0), (52, 12, 1)):
        x, y = bx + ox, by + oy
        if rot: sc.d.line([(x - 9, y - 3), (x + 9, y + 3)], fill=dim(ORANGE, 0.6), width=2)
        else: sc.d.arc([x - 10, y - 6, x + 10, y + 6], 20, 300, fill=dim(ORANGE, 0.6), width=2)
'''
FAR_WOLVES = '''    for x, kk, d, howl in ((118, 0.8, 1, False), (438, 0.62, 1, True), (520, 0.5, -1, False), (612, 0.55, 1, False),
                           (668, 0.7, -1, True), (1010, 0.85, -1, False)):       # more of the pack, further back
        wolf(x, hz - 4 * kk, kk, d, howl)
'''
src = src.replace("def slingblade():", PYRAMID + "\ndef slingblade():", 1)
hl = "    sc.tube([(0, hz), (W, hz)], dim(ORANGE, 0.6), 2, 8)\n"
i_ = src.index(hl, src.index("def slingblade():")); src = src[:i_ + len(hl)] + "    pyramidReflection(sc, hz)\n    mines(sc, hz)\n" + src[i_ + len(hl):]
wl = "    for x, kk, d, howl in ((205, 2.3, 1, True)"
i_ = src.index(wl); src = src[:i_] + FAR_WOLVES + src[i_:]
tl = "    s, a, sh = title('SLINGBLADE'"
i_ = src.index(tl); src = src[:i_] + "    horizonDomes(sc, hz)\n    foreground(sc, hz)\n" + src[i_:]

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
        G['domes'](sc, 1640, 1900, hz, 0.75, 4); G['domes'](sc, 2600, 2830, hz, 0.75, 8)
    w['wideExtras'] = wideExtras
    w['src'] = src                                      # its slingblade() runs art.py's scene from this source
    w['slingblade']()
