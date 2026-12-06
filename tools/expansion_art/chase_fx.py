# The chase: a storm wall, pursuers, sand spray, sparks, speed streaks and bigger flames. Exec'd into chase_tall.py and
# chase_wide.py (their globals: proj, C, f, FOC, S, WS, HS, hz, art/ad, glow/gd, halo/hd, faces, quad, cyl, neon...).

def depth(p): return (np.asarray(p, float) - C) @ f
def px(size, p): return FOC * size / depth(p)          # a world size at p, in drawn pixels

def fx_storm(x0, x1, top, seed=21):
    """A towering wall of storm on the horizon, lit from inside by lightning."""
    rr = random.Random(seed)
    w = x1 - x0; cx = (x0 + x1) / 2; h = hz - top
    m = Image.new('L', (WS, HS)); md = ImageDraw.Draw(m)
    blobs = []
    for _ in range(140):
        x = rr.uniform(x0, x1)
        edge = 1 - abs(x - cx) / (w / 2)
        ceil = hz - h * (0.55 + 0.45 * edge ** 0.5) * rr.uniform(0.8, 1.0)
        rad = rr.uniform(0.07, 0.13) * h
        y = rr.uniform(ceil + rad, hz)
        blobs.append((x, y, rad))
        md.ellipse([(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S], fill=255)
    md.rectangle([0, int((hz + 4) * S), WS, HS], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(2 * S))
    # its body: near black, a deep red haze low down
    body = Image.new('RGB', (WS, HS)); bd = ImageDraw.Draw(body)
    for y in range(int(top * S), int(hz * S) + 1, 2):
        t = (y / S - top) / h
        bd.line([(0, y), (WS, y)], fill=mix((14, 2, 6), (46, 6, 16), t ** 1.6), width=2)
    art.paste(body, (0, 0), m)
    # the billows' edges, dim, so it reads as cloud on cloud
    for x, y, rad in blobs[::5]:
        b = [(x - rad) * S, (y - rad) * S, (x + rad) * S, (y + rad) * S]
        c = dim(neon(x * S), 0.22 + 0.15 * rr.random())
        ad.arc(b, 190, 300, fill=c, width=max(1, int(1.2 * S)))
        gd.arc(b, 190, 300, fill=dim(c, 0.3), width=3 * S)
    edge_ = np.asarray(m.filter(ImageFilter.MaxFilter(5)), np.int16) - np.asarray(m, np.int16)
    em = Image.fromarray(np.clip(edge_ * 2, 0, 255).astype(np.uint8))
    glow.paste(Image.new('RGB', (WS, HS), (110, 14, 30)), (0, 0), em)
    # lightning inside it: flashes lighting the cloud, bolts forking down
    for k in range(5):
        lx = rr.uniform(x0 + 0.1 * w, x1 - 0.1 * w); ly = rr.uniform(top + 0.25 * h, top + 0.55 * h)
        c = neon(lx * S)
        hd.ellipse([(lx - 0.16 * w) * S, (ly - 0.12 * h) * S, (lx + 0.16 * w) * S, (ly + 0.16 * h) * S], fill=dim(c, 0.55))
        pts = [(lx * S, ly * S)]; x, y = lx, ly
        L = rr.uniform(0.18, 0.32) * h
        for i in range(8):
            x += rr.uniform(-0.04, 0.04) * w; y += L / 8; pts.append((x * S, y * S))
        gd.line(pts, fill=c, width=5 * S, joint='curve'); ad.line(pts, fill=mix(c, WHITE, 0.6), width=max(1, int(1.5 * S)), joint='curve')
        j = rr.randint(2, 5); fx_, fy_ = pts[j]
        fork = [(fx_, fy_)]
        for i in range(4):
            fx_ += rr.uniform(-0.05, 0.05) * w * S; fy_ += L / 9 * S; fork.append((fx_, fy_))
        gd.line(fork, fill=dim(c, 0.7), width=3 * S); ad.line(fork, fill=mix(c, WHITE, 0.4), width=max(1, S))

def obox(group, cx, cy, heading, L, Wd, z0, z1, pal, fwd0=0.0):
    """A box turned to a heading (degrees, 0 = +x), centred (along, across) on cx, cy."""
    a = math.radians(heading); ex = np.array([math.cos(a), math.sin(a), 0]); ey = np.array([-math.sin(a), math.cos(a), 0])
    c0 = np.array([cx, cy, 0]) + ex * fwd0
    def P(u, v, z): return c0 + ex * u + ey * v + np.array([0, 0, z])
    u0, u1, v0, v1 = -L / 2, L / 2, -Wd / 2, Wd / 2
    quad(group, [P(u1, v0, z0), P(u1, v1, z0), P(u1, v1, z1), P(u1, v0, z1)], pal, None, ex)
    quad(group, [P(u0, v1, z0), P(u0, v0, z0), P(u0, v0, z1), P(u0, v1, z1)], pal, None, -ex)
    quad(group, [P(u0, v0, z0), P(u1, v0, z0), P(u1, v0, z1), P(u0, v0, z1)], pal, None, -ey)
    quad(group, [P(u1, v1, z0), P(u0, v1, z0), P(u0, v1, z1), P(u1, v1, z1)], pal, None, ey)
    quad(group, [P(u0, v0, z1), P(u1, v0, z1), P(u1, v1, z1), P(u0, v1, z1)], pal, None, np.array([0, 0, 1.]))
    return P

def fx_pursuer(x, y, heading, kind, group=0.3):
    a = math.radians(heading); ex = np.array([math.cos(a), math.sin(a), 0]); ey = np.array([-math.sin(a), math.cos(a), 0])
    base = np.array([x, y, 0.0])
    def wheel(u, v, rad, width=0.35):
        c = base + ex * u + ey * v + np.array([0, 0, rad])
        side = np.sign(v) if v else 1
        cyl(group, c, c + ey * side * width, rad, 18, RUBBER, caps=True)
    if kind == 'buggy':           # an open buggy: low tub, a roll cage, big rear wheels
        for u, v, rad in ((1.3, -1.0, 0.55), (1.3, 1.0, 0.55), (-1.2, -1.05, 0.75), (-1.2, 1.05, 0.75)): wheel(u, v, rad)
        obox(group, x, y, heading, 3.4, 1.6, 0.45, 1.0, IRON)
        P = obox(group, x, y, heading, 0.15, 1.5, 1.0, 1.75, IRON, fwd0=-0.4)          # the cage's hoop
        obox(group, x, y, heading, 1.6, 0.12, 1.65, 1.77, IRON, fwd0=0.3)
        obox(group, x, y, heading, 0.9, 0.5, 1.0, 1.5, IRON, fwd0=-1.2)               # its engine out the back
        cyl(group, base + ex * -1.4 + np.array([0, 0, 1.5]), base + ex * -1.7 + np.array([0, 0, 2.6]), 0.09, 8, CHROME)
    elif kind == 'spiker':        # a spiked car: long body, a cab, spikes along its nose
        for u, v, rad in ((1.6, -0.95, 0.5), (1.6, 0.95, 0.5), (-1.5, -0.95, 0.55), (-1.5, 0.95, 0.55)): wheel(u, v, rad, 0.3)
        obox(group, x, y, heading, 4.6, 1.8, 0.45, 1.25, STEEL)
        obox(group, x, y, heading, 1.9, 1.5, 1.25, 1.95, STEEL, fwd0=-0.5)
        for i in range(5):
            v = -0.8 + i * 0.4
            b = base + ex * 2.3 + ey * v + np.array([0, 0, 0.85]); tip = b + ex * 1.1
            faces.append((group, [b + np.array([0, 0, -0.1]), tip, b + np.array([0, 0, 0.1])], -ey, CHROME, None))
            faces.append((group, [b + np.array([0, 0, 0.1]), tip, b + np.array([0, 0, -0.1])], ey, CHROME, None))
    else:                         # a bike: two wheels and a rider's dark hump
        for u in (0.8, -0.8):
            c = base + ex * u + np.array([0, 0, 0.45]); cyl(group, c - ey * 0.08, c + ey * 0.08, 0.45, 16, RUBBER, caps=True)
        obox(group, x, y, heading, 1.5, 0.35, 0.6, 1.05, IRON)
        obox(group, x, y, heading, 0.6, 0.45, 1.05, 1.75, IRON, fwd0=-0.1)
    # its own dust, thrown up behind it
    rr = random.Random(int(x * 13 + y * 7))
    for i in range(8):
        p = base - ex * rr.uniform(2.0, 9.0) + ey * rr.uniform(-1.8, 1.8) + np.array([0, 0, rr.uniform(0.3, 2.2)])
        q = proj(p); rad = px(rr.uniform(0.9, 2.0), p)
        box_ = [q[0] - rad, q[1] - rad, q[0] + rad, q[1] + rad]
        ad.ellipse(box_, fill=(30, 5, 11))
        ad.arc(box_, 180, 320, fill=dim(ORANGE, 0.4), width=max(1, int(1.2 * S)))
        gd.arc(box_, 180, 320, fill=dim(ORANGE, 0.2), width=3 * S)

def fx_streaks(seed=31):
    """Speed streaks along the floor, running with the truck."""
    rr = random.Random(seed)
    for _ in range(40):
        y = rr.uniform(-9.0, -1.8); x0 = rr.uniform(-40, 14); L = rr.uniform(3, 14)
        a, b = (x0, y, 0.01), (x0 - L, y, 0.01)
        if depth(a) < 2 or depth(b) < 2: continue
        pa, pb = proj(a), proj(b); c = neon((pa[0] + pb[0]) / 2)
        ad.line([pa, pb], fill=dim(c, 0.55), width=max(1, int(1.2 * S)))
        gd.line([pa, pb], fill=dim(c, 0.4), width=4 * S)

def fx_spray(seed=41):
    """Sand thrown back off the wheels and up off the plough, grit and sparks."""
    rr = random.Random(seed)
    def grain(p, back, c, k):
        if depth(p) < 2: return
        q0 = proj(p); q1 = proj(np.asarray(p) + np.array([-back, 0, 0.02]))
        ad.line([q0, q1], fill=dim(c, k), width=max(1, int(1.0 * S)))
    for wx in (4.6, 0.9, -5.0, -6.6, -9.2, -10.8):
        for _ in range(45):
            t = rr.random()
            p = (wx - 0.4 - t * rr.uniform(1.5, 5.5), -1.6 - rr.uniform(0, 0.8) * t, rr.uniform(0.05, 1.4) * t ** 0.7)
            grain(p, rr.uniform(0.15, 0.5), mix(neon(proj(p)[0]), (255, 200, 150), 0.35), 0.35 + 0.45 * (1 - t))
        p0 = proj((wx - 1.6, -1.7, 0.5)); rr_ = px(1.4, (wx - 1.6, -1.7, 0.5))   # a soft haze of thrown sand
        hd.ellipse([p0[0] - rr_, p0[1] - rr_ * 0.6, p0[0] + rr_, p0[1] + rr_ * 0.6], fill=(70, 22, 12))
    for _ in range(150):          # the plough throwing sand up and out to the side
        y0 = rr.uniform(-1.8, 1.8); t = rr.random()
        p = (8.3 + t * rr.uniform(0.2, 2.0), y0 - t * rr.uniform(0.5, 2.5), 0.1 + rr.uniform(0.2, 2.2) * t ** 0.8)
        grain(p, -rr.uniform(0.1, 0.35), mix(ORANGE, (255, 210, 160), 0.35), 0.35 + 0.45 * (1 - t))
    p0 = proj((9.0, -1.5, 0.6)); rr_ = px(2.0, (9.0, -1.5, 0.6))
    hd.ellipse([p0[0] - rr_, p0[1] - rr_ * 0.6, p0[0] + rr_, p0[1] + rr_ * 0.6], fill=(90, 34, 12))
    for _ in range(16):           # sparks off the plough's foot: short white-hot streaks
        p = np.array([8.3, rr.uniform(-1.8, 0.4), 0.1]); v = np.array([rr.uniform(0.3, 1.6), rr.uniform(-1.4, -0.2), rr.uniform(0.2, 1.4)])
        a, b = p + v * rr.uniform(0.1, 0.6), p + v * rr.uniform(0.7, 1.4)
        pa, pb = proj(a), proj(b)
        gd.line([pa, pb], fill=ORANGE, width=4 * S); ad.line([pa, pb], fill=(255, 236, 200), width=max(1, int(1.2 * S)))
    for _ in range(40):           # grit flying past in the foreground
        x, y = rr.uniform(0, WS), rr.uniform(hz * S, HS); rad = rr.uniform(1, 3) * S
        c = dim(mix(neon(x), WHITE, 0.3), rr.uniform(0.3, 0.8))
        ad.line([(x, y), (x - 6 * rad, y + rad)], fill=c, width=max(1, int(rad / 2)))

def fx_flame(base, direction, length, width, seed):
    """A flame roaring back from base along direction (world), drawn as glow, a hot edge and a white core."""
    rr = random.Random(seed)
    d_ = np.asarray(direction, float); d_ /= np.linalg.norm(d_)
    n_ = np.cross(d_, [0, 1.0, 0]); n_ /= np.linalg.norm(n_)
    base = np.asarray(base, float)
    def shape(k, lk=1.0):
        left, right = [], []
        for i in range(25):
            t = i / 24
            c = base + d_ * length * lk * t + n_ * 0.06 * length * math.sin(t * 5 + seed) * t
            wv = width * k * math.sin(math.pi * min(1, t * 1.25)) ** 0.6 * (1 - t) ** 0.5
            left.append(proj(c + n_ * wv)); right.append(proj(c - n_ * wv))
        return left + right[::-1]
    outer = shape(1.0); inner = shape(0.42, 0.55)
    # fire is light: drawn into the glow (soft), with a softened hot core, no hard outline
    fl = Image.new('RGB', (WS, HS)); fd = ImageDraw.Draw(fl)
    fd.polygon(outer, fill=(255, 90, 30)); fd.polygon(shape(0.7, 0.8), fill=(255, 150, 60)); fd.polygon(inner, fill=(255, 235, 190))
    fl = fl.filter(ImageFilter.GaussianBlur(1.5 * S))
    art.paste(ImageChops.add(art, fl))
    gd.polygon(outer, fill=(200, 60, 16))
    tip = proj(base + d_ * length * 0.5); r_ = px(length * 0.7, base)
    hd.ellipse([tip[0] - r_, tip[1] - r_, tip[0] + r_, tip[1] + r_], fill=(120, 40, 10))

def fx_flames():
    for i, y in enumerate((-1.05, 1.05)):       # three tongues a stack, the wind laying them back
        for j, (ang, L, wd) in enumerate(((-0.55, 3.4, 0.5), (-1.1, 2.5, 0.38), (-0.15, 2.0, 0.3))):
            fx_flame((-0.25, y, 5.85), (ang, 0, 1.0), L, wd, 3 + i * 5 + j)
    for i, y in enumerate((-0.3, 0.0, 0.3)):
        fx_flame((5.3, y, 3.9), (-0.5, 0, 1.0), 0.9, 0.12, 7 + i)
