"""Coke Town: sets and props. Reuses the engine (sets.make_char, house, dining room, kitchen) and adds
the water tower, fire truck, pool, classroom, cafeteria and yacht.
Set origins: street/house/dining = 0,0 | pool = (0,-40) | kitchen = (-60,0) | classroom = (120,0) | cafeteria = (200,0) | sea = (300,0)"""
import bpy, math, random
from mathutils import Vector
import bmesh
from lib import *
import sets
from fx import flame
from sets import tiled, emissive, chair, house_box, PI, SKIN

CAST = ["Narrator", "Dad", "Mom", "Sister", "Grandpa", "Grandma", "NewKid", "Principal", "LunchLady", "Fairy", "Kid1", "Kid2", "Kid3"]

def hide(o): o.location = (0, 0, -500); return o

# ================================================================ props
def can(name, parent=None):
    e = empty(name, parent=parent)
    red = mat("CanRed", (205, 20, 28), 0.3); sil = mat("CanSilver", (205, 205, 212), 0.2); wht = mat("CanWhite", (245, 245, 245), 0.35)
    cyl(name + "_b", 0.28, 0.72, (0, 0, 0), red, 20).parent = e
    cyl(name + "_w", 0.287, 0.1, (0, 0, -0.06), wht, 20).parent = e
    cyl(name + "_t", 0.25, 0.06, (0, 0, 0.38), sil, 20).parent = e
    cyl(name + "_bt", 0.25, 0.06, (0, 0, -0.38), sil, 20).parent = e
    return e

def two_liter(name):
    e = empty(name)
    cola = mat("ColaGlass", (70, 30, 14), 0.08); lab = mat("CanRed", (205, 20, 28), 0.3)
    cyl(name + "_b", 0.42, 1.5, (0, 0, 0), cola, 20).parent = e
    cyl(name + "_l", 0.43, 0.42, (0, 0, 0.05), lab, 20).parent = e
    cone(name + "_n", 0.42, 0.14, 0.45, (0, 0, 0.97), cola, 20).parent = e
    cyl(name + "_c", 0.15, 0.14, (0, 0, 1.25), mat("CapRed", (220, 30, 30), 0.4), 16).parent = e
    return e

def clear_bottle(name):
    e = empty(name)
    gl = mat("ClearWater", (200, 235, 255), 0.05, emit=(190, 230, 255), emit_strength=0.0, alpha=0.55)
    try: gl.surface_render_method = "BLENDED"
    except Exception: pass
    cyl(name + "_b", 0.28, 1.05, (0, 0, 0), gl, 20).parent = e
    cone(name + "_n", 0.28, 0.11, 0.32, (0, 0, 0.68), gl, 20).parent = e
    cap = cyl(name + "_c", 0.12, 0.12, (0, 0, 0.9), mat("CapWhite", (240, 240, 240), 0.4), 16); cap.parent = e
    return e, gl, cap

def spoon(name):
    e = empty(name); s = mat("Steel", (210, 210, 216), 0.18)
    box(name + "_h", (0.06, 0.04, 0.9), (0, 0, 0.2), s, e)
    sphere(name + "_bowl", 0.11, (0, 0, -0.3), (1, 0.45, 1.4), s).parent = e
    return e

def sugar_pile(name, loc):
    return cone(name, 0.2, 0.02, 0.16, loc, mat("Sugar", (250, 250, 250), 0.9, emit=(255, 255, 255), emit_strength=0.08), 12)

def phone(name):
    e = empty(name)
    box(name + "_b", (0.4, 0.06, 0.72), (0, 0, 0), mat("PhoneBlack", (20, 20, 24), 0.2), e, bevel=0.03)
    box(name + "_s", (0.34, 0.07, 0.62), (0, -0.005, 0), emissive("PhoneScreen", (120, 200, 255), 2.0), e)
    return e

def tray(name):
    e = empty(name)
    box(name + "_t", (1.6, 1.1, 0.08), (0, 0, 0), mat("TrayGrey", (150, 160, 170), 0.4), e, bevel=0.03)
    sphere(name + "_m", 0.28, (-0.4, 0, 0.12), (1, 1, 0.5), mat("Mash", (240, 226, 172), 0.6)).parent = e
    box(name + "_p", (0.55, 0.4, 0.12), (0.35, 0.1, 0.1), mat("Pizza", (230, 170, 60), 0.6), e, bevel=0.04)
    c = can(name + "_can"); c.parent = e; c.location = (0.45, -0.3, 0.4); c.scale = (0.8, 0.8, 0.8)
    return e

def sparkle(name):
    e = empty(name); m = emissive("Sparkle", (255, 255, 240), 40)
    for rz in (0, PI / 2):
        o = box(name + f"_{rz}", (0.05, 0.02, 0.7), (0, 0, 0), m, e); o.rotation_euler = (0, rz, 0)
    for rz in (PI / 4, -PI / 4):
        o = box(name + f"_d{rz}", (0.03, 0.02, 0.35), (0, 0, 0), m, e); o.rotation_euler = (0, rz, 0)
    return e

def toilet(name, loc, rz=0.0):
    e = empty(name, loc); e.rotation_euler = (0, 0, rz)
    w = mat("Porcelain", (245, 245, 242), 0.12); dark = mat("ToiletWater", (120, 170, 200), 0.05)
    cone(name + "_base", 0.55, 0.75, 1.3, (0, 0, 0.65), w, 24).parent = e
    sphere(name + "_bowl", 0.95, (0, -0.25, 1.35), (0.85, 1.05, 0.38), w).parent = e
    sphere(name + "_water", 0.75, (0, -0.25, 1.42), (0.8, 1.0, 0.1), dark).parent = e
    box(name + "_seat", (1.7, 2.1, 0.1), (0, -0.25, 1.62), mat("ToiletSeat", (235, 235, 230), 0.3), e, bevel=0.05)
    box(name + "_tank", (1.9, 0.75, 1.6), (0, 0.85, 2.3), w, e, bevel=0.1)
    box(name + "_lid", (2.0, 0.85, 0.12), (0, 0.85, 3.12), w, e, bevel=0.04)
    box(name + "_lever", (0.35, 0.08, 0.08), (-0.65, 0.45, 2.8), mat("Steel", (210, 210, 216), 0.18), e)
    return e

def desk(name, loc, rz=0.0):
    e = empty(name, loc); e.rotation_euler = (0, 0, rz)
    top = mat("DeskTop", (205, 170, 120), 0.45); leg = mat("DeskLeg", (70, 74, 80), 0.3)
    box(name + "_top", (3.0, 1.8, 0.16), (0, 0, 2.78), top, e, bevel=0.03)
    for x in (-1.35, 1.35):
        for y in (-0.75, 0.75): box(name + f"_l{x}{y}", (0.12, 0.12, 2.7), (x, y, 1.35), leg, e)
    return e

# ================================================================ street extras: water tower + fire truck + fire
def build_town_extras(P):
    X, Y = -30, 62
    steel = mat("TowerSteel", (150, 40, 40), 0.4)
    for dx in (-4, 4):
        for dy in (-4, 4):
            o = cyl(f"towerLeg{dx}{dy}", 0.4, 22, (X + dx, Y + dy, 11), steel, 10)
    for z in (6, 13):
        for (a, b) in (((-4, -4), (4, -4)), ((4, -4), (4, 4)), ((4, 4), (-4, 4)), ((-4, 4), (-4, -4))):
            mid = ((a[0] + b[0]) / 2 + X, (a[1] + b[1]) / 2 + Y, z)
            box(f"towerRing{z}{a}{b}", (abs(b[0] - a[0]) + 0.3, abs(b[1] - a[1]) + 0.3, 0.3), mid, steel)
    t = can("towerCan"); t.location = (X, Y, 29); t.scale = (24, 24, 22)
    P["tower"] = t
    # fire truck in front of neighbour house nb0 (x=-34, front face y=7.5)
    FX, FY = -34, 21.5
    red = mat("TruckRed", (200, 28, 28), 0.3); chrome = mat("Steel", (210, 210, 216), 0.18); tire = mat("Tire", (25, 25, 25), 0.8)
    box("truckBody", (12, 3.8, 3.0), (FX, FY, 2.4), red, bevel=0.15); box("truckCab", (3.4, 3.8, 2.4), (FX + 7.3, FY, 3.0), red, bevel=0.2)
    box("truckWin", (0.2, 3.4, 1.2), (FX + 9.0, FY, 3.6), mat("CarGlass", (40, 50, 70), 0.1))
    box("truckLadder", (11, 1.2, 0.3), (FX - 0.4, FY, 4.2), chrome)
    for i in range(9): box(f"truckRung{i}", (0.15, 1.2, 0.35), (FX - 5.5 + i * 1.3, FY, 4.3), chrome)
    box("truckStripe", (12.1, 3.85, 0.3), (FX, FY, 1.7), mat("Stripe", (240, 220, 60), 0.4))
    for wx in (-4.0, 3.5, 7.3):
        for wy in (-2.0, 2.0): cyl(f"truckWheel{wx}{wy}", 1.0, 0.6, (FX + wx, FY + wy, 1.0), tire, 16, rot=(PI / 2, 0, 0))
    sphere("siren", 0.35, (FX + 7.3, FY, 4.4), material=emissive("Siren", (255, 40, 40), 30))
    noz = Vector((FX + 1.5, FY - 2.0, 4.6))
    cyl("hose", 0.18, 2.2, noz + Vector((0, 0.9, -0.4)), mat("Hose", (230, 200, 60), 0.6), 10, rot=(0.6, 0, 0))
    P["nozzle"] = noz; P["window_fire"] = Vector((-34 + 6.7, 7.8, 6.0))
    cola = mat("ColaSpray", (90, 40, 16), 0.1)
    P["spray"] = [sphere(f"spray{i}", 0.22, (0, 0, -500), material=cola, seg=8, rings=4) for i in range(26)]
    P["flames"] = [flame(f"fire{i}", loc, s) for i, (loc, s) in enumerate((((-27.3, 8.0, 4.6), 0.9), ((-40.7, 8.0, 4.6), 0.8), ((-34, 8.2, 0.0), 1.0), ((-31, 2, 12.5), 1.3), ((-37, 2, 12.5), 1.2)))]
    P["fire"] = light("fireL", "POINT", (-34, 12, 6), 0, (255, 120, 40), 0.3, cutoff=40, shadow=False)  # no shadow map: it overflowed the pool and strobed the sun shadows

# ================================================================ backyard pool (0,-40)
def build_pool(P):
    X, Y = 0, -40
    con = mat("PoolEdge", (225, 220, 205), 0.6); tile = mat("PoolTile", (90, 170, 210), 0.3)
    W, D, H = 16, 10, 3.4
    box("poolWallN", (W + 1, 0.6, H), (X, Y + D / 2, H / 2), tile); box("poolWallS", (W + 1, 0.6, H), (X, Y - D / 2, H / 2), tile)
    box("poolWallE", (0.6, D, H), (X + W / 2, Y, H / 2), tile); box("poolWallW", (0.6, D, H), (X - W / 2, Y, H / 2), tile)
    for (sx, sy, lx, ly) in ((0, D / 2, W + 1.8, 1.2), (0, -D / 2, W + 1.8, 1.2), (W / 2, 0, 1.2, D + 1.2), (-W / 2, 0, 1.2, D + 1.2)):
        box(f"poolCoping{sx}{sy}", (lx, ly, 0.25), (X + sx, Y + sy, H + 0.12), con, bevel=0.05)
    goo = mat("PoolCola", (78, 34, 14), 0.06)
    box("poolCola", (W - 0.2, D - 0.2, 0.2), (X, Y, 3.15), goo)
    rnd = random.Random(4); bub = mat("ColaFoam", (210, 170, 120), 0.5)
    for i in range(40):
        sphere(f"poolBub{i}", rnd.uniform(0.05, 0.16), (X + rnd.uniform(-7.5, 7.5), Y + rnd.uniform(-4.5, 4.5), 3.26), (1, 1, 0.5), bub, seg=8, rings=4)
    # ladder, float ring, diving board, deck chairs
    sil = mat("Steel", (210, 210, 216), 0.18)
    for dx in (-0.6, 0.6): cyl(f"pLad{dx}", 0.08, 4.5, (X + 5 + dx, Y + D / 2 + 0.2, 3.3), sil, 8)
    cyl("floatRing", 0.9, 0.35, (X - 4.5, Y + 1.5, 3.3), mat("FloatRed", (230, 60, 60), 0.4), 24)
    box("divingBoard", (1.4, 5, 0.25), (X - 3, Y - D / 2 - 2.0, H + 0.5), mat("Board", (240, 240, 235), 0.4))
    box("poolFence", (W + 8, 0.3, 4), (X, Y - D / 2 - 6, 2), mat("Fence", (240, 235, 225), 0.6))
    for i, x in enumerate((-9, 9)):
        box(f"lounger{i}", (2, 5, 0.4), (X + x + (1 if x > 0 else -1) * 3, Y + 2, 1.0), mat("Lounger", (60, 140, 200), 0.5), bevel=0.08)
    P["pool_goo"] = goo

# ================================================================ crib in the kitchen (-60,0)
def build_crib(P):
    X, Y = -55, -3
    wd = mat("CribWood", (236, 226, 210), 0.5)
    box("cribBase", (4.2, 3.0, 0.3), (X, Y, 1.4), wd)
    box("cribMat", (4.0, 2.8, 0.4), (X, Y, 1.7), mat("CribMat", (170, 210, 240), 0.8))
    for i in range(11):
        for yy in (-1.45, 1.45): box(f"cribBar{i}{yy}", (0.12, 0.12, 2.4), (X - 2.0 + i * 0.4, Y + yy, 2.6), wd)
    for yy in (-1.45, 1.45): box(f"cribRail{yy}", (4.3, 0.2, 0.2), (X, Y + yy, 3.8), wd)
    for xx in (-2.1, 2.1): box(f"cribEnd{xx}", (0.2, 3.1, 3.6), (X + xx, Y, 2.1), wd)
    for xx in (-2.1, 2.1):
        for yy in (-1.45, 1.45): box(f"cribLeg{xx}{yy}", (0.25, 0.25, 1.4), (X + xx, Y + yy, 0.7), wd)
    b = empty("babyBottle"); cola = mat("ColaGlass", (70, 30, 14), 0.08)
    cyl("bbBody", 0.22, 0.8, (0, 0, 0), cola, 16).parent = b
    cone("bbTeat", 0.18, 0.06, 0.3, (0, 0, 0.5), mat("Teat", (240, 200, 140), 0.6), 16).parent = b
    cyl("bbRing", 0.235, 0.12, (0, 0, 0.36), mat("Bow", (240, 90, 150), 0.5), 16).parent = b
    P["babybottle"] = hide(b)
    P["kitchen_l2"] = light("crib_key", "AREA", (X + 1, Y - 5, 9), 500, (255, 230, 210), 3, rot=(0.6, 0, 0))

# ================================================================ classroom (120,0)
def build_classroom(P):
    X = 120
    fl = tiled("ClassFloor", "tiles.png", 0.22, 0.4); wall = mat("ClassWall", (232, 222, 196), 0.85)
    box("cFloor", (26, 20, 0.2), (X, 0, -0.1), fl); box("cCeil", (26, 20, 0.3), (X, 0, 11.15), mat("Ceiling", (226, 220, 206), 0.9))
    box("cWallF", (26, 0.5, 11), (X, 9.25, 5.5), wall); box("cWallB", (26, 0.5, 11), (X, -9.75, 5.5), wall)
    for sx in (-1, 1): box(f"cWallS{sx}", (0.5, 20, 11), (X + sx * 12.75, 0, 5.5), wall)
    box("cBoard", (12, 0.2, 3.4), (X, 8.95, 7.4), mat("Chalkboard", (40, 80, 56), 0.8))
    box("cBoardFrame", (12.5, 0.15, 3.9), (X, 9.0, 7.4), mat("Frame", (60, 40, 24), 0.4))
    chalk = mat("Chalk", (240, 240, 235), 0.9, emit=(240, 240, 235), emit_strength=0.3)
    for i, (x, z, w) in enumerate(((-4.2, 8.3, 2.6), (-4.4, 7.4, 3.2), (1.5, 8.0, 1.2), (3.6, 8.0, 1.2), (2.5, 6.8, 3.0))):
        box(f"chalkLine{i}", (w, 0.05, 0.14), (X + x, 8.83, z), chalk)
    box("chalkPlus", (0.14, 0.05, 0.7), (X + 2.55, 8.83, 8.0), chalk)
    box("cClockRim", (1.6, 0.2, 1.6), (X - 9, 8.95, 8.3), mat("Black", (20, 20, 20), 0.4))
    box("cClock", (1.3, 0.25, 1.3), (X - 9, 8.95, 8.3), mat("ClockFace", (244, 240, 228), 0.4))
    for i, x in enumerate((-4.4, 0.0, 4.4)): toilet(f"cToilet{i}", (X + x, 6.9, 0), PI)
    box("cMat", (14, 3.6, 0.04), (X, 6.9, 0.02), mat("BathMat", (120, 190, 230), 0.9))
    for xx in (-4, 0, 4):
        for yy in (0.6, -3.8):
            desk(f"cDesk{xx}{yy}", (X + xx, yy, 0))
            chair(f"cChair{xx}{yy}", (X + xx, yy - 2.5, 0), PI, mat("ChairBlue", (50, 90, 170), 0.5), mat("Frost", (214, 234, 255), 0.25))
    for i, x in enumerate((-10, 10)): box(f"cPoster{i}", (0.1, 2.4, 3), (X + x * 1.25, 0, 6.5), mat(f"CPoster{i}", ((230, 120, 60), (90, 160, 220))[i], 0.8))
    tp = mat("TPWhite", (250, 250, 250), 0.9)
    for i in range(3): cyl(f"tpRoll{i}", 0.3, 0.45, (X + 8.5, 8.6, 1.0 + 0.5 * i), tp, 16, rot=(0, PI / 2, 0))
    P["class_l"] = [light("classA", "AREA", (X - 5, -1, 10.7), 1300, (255, 246, 232), 3, cutoff=40),
                    light("classB", "AREA", (X + 5, -1, 10.7), 1300, (255, 246, 232), 3, cutoff=40),
                    light("classC", "AREA", (X, 6, 10.7), 900, (255, 246, 232), 3, cutoff=40)]
    P["class_cup"] = can("classCan"); hide(P["class_cup"])
    P["class_spoon"] = spoon("classSpoon"); hide(P["class_spoon"])

# ================================================================ cafeteria (200,0)
def build_cafeteria(P):
    X = 200
    fl = tiled("CafeFloor", "tiles.png", 0.3, 0.35); wall = mat("CafeWall", (214, 228, 214), 0.85)
    box("kFloorC", (30, 24, 0.2), (X, 0, -0.1), fl); box("kCeilC", (30, 24, 0.3), (X, 0, 11.15), mat("Ceiling", (226, 220, 206), 0.9))
    box("kWallFC", (30, 0.5, 11), (X, 11.75, 5.5), wall); box("kWallBC", (30, 0.5, 11), (X, -11.75, 5.5), wall)
    for sx in (-1, 1): box(f"kWallSC{sx}", (0.5, 24, 11), (X + sx * 14.75, 0, 5.5), wall)
    box("cafeStripe", (29.5, 0.1, 0.6), (X, 11.45, 3.4), mat("CafeStripe", (220, 60, 60), 0.6))
    tw = mat("CafeTable", (235, 235, 230), 0.35); leg = mat("DeskLeg", (70, 74, 80), 0.3); bench = mat("Bench", (60, 110, 190), 0.45)
    box("cafeTable", (14, 4.4, 0.22), (X, 0, 2.75), tw, bevel=0.05)
    for x in (-6, 0, 6): box(f"cafeTLeg{x}", (0.4, 3.0, 2.6), (X + x, 0, 1.3), leg)
    for y in (-3.2, 3.2): box(f"cafeBench{y}", (14, 1.6, 0.3), (X, y + (0.4 if y > 0 else -0.4), 1.35), bench, bevel=0.04)
    for y in (-3.2, 3.2):
        for x in (-6, 0, 6): box(f"cafeBLeg{x}{y}", (0.3, 0.3, 1.2), (X + x, y + (0.4 if y > 0 else -0.4), 0.6), leg)
    # lunch trays on the table
    for i, (x, y) in enumerate(((-3, -1.1), (-7.2, -1.1), (-2.2, 1.1), (2.0, 1.1), (-6.4, 1.1))):
        t = tray(f"tableTray{i}"); t.location = (X + x, y, 2.9)
    # serving counter + sneeze guard
    box("counterC", (12, 2.4, 3.2), (X - 7, -9.6, 1.6), mat("CounterSteel", (190, 195, 200), 0.25), bevel=0.04)
    box("counterGlass", (12, 0.1, 1.6), (X - 7, -8.6, 4.4), mat("Glass", (220, 240, 255), 0.05, alpha=0.3))
    for i, c in enumerate(((240, 200, 80), (120, 170, 70), (200, 90, 50), (240, 230, 200))):
        box(f"foodPan{i}", (2.2, 1.6, 0.3), (X - 11 + i * 2.7, -9.6, 3.3), mat(f"FoodPan{i}", c, 0.6))
    # vending machine (back right) + plug
    VX, VY = X + 10.5, -10.3
    box("vendBody", (4.0, 2.4, 7.4), (VX, VY, 3.7), mat("VendRed", (200, 24, 30), 0.35), bevel=0.08)
    vf = emissive("VendFront", (255, 240, 220), 3.0); P["vend_m"] = vf
    box("vendFront", (2.6, 0.1, 5.2), (VX - 0.4, VY + 1.22, 4.4), vf)
    for r in range(4):
        for c in range(3):
            o = can(f"vendCan{r}{c}"); o.location = (VX - 1.2 + c * 0.8, VY + 1.0, 2.6 + r * 1.2); o.scale = (0.8, 0.8, 0.8)
    box("vendSlot", (2.4, 0.15, 0.6), (VX - 0.4, VY + 1.24, 0.9), mat("Black", (20, 20, 20), 0.4))
    box("outlet", (0.6, 0.1, 0.8), (VX + 3.2, -11.45, 1.0), mat("SwitchPlate", (240, 238, 230), 0.4))
    plug = empty("vendPlug", (VX + 3.2, -11.25, 1.0))
    box("plugBody", (0.35, 0.4, 0.45), (0, 0, 0), mat("Black", (20, 20, 20), 0.4), plug)
    P["vend_plug"] = plug
    cordm = mat("Cord", (25, 25, 25), 0.6)
    cyl("cordA", 0.06, 1.2, (VX + 2.6, -11.1, 0.7), cordm, 6, rot=(0, PI / 2, 0))
    P["vend_l"] = light("vendL", "POINT", (VX - 0.4, VY + 2.6, 4.4), 300, (255, 220, 200), 0.3, cutoff=12)
    # bottle glow + rainbow + principal red light (animated)
    P["glow"] = light("glowL", "POINT", (X + 2.7, -1.0, 4.0), 0, (190, 230, 255), 0.1, cutoff=12)
    P["rainbow"] = light("rainbowL", "POINT", (X + 1.2, -0.6, 6.0), 0, (255, 0, 0), 0.1, cutoff=14)
    P["evil"] = light("evilL", "POINT", (X + 3.4, -6.6, 1.2), 0, (255, 40, 30), 0.1, cutoff=10)
    P["cafe_l"] = [light("cafeA", "AREA", (X - 6, -2, 10.7), 1500, (255, 240, 222), 3, cutoff=45),
                   light("cafeB", "AREA", (X + 6, -2, 10.7), 1500, (255, 240, 222), 3, cutoff=45),
                   light("cafeC", "AREA", (X, 6, 10.7), 1100, (255, 240, 222), 3, cutoff=45),
                   light("cafeD", "AREA", (X - 7, -7, 10.7), 900, (255, 240, 222), 3, cutoff=45)]
    P["cafe_cans"] = []
    for i in range(10):
        o = can(f"stackCan{i}"); hide(o); P["cafe_cans"].append(o)

# ================================================================ sea + yachts (300,0)
def yacht(name, loc, rz=0.0, s=1.0):
    e = empty(name, loc); e.rotation_euler = (0, 0, rz); e.scale = (s, s, s)
    white = mat("YachtWhite", (245, 245, 248), 0.25); navy = mat("YachtNavy", (30, 40, 80), 0.3)
    wood = mat("Teak", (170, 110, 60), 0.5); glass = mat("CarGlass", (40, 50, 70), 0.1)
    box(name + "_hull", (24, 8, 3.2), (0, 0, 0.9), white, e, bevel=0.4)
    o = box(name + "_bow", (6, 5.66, 3.2), (12.0, 0, 0.9), white, e, bevel=0.3); o.rotation_euler = (0, 0, PI / 4); o.scale = (1, 1, 1)
    box(name + "_stripe", (24.2, 8.1, 0.5), (0, 0, 0.4), navy, e)
    box(name + "_deck", (23.6, 7.6, 0.2), (0, 0, 2.55), wood, e)
    box(name + "_cab", (9, 5.6, 2.6), (-2, 0, 3.95), white, e, bevel=0.2)
    box(name + "_cabWin", (9.1, 5.7, 1.0), (-2, 0, 4.3), glass, e)
    box(name + "_cab2", (5, 4.4, 1.8), (-3, 0, 6.15), white, e, bevel=0.2)
    box(name + "_mast", (0.3, 0.3, 4), (-3, 0, 9.0), white, e)
    sil = mat("Steel", (210, 210, 216), 0.18)
    for sy in (-3.7, 3.7): box(name + f"_rail{sy}", (22, 0.1, 0.1), (0, sy, 3.6), sil, e)
    for sy in (-3.7, 3.7):
        for i in range(9): box(name + f"_post{sy}{i}", (0.1, 0.1, 1.0), (-10.5 + i * 2.6, sy, 3.1), sil, e)
    return e

def build_sea(P):
    X = 300
    sea = mat("Sea", (24, 110, 150), 0.08); P["sea_m"] = sea
    box("sea", (1000, 1000, 0.2), (X + 420, 0, -0.16), sea)  # starts at x=220: never under the other sets' floors
    rnd = random.Random(8); foam = mat("Foam", (230, 245, 250), 0.6)
    for i in range(60):
        box(f"wave{i}", (rnd.uniform(1.5, 4), 0.25, 0.08), (X + rnd.uniform(-60, 60), rnd.uniform(-40, 70), 0.02), foam)
    P["yacht1"] = yacht("yacht1", (X, 0, 0), 0.0)
    P["yacht2"] = yacht("yacht2", (X + 34, 26, 0), 0.35, 1.15); hide(P["yacht2"])
    wood = mat("Teak", (170, 110, 60), 0.5)
    box("lounge", (2.2, 5.2, 0.5), (X + 6.5, -0.5, 3.0), mat("Cushion", (240, 240, 245), 0.6), bevel=0.15)
    o = box("loungeBack", (2.2, 0.5, 2.4), (X + 6.5, 1.9, 4.0), mat("Cushion", (240, 240, 245), 0.6), bevel=0.15); o.rotation_euler = (-0.5, 0, 0)
    # piles of teeth + gold coins on deck
    tooth = mat("Tooth", (238, 230, 205), 0.22); gold = mat("Gold", (240, 190, 50), 0.2, emit=(255, 190, 60), emit_strength=0.3)
    for i in range(70):
        a = rnd.uniform(0, 2 * PI); r = rnd.uniform(0, 1.6); z = 2.75 + rnd.uniform(0, 0.9) * (1 - r / 1.6)
        box(f"pileTooth{i}", (0.18, 0.15, 0.24), (X + 2.0 + r * math.cos(a), -1.2 + r * math.sin(a), z), tooth, bevel=0.04).rotation_euler = (rnd.random(), rnd.random(), rnd.random())
    for i in range(50):
        a = rnd.uniform(0, 2 * PI); r = rnd.uniform(0, 1.4)
        cyl(f"pileCoin{i}", 0.2, 0.05, (X + 2.2 + r * math.cos(a), 1.6 + r * math.sin(a), 2.75 + rnd.uniform(0, 0.6) * (1 - r / 1.4)), gold, 12,
            rot=(rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), 0))
    P["fairy_phone"] = phone("fairyPhone"); hide(P["fairy_phone"])
    P["splashring"] = cyl("phoneSplash", 0.6, 0.05, (0, 0, -500), foam, 16)
    # fairy wings (parented to the fairy torso later)
    P["wing_m"] = mat("Wing", (255, 200, 240), 0.2, emit=(255, 170, 230), emit_strength=1.2, alpha=0.6)
    try: P["wing_m"].surface_render_method = "BLENDED"
    except Exception: pass

# ================================================================ dining-room extras
def build_dining_extras(P):
    # hide the old episode's table clutter that would fight the new props
    for n in ("salt", "pepper"): bpy.data.objects[n].location = (0, 0, -500)
    for o in list(bpy.data.objects):
        if o.name.startswith(("salt_cap", "pepper_cap")): o.location = (0, 0, -500)
    # the sugar shot: one can in the middle, ten piles + ten spoons around it
    c = can("tableCan"); c.location = (0, -1.1, 3.25); P["table_can"] = c
    P["piles"] = []
    for i in range(11):
        a = -PI / 2 + 2 * PI * i / 10 if i < 10 else PI * 0.05
        r = 0.95 if i < 10 else 0.55
        loc = Vector((math.cos(a) * r, -1.1 + math.sin(a) * r, 2.9)) if i < 10 else Vector((0.62, -0.62, 2.9))
        p = sugar_pile(f"sugarPile{i}", loc); sp = spoon(f"sugarSpoon{i}"); sp.location = loc + Vector((0.18, 0, 0.06)); sp.rotation_euler = (PI / 2, 0, a)
        P["piles"].append((p, sp, loc))
    P["mom_glass"] = cyl("momGlass", 0.32, 0.9, (-3.6, 0.7, 3.32), mat("ColaGlass", (70, 30, 14), 0.08), 20)
    P["mom_spoon"] = spoon("momSpoon"); P["mom_spoon"].location = (-3.6, 0.7, 3.9)
    P["dad_bottle"] = two_liter("dadBottle"); hide(P["dad_bottle"])
    P["narr_can"] = can("narrCan"); hide(P["narr_can"])
    # Grandma's chair by the window wall
    chair("gmaChair", (7.6, 5.0, 0), 0.0, mat("ChairWood", (100, 62, 38), 0.5), mat("Frost", (214, 234, 255), 0.25))
    P["dining_l"] = light("diningKey", "AREA", (3, -4, 10.6), 500, (255, 222, 190), 3, cutoff=30)

def build_all():
    P = {}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sets.build_world(P); sets.build_dining(P); sets.build_exterior(P); sets.build_kitchen(P)
    build_dining_extras(P); build_town_extras(P); build_pool(P); build_crib(P)
    build_classroom(P); build_cafeteria(P); build_sea(P)
    # no coplanar floors: grass sits clearly below every set floor, the porch path below the sidewalk
    g = bpy.data.objects["grass"]; g.location.z = -0.2
    bpy.data.objects["path"].location.z = -0.005
    C = {n: sets.make_char(n, None) for n in CAST}
    for c in C.values():
        c.fork.location = (0, 0, -500)
    # held props live on the right shoulder (hand = (0,-0.1,-1.75)); upright when the arm points forward
    def hold(key, owner, rot=(PI / 2, 0, 0)):
        o = P[key]; o.parent = C[owner].shR; o.rotation_euler = rot
    P["narr_can"].scale = (1, 1, 1); hold("narr_can", "Narrator")
    hold("dad_bottle", "Dad")
    P["bottle"], P["bottle_m"], P["bottle_cap"] = clear_bottle("newBottle"); hide(P["bottle"]); hold("bottle", "NewKid")
    P["kid_can"] = can("kidCan"); hide(P["kid_can"]); hold("kid_can", "NewKid")
    P["kid_spoon"] = spoon("kidSpoon"); hide(P["kid_spoon"]); hold("kid_spoon", "NewKid", (0, 0, 0))
    P["prin_can"] = can("prinCan"); hide(P["prin_can"]); hold("prin_can", "Principal")
    P["lady_tray"] = tray("ladyTray"); hide(P["lady_tray"])
    P["fairy_phone"].parent = C["Fairy"].shR; P["fairy_phone"].rotation_euler = (PI / 2, 0, 0)
    P["babybottle"].parent = C["Sister"].shR; P["babybottle"].rotation_euler = (PI / 2 + 0.5, 0, 0)
    P["sparkle"] = sparkle("toothSparkle"); hide(P["sparkle"])
    P["fall_phone"] = phone("fallPhone"); hide(P["fall_phone"])
    # wings on the fairy's back
    for sx in (-1, 1):
        w = sphere(f"wing{sx}", 1.0, (sx * 1.3, 0.75, 4.0), (1.1, 0.08, 1.6), P["wing_m"]); w.parent = C["Fairy"].root
        w.rotation_euler = (0, sx * 0.5, sx * -0.35); w.visible_shadow = False
    return P, C
