"""Gloop kit check: python bounce/run.py bounce/scenes/glooptest.py --fps 24 --sheet-only."""
import json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa


def build():
    S = anim.Scene("glooptest", duration=5 / 24, set_name="town_square")
    S.look = {"xmas": True}
    a = S.actor("a", avatar="jax", x=-3.5, y=4.0, yaw=0)
    b = S.actor("b", avatar="lilbro", x=3.5, y=4.0, yaw=0)
    things = [("gloop", -7.0, -3.0, 15.0), ("gloop:smile", 0.0, -3.0, 0.0), ("gloop:nohat", 8.0, -3.0, -15.0)]
    for style, x, y, yaw in things:
        keys = [(t / 12.0, x, y, yaw, 0.0, 0.0) for t in range(5)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=1.0, path=keys, style=style))
    C.shot(S, 0 / 24, [a, b], size="medium", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, dict(pos=(0.0, -3.0, 0.0), size=(4, 4, 7)), size="medium", height="chest", az=20, move="hold")
    C.shot(S, 2 / 24, dict(pos=(-7.0, -3.0, 2.2), size=(4.5, 4, 5.5)), size="medium", height="chest", az=15, move="hold")
    C.shot(S, 3 / 24, dict(pos=(8.0, -3.0, 2.2), size=(4.5, 4, 5.5)), size="medium", height="chest", az=-15, move="hold")
    C.shot(S, 4 / 24, [a, b, dict(pos=(0.0, -3.0, 0.0), size=(4, 4, 7))], size="wide", height="chest", az=0, move="hold")
    return S
