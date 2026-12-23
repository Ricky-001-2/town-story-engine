# python audio_tools/make_track.py [out.wav]   -> the full-length song built from the town loop (make_loop.py)
# Same sound: 80 bpm, music box + warm pad + light beat. About 2 minutes, stereo 44.1 kHz 16-bit WAV (what
# distributors like DistroKid ask for). Original melody and chords.
import os, sys, wave
import numpy as np
SR = 44100
BEAT = 60 / 80
BAR = 4 * BEAT                       # 3.0 s
rs = np.random.RandomState(11)
t_ = lambda d: np.arange(int(d * SR)) / SR
hz = lambda m: 440 * 2 ** ((m - 69) / 12)

def bell(m, d=1.4):
    t = t_(d); f = hz(m)
    x = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 9)
    return x * np.minimum(1, t / 0.003) * np.exp(-t * 2.6)
def pad(ms, d):
    t = t_(d); x = sum(np.sin(2 * np.pi * hz(m) * t * c) for m in ms for c in (0.997, 1.003))
    return x * np.sin(np.pi * t / d) ** 1.5
def kick():
    t = t_(0.3); return np.sin(2 * np.pi * np.cumsum(55 + 90 * np.exp(-t * 30)) / SR) * np.exp(-t * 11)
def snap(d=0.12, k=35):
    t = t_(d); n = rs.randn(len(t)); n = n - np.convolve(n, np.ones(8) / 8, 'same')
    return n * np.exp(-t * k)

# chord pairs per bar (each chord 2 beats) and the bass note under each
A_CH = [([53, 57, 60, 64], 41), ([52, 55, 59, 62], 40)]                  # Fmaj7 -> Em7 (the loop)
B_CH = [([50, 53, 57, 60], 38), ([55, 59, 62, 65], 43)]                  # Dm7 -> G7
C_CH = [([57, 60, 64, 67], 45), ([53, 57, 60, 64], 41)]                  # Am7 -> Fmaj7
MEL_A = [77, 72, 76, 81, 76, 71, 74, 79]                                 # the loop's melody
MEL_A2 = [77, 72, 76, 84, 83, 79, 76, 74]                                # answer phrase
MEL_B = [74, 77, 81, 77, 79, 74, 71, 74]
MEL_B2 = [72, 74, 77, 81, 79, 77, 74, 79]
MEL_C = [76, 79, 84, 79, 77, 81, 84, 88]

N = int(SR * BAR * 44)
L = np.zeros(N + SR * 4); R = np.zeros(N + SR * 4)
def put(x, t, g, pan=0.0):           # pan -1 (left) .. 1 (right)
    i = int(t * SR); j = min(len(L), i + len(x)); x = x[:j - i] * g
    L[i:j] += x * np.sqrt((1 - pan) / 2) * 1.414; R[i:j] += x * np.sqrt((1 + pan) / 2) * 1.414

def bar(n, ch, mel=None, drums=True, hats=True, high=False, mel_g=0.30, pad_g=0.10):
    t0 = n * BAR
    for k, (c, b) in enumerate(ch):
        put(pad(c, 2 * BEAT + 0.4), t0 + 2 * k * BEAT, pad_g, -0.3 + 0.6 * k)
        put(bell(b, 1.6), t0 + 2 * k * BEAT, 0.35)
    if mel:
        for i, m in enumerate(mel):
            put(bell(m), t0 + i * BEAT / 2, mel_g, [-0.35, 0.35][i % 2])
            put(bell(m + 12, 0.6), t0 + i * BEAT / 2 + 0.375, 0.05, [0.6, -0.6][i % 2])
            if high: put(bell(m + 12, 0.9), t0 + i * BEAT / 2, 0.09, 0.5)
    if drums:
        for b in (0, 2): put(kick(), t0 + b * BEAT, 0.55)
        for b in (1, 3): put(snap(), t0 + b * BEAT, 0.10)
    if hats:
        for b in range(8): put(snap(0.05, 70), t0 + b * BEAT / 2 + 0.1875, 0.03, 0.4)

def swell(n, bars=1):                # a soft riser into the next part
    d = bars * BAR; t = t_(d); x = rs.randn(len(t)); x = np.convolve(x, np.ones(20) / 20, 'same')
    put(x * (t / d) ** 3, n * BAR, 0.25)

plan = []                            # (chords, melody, drums, hats, high)
plan += [(A_CH, None, False, False, False)] * 2                                  # intro: pad only
plan += [(A_CH, MEL_A, False, False, False)] * 2                                 # intro: music box comes in
plan += [(A_CH, MEL_A, True, True, False), (A_CH, MEL_A2, True, True, False)] * 4  # part A (the loop)
plan += [(B_CH, MEL_B, True, True, False), (B_CH, MEL_B2, True, True, False)] * 3  # part B (new chords)
plan += [(C_CH, MEL_C, True, True, False), (A_CH, MEL_A2, True, True, False)]
plan += [(A_CH, MEL_A, False, False, False), (B_CH, None, False, False, False)] * 2  # quiet break
plan += [(A_CH, MEL_A, True, True, True), (A_CH, MEL_A2, True, True, True)] * 4  # final part (sparkly)
plan += [(C_CH, MEL_C, True, True, True), (A_CH, MEL_A, True, False, False)]
plan += [(A_CH, MEL_A, False, False, False), (A_CH, None, False, False, False)]   # outro
for n, (ch, mel, dr, hh, hi) in enumerate(plan):
    bar(n, ch, mel, dr, hh, hi)
for n in (3, 19, 25):
    swell(n)
end = len(plan) * BAR + 2.5

# echo + a little room, master
L, R = L[:int(end * SR)], R[:int(end * SR)]
for d, g in ((0.375, 0.26), (0.75, 0.13)):
    s = int(d * SR); L2 = L.copy(); L[s:] += R[:-s] * g; R[s:] += L2[:-s] * g   # ping-pong
fade_out = int(6 * SR); f = np.linspace(1, 0, fade_out) ** 2
L[-fade_out:] *= f; R[-fade_out:] *= f
fade_in = int(0.05 * SR); L[:fade_in] *= np.linspace(0, 1, fade_in); R[:fade_in] *= np.linspace(0, 1, fade_in)
st = np.stack([L, R], 1); st /= np.abs(st).max() / 0.89

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "music", "town_dreams_full.wav")
w = wave.open(out, "w"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((st * 32767).astype(np.int16).tobytes()); w.close()
print("wrote", out, "%.1f s" % (len(L) / SR))
