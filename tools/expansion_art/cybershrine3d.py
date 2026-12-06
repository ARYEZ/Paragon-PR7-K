# CYBERSHRINE's pictures (the owner's design, mock-up I of a long run: the city-and-ring picture redrawn as a shrine):
# a woman seated cross-legged facing us, eyes closed, traced from a free Pexels photo (4498220, "Peaceful lady sitting
# in padmasana pose", Pexels licence: free to change and use; traced by trace.py into shrine_4498220.png, its body's
# outline cut out by rembg's u2net_human_seg into shrine_4498220_mask.png), made part machine: seams from her temples to
# her jaw, plates on her neck, a line down her chest, panels and rings on her arms, an open panel at her temple, a
# forearm's workings, glowing ports where cables plug in. Over her a ring of machinery with ribbed hoses, a halo behind
# her head, 53 cables (22 into her, bright, with pulses of light on their way in), screens of glyphs on the walls, a
# reflective grid floor. Our own scene: no character or scene from any film.
#
#   python3 -I tools/expansion_art/cybershrine3d.py <fonts folder> <out folder> [tall|wide]
import sys, os, math, random
import numpy as np
from PIL import Image, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS, OUT = sys.argv[1], sys.argv[2]
MODE = sys.argv[3] if len(sys.argv) > 3 else 'tall'
src = open(os.path.join(HERE, 'art.py')).read()
src = src[:src.index("for name, fn in BATCH6")]
g = {'__file__': os.path.join(HERE, 'art.py')}
sys.argv = ['art.py', FONTS, OUT]
exec(compile(src, 'art.py', 'exec'), g)
Scene, mix, dim, hue = g['Scene'], g['mix'], g['dim'], g['hue']
WHITE, PINK, RED, ORANGE = g['WHITE'], g['PINK'], g['RED'], g['ORANGE']

def shrine(W, cx):
    # the scene without its title, 1260 tall, W wide, her centre at cx
    H = 1260
    g['W'], g['H'] = W, H
    sc = Scene(); r = random.Random(11)
    for y in range(H): sc.d.line([(0, y), (W, y)], fill=mix((24, 4, 13), (3, 0, 2), abs(y - 760) / 760))
    fig = Image.open(os.path.join(HERE, 'shrine_4498220.png')); FW0, FH0 = fig.size
    fw = 800; k = fw / FW0; fh = int(FH0 * k)
    fig = fig.resize((fw, fh), Image.LANCZOS); fx0, fy0 = cx - fw // 2, 1110 - fh
    F = lambda x, y: (fx0 + x * k, fy0 + y * k)                     # a point on the photo's trace, in the picture
    # the ring of machinery above her
    ringc, rx, ry = (cx, 345), 300, 62
    for i in range(3):
        sc.tube([(ringc[0] + (rx - i * 14) * math.cos(t / 80 * 2 * math.pi), ringc[1] + (ry - i * 4) * math.sin(t / 80 * 2 * math.pi)) for t in range(81)], dim((ORANGE, RED, PINK)[i], 0.85), 2, 8)
    for i in range(16):
        a = i / 16 * 2 * math.pi; p = (ringc[0] + rx * math.cos(a), ringc[1] + ry * math.sin(a))
        sc.d.rectangle([p[0] - 10, p[1] - 6, p[0] + 10, p[1] + 6], fill=(18, 4, 10))
        sc.tube([(p[0] - 10, p[1] - 6), (p[0] + 10, p[1] - 6), (p[0] + 10, p[1] + 6), (p[0] - 10, p[1] + 6)], dim(hue(i / 15), 0.7), 1, 3, closed=True)
    for i in range(5): sc.tube([(ringc[0] - 240 + i * 120, 0), (ringc[0] - 240 + i * 120, ringc[1] - ry + 10)], dim(RED, 0.35), 1, 4)
    def hose(pts, col, w=24):
        sc.d.line(pts, fill=(12, 2, 7), width=w, joint='curve'); sc.tube(pts, dim(col, 0.5), 1, 4)
        for i in range(0, len(pts) - 1, 2):
            (x0, y0), (x1, y1) = pts[i], pts[i + 1]; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) + 1e-6
            nx, ny = -dy / L * w / 2, dx / L * w / 2
            sc.d.line([(x0 + nx, y0 + ny), (x0 - nx, y0 - ny)], fill=dim(col, 0.7), width=2)
    for side in (-1, 1):
        hose([(cx + side * (300 + 9 * t + 40 * math.sin(t / 7)), 360 + t * 24) for t in range(26)], hue(0.5 + side * 0.45))
    sc.h.ellipse([cx - 380, 420, cx + 380, 1120], fill=(80, 20, 46))
    rs = random.Random(23)                                      # the screens' own, so the cables stay as approved
    def screen(x0, y0, col, kind):
        # what a wall screen shows: a heartbeat, a spectrum, lines of glyphs, a ring gauge, a wave, a wireframe head
        lit = mix(col, WHITE, 0.25); x1, y1 = x0 + 120, y0 + 150; mx, my = x0 + 60, y0 + 75
        for gy in range(y0 + 25, y1, 25): sc.d.line([(x0 + 4, gy), (x1 - 4, gy)], fill=dim(col, 0.12))
        sc.d.rectangle([x0 + 6, y0 + 6, x0 + 60, y0 + 9], fill=dim(col, 0.6))                   # a title bar
        if kind == 0:
            pts = []
            for i in range(41):
                x = x0 + 6 + i * 2.7; t = i % 20
                y = my + (-38 if t == 8 else 22 if t == 9 else -8 if t == 10 else rs.uniform(-2, 2))
                pts.append((x, y))
            sc.tube(pts, lit, 1, 5)
        elif kind == 1:
            for i in range(11):
                hgt = 15 + 90 * abs(math.sin(i * 0.9 + x0)) * rs.uniform(0.5, 1)
                sc.d.rectangle([x0 + 8 + i * 10, y1 - 10 - hgt, x0 + 14 + i * 10, y1 - 10], fill=dim(lit, 0.85))
                sc.g.rectangle([x0 + 8 + i * 10, y1 - 10 - hgt, x0 + 14 + i * 10, y1 - 10 - hgt + 3], fill=lit)
        elif kind == 2:
            for row in range(8):
                gx = x0 + 8
                while gx < x1 - 12 and rs.random() < 0.9:
                    wl = rs.choice((6, 10, 14, 22)); gy = y0 + 20 + row * 15
                    sc.d.rectangle([gx, gy, gx + wl, gy + 4], fill=dim(lit, rs.uniform(0.5, 1))); gx += wl + 5
            sc.g.rectangle([x0 + 8, y0 + 125, x0 + 14, y0 + 133], fill=WHITE)                        # a cursor
        elif kind == 3:
            for rr_, a1 in ((40, 290), (30, 200), (20, 120)):
                sc.tube([(mx + rr_ * math.cos(math.radians(-90 + a)), my + rr_ * math.sin(math.radians(-90 + a))) for a in range(0, a1 + 1, 10)], lit, 2, 5)
            sc.g.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=WHITE)
        elif kind == 4:
            for f, a, d in ((0.11, 25, 1.0), (0.23, 12, 0.6)):
                sc.tube([(x0 + 6 + i * 3, my + a * math.sin(i * f * 3 + x0) * math.sin(i / 36 * math.pi)) for i in range(37)], dim(lit, d), 1, 4)
        else:
            sc.tube([(mx + 28 * math.cos(t / 30 * 2 * math.pi), my - 8 + 38 * math.sin(t / 30 * 2 * math.pi)) for t in range(31)], lit, 1, 4)
            for e in (-11, 11): sc.d.line([(mx + e - 6, my - 12), (mx + e + 6, my - 12)], fill=lit, width=2)
            for yy in range(-30, 31, 12): sc.d.line([(mx - 28 * math.sqrt(max(0, 1 - ((yy + 8) / 38) ** 2)), my + yy), (mx + 28 * math.sqrt(max(0, 1 - ((yy + 8) / 38) ** 2)), my + yy)], fill=dim(col, 0.35))
            sc.d.line([(mx, my - 46), (mx, my + 30)], fill=dim(col, 0.35))
    # screens of glyphs on the walls either side (in the wide picture, more of them to the left)
    cols = [cx - 510, cx + 390] + ([cx - 720, cx - 930] if W > 1100 else [])
    for x0 in cols:
        if x0 < 0 or x0 + 120 > W: continue
        col = hue(min(1, max(0, (x0 + 60 - cx + 550) / 1100)))
        for j in range(3):
            y0 = 470 + j * 190
            sc.d.rectangle([x0, y0, x0 + 120, y0 + 150], fill=(14, 3, 8))
            sc.tube([(x0, y0), (x0 + 120, y0), (x0 + 120, y0 + 150), (x0, y0 + 150)], dim(col, 0.55), 1, 5, closed=True)
            screen(x0, y0, col, ([0, 3, 1, 4][cols.index(x0)] + j) % 6)
            for _ in range(72):                                     # the random numbers the approved picture's glyphs
                if r.random() < 0.55: r.randrange(3); r.uniform(0.3, 0.8)   # used, so its cables fall as approved
            sc.h.rectangle([x0, y0, x0 + 120, y0 + 150], fill=dim(col, 0.2))
    # the halo behind her head
    hc = F(920, 160)
    for i, rr in enumerate((150, 118)):
        sc.tube([(hc[0] + rr * math.cos(t / 60 * 2 * math.pi), hc[1] + rr * math.sin(t / 60 * 2 * math.pi)) for t in range(61)], dim(mix(ORANGE, WHITE, 0.2), 0.9 - 0.3 * i), 2, 14)
    sc.h.ellipse([hc[0] - 200, hc[1] - 200, hc[0] + 200, hc[1] + 200], fill=(150, 60, 70))
    # the cables: 22 into her ports, bright, with pulses on their way in; the rest hanging to the floor
    ports = [F(830, 150), F(1010, 150), F(920, 40), F(640, 470), F(1210, 470), F(420, 900), F(1390, 900)]
    def cable(pts, col):
        sc.d.line(pts, fill=(8, 1, 5), width=6); sc.tube(pts, col, 1, 4)
    for i in range(53):
        a = r.uniform(0.12, 0.88) * math.pi; top = (ringc[0] + rx * math.cos(a) * r.uniform(0.3, 1), ringc[1] + ry * math.sin(a))
        if i < 22: end = ports[i % len(ports)]; sag = r.uniform(-20, 40)
        else: end = (top[0] + r.uniform(-260, 260) * 1.3, H + 40); sag = r.uniform(30, 140)
        pts = [(top[0] + (end[0] - top[0]) * t + sag * 0.4 * math.sin(math.pi * t), top[1] + (end[1] - top[1]) * t + sag * math.sin(math.pi * t)) for t in [j / 26 for j in range(27)]]
        if i < 22:
            cable(pts, mix(hue(min(1, max(0, (pts[-1][0] - cx + 550) / 1100))), WHITE, 0.15))
            for q in (r.uniform(0.2, 0.5), r.uniform(0.55, 0.9)):
                x, y = pts[int(q * 26)]; sc.g.ellipse([x - 6, y - 6, x + 6, y + 6], fill=WHITE); sc.h.ellipse([x - 16, y - 16, x + 16, y + 16], fill=(160, 80, 70))
        else: cable(pts, dim(hue(min(1, max(0, (pts[-1][0] - cx + 550) / 1100))), r.uniform(0.18, 0.4)))
    # her body blocks what's behind it; her trace over it
    m = Image.open(os.path.join(HERE, 'shrine_4498220_mask.png')).convert('L').resize((fw, fh), Image.LANCZOS).point(lambda v: 255 if v > 100 else 0)
    full = Image.new('L', (W, H)); full.paste(m, (fx0, fy0))
    sc.art.paste((12, 2, 7), (0, 0), full); sc.glow.paste((0, 0, 0), (0, 0), full); sc.halo.paste((0, 0, 0), (0, 0), full.filter(ImageFilter.MaxFilter(15)))
    sc.art.paste(fig.convert('RGB'), (fx0, fy0), fig); sc.glow.paste(fig.convert('RGB').point(lambda v: v // 2), (fx0, fy0), fig)
    # the machine in her
    seams = [[F(835, 90), F(845, 190), F(880, 270)], [F(1005, 90), F(995, 190), F(960, 270)],      # temple to jaw
             [F(870, 300), F(870, 380)], [F(970, 300), F(970, 380)],                               # the neck's plates
             [F(920, 420), F(920, 900)],                                                           # down the chest
             [F(560, 560), F(520, 700), F(470, 820)], [F(1290, 560), F(1330, 700), F(1380, 820)]]  # the arms' panels
    for sm in seams: sc.tube(sm, mix(PINK, WHITE, 0.3), 1, 5)
    for (x, y) in ((560, 560), (1290, 560), (470, 820), (1380, 820)):
        p = F(x, y); sc.tube([(p[0] + 14 * math.cos(t / 10 * 2 * math.pi), p[1] + 6 * math.sin(t / 10 * 2 * math.pi)) for t in range(11)], ORANGE, 1, 4)
    for p in ports: sc.g.ellipse([p[0] - 8, p[1] - 8, p[0] + 8, p[1] + 8], fill=ORANGE); sc.d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=WHITE)
    tp = F(1010, 150)                                                                                  # the open panel
    pan = [(tp[0] - 4, tp[1] - 22), (tp[0] + 30, tp[1] - 30), (tp[0] + 34, tp[1] + 8), (tp[0] - 2, tp[1] + 14)]
    sc.d.polygon(pan, fill=(16, 4, 9)); sc.tube(pan, mix(ORANGE, WHITE, 0.3), 1, 5, closed=True)
    for j in range(3): sc.tube([(tp[0] - 14, tp[1] - 12 + j * 9), (tp[0] - 4, tp[1] - 12 + j * 9), (tp[0] - 2, tp[1] - 8 + j * 9)], ORANGE, 1, 3)
    a0, a1 = F(1310, 640), F(1375, 800)                                                                # the forearm's workings
    for off in (-9, 0, 9):
        sc.tube([(a0[0] + off, a0[1]), ((a0[0] + a1[0]) / 2 + off + 6, (a0[1] + a1[1]) / 2), (a1[0] + off, a1[1])], dim(mix(PINK, WHITE, 0.4), 0.8), 1, 4)
    for t in (0.25, 0.5, 0.75):
        x, y = a0[0] + (a1[0] - a0[0]) * t, a0[1] + (a1[1] - a0[1]) * t
        sc.tube([(x - 14, y + 2), (x + 14, y - 2)], ORANGE, 1, 4); sc.g.ellipse([x - 4, y - 4, x + 4, y + 4], fill=ORANGE)
    b = F(920, 95); sc.g.ellipse([b[0] - 6, b[1] - 6, b[0] + 6, b[1] + 6], fill=WHITE)              # light on her brow
    # the floor: a grid, and her reflection in it
    sc.h.ellipse([cx - 420, 1080, cx + 420, 1140], fill=(120, 40, 70))
    for i in range(9):
        y = 1112 + i * i * 2.0; sc.d.line([(0, y), (W, y)], fill=dim(RED, 0.25 - i * 0.02), width=1)
    for i in range(-30, 31): sc.d.line([(cx + i * 40, 1112), (cx + i * 160, H)], fill=dim(RED, 0.15), width=1)
    img = sc.render()
    ref = img.crop((0, 1110 - 300, W, 1110)).transpose(Image.FLIP_TOP_BOTTOM).resize((W, 150))
    fade = Image.linear_gradient('L').resize((W, 150)).point(lambda v: int((255 - v) * 0.3))
    img.paste(ref, (0, 1112), fade)
    return img

g['W'], g['H'] = 1100, 1260
s, al, sh = g['title']('CYBERSHRINE', 'ZenDots-Regular.ttf', 104, 130, 'tube', spacing=4)
if MODE == 'tall':
    scene = shrine(1100, 550)
    flat = np.zeros((1260, 1100, 3), np.float32) + np.array(g['LIST_BG'], np.float32)
    res = g['blend'](flat, scene, s, al, sh * 0.6, 0.62)
    Image.fromarray(np.clip(res, 0, 255).astype(np.uint8)).save(f'{OUT}/art_CS.jpg', quality=86, optimize=True, progressive=True)
else:
    WIDE = os.path.join(HERE, 'wide.py')
    wsrc = open(WIDE).read(); wsrc = wsrc[:wsrc.index("for fn, code, y0, y1, hzT, withStars in SPEC:")]
    w = {'__file__': WIDE}
    sys.argv = ['wide.py', FONTS, OUT]
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    WW, HH = w['WW'], w['HH']
    Y0, Y1 = 262, 1190; k = HH / (Y1 - Y0); SW = int((WW - 60) / k)        # the scene as wide as the strip, her on the right
    scene = shrine(SW, int((2150 - 60) / k))
    back = np.asarray(scene.crop((0, Y0, SW, Y1)).resize((WW - 60, HH), Image.LANCZOS), np.float32)
    full = np.zeros((HH, WW, 3), np.float32); full[:, :] = back[:, :1].mean(axis=1, keepdims=True)
    full[:, 60:] = back
    xs = np.arange(WW)[None, :, None]; fade = np.clip((xs - 300) / 900, 0, 1)   # the left, under the title, dimmed
    full = full * (0.45 + 0.55 * fade)
    S_, A_, SH_ = w['wideTitle'](('drawn', (s, al), {}))
    w['finish'](full, (S_, A_, SH_ * 0), 'CS')
