"""Concept stills, soft 3D (matte, real shadows, no outline): a cat in a hood with Armin's muscle theme.
blender -b --factory-startup -P softcat.py -- <A|B|C> <out dir> [samples]
A red muscle-cat hood + screen face, B Armin's head as the hood + screen face, C a real cat face in the hood"""
import os
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/') + '/'
con = open(HERE + 'concept.py', encoding='utf8').read(); cat = open(HERE + 'cat.py', encoding='utf8').read()
def part(a, b, t=None): t = t or con; i = t.index(a); return t[i:t.index(b, i)]
import sys
SAMPLES = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 32
SAVE = '--save' in sys.argv   # only build and save catbot.blend, for moves.py
exec(con[:con.index('A=np.array')].replace("REPO='C:/Users/dam23/OneDrive/Desktop/Game for Seminar/scripts/armin/'", 'REPO=HERE'))
exec(part('A=np.array', "body=P2(")); exec(part('def smooth01', "RED1,RED2,PALE"))
i = src.index('def seg_dist'); exec(src[i:src.index('def paint(o')])
RED, DEEP, CREAM, INK_, PINKC = '#e5383f', '#b4222b', '#fff3ea', '#17151f', '#ffb0b4'
FAB = material('fab', rough=.72); SHELL = material('shell', '#fbf7f4', .35); CR = material('cream', CREAM, .7); RD = material('red', RED, .7); DP = material('deep', DEEP, .7)
BLK = material('blk', INK_, .3); SCREEN = material('screen', '#0c0b14', .12); PNK = material('pnk', PINKC, .7); GLD = material('gold', '#ffc23d', .35)
GLOW = material('glow', '#9fe8ff', emit=True); GLOW.node_tree.nodes['Emission'].inputs['Strength'].default_value = 1.25
WH = flat('wh', '#ffffff'); EYEB = material('eyeb', '#2a1218', .1); IRI = flat('iri', '#a8492e'); NOSE = material('nose', '#ff7480', .4); MTH = material('mth', '#7a1626', .6); TNG = material('tng', '#ff7d86', .5)
def M(o, m): o.data.materials.clear(); o.data.materials.append(m); return o
def base(co, c): return np.tile(lin(c), (len(co), 1))
def tree(o): return BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])
face, stuff = [], []
def on(o, b): stuff.append((o, b, False)); return o

# ---------- head inside the hood ----------
if V == 'C':
    head = M(melt([blob('sk', (0, -.05, 3.72), (1.70, 1.50, 1.32), 2.3, seg=96, ring=64)] + [blob('ck', (k * .84, -.52, 3.28), (.80, .98, .68), 2.1) for k in (1, -1)], 'head', .03, 22), FAB)
else:
    head = M(melt([blob('sk', (0, -.12, 3.62), (1.74, 1.44, 1.24), 3.4, seg=96, ring=64)], 'head', .03, 14), SHELL)
bvh = tree(head); exec(part('def fy(', 'def smooth01')); exec(part('def decal(', "for s,k in (('L',1)"))
i = cat.index('_line = line'); exec(cat[i:cat.index("for s, k in (('L', 1)", i)])
i = cat.index('def dec_on('); exec(cat[i:cat.index("for s, k in (('L', 1)", i)])
EX, EZ, MZ = (.72, 3.72, 3.12) if V == 'C' else (.66, 3.70, 3.20)
sq = lambda w, h, n=.45: (lambda t: (w * np.sign(math.cos(t)) * abs(math.cos(t)) ** n, h * np.sign(math.sin(t)) * abs(math.sin(t)) ** n))
if V == 'C':
    def hc(co, no):
        ax, z = np.abs(co[:, 0]), co[:, 2]; fr = (co[:, 1] < 0) * 1.; c = base(co, '#ffa94d')
        for x0, w in ((0, .10), (.34, .09)): c = mixc(c, '#e27a24', edge(np.sqrt(((ax - x0) / w) ** 2 + ((z - 4.62) / .40) ** 2), 1, .15) * fr)
        for z0 in (3.55, 3.27): c = mixc(c, '#e27a24', edge(np.sqrt(((ax - 1.56) / .22) ** 2 + ((z - z0) / .06) ** 2), 1, .2))
        m = np.minimum(np.sqrt((ax / .62) ** 2 + ((z - 3.10) / .40) ** 2), np.sqrt((ax / .16) ** 2 + ((z - 3.5) / .55) ** 2)); c = mixc(c, CREAM, edge(m, 1, .08) * fr)
        ck = np.sqrt(((ax - 1.16) / .26) ** 2 + ((z - 3.20) / .19) ** 2); return mixc(c, '#ff8a80', smooth01((1.2 - ck) / .6) * fr * .8)
    vc(head, hc)
    for s, k in (('L', 1), ('R', -1)):
        x = k * EX
        decal('e', x, EZ, ov(.35, .43), EYEB, .03, f'eye.{s}'); decal('e1', x, EZ - .16, ov(.26, .23), IRI, .038, f'pupil.{s}')
        decal('g', x - .10, EZ + .16, ov(.13, .15), WH, .05, f'pupil.{s}'); decal('g2', x + .13, EZ - .19, ov(.065, .07), WH, .05, f'pupil.{s}')
        line('lid', arc(x, EZ - .10, .34, .26), .055, EYEB, f'lid.{s}', .04)
        for dz in (.03, -.12): line('wh', [(k * 1.18, 3.38 + dz), (k * 1.48, 3.42 + dz * 1.6)], .02, EYEB, 'head', .015)
    decal('nz', 0, 3.40, lambda t: (.10 * math.cos(t), .065 * math.sin(t)), NOSE, .045, 'head')
    for k in (1, -1): line('om', [(k * (.13 - .13 * math.cos(a)), 3.27 - .10 * math.sin(a)) for a in np.linspace(0, math.pi * .95, 10)], .032, EYEB, 'head', .035)
    decal('mi', 0, 3.17, lambda t: (.20 * math.cos(t), (.02 if math.sin(t) > 0 else .28) * math.sin(t)), MTH, .035, 'open'); decal('tg', 0, 2.99, ov(.12, .08), TNG, .045, 'open')
else:
    decal('scr0', 0, 3.60, sq(1.42, .97), BLK, .02, 'head', 96, 24); decal('scr', 0, 3.60, sq(1.36, .91), SCREEN, .045, 'head', 96, 24)
    for s, k in (('L', 1), ('R', -1)):
        decal('e', k * EX, EZ, sq(.17, .30, .7), GLOW, .07, f'eye.{s}'); decal('e2', k * EX, EZ, ov(.01, .01), GLOW, .07, f'pupil.{s}')
        line('lid', arc(k * EX, EZ - .10, .30, .26), .075, GLOW, f'lid.{s}', .07)
        line('om', [(k * (.15 - .15 * math.cos(a)), 3.20 - .11 * math.sin(a)) for a in np.linspace(0, math.pi, 12)], .042, GLOW, 'head', .065)
        for j in (0, 1): line('ch', [(k * (1.0 + .13 * j), 3.27), (k * (1.05 + .13 * j), 3.36)], .03, toon('cheek', '#ff8f9a') if 0 else flat('ck', '#ff7f90'), 'head', .065)
    decal('n', 0, 1, ov(.01, .01), SCREEN, 0, 'open')
decal('n2', 0, 3.3, ov(.004, .004), SCREEN, -.2, 'smile'); decal('n3', 0, 3.3, ov(.004, .004), SCREEN, -.2, 'oh')

# ---------- the hood ----------
exec(part('def rod(', "if V=='A':   # teacher").replace('def disc', 'def disc'))
exec(part('def torus(', 'def rod('))
hood = melt([blob('h', (0, .08, 3.98), (2.16, 1.98, 1.82), 2.25, seg=96, ring=64), blob('hb', (0, -.05, 3.0), (1.85, 1.55, .85), 2.2, seg=64, ring=40)], 'hood', .03, 20)
ht = tree(hood); M(hood, FAB)
ox, oz, cz = 1.70, 1.19, 3.58
def hole(x, z, g=0): return ((np.abs(x) / (ox + g)) ** 2.4 + (np.abs(z - cz) / (oz + g)) ** 2.4)
import bmesh
bm = bmesh.new(); bm.from_mesh(hood.data)
# snap the edge of the hole to the exact curve, then cut
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().y < -.2 and hole(f.calc_center_median().x, f.calc_center_median().z) < 1], context='FACES')
bm.to_mesh(hood.data); bm.free()
def hoodc(co, no):
    x, y, z = np.abs(co[:, 0]), co[:, 1], co[:, 2]
    if V == 'B': return base(co, '#fffaf6')
    c = base(co, RED)
    fib = np.min([np.abs(x - k * (1 + .12 * (z - 5))) for k in (.0, .36, .72, 1.08, 1.44)], axis=0)
    c = mixc(c, DEEP, edge(fib, .022, .02) * edge(5.40 - z, 0, .05) * (y < 1.2))
    lim = np.minimum(np.sqrt(((x - .55) / 1.02) ** 2 + ((z - 4.62) / .78) ** 2), (hole(x, z, .30)) ** .42)
    return mixc(c, CREAM, edge(lim, 1, .03) * (y < -.2))
vc(hood, hoodc)
so = hood.modifiers.new('thick', 'SOLIDIFY'); so.thickness, so.offset = .13, -1
on(hood, 'head')
rim = []
for a in np.linspace(0, 2 * math.pi, 72, endpoint=False):
    x, z = ox * np.sign(math.cos(a)) * abs(math.cos(a)) ** (2 / 2.4), cz + oz * np.sign(math.sin(a)) * abs(math.sin(a)) ** (2 / 2.4)
    h = ht.ray_cast(Vector((x, -9, z)), Vector((0, 1, 0)))[0]; rim.append((x, h.y + .06, z))
def loop(pts, r, mat, bone, vox=.03):
    ps = []
    for a, b in zip(pts, pts[1:] + pts[:1]): ps += limb('l', a, b, r, r)
    o = melt(ps, 'loop', vox, 5); return on(M(o, mat), bone)
loop(rim, .10, CR if V != 'B' else RD, 'head')
if V == 'B':     # Armin's own face above the opening, his round ears
    for k in (1, -1):
        x, z = k * .60, 5.20
        dec_on(ht, 'r', x, z, ov(.45, .42), RD, .02, 'head'); dec_on(ht, 'w', x, z, ov(.31, .29), SHELL, .035, 'head'); dec_on(ht, 'p', x, z - .01, ov(.235, .225), BLK, .05, 'head'); dec_on(ht, 'g', x - .08, z + .08, ov(.075, .07), WH, .062, 'head')
        on(blob('ae', (k * 2.14, .15, 3.85), (.24, .26, .38), 2, SHELL), 'head')
else:
    for k in (1, -1): dec_on(ht, 'd', k * .52, 5.12, ov(.105, .12), BLK, .035, 'head')
    dec_on(ht, 'n', 0, 5.0, lambda t: (.13 * math.cos(t), .085 * math.sin(t)), BLK if V == 'A' else NOSE, .05, 'head')
    for k in (1, -1):
        for dz in (.05, -.09):
            keep, bvh = bvh, ht; line('w', [(k * .92, 5.0 + dz), (k * 1.24, 5.02 + dz * 1.7)], .022, BLK, 'head', .015); bvh = keep
def ear(k):
    c = {'A': RED, 'B': RED, 'C': RED}[V]
    tip, bs = np.array([k * 1.80, .10, 6.42]), np.array([k * 1.18, .10, 5.10])
    e = melt([blob('e', bs + (tip - bs) * q, [.74 * (1 - q) ** .85 + .10, .30 * (1 - q) + .10, .30 * (1 - q) + .10], 2, seg=32, ring=20) for q in np.linspace(0, 1, 26)], 'ear', .03, 8)
    M(e, RD); on(e, 'head'); et = tree(e)
    ax = (tip - bs)[[0, 2]] / np.linalg.norm((tip - bs)[[0, 2]]); px = np.array([ax[1], -ax[0]]); m = (bs + (tip - bs) * .42)[[0, 2]]
    def tri(w, h):
        def f(t):
            u, v = math.cos(t), math.sin(t); r = 1 / max(.0001, max(-v / .62, (abs(u) * 1.72 + v) / 1.0)); r = min(r, 1.35); p = px * (u * r * w) + ax * (v * r * h); return p[0], p[1]
        return f
    dec_on(et, 'i', m[0], m[1], tri(.52, .56), CR, .015, 'head', 64); dec_on(et, 'i2', *(m - ax * .12), tri(.33, .36), PNK, .03, 'head', 64)
for k in (1, -1): ear(k)

# ---------- suit ----------
body = M(melt([blob('t', (0, -.03, 1.38), (1.08, .94, .86), 2.15), blob('c', (0, 0, 1.86), (.88, .76, .6)), blob('n', (0, 0, 2.35), (.62, .52, .4))], 'body', .022, 14), FAB); bt = tree(body)
i = cat.index('TEND = ['); exec(cat[i:cat.index('def body_c', i)])
def bc(co, no):
    fr = no[:, 1] < .05; c = base(co, RED); d = np.min([seg_dist(co[:, [0, 2]], a, b) for a, b in TEND], axis=0)
    if V == 'B': return mixc(c, '#ffffff', edge(d, .052) * fr)
    q = np.sqrt((co[:, 0] / .74) ** 2 + ((co[:, 2] - 1.34) / .78) ** 2); c = mixc(c, CREAM, edge(q, 1, .04) * fr)
    six = [((0, .80), (0, 1.95))] + curve([(-.44, 1.58), (0, 1.48), (.44, 1.58)]) + curve([(-.42, 1.26), (0, 1.18), (.42, 1.26)]) + curve([(-.34, .97), (0, .91), (.34, .97)])
    return mixc(c, '#f08c86', edge(np.min([seg_dist(co[:, [0, 2]], a, b) for a, b in six], axis=0), .024) * fr)
vc(body, bc)
arms, legs = {}, {}
zig = lambda u: .07 * np.abs(((u * 1.6) % 1) * 2 - 1)
for s, f in SIDE.items():
    arms[s] = M(melt(limb('ua', J['shoulder'] * f, J['elbow'] * f, .28, .30) + limb('fa', J['elbow'] * f, J['wrist'] * f, .30, .34) + [blob('h', (J['palm'] + A * .04) * f, (.40, .35, .38))], 'arm ' + s, .02, 14), FAB)
    legs[s] = M(melt(limb('ul', J['hip'] * f, J['knee'] * f, .40, .43) + limb('ll', J['knee'] * f, J['ankle'] * f, .43, .46) + [blob('ft', np.array([.57, -.15, .30]) * f, (.50, .60, .30), 2.5)], 'leg ' + s, .022, 12), FAB)
    def ac(co, no):
        t = (co - J['shoulder'] * f) @ (A * f); ang = np.arctan2(co[:, 1] - J['shoulder'][1], (co - J['shoulder'] * f) @ (N * f))
        c = base(co, RED); d = np.min([seg_dist(co[:, [0, 2]], ((J['shoulder'] + A * .18 + N * o) * f)[[0, 2]], ((J['elbow'] + A * .10 + N * o) * f)[[0, 2]]) for o in (-.12, 0, .12)], axis=0)
        c = mixc(c, DEEP, edge(d, .018)); return mixc(c, CREAM if V != 'C' else '#ffa94d', edge(.74 + zig(ang) * 1.4 - t, 0, .025))
    vc(arms[s], ac)
    vc(legs[s], lambda co, no: mixc(base(co, RED), CREAM if V != 'C' else '#ffa94d', edge(co[:, 2] - .42 - zig(np.arctan2(co[:, 1], co[:, 0] - .54 * f[0])) * 1.2, 0, .025)))
# collar, badge with a dumbbell, drawstrings
col = [(.84 * math.cos(a), -.04 - .76 * math.sin(a), 2.22 - .16 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)]
loop(col, .10, DP if V != 'B' else SHELL, 'chest')
by, bz = -1.03, 1.93
on(blob('badge', (0, by, bz), (.29, .10, .27), 5, SHELL), 'chest'); q = by - .115
on(blob('b1', (0, q, bz), (.13, .025, .028), 3, RD, 20, 12), 'chest')
for k in (1, -1): on(blob('b2', (k * .115, q, bz), (.035, .03, .095), 3, RD, 20, 12), 'chest'); on(blob('b3', (k * .175, q, bz), (.028, .03, .062), 3, RD, 20, 12), 'chest')
for k in (1, -1):
    p = smooth([(k * .56, -.72, 2.22), (k * .62, -.98, 2.12), (k * .64, -1.0, 1.84), (k * .63, -1.02, 1.62)], 18); o = M(rod(p, [.055] * len(p), CR, 's', .02), CR); on(o, 'chest'); on(blob('tip', (p[-1][0], p[-1][1], p[-1][2] - .04), (.075, .075, .10), 3, BLK, 20, 14), 'chest')
# a plump cat tail with stripes
tp = smooth([(.15, .75, .95), (.95, 1.05, .72), (1.70, 1.0, .95), (2.08, .9, 1.55), (1.98, .85, 2.15)], 44)
tail = M(melt([blob('t', p, [r] * 3, seg=28, ring=18) for p, r in zip(tp, np.interp(np.linspace(0, 1, len(tp)), [0, .55, .9, 1], [.18, .33, .35, .30]))], 'tail', .03, 6), FAB)
TP = np.array(tp)
def tc(co, no):
    k = np.argmin(((co[:, None] - TP[None]) ** 2).sum(-1), axis=1) / len(TP); d = co - TP[np.minimum((k * len(TP)).astype(int), len(TP) - 1)]
    m1, m2 = ('#ffa94d', '#e27a24') if V == 'C' else (RED, DEEP); c = base(co, m1)
    for q in (.34, .47, .60): c = np.where((np.abs(k - q) < .026)[:, None], lin(m2), c)
    return mixc(c, CREAM, edge(.76 + zig(np.arctan2(d[:, 1], d[:, 0])) - k, 0, .03))
vc(tail, tc); on(tail, 'tail')

exec(part('# ---------- rig ----------', 'for o in [body,head,*arms').replace("for s,f in SIDE.items():\n    bone(", "bone('tail',(.15,.75,.95),(1.7,1.0,.95),'hips')\nfor s,f in SIDE.items():\n    bone(", 1))
for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam); scene.camera = cam
cam.data.lens = 96; cam.location = (0, -25, 4.4); cam.rotation_euler = (Vector((0, 0, 3.22)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
def area(loc, size, power, color=(1, 1, 1)):
    l = bpy.data.objects.new('a', bpy.data.lights.new('a', 'AREA')); scene.collection.objects.link(l); l.location = loc; l.rotation_euler = (Vector((0, 0, 3)) - l.location).to_track_quat('-Z', 'Y').to_euler(); l.data.size = size; l.data.energy = power; l.data.color = color
area((-6, -9, 11), 5, 1150, (1, .97, .94)); area((8, -7, 5), 7, 260, (.90, .94, 1)); area((4, 8, 9), 5, 650, (1, .95, .95))
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
scene.render.engine = 'CYCLES'; scene.cycles.samples = SAMPLES; scene.cycles.use_denoising = True; scene.cycles.max_bounces = 5
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    scene.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
scene.render.film_transparent = True; scene.view_settings.view_transform = 'Standard'; scene.render.resolution_x = scene.render.resolution_y = 800
if SAVE: scene.render.use_persistent_data = True; bpy.ops.wm.save_as_mainfile(filepath=HERE + 'catbot.blend', compress=True); sys.exit(0)
sys.path.insert(0, REPO); from pose import *
def shot(n): update(); scene.render.filepath = os.path.join(OUT, f'{V}-{n}.png'); bpy.ops.render.render(write_still=True)
def pads(side):
    """paw pads on the palm that faces the viewer"""
    update(); b = P[f'hand.{side}']; c = rig.matrix_world @ (b.head + (b.tail - b.head) * .62); u = (b.tail - b.head).normalized(); u.y = 0; u.normalize(); r = Vector((u.z, 0, -u.x)); out = []
    for dx, dz, w, h in ((0, -.08, .15, .12), (-.17, .10, .062, .075), (0, .17, .066, .08), (.17, .10, .062, .075)):
        p = c + r * dx + u * dz; dep = bpy.context.evaluated_depsgraph_get(); hit = scene.ray_cast(dep, Vector((p.x, -9, p.z)), Vector((0, 1, 0)))[1]
        o = blob('pad', hit, (w, .035, h), 2, PNK, 24, 16); mw = o.matrix_world.copy(); o.parent, o.parent_type, o.parent_bone = rig, 'BONE', b.name; update(); o.matrix_world = mw; out.append(o)
    return out
rest(); arms_down(); mouth('open'); shot('stand')
rest(); arms_down(); mouth('open'); eyes('closed' if V != 'C' else 'open')
arm('L', (1, -.35, .02), (.95, -.4, .85)); arm('R', (-.8, -.2, -.8), (-.4, -.5, -1)); turn('head', y=8); turn('root', y=-4); aim('thigh.R', (-.30, -.05, -1))
p_ = pads('L'); shot('hero')
for o in p_: o.hide_render = True
rest(); arms_down(); mouth('open'); eyes('closed')
for s, k in (('L', 1), ('R', -1)): aim(f'thigh.{s}', (.6 * k, -.4, -1)); arm(s, (k, -.65, .22), (.7 * k, -.5, .8))
turn('head', y=-6); body_up = P['root']; body_up.location = (0, 0, .35); shot('yay')
rest(); arms_down(); rig.rotation_euler.z = .85; mouth('smile'); shot('side')
