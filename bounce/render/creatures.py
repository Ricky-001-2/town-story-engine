"""Bug creatures for the cooties story (2026-11-19): chunky Roblox-style bugs built from bevelled parts.

Styles (all face +y at yaw 0, base at z = 0, kid-sized so `scale` sets the size the same way turkeys do):
  beetle      a kid turned into a beetle: green shell, big cartoon eyes      ("beetle:#ef4444" adds a cap in that colour)
  ladybug     red shell with black dots                                       ("ladybug:sash" adds the mayor's sash)
  firefly     dark body, glowing yellow tail, flapping wings (fly it with "z")
  cootie      the small cootie bug that spreads it (green, big eyes); scale 0.3-0.5 for swarms
  queen       the Cootie Queen: crowned, angry face, purple-spotted, big wings; use scale 3.5-4.5
  dog         a friendly brown dog with floppy ears and a red collar (scale 0.8); "dog:talk" = mouth wide open
              (swap it in with show/hide on the word it says), "dog:#f5f5f4" = coat in that colour
  gatekeeper  the maze's stone giant ("gatekeeper[:reach|:wide][:red]"); use scale 3.5-4.5
  lampman     the Lamp Man: tall, thin, long coat, a broken streetlight for a head, glowing white eyes
              ("lampman[:reach]"); about 13 studs tall at scale 1
  snowman     three snowballs, coal eyes and smile, carrot nose, stick arms, black top hat, red scarf; about
              6.4 studs tall at scale 1. "snowman:evil" = glowing red eyes, a wide jagged grin, arms reaching
              forward ("snowman:evil:noarms" etc. not needed); "snowman:#2563eb" = scarf in that colour
  gloop       Mr. Sour (2026-12-25): an ORIGINAL grumpy green blob, googly eyes, angry brows and frown, Santa hat,
              about 7 studs tall at scale 1. Options joined by ":": "smile" (grin, arms up), "nohat", "#hex" body
              colour, "hold" (purple shake in hand), "fat"
  midnight    the Midnight Man (2026-12-27, original): the Lamp Man's tall thin body in a black coat with a cracked
              old clock for a face, glowing red eyes, hands at twelve. "midnight:grin" = a glowing jagged red grin,
              "midnight:reach" = arms forward. About 13 studs tall at scale 1
  puddle      a melted snowman: flat slushy puddle with the coal, carrot, scarf and hat lying in it

Wing pivots are empties named "bugwing_L/R"; sets.prop() keyframes their flap along the prop's path.
Used through the turkey/creature system: plan beat "turkeys": [{"id": "q", "style": "queen", "scale": 4, ...}].
"""
import math

import proplib

STYLES = ("beetle", "ladybug", "firefly", "cootie", "queen", "dog", "gatekeeper", "lampman", "snowman", "puddle", "gloop", "midnight")


def _eyes(k, x0, y, z, r=0.32, angry=False):
    for sx in (-1, 1):
        k.sphere(r, (sx * x0, y, z), "#ffffff", scale=(1, 0.55, 1.15), rough=0.3)
        k.sphere(r * 0.48, (sx * x0 * 0.92, y + r * 0.42, z - r * 0.15), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(r * 0.14, (sx * x0 * 0.86, y + r * 0.62, z), "#ffffff", rough=0.2)           # catch-light
        if angry:
            k.box((r * 2.2, 0.18, 0.2), (sx * x0, y + 0.05, z + r * 1.25), "#111111", rot=(0, sx * 22, 0), bevel=0.05)


def _legs(k, color, n=3, half_w=1.1, ys=(0.9, 0.0, -0.9), z=0.75, thick=0.22, reach=0.9):
    for sx in (-1, 1):
        for y in ys[:n]:
            k.box((reach, thick, thick), (sx * (half_w + reach / 2 - 0.1), y, z), color, rot=(0, sx * -20, 0), bevel=0.06)
            k.box((thick, thick, z + 0.1), (sx * (half_w + reach - 0.15), y, (z + 0.1) / 2), color, bevel=0.06)


def _antennae(k, x0, y, z, color, tip, length=1.1):
    for sx in (-1, 1):
        k.box((0.1, 0.1, length), (sx * x0, y + 0.25, z + length / 2), color, rot=(-25, sx * 20, 0), bevel=0.03)
        k.sphere(0.16, (sx * (x0 + 0.2), y + 0.55, z + length * 0.95), tip)


def _wings(k, x0, y, z, L, W, color="#dff6ff", emit=0.35, tilt=20):
    """Two wing pivots (bugwing_L / bugwing_R) at the back; each holds a translucent-looking pane + a vein."""
    import bpy
    for sx, nm in ((-1, "L"), (1, "R")):
        piv = bpy.data.objects.new("bugwing_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * x0, y, z)
        piv["side"] = sx
        w = k.sphere(1.0, (0, 0, 0), color, scale=(L / 2, W / 2, 0.05), emit=emit, rough=0.2)   # oval wing
        v = k.box((L * 0.85, 0.08, 0.07), (0, 0, 0), "#7dd3fc", bevel=0.02)                     # vein
        for o in (w, v):
            o.parent = piv
            o.location = (sx * L / 2, -W * 0.3, 0.0 if o is w else 0.05)
            o.rotation_euler = (0, 0, math.radians(sx * -tilt))


def beetle(k, cap=None, shell="#2fa84f", dots=None):
    dark = "#14532d" if not dots else "#111111"
    k.box((2.3, 3.0, 0.6), (0, -0.1, 0.75), "#1f2937", bevel=0.2)                          # belly
    k.sphere(1.45, (0, -0.25, 1.35), shell, scale=(0.95, 1.2, 0.62), rough=0.25)           # shell
    k.box((0.09, 3.2, 0.12), (0, -0.25, 2.25), dark, rot=(0, 0, 0), bevel=0.02)             # wing-case split
    if dots:
        for (x, y) in ((-0.7, 0.4), (0.7, 0.4), (-0.85, -0.7), (0.85, -0.7), (-0.4, -1.5), (0.4, -1.5), (0, 0.9)):
            k.sphere(0.28, (x, y - 0.25, 2.0 - 0.15 * abs(x)), "#111111", scale=(1, 1, 0.45), rough=0.3)
    k.box((1.5, 1.2, 1.15), (0, 1.7, 1.3), "#1f2937", bevel=0.3)                            # head
    _eyes(k, 0.42, 2.25, 1.55, r=0.3)
    k.box((0.5, 0.1, 0.12), (0, 2.32, 0.95), "#111111", bevel=0.03)                         # mouth
    _antennae(k, 0.35, 1.9, 1.85, "#111111", "#111111")
    _legs(k, "#111111", half_w=1.0, ys=(0.8, -0.1, -1.0), z=0.7)
    if cap:                                                                                 # the kid's cap
        k.box((1.3, 1.2, 0.45), (0, 1.65, 2.05), cap, bevel=0.15)
        k.box((1.2, 0.8, 0.12), (0, 2.4, 1.86), cap, bevel=0.04)


def ladybug(k, sash=False):
    beetle(k, shell="#e11d2e", dots=True)
    if sash:
        k.box((0.35, 0.12, 2.6), (0, 0.5, 1.75), "#facc15", rot=(55, 0, 90), bevel=0.04)


def firefly(k):
    k.box((1.3, 1.4, 1.1), (0, 0.4, 1.5), "#3f2a1d", bevel=0.3)                             # thorax
    k.box((1.15, 1.8, 1.0), (0, -1.1, 1.35), "#fde047", emit=3.0, bevel=0.35)               # glowing tail
    k.box((1.1, 1.0, 1.0), (0, 1.5, 1.6), "#1f2937", bevel=0.3)                             # head
    k.box((1.25, 0.5, 0.25), (0, 1.3, 2.15), "#ef4444", bevel=0.08)                         # red head shield
    _eyes(k, 0.32, 2.0, 1.65, r=0.26)
    _antennae(k, 0.25, 1.6, 2.0, "#111111", "#111111", length=1.0)
    _legs(k, "#111111", half_w=0.6, ys=(0.7, 0.2, -0.3), z=0.85, thick=0.16, reach=0.6)
    _wings(k, 0.35, 0.2, 2.1, 2.3, 1.3)


def cootie(k):
    k.sphere(1.0, (0, -0.1, 1.15), "#5fd13f", scale=(1.0, 1.2, 0.85), rough=0.4)            # round body
    for (x, y, z) in ((-0.55, -0.6, 1.7), (0.6, -0.2, 1.8), (0.0, -1.1, 1.3), (0.7, -0.9, 1.1)):
        k.sphere(0.22, (x, y, z), "#3c9a2a", scale=(1, 1, 0.5), rough=0.4)
    k.sphere(0.75, (0, 1.05, 1.4), "#7ee05a", rough=0.4)                                     # head
    _eyes(k, 0.3, 1.62, 1.55, r=0.3)
    k.box((0.45, 0.1, 0.1), (0, 1.78, 1.05), "#14532d", bevel=0.03)
    _antennae(k, 0.3, 1.05, 2.0, "#14532d", "#a3e635", length=0.9)
    _legs(k, "#14532d", half_w=0.85, ys=(0.6, -0.1, -0.8), z=0.6, thick=0.17, reach=0.7)


def queen(k):
    body, spot, dark = "#4fbf35", "#7c3aed", "#14532d"
    k.sphere(1.3, (0, -1.4, 1.5), body, scale=(1.0, 1.35, 0.8), rough=0.35)                 # abdomen
    k.box((2.1, 1.6, 1.6), (0, 0.4, 1.7), body, bevel=0.4)                                   # thorax
    for (x, y, z) in ((-0.7, -1.2, 2.3), (0.75, -1.8, 2.1), (0.1, -2.5, 1.8), (-0.9, -2.2, 1.3), (0.9, -0.7, 2.2)):
        k.sphere(0.3, (x, y, z), spot, scale=(1, 1, 0.5), rough=0.3)
    k.box((2.0, 1.7, 1.7), (0, 1.75, 2.35), "#5fd13f", bevel=0.45)                           # big head
    _eyes(k, 0.48, 2.6, 2.55, r=0.38, angry=True)
    k.box((1.0, 0.12, 0.2), (0, 2.66, 1.85), "#111111", bevel=0.04)                          # frown
    for sx in (-1, 1):                                                                       # mandibles
        k.box((0.25, 0.8, 0.25), (sx * 0.45, 2.75, 1.55), dark, rot=(0, 0, sx * 25), bevel=0.08)
    gold = "#facc15"
    k.box((1.5, 1.2, 0.3), (0, 1.75, 3.35), gold, bevel=0.08)                                # crown band
    for i, x in enumerate((-0.55, 0.0, 0.55)):
        k.cyl(0.22, 0.6, (x, 1.75 + (0.35 if i == 1 else 0.0), 3.75), gold, r2=0.02, sides=4, bevel=0.0)
        k.sphere(0.1, (x, 2.3, 3.4), ("#ef4444", "#3b82f6", "#ef4444")[i])
    _antennae(k, 0.55, 1.75, 3.3, dark, "#a3e635", length=1.3)
    _legs(k, dark, half_w=1.0, ys=(0.9, 0.0, -0.9), z=1.0, thick=0.3, reach=1.2)
    _wings(k, 0.6, -0.2, 2.6, 3.2, 1.8, color="#e9d5ff", emit=0.4, tilt=25)


def dog(k, coat="#c58a50", talk=False):
    k.box((1.3, 2.6, 1.2), (0, 0, 1.55), coat, bevel=0.3)                                  # body
    k.box((1.15, 1.1, 1.05), (0, 1.55, 2.35), coat, bevel=0.3)                             # head
    if talk:                                       # mouth wide open, as if saying a word: the snout splits
        k.box((0.7, 0.7, 0.32), (0, 2.25, 2.27), "#e8c79c", bevel=0.12)                    # upper snout
        k.box((0.62, 0.62, 0.2), (0, 2.18, 1.72), "#e8c79c", rot=(18, 0, 0), bevel=0.08)   # dropped jaw
        k.box((0.5, 0.1, 0.36), (0, 2.5, 1.95), "#3b0a0a", bevel=0.04)                     # open mouth
        k.box((0.3, 0.2, 0.12), (0, 2.42, 1.84), "#f472b6", bevel=0.05)                    # tongue inside
        k.box((0.12, 0.3, 0.05), (0, 1.35, 2.92), "#3b2412", rot=(0, 0, 0), bevel=0.02)    # raised brows
    else:
        k.box((0.7, 0.7, 0.5), (0, 2.25, 2.15), "#e8c79c", bevel=0.18)                     # snout
        k.box((0.4, 0.04, 0.12), (0, 2.6, 1.98), "#7f1d1d", bevel=0.03)                    # mouth
        k.box((0.3, 0.15, 0.32), (0, 2.5, 1.8), "#f472b6", bevel=0.08)                     # tongue
    k.sphere(0.16, (0, 2.62, 2.3), "#111111", rough=0.3)                                   # nose
    for sx in (-1, 1):
        k.sphere(0.13, (sx * 0.3, 2.1, 2.6), "#111111", rough=0.2)                         # eyes
        k.sphere(0.04, (sx * 0.27, 2.21, 2.65), "#ffffff", rough=0.2)
        k.box((0.3, 0.45, 0.7), (sx * 0.62, 1.4, 2.5), "#7c4a24", rot=(0, sx * -15, 0), bevel=0.1)   # floppy ears
        for y in (0.9, -0.9):
            k.box((0.38, 0.38, 1.0), (sx * 0.4, y, 0.5), coat, bevel=0.1)                  # legs
            k.box((0.42, 0.5, 0.18), (sx * 0.4, y + 0.08, 0.09), "#e8c79c", bevel=0.06)    # paws
    k.box((0.22, 0.9, 0.22), (0, -1.6, 2.2), coat, rot=(-40, 0, 0), bevel=0.08)            # tail
    k.box((1.2, 0.2, 0.25), (0, 1.0, 2.0), "#ef4444", bevel=0.06)                          # collar


def gatekeeper(k, pose="down", red=False):
    """The maze's Gatekeeper (2026-11-20): a hunched stone giant, mossy, heavy brow, glowing eyes (cyan, or red when
    it hunts), a big nose (it sniffs) and arms so long the fists hang by its ankles. Kid-sized like the other
    creatures: about 7.3 tall at scale 1, so scale 3.5-4.5 makes it 26-33 studs (the maze walls are 36).
    pose: "down" (arms hanging), "reach" (both arms straight forward, hands open), "wide" (arms out to the sides,
    wall to wall). Build variants and swap them with show/hide to change pose or eye colour."""
    import bpy
    st, st2, moss = "#a2a6aa", "#b3b6b8", "#4f9a3f"
    eye = "#ff2a2a" if red else "#5ef2ff"
    dark = eye                                                         # cracks glow with the eyes (reads at night)
    for sx in (-1, 1):                                                                    # legs + feet
        k.box((1.2, 1.3, 2.4), (sx * 0.8, -0.1, 1.3), st, rough=0.9, bevel=0.12)
        k.box((1.5, 1.9, 0.6), (sx * 0.8, 0.15, 0.3), st2, rough=0.9, bevel=0.12)
        k.box((0.7, 0.12, 0.07), (sx * 0.8, 0.56, 1.6), dark, emit=2.5, rough=0.9, bevel=0.0)       # knee crack
    k.box((2.9, 1.5, 0.9), (0, -0.1, 2.9), st2, rough=0.9, bevel=0.15)                   # hips
    k.box((3.8, 2.1, 2.9), (0, 0.1, 4.7), st, rot=(10, 0, 0), rough=0.9, bevel=0.2)       # hunched torso
    k.box((1.6, 0.12, 0.08), (0.6, 1.2, 4.2), dark, rot=(10, 0, 20), emit=2.5, rough=0.9, bevel=0.0)    # cracks
    k.box((0.08, 0.12, 1.0), (-0.9, 1.2, 5.2), dark, rot=(10, 12, 0), emit=2.5, rough=0.9, bevel=0.0)
    for sx in (-1, 1):                                                                    # mossy shoulders
        k.box((1.5, 1.9, 0.5), (sx * 1.6, 0.0, 6.25), moss, rough=0.95, bevel=0.15)
    k.box((2.2, 2.0, 1.8), (0, 0.75, 6.8), st2, rough=0.9, bevel=0.2)                     # head
    k.box((2.4, 0.7, 0.55), (0, 1.75, 7.35), st, rough=0.9, bevel=0.12)                   # heavy brow
    for sx in (-1, 1):
        k.box((0.6, 0.12, 0.3), (sx * 0.5, 1.78, 6.95), eye, emit=9.0, rough=0.4, bevel=0.03)   # glowing eyes
    k.box((0.55, 0.7, 0.75), (0, 1.95, 6.55), st, rough=0.9, bevel=0.12)                  # big nose
    k.box((1.3, 0.12, 0.14), (0, 1.77, 6.0), "#2b2f36", rough=0.9, bevel=0.0)                  # stone mouth slit
    k.box((1.2, 1.4, 0.4), (0.2, 0.6, 7.85), moss, rough=0.95, bevel=0.12)                # moss on its head
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long arms on pivots
        piv = bpy.data.objects.new("gk_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 2.35, 0.2, 6.0)
        parts = [k.box((1.1, 1.1, 2.8), (0, 0, -1.4), st, rough=0.9, bevel=0.12),        # upper arm
                 k.box((1.2, 1.2, 2.6), (0, 0.05, -4.0), st2, rough=0.9, bevel=0.12),     # forearm
                 k.box((1.6, 1.4, 1.3), (0, 0.1, -5.9), st, rough=0.9, bevel=0.15),       # big hand
                 k.box((0.35, 0.4, 0.8), (-0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),  # fingers
                 k.box((0.35, 0.4, 0.8), (0.0, 0.6, -6.75), st2, rough=0.9, bevel=0.06),
                 k.box((0.35, 0.4, 0.8), (0.5, 0.55, -6.7), st2, rough=0.9, bevel=0.06),
                 k.box((0.6, 0.12, 0.07), (0.1, 0.6, -2.6), dark, emit=2.5, rough=0.9, bevel=0.0)]    # elbow crack
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(95), 0, math.radians(sx * 6))
        elif pose == "wide":
            piv.rotation_euler = (math.radians(-15), math.radians(sx * 95), 0)
        else:
            piv.rotation_euler = (math.radians(6), math.radians(sx * 6), 0)


def lampman(k, pose="down", head="lamp", grin=False):
    """The Lamp Man (lights out, 2026-12-21): a tall thin figure in a long dark coat, a broken streetlight lantern
    for a head (cracked glass, two glowing white eyes inside) and long thin arms with long fingers. About 13 studs
    tall at scale 1 (two kids). pose: "down" (arms hanging, fingers past the knees) or "reach" (arms forward)."""
    import bpy
    coat, coat2, iron, glass = "#3b4257", "#4a5269", "#59606e", "#5d6b85"
    eye = "#f4f7ff"
    if head == "clock":
        coat, coat2 = "#1c1d24", "#25262f"
    for sx in (-1, 1):                                                                    # thin legs + shoes
        k.box((0.55, 0.6, 3.6), (sx * 0.45, 0, 1.8), coat2, rough=0.8, bevel=0.06)
        k.box((0.7, 1.0, 0.35), (sx * 0.45, 0.2, 0.18), "#0b0c10", rough=0.6, bevel=0.06)
    k.box((2.1, 1.1, 1.4), (0, 0, 4.0), coat, rough=0.85, bevel=0.1)                     # coat skirt
    k.box((1.9, 1.0, 4.2), (0, 0, 6.6), coat, rough=0.85, bevel=0.12)                     # long thin body
    k.box((0.12, 0.05, 3.8), (0, 0.52, 6.0), "#2c3140", rough=0.6, bevel=0.0)             # coat seam
    for z in (5.0, 6.2, 7.4):
        k.cyl(0.09, 0.05, (0, 0.55, z), "#565d6e", rot=(90, 0, 0), bevel=0.0)             # buttons
    k.box((2.6, 1.1, 0.5), (0, 0, 8.6), coat2, rough=0.8, bevel=0.12)                     # bony shoulders
    if head == "clock":                                                                    # the Midnight Man
        k.box((0.45, 0.45, 1.0), (0, 0, 9.3), coat2, rough=0.6, bevel=0.05)                # thin neck
        k.cyl(1.55, 0.7, (0, 0, 11.2), "#2a2420", rot=(90, 0, 0), sides=36, rough=0.4)      # dark brass case
        k.cyl(1.32, 0.1, (0, 0.38, 11.2), "#7d7663", rot=(90, 0, 0), sides=36, rough=0.8)   # old stained face
        for h in range(12):
            a = math.radians(h * 30)
            k.box((0.1, 0.05, 0.28 if h % 3 else 0.42), (1.1 * math.sin(a), 0.44, 11.2 + 1.1 * math.cos(a)),
                  "#1a1a1a", rot=(0, math.degrees(a), 0), bevel=0.0)
        for sx in (-1, 1):                                                                 # slanted glowing red eyes
            k.box((0.5, 0.06, 0.2), (sx * 0.5, 0.5, 11.5), "#ff1408", rot=(0, sx * -22, 0), emit=45.0, bevel=0.02)
        k.box((0.1, 0.05, 0.95), (0.0, 0.5, 11.65), "#1a1a1a", bevel=0.0)                  # hands at midnight
        k.box((0.14, 0.05, 0.7), (0.06, 0.52, 11.52), "#1a1a1a", rot=(0, -8, 0), bevel=0.0)
        for (x, z, r) in ((-0.9, 11.9, 40), (-0.6, 11.5, -35), (-0.75, 11.05, 30)):       # crack
            k.box((0.06, 0.05, 0.5), (x, 0.47, z), "#3a3a3a", rot=(0, r, 0), bevel=0.0)
        if grin:                                                                           # a wide jagged grin
            for j_ in range(7):
                x = -0.66 + 0.22 * j_
                z = 10.72 - 0.12 * math.cos((j_ - 3) / 3.0 * 1.2)
                k.box((0.16, 0.05, 0.2), (x, 0.5, z), "#ff2418", rot=(0, 45, 0), emit=18.0, bevel=0.0)
        else:
            k.box((0.8, 0.05, 0.09), (0, 0.5, 10.75), "#1a1a1a", bevel=0.0)                 # flat mouth line
        k.box((0.5, 0.5, 0.4), (0, 0, 12.85), "#2a2420", rough=0.4, bevel=0.05)             # bell knob
        eye = "#ff6050"
    else:
        k.box((0.45, 0.45, 1.0), (0, 0, 9.3), iron, rough=0.5, bevel=0.05)                    # neck = lamp post
        k.box((2.2, 2.0, 0.35), (0, 0, 9.9), iron, rough=0.45, bevel=0.06)                    # lantern base
        k.box((1.9, 1.7, 1.9), (0, 0, 11.0), glass, rough=0.15, bevel=0.04)                   # dark cracked glass
        for sx in (-1, 1):
            k.box((0.15, 1.75, 1.95), (sx * 1.0, 0, 11.0), iron, rough=0.45, bevel=0.03)      # frame bars
            k.box((0.5, 0.1, 0.36), (sx * 0.45, 0.9, 11.15), eye, emit=25.0, rough=0.3, bevel=0.03)   # eyes
        k.box((1.95, 0.15, 0.15), (0, 0.88, 12.0), iron, rough=0.45, bevel=0.02)
        k.box((1.6, 0.06, 0.06), (0.2, 0.88, 10.55), "#8a93a6", rot=(0, 25, 0), rough=0.4, bevel=0.0)   # crack
        k.box((0.7, 0.06, 0.06), (-0.5, 0.88, 11.6), "#8a93a6", rot=(0, -40, 0), rough=0.4, bevel=0.0)
        k.box((2.4, 2.2, 0.4), (0, 0, 12.15), iron, rough=0.45, bevel=0.06)                   # lantern roof
        k.cyl(0.9, 0.5, (0, 0, 12.6), iron, r2=0.15, sides=4, rough=0.45, bevel=0.03)
    for (lx, ly, lz, e) in (((0, 7.0, 4.0, 500.0), (-5.0, -3.0, 9.0, 900.0)) if head == "clock" else
                            ((0, 7.0, 7.0, 1800.0), (-5.0, -3.0, 9.0, 900.0))):          # cold key + rim: he reads at night
        Lk = bpy.data.lights.new("lampman_key", "POINT")
        Lk.energy = e
        Lk.color = (0.62, 0.72, 1.0)
        Lk.shadow_soft_size = 3.0
        Lk.use_shadow = False
        ok_ = bpy.data.objects.new("lampman_key", Lk)
        bpy.context.scene.collection.objects.link(ok_)
        ok_.parent = k.root
        ok_.location = (lx, ly, lz)
    L = bpy.data.lights.new("lampman_glow", "POINT")                                      # eye glow on his coat
    L.energy = 260.0 if head == "clock" else 120.0
    L.color = (1.0, 0.25, 0.2) if head == "clock" else (0.85, 0.9, 1.0)
    L.shadow_soft_size = 0.3
    gl = bpy.data.objects.new("lampman_glow", L)
    bpy.context.scene.collection.objects.link(gl)
    gl.parent = k.root
    gl.location = (0, 1.6, 11.1)
    for sx, nm in ((-1, "L"), (1, "R")):                                                  # long thin arms
        piv = bpy.data.objects.new("lm_arm_" + nm, None)
        bpy.context.scene.collection.objects.link(piv)
        piv.parent = k.root
        piv.location = (sx * 1.25, 0.0, 8.55)
        parts = [k.box((0.45, 0.45, 3.2), (0, 0, -1.6), coat2, rough=0.8, bevel=0.06),
                 k.box((0.4, 0.4, 2.8), (0, 0, -4.5), coat2, rough=0.8, bevel=0.06),
                 k.box((0.55, 0.3, 0.55), (0, 0, -6.1), "#9aa0ac", rough=0.6, bevel=0.06)]   # pale hand
        for j, dx in enumerate((-0.2, 0.0, 0.2)):                                         # long thin fingers
            parts.append(k.box((0.09, 0.09, 1.3 + 0.15 * (j == 1)), (dx, 0, -7.0 - 0.07 * (j == 1)), "#9aa0ac",
                               rough=0.6, bevel=0.0))
        for o in parts:
            loc = o.location.copy()
            o.parent = piv
            o.location = loc
        if pose == "reach":
            piv.rotation_euler = (math.radians(88), 0, math.radians(sx * 4))
        else:
            piv.rotation_euler = (math.radians(4), math.radians(sx * 4), 0)


def snowman(k, evil=False, scarf="#d6262e"):
    """Snowman (snowmen video, 2026-12-22): three stacked snowballs, coal eyes, carrot nose, stick arms, top hat
    and scarf; faces +y. evil: the coal eyes glow red, the mouth is a wide jagged grin and the stick arms reach
    forward with twig fingers. About 6.4 studs tall at scale 1 (a bit taller than a kid)."""
    import bpy
    snow, shade = "#f4f8ff", "#dfe8f5"
    k.sphere(1.45, (0, 0, 1.3), snow, scale=(1, 1, 0.92), rough=0.75)
    k.sphere(1.1, (0, 0, 3.25), snow, scale=(1, 1, 0.95), rough=0.75)
    k.sphere(0.85, (0, 0.05, 4.85), snow, rough=0.75)
    for z in (2.85, 3.45):                                                               # coal buttons
        k.sphere(0.13, (0, 1.06, z), "#151515", rough=0.6)
    k.sphere(0.13, (0, 1.38, 1.55), "#151515", rough=0.6)
    k.torus(0.82, 0.2, (0, 0.05, 4.12), scarf, rot=(0, 0, 0), rough=0.8)                 # scarf ring
    k.box((0.42, 0.2, 1.2), (0.45, 0.95, 3.6), scarf, rot=(8, 0, -10), rough=0.8, bevel=0.06)   # scarf tail
    k.cyl(0.95, 0.12, (0, 0.05, 5.55), "#1b1b1f", rough=0.5)                             # hat brim
    k.cyl(0.6, 0.95, (0, 0.05, 6.05), "#1b1b1f", rough=0.5)                              # hat crown
    k.cyl(0.62, 0.18, (0, 0.05, 5.7), "#7f1d1d", rough=0.5)                              # hat band
    k.cyl(0.13, 0.75, (0, 1.2, 4.8), "#f07a1a", rot=(-90, 0, 0), r2=0.02, rough=0.5)    # carrot nose
    if evil:
        for sx in (-1, 1):
            k.sphere(0.15, (sx * 0.3, 0.76, 5.12), "#ff2a1a", emit=4.0, rough=0.3)
            k.sphere(0.06, (sx * 0.3, 0.9, 5.14), "#fff0d0", emit=6.0, rough=0.3)          # hot pupil
            k.box((0.42, 0.1, 0.1), (sx * 0.3, 0.78, 5.38), "#151515", rot=(0, sx * 25, 0), bevel=0.03)  # angry brows
        k.box((1.05, 0.18, 0.36), (0, 0.76, 4.55), "#2a0606", rot=(12, 0, 0), bevel=0.06)   # open grin
        for i in range(7):                                                                    # jagged coal teeth
            x = -0.45 + i * 0.15
            k.cyl(0.07, 0.2, (x, 0.83, 4.69 if i % 2 else 4.42), "#f4f8ff", rot=(0 if i % 2 else 180, 0, 0),
                  r2=0.0, sides=4, rough=0.6)
        L = bpy.data.lights.new("snowman_glow", "POINT")
        L.energy, L.color, L.shadow_soft_size = 12.0, (1.0, 0.15, 0.1), 0.3
        gl = bpy.data.objects.new("snowman_glow", L)
        bpy.context.scene.collection.objects.link(gl)
        gl.parent = k.root
        gl.location = (0, 1.5, 5.1)
    else:
        for sx in (-1, 1):
            k.sphere(0.13, (sx * 0.3, 0.76, 5.1), "#151515", rough=0.5)
        for i, a in enumerate((-50, -25, 0, 25, 50)):                                      # coal smile
            r = math.radians(a)
            k.sphere(0.07, (math.sin(r) * 0.4, 0.82, 4.62 + (1 - math.cos(r)) * 0.4), "#151515", rough=0.5)
    twig = "#5b3a1f"
    for sx in (-1, 1):
        if evil:
            k.cyl(0.08, 2.0, (sx * 0.8, 1.55, 3.55), twig, rot=(-80, 0, sx * -15), sides=6)        # reaching
            for d in (-20, 20):
                k.cyl(0.05, 0.6, (sx * 1.0 + 0.1 * d / 20, 2.55, 3.7 + 0.08 * d / 20), twig,
                      rot=(-80 + d, 0, sx * -15), sides=6)
        else:
            k.cyl(0.08, 2.0, (sx * 1.8, 0, 3.75), twig, rot=(0, sx * 60, 0), sides=6)
            k.cyl(0.05, 0.55, (sx * 2.45, 0, 4.45), twig, rot=(0, sx * 20, 0), sides=6)


def puddle(k):
    """What is left of a melted snowman: a wide slushy puddle with its coal, carrot, scarf and hat."""
    k.cyl(2.6, 0.08, (0, 0, 0.04), "#c9dcef", rough=0.08)
    k.cyl(1.7, 0.14, (0.3, -0.2, 0.08), "#eef4fb", rough=0.6)
    k.cyl(0.95, 0.12, (-1.2, 0.6, 0.12), "#1b1b1f", rot=(0, 8, 0), rough=0.5)
    k.cyl(0.6, 0.95, (-1.2, 0.6, 0.55), "#1b1b1f", rot=(0, 8, 0), rough=0.5)
    k.cyl(0.13, 0.75, (0.9, 1.0, 0.16), "#f07a1a", rot=(-90, 0, 40), r2=0.02, rough=0.5)
    k.box((1.6, 0.42, 0.12), (0.4, -1.0, 0.12), "#d6262e", rot=(0, 0, 20), rough=0.8, bevel=0.04)
    for x, y in ((1.4, -0.2), (-0.2, 1.2), (0.2, 0.3), (1.8, 0.7)):
        k.sphere(0.13, (x, y, 0.13), "#151515", rough=0.6)


def _shake(k, x, y, z, s=1.0):
    k.cyl(0.32 * s, 0.95 * s, (x, y, z + 0.47 * s), "#f8fafc", r2=0.24 * s, rough=0.4)          # cup
    k.cyl(0.33 * s, 0.14 * s, (x, y, z + 0.78 * s), "#a855f7", rough=0.3)                     # purple stripe
    k.sphere(0.33 * s, (x, y, z + 0.98 * s), "#9333ea", scale=(1, 1, 0.55), rough=0.25)       # purple dome
    k.cyl(0.05 * s, 0.9 * s, (x + 0.1 * s, y, z + 1.3 * s), "#f43f5e", rot=(0, 12, 0), rough=0.4)  # straw


def gloop(k, opts=()):
    """Mr. Sour / Gloop (2026-12-25): an ORIGINAL round blob; faces +y, base at z 0, about 6 studs tall.
    opts: a "#hex" body colour (default grumpy green), "smile" (default is a frown with angry brows),
    "nohat" (no Santa hat), "hold" (right arm out holding a purple shake), "fat"."""
    col = next((o for o in opts if o.startswith("#")), "#5fae3a")
    pur = col
    dark = "#%02x%02x%02x" % tuple(int(int(col[i:i + 2], 16) * 0.7) for i in (1, 3, 5))
    smile, fat = "smile" in opts, "fat" in opts
    w = 1.55 if fat else 1.0
    k.sphere(2.0, (0, 0, 2.3), pur, scale=(1.05 * w, 0.95 * w, 1.15), rough=0.55)                 # body
    k.sphere(1.35, (0, 0, 4.3), pur, scale=(1.0 * w ** 0.5, 0.95 * w ** 0.5, 0.9), rough=0.55)     # head bump
    for sx in (-1, 1):                                                                            # feet
        k.sphere(0.6, (sx * 0.9 * w, 0.35, 0.3), dark, scale=(1, 1.3, 0.55), rough=0.6)
    fy = 1.25 * w ** 0.5 + 0.05
    for sx in (-1, 1):                                                                            # googly eyes
        k.sphere(0.5, (sx * 0.55, fy - 0.15, 4.55), "#ffffff", scale=(1, 0.6, 1.1), rough=0.25)
        k.sphere(0.22, (sx * 0.5, fy + 0.12, 4.45), "#111111", scale=(1, 0.5, 1), rough=0.2)
        k.sphere(0.07, (sx * 0.44, fy + 0.22, 4.55), "#ffffff", rough=0.2)
        if not smile:                                                                             # angry brows
            k.box((0.85, 0.2, 0.2), (sx * 0.55, fy + 0.02, 5.2), "#2d1b0e", rot=(0, sx * 24, 0), bevel=0.06)
    def surf(z):                                                                                  # body front at height z
        return 1.9 * w * math.sqrt(max(0.0, 1 - ((z - 2.3) / 2.3) ** 2))
    my = surf(3.5)
    if smile:
        k.box((1.5, 0.3, 0.55), (0, my - 0.05, 3.55), "#3b0a1a", rot=(10, 0, 0), bevel=0.2)       # big grin
        k.box((1.2, 0.12, 0.16), (0, my + 0.1, 3.74), "#ffffff", rot=(10, 0, 0), bevel=0.04)
    else:
        for i in range(9):                                                                        # frown arc
            r = math.radians(-60 + i * 15)
            zz = 3.6 - (1 - math.cos(r)) * 0.55
            k.sphere(0.12, (math.sin(r) * 0.6, surf(zz) - 0.04, zz),
                     "#2d1b0e", rough=0.5)
    if "nohat" not in opts:                                                                       # Santa hat
        k.cyl(1.05 * w ** 0.5, 0.35, (0, -0.05, 5.35), "#f8fafc", rough=0.9)
        k.cyl(0.95 * w ** 0.5, 1.5, (0.2, -0.15, 6.2), "#dc2626", rot=(0, 18, 0), r2=0.12, rough=0.7)
        k.sphere(0.28, (0.62, -0.25, 6.95), "#f8fafc", rough=0.9)
    ax = 1.95 * w
    for sx in (-1, 1):                                                                            # stubby arms
        if sx == 1 and "hold" in opts:
            k.cyl(0.38, 1.4, (ax + 0.2, 0.75, 3.0), pur, rot=(-70, 0, 0), sides=16, rough=0.55)
            _shake(k, ax + 0.2, 1.5, 2.95)
        elif smile:
            k.cyl(0.38, 1.3, (sx * (ax + 0.2), 0.1, 3.7), pur, rot=(0, sx * 140, 0), sides=16, rough=0.55)  # arms up
        else:
            k.cyl(0.38, 1.3, (sx * (ax - 0.1), 0.9, 2.5), pur, rot=(-80, 0, sx * 50), sides=16, rough=0.55)  # crossed-ish


def build(style_spec, loc=(0, 0, 0), yaw=0.0, scale=1.0):
    style, _, arg = str(style_spec).partition(":")
    k = proplib.Kit("bug_" + style)
    if style == "beetle":
        beetle(k, cap=arg or None)
    elif style == "ladybug":
        ladybug(k, sash=(arg == "sash"))
    elif style == "firefly":
        firefly(k)
    elif style == "cootie":
        cootie(k)
    elif style == "queen":
        queen(k)
    elif style == "dog":                             # "dog", "dog:talk", "dog:#f5f5f4" (coat), "dog:talk:#333333"
        opts = arg.split(":") if arg else []
        dog(k, coat=next((o for o in opts if o.startswith("#")), "#c58a50"), talk="talk" in opts)
    elif style == "gatekeeper":                      # "gatekeeper", "gatekeeper:reach", "gatekeeper:wide:red"
        opts = arg.split(":") if arg else []
        gatekeeper(k, pose=next((o for o in opts if o in ("down", "reach", "wide")), "down"), red="red" in opts)
    elif style == "lampman":                         # "lampman", "lampman:reach"
        lampman(k, pose="reach" if arg == "reach" else "down")
    elif style == "midnight":                        # "midnight[:reach][:grin]": the Midnight Man (clock face)
        o_ = arg.split(":") if arg else []
        lampman(k, pose="reach" if "reach" in o_ else "down", head="clock", grin="grin" in o_)
    elif style == "snowman":                         # "snowman", "snowman:evil", "snowman:#2563eb" (scarf)
        opts = arg.split(":") if arg else []
        snowman(k, evil="evil" in opts, scarf=next((o for o in opts if o.startswith("#")), "#d6262e"))
    elif style == "puddle":
        puddle(k)
    elif style == "gloop":                           # "gloop", "gloop:smile", "gloop:nohat", "gloop:#8e3fd9"
        gloop(k, arg.split(":") if arg else ())
    else:
        raise ValueError("unknown creature style %r" % style_spec)
    k.root.location = loc
    k.root.rotation_euler = (0, 0, math.radians(yaw))
    k.root.scale = (scale, scale, scale)
    return k.root


def is_bug(style_spec):
    return str(style_spec).partition(":")[0] in STYLES
