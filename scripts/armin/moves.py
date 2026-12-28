"""The cat-bot Armin's moves for the games: renders each one as numbered frames (sheets.py packs them for the site).
   blender -b catbot.blend --python-exit-code 1 -P moves.py -- <out dir> <move|stills> [size] [fps] [every nth frame]
Every move starts and ends in the same standing pose as the 'happy' still, so the game can switch between them unseen."""
import bpy, sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clips import *

def tail(a, lift=0): turn('tail', y=-lift, z=a)
def reach(s, k): P[f'arm.{s}'].scale.y = k; update()      # toy stretch: his arms are short and his head is big
def stand(): rest(); arms_down(); mouth('open'); eyes('open'); palm('L', 0); palm('R', 0)
PADS = {'L': [], 'R': []}
def palm(s, k):
    """pink paw pads on a raised palm, growing in as the paw comes up"""
    for o, sc in PADS[s]: o.scale = sc * min(max(k, .001), 1)
def limb(s, u1, f1, k, long=.22):
    """arm s blended from hanging down (k=0) to upper u1 / fore f1 (k=1)"""
    u, f = DOWN(1 if s == 'L' else -1); arm(s, mix(u, u1, k), mix(f, f1, k)); reach(s, 1 + long * min(max(k, 0), 1))
def happy(t, a, b): eyes('closed') if a < t < b else None
def hold(t, a, b, c, d): return track(t, (a, 0), (b, 1.1), (b + .14, 1), (c, 1), (d, 0))

RAISED = ((-1, -.45, .20), (-.30, -.30, 1))
def hello(t):    # dips, throws a paw up and waves with the whole body
    k = hold(t, .15, .45, 2.05, 2.4); w = wave(t, .44) * track(t, (.5, 0), (.65, 1), (1.85, 1), (2.05, 0))
    limb('R', RAISED[0], (-.30 - .42 * w, -.30, 1), k, .95); palm('R', k * 1.6 - .6)
    limb('L', (1, -.3, -.3), (.8, -.5, -.3), .45 * k - .10 * w)
    turn('head', y=-7 * k - 2.5 * wave(t, .44, .1) * (k > .9)); tail(16 * wave(t, .65) * k, 10 * k)
    happy(t, .85, 1.75)
    if not .85 < t < 1.75: blink(t, .2, 2.4)
    q = track(t, (0, 1), (.15, .92), (.38, 1.06), (.52, .98), (.65, 1), (2.05, 1), (2.35, .96), (2.5, 1.015), (2.6, 1))
    body(tilt=4 * k - 1.6 * w, squash=q, up=.12 * track(t, (.15, 0), (.35, 1), (.52, 0)))

def fidget(t):   # waddles from foot to foot twice, the head, mittens and tail trail behind
    p = 1.2; e = track(t, (0, 0), (.3, 1), (2.1, 1), (2.4, 0))
    for s, k, lag in (('L', 1, .10), ('R', -1, .16)):
        limb(s, (k, -.4, .1), (.9 * k, -.4, .6), e * (.35 + .35 * wave(t, p / 2, lag) + .15 * k * wave(t, p, lag)))
        aim(f'thigh.{s}', (.05 * k, -.75 * e * max(0, -k * wave(t, p)), -1))
    turn('head', y=-6 * e * wave(t, p, .14), z=6 * e * wave(t, p * 2, .1)); turn('chest', y=-4 * e * wave(t, p, .06)); tail(20 * e * wave(t, p / 2, .1))
    blink(t, .55, 1.75); b = abs(wave(t, p)) * e
    body(tilt=5 * e * wave(t, p), squash=1 - .035 * e + .065 * b, up=.09 * b, sway=.09 * e * wave(t, p), twist=5 * e * wave(t, p, .05))

def flex(t):     # shows off his muscles: both arms up, two proud squeezes
    k = hold(t, .2, .55, 2.0, 2.35); q = max(0, math.sin((t - .75) / .55 * math.pi)) if .75 < t < 1.85 else 0
    for s, f in (('L', 1), ('R', -1)): limb(s, (f, -.50, .04), ((.30 - .26 * q) * f, -.55, 1), k, .62)
    turn('head', x=-4 * k, y=5 * k * track(t, (.6, 0), (.9, 1), (1.3, 1), (1.6, -1), (2.0, -1), (2.2, 0))); turn('chest', x=-5 * k); tail(8 * wave(t, .8) * k, 16 * k)
    happy(t, .7, 1.95)
    body(squash=track(t, (0, 1), (.22, .93), (.5, 1.06), (.68, 1), (2.0, 1), (2.3, .97), (2.45, 1.01), (2.6, 1)) + .03 * q, tilt=2 * wave(t, 1.1) * k)

def point(t):    # leans to his speech bubble (on the viewer's right) and points at it twice
    k = hold(t, .12, .42, 1.85, 2.2); w = max(0, wave(t, .5, .05)) * (.55 < t < 1.6)
    limb('L', (1, -.55, .10 + .08 * w), (1, -.35, .20 + .25 * w), k); reach('L', 1 + (.30 + .22 * w) * min(max(k, 0), 1.05))
    limb('R', (-1, -.2, -.35), (-.7, -.5, -.7), .5 * k)
    turn('head', y=-3 * k, z=16 * k); tail(14 * wave(t, .5) * k, 10 * k)
    blink(t, .3, 2.05)
    body(tilt=4 * k + 2 * w, twist=9 * k, squash=track(t, (0, 1), (.12, .95), (.35, 1.04), (.5, 1), (1.9, 1), (2.15, .98), (2.4, 1)), sway=.05 * w)

def hop(t):      # crouch, jump with arms and feet flung out, squashy landing, a happy second bounce
    h = track(t, (.30, 0), (.40, .35), (.62, 1), (.86, .30), (.94, 0)); h2 = track(t, (1.12, 0), (1.28, 1), (1.46, 0))
    a = track(t, (.22, 0), (.48, 1.1), (1.45, 1), (1.8, 0)); c = track(t, (0, 0), (.24, 1), (.36, 0)); H = max(h, .5 * h2)
    for s, k, d in (('L', 1, 0), ('R', -1, .1)):
        g = a - d * a * .5; limb(s, (k, -.45, .22), (.45 * k, -.3, 1), g, .95); palm(s, g * 1.6 - .6)
        aim(f'thigh.{s}', (.65 * k * H, -.55 * H, -1)); aim(f'foot.{s}', (.35 * k * H, -1, -.35 + .5 * H))
    turn('head', x=6 * c - 4 * h, y=5 * h - 5 * h2); tail(20 * wave(t, .4) * a, 14 * a); happy(t, .42, 1.6)
    body(squash=track(t, (0, 1), (.24, .86), (.42, 1.11), (.62, 1.02), (.86, 1.07), (.98, .87), (1.16, 1.06), (1.28, 1), (1.44, 1.03), (1.55, .93), (1.72, 1.02), (1.85, 1)), up=.75 * h + .30 * h2, tilt=3 * h2)

def make_pads(s):
    k = 1 if s == 'L' else -1; stand(); limb(s, (k * 1, *RAISED[0][1:]), (k * .30, *RAISED[1][1:]), 1, .95)
    b = P[f'hand.{s}']; c = rig.matrix_world @ (b.head + (b.tail - b.head) * .55); u = (b.tail - b.head); u.y = 0; u.normalize(); q = Vector((u.z, 0, -u.x)); mat = bpy.data.materials['pnk']
    for dx, dz, w, h in ((0, -.07, .17, .13), (-.19, .11, .07, .085), (0, .19, .075, .09), (.19, .11, .07, .085)):
        p = c + q * dx + u * dz; hit = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), Vector((p.x, -9, p.z)), Vector((0, 1, 0)))[1]
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, location=hit); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat); o.scale = (w, .04, h); update()
        mw = o.matrix_world.copy(); o.parent, o.parent_type, o.parent_bone = rig, 'BONE', b.name; update(); o.matrix_world = mw; update(); PADS[s].append((o, o.scale.copy()))

def still(n):
    if n == 'wow':
        for s in 'LR': P[f'eye.{s}'].scale = (1.3, 1, 1.12)
    if n == 'sad':
        turn('head', x=7); tail(0, -14)
        for s, k in (('L', 1), ('R', -1)): P[f'eye.{s}'].scale.y = .62; turn(f'eye.{s}', y=24 * k)

CLIPS = {'hello': (hello, 2.6), 'fidget': (fidget, 2.4), 'flex': (flex, 2.6), 'point': (point, 2.4), 'hop': (hop, 1.9)}

out, name, *more = sys.argv[sys.argv.index('--') + 1:]
size, fps, nth = (list(map(int, more)) + [480, 24, 1][len(more):])
sc = bpy.context.scene; sc.render.resolution_x = sc.render.resolution_y = size; sc.cycles.samples = 24; sc.render.use_persistent_data = True
# the window on the figure: room for the jump and the raised paws (sheets.py keeps the same square for every frame)
sc.camera.data.lens = 88; sc.camera.location = (.12, -25, 4.7); sc.camera.rotation_euler = (Vector((.12, 0, 3.52)) - sc.camera.location).to_track_quat('-Z', 'Y').to_euler()
try:
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'OPTIX'; pr.get_devices()
    for d in pr.devices: d.use = d.type == 'OPTIX'
    sc.cycles.device = 'GPU'
except Exception as e: print('CPU', e)
os.makedirs(out, exist_ok=True); make_pads('L'); make_pads('R')
def save(n): update(); sc.render.filepath = os.path.join(out, n + '.png'); bpy.ops.render.render(write_still=True)
if name == 'stills':
    for n in ('happy', 'wow', 'sad'): stand(); still(n); save('still-' + n)
else:
    fn, length = CLIPS[name]
    for i in range(0, round(length * fps), nth): stand(); fn(i / fps); save(f'{name}-{i:03d}')
