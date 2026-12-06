# HIGHNOON's pictures in 3D (the owner's ask: every expansion in the style of CHROMEFURY's chase and PLAYGROUND):
# the picture as approved (the old West seen from the operators' side: a control room at night, the moon over the
# mesas through its long window, the lattice of the dome the park is built under, and the frontier town as a glowing
# model on the table), now built in depth (neon3d.py): standing behind the table, the model rising off it, the
# console along the window, the mesas, the moon and the dome outside. Our own room: no series' set copied. The two
# operators and the rider are left out (the owner prefers pictures without people; they can be put back).
#
#   python3 -I tools/expansion_art/highnoon3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageFont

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

CAM, TARGET = (0.0, -15.0, 13.0), (0.0, 16.0, 5.0)
if MODE == 'tall':
    v = View(g, 1100, 1260, 2, CAM, TARGET, 840, 550, 740)
else:
    v = View(g, 2840, 570, 2, CAM, TARGET, 400, 2130, 270, hue0=0.5)
S, WS, HS = v.S, v.WS, v.HS
P, ad, gd, hd = v.proj, v.ad, v.gd, v.hd
WY, WX, WZ0, WZ1 = 22.0, 17.0, 4.2, 20.5                             # the window: its wall, half width, sill, top

# ---- outside: the night sky, the moon, the dome's lattice, the mesas ----
hz = P((0, 2000, 0))[1]
for y in range(HS):
    t = min(1, max(0, (y - (hz - 700 * S)) / (700 * S)))
    ad.line([(0, y), (WS, y)], fill=mix((5, 0, 4), (64, 10, 20), t ** 1.4))
rs = random.Random(97)
for _ in range(int(500 * WS / 2200)):
    x, y = rs.uniform(0, WS), rs.uniform(0, hz); b_ = rs.uniform(0.3, 1)
    ad.point((x, y), fill=dim((255, 220, 210), b_))
    if b_ > 0.85: gd.point((x, y), fill=(120, 80, 70))
for y in range(int(hz), HS): ad.line([(0, y), (WS, y)], fill=mix((26, 6, 10), (8, 2, 4), min(1, (y - hz) / (160 * S))))
hd.ellipse([WS / 2 - 500 * S, hz - 80 * S, WS / 2 + 500 * S, hz + 80 * S], fill=(50, 8, 14))
mq = P((90, 600, 105)); mr = v.px(16, (90, 600, 105))                   # a crescent moon
ad.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(255, 210, 190)); gd.ellipse([mq[0] - mr, mq[1] - mr, mq[0] + mr, mq[1] + mr], fill=(110, 60, 50))
ad.ellipse([mq[0] - mr * 0.6, mq[1] - mr * 1.2, mq[0] + mr * 1.4, mq[1] + mr * 0.8], fill=(8, 1, 5)); gd.ellipse([mq[0] - mr * 0.6, mq[1] - mr * 1.2, mq[0] + mr * 1.4, mq[1] + mr * 0.8], fill=(0, 0, 0))
hd.ellipse([mq[0] - mr * 3, mq[1] - mr * 3, mq[0] + mr * 3, mq[1] + mr * 3], fill=(40, 16, 16))
DC, DR = np.array((0, 380, -30.0)), 430.0                              # the dome over the whole park
for k in range(1, 8):
    lat = k / 15 * math.pi / 2
    pts = [P(DC + DR * np.array((math.cos(lat) * math.cos(t), math.cos(lat) * math.sin(t), math.sin(lat)))) for t in np.linspace(math.pi * 0.1, math.pi * 0.9, 70)]
    v.tube(pts, dim(PINK, 0.35), 0.8, 3, 0.5)
for k in range(-8, 9):
    th = math.pi / 2 + k * 0.085
    pts = [P(DC + DR * np.array((math.cos(lat) * math.cos(th), math.cos(lat) * math.sin(th), math.sin(lat)))) for lat in np.linspace(0.06, math.pi / 2, 40)]
    pts = [q for q in pts if -500 < q[1] < HS + 500]
    if len(pts) > 1: v.tube(pts, dim(PINK, 0.35), 0.8, 3, 0.5)
def mesa(cx, cy, w, d, h, seed, tk=0.72):
    rm = random.Random(seed); n = 10
    out = [(cx + w * math.cos(t) * rm.uniform(0.85, 1.1), cy + d * math.sin(t) * rm.uniform(0.85, 1.1)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
    top = [(cx + (x - cx) * tk, cy + (y - cy) * tk) for x, y in out]
    for i in range(n):
        j = (i + 1) % n
        v.face(0, [(*out[i], 0), (*out[j], 0), (*top[j], h), (*top[i], h)], seams=True, fill=(16, 4, 8))
    v.face(0, [(*p, h) for p in top], (0, 0, 1), fill=(22, 6, 10))
for args in ((-260, 900, 110, 40, 70, 1), (-60, 1300, 170, 50, 120, 2), (170, 1000, 120, 40, 85, 3), (420, 1400, 160, 60, 140, 4), (-520, 1300, 150, 50, 100, 5),
             (60, 950, 34, 20, 120, 6, 0.8), (-150, 1050, 22, 14, 140, 7, 0.55), (300, 1150, 26, 16, 150, 8, 0.6), (-380, 1000, 40, 22, 95, 9, 0.8)):
    mesa(*args)
v.render_faces(); ad, gd = v.ad, v.gd
for _ in range(60):                                                    # the park's lights, far off
    q = P((rs.uniform(-260, 260), rs.uniform(200, 700), 0.5)); ad.point(q, fill=(255, 150, 90)); gd.ellipse([q[0] - S, q[1] - S, q[0] + S, q[1] + S], fill=(160, 60, 30))

# ---- the room: the wall round the window, the ceiling, the console, the table ----
RX, CZ, NY = 34.0, 23.0, -6.0
wallN = (0, -1, 0)
v.face(1, [(-RX, WY, 0), (RX, WY, 0), (RX, WY, WZ0), (-RX, WY, WZ0)], wallN, seams=False, fill=(12, 3, 6))
v.face(1, [(-RX, WY, WZ1), (RX, WY, WZ1), (RX, WY, CZ), (-RX, WY, CZ)], wallN, seams=False, fill=(12, 3, 6))
v.face(1, [(-RX, WY, WZ0), (-WX, WY, WZ0), (-WX, WY, WZ1), (-RX, WY, WZ1)], wallN, seams=False, fill=(12, 3, 6))
v.face(1, [(WX, WY, WZ0), (RX, WY, WZ0), (RX, WY, WZ1), (WX, WY, WZ1)], wallN, seams=False, fill=(12, 3, 6))
v.face(1, [(-RX, NY, CZ), (-RX, WY, CZ), (RX, WY, CZ), (RX, NY, CZ)], (0, 0, -1), fill=(10, 2, 5))
v.face(1, [(-RX, NY, 0), (-RX, WY, 0), (-RX, WY, CZ), (-RX, NY, CZ)], (1, 0, 0), fill=(12, 3, 6))
v.face(1, [(RX, WY, 0), (RX, NY, 0), (RX, NY, CZ), (RX, WY, CZ)], (-1, 0, 0), fill=(12, 3, 6))
v.box(2, -16, 16, 18.5, 21.5, 0, 3.0)
v.box(2, -RX, -RX + 3, -4, 18, 0, 3.0); v.box(2, RX - 3, RX, -4, 18, 0, 3.0)   # desks along the side walls                                  # the console under the window
v.render_faces(); ad, gd = v.ad, v.gd
for k in range(1, 6):                                                  # the mullions
    x = -WX + 2 * WX * k / 6; v.line3d((x, WY - 0.05, WZ0), (x, WY - 0.05, WZ1), dim(RED, 0.5), 2.2, 2.5, dimGlow=0.5)
v.tube([P(p) for p in ((-WX, WY, WZ0), (WX, WY, WZ0), (WX, WY, WZ1), (-WX, WY, WZ1), (-WX, WY, WZ0))], dim(RED, 0.8), 2.4, 4, 0.6)
for x0 in (-11, 3, 9):                                                 # reflections on the glass
    ad.line([P((x0, WY - 0.1, WZ1 - 0.5)), P((x0 + 2.5, WY - 0.1, WZ0 + 0.5))], fill=(40, 12, 18), width=int(4 * S))
for k in range(8):                                                     # the console's screens, slanted towards us
    x0 = -15 + k * 3.75; c = hue(k / 7)
    q = [P((x0 + 0.3, 18.8, 3.0)), P((x0 + 3.3, 18.8, 3.0)), P((x0 + 3.3, 19.8, 5.0)), P((x0 + 0.3, 19.8, 5.0))]
    ad.polygon(q, fill=dim(c, 0.22)); v.tube(q + [q[0]], dim(c, 0.8), 1, 4)
    gr = [P((x0 + 0.6 + j * 0.27, 19.3, 3.9 + 0.75 * abs(math.sin(j * 0.7 + k)))) for j in range(11)]
    ad.line(gr, fill=dim(WHITE, 0.6), width=max(1, S))
    for j in range(4):
        q2 = P((x0 + 0.8 + j * 0.6, 18.4, 2.6)); gd.ellipse([q2[0] - 2 * S, q2[1] - 2 * S, q2[0] + 2 * S, q2[1] + 2 * S], fill=dim(c, 0.9 if (j + k) % 3 else 0.3))

for sd in (-1, 1):                                                     # monitor walls over the side desks
    xw = sd * (RX - 0.05)
    for i in range(6):
        for j in range(3):
            y0 = -2 + i * 3.4; z0 = 5 + j * 3.2; c = v.neon(P((xw, y0, z0))[0])
            q = [P((xw, y0, z0)), P((xw, y0 + 3, z0)), P((xw, y0 + 3, z0 + 2.7)), P((xw, y0, z0 + 2.7))]
            ad.polygon(q, fill=dim(c, 0.12)); v.tube(q + [q[0]], dim(c, 0.55), 1, 3)
            rk = random.Random(i * 7 + j * 3 + sd)
            gr = [P((xw, y0 + 0.3 + t * 2.4, z0 + 0.5 + 1.6 * rk.random())) for t in np.linspace(0, 1, 9)]
            ad.line(gr, fill=dim(WHITE, 0.4), width=max(1, S))
for x0 in ((-12, 0, 12) if MODE == 'wide' else ()):                  # light strips along the ceiling (the wide picture only: in the tall one they touched the title)
    v.line3d((x0, 14, CZ - 0.05), (x0, WY - 1, CZ - 0.05), dim(mix(PINK, WHITE, 0.3), 0.75), 2.2, 6)
for k in range(0, 13):                                                 # the floor's grid, and the window's reflection in it
    y0 = NY + k * (WY - NY) / 12; v.line3d((-RX, y0, 0.01), (RX, y0, 0.01), dim(GRIDC, 0.35 * (k / 12) ** 0.5 + 0.1), 1, 3)
for k in range(-6, 7):
    v.line3d((k * RX / 6, NY, 0.01), (k * RX / 6, WY, 0.01), dim(GRIDC, 0.3), 1, 3)
for x0 in ((-12, 0, 12) if MODE == 'wide' else ()): v.line3d((x0, 14, -CZ + 0.05), (x0, WY - 1, -CZ + 0.05), dim(PINK, 0.12), 1, 4)
TX, TY, TR, TZ = 0.0, 4.0, 8.0, 3.4                                    # the table
v.cyl(3, (TX, TY, 0), (TX, TY, TZ - 0.6), 2.6, n=24)
v.cyl(3, (TX, TY, 0), (TX, TY, 0.3), 4.5, n=32)
v.render_faces(); ad, gd = v.ad, v.gd
v.cyl(3, (TX, TY, TZ - 0.6), (TX, TY, TZ), TR, n=48)
v.render_faces(); ad, gd = v.ad, v.gd
v.tube([P((TX + TR * math.cos(t), TY + TR * math.sin(t), TZ + 0.02)) for t in np.linspace(0, 2 * math.pi, 120)], PINK, 2, 9)
v.tube([P((TX + (TR - 0.8) * math.cos(t), TY + (TR - 0.8) * math.sin(t), TZ + 0.02)) for t in np.linspace(0, 2 * math.pi, 120)], dim(ORANGE, 0.5), 1, 5)
tq = P((TX, TY, TZ + 2)); (lambda *a, **k: None)([tq[0] - v.px(12, (TX, TY, TZ)), tq[1] - v.px(6, (TX, TY, TZ)), tq[0] + v.px(12, (TX, TY, TZ)), tq[1] + v.px(6, (TX, TY, TZ))], fill=(120, 30, 50))

bg = v.render()                                                        # the room alone; the hologram is drawn on its own layer
v.art = Image.new('RGB', (WS, HS)); v.glow = Image.new('RGB', (WS, HS)); v.halo = Image.new('RGB', (WS, HS))
v.ad, v.gd, v.hd = ImageDraw.Draw(v.art), ImageDraw.Draw(v.glow), ImageDraw.Draw(v.halo); ad, gd, hd = v.ad, v.gd, v.hd

# ---- the model of the town, a hologram over the table ----
def MC(u, w, h=0): return (TX + u * 7.3, TY + w * 7.3, TZ + 0.9 + h * 1.25)   # the land, centred on the table
def M(u, w, h=0): return MC(u, w - 0.32, h)                           # the town on it, brought forward to the middle
hq = P(M(0, 0, 1.2)); hd.ellipse([hq[0] - v.px(10, M(0, 0, 1)), hq[1] - v.px(4, M(0, 0, 1)), hq[0] + v.px(10, M(0, 0, 1)), hq[1] + v.px(4, M(0, 0, 1))], fill=(70, 18, 34))
for k in range(9):                                                     # the land in contour lines
    rr = 1 - k * 0.1
    pts = [P(MC(rr * math.cos(t) * (1 + 0.08 * math.sin(3 * t + 1)), rr * math.sin(t) * (1 + 0.1 * math.sin(2 * t)), k * 0.08)) for t in np.linspace(0, 2 * math.pi, 140)]
    ad.line(pts, fill=dim(PINK, 0.6), width=max(1, S)); gd.line(pts, fill=dim(PINK, 0.45), width=3 * S)
landOnly = v.art.convert('L')                                          # the land alone, to tell the town's lines from it
for mu, mv, mh in ((-0.55, 0.45, 1.5), (0.55, 0.5, 1.9)):            # two mesas
    for k in range(9):
        w0 = 0.26 - k * 0.012
        v.tube([P(M(mu + w0 * math.cos(t), mv + 0.6 * w0 * math.sin(t), 0.7 + k * mh / 8)) for t in np.linspace(0, 2 * math.pi, 50)], dim(ORANGE, 0.6 + 0.04 * k), 1.2, 4)
preTrack = v.art.convert('L')                                          # the railroad, kept out of the outline
track = [(-0.95, -0.1), (-0.5, 0.05), (-0.1, -0.25), (0.3, -0.35), (0.7, -0.15), (0.95, 0.05)]   # the railroad
def tr_at(t):
    i = min(int(t * (len(track) - 1)), len(track) - 2); f = t * (len(track) - 1) - i
    (u0, v0), (u1, v1) = track[i], track[i + 1]; return u0 + (u1 - u0) * f, v0 + (v1 - v0) * f
v.tube([P(M(*tr_at(t), 0.72)) for t in np.linspace(0, 1, 90)], dim(ORANGE, 0.9), 1.2, 4)
for t in np.linspace(0.02, 0.98, 40):
    u, w0 = tr_at(t); ad.line([P(M(u, w0 - 0.035, 0.72)), P(M(u, w0 + 0.035, 0.72))], fill=dim(ORANGE, 0.6), width=max(1, S))
postTrack = v.art.convert('L')
def wirebox(c, sx, sy, sz, col, gw=3):
    x, y, z = c; e = [(x - sx, y - sy, z), (x + sx, y - sy, z), (x + sx, y + sy, z), (x - sx, y + sy, z)]
    t_ = [(a, b, z + sz) for a, b, _ in e]
    for i in range(4):
        v.tube([P(e[i]), P(e[(i + 1) % 4])], col, 1, gw); v.tube([P(t_[i]), P(t_[(i + 1) % 4])], col, 1, gw); v.tube([P(e[i]), P(t_[i])], col, 1, gw)
for j, t in enumerate((0.70, 0.665, 0.63, 0.595)):                     # the train, its smoke
    u, w0 = tr_at(t); wirebox(M(u, w0, 0.72), 0.22, 0.14, 0.45 if j == 0 else 0.32, WHITE if j == 0 else dim(WHITE, 0.6))
    if j == 0:
        sq = P(M(u + 0.02, w0, 1.5)); gd.ellipse([sq[0] - 4 * S, sq[1] - 4 * S, sq[0] + 4 * S, sq[1] + 4 * S], fill=dim(WHITE, 0.35))
for k in range(4):                                                     # the street: wireframe fronts on both sides
    for side in (-1, 1):
        u, w0 = -0.26 + k * 0.17, 0.0 + side * 0.15
        hgt = 1.1 + (k % 2) * 0.45; c = hue(0.25 + k * 0.1)
        wirebox(M(u, w0, 0.74), 0.065, 0.06, hgt, c, 2)
        ft = P(M(u, w0 - side * 0.06, 0.74 + hgt + 0.25)); fl = P(M(u - 0.065, w0 - side * 0.06, 0.74 + hgt)); fr_ = P(M(u + 0.065, w0 - side * 0.06, 0.74 + hgt))
        v.tube([fl, (fl[0], ft[1]), (fr_[0], ft[1]), fr_], c, 1, 2)
wq = P(M(0.25, 0.32, 0.7))                                             # a water tower on the edge of town
v.tube([P(M(0.25 + 0.04 * math.cos(t), 0.32 + 0.04 * math.sin(t), 1.5)) for t in np.linspace(0, 2 * math.pi, 30)], dim(PINK, 0.8), 1, 3)
for a_ in (0.8, 2.4, 4.0, 5.6): v.tube([P(M(0.25 + 0.05 * math.cos(a_), 0.32 + 0.05 * math.sin(a_), 0.72)), P(M(0.25 + 0.04 * math.cos(a_), 0.32 + 0.04 * math.sin(a_), 1.5))], dim(PINK, 0.7), 1, 2)
cx_, cy_ = -0.5, 0.0                                                # the church at the end of the street, its steeple
wirebox(M(cx_, cy_, 0.74), 0.11, 0.09, 0.8, dim(WHITE, 0.85))
wirebox(M(cx_ + 0.06, cy_, 0.74 + 0.8), 0.04, 0.04, 0.4, dim(WHITE, 0.85))
sp0 = M(cx_ + 0.06, cy_, 0.74 + 1.2); sp1 = M(cx_ + 0.06, cy_, 0.74 + 1.75)
for dx, dy in ((-0.04, -0.04), (0.04, -0.04), (0.04, 0.04), (-0.04, 0.04)):
    v.tube([P((sp0[0] + dx * 7.3, sp0[1] + dy * 7.3, sp0[2])), P(sp1)], dim(WHITE, 0.85), 1, 3)
v.tube([P(M(cx_ + 0.06, cy_, 0.74 + 1.75)), P(M(cx_ + 0.06, cy_, 0.74 + 1.95))], WHITE, 1, 3)
v.tube([P(M(cx_ + 0.04, cy_, 0.74 + 1.88)), P(M(cx_ + 0.08, cy_, 0.74 + 1.88))], WHITE, 1, 3)
wx_, wy_ = 0.25, 0.62                                                 # a windmill on the ranch
for dx in (-0.03, 0.03): v.tube([P(M(wx_ + dx, wy_, 0.72)), P(M(wx_, wy_, 2.2))], dim(PINK, 0.85), 1, 3)
hub = M(wx_, wy_ - 0.02, 2.2)
for k in range(18):                                                    # its fan of blades and its tail vane
    a = k * 2 * math.pi / 18; v.tube([P((hub[0] + 0.25 * math.cos(a), hub[1], hub[2] + 0.25 * math.sin(a))), P((hub[0] + 0.7 * math.cos(a + 0.08), hub[1], hub[2] + 0.7 * math.sin(a + 0.08)))], dim(PINK, 0.9), 1, 3)
v.tube([P(hub), P((hub[0] + 0.1, hub[1] + 0.9, hub[2])), P((hub[0] + 0.1, hub[1] + 1.0, hub[2] + 0.35)), P((hub[0] + 0.1, hub[1] + 0.75, hub[2] + 0.35)), P((hub[0] + 0.1, hub[1] + 0.9, hub[2]))], dim(PINK, 0.8), 1, 3)
road = [(-0.85, 0.55), (-0.6, 0.35), (-0.4, 0.3), (-0.2, 0.2), (0.0, 0.05)]   # a dirt road and a stagecoach on it
for i in range(len(road) - 1):
    for t in np.linspace(0, 1, 6)[:-1]:
        a0 = road[i]; a1 = road[i + 1]; u0 = a0[0] + (a1[0] - a0[0]) * t; v0_ = a0[1] + (a1[1] - a0[1]) * t
        u1 = a0[0] + (a1[0] - a0[0]) * (t + 0.1); v1_ = a0[1] + (a1[1] - a0[1]) * (t + 0.1)
        v.tube([P(M(u0, v0_, 0.72)), P(M(u1, v1_, 0.72))], dim(ORANGE, 0.7), 1, 2)
sx_, sy_ = -0.62, 0.42
wirebox(M(sx_, sy_, 0.82), 0.09, 0.05, 0.32, WHITE)
for dx in (-0.05, 0.05):
    wc = M(sx_ + dx, sy_ - 0.045, 0.8)
    v.tube([P((wc[0] + 0.3 * math.cos(t), wc[1], wc[2] + 0.3 * math.sin(t) * 1.7)) for t in np.linspace(0, 2 * math.pi, 16)], dim(WHITE, 0.8), 1, 2)
for dx in (0.1, 0.16): wirebox(M(sx_ + dx + 0.04, sy_ - 0.05, 0.74), 0.025, 0.012, 0.12, dim(ORANGE, 0.9), 2)   # its horses, as blocks
townToo = v.art.convert('L')
for k in range(14):                                                    # the projection rising from the table's edge
    t = math.pi * (0.95 + 1.1 * k / 13)
    a_ = (TX + (TR - 0.4) * math.cos(t), TY + (TR - 0.4) * math.sin(t), TZ + 0.02)
    b_ = MC(0.95 * math.cos(t), 0.95 * math.sin(t), 0.1)
    ad.line([P(a_), P(b_)], fill=dim(PINK, 0.18), width=max(1, S))
town = ImageChops.subtract(ImageChops.subtract(townToo, landOnly), ImageChops.subtract(postTrack, preTrack).filter(ImageFilter.MaxFilter(3 * S + 1)))                          # the town's shape: its lines closed into one silhouette
lines = town.point(lambda c: 255 if c > 30 else 0)
shape = lines.filter(ImageFilter.MaxFilter(21 * S + 1)).filter(ImageFilter.MinFilter(17 * S + 1)).filter(ImageFilter.GaussianBlur(2 * S)).point(lambda c: 255 if c > 128 else 0)
inside = np.asarray(shape.filter(ImageFilter.GaussianBlur(4 * S)), np.float32)[..., None] / 255
edge = ImageChops.subtract(shape.filter(ImageFilter.MaxFilter(4 * S + 1)), shape)
core = ImageChops.subtract(shape.filter(ImageFilter.MaxFilter(2 * S + 1)), shape)   # its outline
cols = Image.new('RGB', (WS, HS)); cd_ = ImageDraw.Draw(cols)
for x in range(0, WS, 4): cd_.line([(x, 0), (x, HS)], fill=mix(v.neon(x), WHITE, 0.25), width=4)
eg = Image.composite(cols, Image.new('RGB', (WS, HS)), edge)
eg = ImageChops.add(eg, Image.composite(Image.new('RGB', (WS, HS), (255, 225, 215)), Image.new('RGB', (WS, HS)), core))
energy = ImageChops.add(ImageChops.add(eg, eg.filter(ImageFilter.GaussianBlur(5 * S))), ImageChops.add(eg.filter(ImageFilter.GaussianBlur(16 * S)), eg.filter(ImageFilter.GaussianBlur(16 * S))))
lineArt = np.asarray(v.art, np.float32)
holo = np.asarray(v.render(), np.float32)
holoIn = np.minimum(255, lineArt * 1.7 + (holo - lineArt) * 0.25)   # inside: the lines bright and sharp, their haze kept low
out = np.asarray(bg, np.float32) * (1 - 0.95 * inside) + holo * (1 - inside) + holoIn * inside + np.asarray(energy, np.float32) * 1.3   # dark inside, a bright energy edge round it
out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
ys0 = int(P(M(0, 1, 2.6))[1]); ys1 = int(P((TX, TY - TR, TZ))[1]); xs0 = int(P(M(-1.05, -1, 0))[0]); xs1 = int(P(M(1.05, -1, 0))[0])
arr = np.asarray(out, np.float32).copy()
for y in range(max(0, ys0), min(HS, ys1), 5 * S): arr[y:y + S, max(0, xs0):xs1] *= 0.55   # the hologram's scan lines
rg = random.Random(5); gy = ys0 + int((ys1 - ys0) * 0.3)                # a glitch tearing across it
for k in range(5):
    bh = rg.randint(3, 9) * S; sh_ = rg.choice((-1, 1)) * rg.randint(10, 30) * S; y0 = gy + rg.randint(-25, 25) * S
    band = arr[y0:y0 + bh, max(0, xs0):xs1].copy(); arr[y0:y0 + bh, max(0, xs0):xs1] = np.maximum(band, np.roll(band, sh_, axis=1))
    arr[y0:y0 + bh, max(0, xs0):xs1, 0] = np.minimum(255, arr[y0:y0 + bh, max(0, xs0):xs1, 0] * 1.35)
scene = Image.fromarray(arr.astype(np.uint8)).resize((v.W, v.H), Image.LANCZOS)

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('HIGHNOON', 'ChakraPetch-SemiBold.ttf', 116, 98, 'tube', spacing=14)
r = random.Random(97)
ys, xs = np.nonzero(al > 0.7); t0, t1 = ys.min(), ys.max(); cut = int(t0 + 0.6 * (t1 - t0))
s = s.copy(); al = al.copy(); y = cut
while y < t1 + 40:                                                     # its lower part breaking into scan lines
    band = r.randint(4, 8); shift = r.randint(-10, 10)
    s[y:y + band] = np.roll(s[y:y + band], shift, axis=1); al[y:y + band] = np.roll(al[y:y + band], shift, axis=1)
    y += band; s[y:y + 2] *= 0.25; al[y:y + 2] *= 0.3; y += 2
if MODE == 'tall':
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_HN.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    sa = np.asarray(scene, np.float32); xs_ = np.arange(sa.shape[1])[None, :, None]
    sa = sa * (0.2 + 0.8 * np.clip((xs_ - 1250) / 400, 0, 1)) ** 1.4
    w['finish'](sa, (S_, A_, SH_ * 0), 'HN')
