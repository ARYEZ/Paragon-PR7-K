# SUPERPOSITION's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a corridor of doors running away to a point of light, one near door ajar, a figure standing
# in it three times over, each copy a little apart: the same man in other versions of his life; the title doubled),
# now built in depth (neon3d.py): the corridor's ribs and walls solid, a door in every bay with its handle lit, the ajar
# door swung open on its hinge with light spilling out across the floor, the man solid in the middle with his other
# selves as ghosts either side. Our own design: nothing from the series (no box, no corridor of its own).
#
#   python3 -I tools/expansion_art/superposition3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'tall'
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
sys.path.insert(0, HERE)
from neon3d import View
mix, dim, hue, WHITE = g['mix'], g['dim'], g['hue'], g['WHITE']
PINK, RED, ORANGE, GRIDC = g['PINK'], g['RED'], g['ORANGE'], g['GRIDC']

def draw(camz):
    CAM, TARGET = (0.0, 0.0, camz), (0.0, 100.0, camz)          # a level camera in the corridor (camz < 0: its mirror)
    if MODE == 'tall':
        v = View(g, 1100, 1260, 2, CAM, TARGET, 560, 550, 640 + (0 if camz > 0 else 0))
    else:
        v = View(g, 2840, 570, 2, CAM, TARGET, 190, 2420, 285, hue0=0.6)
    S, WS, HS = v.S, v.WS, v.HS
    P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
    HW, HT = 3.0, 4.2                                          # the corridor's half width and height
    Y0, BAY, YEND = 1.2, 3.5, 95.0

    for y in range(HS): ad.line([(0, y), (WS, y)], fill=(6, 1, 4))

    # ---- the light at the far end: an open doorway, white-hot ----
    far = [P((-0.55, YEND, 0)), P((-0.55, YEND, 2.3)), P((0.55, YEND, 2.3)), P((0.55, YEND, 0))]
    fc = P((0, YEND, 1.15)); fr = v.px(1.2, (0, YEND, 0))
    hd.ellipse([fc[0] - fr * 2.5, fc[1] - fr * 3, fc[0] + fr * 2.5, fc[1] + fr * 3], fill=(255, 150, 120))
    gd.polygon(far, fill=(255, 225, 210)); ad.polygon(far, fill=(255, 235, 225))

    # ---- the floor's lines running to the light ----
    for i in range(-6, 7):
        v.line3d((i * 0.5, Y0, 0.01), (i * 0.5, YEND, 0.01), dim(GRIDC, 0.55), 1.0, 3, steps=40, dimGlow=0.5)
    for y in np.arange(Y0, YEND, BAY / 2):
        v.line3d((-HW, y, 0.01), (HW, y, 0.01), dim(GRIDC, 0.4 * min(1, 12 / y) ** 0.5), 1.0, 3, dimGlow=0.4)

    # ---- the corridor: ribs, the walls between them, a door in every bay ----
    AJAR = (1, Y0 + BAY * 0.5)                                # the near right bay's door stands ajar
    DOORW, DOORH = 1.1, 2.5
    handles, frames, ajarInfo = [], [], None
    for k, y in enumerate(np.arange(Y0, YEND, BAY)):
        t = 0.07
        v.box(3, -HW - 0.2, -HW + 0.1, y - t, y + t, 0, HT)                      # the rib: two posts and a lintel
        v.box(3, HW - 0.1, HW + 0.2, y - t, y + t, 0, HT)
        v.box(3, -HW - 0.2, HW + 0.2, y - t, y + t, HT - 0.25, HT)
        if y + BAY >= YEND: break
        yc = y + BAY / 2
        for side in (-1, 1):
            x = side * HW
            d0, d1 = yc - DOORW / 2, yc + DOORW / 2
            wall = lambda a, b, z0, z1: [(x, a, z0), (x, b, z0), (x, b, z1), (x, a, z1)][::(-side)]
            n = (-side, 0, 0)
            v.face(4, wall(y + t, d0, 0, HT), n, fill=(10, 3, 6)); v.face(4, wall(d1, y + BAY - t, 0, HT), n, fill=(10, 3, 6))
            v.face(4, wall(d0, d1, DOORH, HT), n, fill=(10, 3, 6))
            if side == 1 and k == 1:                                             # the ajar door, swung in on its hinge
                ang = math.radians(38)
                hx, hy = x, d1                                                    # hinged at the far edge
                ex, ey = hx - DOORW * math.sin(ang), hy - DOORW * math.cos(ang)
                v.face(5, [(hx, hy, 0), (ex, ey, 0), (ex, ey, DOORH), (hx, hy, DOORH)], (math.cos(ang), -math.sin(ang), 0))
                ajarInfo = (x, d0, d1, ex, ey)
            else:
                v.face(4, wall(d0, d1, 0, DOORH), n, fill=(16, 4, 9))
                handles.append((x - side * 0.04, d0 + 0.15 if side < 0 else d1 - 0.15, 1.05))
                frames.append([(x - side * 0.02, d0, 0), (x - side * 0.02, d0, DOORH), (x - side * 0.02, d1, DOORH), (x - side * 0.02, d1, 0)])
    v.face(2, [(-HW, Y0, HT), (HW, Y0, HT), (HW, YEND, HT), (-HW, YEND, HT)], (0, 0, -1), fill=(8, 2, 5), seams=False)
    A1 = v.render_faces(); ad, gd = v.ad, v.gd
    for k_, fr_ in enumerate(frames):                          # each door's frame as neon, dimmer with distance
        dd = max(1.0, fr_[0][1]); pts = [P(p) for p in fr_]
        c_ = v.neon(np.mean([q[0] for q in pts])); v.tube(pts, dim(c_, 0.5 + 0.5 * min(1, 6 / dd)), 1.4, 6)
    for h_ in [h for h in handles if h[1] > 5]:                                         # the handles lit
        q = P(h_); rr = max(1.0, v.px(0.05, h_))
        gd.ellipse([q[0] - rr * 3, q[1] - rr * 3, q[0] + rr * 3, q[1] + rr * 3], fill=dim(ORANGE, 0.8))
        ad.ellipse([q[0] - rr, q[1] - rr, q[0] + rr, q[1] + rr], fill=mix(ORANGE, WHITE, 0.5))
    # the doorway behind the ajar door, bright, and its light spilling across the floor to the left
    x, d0, d1, ex, ey = ajarInfo
    gap = [P((x, d0, 0)), P((x, d1, 0)), P((x, d1, DOORH)), P((x, d0, DOORH))]
    spill = [P((x, d0, 0.01)), P((x, d1, 0.01)), P((-HW, d1 + 2.2, 0.01)), P((-HW, d0 - 0.4, 0.01))]
    lit = Image.new('RGB', (WS, HS)); ld = ImageDraw.Draw(lit)
    ld.polygon(spill, fill=(80, 28, 20)); ld.polygon(gap, fill=(235, 80, 95))
    door = [P((x, d1, 0)), P((ex, ey, 0)), P((ex, ey, DOORH)), P((x, d1, DOORH))]
    lit_ = lit.filter(ImageFilter.GaussianBlur(6 * S))
    dm = Image.new('L', (WS, HS)); ImageDraw.Draw(dm).polygon(door, fill=255)
    v.art = ImageChops.add(v.art, Image.composite(Image.new('RGB', (WS, HS)), lit_, dm))
    v.glow = ImageChops.add(v.glow, Image.composite(Image.new('RGB', (WS, HS)), lit.point(lambda q: q // 2), dm))
    v.ad = ImageDraw.Draw(v.art); v.gd = ImageDraw.Draw(v.glow); ad, gd = v.ad, v.gd
    v.tube(door + [door[0]], ORANGE, 2.0, 8)
    hd.polygon(spill, fill=(60, 20, 14))

    # ---- the man, three times over: solid in the middle, his other selves ghosts either side, a little apart ----
    def figure(fx, fy, h=1.8):
        """A man in a long coat, his back to us, as a mask: coat, legs, head, in the vertical plane y = fy."""
        m = Image.new('L', (WS, HS)); d = ImageDraw.Draw(m)
        W_ = lambda x, z: P((fx + x, fy, z))
        coat = [(-0.21, 1.48), (0.21, 1.48), (0.27, 1.3), (0.29, 0.5), (0.22, 0.45), (-0.22, 0.45), (-0.29, 0.5), (-0.27, 1.3)]
        d.polygon([W_(*p) for p in coat], fill=255)
        for sx_ in (-1, 1):
            d.polygon([W_(sx_ * 0.04, 0.5), W_(sx_ * 0.16, 0.5), W_(sx_ * 0.14, 0.0), W_(sx_ * 0.05, 0.0)], fill=255)
            d.polygon([W_(sx_ * 0.2, 1.44), W_(sx_ * 0.3, 1.36), W_(sx_ * 0.31, 0.78), W_(sx_ * 0.24, 0.8)], fill=255)   # arms
        d.polygon([W_(-0.06, 1.48), W_(0.06, 1.48), W_(0.06, 1.56), W_(-0.06, 1.56)], fill=255)
        hc = W_(0, 1.67); hr = v.px(0.11, (fx, fy, 1))
        d.ellipse([hc[0] - hr, hc[1] - hr * 1.2, hc[0] + hr, hc[1] + hr * 1.2], fill=255)
        return m
    FY = 5.2; FX = -0.8
    out = v.render()
    oa = np.asarray(out, np.float32)
    fig = []
    for k_, (dx, dy, col, solid) in enumerate(((-0.42, 0.35, PINK, False), (0.42, 0.35, ORANGE, False), (0.0, 0.0, mix(PINK, WHITE, 0.45), True))):
        m = figure(FX + dx, FY + dy)
        M = np.asarray(m, np.float32)[..., None] / 255
        edge = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(3))
        E = np.asarray(edge, np.float32)[..., None] / 255
        Eg = np.asarray(edge.filter(ImageFilter.GaussianBlur(7 * S)), np.float32)[..., None] / 255
        c = np.array(col, np.float32)
        if solid:
            oa = oa * (1 - M) + np.array((4, 1, 3), np.float32) * M
            oa = oa + c * E * 1.0 + c * Eg * 2.2
        else:
            oa = oa * (1 - 0.55 * M) + c * 0.06 * M                  # a ghost: half there, its outline a little dimmer
            oa = oa + c * E * 0.6 + c * Eg * 1.4

    return oa, v

oa, v = draw(1.15)
ra, _ = draw(-1.15)                                        # the glossy floor: the corridor seen from below it, flipped
cyS = int(v.CY)
rows = np.clip(2 * cyS - np.arange(v.HS), 0, v.HS - 1)
refl = ra[rows]
fadeR = np.clip((np.arange(v.HS) - cyS) / (v.HS - cyS), 0, 1)[:, None, None]
k_ = (fadeR > 0) * (0.62 * (1 - fadeR) ** 1.2 + 0.05)
oa = oa + refl * k_
scene = Image.fromarray(np.clip(oa, 0, 255).astype(np.uint8)).resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('SUPERPOSITION', 'Exo2%5Bwght%5D.ttf', 96, 120, 'clean', spacing=10, variation=[250])
s = np.maximum(s, np.roll(np.roll(s, 14, axis=1), 10, axis=0) * 0.45)    # its other self, a little apart
al = np.maximum(al, np.roll(np.roll(al, 14, axis=1), 10, axis=0) * 0.45)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_SP.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32)
    w['finish'](sa, (S_, A_, SH_ * 0), 'SP')
