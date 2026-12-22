"""Snowmen kit check: python bounce/run.py bounce/scenes/snowtest.py --fps 24 --sheet-only -> one still per frame.

The snowy driveway (look {"snow": true}; LOOK='{"base": "night", "snow": true}' for night), the strawhat kid, a
snowman, an evil snowman (close on the face) and a melted puddle.
"""
import json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa


def build():
    S = anim.Scene("snowtest", duration=6 / 24, set_name=os.environ.get("SET", "driveway"))
    S.look = json.loads(os.environ.get("LOOK", '{"snow": true}'))
    kid = S.actor("kid", avatar="strawhat", x=0.0, y=2.0, yaw=0)
    things = [("snowman", -7.0, -3.0, 15.0), ("snowman:evil", 7.0, -3.0, -15.0), ("puddle", 0.0, -9.0, 0.0)]
    for style, x, y, yaw in things:
        keys = [(t / 12.0, x, y, yaw, 0.0, 0.0) for t in range(6)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=1.0, path=keys, style=style))
    C.shot(S, 0 / 24, [kid], size="wide", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, kid, size="close", height="chest", az=10, move="hold")
    C.shot(S, 2 / 24, dict(pos=(-7.0, -3.0, 0.0), size=(3, 3, 6.6)), size="medium", height="chest", az=15, move="hold")
    C.shot(S, 3 / 24, dict(pos=(7.0, -3.0, 4.85), size=(2, 2, 1.8)), size="close", height="chest", az=-15, move="hold")
    C.shot(S, 4 / 24, dict(pos=(0.0, -9.0, 0.0), size=(5, 5, 1.5)), size="medium", height="high", az=0, move="hold")
    C.shot(S, 5 / 24, [kid, dict(pos=(-7.0, -3.0, 0.0), size=(3, 3, 6.6)), dict(pos=(7.0, -3.0, 0.0), size=(3, 3, 6.6))],
           size="wide", height="chest", az=0, move="hold")
    return S
