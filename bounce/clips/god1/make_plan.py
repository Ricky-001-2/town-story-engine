"""The Eighth God, 12 s sample: staging.   python bounce/clips/god1/make_plan.py bounce/clips/god1/plan.json"""
import json
import math
import sys

ORDER = ["zephra", "maris", "pyros", "solarn", "voltus", "terran", "sylva"]
props = []
for i, n in enumerate(ORDER):                                  # a ring of gods, open towards the camera (+y)
    a = math.radians(-90 + (i - 3) * 40)
    x, y = 22 * math.cos(a), 22 * math.sin(a)
    props.append(dict(prop="god_" + n, name=n, pos=[round(x, 2), round(y, 2), 0.1],
                      yaw=round(math.degrees(math.atan2(x, -y)), 1)))
RING = dict(name="ring", pos=[0, 0, 0], size=[52, 52, 14])
FILM = dict(decay=0.955, dolly=0.75, drift=0.18)               # slow camera easing with real travel


def shot(at, on, size, height, az, move="push", amount=0.14, **kw):
    return dict(FILM, at=at, on=on, size=size, height=height, az=az, move=move, amount=amount, **kw)


def beat(text, place, do, shots, **kw):
    return dict(text=text, set="god_plaza", life=[0, 0], props=props, frames=[RING], place=place, do=do, shots=shots, **kw)


CROWD = {"mia": [-8.5, -3, -62], "ben": [-7.2, -6.5, -45], "tobi": [7.2, -1.5, 75], "lily": [8.6, -5, 58], "theo": [5.6, -8, 32]}
beats = [
    beat("In this town, the gods decide who you are.", {"tobi": [-2.5, -13, 0]},
         [dict(who="tobi", do="run", to=[0, 1], at=0.0), dict(who="tobi", do="look", nod=-16, at="w6")],
         [shot("w0", "tobi", "wide", "ground", 8, "pull", 0.10, follow=True),
          shot("w4", "prop:solarn", 0.95, "ground", 14),
          shot("w6", "tobi", "close", "chest", -24)],
         sfx=[["whoosh", "w4-0.15", 0.5]]),
    beat("Seven giant statues stand above the rooftops.", {"tobi": [0, 1, 180]}, [],
         [shot("w0", "prop:zephra", 1.0, "ground", -16),
          shot("w2", "prop:maris", 1.0, "ground", 18, "pull", 0.10),
          shot("w3", "prop:ring", 0.62, "high", 18, "orbit", 0.06, orbit=10, orbit_drift=0.25)],
         sfx=[["whoosh", "w3-0.15", 0.6]]),
    beat("And when you turn thirteen, one of them gives you a power.", dict(CROWD, jax=[0, 0, 0]),
         [dict(who="jax", do="look", nod=-12, at=0.1),
          dict(who="tobi", do="face", face="shock", at="w8"),
          dict(who="jax", do="pose", pose={"rarm.swing": 100, "rarm.twist": 10, "head.nod": 6}, face="joy", at="w8", keep=True)],
         [shot("w0", "jax", 0.62, "ground", -12),
          shot("w4", "tobi", "close", "chest", 18),
          shot("w5-0.2", "prop:pyros", 0.95, "ground", -14),
          shot("w8", "jax", "medium", "chest", 22, amount=0.22)],
         fx=[dict(kind="flame", at="w8+0.15", pos=[1.5, 1.6, 4.1], size=0.55, dur=1.6, light=130, color="#ff4a0a")],
         sfx=[["whoosh", "w8", 0.7], ["rise", "w8", 0.3]]),
]
json.dump(dict(cast={k: k for k in ("tobi", "jax", "mia", "ben", "lily", "theo")}, beats=beats),
          open(sys.argv[1], "w"), indent=1)
