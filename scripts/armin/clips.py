"""Armin's moves. Each clip is a function of time (seconds) that sets the whole pose.
   blender -b armin.blend --python-exit-code 1 -P clips.py -- <out dir> <clip> [size] [fps]
Motion rules (toy-style acting): a small wind-up, the move, an overshoot, then settle; the head and arms trail the body by a few
frames; left and right never move as exact mirrors; squash keeps the volume."""
import bpy, sys, os, math
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pose import *

def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def track(t, *keys):
    """Smooth value through (time, value) keys."""
    if t <= keys[0][0]: return keys[0][1]
    for (a, u), (b, v) in zip(keys, keys[1:]):
        if t <= b: return u + (v - u) * ease((t - a) / (b - a))
    return keys[-1][1]
def spring(t, t0, freq=3.2, damp=5):
    """A wobble that starts at t0 and dies out."""
    t -= t0
    return math.sin(2 * math.pi * freq * t) * math.exp(-damp * t) if t > 0 else 0
def wave(t, period, lag=0): return math.sin(2 * math.pi * (t - lag) / period)
def mix(a, b, k): return tuple(x + (y - x) * k for x, y in zip(a, b))

DOWN = lambda k: ((.8 * k, -.15, -1), (.5 * k, -.4, -1))
def blink(t, *at):
    for a in at:
        d = abs(t - a)
        if d < .10:
            for s in 'LR': P[f'eye.{s}'].scale.y = max(.08, d / .10)
def body(tilt=0, squash=1, up=0, sway=0, twist=0):
    """Last step of a pose: the whole toy leans, squashes (1.1 = taller and thinner), hops and turns around its feet."""
    turn('root', y=tilt, z=twist)
    w = squash ** -.5
    P['root'].scale = (w, w, squash)
    P['root'].location = (sway, 0, up)
    update()

def fidget(t):   # 2.4 s loop: waddles from foot to foot, the head and mittens trail behind
    p = 2.4 / 2
    for s, k, lag in (('L', 1, .10), ('R', -1, .16)):
        lift = .5 + .5 * wave(t, p / 2, lag)
        out = .30 * k * wave(t, p, lag)
        u, f = DOWN(k)
        arm(s, (u[0] + .55 * k * lift + out, u[1], u[2] + .55 * lift), (f[0] + .9 * k * lift + out, f[1], f[2] + .75 * lift))
        step = max(0, -k * wave(t, p, 0))
        aim(f'thigh.{s}', (.05 * k, -.75 * step, -1))
    turn('head', y=-7 * wave(t, p, .14), z=5 * wave(t, p * 2, .1), x=2 * wave(t, p / 2, .1))
    turn('chest', y=-4 * wave(t, p, .06))
    blink(t, .55, 1.95)
    b = abs(wave(t, p))
    body(tilt=6 * wave(t, p), squash=.955 + .075 * b, up=.10 * b, sway=.10 * wave(t, p), twist=5 * wave(t, p, .05))

def hello(t):    # 2.6 s: dips, throws one arm up and waves with the whole body
    k = track(t, (.15, 0), (.45, 1.12), (.6, 1), (2.0, 1), (2.35, 0))
    w = wave(t, .42) * track(t, (.45, 0), (.6, 1), (1.8, 1), (2.0, 0))
    u, f = DOWN(1)
    arm('L', mix(u, (1, -.4, .35 + .12 * w), k), mix(f, (.75 + .75 * w, -.35, 1), k))
    u, f = DOWN(-1)
    j = k * .5 + .12 * w
    arm('R', (u[0] - .5 * j, u[1], u[2] + .4 * j), (f[0] - .7 * j, f[1], f[2] + .5 * j))
    turn('head', y=9 * track(t, (.22, 0), (.55, 1), (2.05, 1), (2.45, 0)) + 2.5 * wave(t, .42, .1) * (k > .9))
    if .45 < t < 2.0: mouth('open')
    if .9 < t < 1.6: eyes('closed')
    else: blink(t, .2, 2.3)
    q = track(t, (0, 1), (.15, .90), (.38, 1.08), (.52, .97), (.65, 1), (2.0, 1), (2.3, .95), (2.45, 1.02), (2.6, 1))
    body(tilt=-5 * k + 1.8 * w, squash=q + .012 * w, up=.16 * track(t, (.15, 0), (.35, 1), (.52, 0)))

def hop(t):      # 1.7 s: crouch, jump with arms and feet flung out, squashy landing, wobble
    h = track(t, (.30, 0), (.40, .35), (.62, 1), (.86, .30), (.94, 0))
    a = track(t, (.22, 0), (.48, 1.1), (.8, 1), (1.05, -.12), (1.25, 0))
    c = track(t, (0, 0), (.24, 1), (.36, 0))
    for s, k, d in (('L', 1, 0), ('R', -1, .12)):
        u, f = DOWN(k)
        g = max(a - d * a * .6, -.2)
        arm(s, mix(mix(u, (.7 * k, .5, -1), c), (k, -.4, .75), g), mix(f, (.9 * k, -.35, 1), g))
        aim(f'thigh.{s}', (.75 * k * h, -.55 * h, -1)); aim(f'foot.{s}', (.35 * k * h, -1, -.35 + .5 * h))
    turn('head', x=8 * c - 5 * h + 6 * spring(t, .94, 2.6), y=4 * h)
    if .36 < t < 1.25: mouth('open')
    if .45 < t < 1.05: eyes('closed')
    body(squash=track(t, (0, 1), (.24, .84), (.42, 1.13), (.62, 1.02), (.86, 1.08)) if t < .86 else 1 - .22 * spring(t, .86, 2.4, 4.5) + .08 * max(0, 1 - (t - .86) / .06),
         up=1.15 * h, tilt=3 * spring(t, 1.0, 2.2, 5))

CLIPS = {'fidget': (fidget, 2.4), 'hello': (hello, 2.6), 'hop': (hop, 1.7)}

if __name__ == '__main__':
    out, name, *more = sys.argv[sys.argv.index('--') + 1:]
    size, fps = (int(more[0]) if more else 360), (int(more[1]) if len(more) > 1 else 24)
    fn, length = CLIPS[name]
    sc = bpy.context.scene
    sc.render.resolution_x = sc.render.resolution_y = size
    sc.eevee.taa_render_samples = 16
    os.makedirs(out, exist_ok=True)
    for i in range(round(length * fps)):
        rest(); mouth('smile'); fn(i / fps); update()
        sc.render.filepath = os.path.join(out, f'{name}-{i:03d}.png')
        bpy.ops.render.render(write_still=True)
