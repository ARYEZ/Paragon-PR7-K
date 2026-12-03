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
src = src[:a] + "    pyramid3d(sc, hz)\n" + src[b:]

PYRAMID = r'''
def pyramid3d(sc, hz):
    """The pyramid of rank in 3D, drawn into the scene's layers (tall picture coordinates)."""
    sys.path.insert(0, HERE)
    from neon3d import View
    S = 2; ns = globals()
    D, Hp, half, turn = 260.0, 67.3, 34.0, math.radians(22)
    v = View(ns, W, H, S, (0.0, 0.0, 0.3), (0.0, 100.0, 0.3), 2600, W / 2, hz)
    c0 = np.array((0.0, D, 0.0))
    def corner(i, f):                                   # corner i (0 front-left, 1 front-right ...) at height share f
        a_ = turn + math.pi / 4 + i * math.pi / 2 + math.pi
        r_ = half * (1 - f) * math.sqrt(2)
        return c0 + np.array((r_ * math.sin(a_), r_ * math.cos(a_), Hp * f))
    levels = [0.0, 0.21, 0.42, 0.6, 0.79, 1.0]
    for lo, hi in zip(levels[:-1], levels[1:]):
        for i in range(4):
            j = (i + 1) % 4
            pts = [corner(i, lo), corner(j, lo), corner(j, hi), corner(i, hi)]
            if hi == 1.0: pts = pts[:3]
            v.face(3, pts, fill=(18, 5, 5))
    A = v.render_faces()
    def on(i, f, s):                                    # a point on face i (corner i to i+1) at height f, across s
        return corner(i, f) + (corner((i + 1) % 4, f) - corner(i, f)) * s
    for i in range(4):
        n = np.cross(corner((i + 1) % 4, 0) - corner(i, 0), corner(i, 0.5) - corner(i, 0))
        if n @ (v.C - corner(i, 0.3)) <= 0: continue    # only the faces we see
        for (f0, f1, cells) in ((0.6, 0.79, 3), (0.42, 0.6, 5)):        # the upper tiers in triangles
            k_ = (cells + 1) // 2
            for k in range(k_):
                s0, s1 = k / k_, (k + 1) / k_
                pa, pt, pb = on(i, f0, s0), on(i, f1, (k + 0.5) / k_), on(i, f0, s1)
                v.tube([v.proj(pa), v.proj(pt), v.proj(pb)], dim(ORANGE, 0.6), 1.0, 5)
        for k in (1, 2):                                # the lower tier in three cells
            v.line3d(on(i, 0.42, k / 3 + 0.04), on(i, 0.21, k / 3 - 0.04), dim(ORANGE, 0.6), 1.0, 5)
    ap = v.proj(c0 + (0, 0, Hp))
    v.gd.ellipse([ap[0] - 20, ap[1] - 20, ap[0] + 20, ap[1] + 20], fill=(255, 200, 140))
    art = v.art.resize((W, H), Image.LANCZOS); glow = v.glow.resize((W, H), Image.LANCZOS)
    m = A.resize((W, H), Image.LANCZOS)
    sc.art.paste(art, (0, 0), m)
    G = np.asarray(sc.glow, np.float32) * (1 - np.asarray(m, np.float32)[..., None] / 255) + np.asarray(glow, np.float32)
    sc.glow.paste(Image.fromarray(np.clip(G, 0, 255).astype(np.uint8)), (0, 0))
    apS = (ap[0] / S, ap[1] / S)
    sc.h.polygon([(p[0] / S, p[1] / S) for p in [v.proj(corner(i, 0)) for i in range(4)]], fill=(40, 10, 6))
    sc.g.ellipse([apS[0] - 10, apS[1] - 10, apS[0] + 10, apS[1] + 10], fill=(255, 200, 140))
    sc.h.ellipse([apS[0] - 120, apS[1] - 120, apS[0] + 120, apS[1] + 120], fill=(120, 50, 20))   # the apex glowing
'''
src = src.replace("def slingblade():", PYRAMID + "\ndef slingblade():", 1)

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
    exec(compile(wsrc, 'wide.py', 'exec'), w)
    w['src'] = src                                      # its slingblade() runs art.py's scene from this source
    w['slingblade']()
