"""Original upbeat soundtrack, synthesized from scratch (no samples, no third-party audio).
usage: python make_music.py OUT.wav SECONDS
"""
import math, random, struct, sys, wave
from array import array

OUT, DUR = sys.argv[1], float(sys.argv[2])
SR = 44100
N = int(SR * DUR) + SR
L = array("f", [0.0]) * N
R = array("f", [0.0]) * N
random.seed(7)

BPM = 120
BEAT = 60 / BPM
BAR = 4 * BEAT

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def add(buf_wave, t, gain, pan=0.0):
    i0 = int(t * SR)
    gl, gr = gain * (1 - max(0, pan)), gain * (1 + min(0, pan))
    n = min(len(buf_wave), N - i0)
    for k in range(n):
        v = buf_wave[k]
        L[i0 + k] += v * gl
        R[i0 + k] += v * gr

_cache = {}
def pluck(m, length, bright=1.0):
    key = ("p", m, length, bright)
    if key in _cache: return _cache[key]
    f = hz(m); n = int(length * SR); w = 2 * math.pi * f / SR
    out = array("f", [0.0]) * n
    for k in range(n):
        env = math.exp(-k / (SR * 0.18 * length / 0.25)) * min(1.0, k / 60)
        x = w * k
        out[k] = env * (math.sin(x) + 0.45 * bright * math.sin(2 * x) * math.exp(-k / (SR * 0.05)) + 0.2 * math.sin(3 * x) * math.exp(-k / (SR * 0.03)))
    _cache[key] = out; return out

def bell(m, length):
    key = ("b", m, length)
    if key in _cache: return _cache[key]
    f = hz(m); n = int(length * SR); w = 2 * math.pi * f / SR
    out = array("f", [0.0]) * n
    for k in range(n):
        env = math.exp(-k / (SR * 0.35)) * min(1.0, k / 40)
        out[k] = env * (math.sin(w * k + 0.8 * math.sin(3.5 * w * k) * math.exp(-k / (SR * 0.2))))
    _cache[key] = out; return out

def bass(m, length):
    key = ("s", m, length)
    if key in _cache: return _cache[key]
    f = hz(m); n = int(length * SR); w = 2 * math.pi * f / SR
    out = array("f", [0.0]) * n
    for k in range(n):
        env = min(1.0, k / 200) * math.exp(-k / (SR * 0.6)) * min(1.0, (n - k) / 400)
        x = w * k
        out[k] = env * (math.sin(x) + 0.25 * math.sin(2 * x))
    _cache[key] = out; return out

def kick():
    if "k" in _cache: return _cache["k"]
    n = int(0.3 * SR); out = array("f", [0.0]) * n; ph = 0.0
    for k in range(n):
        f = 50 + 110 * math.exp(-k / (SR * 0.03)); ph += 2 * math.pi * f / SR
        out[k] = math.sin(ph) * math.exp(-k / (SR * 0.09))
    _cache["k"] = out; return out

def noise(length, decay, hp=True):
    n = int(length * SR); out = array("f", [0.0]) * n; prev = 0.0
    for k in range(n):
        x = random.uniform(-1, 1)
        y = x - prev if hp else x
        prev = x
        out[k] = y * math.exp(-k / (SR * decay))
    return out

HAT = noise(0.06, 0.012)
CLAP = noise(0.2, 0.05, hp=False)

# C - G - Am - F, MIDI chord tones
CHORDS = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]
ARP = [0, 1, 2, 1, 0, 2, 1, 2]           # pattern over chord tones, 8th notes
MELODY = {0: [(0, 76, 1.0), (1, 79, 1.0), (2, 76, 0.5), (2.5, 74, 0.5), (3, 72, 1.0)],
          1: [(0, 74, 1.5), (1.5, 71, 0.5), (2, 74, 1.0), (3, 79, 1.0)],
          2: [(0, 76, 1.0), (1, 72, 1.0), (2, 76, 0.5), (2.5, 77, 0.5), (3, 79, 1.0)],
          3: [(0, 77, 1.5), (1.5, 76, 0.5), (2, 74, 1.0), (3, 72, 1.0)]}

bars = int(DUR / BAR)
for b in range(bars + 1):
    t0 = b * BAR
    if t0 >= DUR - 0.5: break
    root, tones = CHORDS[b % 4]
    last = t0 + BAR > DUR - BAR
    full = 2 <= b and not last          # drums after the intro
    mel = 10 <= b < bars - 3 and not last
    # arpeggio
    for i, idx in enumerate(ARP):
        add(pluck(tones[idx] + 12, 0.25), t0 + i * BEAT / 2, 0.10 if b < 2 else 0.12, pan=0.3 if i % 2 else -0.3)
    # offbeat chord stabs
    if b >= 1:
        for beat in (1, 3):
            for j, m in enumerate(tones):
                add(pluck(m, 0.3, 0.6), t0 + beat * BEAT + j * 0.008, 0.06, pan=-0.15 + 0.15 * j)
    # bass
    for beat, dur in ((0, 1.4), (1.5, 0.4), (2, 1.4), (3.5, 0.4)):
        add(bass(root if beat != 3.5 else root + 7, dur * BEAT), t0 + beat * BEAT, 0.22 if b >= 1 else 0.12)
    if full:
        for beat in (0, 2):
            add(kick(), t0 + beat * BEAT, 0.42)
        add(kick(), t0 + 2.5 * BEAT, 0.25)
        for beat in (1, 3):
            add(CLAP, t0 + beat * BEAT, 0.12)
        for e in range(8):
            add(HAT, t0 + e * BEAT / 2, 0.05 if e % 2 == 0 else 0.08, pan=0.4)
    if mel:
        for off, m, d in MELODY[b % 4]:
            add(bell(m, max(0.5, d * BEAT + 0.3)), t0 + off * BEAT, 0.09, pan=-0.1)
    if last:  # final sustained C chord
        for j, m in enumerate([48, 60, 64, 67, 72]):
            add(pluck(m, 2.5, 0.5), t0 + j * 0.03, 0.09)
        break

# master: fade in/out, soft limiter, write
n_out = int(DUR * SR)
fi, fo = int(0.4 * SR), int(2.5 * SR)
peak = max(max(abs(v) for v in L[:n_out]), max(abs(v) for v in R[:n_out])) or 1.0
g = 0.9 / peak
frames = bytearray()
for k in range(n_out):
    env = min(1.0, k / fi) * min(1.0, (n_out - k) / fo)
    for v in (L[k], R[k]):
        x = math.tanh(v * g * 1.2) * env * 0.92
        frames += struct.pack("<h", int(x * 32767))
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))
print("wrote", OUT, f"{DUR:.1f}s")
