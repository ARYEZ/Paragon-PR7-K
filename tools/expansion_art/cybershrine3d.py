# CYBERSHRINE's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (a great machine ring hanging over the city with cables from it, a calm android face of light
# within it, eyes closed, towers with glyph signs, a lone figure on a rooftop looking up, rain), now built in depth
# (neon3d.py): the city's towers in perspective round a street, the cables running from the ring down to their roofs,
# the ring and its face (art.py's own drawing, carried over) hanging in the sky beyond. Our own design: no character.
#
#   python3 -I tools/expansion_art/cybershrine3d.py <fonts folder> <out folder> [tall|wide]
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

# ---- the ring and its face, drawn by art.py's own code on black, cut out as a picture ----
body = src[src.index("def cybershrine():"):]
body = body[:body.index("    # the city:")]
body = body.split('\n', 1)[1]
body = body.replace("    sc.sky(hz, low=(130, 22, 56), high=(4, 0, 4), power=2.4)\n", "")
start = body.index("    for k in range(12):                                # cables")
end = body.index("    ring = lambda rad:")
body = body[:start] + body[end:]                                   # its own flat cables are left out: ours are in 3D
fn = "def _ringFace():\n" + body + "    return sc.render()\n"
g['W'], g['H'] = 1100, 1260
exec(compile(fn, 'ringface', 'exec'), g)
rf = g['_ringFace']()
RCX, RCY, RR = 550, 525, 300
ring = rf.crop((RCX - RR, RCY - RR, RCX + RR, RCY + RR))
circ = Image.new('L', ring.size); ImageDraw.Draw(circ).ellipse([4, 4, 2 * RR - 4, 2 * RR - 4], fill=255)
circ = circ.filter(ImageFilter.GaussianBlur(10))

if MODE == 'tall':
    CAM, TARGET = (0.0, -4.0, 17.0), (0.0, 100.0, 34.0)
    v = View(g, 1100, 1260, 2, CAM, TARGET, 600, 550, 700)
else:
    CAM, TARGET = (-16.0, -6.0, 17.0), (4.0, 100.0, 34.0)
    v = View(g, 2840, 570, 2, CAM, TARGET, 420, 2150, 300, hue0=0.55)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
r = random.Random(64)

# ---- the sky: deep magenta at the horizon, black above ----
hzS = int(v.hz * S)
for y in range(HS):
    t = min(1, max(0, (hzS - y) / max(1, hzS)))
    ad.line([(0, y), (WS, y)], fill=mix((120, 20, 52), (4, 0, 4), t ** 0.6) if y < hzS else mix((120, 20, 52), (8, 1, 5), min(1, (y - hzS) / max(1, HS - hzS)) ** 0.5))

# ---- the ring, hung in the sky ----
RC = (0.0, 125.0, 62.0) if MODE == 'tall' else (14.0, 110.0, 44.0)
RW = 40.0                                                          # its outer band's radius, in the world
c = P(RC); scale = v.px(RW, RC) / 262.0
sz = int(2 * RR * scale)
ringS = ring.resize((sz, sz), Image.LANCZOS); circS = circ.resize((sz, sz), Image.LANCZOS)
lay = Image.new('RGB', (WS, HS)); lay.paste(ringS, (int(c[0] - sz / 2), int(c[1] - sz / 2)), circS)
v.art = ImageChops.add(v.art, lay); ad = ImageDraw.Draw(v.art); v.ad = ad
hd.ellipse([c[0] - 200 * scale, c[1] - 200 * scale, c[0] + 200 * scale, c[1] + 200 * scale], fill=(70, 16, 40))

# ---- the city's towers, round a street running towards the ring ----
def windows(view, fc, rd, rgd, nc):
    q = [view.proj(p) for p in fc['pts']]
    rr = random.Random(int(abs(sum(q[0])) * 7))
    cols, rows = fc['grid']
    for i in range(cols):
        for j in range(rows):
            if rr.random() > 0.2: continue
            u, w = (i + 0.5) / cols, (j + 0.5) / rows
            a_ = np.add(np.multiply(q[0], 1 - u), np.multiply(q[1], u)); b_ = np.add(np.multiply(q[3], 1 - u), np.multiply(q[2], u))
            p_ = np.add(np.multiply(a_, 1 - w), np.multiply(b_, w))
            s_ = min(2.5 * S, max(1.0, 0.25 * math.dist(q[0], q[1]) / cols))
            rd.rectangle([p_[0] - s_, p_[1] - s_ * 1.4, p_[0] + s_, p_[1] + s_ * 1.4], fill=dim(nc, 0.6) + (255,))
def glyphs(view, fc, rd, rgd, nc):                                 # a sign of stacked glyphs of our own: hooks and bars
    q = [view.proj(p) for p in fc['pts']]
    rr = random.Random(int(abs(sum(q[1])) * 3))
    col = g['hue'](rr.random()); n = 4
    for j in range(n):
        w0, w1 = (j + 0.2) / n, (j + 0.8) / n
        A = np.add(np.multiply(q[0], 1 - w0), np.multiply(q[3], w0)); B = np.add(np.multiply(q[1], 1 - w0), np.multiply(q[2], w0))
        C = np.add(np.multiply(q[0], 1 - w1), np.multiply(q[3], w1)); D = np.add(np.multiply(q[1], 1 - w1), np.multiply(q[2], w1))
        m1 = np.add(np.multiply(A, 0.75), np.multiply(B, 0.25)); m2 = np.add(np.multiply(A, 0.25), np.multiply(B, 0.75))
        mid = np.add(np.multiply(np.add(A, B), 0.25), np.multiply(np.add(C, D), 0.25))
        lw = max(1, int(math.dist(q[0], q[1]) / 10))
        pts = [tuple(m1), tuple(m2), tuple(mid), tuple(np.add(np.multiply(C, 0.5), np.multiply(D, 0.5)))]
        rd.line(pts, fill=mix(col, WHITE, 0.35) + (255,), width=lw); rgd.line(pts, fill=dim(col, 0.8), width=lw * 4)
def tower(x0, x1, y0, y1, h, group=1, sign=None):
    nw, nh, ns = max(1, int((x1 - x0) / 1.4)), max(1, int(h / 1.8)), max(1, int((y1 - y0) / 1.4))
    def F(pts, n, grid): v.face(group, pts, n, detail=windows); v.faces[-1]['grid'] = grid
    F([(x1, y0, 0), (x1, y1, 0), (x1, y1, h), (x1, y0, h)], (1, 0, 0), (ns, nh))
    F([(x0, y1, 0), (x0, y0, 0), (x0, y0, h), (x0, y1, h)], (-1, 0, 0), (ns, nh))
    F([(x0, y0, 0), (x1, y0, 0), (x1, y0, h), (x0, y0, h)], (0, -1, 0), (nw, nh))
    F([(x1, y1, 0), (x0, y1, 0), (x0, y1, h), (x1, y1, h)], (0, 1, 0), (nw, nh))
    v.face(group, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], (0, 0, 1), fill=(14, 3, 8))
    if sign:                                                       # a glyph sign on the face towards the street
        side, z0 = sign; xs = x1 if side < 0 else x0; d = 0.5 * -side
        yA, yB = y0 + 0.6, y0 + 1.8; zt = min(h - 1, z0 + 7)
        v.face(2, [(xs + d, yA, z0), (xs + d, yB, z0), (xs + d, yB, zt), (xs + d, yA, zt)] if side < 0 else
                  [(xs + d, yB, z0), (xs + d, yA, z0), (xs + d, yA, zt), (xs + d, yB, zt)], (-side, 0, 0), detail=glyphs, fill=(10, 2, 6))
rt = random.Random(7); TOPS = []
STREET = 5.0
for side in (-1, 1):
    y = 16.0
    while y < 160:
        d = rt.uniform(4, 9); lane = 0
        x_in = STREET + rt.uniform(0, 1)
        while lane < 4:
            w_ = rt.uniform(5, 9)
            near = lane == 0
            h = rt.uniform(5, 14) * (1.1 if near else 1.0) * (0.7 + 0.016 * y)
            if near and abs(y - 34) < 6 and side > 0: h = 9.0           # the rooftop the figure stands on, low
            xa, xb = (x_in, x_in + w_) if side > 0 else (-x_in - w_, -x_in)
            if MODE == 'wide' and xa < -40: break
            tower(xa, xb, y, y + d, h, sign=(side, rt.uniform(3, 8)) if near and rt.random() < 0.45 else None)
            TOPS.append(((xa + xb) / 2, y + d / 2, h))
            x_in += w_ + rt.uniform(1, 3); lane += 1
        y += d + rt.uniform(1.5, 4)
    if False:                                                      # (the city spreading under the title: too near, taken out)
        for _ in range(140):
            xa = rt.uniform(-170, -35); ya = rt.uniform(70, 190); w_ = rt.uniform(5, 10)
            tower(xa, xa + w_, ya, ya + rt.uniform(5, 10), rt.uniform(8, 24))

# ---- cables from the ring's lower half down to the roofs, behind the towers ----
rc = random.Random(3)
cand = sorted(TOPS, key=lambda t: -t[2])[:40]
for k in range(14):
    a0 = math.pi * (0.08 + 0.84 * k / 13)
    sp = np.array([RC[0] + RW * 0.95 * math.cos(a0), RC[1], RC[2] - RW * 0.95 * math.sin(a0)])
    tx, ty, th = rc.choice(cand); ep = np.array([tx, ty, th])
    pts = []
    for t in np.linspace(0, 1, 40):
        p = sp + (ep - sp) * t; p[2] -= 9 * math.sin(math.pi * t)
        if v.depth(p) > 1: pts.append(P(tuple(p)))
    if len(pts) > 1:
        ad.line(pts, fill=(10, 1, 6), width=int(4 * S)); ad.line(pts, fill=dim(hue(k / 13), 0.7), width=max(1, S))
        gd.line(pts, fill=dim(hue(k / 13), 0.4), width=5 * S)

# ---- the street: wet, a faint grid ----
for k in range(-30, 31, 2):
    ad.line([P((k, CAM[1] + 2, 0)), P((k, 160, 0))], fill=dim(GRIDC, 0.35), width=max(1, S))
for yy in range(int(CAM[1]) + 3, 160, 3):
    ad.line([P((-30, yy, 0)), P((30, yy, 0))], fill=dim(GRIDC, 0.3), width=max(1, S))

# ---- the lone figure on the low rooftop, looking up at the ring ----
FX, FY, FZ = STREET + 2.5, 34.0, 9.0
for sx in (-1, 1): v.box(4, FX + sx * 0.14 - 0.08, FX + sx * 0.14 + 0.08, FY - 0.1, FY + 0.1, FZ, FZ + 0.85)
v.box(4, FX - 0.26, FX + 0.26, FY - 0.15, FY + 0.15, FZ + 0.85, FZ + 1.65, fill=(4, 0, 2))
v.sphere(4, (FX, FY + 0.05, FZ + 1.88), 0.18, n=6)
mask = v.render_faces()
ad, gd = v.ad, v.gd
fp = P((FX, FY, FZ + 0.9)); fr = v.px(2.5, (FX, FY, FZ))
hd.ellipse([fp[0] - fr, fp[1] - fr * 0.4, fp[0] + fr, fp[1] + fr * 0.4], fill=(90, 24, 40))

# ---- rain ----
rr_ = random.Random(12)
for _ in range(700 if MODE == 'tall' else 1500):
    x, y = rr_.uniform(-50, WS), rr_.uniform(-50, HS); L = rr_.uniform(16, 50) * S
    ad.line([(x, y), (x - L * 0.18, y + L)], fill=dim((255, 120, 150), rr_.uniform(0.12, 0.35)), width=max(1, S // 2 + 1))
out = v.render(halo=90)
scene = out.resize((v.W, v.H), Image.LANCZOS)

# ---- the title, as before ----
g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('CYBERSHRINE', 'ZenDots-Regular.ttf', 104, 130, 'tube', spacing=4)
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_CS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    w['finish'](np.asarray(scene, np.float32), (S_, A_, SH_ * 0), 'CS')
