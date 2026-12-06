# A small 3D toolkit for the expansions' neon pictures (1.46.0, after CHROMEFURY's chase): solid shapes built from
# quads, boxes, cylinders and spheres, seen by a perspective camera, each face drawn as black gloss with a neon edge
# coloured by its place across the picture, the glow of what's behind blocked by what's in front.
# Used by playground3d.py; CHROMEFURY's chase_*.py carry their own copy of the same ideas.
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops


class View:
    def __init__(self, g, W, H, S, cam, target, foc, cx, cy, light=(0.4, -0.6, 0.7), hue0=0.0, hue1=1.0):
        self.g, self.W, self.H, self.S = g, W, H, S
        self.WS, self.HS = W * S, H * S
        self.C = np.array(cam, float)
        f = np.array(target, float) - self.C; self.f = f / np.linalg.norm(f)
        r = np.cross(self.f, [0, 0, 1.0]); self.r = r / np.linalg.norm(r)
        self.u = np.cross(self.r, self.f)
        self.FOC, self.CX, self.CY = foc * S, cx * S, cy * S
        L = np.array(light, float); self.L = L / np.linalg.norm(L)
        self.hue0, self.hue1 = hue0, hue1
        self.art = Image.new('RGB', (self.WS, self.HS)); self.ad = ImageDraw.Draw(self.art)
        self.glow = Image.new('RGB', (self.WS, self.HS)); self.gd = ImageDraw.Draw(self.glow)
        self.halo = Image.new('RGB', (self.WS, self.HS)); self.hd = ImageDraw.Draw(self.halo)
        self.faces = []
        hdir = np.cross([0, 0, 1.0], self.r)
        self.hz = (self.CY - self.FOC * (hdir @ self.u) / (hdir @ self.f)) / S   # the horizon, in picture units

    # ---- geometry ----
    def depth(self, p): return (np.asarray(p, float) - self.C) @ self.f
    def proj(self, p):
        v = np.asarray(p, float) - self.C; z = max(v @ self.f, 1e-3)
        return (self.CX + self.FOC * (v @ self.r) / z, self.CY - self.FOC * (v @ self.u) / z)
    def px(self, size, p): return self.FOC * size / max(self.depth(p), 1e-3)
    def neon(self, x):
        t = (x / self.WS - self.hue0) / (self.hue1 - self.hue0)
        return self.g['hue'](min(1.0, max(0.0, t)))

    def face(self, group, pts, normal=None, kind='solid', detail=None, seams=True, fill=None):
        pts = [np.asarray(p, float) for p in pts]
        n = normal if normal is not None else np.cross(pts[1] - pts[0], pts[2] - pts[0])
        n = np.asarray(n, float); n = n / (np.linalg.norm(n) + 1e-9)
        self.faces.append(dict(group=group, pts=pts, n=n, kind=kind, detail=detail, seams=seams, fill=fill))

    def box(self, group, x0, x1, y0, y1, z0, z1, **k):
        P = lambda x, y, z: (x, y, z)
        self.face(group, [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)], (1, 0, 0), **k)
        self.face(group, [P(x0, y1, z0), P(x0, y0, z0), P(x0, y0, z1), P(x0, y1, z1)], (-1, 0, 0), **k)
        self.face(group, [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)], (0, -1, 0), **k)
        self.face(group, [P(x1, y1, z0), P(x0, y1, z0), P(x0, y1, z1), P(x1, y1, z1)], (0, 1, 0), **k)
        self.face(group, [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)], (0, 0, 1), **k)
        self.face(group, [P(x0, y1, z0), P(x1, y1, z0), P(x1, y0, z0), P(x0, y0, z0)], (0, 0, -1), **k)

    def frame(self, a, b):
        a = np.asarray(a, float); b = np.asarray(b, float); ax = b - a; ax /= np.linalg.norm(ax)
        e1 = np.cross(ax, [0, 0, 1.0])
        if np.linalg.norm(e1) < 1e-6: e1 = np.cross(ax, [1.0, 0, 0])
        e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        return a, b, ax, e1, e2

    def cyl(self, group, a, b, radius, n=14, caps=True, **k):
        a, b, ax, e1, e2 = self.frame(a, b)
        ring = lambda c, i: c + radius * (math.cos(2 * math.pi * i / n) * e1 + math.sin(2 * math.pi * i / n) * e2)
        for i in range(n):
            nn = math.cos(2 * math.pi * (i + 0.5) / n) * e1 + math.sin(2 * math.pi * (i + 0.5) / n) * e2
            self.face(group, [ring(a, i), ring(b, i), ring(b, i + 1), ring(a, i + 1)], nn, seams=False, **k)
        if caps:
            self.face(group, [ring(b, i) for i in range(n)], ax, **k)
            self.face(group, [ring(a, i) for i in range(n)][::-1], -ax, **k)

    def rod(self, group, a, b, radius, **k):      # a thin bar: a cylinder with few sides
        self.cyl(group, a, b, radius, n=8, **k)

    def boxAlong(self, group, a, b, w, h, up=(0, 0, 1.0), **k):
        """A plank from a to b, w wide (across) and h thick (along up)."""
        a = np.asarray(a, float); b = np.asarray(b, float); ax = b - a
        upv = np.asarray(up, float); side = np.cross(ax, upv); side /= np.linalg.norm(side)
        top = np.cross(side, ax); top /= np.linalg.norm(top)
        c = [a + side * sw * w / 2 + top * th * h / 2 for sw, th in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        d = [p + ax for p in c]
        self.face(group, [c[3], c[2], d[2], d[3]], top, **k)
        self.face(group, [c[0], d[0], d[1], c[1]], -top, **k)
        self.face(group, [c[1], d[1], d[2], c[2]], side, **k)
        self.face(group, [c[0], c[3], d[3], d[0]], -side, **k)
        self.face(group, [c[0], c[1], c[2], c[3]], -ax / np.linalg.norm(ax), **k)
        self.face(group, [d[0], d[3], d[2], d[1]], ax / np.linalg.norm(ax), **k)

    def sphere(self, group, c, radius, n=10, scale=(1, 1, 1), **k):
        c = np.asarray(c, float); sc = np.asarray(scale, float)
        P = lambda i, j: c + radius * sc * np.array([math.sin(math.pi * i / n) * math.cos(2 * math.pi * j / (2 * n)),
                                                      math.sin(math.pi * i / n) * math.sin(2 * math.pi * j / (2 * n)),
                                                      math.cos(math.pi * i / n)])
        for i in range(n):
            for j in range(2 * n):
                q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                nn = np.mean(q, 0) - c
                self.face(group, q, nn, seams=False, **k)

    # ---- drawing ----
    def render_faces(self):
        """Every face front to back by group, then distance; black gloss, neon edges, glow hidden behind."""
        S, WS, HS = self.S, self.WS, self.HS
        mix, dim, WHITE = self.g['mix'], self.g['dim'], self.g['WHITE']
        rig = Image.new('RGBA', (WS, HS), (0, 0, 0, 0)); rd = ImageDraw.Draw(rig)
        rglow = Image.new('RGB', (WS, HS)); rgd = ImageDraw.Draw(rglow)
        order = sorted(self.faces, key=lambda fc: (fc['group'], -np.linalg.norm(np.mean(fc['pts'], 0) - self.C)))
        for fc in order:
            pts, n = fc['pts'], fc['n']
            cen = np.mean(pts, 0)
            if n @ (self.C - cen) <= 0 or self.depth(cen) < 0.5: continue
            q = [self.proj(p) for p in pts]
            lam = max(0.0, n @ self.L); base = 9 + 28 * lam
            col = fc['fill'] or (int(base * 1.1), int(base * 0.55), int(base * 0.65))
            rd.polygon(q, fill=col + (255,)); rgd.polygon(q, fill=(0, 0, 0))
            sx = np.mean([p[0] for p in q]); nc = self.neon(sx)
            far = min(1.0, 14.0 / max(self.depth(cen), 1.0)) ** 0.5   # far things a little dimmer
            lw = max(1, int(1.4 * S * (0.6 + 0.4 * far)))
            if fc['seams']:
                rd.line(q + [q[0]], fill=mix(dim(nc, 0.6 + 0.4 * far), WHITE, 0.3) + (255,), width=lw, joint='curve')
                rgd.line(q + [q[0]], fill=dim(nc, 0.65 * far), width=4 * S, joint='curve')
            elif len(q) == 4:
                for a_, b_ in ((q[3], q[0]), (q[1], q[2])):
                    rd.line([a_, b_], fill=mix(dim(nc, 0.6 + 0.4 * far), WHITE, 0.3) + (255,), width=lw)
                    rgd.line([a_, b_], fill=dim(nc, 0.65 * far), width=4 * S)
            if fc['detail']: fc['detail'](self, fc, rd, rgd, nc)
        a = rig.split()[3]
        big = a.filter(ImageFilter.MaxFilter(2 * 2 * S + 1))
        outl = Image.fromarray(np.clip(np.asarray(big, np.int16) - np.asarray(a, np.int16), 0, 255).astype(np.uint8))
        cols = Image.new('RGB', (WS, HS)); cd = ImageDraw.Draw(cols)
        for x in range(0, WS, 4): cd.line([(x, 0), (x, HS)], fill=self.neon(x), width=4)
        self.art.paste(rig, (0, 0), rig)
        self.art.paste(cols, (0, 0), outl)
        self.glow = Image.composite(Image.new('RGB', (WS, HS)), self.glow, a)
        self.glow = ImageChops.add(self.glow, rglow)
        self.glow.paste(cols, (0, 0), outl.filter(ImageFilter.MaxFilter(3)))
        self.gd = ImageDraw.Draw(self.glow); self.ad = ImageDraw.Draw(self.art)
        self.faces = []
        return a

    def tube(self, pts, col, width=1.4, glowWidth=5, dimGlow=0.8):
        S = self.S; mix, dim, WHITE = self.g['mix'], self.g['dim'], self.g['WHITE']
        self.gd.line(pts, fill=dim(col, dimGlow), width=int(glowWidth * S), joint='curve')
        self.ad.line(pts, fill=mix(col, WHITE, 0.35), width=max(1, int(width * S)), joint='curve')

    def line3d(self, a, b, col, width=1.4, glowWidth=5, steps=24, dimGlow=0.8):
        a = np.asarray(a, float); b = np.asarray(b, float)
        pts = [self.proj(a + (b - a) * t) for t in np.linspace(0, 1, steps) if self.depth(a + (b - a) * t) > 0.5]
        if len(pts) > 1: self.tube(pts, col, width, glowWidth, dimGlow)

    def render(self, blur=(28, 8), halo=80):
        gl = ImageChops.add(self.glow.filter(ImageFilter.GaussianBlur(blur[0])), self.glow.filter(ImageFilter.GaussianBlur(blur[1])))
        out = ImageChops.add(ImageChops.add(self.art, gl), self.glow.point(lambda v: v // 2))
        return ImageChops.add(out, self.halo.filter(ImageFilter.GaussianBlur(halo)))
