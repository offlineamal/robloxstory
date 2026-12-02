"""Story behaviour, lighting and the 35-shot camera plan, timed to the narration (audio/words.json)."""
import math, random
from mathutils import Vector, Euler
from lib import *
from sets import SEATS, face_offset, PI

FPS = 30; END = 77.0; NF = round(END * FPS)
CH = ["Narrator", "Sister", "Grandpa", "Mom", "Dad"]

def ss(a, b, t): return smoothstep((t - a) / (b - a))
def pulse(t, t0, d): return math.sin((t - t0) / d * PI) if t0 <= t <= t0 + d else 0.0
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))

# ---------------------------------------------------------------- recorder
class Rec:
    def __init__(s): s.ch = {}; s.prev_e = None
    def reg(s, key, idb, path, default, interp="LINEAR", idx=None):
        d = list(default) if hasattr(default, "__len__") else [default]
        s.ch[key] = dict(idb=idb, path=path, default=d, interp=interp, idx=idx or list(range(len(d))), vals=[[] for _ in d])
    def begin(s): s.cur = {k: list(v["default"]) for k, v in s.ch.items()}
    def set(s, key, val):
        s.cur[key] = list(val) if hasattr(val, "__len__") else [val]
    def end(s):
        for k, v in s.ch.items():
            for i, x in enumerate(s.cur[k]): v["vals"][i].append(float(x))
    def write(s):
        for k, v in s.ch.items():
            for i, vals in zip(v["idx"], v["vals"]):
                curve(v["idb"], v["path"], i, vals, v["interp"])

R = Rec()

# ---------------------------------------------------------------- characters
def base_state(n):
    loc, rz = SEATS[n]
    return dict(loc=list(loc), rz=rz, neck=[0.0, 0.0, 0.0], shR=[-1.45, 0.0, 0.0], shL=[-1.45, 0.0, 0.0],
                hipR=-PI / 2, hipL=-PI / 2, face="neutral", fork=True, forkrx=-0.3, vis=True)

def eat(s, t, seed):
    ph = (t * 0.27 + seed) % 1.0
    if ph < 0.28:
        k = math.sin(ph / 0.28 * PI)
        s["shR"][0] = -1.45 - 0.75 * k; s["neck"][0] -= 0.06 * k
    idle(s, t, seed)

def idle(s, t, seed):
    s["neck"][0] += 0.025 * math.sin(t * 1.3 + seed * 5)
    s["neck"][2] += 0.05 * math.sin(t * 0.4 + seed * 3)

def laugh(s, t, seed, big=1.0):
    s["neck"][0] = -0.16 - 0.14 * abs(math.sin(t * 2 * PI * 2.6 + seed)) * big
    s["neck"][2] = 0.06 * math.sin(t * 7 + seed)
    s["loc"][2] += 0.07 * abs(math.sin(t * 2 * PI * 5.2 + seed)) * big
    s["shR"] = [-0.6 + 0.12 * math.sin(t * 20 + seed), 0, 0.25]; s["shL"] = [-0.6, 0, -0.25]

def shiver(s, t, seed, amp):
    s["neck"][0] += amp * noise1(t * 5, seed); s["neck"][2] += amp * noise1(t * 5, seed + 3)
    s["loc"][0] += amp * 0.4 * noise1(t * 6, seed + 5)

def run(s, t, t0, x, i):
    k = (t - t0) / 1.5
    y = lerp(-7, 15, clamp(k, -0.2, 1.0)) - 1.0 * i * (k < 0) + 1.0 * (k < 0)
    if k > 1.0: s["vis"] = False
    ph = t * 2 * PI * 3.2 + i
    s.update(loc=[x, y, 10 * clamp(y / 12)], rz=PI, hipR=0.9 * math.sin(ph), hipL=-0.9 * math.sin(ph),
             shR=[-0.9 * math.sin(ph), 0, 0], shL=[0.9 * math.sin(ph), 0, 0], neck=[0.12, 0, 0], face="terrified", fork=False)

def story(t, st, P):
    N, S, G, M, Dd = (st[n] for n in CH)
    N["face"], S["face"], G["face"], M["face"], Dd["face"] = "neutral", "neutral", "stern", "stern", "neutral"
    if t < 33.84:
        for i, n in enumerate(CH): eat(st[n], t, i * 0.21)
    # hand signals
    for tt in (10.72, 11.02): S["shR"][0] -= 0.4 * pulse(t, tt, 0.22)
    for tt in (12.05, 12.3, 12.55): Dd["shR"][0] -= 0.4 * pulse(t, tt, 0.2)
    k = ss(11.25, 11.75, t); R.set("salt", vlerp((0, -0.3, 3.1), (1.6, -1.35, 3.1), k))
    k = ss(12.85, 13.3, t); R.set("pepper", vlerp((0, 0.3, 3.1), (3.6, 1.0, 3.1), k))
    k = ss(13.1, 13.4, t) * (1 - ss(15.0, 15.4, t)); G["shR"] = [lerp(G["shR"][0], -2.45, k), 0, lerp(0, 0.25, k)]
    # rubber fork
    if 15.92 <= t < 18.32:
        ph = (t - 16.05) % 0.9
        M["shR"][0] = -1.55 + 0.12 * math.sin(ph / 0.9 * PI)
        M["forkrx"] = -0.3 + 0.7 * math.sin(2 * PI * 6 * ph) * math.exp(-ph * 4)
    # Dad chews carefully, jaw clicks
    if t < 31.12:
        amp = 0.07 if 18.32 <= t < 20.54 else 0.03
        Dd["neck"][0] += amp * max(0.0, math.sin(2 * PI * 2.2 * t))
        if 18.32 <= t < 20.54 and (t * 2.2) % 1.0 < 0.06: Dd["neck"][2] += 0.05
        if 18.32 <= t < 20.54: Dd["face"] = "squint"
    # sister reads lips
    if 24.22 <= t < 26.62:
        S["face"] = "talk" if int(t / 0.17) % 2 else "neutral"; M["face"] = "talk" if int(t / 0.2) % 2 else "stern"
        S["neck"][2] += 0.35 * ss(24.22, 24.6, t)
    # Grandpa glues his teeth
    k = ss(26.7, 27.2, t) * (1 - ss(28.9, 29.4, t))
    if k > 0:
        G["shL"] = [lerp(-1.45, -2.6, k), 0, lerp(0, -0.6, k)]; G["neck"][0] -= 0.12 * k
    R.set("glue_hand", (0, -0.2, -1.7) if k > 0.3 else (0, 0, -500))
    if 29.6 <= t < 31.12: G["face"] = "smile"
    if t >= 29.3:
        gl = Vector((-3.3, 1.7, 2.98)); sc = 1.0
        if t >= 46.74:
            r = ss(46.9, 47.8, t); gl += Vector((0.3 * r, -0.25 * r, 0)); sc = lerp(1.0, 0.55, ss(47.0, 47.7, t))
            R.set("glue_table.rot", (0, PI / 2, 0.5 + 0.4 * r))
        R.set("glue_table", gl); R.set("glue_table.scale", (sc, 1, 1))
    # Dad sneezes
    if 31.5 <= t < 32.6:
        Dd["neck"][0] = -0.38 * ss(31.6, 32.55, t); Dd["face"] = "squint"
    elif 32.6 <= t < 33.84:
        Dd["neck"][0] = 0.4 * (1 - ss(32.62, 33.4, t)) + 0.05; Dd["face"] = "squint" if t < 33.2 else "worried"
    drops(t, P)
    # silence after the sneeze
    if t >= 33.84:
        Dd["face"] = "worried"
    if t >= 35.94:
        N["face"], S["face"], M["face"], G["face"] = "blank", "worried", "stern", "blank"
        G["shR"][0] = -1.9 if t < 40.5 else lerp(-1.9, -1.45, ss(40.5, 41.8, t))
        G["neck"][0] = 0.25 * (1 - ss(42.2, 43.0, t)) if t < 44.8 else 0.0
    if 36.98 <= t < 49.42:
        S["face"] = "tremble"; shiver(S, t, 1.0, 0.03)
    if 38.78 <= t < 48.18:
        M["face"] = "twitch" if (int(t * 30) % 14) < 4 else "stern"
    if t >= 40.42: G["face"] = "stern"
    if 44.02 <= t < 44.4: G["face"] = "talk"
    if t >= 44.8: G["face"] = "terrified"; shiver(G, t, 2.0, 0.015)
    dentures(t, P)
    # the laugh
    if 48.18 <= t < 48.42: M["face"] = "holding"; shiver(M, t, 3.0, 0.04)
    if 48.42 <= t < 54.95:
        M["face"] = "laughbig"; laugh(M, t, 0.3)
        M["neck"][0] -= 0.25 * pulse(t, 48.42, 0.18)
    if 49.42 <= t < 56.8: S["face"] = "laughcry"; laugh(S, t, 1.1)
    if 50.24 <= t < 55.85:
        Dd["face"] = "laughcry"; laugh(Dd, t, 2.2); Dd["shR"] = [-2.45, 0, 0.45]; Dd["shL"] = [-2.45, 0, -0.45]
        hx = Vector(SEATS["Dad"][0]) + Vector((-0.95, 0, 4.25 + Dd["loc"][2] - SEATS["Dad"][0][2]))
        R.set("napkin", hx)
    if 52.32 <= t < 57.7: N["face"] = "holding"; shiver(N, t, 4.0, 0.035)
    if t >= 54.95: M["face"] = "blank"
    if t >= 55.85: Dd["face"] = "blank"
    if t >= 56.8: S["face"] = "blank"
    if t >= 57.7: N["face"] = "blank"
    if t >= 59.04: G["face"] = "evilgrin"; laugh(G, t, 0.7, 1.4)
    # frost on chairs
    fk = ss(61.7, 62.9, t) if 61.62 <= t < 67.92 else 0.0
    for i in range(len(P["frost"])): R.set(f"frost{i}", (fk, fk, fk))
    # run upstairs
    if 63.34 <= t < 65.14:
        for i, (n, x) in enumerate((("Sister", 60.8), ("Narrator", 59.0), ("Mom", 60.6), ("Dad", 59.3))):
            run(st[n], t, 63.34 + 0.18 * i, x, i)
    if 65.14 <= t < 67.92:
        for n in ("Sister", "Narrator", "Dad"): st[n]["vis"] = False
        k = ss(66.1, 66.6, t)
        M.update(loc=[61.2, 16, 10], rz=PI / 2, hipR=0, hipL=0, shR=[lerp(0, -1.57, k), 0, 0], shL=[0, 0, 0],
                 neck=[0.05, 0, -0.1], face="blank", fork=False)
        R.set("switch", (0, -0.5 if t < 66.85 else 0.5, 0))
    if t >= 63.34: G["vis"] = t < 67.92
    if t >= 67.92:
        for n in ("Narrator", "Sister", "Mom", "Dad"): st[n].update(base_state(n))
        N["face"], S["face"], M["face"], Dd["face"] = "worried", "worried", "blank", "blank"
        for n in ("Narrator", "Sister", "Mom", "Dad"): idle(st[n], t * 0.5, 1.0)
    R.set("clock_sec", (0, -2 * PI * int(t) / 60, 0))

def drops(t, P):
    mouth = Vector(SEATS["Dad"][0]) + Vector((-0.75, 0, 4.3)); pot = P["pot"]
    rnd = random.Random(9)
    for i in range(len(P["drops"])):
        t0 = 32.62 + 0.012 * i; off = Vector((rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45), rnd.uniform(-0.05, 0.05)))
        if t < t0 or t >= 67.92: R.set(f"drop{i}", (0, 0, -500)); continue
        k = clamp((t - t0) / 0.38)
        p = mouth.lerp(pot + off, k); p.z += 0.7 * math.sin(k * PI) * (0.6 + 0.4 * rnd.random())
        R.set(f"drop{i}", p)
    for i in range(len(P["splash"])):
        a = i / len(P["splash"]) * 2 * PI; k = (t - 45.96) / 0.5
        if 0 <= k <= 1:
            g = P["gravy"]; R.set(f"splash{i}", (g.x + math.cos(a) * 0.9 * k, g.y + math.sin(a) * 0.6 * k, g.z + 0.9 * math.sin(k * PI) * (0.6 + 0.4 * (i % 3) / 2)))
        else:
            R.set(f"splash{i}", (0, 0, -500))

def dentures(t, P):
    mouth = Vector((-2, 2.48, 4.12)); g = P["gravy"]
    if t < 44.8: return
    if t < 45.35: R.set("dent", mouth); R.set("dent.rot", (0, 0, 0))
    elif t < 45.95:
        k = (t - 45.35) / 0.6; p = mouth.lerp(g, k); p.z += 0.5 * math.sin(k * PI)
        R.set("dent", p); R.set("dent.rot", (k * 2.6, 0, k * 0.6))
    elif t < 67.92:
        R.set("dent", g + Vector((0, 0, -0.12 - 0.08 * ss(45.95, 46.6, t)))); R.set("dent.rot", (0.35, 0.1, 0.6))
    else:
        px, py = P["plate_Grandpa"]; R.set("dent", (px + 0.05, py - 0.05, 2.935)); R.set("dent.rot", (0, 0, -0.12))
        for k in ("platePot", "plateMeat", "platePeas"): R.set(k, (0, 0, -500))  # morning: plate cleared, only the teeth left
        if t >= 75.3: R.set("dent_hinge", (-0.42 * abs(math.sin(2 * PI * 4.5 * (t - 75.3))), 0, 0))

def flush(st, C):
    for n in CH:
        s, c = st[n], C[n]
        R.set(n + ".loc", s["loc"] if s["vis"] else (0, 0, -500)); R.set(n + ".rz", (s["rz"],))
        R.set(n + ".neck", s["neck"]); R.set(n + ".shR", s["shR"]); R.set(n + ".shL", s["shL"])
        R.set(n + ".hipR", (s["hipR"],)); R.set(n + ".hipL", (s["hipL"],))
        R.set(n + ".face", face_offset(s["face"]))
        if n == "Grandpa" and s["face"] == "evilgrin": R.set(n + ".acc0", (0, 0, -500))  # glasses off: grin face has its own eyes
        R.set(n + ".fork", (0, -0.2, -1.55) if s["fork"] else (0, 0, -500)); R.set(n + ".forkrx", (s["forkrx"],))

# ---------------------------------------------------------------- lighting
def flick(t, heavy):
    r = random.Random(int(t * 15) * 7919).random()
    if heavy: return 1.0 if r > 0.45 else (0.06 if r < 0.22 else 0.35)
    return 0.55 if r > 0.12 else 0.15

def lights(t, where, P):
    morning = t >= 67.92
    if t < 54.9: lf, lcol, fill, cold = 1.0, (255, 190, 120), 250, 0
    elif t < 59.04: lf, lcol, fill, cold = 0.7, (240, 212, 192), 120, 220 * ss(54.9, 55.6, t)
    else: lf, lcol, fill, cold = flick(t, 60.08 <= t < 61.62), (235, 200, 170), 60, 380
    red = 110 * (lf + 0.3) if 59.04 <= t < 63.34 else 0
    if morning: lf, fill, cold, red = 0, 0, 0, 0
    R.set("lamp", 1400 * lf); R.set("lampcol", srgb(lcol)); R.set("bulb", 25 * lf); R.set("fill", fill)
    R.set("cold", cold); R.set("red", red)
    R.set("win", 1800 if morning else 300); R.set("wincol", srgb((215, 230, 255) if morning else (120, 130, 220)))
    if morning: R.set("sun", 3.0); R.set("suncol", srgb((220, 232, 255)))
    elif where in ("street", "window"): R.set("sun", 2.0); R.set("suncol", srgb((255, 150, 90)))
    else: R.set("sun", 0.0); R.set("suncol", srgb((255, 150, 90)))
    R.set("freezer", 90 * ss(20.75, 21.2, t))
    off = t >= 66.85 and where == "hall"
    if where == "stairs" and t < 10: hall, hb, sw, sf = 0, 0, 500, 120
    else: hall, hb, sw, sf = 700, 25, 160, 320
    if off: hall, hb, sw, sf = 0, 0, 0, 0
    R.set("hall", hall); R.set("hallbulb", hb); R.set("stairwin", sw); R.set("stairfill", sf)
    world = dict(street=0.9, window=0.6, dining=0.12, kitchen=0.04, stairs=0.06, hall=0.05, morning=0.7)[where]
    if off: world = 0.0
    R.set("world", world); R.set("worldmix", 1.0 if (morning or (where == "stairs" and t < 10)) else 0.0)

# ---------------------------------------------------------------- camera
def cam_look(t, u, loc, tgt, lens, push=1.10, shake=0.006, fstop=4.0, focus=None, roll=0.0, spikes=()):
    loc, tgt = Vector(loc), Vector(tgt)
    L = lens * push ** u
    extra = sum(a * math.exp(-(t - t0) / d) for (t0, a, d) in spikes if t >= t0)
    hf = 2 * math.atan(10.125 / L)
    # calm shots: slow handheld drift (~0.5 Hz); horror shots: medium wobble; spikes: fast jolt that decays
    fq = 0.3 if shake < 0.012 else 0.8
    a = shake * hf; b = extra * hf
    rx = a * noise1(t * fq, 1.0) + b * noise1(t * 2.5, 4.0)
    ry = a * noise1(t * fq, 2.0) + b * noise1(t * 2.5, 5.0)
    rr = 0.4 * (a * noise1(t * fq, 3.0) + b * noise1(t * 2.5, 6.0))
    q = (tgt - loc).to_track_quat("-Z", "Y")
    q = q @ Euler((rx, ry, roll + rr)).to_quaternion()
    e = q.to_euler("XYZ", R.prev_e) if R.prev_e is not None else q.to_euler("XYZ"); R.prev_e = e.copy()
    R.set("cam.loc", loc); R.set("cam.rot", e); R.set("cam.lens", L)
    R.set("cam.focus", ((Vector(focus) if focus else tgt) - loc).length); R.set("cam.fstop", fstop)

def path(keys, u):
    if u <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if u <= b[0]:
            x = smoothstep((u - a[0]) / (b[0] - a[0]))
            return vlerp(a[1], b[1], x), vlerp(a[2], b[2], x), lerp(a[3], b[3], x)
    return keys[-1][1:]

def head(n): return Vector(SEATS[n][0]) + Vector((0, 0, 4.65))
def cu(n, dist=4.8, ang=0.25, dz=0.2):
    rz = SEATS[n][1]; f = Vector((math.sin(rz), -math.cos(rz), 0)); f.rotate(Euler((0, 0, ang)))
    h = head(n); return h + f * dist + Vector((0, 0, dz)), h + Vector((0, 0, -0.05))

def C_(n, dist=4.8, ang=0.25, dz=0.2, lens=35, push=1.12, shake=0.006, fstop=2.8, roll=0.0, spikes=()):
    def f(t, u):
        l, g = cu(n, dist, ang, dz); cam_look(t, u, l, g, lens, push, shake, fstop, roll=roll, spikes=spikes)
    return f

def S5(t, u):
    l, g, L = path([(0, (3.0, 1.2, 5.6), (3.0, -2.2, 3.5), 30), (0.95, (3.0, 1.2, 5.6), (3.0, -2.2, 3.5), 30),
                    (1.45, (2.0, -1.6, 5.4), (5.0, 0.8, 3.6), 30), (2.3, (2.0, -1.6, 5.4), (5.0, 0.8, 3.6), 30),
                    (2.65, (-0.6, -1.4, 5.0), (-2.0, 3.0, 4.5), 34), (5.3, (-0.9, -0.9, 4.9), (-2.0, 3.0, 4.5), 36)], u)
    cam_look(t, u, l, g, L, 1.0, 0.006, 2.8)

def S7(t, u):
    k = u / 3.68; l = vlerp((-60.5, -5.5, 7.6), (-60.2, -0.8, 7.2), smoothstep(k)); g = vlerp((-60, 4.5, 6.6), (-60.1, 4.7, 6.2), smoothstep(k))
    cam_look(t, u, l, g, 30, 1.04, 0.006, 4.0)

def S12(t, u):
    l, g = (1.5, -1.0, 4.4), (2.6, 0.9, 3.4)
    zoom = 1 + 0.7 * ss(34.70, 34.78, t)
    cam_look(t, u, l, g, 40 * zoom, 1.05, 0.006, 2.8, spikes=((34.70, 0.03, 0.3),))

def S33(t, u):
    g = vlerp((-2, 3.4, 3.4), (2, 3.4, 3.2), ss(0.0, 0.9, u))
    cam_look(t, u, (0, -1.2, 5.0), g, 32, 1.10, 0.005, 4.0)

SHOTS = [  # (start, set, camera)
    (0.00, "street", lambda t, u: cam_look(t, u, (-6, 36, 4.2), (0, 8, 7.0), 26, 1.10, 0.006, 11)),
    (2.18, "stairs", lambda t, u: cam_look(t, u, (60.4, -9.5, 2.4), (60, 13, 11.5), 22, 1.22, 0.015, 8)),
    (4.28, "window", lambda t, u: cam_look(t, u, vlerp((1.7, 13.2, 6.1), (1.3, 9.7, 5.7), smoothstep(u / 4.6)), (-0.6, -2, 4.7), 30, 1.08, 0.005, 5.6, focus=(0, -3.2, 4.6))),
    (8.88, "dining", lambda t, u: cam_look(t, u, (0.4, -3.4, 10.5), (0, 0.6, 2.85), 15, 1.10, 0.004, 8, roll=0.15 * u)),
    (10.62, "dining", S5),
    (15.92, "dining", lambda t, u: cam_look(t, u, (-2.4, 1.6, 4.8), (-5.0, -0.8, 3.8), 30, 1.10, 0.006, 2.8)),
    (18.32, "dining", C_("Dad", 4.6, 0.3)),
    (20.54, "kitchen", S7),
    (24.22, "dining", C_("Sister", 4.4, -0.35, push=1.10)),
    (26.62, "dining", lambda t, u: cam_look(t, u, (-1.0, -1.3, 5.0), (-2, 3.2, 4.4), 34, 1.07, 0.005, 2.8)),
    (31.12, "dining", C_("Dad", 4.4, 0.2, 0.1, push=1.15)),
    (32.42, "dining", lambda t, u: cam_look(t, u, (3.4, 3.8, 6.0), (4.3, 0.4, 3.9), 24, 1.12, 0.008, 5.6, spikes=((32.6, 0.035, 0.25),))),
    (33.84, "dining", S12),
    (35.94, "dining", lambda t, u: cam_look(t, u, (0.5, -7.0, 10.0), (0, 0.5, 3.4), 20, 1.12, 0.004, 8)),
    (36.98, "dining", C_("Sister", 4.0, 0.15, lens=38, push=1.15, shake=0.01)),
    (38.78, "dining", C_("Mom", 4.2, -0.2, lens=38, push=1.15)),
    (40.42, "dining", lambda t, u: cam_look(t, u, (0.3, -6.6, 6.4), (-2, 3.2, 4.6), 42, 1.18, 0.006, 2.0)),
    (44.80, "dining", lambda t, u: cam_look(t, u, (-0.3, -0.9, 4.7), (-1.5, 1.9, 3.8), 30, 1.10, 0.008, 4.0)),
    (46.74, "dining", lambda t, u: cam_look(t, u, (-2.2, 0.1, 3.7), (-3.3, 1.6, 3.0), 48, 1.14, 0.004, 2.0)),
    (48.18, "dining", C_("Mom", 4.4, 0.25, shake=0.01)),
    (49.42, "dining", C_("Sister", 4.4, -0.25, shake=0.01)),
    (50.24, "dining", C_("Dad", 4.6, 0.25, push=1.10, shake=0.01)),
    (52.32, "dining", C_("Narrator", 4.0, 0.2, lens=38, push=1.25, shake=0.012, spikes=((53.88, 0.02, 0.3),))),
    (54.90, "dining", C_("Mom", 4.0, -0.1, push=1.06, shake=0.004, spikes=((54.95, 0.015, 0.2),))),
    (55.80, "dining", C_("Dad", 4.0, 0.1, push=1.06, shake=0.004, spikes=((55.85, 0.015, 0.2),))),
    (56.24, "dining", C_("Sister", 4.0, 0.1, push=1.06, shake=0.004, spikes=((56.8, 0.015, 0.2),))),
    (57.70, "dining", C_("Narrator", 4.4, -0.1, push=1.10, shake=0.004)),
    (59.04, "dining", C_("Grandpa", 3.6, 0.0, -0.5, lens=32, push=1.28, shake=0.025, roll=0.18)),
    (60.08, "dining", lambda t, u: cam_look(t, u, (-0.1, 0.7, 3.5), (-2.0, 3.1, 4.95), 24, 1.12, 0.02, 4.0, roll=-0.12)),
    (61.62, "dining", lambda t, u: cam_look(t, u, (0.8, -0.9, 5.0), (2.0, 3.6, 2.6), 28, 1.12, 0.015, 4.0)),
    (63.34, "stairs", lambda t, u: cam_look(t, u, (58.4, -11.6, 3.8), (60, 5, 8.5), 20, 1.18, 0.025, 8)),
    (65.14, "hall", lambda t, u: cam_look(t, u, (58.2, 10.2, 14.6), (62.0, 15.2, 14.0), 26, 1.10, 0.01, 4.0)),
    (67.92, "morning", lambda t, u: cam_look(t, u, (-0.5, -7.0, 8.2), (0, 1.5, 3.8), 22, 1.08, 0.004, 8)),
    (70.10, "morning", S33),
    (73.60, "morning", lambda t, u: cam_look(t, u, (-2.1, -1.6, 4.5), (-2, 1.1, 3.0), 40, 1.12, 0.004, 2.8)),
    (75.18, "morning", lambda t, u: cam_look(t, u, (-2.1, -0.9, 4.3), (-2, 1.1, 3.05), 40, 1.30, 0.02, 2.8)),
]

# ---------------------------------------------------------------- registration + bake
def register(P, C, cam):
    for n in CH:
        c = C[n]; loc, rz = SEATS[n]
        R.reg(n + ".loc", c.root, "location", loc); R.reg(n + ".rz", c.root, "rotation_euler", [rz], idx=[2])
        R.reg(n + ".neck", c.neck, "rotation_euler", [0, 0, 0])
        R.reg(n + ".shR", c.shR, "rotation_euler", [0, 0, 0]); R.reg(n + ".shL", c.shL, "rotation_euler", [0, 0, 0])
        R.reg(n + ".hipR", c.hipR, "rotation_euler", [0], idx=[0]); R.reg(n + ".hipL", c.hipL, "rotation_euler", [0], idx=[0])
        R.reg(n + ".face", c.face_nt, 'nodes["Mapping"].inputs[1].default_value', [0, 0], "CONSTANT")
        for j, o in enumerate(c.acc): R.reg(f"{n}.acc{j}", o, "location", [0, 0, 0.6], "CONSTANT")
        R.reg(n + ".fork", c.fork, "location", [0, 0, -500], "CONSTANT"); R.reg(n + ".forkrx", c.fork, "rotation_euler", [-0.3], idx=[0])
    for i, o in enumerate(P["drops"]): R.reg(f"drop{i}", o, "location", [0, 0, -500])
    for i, o in enumerate(P["splash"]): R.reg(f"splash{i}", o, "location", [0, 0, -500])
    R.reg("dent", P["dent"], "location", [0, 0, -500]); R.reg("dent.rot", P["dent"], "rotation_euler", [0, 0, 0])
    R.reg("dent_hinge", P["dent_hinge"], "rotation_euler", [0, 0, 0])
    for k in ("platePot", "plateMeat", "platePeas"):
        o = bpy.data.objects[k + "_Grandpa"]; R.reg(k, o, "location", list(o.location), "CONSTANT")
    R.reg("glue_hand", P["glue_hand"], "location", [0, 0, -500], "CONSTANT")
    R.reg("glue_table", P["glue_table"], "location", [0, 0, -500]); R.reg("glue_table.rot", P["glue_table"], "rotation_euler", [0, PI / 2, 0.5])
    R.reg("glue_table.scale", P["glue_table"], "scale", [1, 1, 1])
    R.reg("napkin", P["napkin"], "location", [0, 0, -500]); P["napkin"].rotation_euler = (0, 0, PI / 2)
    R.reg("salt", P["salt"], "location", [0, -0.3, 3.1]); R.reg("pepper", P["pepper"], "location", [0, 0.3, 3.1])
    for i, o in enumerate(P["frost"]): R.reg(f"frost{i}", o, "scale", [0, 0, 0])
    R.reg("fz", P["fz_hinge"], "rotation_euler", [0], idx=[2])
    R.reg("switch", P["switch"], "rotation_euler", [0, -0.5, 0], "CONSTANT")
    R.reg("clock_sec", P["clock_sec"], "rotation_euler", [0, 0, 0], "CONSTANT")
    for k in ("lamp", "fill", "win", "red", "cold", "sun", "freezer", "hall", "stairwin", "stairfill"):
        R.reg(k, P[k].data, "energy", [0])
    R.reg("lampcol", P["lamp"].data, "color", [1, 1, 1]); R.reg("wincol", P["win"].data, "color", [1, 1, 1])
    R.reg("suncol", P["sun"].data, "color", [1, 1, 1])
    bi = emit_index(P["bulb_m"]); R.reg("bulb", P["bulb_m"].node_tree, f'nodes["Principled BSDF"].inputs[{bi}].default_value', [25])
    hi = emit_index(P["hallbulb_m"]); R.reg("hallbulb", P["hallbulb_m"].node_tree, f'nodes["Principled BSDF"].inputs[{hi}].default_value', [25])
    wn = P["world"].node_tree
    R.reg("world", wn, 'nodes["Background"].inputs[1].default_value', [1.0]); R.reg("worldmix", wn, 'nodes["Mix"].inputs[0].default_value', [0.0])
    R.reg("cam.loc", cam, "location", [0, 0, 0]); R.reg("cam.rot", cam, "rotation_euler", [0, 0, 0])
    R.reg("cam.lens", cam.data, "lens", [35]); R.reg("cam.focus", cam.data, "dof.focus_distance", [5])
    R.reg("cam.fstop", cam.data, "dof.aperture_fstop", [4])

def animate(P, C, cam):
    register(P, C, cam)
    for f in range(NF):
        t = f / FPS
        si = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6)
        start, where, camf = SHOTS[si]
        R.begin()
        st = {n: base_state(n) for n in CH}
        story(t, st, P)
        R.set("fz", (-1.9 * smoothstep((t - 20.75) / 0.5) * (1 if t < 30 else 0),))
        lights(t, where, P)
        camf(t, t - start)
        flush(st, C)
        R.end()
    R.write()
    return [(round(s[0] * FPS) + 1, s[1]) for s in SHOTS]
