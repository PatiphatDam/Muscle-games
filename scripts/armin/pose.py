"""Posing helpers: directions are given as seen on screen, so poses read like a drawing.
(x, y, z): x to the viewer's right (his left side), y away from the viewer, z up."""
import bpy, math
from mathutils import Vector, Quaternion, Matrix

rig = bpy.data.objects['rig']
P = rig.pose.bones
HIDDEN = ('lid.L', 'lid.R', 'open', 'oh')

def update(): bpy.context.view_layer.update()

def rest():
    for b in P:
        b.location, b.rotation_quaternion, b.scale = (0, 0, 0), (1, 0, 0, 0), (1, 1, 1)
    for b in HIDDEN: P[b].scale = (0, 0, 0)
    update()

def aim(name, d, twist=0):
    """Point a bone along d (turning it the shortest way from where its parent leaves it), then twist it about itself."""
    b = P[name]; update()
    d = Vector(d).normalized()
    m = b.matrix.to_quaternion()
    cur = m @ Vector((0, 1, 0))
    q = Quaternion(d, math.radians(twist)) @ cur.rotation_difference(d) @ m
    b.matrix = Matrix.LocRotScale(b.matrix.to_translation(), q, b.matrix.to_scale()); update()

def turn(name, x=0, y=0, z=0):
    """Rotate a bone about the screen axes (degrees): x nods, y tilts sideways, z looks left/right."""
    b = P[name]; update()
    q = Quaternion((0, 0, 1), math.radians(z)) @ Quaternion((0, 1, 0), math.radians(y)) @ Quaternion((1, 0, 0), math.radians(x))
    b.matrix = Matrix.LocRotScale(b.matrix.to_translation(), q @ b.matrix.to_quaternion(), b.matrix.to_scale()); update()

def arms_down():
    for s, k in (('L', 1), ('R', -1)): arm(s, (.8 * k, -.15, -1), (.5 * k, -.4, -1))

def arm(side, upper, fore, hand=None, twist=0):
    aim(f'arm.{side}', upper); aim(f'fore.{side}', fore); aim(f'hand.{side}', hand or fore, twist)

def mouth(kind):
    for m in ('smile', 'open', 'oh'): P[m].scale = (1, 1, 1) if m == kind else (0, 0, 0)

def eyes(kind='open'):
    o = kind == 'open'
    for s in 'LR':
        P[f'eye.{s}'].scale = (1, 1, 1) if o else (0, 0, 0)
        P[f'lid.{s}'].scale = (0, 0, 0) if o else (1, 1, 1)
