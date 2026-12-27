"""Midnight Man check: python bounce/run.py bounce/scenes/midnighttest.py --fps 24 --sheet-only."""
import os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa


def build():
    S = anim.Scene("midnighttest", duration=3 / 24, set_name="town_square")
    S.look = {"base": "night", "names": ["", ""], "header": "NEW YEAR"}
    a = S.actor("a", avatar="strawhat", x=-4.0, y=3.0, yaw=20)
    for style, x in (("midnight", 0.0), ("midnight:reach:grin", 7.0)):
        keys = [(t / 12.0, x, -3.0, 0.0, 0.0, 0.0) for t in range(4)]
        S.props.append(dict(kind="turkey", pos=(x, -3.0, 0.0), yaw=0.0, scale=1.0, path=keys, style=style))
    C.shot(S, 0 / 24, [a, dict(pos=(0.0, -3.0, 0.0), size=(3, 3, 13))], size="wide", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, dict(pos=(0.0, -3.0, 9.0), size=(3, 3, 4.5)), size="medium", height="chest", az=0, move="hold")
    C.shot(S, 2 / 24, dict(pos=(7.0, -3.0, 9.0), size=(3, 3, 4.5)), size="medium", height="chest", az=-10, move="hold")
    return S
