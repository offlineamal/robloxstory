"""Coke Town: character behaviour, lights and the 37-shot camera plan, timed to audio/words.json."""
import math, random, colorsys
from mathutils import Vector, Euler
from lib import *
from sets import face_offset, PI
import shots as eng
from shots import cam_look, ss, pulse, clamp
from coke_sets import CAST

R = eng.R
FPS = 30; END = 86.5; NF = round(END * FPS)

# ---------------------------------------------------------------- character helpers
def blank():
    return dict(loc=[0, 0, -500], rot=[0, 0, 0], scale=1.0, neck=[0, 0, 0], shR=[0, 0, 0], shL=[0, 0, 0],
                hipR=0.0, hipL=0.0, face="neutral", vis=False)

def sit(s, x, y, rz, z=0.0, arms=-1.3):
    s.update(loc=[x, y, z], rot=[0, 0, rz], hipR=-PI / 2, hipL=-PI / 2, shR=[arms, 0, 0], shL=[arms, 0, 0], vis=True)

def stand(s, x, y, rz, z=0.0):
    s.update(loc=[x, y, z], rot=[0, 0, rz], hipR=0.0, hipL=0.0, shR=[0, 0, 0.05], shL=[0, 0, -0.05], vis=True)

def walk(s, t, t0, t1, a, b, rz):
    k = clamp((t - t0) / (t1 - t0)); p = vlerp(a, b, k)
    stand(s, p.x, p.y, rz, p.z)
    if 0 < k < 1:
        ph = (t - t0) * 2 * PI * 1.6
        s["hipR"] = 0.55 * math.sin(ph); s["hipL"] = -0.55 * math.sin(ph)
        s["shR"] = [-0.5 * math.sin(ph), 0, 0.05]; s["shL"] = [0.5 * math.sin(ph), 0, -0.05]
        s["loc"][2] += 0.06 * abs(math.sin(ph))

def idle(s, t, seed):
    s["neck"][0] += 0.03 * math.sin(t * 1.3 + seed * 5); s["neck"][2] += 0.06 * math.sin(t * 0.45 + seed * 3)

def shiver(s, t, seed, amp):
    s["neck"][0] += amp * noise1(t * 5, seed); s["neck"][2] += amp * noise1(t * 5, seed + 3)
    s["loc"][0] += amp * 0.4 * noise1(t * 6, seed + 5)

def drink(s, k, tilt=0.4):
    """k = 0..1 how far the right hand is at the mouth."""
    s["shR"] = [lerp(s["shR"][0], -2.55, k), 0, lerp(s["shR"][2], 0.75, k)]; s["neck"][0] += tilt * k

def look_at(s, target):
    d = Vector(target) - Vector(s["loc"]); rz = s["rot"][2]
    yaw = math.atan2(d.x, -d.y) - rz
    yaw = (yaw + PI) % (2 * PI) - PI
    s["neck"][2] += clamp(yaw, -0.6, 0.6)

def head(s): return Vector(s["loc"]) + Vector((0, 0, 4.6 * s["scale"]))

# ---------------------------------------------------------------- the story
CAFE = {"Narrator": (197.0, -3.2, PI), "Kid1": (192.8, -3.2, PI), "Kid2": (197.8, 3.2, 0.0), "Sister": (193.6, 3.2, 0.0), "Kid3": (202.0, 3.2, 0.0)}  # >=4.2 apart: no merged bodies
CLASS = {"Kid1": (116, -1.9), "Narrator": (120, -1.9), "Kid2": (124, -1.9), "Sister": (116, -6.3), "Kid3": (124, -6.3)}
CLASS_AM = {"Kid1": (116, -1.9), "Narrator": (120, -1.9), "NewKid": (124, -1.9), "Sister": (116, -6.3), "Kid2": (124, -6.3)}
NK_SEAT = (201.2, -3.2)

def story(t, where, st, P):
    S = st
    # ------------------------------------------------ kitchen: baby with a bottle of cola
    if where == "kitchen":
        b = S["Sister"]; sit(b, -55.0, -3.4, 0.0, z=1.08); b["scale"] = 0.55
        drink(b, 0.85, 0.0); b["face"] = "kawaii"; b["shL"] = [-0.9, 0, -0.2]
        b["neck"][2] += 0.08 * math.sin(t * 3)
        R.set("babybottle", (0, -0.1, -1.75))
    else:
        R.set("babybottle", (0, 0, -500))
    # ------------------------------------------------ pool: kids stuck in cola
    if where == "pool":
        for i, (n, x, y, rz, face) in enumerate((("Kid1", -3.2, -40.0, PI - 0.3, "worried"), ("Kid2", 1.2, -41.8, PI + 0.2, "tongue"),
                                                 ("Kid3", 4.4, -38.8, PI + 0.5, "terrified"))):
            s = S[n]; stand(s, x, y, rz); s["face"] = face
            s["shR"] = [-2.7, 0, 0.2]; s["shL"] = [-0.4, 0, -0.3]; s["hipR"] = -0.5; s["hipL"] = 0.3
            if n == "Kid1":
                tug = abs(math.sin((t - 8.2) * 5.0)) * ss(9.6, 10.1, t)
                s["loc"][2] += 0.12 * tug; s["neck"][0] += 0.15 * tug; s["shL"] = [-1.2 * tug - 0.4, 0, -0.5]
                if t > 10.1: s["face"] = "crying"
            shiver(s, t, i, 0.01)
    # ------------------------------------------------ dining room
    if where == "dining":
        M, D, N, G, GM = S["Mom"], S["Dad"], S["Narrator"], S["Grandpa"], S["Grandma"]
        sit(M, -6, 0, PI / 2); sit(D, 6, 0, -PI / 2); sit(N, -2, -3.2, PI); sit(G, -2, 3.2, 0.0)
        for i, n in enumerate(("Mom", "Dad", "Narrator", "Grandpa")): idle(S[n], t, i)
        M["face"] = "smile"; D["face"] = "neutral"; N["face"] = "neutral"; G["face"] = "stern"
        # Mom: one extra spoon, for flavor
        if 13.4 <= t < 15.7:
            k = ss(13.6, 14.1, t)
            M["shR"] = [lerp(-1.3, -1.6, k), 0, lerp(0, 0.35, k)]
            M["shR"][0] += 0.08 * math.sin(t * 12) * ss(14.6, 14.8, t)
            M["face"] = "cheeky" if t > 14.9 else "neutral"
            if t > 15.15: M["neck"][2] += 0.25 * ss(15.15, 15.4, t)
        # Narrator drinks: should throw it up... but eh, fair enough
        if 15.7 <= t < 19.3:
            R.set("narr_can", (0, -0.1, -1.75))
            k = ss(15.8, 16.4, t) * (1 - ss(18.9, 19.3, t)); drink(N, k, 0.45)
            N["face"] = "squint" if t < 17.0 else ("shocked" if t < 18.4 else "smile")
            if 17.0 <= t < 18.4: shiver(N, t, 2.0, 0.03)
        elif 19.3 <= t < 21.7:
            R.set("narr_can", (0, -0.1, -1.75))
            k = ss(19.9, 20.3, t)
            N["shR"] = [lerp(-1.3, -0.9, k), 0, lerp(0, -0.55, k)]; N["shL"] = [lerp(-1.3, -0.9, k), 0, lerp(0, 0.55, k)]
            N["neck"][2] += 0.2 * k; N["face"] = "neutral" if t < 20.8 else "smile"
            N["neck"][0] -= 0.12 * pulse(t, 20.85, 0.3)
        else:
            R.set("narr_can", (0, 0, -500))
        # Dad: 25 years off, two-liters are a better deal
        if 21.7 <= t < 24.5:
            D["face"] = "worried"; D["neck"][0] -= 0.1
        if 24.5 <= t < 27.3:
            R.set("dad_bottle", (0, -0.1, -1.75))
            k = ss(24.9, 25.4, t) * (1 - ss(26.6, 26.85, t)); drink(D, k, 0.55); D["shR"][2] += 0.3 * k
            D["face"] = "squint" if t < 26.6 else "zany"
            D["neck"][0] += 0.04 * math.sin(t * 30) * k
            if t >= 26.86: D["neck"][0] -= 0.3 * pulse(t, 26.86, 0.4); D["loc"][2] += 0.15 * pulse(t, 26.86, 0.4)
        else:
            R.set("dad_bottle", (0, 0, -500))
        # High five that breaks Grandpa's wrist
        if 27.3 <= t < 30.9:
            stand(N, 3.25, -6.6, PI / 2 + 0.35); stand(G, 5.65, -6.6, -PI / 2 - 0.35)
            k = ss(29.4, 30.05, t)
            N["shL"] = [lerp(0, -2.45, k), 0, 0]; G["shR"] = [lerp(0, -2.45, k), 0, 0]
            N["face"] = "smile"; G["face"] = "smile"
            if t >= 30.12:
                d = ss(30.12, 30.3, t)
                G["shR"] = [lerp(-2.45, -0.25, d), 0, 0.35 * d]; G["face"] = "terrified" if t < 30.5 else "crying"
                N["face"] = "shocked"; N["shL"] = [-2.45 + 0.4 * d, 0, 0]
                shiver(G, t, 5.0, 0.03)
        # Grandma breaks her hip... sitting down
        if t >= 30.9:
            k = ss(31.3, 32.4, t)
            GM.update(loc=[7.6, lerp(3.6, 5.0, k), 0], rot=[0, 0, 0], hipR=-PI / 2 * k, hipL=-PI / 2 * k,
                      shR=[-0.4 * k, 0, 0.1], shL=[-0.4 * k, 0, -0.1], vis=True)
            GM["face"] = "smile" if t < 32.45 else ("dizzy" if t < 33.0 else "crying")
            if t >= 32.45: GM["rot"][1] = 0.38 * ss(32.45, 32.6, t); GM["loc"][0] += 0.4 * ss(32.45, 32.6, t)
        # Dad's stomach, from across town
        if t >= 57.7:
            D["face"] = "worried"; D["shR"] = [-0.5, 0, 0.5]; D["shL"] = [-0.5, 0, -0.5]
            r = pulse(t, 57.85, 0.9)
            D["loc"][0] += 0.08 * math.sin(t * 60) * r; D["neck"][0] -= 0.15 * r
            G["vis"] = False; GM["vis"] = False
        if t < 30.9 or t >= 57.7: GM["vis"] = False
    # ------------------------------------------------ the yacht
    if where == "sea":
        F = S["Fairy"]
        if t < 60:
            sit(F, 306.5, -0.4, 0.0, z=1.75); F["shL"] = [-2.9, 0, -0.5]; F["shR"] = [-0.9, 0, 0.3]; F["face"] = "hearts"
            F["shR"][0] -= 1.4 * pulse(t, 35.6, 0.6)
            idle(F, t, 7)
        elif t < 70:
            sit(F, 306.5, -0.4, 0.0, z=1.75); F["shR"] = [-1.35, 0, 0.45]; F["shL"] = [-0.6, 0, 0]; F["neck"][0] -= 0.25
            F["face"] = "smile" if t < 64.7 else ("shocked" if t < 65.3 else "crying")
            if t >= 64.65: F["shR"] = [-1.35 + 0.6 * ss(64.65, 64.8, t), 0, 0.45]; F["neck"][0] -= 0.15 * ss(64.7, 65.0, t)
        else:
            ph = t * 2 * PI * 1.8
            stand(F, 302.5, -0.5, 0.2 * math.sin(ph / 2), z=2.65); F["face"] = "zany"
            F["shR"] = [-2.9 + 0.4 * math.sin(ph), 0, 0.3]; F["shL"] = [-2.9 - 0.4 * math.sin(ph), 0, -0.3]
            F["loc"][2] += 0.15 * abs(math.sin(ph)); F["hipR"] = 0.3 * math.sin(ph); F["hipL"] = -0.3 * math.sin(ph)
        held = where == "sea" and 60 < t < 64.72
        R.set("fairy_phone", (0, -0.1, -1.75) if held else (0, 0, -500))
        if 64.72 <= t < 65.8:
            k = clamp((t - 64.72) / 0.6); p = vlerp((308.0, -1.6, 4.6), (309.5, -5.5, 0.05), k); p.z = lerp(4.6, 0.05, k * k)
            R.set("fall_phone", p if k < 1 else (0, 0, -500)); R.set("fall_phone.rot", (k * 6, k * 3, 0))
            sp = ss(65.3, 65.5, t); R.set("splashring", (309.5, -5.5, 0.05) if t >= 65.3 else (0, 0, -500)); R.set("splashring.scale", (1 + 3 * sp, 1 + 3 * sp, 1))
        else:
            R.set("fall_phone", (0, 0, -500)); R.set("splashring", (0, 0, -500))
    else:
        R.set("fairy_phone", (0, 0, -500)); R.set("fall_phone", (0, 0, -500)); R.set("splashring", (0, 0, -500))
    R.set("yacht2", (334, 26, 0) if (where == "sea" and t > 80) else (0, 0, -500))
    # ------------------------------------------------ the classroom
    if where == "class":
        seats = CLASS if t < 60 else CLASS_AM
        for i, (n, (x, y)) in enumerate(seats.items()):
            s = S[n]; sit(s, x, y, PI); idle(s, t, i); s["face"] = "neutral"
        P_ = S["Principal"]; stand(P_, 127.6, 4.4, -0.35); P_["face"] = "talk" if int(t / 0.18) % 2 and 38.7 < t < 40.2 else "stern"
        if t < 60:
            if t >= 38.6: P_["shR"] = [-2.6, 0, 0.6] if t < 40.3 else [-1.0, 0, 0.3]
            if t >= 40.3:
                for n, f in (("Narrator", "worried"), ("Kid1", "squint"), ("Kid2", "worried"), ("Kid3", "blank"), ("Sister", "worried")): S[n]["face"] = f
                S["Narrator"]["neck"][0] -= 0.25 * ss(40.6, 41.0, t)
        else:
            P_["vis"] = False
            NK = S["NewKid"]; NK["face"] = "smile"
            for n in seats: S[n]["face"] = "neutral" if n != "NewKid" else S[n]["face"]
            if 76.1 <= t < 78.8:
                c = (t - 76.1) * 2 * PI * 1.6
                NK["shR"] = [-1.05 + 0.08 * math.sin(c), 0, 0.42 + 0.08 * math.cos(c)]; NK["neck"][0] -= 0.15
                R.set("kid_spoon", (0, -0.1, -1.75)); NK["face"] = "cheeky" if t > 77.9 else "smile"
            else:
                R.set("kid_spoon", (0, 0, -500))
            if t >= 78.8: NK["face"] = "laughbig"; NK["neck"][0] += 0.08
            R.set("class_cup", (125.15, 0.05, 3.25))
    else:
        R.set("kid_spoon", (0, 0, -500)); R.set("class_cup", (0, 0, -500))
    # ------------------------------------------------ the cafeteria
    if where == "cafe":
        for i, (n, (x, y, rz)) in enumerate(CAFE.items()):
            s = S[n]; sit(s, x, y, rz); idle(s, t, i); s["face"] = "neutral"
        NK, LL, PR = S["NewKid"], S["LunchLady"], S["Principal"]
        # new kid walks in and sits next to me
        if t < 44.6:
            walk(NK, t, 42.2, 44.0, (206.5, -7.5, 0), (201.2, -5.2, 0), PI * 0.75)
            if t >= 44.0:
                k = ss(44.0, 44.6, t); NK["loc"] = [201.2, lerp(-5.2, -3.2, k), 0]; NK["rot"][2] = PI
                NK["hipR"] = NK["hipL"] = -PI / 2 * k
        else:
            sit(NK, *NK_SEAT, PI)
        NK["face"] = "smile"
        S["Narrator"]["face"] = "neutral" if t < 44 else "worried"
        if t >= 43.5: look_at(S["Narrator"], (201.2, -3.2, 4.6))
        stand(LL, 191.5, -7.0, PI); LL["face"] = "neutral"
        # the clear bottle
        bottle = 45.4 <= t < 62.9 and t < 65.8
        if bottle:
            NK["shR"] = [-1.45, 0, 0.35]
            if t >= 59.4:
                k = ss(59.5, 60.1, t) * (1 - ss(60.5, 60.9, t)); drink(NK, k, 0.3)
            R.set("bottle", (0, -0.1, -1.75))
        else:
            R.set("bottle", (0, 0, -500))
        R.set("bottle_cap", (0, 0, 0.9 + 3.0 * ss(46.15, 46.5, t)) if t < 46.5 else (0, 0, -500))
        # ghost coke?
        if t >= 47.0:
            for n in ("Kid1", "Kid2", "Kid3", "Sister", "Narrator"):
                if not (49.7 <= t < 52.3 and n in ("Kid2", "Sister")): look_at(S[n], (202.7, -1.7, 3.6))
        if 49.7 <= t < 52.3:
            S["Kid2"]["face"] = "talk" if (int(t / 0.16) % 2 and 50.7 < t < 52.0) else "terrified"
            S["Sister"]["face"] = "terrified"; S["Kid2"]["neck"][2] += 0.1; S["Sister"]["neck"][2] -= 0.1
            S["Kid2"]["rot"][2] -= 0.45; S["Sister"]["rot"][2] += 0.45; shiver(S["Kid2"], t, 3, 0.02)
        # lunch lady drops her tray
        if 52.3 <= t:
            LL["shR"] = [-1.45, 0, 0.3]; LL["shL"] = [-1.45, 0, -0.3]; LL["face"] = "neutral"
            if t < 53.1: R.set("lady_tray", (191.5, -5.3, 3.45)); R.set("lady_tray.rot", (0, 0, 0))
            else:
                k = clamp((t - 53.1) / 0.45)
                R.set("lady_tray", (191.5, lerp(-5.3, -4.7, k), lerp(3.45, 0.06, k * k))); R.set("lady_tray.rot", (0.6 * (1 - k), 0.9 * k * (1 - k), 0.3 * k))
                LL["face"] = "shocked"; LL["shR"] = [-1.0, 0, 0.6]; LL["shL"] = [-1.0, 0, -0.6]
        else:
            R.set("lady_tray", (0, 0, -500))
        # frozen room
        if t >= 55.6:
            for n, f in (("Kid1", "shocked"), ("Kid2", "shocked"), ("Kid3", "terrified"), ("Sister", "shocked"), ("Narrator", "blank")): S[n]["face"] = f
            LL["face"] = "shocked"
        # the smile: all of his teeth
        if t >= 60.5: NK["face"] = "grin"
        if 61.2 <= t < 62.9:
            sp = pulse(t, 61.9, 0.9)
            R.set("sparkle", (202.05, -2.42, 4.55)); R.set("sparkle.scale", (sp, sp, sp)); R.set("sparkle.rot", (0, t * 3, 0))
        else:
            R.set("sparkle", (0, 0, -500))
        # the principal: "Drink."
        if t >= 65.8:
            walk(PR, t, 65.9, 67.2, (211.5, -5.8, 0), (203.9, -5.6, 0), -PI / 2); PR["face"] = "stern"
            if t >= 67.0:
                PR["shR"] = [-1.45 * ss(67.0, 67.5, t), 0, 0.2]; R.set("prin_can", (0, -0.1, -1.75))
            else:
                R.set("prin_can", (0, 0, -500))
            if t >= 68.4: PR["face"] = "smug"; PR["neck"][0] -= 0.12
            if t >= 69.5: PR["shR"] = [-0.3, 0, 0.1]; R.set("prin_can", (0, 0, -500))
            look_at(PR, (201.2, -3.2, 4.6)); look_at(NK, (203.9, -5.6, 4.6))
            NK["face"] = "worried"
            for n in ("Kid1", "Kid2", "Kid3", "Sister", "Narrator"): look_at(S[n], (203.9, -5.6, 4.6))
        else:
            R.set("prin_can", (0, 0, -500)); PR["vis"] = False
        # one... two... ten cans
        if t >= 69.5:
            NK["neck"][2] = 0.0
            ph = ((t - 69.5) / 0.45) % 1.0 if t < 72.1 else 0
            if t < 72.1:
                R.set("kid_can", (0, -0.1, -1.75)); drink(NK, math.sin(ph * PI), 0.4)
            else:
                R.set("kid_can", (0, 0, -500))
            NK["face"] = "squint" if t < 71.4 else "shocked"
        else:
            R.set("kid_can", (0, 0, -500))
        if t >= 71.4:
            NK["neck"][2] = (t - 71.4) * 2 * PI * 1.3; NK["face"] = "derp" if int(t * 3) % 2 else "dizzy"
        n_cans = 0 if t < 70.14 else 1 if t < 71.0 else min(10, 2 + int((t - 71.42) / 0.075)) if t >= 71.42 else 2
        for i in range(10):
            row, col = (0, i) if i < 4 else (1, i - 4) if i < 7 else (2, i - 7) if i < 9 else (3, 0)
            nrow = (4, 3, 2, 1)[row]
            pos = (201.75 + (col - (nrow - 1) / 2) * 0.6 + 0.5, -1.25, 3.25 + row * 0.74)
            R.set(f"stack{i}", pos if i < n_cans else (0, 0, -500))
    else:
        R.set("bottle", (0, 0, -500)); R.set("lady_tray", (0, 0, -500)); R.set("sparkle", (0, 0, -500))
        R.set("prin_can", (0, 0, -500)); R.set("kid_can", (0, 0, -500))
        for i in range(10): R.set(f"stack{i}", (0, 0, -500))
    # ------------------------------------------------ the street: fire truck sprays cola, fire gets bigger
    fire_on = where == "street" and 5.0 <= t < 8.2
    grow = 1.0 + 1.3 * ss(7.3, 7.6, t)
    for i in range(len(P["flames"])):
        if fire_on:
            w = 1 + 0.12 * noise1(t * 3, i)
            R.set(f"flame{i}", (0.7 * grow, 0.7 * grow, 0.7 * grow * w))
        else:
            R.set(f"flame{i}", (0, 0, 0))
    a, b = P["nozzle"], P["window_fire"]
    for i in range(len(P["spray"])):
        if fire_on:
            k = ((t * 1.6) + i / len(P["spray"])) % 1.0
            p = a.lerp(b, k); p.z += 3.0 * math.sin(k * PI)
            R.set(f"spray{i}", p)
        else:
            R.set(f"spray{i}", (0, 0, -500))
    R.set("fire", (1500 * grow * (0.8 + 0.2 * noise1(t * 4, 1))) if fire_on else 0)
    # Grandma/house props on the dining table
    for i, (p, sp, loc) in enumerate(P["piles"]):
        on = where == "dining" and i < 10 and t >= 12.14 + i * 0.1
        R.set(f"pile{i}", loc if on else (0, 0, -500)); R.set(f"pspoon{i}", loc + Vector((0.18, 0, 0.06)) if on else (0, 0, -500))
    # Mom's spoon: hovers, dips in, stirs
    g = Vector((-4.3, -1.2, 3.32))
    if t < 14.2: ms = g + Vector((0.35, -0.2, 1.1))
    elif t < 14.6: ms = (g + Vector((0.35, -0.2, 1.1))).lerp(g + Vector((0, 0, 0.75)), ss(14.2, 14.6, t))
    else:
        c = (t - 14.6) * 2 * PI * 1.8; ms = g + Vector((0.11 * math.cos(c), 0.11 * math.sin(c), 0.75))
    R.set("mom_spoon", ms if where == "dining" else (0, 0, -500))

def flush(st):
    for n in CAST:
        s = st[n]
        R.set(n + ".loc", s["loc"] if s["vis"] else (0, 0, -500)); R.set(n + ".rot", s["rot"]); R.set(n + ".scale", (s["scale"],) * 3)
        R.set(n + ".neck", s["neck"]); R.set(n + ".shR", s["shR"]); R.set(n + ".shL", s["shL"])
        R.set(n + ".hipR", (s["hipR"],)); R.set(n + ".hipL", (s["hipL"],))
        R.set(n + ".face", face_offset(s["face"]))

# ---------------------------------------------------------------- lighting
def lights(t, where, P):
    sun = dict(street=3.2, pool=3.4, sea=4.0, dining=1.0).get(where, 0.0)
    R.set("sun", sun); R.set("suncol", srgb((255, 214, 170) if where == "sea" else (255, 168, 110)))
    R.set("world", dict(street=0.9, pool=0.9, sea=0.55, dining=0.15, kitchen=0.12, cafe=0.1, **{"class": 0.12})[where])
    R.set("worldmix", 1.0 if where == "sea" else 0.0)
    g = ss(47.0, 48.6, t) if t < 49.7 else (0.35 if t < 62.9 else 0.0)
    R.set("glow", 350 * g); R.set("bottle_emit", 1.5 * g)
    if 71.4 <= t < 73.6:
        h = (t * 1.2) % 1.0; R.set("rainbow", 2500); R.set("rainbowcol", colorsys.hsv_to_rgb(h, 1, 1))
    else:
        R.set("rainbow", 0); R.set("rainbowcol", (1, 0, 0))
    R.set("evil", 900 if 68.4 <= t < 69.5 else 0)
    on = 0.0 if t >= 55.0 else 1.0
    R.set("vend_emit", 3.0 * on); R.set("vend_l", 300 * on)
    R.set("plug", (0, 0.9 * ss(54.7, 54.95, t), -0.9 * ss(54.95, 55.3, t)))

# ---------------------------------------------------------------- camera
def cu(h, rz, dist=4.8, ang=0.25, dz=0.2):
    f = Vector((math.sin(rz), -math.cos(rz), 0)); f.rotate(Euler((0, 0, ang)))
    return h + f * dist + Vector((0, 0, dz)), h + Vector((0, 0, -0.05))

def C_(pos, rz, dist=4.8, ang=0.25, dz=0.2, lens=35, push=1.12, shake=0.006, fstop=2.8, roll=0.0, spikes=(), zoom=None):
    h = Vector(pos) + Vector((0, 0, 4.6))
    def f(t, u):
        l, g = cu(h, rz, dist, ang, dz); L = lens * (zoom(t) if zoom else 1)
        cam_look(t, u, l, g, L, push, shake, fstop, roll=roll, spikes=spikes)
    return f

def L_(loc, tgt, lens, push=1.08, shake=0.005, fstop=5.6, roll=0.0, spikes=(), focus=None, zoom=None, move=None):
    def f(t, u):
        l = Vector(loc) if move is None else vlerp(loc, move[0], smoothstep(u / move[1]))
        cam_look(t, u, l, tgt, lens * (zoom(t) if zoom else 1), push, shake, fstop, roll=roll, spikes=spikes, focus=focus)
    return f

def snap(t0, amt=0.7, d=0.08): return lambda t: 1 + amt * ss(t0, t0 + d, t)

TOWN = ((24, 4, 18), (-26, 56, 24))
SHOTS = [  # (start, set, camera)
    (0.00, "street", L_(TOWN[0], TOWN[1], 20, 1.07, 0.004, 11, move=((19, 10, 17), 3.5))),
    (3.50, "kitchen", L_((-54.6, -6.0, 6.2), (-55.0, -3.4, 3.4), 36, 1.12, 0.005, 4.0)),
    (5.00, "street", L_((-16, 34, 7.5), (-32, 12, 5.5), 22, 1.10, 0.006, 8)),
    (6.70, "street", L_((-21, 30, 6.5), (-34, 8, 7.0), 26, 1.12, 0.008, 8, spikes=((7.33, 0.04, 0.4),), zoom=snap(7.33, 0.5))),
    (8.20, "pool", L_((7.5, -29.5, 9.5), (0.6, -40.6, 3.4), 26, 1.08, 0.005, 8, spikes=((10.15, 0.02, 0.3),))),
    (11.30, "dining", lambda t, u: cam_look(t, u, (0.6, -2.4, 7.0), (0, -1.1, 2.9), 30, 1.10, 0.004, 8, roll=0.12 * u)),
    (13.40, "dining", C_((-6, 0, 0), PI / 2, 4.6, 0.55, 0.3, lens=32, push=1.10)),
    (15.70, "dining", C_((-2, -3.2, 0), PI, 4.6, 0.3, 0.3, lens=34, push=1.10)),
    (19.30, "dining", C_((-2, -3.2, 0), PI, 4.2, -0.15, 0.2, lens=36, push=1.06, spikes=((20.85, 0.012, 0.2),))),
    (21.70, "dining", C_((6, 0, 0), -PI / 2, 4.4, 0.3, 0.2, lens=36, push=1.12)),
    (24.50, "dining", C_((6, 0, 0), -PI / 2, 5.0, 0.6, 0.1, lens=30, push=1.10, spikes=((26.86, 0.035, 0.4),))),
    (27.30, "dining", L_((4.45, 1.2, 8.6), (4.45, -6.6, 3.8), 22, 1.06, 0.005, 4.0, spikes=((30.12, 0.03, 0.3),))),
    (30.90, "dining", L_((3.4, 1.4, 5.8), (7.5, 4.6, 3.8), 30, 1.06, 0.005, 4.0, spikes=((32.45, 0.045, 0.4),))),
    (33.20, "sea", L_((293, -14, 7.5), (305, -0.5, 4.5), 30, 1.08, 0.005, 8, spikes=((35.66, 0.015, 0.3),))),
    (36.30, "class", L_((120, -9.2, 10.3), (120, 5.0, 2.5), 18, 1.06, 0.004, 8)),
    (38.60, "class", C_((127.6, 4.4, 0), -0.35, 4.6, 0.2, 0.0, lens=34, push=1.10)),
    (40.30, "class", L_((119.0, 4.8, 4.5), (120, -1.9, 4.4), 30, 1.08, 0.005, 2.8)),
    (42.00, "cafe", L_((193.5, -10.6, 9.0), (200, -2.0, 3.2), 20, 1.06, 0.004, 8)),
    (45.40, "cafe", L_((199.8, 0.8, 5.2), (202.2, -2.2, 3.9), 30, 1.10, 0.005, 2.8)),
    (47.00, "cafe", L_((203.8, 0.4, 5.0), (202.2, -2.4, 4.1), 34, 1.08, 0.004, 2.0)),
    (49.70, "cafe", L_((195.7, -3.0, 6.8), (195.7, 3.2, 4.6), 18, 1.08, 0.006, 6.0)),
    (52.30, "cafe", L_((190.0, -1.4, 5.4), (191.5, -6.6, 3.8), 26, 1.08, 0.006, 4.0, spikes=((53.1, 0.03, 0.35),))),
    (54.10, "cafe", L_((214.0, -3.6, 4.2), (211.8, -10.6, 2.2), 24, 1.10, 0.005, 4.0)),
    (55.60, "cafe", L_((206, 10.4, 8.6), (199.5, -2.5, 3.4), 20, 1.05, 0.004, 8)),
    (57.70, "dining", C_((6, 0, 0), -PI / 2, 5.0, 0.25, -0.4, lens=30, push=1.10, spikes=((57.85, 0.02, 0.6),))),
    (59.40, "cafe", C_(NK_SEAT + (0,), PI, 4.2, -0.3, 0.2, lens=36, push=1.10)),
    (61.20, "cafe", C_(NK_SEAT + (0,), PI, 3.4, -0.1, 0.0, lens=34, push=1.04, spikes=((61.92, 0.04, 0.4),), zoom=snap(61.92, 0.6))),
    (62.90, "sea", L_((300.5, -10.5, 6.8), (307.5, -1.8, 4.4), 30, 1.10, 0.006, 4.0, spikes=((65.36, 0.02, 0.4),))),
    (65.80, "cafe", L_((208.5, 2.5, 5.5), (205.5, -5.0, 4.3), 22, 1.06, 0.005, 4.0)),
    (68.40, "cafe", L_((201.6, -4.3, 3.8), (203.9, -5.6, 4.9), 30, 1.25, 0.015, 2.8, roll=0.14, spikes=((68.86, 0.03, 0.5),))),
    (69.50, "cafe", L_((203.4, 1.6, 5.6), (201.7, -2.0, 3.8), 28, 1.08, 0.006, 4.0)),
    (71.40, "cafe", C_(NK_SEAT + (0,), PI, 5.6, 0.1, 0.3, lens=30, push=1.15, shake=0.012, spikes=((72.83, 0.04, 0.4),))),
    (73.60, "class", L_((120, -9.2, 10.3), (121, 5.0, 2.5), 18, 1.06, 0.004, 8)),
    (76.10, "class", L_((126.6, 2.6, 6.2), (124.8, -0.6, 3.6), 30, 1.08, 0.005, 2.8)),
    (78.80, "class", C_((124, -1.9, 0), PI, 4.0, 0.2, 0.2, lens=36, push=1.10, spikes=((81.2, 0.02, 0.4),))),
    (81.80, "sea", L_((288, -18, 9), (312, 8, 4.0), 24, 1.08, 0.005, 11)),
    (83.80, "street", L_((19, 10, 17), TOWN[1], 20, 1.04, 0.004, 11, move=(TOWN[0], 2.7))),
]

# ---------------------------------------------------------------- registration + bake
def register(P, C, cam):
    for n in CAST:
        c = C[n]
        R.reg(n + ".loc", c.root, "location", [0, 0, -500]); R.reg(n + ".rot", c.root, "rotation_euler", [0, 0, 0])
        R.reg(n + ".scale", c.root, "scale", [1, 1, 1])
        R.reg(n + ".neck", c.neck, "rotation_euler", [0, 0, 0])
        R.reg(n + ".shR", c.shR, "rotation_euler", [0, 0, 0]); R.reg(n + ".shL", c.shL, "rotation_euler", [0, 0, 0])
        R.reg(n + ".hipR", c.hipR, "rotation_euler", [0], idx=[0]); R.reg(n + ".hipL", c.hipL, "rotation_euler", [0], idx=[0])
        R.reg(n + ".face", c.face_nt, 'nodes["Mapping"].inputs[1].default_value', [0, 0], "CONSTANT")
    held = dict(babybottle=P["babybottle"], narr_can=P["narr_can"], dad_bottle=P["dad_bottle"], bottle=P["bottle"], kid_can=P["kid_can"],
                kid_spoon=P["kid_spoon"], prin_can=P["prin_can"], fairy_phone=P["fairy_phone"])
    for k, o in held.items(): R.reg(k, o, "location", [0, 0, -500], "CONSTANT")
    R.reg("bottle_cap", P["bottle_cap"], "location", [0, 0, 0.9])
    for k, o in dict(fall_phone=P["fall_phone"], splashring=P["splashring"], lady_tray=P["lady_tray"], sparkle=P["sparkle"],
                     class_cup=P["class_cup"], mom_spoon=P["mom_spoon"], yacht2=P["yacht2"]).items():
        R.reg(k, o, "location", [0, 0, -500])
    R.reg("fall_phone.rot", P["fall_phone"], "rotation_euler", [0, 0, 0]); R.reg("splashring.scale", P["splashring"], "scale", [1, 1, 1])
    R.reg("lady_tray.rot", P["lady_tray"], "rotation_euler", [0, 0, 0])
    R.reg("sparkle.scale", P["sparkle"], "scale", [1, 1, 1]); R.reg("sparkle.rot", P["sparkle"], "rotation_euler", [0, 0, 0])
    for i, o in enumerate(P["cafe_cans"]): R.reg(f"stack{i}", o, "location", [0, 0, -500], "CONSTANT")
    for i, o in enumerate(P["flames"]): R.reg(f"flame{i}", o, "scale", [0, 0, 0])
    for i, o in enumerate(P["spray"]): R.reg(f"spray{i}", o, "location", [0, 0, -500])
    for i, (p, sp, loc) in enumerate(P["piles"]):
        R.reg(f"pile{i}", p, "location", [0, 0, -500], "CONSTANT"); R.reg(f"pspoon{i}", sp, "location", [0, 0, -500], "CONSTANT")
    R.reg("plug", P["vend_plug"], "location", list(P["vend_plug"].location)); P["vend_plug_base"] = Vector(P["vend_plug"].location)
    for k in ("sun", "fire", "glow", "rainbow", "evil", "vend_l"):
        R.reg(k, P[k].data, "energy", [0])
    R.reg("suncol", P["sun"].data, "color", [1, 1, 1]); R.reg("rainbowcol", P["rainbow"].data, "color", [1, 0, 0])
    bi = emit_index(P["bottle_m"]); R.reg("bottle_emit", P["bottle_m"].node_tree, f'nodes["Principled BSDF"].inputs[{bi}].default_value', [0])
    vi = emit_index(P["vend_m"]); R.reg("vend_emit", P["vend_m"].node_tree, f'nodes["Principled BSDF"].inputs[{vi}].default_value', [3])
    wn = P["world"].node_tree
    R.reg("world", wn, 'nodes["Background"].inputs[1].default_value', [1.0]); R.reg("worldmix", wn, 'nodes["Mix"].inputs[0].default_value', [0.0])
    R.reg("cam.loc", cam, "location", [0, 0, 0]); R.reg("cam.rot", cam, "rotation_euler", [0, 0, 0])
    R.reg("cam.lens", cam.data, "lens", [35]); R.reg("cam.focus", cam.data, "dof.focus_distance", [5])
    R.reg("cam.fstop", cam.data, "dof.aperture_fstop", [4])

def animate(P, C, cam):
    register(P, C, cam)
    base = P["vend_plug_base"]
    for f in range(NF):
        t = f / FPS
        si = max(i for i, s in enumerate(SHOTS) if s[0] <= t + 1e-6)
        start, where, camf = SHOTS[si]
        R.begin()
        st = {n: blank() for n in CAST}
        story(t, where, st, P)
        lights(t, where, P)
        pl = R.cur["plug"]; R.set("plug", (base.x + pl[0], base.y + pl[1], base.z + pl[2]))
        camf(t, t - start)
        flush(st)
        R.end()
    R.write()
    return [(round(s[0] * FPS) + 1, s[1]) for s in SHOTS]
