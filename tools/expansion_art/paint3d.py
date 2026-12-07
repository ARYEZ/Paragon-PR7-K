# The PAINTED style of an expansion's pictures (1.55.0, the owner's ask, after a piece of dystopian concept art the owner
# sent: "make the image look like real art ... in the family colors with the grid on the bottom still"). It renders a
# bank's <bank>3d.py scene again with this file's View in place of neon3d's: the same camera and places, but the shapes
# are dark weathered masses that fade into the fog with distance (only lit edges catch the light), and neon stays on a few
# accents (lamps, fires, the grid). Round them it paints a storm sky (cloud from fractal noise, lit from below and through
# a break), a far skyline in the fog, rain, low fog, wet ground that mirrors the scene (a second render from a camera
# mirrored through the ground), light streaking down the wet stone, rays, bloom, grain. Each bank needs its own hooks
# (which tubes stay neon, its lights, its watcher): NEW EDEN's are here, as MODES and the substitutions at the end.
#
#   python3 -I tools/expansion_art/paint3d.py tools/expansion_art/neweden3d.py <fonts> <out folder> tall|wide
#
# writes art_<code>_painted.jpg or wide_<code>_painted.jpg. It runs itself three times (PAINT_PASS mirror, white, main:
# the mirrored scene; the scene over a white sky, which tells what's drawn opaquely from what's light added over it;
# then the picture). WINDOWS=lit|dim|dark (dark: the approved NEW EDEN), DRAMA=1 (lightning, a searchlight on the watcher,
# more contrast: approved for both pictures).
import sys, os, types, math, random, subprocess, tempfile, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops

if 'PAINT_PASS' not in os.environ:                                   # the driver: three passes, then the file renamed
    scene, fonts, outDir, mode = sys.argv[1:5]
    with tempfile.TemporaryDirectory() as tmp:
        for p in ('mirror', 'white', 'main'):
            env = dict(os.environ, PAINT_PASS=p, PAINT_DIR=tmp, WINDOWS=os.environ.get('WINDOWS', 'dark'), DRAMA=os.environ.get('DRAMA', '1'))
            subprocess.run([sys.executable, '-I', os.path.abspath(__file__), scene, fonts, tmp, mode], env=env, check=True)
        made = [f for f in os.listdir(tmp) if f.endswith('.jpg')]
        assert len(made) == 1, made
        shutil.move(os.path.join(tmp, made[0]), os.path.join(outDir, made[0][:-4] + '_painted.jpg'))
        print('wrote', os.path.join(outDir, made[0][:-4] + '_painted.jpg'))
    sys.exit(0)

SCRIPT = os.path.abspath(sys.argv[1]); HERE = os.path.dirname(SCRIPT)
PASS = os.environ['PAINT_PASS']; MODE = sys.argv[4] if len(sys.argv) > 4 else 'tall'; TALL = MODE == 'tall'; LAY = os.environ['PAINT_DIR']
mod = types.ModuleType('neon3d'); exec(compile(open(os.path.join(HERE, 'neon3d.py')).read(), 'neon3d.py', 'exec'), mod.__dict__)
Base = mod.View

def fbm(w, h, cell, octaves, seed, sx=1.0, gain=0.55):
    r = np.random.RandomState(seed); out = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        c = cell / (2 ** o)
        gw, gh = max(2, int(w / (c * sx)) + 2), max(2, int(h / c) + 2)
        a = r.rand(gh, gw).astype(np.float32)
        out += amp * np.asarray(Image.fromarray(a, 'F').resize((w, h), Image.BICUBIC)); tot += amp; amp *= gain
    return out / tot

def blurF(a, r):
    import scipy.ndimage as nd
    return nd.gaussian_filter(np.asarray(a, np.float32), r)

def toImg(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

class View(Base):
    def render_faces(self):
        """Solid, dark, weathered masses: shaded by the light, hazed by distance, a few dim edges."""
        S, WS, HS = self.S, self.WS, self.HS
        mix, dim = self.g['mix'], self.g['dim']
        rig = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); rd = ImageDraw.Draw(rig)
        rglow = Image.new('RGB', (WS, HS)); rgd = ImageDraw.Draw(rglow)
        order = sorted(self.faces, key=lambda fc: (fc['group'], -np.linalg.norm(np.mean(fc['pts'], 0) - self.C)))
        for fc in order:
            pts, n = fc['pts'], fc['n']; cen = np.mean(pts, 0)
            if n @ (self.C - cen) <= 0 or self.depth(cen) < 0.5: continue
            q = [self.proj(p) for p in pts]
            nc = self.neon(np.mean([p[0] for p in q]))
            lam = max(0.0, n @ self.L); up = max(0.0, n[2])
            col = np.array((13, 8, 13), float) + lam * np.array((22, 13, 18)) + up * np.array((10, 6, 9))
            col = col * 0.8 + np.array(dim(nc, 0.06))                        # a touch of the neon's colour on everything
            haze = min(0.35, max(0.0, (self.depth(cen) - 25) / 110))
            col = col * (1 - haze) + np.array((52, 30, 40)) * haze            # far things fade into the fog
            rd.polygon(q, fill=tuple(int(c) for c in col) + (255,)); rgd.polygon(q, fill=(0, 0, 0))
            if fc['seams']:                                                    # only the lit edges catch the light
                rd.line(q + [q[0]], fill=dim(nc, 0.26 + 0.34 * lam) + (255,), width=max(1, S // 2 + 1))
            if fc['detail']: fc['detail'](self, fc, rd, rgd, nc)
        a = rig.split()[3]
        self.art.paste(rig, (0, 0), rig)
        self.glow = Image.composite(Image.new('RGB', (WS, HS)), self.glow, a); self.glow = ImageChops.add(self.glow, rglow)
        self.gd = ImageDraw.Draw(self.glow); self.ad = ImageDraw.Draw(self.art); self.faces = []
        return a

    def tube(self, pts, col, width=1.4, glowWidth=5, dimGlow=0.8):
        S = self.S; mix, dim, WHITE = self.g['mix'], self.g['dim'], self.g['WHITE']
        if getattr(self, 'mode', 'dark') == 'rim':                    # a thin rim of light, a soft glow
            self.gd.line(pts, fill=dim(col, 0.3), width=int(3 * S), joint='curve')
            self.ad.line(pts, fill=mix(col, WHITE, 0.3), width=max(1, int(0.6 * S)), joint='curve')
            return
        if getattr(self, 'mode', 'dark') == 'dark':                   # structure: a faint edge catching the light, no glow
            self.gd.line(pts, fill=dim(col, 0.1), width=int(3 * S), joint='curve')      # a faint rim of light, not neon
            self.ad.line(pts, fill=mix((16, 10, 14), col, 0.42), width=max(1, int(width * 0.7 * S)), joint='curve')
            return
        if glowWidth: self.gd.line(pts, fill=dim(col, dimGlow), width=int(glowWidth * S), joint='curve')
        self.ad.line(pts, fill=mix(col, WHITE, 0.3), width=max(1, int(width * 0.8 * S)), joint='curve')

    def render(self, blur=(28, 8), halo=80):
        if PASS != 'main':
            np.save(f'{LAY}/{PASS}_art.npy', np.asarray(self.art)); np.save(f'{LAY}/{PASS}_glow.npy', np.asarray(self.glow))
            np.save(f'{LAY}/{PASS}_halo.npy', np.asarray(self.halo))
            return self.art
        return paint(self, blur, halo)

def paint(v, blur, halo):
    S, WS, HS = v.S, v.WS, v.HS; g = v.g
    art = np.asarray(v.art, np.float32); white = np.load(f'{LAY}/white_art.npy').astype(np.float32)
    covered = (np.abs(art - white).max(2) < 8).astype(np.float32)          # drawn opaquely (black and white skies agree)
    covered = blurF(covered * 255, 0.6) / 255
    lightsAdd = art * (1 - covered[..., None])                              # what was added over the (black) sky: beams, pools
    hz = int(v.hz * S); yy = np.arange(HS, dtype=np.float32)[:, None]; xx = np.arange(WS, dtype=np.float32)[None, :]

    # ---- the storm sky: heavy cloud, lit from below and from a break behind the steeple ----
    sx0, sy0 = (v.proj((0.0, 34.0, 41.0))[0], v.proj((0.0, 34.0, 41.0))[1] - 60 * S) if TALL else (2130 * S, 70 * S)
    #                                             # the break in the cloud, over the spire
    rr = np.hypot((xx - sx0) / (900 * S), (yy - sy0) / (260 * S))
    cloud = fbm(WS, HS, 260 * S, 6, 11, sx=2.6)
    cloud2 = fbm(WS, HS, 90 * S, 5, 12, sx=3.5)
    dens = np.clip((cloud * 1.0 + cloud2 * 0.55 - 0.68) * 3.2, 0, 1) * np.clip(1.15 - yy / max(hz, 1), 0, 1)
    sky = np.zeros((HS, WS, 3), np.float32)
    t = np.clip(yy / max(hz, 1), 0, 1)
    sky = (np.array((8, 6, 9), np.float32) * (1 - t[..., None]) + np.array((40, 22, 30), np.float32) * t[..., None]) + 0 * xx[..., None]
    lightBreak = np.exp(-rr ** 2 * 1.6)
    DRAMA = os.environ.get('DRAMA') == '1'
    if DRAMA:                                                       # lightning: a forked bolt behind the town, the cloud lit by it
        bl = Image.new('L', (WS, HS)); bd_ = ImageDraw.Draw(bl); rb = random.Random(17)
        def bolt(x, y, ang, length, w, depth):
            pts = [(x, y)]
            while y < hz - 10 * S and length > 0:
                st_ = rb.uniform(10, 26) * S; ang += rb.uniform(-0.5, 0.5); ang = max(-0.6, min(0.6, ang))
                x += math.sin(ang) * st_; y += math.cos(ang) * st_; length -= st_; pts.append((x, y))
                if depth < 2 and rb.random() < (0.045 if TALL else 0.09):
                    bolt(x, y, ang + rb.choice((-1, 1)) * rb.uniform(0.5, 0.9), length * 0.45, max(1, w // 2), depth + 1)
            bd_.line(pts, fill=255, width=w, joint='curve')
        bx0 = (300 if TALL else 2460) * S
        bolt(bx0, (215 if TALL else 0) * S, 0.15, 2000 * S, (2 if TALL else 3) * S, 0)
        bA = np.asarray(bl, np.float32) / 255
        flash = blurF(bA, 60 * S); flash /= flash.max() + 1e-6
        BOLT = (bA, blurF(bA, 4 * S), flash)
        lightBreak = lightBreak + 0.0
    litCloud = np.array((128, 104, 116), np.float32) * (0.35 + 1.0 * lightBreak[..., None])   # pearl-grey tops, brighter near the break
    edge = np.clip(cloud2 - cloud * 0.6, 0, 1)[..., None]                    # ragged lit rims
    sky = sky * (1 - dens[..., None] * 0.6) + litCloud * dens[..., None] * (0.3 + 0.7 * np.clip(edge * 2.5, 0, 1.4))
    sky += np.array((255, 196, 206), np.float32) * (lightBreak ** 3)[..., None] * 0.22 * (1 - dens[..., None] * 0.6)
    if DRAMA:
        bA, bG, flash = BOLT
        sky += flash[..., None] * np.array((230, 170, 190), np.float32) * (0.25 + 1.4 * dens[..., None])   # the clouds lit from inside
        sky += bG[..., None] * np.array((255, 95, 115), np.float32) * 2.5 + bA[..., None] * np.array((255, 240, 245), np.float32)
    glowSky = blurF(np.asarray(v.glow.convert('L'), np.float32), 60 * S)[..., None]   # the city's light under the cloud
    sky += glowSky / 255 * np.array((255, 60, 90), np.float32) * 1.2 * (0.4 + dens[..., None])
    # the moon, small, behind thin cloud
    mx_, my_, mr = (930 * S, 380 * S, 30 * S) if TALL else (2700 * S, 95 * S, 26 * S)
    md = np.hypot(xx - mx_, yy - my_); md2 = np.hypot(xx - mx_ - mr * 0.55, yy - my_ + mr * 0.1)
    moon = ((md < mr) & (md2 > mr * 0.85)).astype(np.float32)
    moon = blurF(moon * 255, 1.2)[..., None] / 255
    sky = sky * (1 - moon) + np.array((236, 200, 205), np.float32) * moon * (1 - dens[..., None] * 0.5)
    sky += np.array((120, 70, 85), np.float32) * np.exp(-(md / (mr * 4)) ** 2)[..., None] * 0.5
    # far towers in the fog along the horizon
    far = Image.new('L', (WS, HS)); fd = ImageDraw.Draw(far); rf = random.Random(5); x = 0
    while x < WS:
        w_ = rf.randint(30, 110) * S; h_ = rf.randint(25, 120) * S * (1.4 if abs(x - 2130 * S) > 700 * S else 0.6)
        c_ = rf.randint(140, 255); fd.rectangle([x, hz - h_, x + w_, hz + 2], fill=c_)
        if rf.random() < 0.5: fd.rectangle([x + w_ * 0.2, hz - h_ * 1.18, x + w_ * 0.75, hz - h_], fill=c_)       # a stepped top
        if rf.random() < 0.35: fd.polygon([(x + w_ * 0.3, hz - h_), (x + w_ * 0.5, hz - h_ * 1.45), (x + w_ * 0.7, hz - h_)], fill=c_)
        if rf.random() < 0.4: fd.line([(x + w_ * 0.5, hz - h_ * 1.2), (x + w_ * 0.5, hz - h_ * 1.6)], fill=c_, width=S)   # a mast
        x += w_ + rf.randint(0, 40) * S
    farA = blurF(np.asarray(far, np.float32), 2.5 * S)[..., None] / 255
    horizonFog = np.exp(-((yy - hz) / (70 * S)) ** 2)[..., None] * np.array((70, 38, 50), np.float32)
    sky = sky + horizonFog * (1 - farA)
    sky = sky * (1 - farA * 0.8) + np.array((16, 10, 15), np.float32) * farA * 0.8 + farA * horizonFog * 0.25
    wl = Image.new('L', (WS, HS)); wd = ImageDraw.Draw(wl); fa = np.asarray(far)
    for _ in range(1800):
        x0, y0 = rf.randint(0, WS - 1), rf.randint(max(0, hz - 260 * S), hz - 2)
        if fa[y0, x0] > 0: wd.rectangle([x0, y0, x0 + S, y0 + S], fill=rf.randint(90, 255))
    sky += blurF(np.asarray(wl, np.float32), 0.6)[..., None] / 255 * np.array((255, 90, 100), np.float32) * 0.6
    # ---- the wet ground: dark stone, the scene mirrored in it, streaked and rippled ----
    ma = np.load(f'{LAY}/mirror_art.npy').astype(np.float32); mg = np.load(f'{LAY}/mirror_glow.npy').astype(np.float32)
    src = np.clip((2 * int(v.CY) - np.arange(HS)), 0, HS - 1)
    refl = ma[src] + 0.9 * np.asarray(Image.fromarray(np.clip(mg[src], 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10 * S)), np.float32)
    skyBlur = np.asarray(toImg(sky).filter(ImageFilter.GaussianBlur(6 * S)), np.float32)
    refl = refl + 1.0 * skyBlur[np.clip(2 * hz - np.arange(HS), 0, HS - 1)]
    rr_ = np.random.RandomState(3); shift = (blurF(rr_.randn(HS, 1).astype(np.float32) * 40, 2)[:, 0] * S * 3).astype(int)
    for y in range(hz, HS): refl[y] = np.roll(refl[y], shift[y], axis=0)
    rimg = Image.fromarray(np.clip(refl, 0, 255).astype(np.uint8))
    streak = np.asarray(rimg.filter(ImageFilter.BoxBlur(1)).resize((WS, HS // 14), Image.BILINEAR).resize((WS, HS), Image.BICUBIC), np.float32)
    refl = 0.45 * refl + 0.55 * streak
    puddle = np.clip((fbm(WS, HS, 70 * S, 4, 31, sx=4.0) - 0.4) * 4, 0.4, 1)[..., None]
    ground = np.array((10, 7, 10), np.float32) * (0.8 + 0.4 * fbm(WS, HS, 30 * S, 3, 32, sx=3)[..., None])
    ground = ground + refl * 0.95 * puddle
    import scipy.ndimage as nd
    L_ = 280 * S; k = np.exp(-np.arange(L_) / (120.0 * S)); k = np.concatenate([np.zeros(L_ - 1), k]); k /= k.sum() / 6
    src_ = np.asarray(v.glow, np.float32) + np.clip(art - 120, 0, 255) * covered[..., None]
    src_[:max(0, hz - 20 * S)] = 0                                      # only lights at the ground streak (lamps get their own)
    src_ = nd.gaussian_filter(src_, (0, 2 * S, 0))
    drip = nd.convolve1d(src_, k, axis=0, mode='constant')      # each light smeared straight down (downward only)
    wob = fbm(WS, HS, 8 * S, 2, 33, sx=0.15)[..., None]                 # broken into ripples
    ground = ground + drip * np.clip(wob * 1.8 - 0.3, 0, 1.4) * puddle * 0.95
    gm = np.clip((yy - hz) / (3 * S), 0, 1)[..., None]
    back = sky * (1 - gm) + ground * gm

    # ---- the picture: the scene's solid shapes over sky and ground, its light added ----
    out = back * (1 - covered[..., None]) + art * covered[..., None]
    out += lightsAdd * 0.9
    gl = np.asarray(ImageChops.add(v.glow.filter(ImageFilter.GaussianBlur(blur[0])), v.glow.filter(ImageFilter.GaussianBlur(blur[1]))), np.float32)
    out += gl * 0.85 + np.asarray(v.glow, np.float32) * 0.25
    out += np.asarray(v.halo.filter(ImageFilter.GaussianBlur(halo)), np.float32) * 1.1
    # rays of light through the break in the cloud, behind the spire
    ang = np.arctan2(yy - sy0, xx - sx0); rad = np.hypot(xx - sx0, yy - sy0)
    ra = np.random.RandomState(51).rand(720).astype(np.float32); ra = np.convolve(np.concatenate([ra, ra[:9]]), np.ones(9) / 9, 'valid')[:720]
    rays = ra[((ang + math.pi) / (2 * math.pi) * 720).astype(int) % 720] ** 3
    rays = rays * np.exp(-rad / (420 * S)) * (yy > sy0) * (1 - covered) * (yy < hz)
    out += rays[..., None] * np.array((255, 170, 180), np.float32) * 0.55
    # long streaks of light in the wet stone under the lamps, windows and fires (painted, not a true reflection)
    lights = []
    for x, y in (((-19.0, 22.0), (17.0, 20.0)) if TALL else ((-24.0, 16.0), (24.0, 16.0), (-40.0, 26.0), (40.0, 26.0))):
        lights.append(((x - np.sign(x) * 0.9, y - 1.7, 0), (255, 120, 110), 1.0, 0.5))
    wk = {'lit': 0.8, 'dim': 0.25, 'dark': 0.0}[os.environ.get('WINDOWS', 'lit')]
    for x in (-7.2, 7.2, 0.0, -2.9, 2.9):
        if wk: lights.append(((x, 29.6, 0), (255, 110, 120), wk, 0.9))
    for x, y in ((-7.8, 5.0), (7.8, 5.0), (-7.8, 24.6), (7.8, 24.6)): lights.append(((x, y, 0), (255, 120, 50), 0.8, 0.35))
    for x, y in ((12.0, 13.4), (12.4, 19.9)):
        for dx in (-0.75, 0.75): lights.append(((x + dx, y, 0), (255, 200, 180), 0.6, 0.25))
    st = np.zeros((HS, WS, 3), np.float32); rs = np.random.RandomState(61)
    bandsN = fbm(WS, HS, 5 * S, 2, 62, sx=10.0)                          # ripples cut across each streak
    for p3, col, k, w in lights:
        qx, qy = v.proj(p3); pw = max(3 * S, v.px(w, p3)); qy = int(max(qy, hz))
        if qy >= HS: continue
        x0, x1 = int(max(0, qx - pw * 4)), int(min(WS, qx + pw * 4))
        if x1 <= x0: continue
        ys = np.arange(qy, HS, dtype=np.float32)[:, None]; xs = np.arange(x0, x1, dtype=np.float32)[None, :]
        t = (ys - qy) / (HS - qy + 1)
        wig = np.sin(ys / (7 * S) + rs.rand() * 6) * pw * 0.25
        wid = pw * (1 + 1.5 * t)
        prof = np.exp(-((xs - qx - wig) / wid) ** 2) * np.exp(-t * 1.1) * k
        st[qy:, x0:x1] += prof[..., None] * np.array(col, np.float32)
    st *= np.clip(bandsN * 2.2 - 0.6, 0.1, 1.3)[..., None]
    out += st * (1 - covered[..., None]) * 2.2
    # a lone figure in a long coat on the wet stone, watching the church, its reflection under it
    fx, fyb, fh = (int(os.environ.get('FIG_X', '1000')) * S, int(os.environ.get('FIG_Y', '1225')) * S, 210 * S) if TALL else (1560 * S, 1050, 175 * S)
    F = lambda dx, dy: (fx + dx * fh, fyb - dy * fh)
    body = [F(-0.12, 0), F(-0.1, 0.25), F(-0.095, 0.55), F(-0.1, 0.74), F(-0.085, 0.79), F(-0.035, 0.82), F(-0.025, 0.85),
            F(0.025, 0.85), F(0.035, 0.82), F(0.085, 0.79), F(0.1, 0.74), F(0.095, 0.55), F(0.1, 0.25), F(0.14, 0)]
    fm = Image.new('L', (WS, HS)); fdr = ImageDraw.Draw(fm); fdr.polygon(body, fill=255)
    hc = F(0, 0.915); hr = 0.052 * fh; fdr.ellipse([hc[0] - hr, hc[1] - hr * 1.15, hc[0] + hr, hc[1] + hr * 1.15], fill=255)
    fmA = np.asarray(fm, np.float32)[..., None] / 255
    toward = -1 if v.proj((0.0, 30.0, 0.0))[0] < fx else 1                # the edge facing the church catches its light
    rim = np.clip(fmA - np.roll(fmA, -4 * S * toward, axis=1), 0, 1)                # its right edge catches the church's light
    out = out * (1 - fmA) + np.array((7, 4, 7), np.float32) * fmA + rim * np.array((255, 110, 110), np.float32)
    fr = np.zeros_like(fmA); h_ = int(fh)
    n_ = min(h_, HS - fyb); fr[fyb:fyb + n_] = fmA[fyb - n_:fyb][::-1]
    for y in range(fyb, min(HS, fyb + h_)): fr[y] = np.roll(fr[y], int(math.sin(y / (4.0 * S)) * 2 * S), axis=0)
    fr = blurF(fr[..., 0], 2 * S)[..., None] * np.exp(-np.clip(yy - fyb, 0, None) / (60 * S))[..., None]
    out = out * (1 - fr * 0.55)
    if DRAMA:                                                       # one searchlight swung down onto the lone watcher
        lamp = v.proj((17.0 - 0.9, 20.0 - 1.7, 15.6) if TALL else (-24.0 + 0.9, 16.0 - 1.7, 15.6)); fq = (fx, fyb)
        cone = Image.new('L', (WS, HS)); cd2 = ImageDraw.Draw(cone)
        cd2.polygon([(lamp[0] - 4 * S, lamp[1]), (lamp[0] + 4 * S, lamp[1]), (fq[0] + 80 * S, fq[1] + 8 * S), (fq[0] - 80 * S, fq[1] + 8 * S)], fill=95)
        cd2.ellipse([fq[0] - 95 * S, fq[1] - 14 * S, fq[0] + 95 * S, fq[1] + 22 * S], fill=170)
        cA = blurF(np.asarray(cone, np.float32), 9 * S)[..., None] / 255
        out += cA * (1 - fmA * 0.75) * np.array((255, 130, 125), np.float32) * 2.0
        out = out * (1 - fmA * 0.2) + rim * np.array((255, 150, 140), np.float32) * 0.35
    # low fog rolling over the square, lit by what's in it
    fog = fbm(WS, HS, 120 * S, 5, 41, sx=4.5) * np.exp(-((yy - hz - 30 * S) / (110 * S)) ** 2)
    fogLight = blurF(np.asarray(v.glow.convert('L'), np.float32), 40 * S)[..., None] / 255
    out += fog[..., None] * (np.array((46, 28, 36), np.float32) + fogLight * np.array((255, 70, 90), np.float32) * 1.6)
    # rain: long fine streaks, brighter where light falls through them
    rl = Image.new('L', (WS, HS)); rd = ImageDraw.Draw(rl); rr2 = random.Random(9)
    for _ in range(14000):
        x0, y0 = rr2.uniform(-200, WS), rr2.uniform(-200, HS); L = rr2.uniform(18, 60) * S
        rd.line([(x0, y0), (x0 + L * 0.18, y0 + L)], fill=rr2.randint(40, 150), width=1)
    rain = blurF(np.asarray(rl, np.float32), 0.7)[..., None] / 255
    lightMap = blurF(np.asarray(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).convert('L'), np.float32), 25 * S)[..., None] / 255
    out += rain * (np.array((70, 58, 66), np.float32) + lightMap * np.array((255, 150, 170), np.float32) * 1.4) * 0.55
    sp = Image.new('L', (WS, HS)); sd = ImageDraw.Draw(sp)                    # splashes on the wet ground
    for _ in range(2500):
        x0, y0 = rr2.uniform(0, WS), rr2.uniform(hz + 4 * S, HS); r_ = rr2.uniform(1, 3) * S * (0.4 + (y0 - hz) / (HS - hz))
        sd.ellipse([x0 - r_ * 2, y0 - r_ * 0.5, x0 + r_ * 2, y0 + r_ * 0.5], outline=rr2.randint(60, 160))
    out += blurF(np.asarray(sp, np.float32), 0.6)[..., None] / 255 * (np.array((60, 45, 55), np.float32) + lightMap * np.array((255, 140, 160), np.float32))
    # bloom, the grade (shadows to onyx-violet, lights to the family's warm), grain, vignette
    o8 = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    bright = o8.point(lambda c: max(0, c - 150) * 2)
    out += np.asarray(bright.filter(ImageFilter.GaussianBlur(18 * S)), np.float32) * 0.5
    lum = out.mean(2, keepdims=True) / 255
    out = out * (0.92 + 0.12 * lum) + (1 - lum) * np.array((3, 0, 3), np.float32)
    out += np.random.RandomState(1).randn(HS, WS, 1).astype(np.float32) * 4.0
    vig = 1 - 0.35 * (np.hypot((xx - WS * 0.5) / (WS * (0.55 if TALL else 0.8)), (yy - HS * 0.5) / (HS * 0.9)) ** 2).clip(0, 1)
    out = out * vig[..., None]
    if os.environ.get('DRAMA') == '1':
        o = np.clip(out / 255, 0, 1); out = 255 * (o * o * (3 - 2 * o) * 0.45 + o * 0.55)   # a gentle S-curve: deeper darks, brighter lights
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))

mod.View = View
sys.modules['neon3d'] = mod
lines = open(SCRIPT).read().split('\n')
MODES = {95: 'dark', 100: 'dark', 107: 'dark', 113: 'rim', 118: 'dark', 127: 'dark', 142: 'grid', 147: 'dark', 220: 'accent', 228: 'dark'}
for n in sorted(MODES, reverse=True): lines.insert(n - 1, f"v.mode = '{MODES[n]}'")
code = '\n'.join(lines)
WIN = os.environ.get('WINDOWS', 'lit')
if WIN != 'lit':
    code = code.replace("ad.polygon(q, fill=(110, 40, 26)); gd.polygon(q, fill=(70, 20, 10))",
                        "ad.polygon(q, fill=(48, 18, 14)); gd.polygon(q, fill=(16, 4, 2))" if WIN == 'dim' else "ad.polygon(q, fill=(14, 7, 10)); gd.polygon(q, fill=(0, 0, 0))")
if not TALL:                                                        # the grid runs on across the ground behind the title
    code = code.replace("for xg in np.arange(-36.0, 36.01, 2.4):", "for xg in np.arange(-96.0, 36.01, 2.4):")
    code = code.replace("v.line3d((-36, yg, 0), (36, yg, 0)", "v.line3d((-96, yg, 0), (36, yg, 0)")
code = code.replace("sa = sa * (0.3 + 0.7 * np.clip((xs_ - 900) / 900, 0, 1)) ** 1.4", "sa = sa * (0.72 + 0.28 * np.clip((xs_ - 700) / 1100, 0, 1))")   # the storm carries on behind the title
code = code.replace("fill=(150, 70, 50))", "fill=(52, 28, 28))")   # the clock face unlit
code = code.replace("outline=mix(ORANGE, WHITE, 0.3)", "outline=(40, 22, 26)")
code = code.replace("c2 = mix(col, WHITE, 0.4) if lit else col", "c2 = mix(col, WHITE, 0.4) if lit else mix((16, 10, 14), col, 0.3)")
code = code.replace("gd.line(body, fill=dim(col, 0.6), width=3 * w_)", "gd.line(body, fill=dim(col, 0.6 if lit else 0.05), width=3 * w_)")
code = code.replace("gd.line([X(0.22, 1.1), X(0.36, 2.35)], fill=dim(col, 0.5), width=3 * w_)", "gd.line([X(0.22, 1.1), X(0.36, 2.35)], fill=dim(col, 0.5 if lit else 0.05), width=3 * w_)")
code = code.replace("fill=(140, 30, 34) if lit else (80, 10, 18)); gd.polygon(robe, fill=(30, 2, 6))", "fill=(140, 30, 34) if lit else (28, 12, 18)); gd.polygon(robe, fill=(30, 2, 6) if lit else (0, 0, 0))")
code = code.replace("fill=mix(col, WHITE, 0.3) if lit else col, width=w_)", "fill=mix(col, WHITE, 0.3) if lit else mix((16, 10, 14), col, 0.3), width=w_)")
bg = {'mirror': '(0, 0, 0)', 'white': '(255, 255, 255)', 'main': '(0, 0, 0)'}[PASS]
code = code.replace("for y in range(HS): ad.line([(0, y), (WS, y)], fill=mix((4, 0, 4), (40, 6, 16), (y / HS) ** 1.6))",
                    f"ad.rectangle([0, 0, WS, HS], fill={bg})")
for line in code.splitlines():
    if line.startswith("v.art = ImageChops.add(v.art, Image.merge('RGB', [cl.point") or line.startswith("ad.ellipse([mq[0] - mr") or line.startswith("hd.ellipse([mq[0] - mr * 3"):
        code = code.replace(line, "pass")
if PASS == 'mirror':
    code = code.replace("CAM, TARGET = (0.0, -16.0, 8.0), (0.0, 30.0, 10.0)", "CAM, TARGET = (0.0, -16.0, -8.0), (0.0, 30.0, -10.0)")
assert 'pass' in code
sys.argv = [SCRIPT] + sys.argv[2:]
exec(compile(code, SCRIPT, 'exec'), {'__file__': SCRIPT, '__name__': '__main__'})
