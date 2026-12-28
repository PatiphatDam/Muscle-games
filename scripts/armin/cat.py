"""Concept stills: a plush cat dressed up as Armin. blender -b --factory-startup -P cat.py -- <A|B|C> <out dir>
A hood up (Armin's face is the hood), B hoodie with Armin's face on the front, C Armin beanie and muscle vest."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
con = open(HERE + 'concept.py', encoding='utf8').read()
def part(a, b): i = con.index(a); return con[i:con.index(b, i)]
exec(con[:con.index('A=np.array')].replace("REPO='C:/Users/dam23/OneDrive/Desktop/Game for Seminar/scripts/armin/'", 'REPO=HERE'))
exec(part('A=np.array', "body=P2("))
exec(part('def smooth01', "RED1,RED2,PALE"))
i = src.index('def seg_dist'); exec(src[i:src.index('def paint(o')])
RED1, RED2, DEEP = '#ee4048', '#ff6f69', '#b9242e'
FUR, FUR2, MARK, IRIS, PAW = {
    'A': ('#ffb35c', '#fff1dc', '#e8812f', '#7fc241', '#fff1dc'),
    'B': ('#fff4e6', '#ffffff', '#f2994a', '#4aa8e0', '#fff4e6'),
    'C': ('#69728a', '#ffffff', '#4a5268', '#ffc42e', '#ffffff')}[V]
CLOTH = toon('cloth', gloss=.10, vertex=True); FURM = toon('furm', gloss=.16, vertex=True)
RIB = toon('rib', '#b9242e', gloss=.05); WHITEC = toon('whitec', '#ffffff', '#d9cfe6', gloss=.05); PINK = toon('pink', '#ffb3b3', gloss=.05)
F_IRIS2, F_NOSE = flat('iris', IRIS), flat('nose', '#ff7f8a'); F_RED = flat('fr', RED1); F_CREAM = flat('fc', '#ffffff')
def M(o, m): o.data.materials.clear(); o.data.materials.append(m); return o
def base(co, c): return np.tile(lin(c), (len(co), 1))

# ---------- cat head ----------
def headshape(name, g, top=0, voxel=.03, sm=26):
    return melt([blob('sk', (0, .05, 4.10 + top / 2), (1.98 + g, 1.70 + g, 1.52 + g + top / 2), 2.3, seg=96, ring=64)]
                + [blob('ck', (k * 1.12, -.40, 3.38), (1.02 + g, 1.08 + g, .84 + g), 2.1, seg=64, ring=40) for k in (1, -1)]
                + [blob('jaw', (0, -.3, 3.14), (1.3 + g, 1.18 + g, .70 + g), 2.2, seg=64, ring=40)], name, voxel, sm)
head = M(headshape('head', 0), FURM)
def tree(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
bvh = tree(head); hbvh = bvh
exec(part('def fy(', 'def smooth01'))
EX, EZ, MZ = .76, 3.72, 3.05
def head_c(co, no):
    x, ax, z = co[:, 0], np.abs(co[:, 0]), co[:, 2]; fr = (co[:, 1] < 0) * 1.
    c = base(co, FUR)
    if V == 'A':
        for x0, w in ((0, .11), (.36, .10)): c = mixc(c, MARK, edge(np.sqrt(((ax - x0) / w) ** 2 + ((z - 4.72) / .42) ** 2), 1, .12) * fr)
        for z0 in (3.62, 3.28): c = mixc(c, MARK, edge(np.sqrt(((ax - 2.02) / .36) ** 2 + ((z - z0 - .1 * (ax - 1.8)) / .075) ** 2), 1, .15))
    if V == 'B':
        c = mixc(c, MARK, edge(np.sqrt(((x - 1.10) / 1.02) ** 2 + ((z - 4.62) / .98) ** 2), 1, .03))
        c = mixc(c, '#6d4a3e', edge(np.sqrt(((x + 1.35) / .82) ** 2 + ((z - 5.0) / .80) ** 2), 1, .03))
    m = np.minimum(np.sqrt((ax / .74) ** 2 + ((z - 3.06) / .46) ** 2), np.sqrt((ax / .20) ** 2 + ((z - 3.6) / (1.25 if V == 'C' else .5)) ** 2))
    c = mixc(c, FUR2, edge(m, 1, .06) * fr)
    ck = np.sqrt(((ax - 1.44) / .34) ** 2 + ((z - 3.16) / .22) ** 2)
    return mixc(c, '#ff8f8f', smooth01((1.15 - ck) / .5) * fr * .85)
vc(head, head_c)
face = []
exec(part('def decal(', "for s,k in (('L',1)"))
_line = line
def line(name, pts, r, *a):
    """the same, with enough beads for a smooth stroke"""
    out = []
    for p, q in zip(pts, pts[1:]):
        n = max(1, int(math.dist(p, q) / (r * .7))); out += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    return _line(name, out + [pts[-1]], r, *a)
def smooth(pts, n=26):
    """Catmull-Rom through the points"""
    P_ = [np.array(p, float) for p in [pts[0], *pts, pts[-1]]]; out = []
    for i in range(1, len(P_) - 2):
        a, b, c, d = P_[i - 1:i + 3]
        for t in np.linspace(0, 1, max(3, n // (len(pts) - 1)), endpoint=False):
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [P_[-1]]
def dec_on(tr, *a, **k):
    global bvh
    keep, bvh = bvh, tr
    try: return decal(*a, **k)
    finally: bvh = keep
for s, k in (('L', 1), ('R', -1)):
    x = k * EX
    decal('ew', x, EZ, ov(.49, .53), F_LINE, .030, f'eye.{s}'); decal('ew2', x, EZ - .01, ov(.44, .475), F_WHITE, .040, f'eye.{s}')
    px = x - k * .04
    decal('p0', px, EZ - .02, ov(.375, .43), F_DARK, .050, f'pupil.{s}'); decal('p1', px, EZ - .07, ov(.32, .345), F_IRIS2, .058, f'pupil.{s}')
    decal('p2', px, EZ + .04, ov(.255, .30), F_DARK, .066, f'pupil.{s}')
    decal('g1', px - .12, EZ + .17, ov(.125, .145), F_WHITE, .078, f'pupil.{s}'); decal('g2', px + .15, EZ - .19, ov(.07, .08), F_WHITE, .078, f'pupil.{s}')
    line('lash', [(x + .49 * math.cos(a), EZ + .53 * math.sin(a)) for a in (np.linspace(.15, 2.5, 14) if k > 0 else np.linspace(.64, 2.99, 14))] , .05, F_LINE, f'eye.{s}', .05)
    line('lid', arc(x, EZ - .10, .38, .28), .062, F_LINE, f'lid.{s}', .05)
    for q, dz in ((0, .03), (1, -.13)): line('wh', [(k * 1.56, 3.40 + dz), (k * 1.96, 3.46 + dz * 1.7)], .026, F_LINE, 'head', .02)
decal('nz', 0, 3.36, lambda t: (.115 * math.cos(t), .075 * math.sin(t) * (1 if math.sin(t) > 0 else 1.25)), F_NOSE, .05, 'head')
for k in (1, -1):
    line('om', [(0, 3.20)] + [(k * (.15 - .15 * math.cos(a)), 3.20 - .11 * math.sin(a)) for a in np.linspace(.3, math.pi, 8)], .042, F_LINE, 'head', .05)
def mouth_s(w, h): return lambda t: (w * math.cos(t) * (1 if math.sin(t) > 0 else .96), (.03 if math.sin(t) > 0 else h) * math.sin(t))
decal('mo', 0, MZ + .06, mouth_s(.30, .43), F_LINE, .036, 'open'); decal('mi', 0, MZ + .05, mouth_s(.25, .37), F_MOUTH, .044, 'open'); decal('tg', 0, MZ - .20, ov(.16, .11), F_TONGUE, .052, 'open')
for k in (1, -1): decal('fang', k * .165, MZ + .02, lambda t: (.045 * math.cos(t), .085 * math.sin(t)), F_WHITE, .056, 'open')
line('sm', [(0, 3.10), (.001, 3.099)], .01, F_LINE, 'smile', 0); decal('oh', 0, MZ - .02, ov(.12, .15), F_MOUTH, .045, 'oh')

stuff = []
exec(part('def add(', "if V=='A':   # teacher"))
def ear(k, z0, out=0):
    c = FUR if V != 'B' else (MARK if k > 0 else '#6d4a3e')
    e = M(melt(limb('e', (k * 1.18, .05, z0 - .3), (k * (1.58 + out), .0, z0 + .72), .60, .13) + [blob('e2', (k * 1.05, .05, z0 - .25), (.62, .38, .5))], 'ear', .03, 8), FURM)
    for v in e.data.vertices: v.co.y = .05 + (v.co.y - .05) * .55
    vc(e, lambda co, no: base(co, c)); add(e, 'head')
    et = tree(e); keep = len(face)
    o = dec_on(et, 'in', k * (1.33 + out * .5), z0 + .14, lambda t: (.25 * math.cos(t) * (1 - .45 * math.sin(t)) + k * .10 * math.sin(t), .38 * math.sin(t)), PINK, .03, 'head')

# ---------- Armin's face, to sew on things ----------
def armin_face(tr, cx, cz, u, bone, smile=True):
    """u: size (1 = his own head)"""
    for k in (1, -1):
        x = cx + k * .80 * u
        dec_on(tr, 'ring', x, cz, ov(.64 * u, .64 * u), F_RED, .030, bone); dec_on(tr, 'w', x, cz, ov(.45 * u, .45 * u), F_WHITE, .040, bone)
        dec_on(tr, 'p', x, cz - .02 * u, ov(.34 * u, .34 * u), F_DARK, .050, bone)
        dec_on(tr, 'g', x - .11 * u, cz + .12 * u, ov(.12 * u, .12 * u), F_WHITE, .060, bone)
        if smile: dec_on(tr, 'c', cx + k * 1.42 * u, cz - .86 * u, ov(.26 * u, .22 * u), F_RED, .030, bone)
    if smile:
        dec_on(tr, 'm', cx, cz - .95 * u, lambda t: (.62 * u * np.sign(math.cos(t)) * abs(math.cos(t)) ** .5, .27 * u * math.sin(t)), F_RED, .030, bone)
        global bvh
        keep, bvh = bvh, tr
        line('ms', arc(cx, cz - .88 * u, .30 * u, -.16 * u, 11), .045 * max(u, .6), F_LINE, bone, .045); bvh = keep
def hoodshell(name, g, top, keepface):
    o = M(headshape(name, g, top), CLOTH)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keepface(f.calc_center_median())], context='FACES')
    bm.to_mesh(o.data); bm.free(); return o
def along(tr, pts, lift=0):
    r = []
    for x, z in pts:
        h = tr.ray_cast(Vector((x, -9, z)), Vector((0, 1, 0)))[0]; r.append((x, (h.y if h else 0) - lift, z))
    return r
def tubering(pts, r, mat, bone, name='rim'):
    ps = []
    for a, b in zip(pts, pts[1:] + pts[:1]): ps += limb(name, a, b, r, r)
    o = melt(ps, name, .035, 4); o.data.materials.clear(); o.data.materials.append(mat); return add(o, bone)
def stitches(tr, pts, bone):
    for i in range(0, len(pts), 2):
        p = along(tr, [pts[i]], .015)[0]; q = along(tr, [pts[(i + 1) % len(pts)]], .015)[0]
        m = [(p[j] * .75 + q[j] * .25) for j in range(3)], [(p[j] * .25 + q[j] * .75) for j in range(3)]
        for w in range(3): add(blob('st', [m[0][j] + (m[1][j] - m[0][j]) * w / 2 for j in range(3)], (.026, .022, .026), 2, F_RED, 8, 6), bone, False)

if V == 'A':
    ox, oz, cz = 1.62, 1.06, 3.62
    ell = lambda a, g=0: ((ox + g) * np.sign(math.cos(a)) * abs(math.cos(a)) ** .85, cz + (oz + g) * np.sign(math.sin(a)) * abs(math.sin(a)) ** .85)
    full = headshape('hs', .17, .62); ht = tree(full); bpy.data.objects.remove(full)
    hood = hoodshell('hood', .17, .62, lambda c: c.y > -.25 or (abs(c.x) / ox) ** 2.3 + (abs(c.z - cz) / oz) ** 2.3 > 1)
    vc(hood, lambda co, no: base(co, '#ffffff')); add(hood, 'head')
    tubering(along(ht, [ell(a) for a in np.linspace(0, 2 * math.pi, 56, endpoint=False)], .0), .095, RIB, 'head')
    stitches(ht, [ell(a, .20) for a in np.linspace(0, 2 * math.pi, 72, endpoint=False)], 'head')
    armin_face(ht, 0, 5.36, .76, 'head', smile=False)
    for k in (1, -1): add(blob('aear', (k * 2.22, .15, 3.95), (.26, .26, .40), 2, WHITEC), 'head')
    for k in (1, -1): ear(k, 5.62)
if V in 'BC':
    for k in (1, -1): ear(k, 5.28 if V == 'B' else 5.45)
if V == 'C':
    full = headshape('hs', .16, .42); ht = tree(full); bpy.data.objects.remove(full)
    cut = lambda c: c.z > 4.50 + .10 * c.y
    cap = hoodshell('cap', .16, .42, cut); vc(cap, lambda co, no: base(co, '#ffffff')); add(cap, 'head')
    ring = []
    for i in range(60):
        a = 2 * math.pi * i / 60; d = Vector((math.cos(a), math.sin(a), 0)); y = 0
        for _ in range(4):
            h = ht.ray_cast(Vector((0, 0, 4.52 + .10 * y)) + d * 6, -d)[0]; y = h.y
        ring.append(tuple(h))
    tubering(ring, .19, RIB, 'head', 'brim'); armin_face(ht, 0, 5.20, .64, 'head', smile=False)
    top = ht.ray_cast(Vector((0, 0, 9)), Vector((0, 0, -1)))[0].z
    pom = [blob('pom', (.30 * math.sin(b) * math.cos(a), .30 * math.sin(b) * math.sin(a), top + .24 + .28 * math.cos(b)), (.17,) * 3, 2, RIB, 16, 12) for b in (0, .8, 1.6, 2.3) for a in np.linspace(0, 6.28, 1 if b == 0 else 8, endpoint=False)]
    o = melt(pom, 'pom', .03, 3); o.data.materials.clear(); o.data.materials.append(toon('pomr', RED1, gloss=.05)); add(o, 'head')

# ---------- body and clothes ----------
body = M(melt([blob('t', (0, -.03, 1.36), (1.06, .92, .84), 2.1), blob('c', (0, 0, 1.84), (.86, .74, .6)), blob('n', (0, 0, 2.3), (.6, .5, .4))]
              + ([blob('hem', (0, -.02, 1.10), (1.14, .99, .52), 2.6)] if V == 'B' else []), 'body', .022, 14), CLOTH)
bt = tree(body)
TEND = [((0, .74), (0, 2.1))]
for s in (1, -1): TEND += curve([(s * .05, 1.66), (s * .42, 1.48), (s * .76, 1.74)]) + curve([(s * .84, 1.30), (s * .58, .80), (s * .10, .68)])
TEND += [((-.34, 1.32), (.34, 1.32)), ((-.30, 1.04), (.30, 1.04))]
def body_c(co, no):
    fr = no[:, 1] < .05; c = mixc(base(co, RED1), RED2, smooth01((1.5 - co[:, 2]) / 1.0) * .6)
    if V == 'B':
        f = np.abs(((co[:, 0] + 5) / .17) % 1 - .5) * .17
        c = mixc(c, DEEP, edge(f, .012) * (co[:, 2] < .86)); c = mixc(c, DEEP, (co[:, 2] < .86) * .45)
        return c
    return mixc(c, '#ffffff', edge(np.min([seg_dist(co[:, [0, 2]], a, b) for a, b in TEND], axis=0), .050) * fr)
vc(body, body_c)
arms, legs = {}, {}
SL = {'A': .92, 'B': .88, 'C': .04}[V]      # sleeve length along the arm
for s, f in SIDE.items():
    puff = .05 if V == 'B' else 0
    a_ = limb('ua', J['shoulder'] * f, J['elbow'] * f, .26 + puff, .27 + puff) + limb('fa', J['elbow'] * f, (J['wrist'] - A * .06) * f, .27 + puff, .29 + puff) + [blob('h', (J['palm'] + A * .04) * f, (.36, .32, .34))]
    arms[s] = M(melt(a_, 'arm ' + s, .02, 12), CLOTH)
    legs[s] = M(melt(limb('ul', J['hip'] * f, J['knee'] * f, .38, .40) + limb('ll', J['knee'] * f, J['ankle'] * f, .40, .42) + [blob('ft', np.array([.57, -.14, .29]) * f, (.48, .58, .29), 2.3)], 'leg ' + s, .022, 12), CLOTH)
    def ac(co, no):
        t = (co - J['shoulder'] * f) @ (A * f); c = mixc(base(co, RED1), RED2, smooth01((t - .3) / .7) * .7)
        d = np.min([seg_dist(co[:, [0, 2]], ((J['shoulder'] + A * .18 + N * o) * f)[[0, 2]], ((J['wrist'] - A * .22 + N * o) * f)[[0, 2]]) for o in (-.12, 0, .12)], axis=0)
        c = mixc(c, DEEP, edge(d, .018) * (no[:, 1] < .1))
        g = base(co, FUR)
        if V == 'A': g = base(co, PAW)
        if V == 'C': g = mixc(g, PAW, edge(.92 - t, 0, .04))
        return np.where((t > SL)[:, None], g, c)
    vc(arms[s], ac)
    def lc(co, no):
        z = co[:, 2]; c = mixc(base(co, RED1), RED2, smooth01((.75 - z) / .5) * .5)
        if V == 'A': return np.where((z < .40)[:, None], base(co, PAW), c)
        if V == 'B': return np.where((z < .62)[:, None], base(co, '#3d4660'), base(co, FUR))     # socks
        c = np.where((z < .60)[:, None], base(co, RED1), base(co, FUR))                          # red socks, white tendon stripes
        return mixc(c, '#ffffff', edge(np.minimum(np.abs(z - .50), np.abs(z - .38)), .026))
    vc(legs[s], lc)
    if V != 'C': add(torus((J['wrist'] - A * (.04 if V == 'A' else .08)) * f, .27 + puff, .085, RIB, nrm=A * f), f'fore.{s}')
    else: add(torus((J['shoulder'] + A * .06) * f, .27, .05, WHITEC, nrm=A * f), f'arm.{s}')
    if V == 'B': add(torus(np.array([.52, -.01, .60]) * f, .37, .06, toon('sock' + s, '#55607f', gloss=.05), nrm=(0, 0, 1)), f'shin.{s}')
    if V == 'A': add(torus(np.array([.53, -.01, .42]) * f, .385, .07, RIB, nrm=(0, 0, 1)), f'shin.{s}')
if V == 'B':
    # a white patch with Armin's face, hood lying on the back, drawstrings
    dec_on(bt, 'patch0', 0, 1.42, lambda t: (.66 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .8, .54 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .8), F_LINE, .018, 'chest')
    dec_on(bt, 'patch', 0, 1.42, lambda t: (.62 * np.sign(math.cos(t)) * abs(math.cos(t)) ** .8, .50 * np.sign(math.sin(t)) * abs(math.sin(t)) ** .8), F_CREAM, .026, 'chest')
    armin_face(bt, 0, 1.52, .36, 'chest')
    col = [(1.18 * math.cos(a), .10 - .98 * math.sin(a), 2.24 + .12 * math.cos(2 * a) - .10 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
    tubering(col, .23, WHITEC, 'chest', 'collar')
    for k in (1, -1):
        p = [(k * .74, -.92, 2.0), (k * .80, -.92, 1.66), (k * .80, -.94, 1.40)]
        p = smooth(p, 12); add(rod(p, [.05] * len(p), WHITEC, 'string', .02), 'chest'); add(blob('tip', p[-1], (.065, .065, .11), 2.4, RIB, 16, 12), 'chest')
elif V == 'A':
    add(blob('bell', (0, -.98, 2.06), (.17, .15, .17), 2, GOLD), 'chest'); add(blob('slot', (0, -1.13, 2.02), (.09, .03, .025), 2, F_LINE, 16, 10), 'chest', False)
else:
    col = [(.80 * math.cos(a), -.02 - .72 * math.sin(a), 2.16 - .14 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 36, endpoint=False)]
    tubering(col, .075, TEAL, 'chest', 'scarf'); add(disc((0, -.86, 1.92), .20, .07, GOLD, (0, -1, .15)), 'chest')
# tail
tp = [(.2, .75, .95), (.9, 1.0, .85), (1.45, .95, 1.10), (1.72, .85, 1.62), (1.62, .8, 2.06)]
tp = smooth(tp); tail = M(rod(tp, list(np.interp(np.linspace(0, 1, len(tp)), [0, .5, 1], [.16, .20, .18])), WHT, 'tail', .03), FURM)
def tc(co, no):
    c = base(co, FUR)
    if V == 'A':
        for q in ((1.15, .92), (1.62, 1.34), (1.74, 1.72)): c = mixc(c, MARK, edge(np.hypot(co[:, 0] - q[0], co[:, 2] - q[1]), .13, .04))
    if V == 'B': c = mixc(c, MARK, edge(1.45 - co[:, 2], 0, .04))
    if V == 'C': c = mixc(c, '#ffffff', edge(1.80 - co[:, 2], 0, .04))
    return c
vc(tail, tc); add(tail, 'hips')

exec(part('# ---------- rig ----------', "rest(); arms_down(); mouth('open')\nif V=='A':"))
rest(); arms_down(); mouth('open')
if V == 'A': arm('L', (1, -.6, .15), (.75, -.6, .95)); arm('R', (-1, -.4, -.12), (-1, -.45, .10)); turn('head', y=-7); turn('root', y=-3)
if V == 'B': arm('L', (1, -.6, .0), (.55, -.7, 1)); arm('R', (-.8, -.5, -.6), (.35, -1, .05)); turn('head', y=7); turn('root', y=3)
if V == 'C':
    for s, k in (('L', 1), ('R', -1)): arm(s, (k, -.5, -.02), (.50 * k, -.65, 1))
    turn('head', y=-6); turn('root', y=2)
shot('hero')
rest(); arms_down(); eyes('closed'); mouth('open')
for s, k in (('L', 1), ('R', -1)): aim(f'thigh.{s}', (.6 * k, -.4, -1)); arm(s, (k, -.65, .22), (.7 * k, -.5, .8))
turn('head', y=5); shot('yay')
rest(); arms_down(); rig.rotation_euler.z = .75; mouth('smile'); shot('side')
