"""Original background music bed in the style of the example shorts (A minor, ~70 BPM, beatless piano + pad),
following the story's sections, and seamlessly loopable at L seconds. Output: sfx/wav/music.wav"""
import os, wave
import numpy as np

D = os.path.dirname(os.path.abspath(__file__)); SR = 44100
L = float(os.environ.get("LOOP_LEN", "86.5"))
rng = np.random.default_rng(7)
N = int(L * SR); TAIL = int(4 * SR)
bus = {k: np.zeros(N + TAIL) for k in ("piano", "pad", "box", "drone")}

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def piano(m, dur=2.5, vel=0.5):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR; B = 0.0004
    out = np.zeros(n)
    for k in range(1, 9):
        fk = f * k * np.sqrt(1 + B * k * k)
        if fk > 9000: break
        out += np.sin(2 * np.pi * fk * t + rng.uniform(0, 6.28)) * (0.9 / k ** 1.3) * np.exp(-t * (0.9 + 0.55 * k) * (f / 220) ** 0.35)
    out *= np.minimum(1, t / 0.004)
    out += rng.normal(0, 1, n) * np.exp(-t * 120) * 0.02          # hammer
    return out * vel

def musicbox(m, dur=2.0, vel=0.4):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    out = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 6) \
        + 0.12 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 12)
    return out * np.minimum(1, t / 0.002) * vel

def pad(ms, dur, vel=0.12):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n)
    for m in ms:
        for det in (-0.07, 0.0, 0.07):
            f = hz(m + det)
            out += np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) + 0.3 * np.sin(2 * np.pi * 2 * f * t)
    env = np.minimum(1, t / 0.9) * np.minimum(1, (dur - t) / 0.9)
    return out * env * vel / len(ms)

def put(name, t0, a):
    i = int(round(t0 * SR))
    if i >= N + TAIL or i + a.size <= 0: return
    if i < 0: a = a[-i:]; i = 0
    a = a[:N + TAIL - i]; bus[name][i:i + a.size] += a

# ---------------------------------------------------------------- the theme (original): Am - F - C - E, 4/4 at 70 BPM
BPM = 70; beat = 60 / BPM; bar = 4 * beat; PERIOD = 4 * bar
CHORDS = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [55, 60, 64]), (52, [56, 59, 64])]   # (bass, triad)
ARP = [0, 1, 2, 1, 2, 3, 2, 1]      # eighth-note arpeggio index into triad + octave
MELODY = {0: [(0, 76), (3, 74), (4, 72)], 1: [(0, 72), (2, 69)], 2: [(0, 67), (2, 72), (3, 71)], 3: [(0, 68), (2, 71), (3.5, 74)]}
# theme phase is offset so that at t = L the theme is exactly back at bar 0 -> the loop seam is musically continuous
PH0 = (-L) % PERIOD

def theme(t_from, t_to, layer="piano", vel=1.0, melody=True, octave=0):
    """schedule theme notes whose onset falls in [t_from, t_to), phase-locked to the global grid"""
    k0 = int(np.floor((t_from - PH0) / bar)) - 1
    k = k0
    while True:
        tb = PH0 + k * bar
        if tb >= t_to: break
        bass, tri = CHORDS[k % 4]; notes = tri + [tri[0] + 12]
        for j, idx in enumerate(ARP):
            ton = tb + j * beat / 2
            if t_from <= ton < t_to:
                m = notes[idx] + octave
                if layer == "piano": put("piano", ton, piano(m, 2.2, 0.16 * vel))
                else: put("box", ton, musicbox(m + 12, 1.6, 0.14 * vel))
        if t_from <= tb < t_to:
            if layer == "piano": put("piano", tb, piano(bass - 12, 3.4, 0.30 * vel))
            put("pad", tb, pad([m - 12 for m in tri], bar + 0.9, 0.05 * vel))
        if melody:
            for (bt, m) in MELODY[k % 4]:
                ton = tb + bt * beat
                if t_from <= ton < t_to:
                    if layer == "piano": put("piano", ton, piano(m + octave, 3.0, 0.22 * vel))
                    else: put("box", ton, musicbox(m + 12 + octave, 2.2, 0.22 * vel))
        k += 1

# ---------------------------------------------------------------- sections (Coke Town, times from audio/words.json)
L_DEF = 86.5
theme(0.0, 42.0, "piano", 0.9)                      # the gags: everyday Coke life
theme(42.0, 47.0, "box", 0.8, melody=True)          # "Then, on a Tuesday" -> new kid, lighter
# 47.0-59.4: music drops out (no fizz / choir / ghost Coke / tray / stomach)
theme(59.45, 65.9, "piano", 0.6, melody=False)      # the smile + tooth fairy, tiptoeing
# 65.9-73.6 the principal: fake-horror drone + detuned box (dun dun dun on "Drink.")
theme(66.0, 73.5, "box", 0.9, melody=True, octave=-1)
t = np.arange(int(7.6 * SR)) / SR
hd = np.sin(2 * np.pi * hz(33) * t) * 0.5 + np.sin(2 * np.pi * hz(33.4) * t) * 0.5 + 0.2 * np.sin(2 * np.pi * hz(39) * t)
put("drone", 65.95, hd * np.minimum(1, t / 0.3) * np.minimum(1, (t[-1] - t) / 0.3) * 0.32)
theme(73.65, L + 4, "box", 0.8, melody=True)        # next morning: back to normal
theme(77.9, L + 4, "piano", 0.9)                    # piano returns so the loop seam matches the opening

# ---------------------------------------------------------------- per-bus processing, loop wrap, reverb
def wrap(a):  # fold the tail past L onto the start: seamless loop
    out = a[:N].copy(); out[:TAIL] += a[N:N + TAIL]; return out

# horror music box: slight pitch wobble via resample-free trick (tremolo + detuned copy)
tt = np.arange(N + TAIL) / SR
box = bus["box"]; horror = (tt > 65.9) & (tt < 73.6)
box[horror] *= 0.85 + 0.15 * np.sin(2 * np.pi * 5.5 * tt[horror])

mix = wrap(bus["piano"]) * 1.0 + wrap(bus["pad"]) * 1.0 + wrap(box) * 1.0 + wrap(bus["drone"]) * 1.0
mix[:int(0.02 * SR)] *= 1  # (no fades: the end flows into the start)

# reverb: exponentially decaying noise IR, applied circularly so the loop seam keeps its reverb tail
ir_n = int(2.4 * SR); ti = np.arange(ir_n) / SR
ir = rng.normal(0, 1, ir_n) * np.exp(-ti * 2.9); ir[0] = 0; ir /= np.sqrt((ir ** 2).sum()) * 3.2
F = int(2 ** np.ceil(np.log2(N + ir_n)))
wet = np.fft.irfft(np.fft.rfft(mix, F) * np.fft.rfft(ir, F), F)
wet_c = wet[:N].copy(); wet_c[:F - N if F - N < N else N] += wet[N:N + min(F - N, N)]
out = mix * 0.75 + wet_c * 0.9
out = np.tanh(out * 1.2) / 1.2
out /= np.abs(out).max() / 0.8

w = wave.open(os.path.join(D, "sfx", "wav", "music.wav"), "wb")
w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes()); w.close()
print("music", round(L, 2), "s, theme phase", round(PH0, 2), "peak", round(float(np.abs(out).max()), 2))
