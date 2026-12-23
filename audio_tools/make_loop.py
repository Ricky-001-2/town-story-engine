# python audio_tools/make_loop.py   -> assets/music/town_loop.wav
# Our own dreamy 3-second background loop (original: soft music box + warm pad + light beat, 80 bpm, one bar).
# mix.py uses assets/music/town_loop.wav for every video that has no audio/music.* of its own.
import os, wave
import numpy as np
SR = 48000
BPM = 80
BEAT = 60 / BPM            # 0.75 s
LOOP = 4 * BEAT            # 3.0 s, loops seamlessly
N = int(LOOP * SR)
rs = np.random.RandomState(3)
t_ = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

out = np.zeros(3 * N)      # render three bars, keep the middle one so echoes wrap around the loop point
def put(x, t, g=1.0):
    i = int(t * SR) + N
    j = min(len(out), i + len(x)); out[i:j] += x[:j - i] * g
    if t > 0: # also into the bar before and after, so the middle bar has tails from both sides
        for k in (-N, N):
            a = i + k
            if 0 <= a < len(out): b = min(len(out), a + len(x)); out[a:b] += x[:b - a] * g

def bell(m, d=1.4):        # music-box note: sine + soft overtones, quick attack, long fade
    t = t_(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9)
    return x * np.minimum(1, t / 0.003) * np.exp(-t * 2.6)
def pad(ms, d):            # warm chord, slow swell in and out, gently detuned
    t = t_(d); x = sum(np.sin(2 * np.pi * hz(m) * t * c) for m in ms for c in (0.997, 1.003))
    return x * np.sin(np.pi * t / d) ** 1.5
def kick():
    t = t_(0.3); return np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 11)
def snap():
    t = t_(0.12); n = rs.randn(len(t)); n = n - np.convolve(n, np.ones(8) / 8, 'same')
    return n * np.exp(-t * 35)

# chords: Fmaj7 (2 beats) -> Em7 (2 beats), the floaty "dream" feel
put(pad([53, 57, 60, 64], 2 * BEAT + 0.4), 0.0, 0.10)
put(pad([52, 55, 59, 62], 2 * BEAT + 0.4), 2 * BEAT, 0.10)
put(bell(41, 1.6), 0.0, 0.35); put(bell(40, 1.6), 2 * BEAT, 0.35)           # soft bass notes
# our own music-box melody, eighth notes
mel = [(0.0, 77), (0.5, 72), (1.0, 76), (1.5, 81), (2.0, 76), (2.5, 71), (3.0, 74), (3.5, 79)]
for b, m in mel:
    put(bell(m), b * BEAT, 0.30); put(bell(m + 12, 0.6), b * BEAT + 0.375, 0.05)   # faint high echo
for b in (0, 2): put(kick(), b * BEAT, 0.55)
for b in (1, 3): put(snap(), b * BEAT, 0.10)
for b in range(8): put(snap(), (b + 0.5) * BEAT * 0.5 + 0.1875, 0.025)       # tiny hats

# simple echo (wraps inside the loop, so the join stays smooth)
loop = out[N:2 * N].copy()
for d, g in ((0.375, 0.28), (0.75, 0.14)):
    loop += np.roll(loop, int(d * SR)) * g
loop /= np.abs(loop).max() / 0.8
os.makedirs(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "music"), exist_ok=True)
p = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "music", "town_loop.wav")
w = wave.open(p, "w"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((loop * 32767).astype(np.int16).tobytes()); w.close()
print("wrote", p, "%.2f s" % (len(loop) / SR))
