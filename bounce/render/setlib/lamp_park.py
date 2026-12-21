"""lamp_park: the park playground at night under four tall streetlights (saved set; metadata in lamp_park.json).

Built for "lights out" (the Lamp Man). Four streetlights stand behind the stage at x -24, 20, -10 and 6 (y -6.5); they go
out in that order. A beat chooses how many are still lit with a look override: "look": {"lamps": 2} (default 4).
With "lamps": 0 the park drops to moonlight only (faces stay readable, everything bluer and darker).
The slide is on screen-left at (-15, -10), a low fence and the park gate (two brick posts) at the far right (x 24).
Swings come from a beat prop ({"prop": "swing_set", "pos": [x, y], "yaw": 0}) so "sit on swing1" works.
"""
import math

import proplib
import sets_school as K
from sets import Batch, mat, emit_mat

LAMPS = (-24.0, 20.0, -10.0, 6.0)   # the order they go out (the last one stands over the kids by the gate path)
LAMP_Y = -6.5


def _lib(name, x, y, yaw=0.0, scale=1.0):
    r = proplib.build(name)
    r.location = (x, y, 0.0)
    r.rotation_euler = (0, 0, math.radians(yaw))
    r.scale = (scale, scale, scale)
    return r


def build(rng, lk):
    import bpy
    n = int(lk.get("lamps", 4))
    lit = set(LAMPS[len(LAMPS) - n:]) if n > 0 else set()
    orig = K.place                                     # the park without its own lanterns: only our 4 streetlights
    K.place = lambda key, *a, **k: None if key in ("lamp", "picnic", "park_bench", "bin") else orig(key, *a, **k)
    try:
        K.park(rng, lk)
    finally:
        K.place = orig
    _lib("sandbox", 0.0, -12.0, 0, 1.1)
    _lib("slide", -15.0, -10.0, 20)
    _lib("jungle_gym", 26.0, -12.0, -15, 1.1)
    B = Batch("lp_fence")
    wood = mat("lp_fence", "#8a6a4a", 0.85)
    for k in range(-14, 10):
        B.box((k * 2.4, -20.0, 1.0), (0.35, 0.35, 2.0), wood)
    B.box((-6.0, -20.0, 1.5), (58.0, 0.25, 0.3), wood)
    B.box((-6.0, -20.0, 0.7), (58.0, 0.25, 0.3), wood)
    brick = mat("lp_brick", "#8a4b3a", 0.9)
    cap = mat("lp_cap", "#9ca3af", 0.8)
    for x in (22.5, 29.5):                              # the park gate: two brick posts and an iron arch
        B.box((x, -8.0, 2.2), (1.4, 1.4, 4.4), brick)
        B.box((x, -8.0, 4.55), (1.7, 1.7, 0.3), cap)
    iron = mat("lp_iron", "#1f2430", 0.5)
    B.box((26.0, -8.0, 5.6), (7.4, 0.25, 0.25), iron)
    for k in range(6):
        B.box((23.6 + k * 0.95, -8.0, 2.4), (0.12, 0.12, 4.2), iron)
    pole = mat("lp_pole", "#2b3140", 0.45)
    on = emit_mat("lp_bulb_on", "#ffe7a8", 9.0)
    off = mat("lp_bulb_off", "#3a3f4a", 0.3)
    for x in LAMPS:                                     # tall streetlights: pole, arm reaching toward the stage, head
        B.box((x, LAMP_Y, 5.5), (0.45, 0.45, 11.0), pole)
        B.box((x, LAMP_Y - 0.1, 0.3), (1.0, 1.0, 0.6), pole)
        B.box((x, LAMP_Y + 1.1, 11.0), (0.3, 2.6, 0.3), pole)
        B.box((x, LAMP_Y + 2.4, 10.75), (1.6, 1.6, 0.5), pole)
        B.box((x, LAMP_Y + 2.4, 10.4), (1.2, 1.2, 0.3), on if x in lit else off)
    B.build()
    night = lk.get("name") == "night" or lk.get("night")
    for x in LAMPS:
        if x not in lit:
            continue
        L = bpy.data.lights.new("lp_lamp", "SPOT")
        L.energy = 9000.0
        L.color = (1.0, 0.86, 0.6)
        L.spot_size = math.radians(110)
        L.spot_blend = 0.6
        L.shadow_soft_size = 0.8
        ob = bpy.data.objects.new("lp_lamp", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, LAMP_Y + 2.4, 10.0)
        ob.rotation_euler = (math.radians(-12), 0, 0)    # pointing down, a little toward the stage
    if night:
        k = 1.0 if n > 0 else 0.6                       # moonlight front fill (faces), dimmer once every lamp is out
        for (x, y, z, e) in ((-7.0, 12.0, 7.0, 1100.0), (7.0, 12.0, 7.0, 1100.0), (0.0, 4.0, 9.0, 500.0)):
            L = bpy.data.lights.new("lp_fill", "POINT")
            L.energy = e * k
            L.color = (0.7, 0.78, 1.0)
            L.shadow_soft_size = 6.0
            L.use_shadow = False
            ob = bpy.data.objects.new("lp_fill", L)
            bpy.context.scene.collection.objects.link(ob)
            ob.location = (x, y, z)
