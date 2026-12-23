"""Talking-dog kit check: python bounce/run.py bounce/scenes/dogtest.py --fps 24 --sheet-only -> one still per frame.

The bedroom (SET=...), the strawhat kid, Biscuit the dog (plain and "dog:talk"), and two copies of Pip side by side.
"""
import json, os, sys
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(B, "core"), os.path.join(B, "moves"), os.path.join(B, "camera"), os.path.join(B, "tools")]
import anim, shots as C  # noqa


def build():
    S = anim.Scene("dogtest", duration=5 / 24, set_name=os.environ.get("SET", "bedroom"))
    kid = S.actor("kid", avatar="strawhat", x=-2.0, y=1.0, yaw=60)
    p1 = S.actor("p1", avatar="lilbro", x=3.0, y=4.0, yaw=0)
    p2 = S.actor("p2", avatar="lilbro", x=5.0, y=4.0, yaw=0)
    p2.face(0, "smug")
    things = [("dog", 1.5, -1.0, -60.0), ("dog:talk", -1.0, 3.0, 0.0)]
    for style, x, y, yaw in things:
        keys = [(t / 12.0, x, y, yaw, 0.0, 0.0) for t in range(6)]
        S.props.append(dict(kind="turkey", pos=(x, y, 0.0), yaw=yaw, scale=0.8, path=keys, style=style))
    C.shot(S, 0 / 24, [kid, dict(pos=(1.5, -1.0, 0.0), size=(2.5, 2.5, 2.6))], size="wide", height="chest", az=0, move="hold")
    C.shot(S, 1 / 24, dict(pos=(-1.0, 3.0, 1.9), size=(1.2, 1.2, 1.0)), size="close", height="chest", az=0, move="hold")
    C.shot(S, 2 / 24, dict(pos=(-1.0, 3.0, 0.0), size=(2.5, 2.5, 2.6)), size="medium", height="chest", az=20, move="hold")
    C.shot(S, 3 / 24, [p1, p2], size="medium", height="chest", az=0, move="hold")
    C.shot(S, 4 / 24, dict(pos=(1.5, -1.0, 1.9), size=(1.2, 1.2, 1.0)), size="close", height="chest", az=-60, move="hold")
    return S
