"""Armin, the muscle buddy, in 3D: builds the model and its skeleton from nothing and saves armin.blend.
   blender -b --python-exit-code 1 -P scripts/armin/build.py -- <out.blend>
Front is -Y, up is +Z, he stands on z=0 and is about 6 units tall, nearly two thirds of it head (toy proportions). His own left side is +X (".L").
"""
import bpy, sys, math
import numpy as np
from mathutils import Vector

OUT = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

RED, DARK, WHITE, INK, MOUTH = '#ef4444', '#b91c1c', '#ffffff', '#1f2937', '#3a1414'
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return np.array([x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c])

# ---------- materials ----------
def material(name, color=None, rough=.5, emit=False, cull=False):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    if emit:
        s = nt.nodes.new('ShaderNodeEmission')
        s.inputs['Color'].default_value = (*lin(color), 1)
    else:
        s = nt.nodes.new('ShaderNodeBsdfPrincipled')
        s.inputs['Roughness'].default_value = rough
        if color:
            s.inputs['Base Color'].default_value = (*lin(color), 1)
        else:  # painted per vertex
            a = nt.nodes.new('ShaderNodeVertexColor')
            a.layer_name = 'Col'
            nt.links.new(a.outputs['Color'], s.inputs['Base Color'])
    nt.links.new(s.outputs[0], out.inputs['Surface'])
    m.use_backface_culling = cull
    return m

PAINT = material('paint', rough=.45)
OUTLINE = material('outline', INK, emit=True, cull=True)
EYE = material('eye white', WHITE, .25)
PUPIL = material('pupil', '#141414', .2)
GLINT = material('glint', WHITE, emit=True)
MOUTH_M = material('mouth', MOUTH, .6)
TONGUE = material('tongue', '#f87171', .5)

# ---------- shapes ----------
def obj(name, verts, faces, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    me.shade_smooth()
    return o

def blob(name, c, axes, n=2.0, mat=PAINT, seg=48, ring=32):
    """Superellipsoid: n=2 is an ellipsoid, higher is boxier."""
    vs, fs = [], []
    for i in range(ring + 1):
        t = math.pi * i / ring
        for j in range(seg):
            p = 2 * math.pi * j / seg
            d = np.array([math.sin(t) * math.cos(p), math.sin(t) * math.sin(p), math.cos(t)])
            vs.append(np.array(c) + d * (np.abs(d / axes) ** n).sum() ** (-1 / n))
    for i in range(ring):
        for j in range(seg):
            k = (j + 1) % seg
            fs.append((i * seg + j, (i + 1) * seg + j, (i + 1) * seg + k, i * seg + k))
    o = obj(name, vs, fs, mat)
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
    return o

def limb(name, a, b, ra, rb):
    """A cone with round ends, as a chain of balls that the remesh melts together."""
    a, b = np.array(a, float), np.array(b, float)
    n = max(3, int(np.linalg.norm(b - a) / .06))
    return [blob(f'{name}{i}', a + (b - a) * i / n, [ra + (rb - ra) * i / n] * 3, seg=24, ring=14) for i in range(n + 1)]

def melt(parts, name, voxel, smooth):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts: o.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]
    if len(parts) > 1: bpy.ops.object.join()
    o = bpy.context.object
    o.name = name
    o.data.remesh_voxel_size = voxel
    bpy.ops.object.voxel_remesh()
    m = o.modifiers.new('s', 'SMOOTH'); m.factor = .5; m.iterations = smooth
    bpy.ops.object.modifier_apply(modifier='s')
    o.data.shade_smooth()
    return o

# ---------- body, arms and legs: separate soft pieces like a vinyl toy, so a raised arm never drags the tummy ----------
A = np.array([.80, 0, -.60])                       # resting arm direction (A-pose, his left)
N = np.array([.60, 0, .80])                        # across the hand, thumb side (up)
J = {'shoulder': np.array([.94, -.04, 2.0])}
J['elbow'] = J['shoulder'] + A * .50
J['wrist'] = J['elbow'] + A * .40
J['palm'] = J['wrist'] + A * .24
J['hip'], J['knee'], J['ankle'] = np.array([.46, 0, .92]), np.array([.48, -.03, .62]), np.array([.49, 0, .34])
SIDE = {'L': np.array([1, 1, 1]), 'R': np.array([-1, 1, 1])}

# a chubby pear: round tummy low, narrower chest, short thick limbs, round hands
body = melt([blob('tummy', (0, -.02, 1.40), (1.04, .88, .86), 2.15), blob('chest', (0, 0, 1.84), (.99, .82, .64), 2.1),
             blob('neck', (0, 0, 2.3), (.6, .55, .4))], 'body', .022, 14)
arms, legs = {}, {}
for s, f in SIDE.items():
    parts = limb('ua', J['shoulder'] * f, J['elbow'] * f, .30, .29) + limb('fa', J['elbow'] * f, J['wrist'] * f, .29, .25)
    parts.append(blob('mitten', (J['palm'] + A * .05) * f, (.33, .28, .33)))
    arms[s] = melt(parts, f'arm {s}', .02, 10)
    parts = limb('ul', J['hip'] * f, J['knee'] * f, .38, .36) + limb('ll', J['knee'] * f, J['ankle'] * f, .36, .33)
    parts.append(blob('foot', np.array([.51, -.15, .26]) * f, (.41, .53, .26), 2.2))
    legs[s] = melt(parts, f'leg {s}', .022, 10)

def seg_dist(p, a, b):
    a, b = np.array(a, float), np.array(b, float)
    ab = b - a
    t = np.clip(((p - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(p - (a + t[:, None] * ab), axis=1)

def curve(pts, n=14):
    """Quadratic curve through control points, as short straight pieces."""
    p0, p1, p2 = (np.array(p, float) for p in pts)
    q = [(1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t * t * p2 for t in np.linspace(0, 1, n)]
    return list(zip(q[:-1], q[1:]))

def paint(o, layers, base):
    me = o.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    no = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('normal', no); no = no.reshape(-1, 3)
    col = np.tile(lin(base), (len(co), 1))
    lift = np.zeros(len(co))
    for dist, width, color, up in layers(co, no):
        m = np.clip((width - dist) / .03 + .5, 0, 1)
        col = col * (1 - m[:, None]) + lin(color) * m[:, None]
        lift = np.maximum(lift * (1 - m), m * up) if up >= 0 else lift + m * up
    me.vertices.foreach_set('co', (co + no * lift[:, None]).ravel())
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    ca.data.foreach_set('color', np.c_[col, np.ones(len(col))].ravel())
    me.update()

def body_layers(co, no):
    far = 9.0
    front = np.where((no[:, 1] < -.05) & (np.abs(co[:, 0]) < 1.2) & (co[:, 2] > .5), 0, far)
    flat = co[:, [0, 2]]
    def lines(segs):
        return np.min([seg_dist(flat, a, b) for a, b in segs], axis=0) + front
    # the drawing's tendons: linea alba, under the pecs, two rows of abs, the V of the groin
    t = [((0, .70), (0, 2.12)), ((-.35, 1.32), (.35, 1.32)), ((-.31, 1.05), (.31, 1.05))]
    for s in (1, -1):
        t += curve([(s * .06, 1.64), (s * .44, 1.46), (s * .78, 1.72)])
        t += curve([(s * .80, 1.28), (s * .56, .80), (s * .10, .66)])
    yield lines(t), .058, WHITE, .012
def arm_layers(f):
    def layers(co, no):
        yield np.abs((co - J['wrist'] * f) @ (A * f)), .055, WHITE, .006      # wrist tendon
        o = [N * .10, N * -.10]                                              # muscle fibres
        d = [seg_dist(co[:, [0, 2]], ((J['shoulder'] + A * .20 + k) * f)[[0, 2]], ((J['wrist'] - A * .15 + k) * f)[[0, 2]]) for k in o]
        yield np.min(d, axis=0) + np.where(no[:, 1] < 0, 0, 9.0), .022, DARK, -.01
    return layers
def leg_layers(co, no): return ()
paint(body, body_layers, RED)
for s, f in SIDE.items():
    paint(arms[s], arm_layers(f), RED)
    paint(legs[s], leg_layers, RED)

# ---------- head ----------
HC = np.array([0, 0, 4.06])
HA = np.array([2.14, 1.86, 1.86])
head = melt([blob('skull', HC, HA, 2.12, seg=96, ring=64),
             blob('earL', (2.13, .05, 3.86), (.30, .32, .42)), blob('earR', (-2.13, .05, 3.86), (.30, .32, .42))], 'head', .02, 10)
def face_y(x, z, n=2.12):
    """y of the front of the skull at (x, z)"""
    r = 1 - abs(x / HA[0]) ** n - abs((z - HC[2]) / HA[2]) ** n
    return -HA[1] * max(r, 0) ** (1 / n)
EX, EZ = .84, 3.90
def head_layers(co, no):
    front = np.where(co[:, 1] < -.2, 0, 9.0)
    x, z = co[:, 0], co[:, 2]
    for s in (1, -1):
        yield np.hypot(x - s * EX, z - EZ) + front, .76, RED, .008
        yield np.hypot((x - s * 1.50) / 1.05, z - 3.02) + front, .33, RED, .008
    q = np.hypot(np.maximum(np.abs(x) - .34, 0), z - 2.94) + front
    yield q, .31, RED, .01
paint(head, head_layers, WHITE)

# ---------- eyes, mouths ----------
face = []   # (object, bone)
def disc(name, x, z, rx, rz, bulge, mat, lift, bone):
    o = blob(name, (0, 0, 0), (rx, bulge, rz), 2, mat, 40, 24)
    nx = Vector((x / HA[0] ** 2, face_y(x, z) / HA[1] ** 2, (z - HC[2]) / HA[2] ** 2)).normalized()
    # half of the full tilt: he keeps looking at the viewer
    nx = (nx + Vector((0, -1, 0)) * 1.4).normalized()
    o.rotation_euler = Vector((0, -1, 0)).rotation_difference(nx).to_euler()
    o.location = Vector((x, face_y(x, z), z)) + nx * lift
    face.append((o, bone)); return o
def tube(name, pts, r, mat, bone, lift=.05):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 6; cu.use_fill_caps = True
    sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
    for p, (x, z) in zip(sp.points, pts): p.co = (x, face_y(x, z) - lift, z, 1)
    o = bpy.data.objects.new(name, cu); scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target='MESH')
    o = bpy.context.object; o.data.materials.clear(); o.data.materials.append(mat); o.data.shade_smooth()
    ends = [blob(name + 'e', (pts[i][0], face_y(*pts[i]) - lift, pts[i][1]), (r, r, r), 2, mat, 16, 10) for i in (0, -1)]
    bpy.ops.object.select_all(action='DESELECT')
    for e in ends + [o]: e.select_set(True)
    bpy.context.view_layer.objects.active = o; bpy.ops.object.join()
    face.append((o, bone)); return o
def arc(cx, cz, w, h, n=17):
    """h > 0: the middle is higher (a closed happy eye); h < 0: a smile"""
    return [(cx + w * t, cz + h * (1 - t * t)) for t in np.linspace(-1, 1, n)]

for s, side in ((1, 'L'), (-1, 'R')):
    disc(f'eye.{side}', s * EX, EZ, .58, .58, .18, EYE, .02, f'eye.{side}')
    disc(f'pupil.{side}', s * EX, EZ - .02, .46, .47, .11, PUPIL, .13, f'pupil.{side}')
    # both glints toward the same light, like the drawing
    disc(f'glint.{side}', s * EX - .15, EZ + .17, .15, .15, .045, GLINT, .255, f'pupil.{side}')
    disc(f'glint2.{side}', s * EX + .16, EZ - .19, .07, .07, .035, GLINT, .245, f'pupil.{side}')
    tube(f'lid.{side}', arc(s * EX, EZ - .12, .42, .30), .07, PUPIL, f'lid.{side}', .07)
tube('smile', arc(0, 3.03, .30, -.17), .06, MOUTH_M, 'smile', .06)
disc('open', 0, 2.94, .27, .22, .09, MOUTH_M, .06, 'open')
disc('tongue', 0, 2.84, .17, .10, .07, TONGUE, .11, 'open')
disc('oh', 0, 2.94, .15, .17, .09, MOUTH_M, .06, 'oh')

# ---------- skeleton ----------
arm = bpy.data.armatures.new('rig')
rig = bpy.data.objects.new('rig', arm); scene.collection.objects.link(rig)
bpy.ops.object.select_all(action='DESELECT'); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.mode_set(mode='EDIT')
def bone(name, a, b, parent=None, deform=True):
    e = arm.edit_bones.new(name); e.head, e.tail = Vector(a), Vector(b); e.use_deform = deform
    if parent: e.parent = arm.edit_bones[parent]
bone('root', (0, 0, 0), (0, .6, 0), deform=False)
bone('hips', (0, 0, .80), (0, 0, 1.3), 'root')
bone('chest', (0, 0, 1.3), (0, 0, 2.2), 'hips')
bone('head', (0, 0, 2.3), (0, 0, 5.0), 'chest', False)
for s, f in SIDE.items():
    bone(f'arm.{s}', J['shoulder'] * f, J['elbow'] * f, 'chest')
    bone(f'fore.{s}', J['elbow'] * f, J['wrist'] * f, f'arm.{s}')
    bone(f'hand.{s}', J['wrist'] * f, (J['palm'] + A * .25) * f, f'fore.{s}')
    bone(f'thigh.{s}', J['hip'] * f, J['knee'] * f, 'hips')
    bone(f'shin.{s}', J['knee'] * f, J['ankle'] * f, f'thigh.{s}')
    bone(f'foot.{s}', J['ankle'] * f, np.array([.51, -.5, .2]) * f, f'shin.{s}')
    ey = face_y(EX, EZ)
    for b in ('eye', 'pupil', 'lid'):
        z = EZ if b != 'lid' else EZ - .05
        p = 'head' if b != 'pupil' else f'eye.{s}'
        bone(f'{b}.{s}', (f[0] * EX, ey, z), (f[0] * EX, ey, z + .4), p, False)
for b in ('smile', 'open', 'oh'):
    bone(b, (0, face_y(0, 2.94), 2.94), (0, face_y(0, 2.94), 3.3), 'head', False)
bpy.ops.object.mode_set(mode='OBJECT')

# skin: every point follows the bones along its limb, blending softly over each joint
def skin(o, bones, along, joints, soft):
    """along: position of each vertex on the limb; joints: where one bone hands over to the next"""
    co = np.array([v.co for v in o.data.vertices])
    t = along(co)
    steps = [np.ones(len(t))] + [np.clip((t - j) / soft + .5, 0, 1) for j in joints] + [np.zeros(len(t))]
    steps = [x * x * (3 - 2 * x) for x in steps]
    for i, b in enumerate(bones):
        g = o.vertex_groups.new(name=b)
        w = steps[i] - steps[i + 1]
        for k in np.nonzero(w > 1e-4)[0]: g.add([int(k)], float(w[k]), 'REPLACE')
    o.parent = rig
    o.modifiers.new('rig', 'ARMATURE').object = rig
skin(body, ['hips', 'chest'], lambda c: c[:, 2], [1.45], .9)
for s, f in SIDE.items():
    at = lambda c: (c - J['shoulder'] * f) @ (A * f)
    skin(arms[s], [f'arm.{s}', f'fore.{s}', f'hand.{s}'], at, [.48, .90], .50)
    skin(legs[s], [f'thigh.{s}', f'shin.{s}', f'foot.{s}'], lambda c: -c[:, 2], [-.62, -.40], .22)
def pin(o, b):
    mw = o.matrix_world.copy()
    o.parent, o.parent_type, o.parent_bone = rig, 'BONE', b
    bpy.context.view_layer.update()
    o.matrix_world = mw
bpy.context.view_layer.update()
pin(head, 'head')
for o, b in face: pin(o, b)

# sticker outline: the same mesh pushed outward, seen only from behind
for o in (body, head, *arms.values(), *legs.values()):
    o.data.materials.append(OUTLINE)
    m = o.modifiers.new('outline', 'SOLIDIFY')
    m.thickness, m.offset, m.use_flip_normals, m.material_offset, m.use_rim = .085, 1, True, 1, False

for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
for b in ('lid.L', 'lid.R', 'open', 'oh'): rig.pose.bones[b].scale = (0, 0, 0)

# ---------- camera, lights, render ----------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); scene.collection.objects.link(cam); scene.camera = cam
cam.data.lens = 90
cam.location = (0, -25, 4.4)
cam.rotation_euler = (Vector((0, 0, 3.0)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
def sun(rot, power, color=(1, 1, 1), angle=.4):
    l = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); scene.collection.objects.link(l)
    l.rotation_euler = [math.radians(r) for r in rot]; l.data.energy = power; l.data.color = color; l.data.angle = angle
    l.data.use_shadow = False  # the outline shell wraps the whole body and would shade all of it
sun((48, 0, -28), 1.9, (1, .97, .93))
sun((65, 0, 50), .7, (.85, .92, 1))
w = bpy.data.worlds.new('w'); scene.world = w; w.use_nodes = True
w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
w.node_tree.nodes['Background'].inputs[1].default_value = .5
scene.render.engine = 'BLENDER_EEVEE'
scene.eevee.taa_render_samples = 32
scene.render.film_transparent = True
scene.view_settings.view_transform = 'Standard'
scene.render.resolution_x = scene.render.resolution_y = 700
scene.render.fps = 24
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('SAVED', OUT)
