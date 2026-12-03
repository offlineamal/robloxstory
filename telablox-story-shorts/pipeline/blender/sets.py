"""Characters (R6), sets and props."""
import bpy, bmesh, math, os, random
from mathutils import Vector
from lib import *

D = os.path.dirname(os.path.abspath(__file__)); TEX = os.path.join(D, "tex")
FACES = ["neutral", "blank", "worried", "terrified", "crying", "shocked", "laughcry", "laughbig",
         "holding", "twitch", "stern", "smile", "talk", "tremble", "squint", "evilgrin",
         "hearts", "derp", "tongue", "smug", "kawaii", "grin", "cheeky", "dizzy", "zany"]
SKIN = (234, 184, 146)
PI = math.pi
def T(f): return os.path.join(TEX, f)

def tiled(name, file, scale=0.25, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(T(file), check_existing=True)
    tx.projection = "BOX"; tx.projection_blend = 0.2
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = 0.2
    except KeyError: pass
    return m

def emissive(name, color, strength):
    return mat(name, color, 0.5, emit=color, emit_strength=strength)

# ================================================================ characters
class Char: pass

def head_mesh(name, coll):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=32, radius1=0.6, radius2=0.6, depth=1.2)
    cap = [e for e in bm.edges if abs(e.verts[0].co.z - e.verts[1].co.z) < 1e-4 and abs(abs(e.verts[0].co.z) - 0.6) < 1e-4]
    bmesh.ops.bevel(bm, geom=cap, offset=0.2, segments=4, profile=0.5, affect="EDGES")
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me), coll)

def face_decal(name, coll):
    me = bpy.data.meshes.new(name); bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    segs, r, cols = 18, 0.628, []
    for i in range(segs + 1):
        a = math.radians(-72 + 144 * i / segs)
        x, y = r * math.sin(a), -r * math.cos(a)
        cols.append((bm.verts.new((x, y, -0.6)), bm.verts.new((x, y, 0.6))))
    for i in range(segs):
        (a0, a1), (b0, b1) = cols[i], cols[i + 1]
        f = bm.faces.new((a0, b0, b1, a1)); f.smooth = True
        for l in f.loops:
            co = l.vert.co; l[uvl].uv = (co.x / 1.2 + 0.5, co.z / 1.2 + 0.5)
    bm.to_mesh(me); bm.free()
    return link(bpy.data.objects.new(name, me), coll)

def face_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    uv = nt.nodes.new("ShaderNodeUVMap"); mp = nt.nodes.new("ShaderNodeMapping"); mp.name = "Mapping"
    mp.inputs["Scale"].default_value = (0.2, 0.2, 1)
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(T("faces_atlas.png"), check_existing=True)
    tx.interpolation = "Linear"; tx.extension = "CLIP"
    nt.links.new(uv.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], tx.inputs["Vector"])
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = 0.5
    try: m.surface_render_method = "BLENDED"
    except Exception:
        try: m.blend_method = "BLEND"
        except Exception: pass
    return m

def face_offset(face):
    i = FACES.index(face); col, row = i % 5, i // 5
    return (col * 0.2, (4 - row) * 0.2)

def fork(name, parent, coll, color=(60, 130, 235)):
    m = mat("Rubber_" + name, color, 0.85)
    e = empty(name + "_fork", parent=parent, coll=coll)
    box(name + "_fh", (0.13, 0.08, 1.0), (0, 0, -0.2), m, e, coll)
    box(name + "_fb", (0.26, 0.06, 0.08), (0, 0, -0.72), m, e, coll)
    for x in (-0.09, 0, 0.09):
        box(name + f"_ft{x}", (0.045, 0.045, 0.38), (x, 0, -0.95), m, e, coll)
    return e

def make_char(name, hair_fn):
    coll = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(coll)
    c = Char(); c.name = name
    root = empty(name + "_root", coll=coll)
    mt, _ = img_mat(name + "_tM", T(f"{name}_torso.png"), 0.5)
    ma = {sd: img_mat(name + f"_a{sd}M", T(f"{name}_arm{sd}.png"), 0.5)[0] for sd in "RL"}
    ml = {sd: img_mat(name + f"_l{sd}M", T(f"{name}_leg{sd}.png"), 0.5)[0] for sd in "RL"}
    for m_ in [mt] + list(ma.values()) + list(ml.values()):
        m_.node_tree.nodes["Image Texture"].interpolation = "Linear"
    skin = mat("Skin", SKIN, 0.45)
    torso = atlas_box(name + "_torso", (2, 1, 2), mt, coll); torso.parent = root; torso.location = (0, 0, 3)
    neck = empty(name + "_neck", (0, 0, 4), root, coll)
    head = head_mesh(name + "_head", coll); head.data.materials.append(skin); head.parent = neck; head.location = (0, 0, 0.6)
    fm = face_mat(name + "_face"); fd = face_decal(name + "_facedecal", coll); fd.data.materials.append(fm)
    fd.parent = neck; fd.location = (0, 0, 0.6); fd.visible_shadow = False
    sh, hp = {}, {}
    for side, x in (("R", -1.5), ("L", 1.5)):
        s = empty(f"{name}_sh{side}", (x, 0, 3.5), root, coll)
        a = atlas_box(f"{name}_arm{side}", (1, 1, 2), ma[side], coll); a.parent = s; a.location = (0, 0, -0.5); sh[side] = s
        h = empty(f"{name}_hip{side}", (x / 3, 0, 2), root, coll)
        l = atlas_box(f"{name}_leg{side}", (1, 1, 2), ml[side], coll); l.parent = h; l.location = (0, 0, -1); hp[side] = h
    for o in [torso] + [o for o in coll.objects if o.name.startswith((name + "_arm", name + "_leg"))]:
        md = o.modifiers.new("bev", "BEVEL"); md.width = 0.03; md.segments = 2
    c.acc = real_acc(name, neck, coll)
    f = fork(name, sh["R"], coll); f.location = (0, -0.2, -1.55); f.rotation_euler = (-0.3, 0, 0)
    c.root, c.neck, c.shR, c.shL, c.hipR, c.hipL, c.fork = root, neck, sh["R"], sh["L"], hp["R"], hp["L"], f
    c.face_nt = fm.node_tree; c.coll = coll
    return c

# ---------------------------------------------------------------- real Roblox accessories (from fetch_rbx.py; OBJ in head-centre space)
RBX = os.path.join(D, "..", "rbx", "out")
import json
MAN = json.load(open(os.path.join(RBX, "manifest.json")))

def real_acc(name, neck, coll):
    made = []
    for a in MAN[name]["acc"]:
        before = set(bpy.data.objects)
        bpy.ops.wm.obj_import(filepath=os.path.join(RBX, a["obj"]), forward_axis="Y", up_axis="Z")
        for o in [o for o in bpy.data.objects if o not in before]:
            for c in list(o.users_collection): c.objects.unlink(o)
            coll.objects.link(o); o.parent = neck; o.location = (0, 0, 0.6); o.rotation_euler = (0, 0, 0)
            bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
            for f in bm.faces: f.smooth = True
            bm.to_mesh(o.data); bm.free()
            o.data.materials.clear()
            if a["tex"]:
                m, tx = img_mat(o.name + "_M", os.path.join(RBX, a["tex"]), 0.55); tx.interpolation = "Linear"
            else:
                m = mat("AccGrey", (160, 160, 160), 0.5)
            o.data.materials.append(m); made.append(o)
    return made

# ---------------------------------------------------------------- procedural hair (unused now; kept for reference)
def cap(name, neck, coll, col, top=True, back_len=0.9, sides=True, low=0.0):
    m = mat(name + "_hairM", col, 0.6)
    if top: box(name + "_hTop", (1.34, 1.36, 0.34), (0, 0.03, 1.28), m, neck, coll, bevel=0.1)
    box(name + "_hBack", (1.34, 0.32, back_len), (0, 0.55, 1.32 - back_len / 2 - low), m, neck, coll, bevel=0.08)
    if sides:
        for sx in (-1, 1):
            box(name + f"_hSide{sx}", (0.24, 1.0, 0.62), (sx * 0.62, 0.14, 1.0 - low), m, neck, coll, bevel=0.06)
    return m

def hair_narrator(n, neck, coll):
    m = cap(n, neck, coll, (92, 58, 34))
    o = box(n + "_swoop", (0.95, 0.36, 0.3), (-0.18, -0.55, 1.22), m, neck, coll, bevel=0.08); o.rotation_euler = (0, 0.28, 0)

def hair_dad(n, neck, coll):
    m = cap(n, neck, coll, (66, 44, 30))
    rnd = random.Random(3)
    for i in range(7):
        o = box(n + f"_sp{i}", (0.34, 0.34, 0.3), (rnd.uniform(-0.45, 0.45), rnd.uniform(-0.4, 0.45), 1.46), m, neck, coll, bevel=0.05)
        o.rotation_euler = (rnd.uniform(-0.5, 0.5), rnd.uniform(-0.5, 0.5), rnd.uniform(0, 1.5))

def hair_mom(n, neck, coll):
    m = cap(n, neck, coll, (120, 74, 44), back_len=1.25)
    sphere(n + "_pony", 0.3, (0, 0.86, 1.05), material=m, coll=coll).parent = neck
    cone(n + "_ponyT", 0.08, 0.24, 0.75, (0, 0.92, 0.55), material=m, coll=coll).parent = neck
    cyl(n + "_band", 0.16, 0.12, (0, 0.82, 1.02), material=mat("Scrunchie", (200, 50, 70), 0.6), coll=coll, rot=(1.2, 0, 0)).parent = neck

def hair_sister(n, neck, coll):
    m = cap(n, neck, coll, (238, 196, 92))
    pink = mat("Bow", (240, 90, 150), 0.5)
    for sx in (-1, 1):
        sphere(n + f"_pig{sx}", 0.3, (sx * 0.8, 0.25, 0.7), (1, 1, 1.35), m, coll).parent = neck
        b = box(n + f"_bow{sx}", (0.18, 0.36, 0.22), (sx * 0.76, 0.22, 1.1), pink, neck, coll, bevel=0.05)
        b.rotation_euler = (0, 0, 0.3 * sx)

def hair_grandpa(n, neck, coll):
    cap(n, neck, coll, (208, 208, 204), top=False, back_len=0.7, low=0.12)
    blk = mat("GlassesBlack", (18, 18, 18), 0.3)
    for xs in (-0.27, 0.27):
        for dz in (0.16, -0.16): box(n + f"_gl{xs}{dz}", (0.44, 0.05, 0.06), (xs, -0.665, 0.8 + dz), blk, neck, coll)
        for dx in (-0.2, 0.2): box(n + f"_gv{xs}{dx}", (0.06, 0.05, 0.36), (xs + dx, -0.665, 0.8), blk, neck, coll)
    box(n + "_bridge", (0.12, 0.05, 0.05), (0, -0.665, 0.86), blk, neck, coll)
    for sx in (-1, 1): box(n + f"_temple{sx}", (0.05, 0.7, 0.05), (sx * 0.61, -0.3, 0.86), blk, neck, coll)

# ================================================================ props
def dentures(name="Dent"):
    """Arched denture set. Root = lower jaw (rests on a surface, bottom at z=0); hinge = upper jaw, opens with -x rotation."""
    root = empty(name)
    gum = mat("Gum", (206, 84, 104), 0.28); th = mat("Tooth", (238, 222, 186), 0.22); cav = mat("MouthCavity", (52, 10, 16), 0.6)
    N, R, A = 14, 0.25, math.radians(96)
    def arch(parent, zc, up, tag):
        for i in range(N):
            a = -A + 2 * A * i / (N - 1); ca, sa = math.cos(a), math.sin(a)
            # gum segment
            g = box(f"{name}_{tag}g{i}", (0.13, 0.15, 0.11), (R * sa, -R * ca + 0.02 * 0, zc), gum, parent, bevel=0.045)
            g.rotation_euler = (0, 0, a)
            # tooth: incisors (front) taller and narrower, molars (back) wider and squat
            front = 1 - abs(a) / A
            w, h = 0.05 + 0.012 * (1 - front), 0.085 + 0.015 * front
            tr = R - 0.045
            t_ = box(f"{name}_{tag}t{i}", (w, 0.055 + 0.03 * (1 - front), h), (tr * sa, -tr * ca, zc + up * (0.055 + h / 2 - 0.015)), th, parent, bevel=0.016)
            t_.rotation_euler = (0, 0, a)
    arch(root, 0.055, +1, "lo")
    # dark mouth cavity behind the teeth so the gaps between teeth read clearly
    for i in range(N - 2):
        a = -A * 0.9 + 1.8 * A * i / (N - 3); ca, sa = math.cos(a), math.sin(a); rr = R - 0.1
        c_ = box(f"{name}_cav{i}", (0.09, 0.05, 0.16), (rr * sa, -rr * ca, 0.2), cav, root); c_.rotation_euler = (0, 0, a)
    hinge = empty(name + "_hinge", (0, 0.22, 0.11), root)
    up = empty(name + "_upper", (0, -0.22, -0.11), hinge)
    arch(up, 0.055 + 2 * (0.055 + 0.1 - 0.015) + 0.002, -1, "up")
    return root, hinge

def glue(name):
    e = empty(name); w = mat("GlueWhite", (240, 240, 236), 0.35); r = mat("GlueRed", (210, 40, 40), 0.4)
    cyl(name + "_b", 0.13, 0.62, (0, 0, 0), w).parent = e
    cyl(name + "_l", 0.135, 0.25, (0, 0, 0.02), mat("GlueLabel", (250, 200, 40), 0.4)).parent = e
    cone(name + "_c", 0.1, 0.03, 0.22, (0, 0, 0.42), r).parent = e
    box(name + "_crimp", (0.3, 0.05, 0.08), (0, 0, -0.33), w, e)
    return e

def chair(name, loc, rz, wood, frost_m, dusty=False):
    e = empty(name, loc); e.rotation_euler = (0, 0, rz)
    box(name + "_seat", (2.0, 2.2, 0.3), (0, -0.4, 1.35), wood, e, bevel=0.04)
    box(name + "_back", (2.0, 0.26, 2.9), (0, 0.78, 2.95), wood, e, bevel=0.04)
    box(name + "_rail", (2.2, 0.32, 0.3), (0, 0.78, 4.45), wood, e, bevel=0.06)
    for x in (-0.85, 0.85):
        for y in (-1.35, 0.6): box(name + f"_leg{x}{y}", (0.26, 0.26, 1.2), (x, y, 0.6), wood, e)
    fr = empty(name + "_frost", parent=e)
    box(name + "_fs", (2.08, 2.28, 0.36), (0, -0.4, 1.35), frost_m, fr, bevel=0.08)
    box(name + "_fb", (2.08, 0.34, 2.98), (0, 0.78, 2.95), frost_m, fr, bevel=0.08)
    box(name + "_fr", (2.28, 0.4, 0.38), (0, 0.78, 4.45), frost_m, fr, bevel=0.08)
    fr.scale = (0, 0, 0)
    if dusty:
        web = mat("Cobweb", (235, 235, 235), 0.9, emit=(200, 200, 200), emit_strength=0.15)
        for (a, b) in [((-1.0, 0.7, 4.5), (-0.2, -1.4, 1.5)), ((1.0, 0.7, 4.5), (0.3, -1.4, 1.5)), ((-1.0, 0.7, 4.5), (1.0, 0.7, 3.2)),
                       ((-0.85, -1.35, 1.2), (0.85, -1.35, 0.3)), ((0.9, 0.6, 1.2), (0.9, -1.35, 0.4))]:
            a, b = Vector(a), Vector(b); mid = (a + b) / 2; d = b - a
            o = cyl(name + "_web", 0.012, d.length, mid, web, verts=6); o.parent = e
            o.rotation_mode = "QUATERNION"; o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return e, fr

def roof_prism(name, x0, x1, y0, y1, z0, z1, m):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    ym = (y0 + y1) / 2
    v = [bm.verts.new(p) for p in [(x0, y0, z0), (x1, y0, z0), (x1, ym, z1), (x0, ym, z1), (x0, y1, z0), (x1, y1, z0)]]
    bm.faces.new([v[0], v[1], v[2], v[3]]); bm.faces.new([v[3], v[2], v[5], v[4]])
    bm.faces.new([v[0], v[3], v[4]]); bm.faces.new([v[1], v[5], v[2]]); bm.faces.new([v[0], v[4], v[5], v[1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); ob = link(bpy.data.objects.new(name, me)); me.materials.append(m)
    return ob

# ================================================================ dining room (origin) + house exterior + street
def build_dining(P):
    floor = tiled("Floor", "floor.png", 0.18, 0.55); wall = tiled("Wallpaper", "wallpaper.png", 0.2, 0.85)
    wains = mat("Wainscot", (92, 58, 36), 0.5); trim = mat("TrimWhite", (236, 232, 222), 0.5)
    ceil = mat("Ceiling", (226, 220, 206), 0.9)
    box("floor", (21, 16, 0.2), (0, 0, -0.1), floor); box("ceiling", (21, 16, 0.3), (0, 0, 11.15), ceil)
    box("wallB", (20.8, 0.5, 11), (0, -7.75, 5.5), wall)
    box("wallFL", (6.4, 0.5, 11), (-7.2, 7.75, 5.5), wall); box("wallFR", (6.4, 0.5, 11), (7.2, 7.75, 5.5), wall)
    box("wallFbelow", (8, 0.5, 3.5), (0, 7.75, 1.75), wall); box("wallFabove", (8, 0.5, 3), (0, 7.75, 9.5), wall)
    for sx in (-1, 1): box(f"wallS{sx}", (0.5, 15, 11), (sx * 10.25, 0, 5.5), wall)
    # wainscot + rail
    box("wsB", (20, 0.12, 3.2), (0, -7.44, 1.6), wains); box("wrB", (20, 0.2, 0.2), (0, -7.4, 3.25), trim)
    for sx in (-1, 1):
        box(f"wsS{sx}", (0.12, 15, 3.2), (sx * 9.94, 0, 1.6), wains); box(f"wrS{sx}", (0.2, 15, 0.2), (sx * 9.9, 0, 3.25), trim)
        box(f"wsF{sx}", (6, 0.12, 3.2), (sx * 7, 7.44, 1.6), wains)
    box("wsFm", (8, 0.12, 3.2), (0, 7.44, 1.6), wains); box("wrF", (20, 0.2, 0.2), (0, 7.4, 3.25), trim)
    # window trim + mullions + curtains
    box("winSill", (8.6, 0.9, 0.2), (0, 7.4, 3.45), trim)
    box("winTop", (8.6, 0.7, 0.25), (0, 7.6, 8.1), trim)
    for sx in (-1, 1): box(f"winSide{sx}", (0.25, 0.7, 4.7), (sx * 4.1, 7.6, 5.75), trim)
    box("mullV", (0.16, 0.5, 4.5), (0, 7.75, 5.75), trim)
    cur = mat("Curtain", (150, 36, 42), 0.85)
    for sx in (-1, 1): box(f"curtain{sx}", (1.4, 0.35, 7.4), (sx * 5.0, 7.25, 6.4), cur, bevel=0.1)
    box("curtainRod", (12, 0.15, 0.15), (0, 7.2, 10.2), mat("Brass", (180, 140, 60), 0.3))
    box("rug", (13, 8.4, 0.05), (0, 0, 0.025), mat("Rug", (128, 36, 40), 0.95))
    box("rugIn", (11.6, 7.0, 0.06), (0, 0, 0.03), mat("RugIn", (150, 60, 52), 0.95))
    # sideboard + vase, pictures, grandma portrait
    dk = mat("DarkWood", (78, 48, 30), 0.45)
    box("sideboard", (5, 1.4, 3.2), (-5.5, -6.7, 1.6), dk, bevel=0.05)
    for x in (-6.7, -4.3): box(f"sbdoor{x}", (2.0, 0.08, 2.4), (x, -5.97, 1.6), mat("DarkWood2", (96, 60, 38), 0.45))
    cyl("vase", 0.35, 1.2, (-6.2, -6.7, 3.8), mat("Vase", (60, 90, 150), 0.25))
    sphere("flowers", 0.55, (-6.2, -6.7, 4.6), (1, 1, 0.8), mat("Flowers", (230, 210, 80), 0.7))
    frame = mat("Frame", (60, 40, 24), 0.4)
    box("pic1", (3.0, 0.12, 2.2), (5.5, -7.44, 6.6), frame); box("pic1c", (2.6, 0.14, 1.8), (5.5, -7.44, 6.6), mat("Canvas1", (120, 170, 200), 0.8))
    box("pic1h", (2.6, 0.15, 0.7), (5.5, -7.44, 6.05), mat("Canvas1b", (80, 140, 70), 0.8))
    box("portrait", (0.12, 2.2, 2.8), (-9.9, 2.5, 6.8), mat("FrameGold", (170, 130, 60), 0.35))
    box("portraitC", (0.14, 1.8, 2.4), (-9.9, 2.5, 6.8), mat("Canvas2", (196, 178, 150), 0.8))
    box("portraitHead", (0.16, 0.8, 0.8), (-9.88, 2.5, 7.0), mat("Skin", SKIN, 0.45))
    box("portraitHair", (0.17, 0.9, 0.35), (-9.87, 2.5, 7.45), mat("GrandmaHair", (220, 220, 225), 0.6))
    box("portraitBody", (0.16, 1.4, 0.7), (-9.88, 2.5, 6.15), mat("GrandmaDress", (110, 70, 120), 0.8))
    # clock on back wall
    ck = empty("clock", (0, -7.28, 8.3))
    cyl("clockRim", 0.98, 0.18, (0, -7.4, 8.3), dk, 32, rot=(PI / 2, 0, 0))
    cyl("clockFace", 0.86, 0.2, (0, -7.38, 8.3), mat("ClockFace", (244, 240, 228), 0.4), 32, rot=(PI / 2, 0, 0))
    blk = mat("Black", (20, 20, 20), 0.4)
    hh = empty("clockH", parent=ck); hh.rotation_euler = (0, 2.1, 0); box("hourHand", (0.09, 0.03, 0.45), (0, 0, 0.2), blk, hh)
    mh = empty("clockM", parent=ck); mh.rotation_euler = (0, -0.6, 0); box("minHand", (0.06, 0.03, 0.7), (0, 0, 0.32), blk, mh)
    sh = empty("clockS", parent=ck); box("secHand", (0.03, 0.03, 0.76), (0, -0.01, 0.3), mat("Red", (200, 30, 30), 0.4), sh)
    P["clock_sec"] = sh
    # pendant lamp
    cyl("cord", 0.04, 3.0, (0, 0, 9.6), blk, 8)
    cone("shade", 1.3, 0.3, 1.0, (0, 0, 7.9), mat("Shade", (40, 72, 52), 0.5), 32)
    bulb_m = emissive("Bulb", (255, 214, 160), 25)
    sphere("bulb", 0.3, (0, 0, 7.35), material=bulb_m)
    P["bulb_m"] = bulb_m
    # table + runner
    tw = tiled("TableWood", "tablewood.png", 0.3, 0.45)
    box("tableTop", (9.6, 4.4, 0.25), (0, 0, 2.725), tw, bevel=0.06)
    for x in (-4.3, 4.3):
        for y in (-1.75, 1.75): box(f"tleg{x}{y}", (0.4, 0.4, 2.6), (x, y, 1.3), tw)
    box("runner", (8.6, 1.3, 0.02), (0, 0, 2.86), mat("Runner", (236, 226, 200), 0.9))
    # chairs
    wood = mat("ChairWood", (100, 62, 38), 0.5); dusty = mat("DustyWood", (146, 134, 118), 1.0)
    frost_m = mat("Frost", (214, 234, 255), 0.25, emit=(170, 210, 255), emit_strength=0.4)
    P["frost"] = []
    for n, (loc, rz) in SEATS.items():
        _, fr = chair("chair_" + n, (loc[0], loc[1], 0), rz, wood, frost_m); P["frost"].append(fr)
    _, fr = chair("chair_Grandma", (2, 3.2, 0), 0, dusty, frost_m, dusty=True); P["frost"].append(fr)
    # place settings
    plate_m = mat("Plate", (246, 246, 242), 0.25); pot_m = mat("Potato", (240, 226, 172), 0.6)
    peas = mat("Peas", (90, 160, 60), 0.5); meat = mat("Meat", (120, 70, 40), 0.6)
    mug = mat("Mug", (70, 110, 160), 0.35)
    for n, (loc, rz) in list(SEATS.items()):
        fx, fy = math.sin(rz), -math.cos(rz); px, py = loc[0] + fx * 2.1, loc[1] + fy * 2.1
        cyl("plate_" + n, 0.72, 0.08, (px, py, 2.89), plate_m, 32)
        sphere("platePot_" + n, 0.28, (px + 0.18, py + 0.1, 3.0), (1, 1, 0.6), pot_m)
        box("plateMeat_" + n, (0.42, 0.32, 0.14), (px - 0.2, py - 0.12, 3.0), meat, bevel=0.04)
        sphere("platePeas_" + n, 0.16, (px - 0.05, py + 0.3, 2.98), (1.3, 1, 0.5), peas)
        lx, ly = -fy, fx  # character's left in world
        cyl("mug_" + n, 0.22, 0.55, (px + lx * 1.0 + fx * 0.2, py + ly * 1.0 + fy * 0.2, 3.13), mug)
        P["plate_" + n] = (px, py)
    # serving
    cyl("potBowl", 0.72, 0.42, (2.6, 0.9, 3.06), plate_m, 32)
    sphere("potMound", 0.62, (2.6, 0.9, 3.3), (1, 1, 0.55), pot_m)
    P["pot"] = Vector((2.6, 0.9, 3.55))
    sphere("gravyBoat", 0.5, (-0.9, 1.0, 3.05), (1.25, 0.72, 0.42), plate_m)
    sphere("gravy", 0.48, (-0.9, 1.0, 3.12), (1.12, 0.62, 0.12), mat("Gravy", (110, 64, 30), 0.15))
    cone("gravySpout", 0.16, 0.05, 0.45, (-0.25, 1.0, 3.22), plate_m, rot=(0, PI / 2 - 0.4, 0))
    P["gravy"] = Vector((-0.9, 1.0, 3.13))
    salt = cyl("salt", 0.15, 0.5, (0, -0.3, 3.1), plate_m); pep = cyl("pepper", 0.15, 0.5, (0, 0.3, 3.1), mat("PepperDark", (50, 46, 44), 0.4))
    for o in (salt, pep): cyl(o.name + "_cap", 0.155, 0.12, (0, 0, 0.3), mat("Silver", (200, 200, 205), 0.2)).parent = o
    P["salt"], P["pepper"] = salt, pep
    box("bread", (1.1, 0.8, 0.35), (-3.3, -0.4, 3.04), mat("Basket", (170, 120, 60), 0.8), bevel=0.08)
    sphere("bun1", 0.3, (-3.5, -0.4, 3.3), (1, 0.8, 0.6), mat("Bun", (200, 140, 70), 0.6))
    sphere("bun2", 0.3, (-3.1, -0.35, 3.3), (1, 0.8, 0.6), mat("Bun", (200, 140, 70), 0.6))
    # sneeze droplets + gravy splash
    drop_m = mat("Droplet", (230, 240, 245), 0.05)
    P["drops"] = [sphere(f"drop{i}", 0.035, (0, 0, -500), material=drop_m, seg=8, rings=4) for i in range(16)]
    P["splash"] = [sphere(f"splash{i}", 0.07, (0, 0, -500), material=mat("Gravy", (110, 64, 30), 0.15), seg=8, rings=4) for i in range(10)]
    # dentures, glue, napkin
    P["dent"], P["dent_hinge"] = dentures()
    P["dent"].location = (0, 0, -500)
    P["glue_table"] = glue("glueTable"); P["glue_table"].location = (0, 0, -500)
    P["napkin"] = box("napkin", (0.9, 0.08, 0.9), (0, 0, -500), mat("Napkin", (248, 248, 248), 0.9), bevel=0.05)
    # lights
    P["lamp"] = light("lamp", "POINT", (0, 0, 7.0), 1400, (255, 190, 120), 0.35, cutoff=45)
    P["fill"] = light("fill", "AREA", (0, -1, 10.7), 250, (255, 214, 170), 9, cutoff=40)
    P["win"] = light("winLight", "AREA", (0, 9.2, 6.0), 300, (120, 130, 220), 7.5, rot=(-PI / 2, 0, 0), cutoff=40)
    P["red"] = light("redUnder", "POINT", (-2, 1.7, 2.95), 0, (255, 40, 30), 0.2, cutoff=8)
    P["cold"] = light("coldFill", "POINT", (0, -4, 8.5), 0, (120, 160, 255), 1.0, cutoff=40)

SEATS = {"Narrator": ((-2, -3.2, 0), PI), "Sister": ((2, -3.2, 0), PI), "Grandpa": ((-2, 3.2, 0), 0.0),
         "Mom": ((-6, 0, 0), PI / 2), "Dad": ((6, 0, 0), -PI / 2)}

def house_box(name, x, y, w, d, h, wall_m, roof_m, face_dir=1, lit=True, rnd=None):
    rnd = rnd or random.Random(1)
    box(name, (w, d, h), (x, y, h / 2), wall_m)
    roof_prism(name + "_roof", x - w / 2 - 0.8, x + w / 2 + 0.8, y - d / 2 - 1.2, y + d / 2 + 1.2, h, h + 6, roof_m)
    fy = y + face_dir * (d / 2 + 0.05)
    warm = emissive("WinWarm", (255, 196, 120), 4.0); dark = mat("WinDark", (30, 36, 52), 0.1)
    trim = mat("TrimWhite", (236, 232, 222), 0.5)
    for wx in (-w / 3, w / 3):
        box(name + f"_wt{wx}", (3.0, 0.2, 3.0), (x + wx, fy, h * 0.55), trim)
        box(name + f"_w{wx}", (2.5, 0.3, 2.5), (x + wx, fy, h * 0.55), warm if (lit and rnd.random() < 0.7) else dark)
    box(name + "_door", (2.4, 0.3, 4.4), (x, fy, 2.2), mat("Door", (90, 50, 36), 0.5))

def build_exterior(P):
    siding = tiled("Siding", "siding.png", 0.2, 0.7); roof_m = tiled("Roof", "roof.png", 0.2, 0.8)
    trim = mat("TrimWhite", (236, 232, 222), 0.5)
    # our house shell (room interior is x±10, y±7.5)
    box("extB", (21.6, 0.3, 11.6), (0, -8.15, 5.8), siding)
    for sx in (-1, 1): box(f"extS{sx}", (0.3, 16.6, 11.6), (sx * 10.65, 0, 5.8), siding)
    box("extFL", (6.6, 0.3, 11.6), (-7.3, 8.15, 5.8), siding); box("extFR", (6.6, 0.3, 11.6), (7.3, 8.15, 5.8), siding)
    box("extFb", (8, 0.3, 3.5), (0, 8.15, 1.75), siding); box("extFa", (8, 0.3, 3.6), (0, 8.15, 9.8), siding)
    box("extSill", (9, 0.8, 0.3), (0, 8.4, 3.4), trim)
    for sx in (-1, 1): box(f"shutter{sx}", (1.6, 0.25, 4.8), (sx * 5.0, 8.35, 5.75), mat("Shutter", (40, 80, 60), 0.6))
    roof_prism("houseRoof", -11.6, 11.6, -9.6, 9.6, 11.6, 17.5, roof_m)
    box("frontDoor", (2.6, 0.3, 5.0), (7.2, 8.35, 2.5), mat("Door", (90, 50, 36), 0.5))
    sphere("doorKnob", 0.12, (6.3, 8.55, 2.5), material=mat("Brass", (180, 140, 60), 0.3))
    sphere("porchBulb", 0.25, (9.0, 8.5, 5.8), material=emissive("PorchBulb", (255, 200, 130), 20))
    P["porch"] = light("porch", "POINT", (9.0, 9.2, 5.8), 250, (255, 190, 120), 0.2, cutoff=20)
    # ground, sidewalk, road
    box("grass", (400, 400, 0.2), (0, 0, -0.12), tiled("Grass", "grass.png", 0.1, 0.9))
    swk = tiled("Sidewalk", "sidewalk.png", 0.25, 0.8)
    box("swkA", (400, 4, 0.1), (0, 16, 0.02), swk); box("swkB", (400, 4, 0.1), (0, 32, 0.02), swk)
    box("path", (3.0, 7.6, 0.1), (7.2, 11.6, 0.02), swk)
    box("road", (400, 12, 0.08), (0, 24, 0.0), tiled("Asphalt", "asphalt.png", 0.15, 0.85))
    yel = mat("RoadLine", (230, 190, 50), 0.6)
    for x in range(-120, 121, 8): box(f"line{x}", (4, 0.3, 0.1), (x, 24, 0.03), yel)
    for x in (-30, 30): box(f"curb{x}", (400, 0.4, 0.3), (0, 18.1 if x < 0 else 29.9, 0.1), mat("Curb", (150, 150, 146), 0.8))
    # neighbours
    rnd = random.Random(5)
    walls = [mat("HouseA", (200, 170, 140), 0.7), mat("HouseB", (150, 170, 190), 0.7), mat("HouseC", (210, 200, 160), 0.7), mat("HouseD", (170, 120, 110), 0.7)]
    for i, x in enumerate((-34, 34, -100, 100)):
        house_box(f"nb{i}", x, 0, 20, 15, 11, walls[i % 4], roof_m, 1, rnd=rnd)
    for i, x in enumerate((-48, -16, 18, 50)):
        house_box(f"ac{i}", x, 46, 20, 15, 11, walls[(i + 1) % 4], roof_m, -1, rnd=rnd)
    # streetlights
    pole = mat("Pole", (50, 54, 58), 0.4); head_m = emissive("StreetBulb", (255, 200, 140), 15)
    P["streetlights"] = []
    for (x, y, d) in ((-15, 16.6, 1), (17, 16.6, 1), (0, 31.4, -1), (-40, 31.4, -1)):
        cyl(f"pole{x}", 0.2, 12, (x, y, 6), pole, 12)
        box(f"arm{x}", (0.25, 3.0, 0.25), (x, y + d * 1.4, 11.9), pole)
        box(f"lamphead{x}", (0.9, 1.4, 0.4), (x, y + d * 2.8, 11.7), head_m)
        P["streetlights"].append(light(f"street{x}", "POINT", (x, y + d * 2.8, 11.0), 1400, (255, 180, 110), 0.5, cutoff=35))
    # trees
    trunk = mat("Trunk", (96, 66, 40), 0.9); leaf = mat("Leaves", (58, 118, 50), 0.85); leaf2 = mat("Leaves2", (70, 132, 56), 0.85)
    for i, (x, y) in enumerate(((-17, 9), (18, 6), (-40, 40), (30, 40), (-90, 9), (85, 10))):
        box(f"trunk{i}", (1.0, 1.0, 7), (x, y, 3.5), trunk)
        box(f"leafA{i}", (6, 6, 4), (x, y, 8.5), leaf, bevel=0.3); box(f"leafB{i}", (4.4, 4.4, 3), (x + 0.4, y - 0.3, 11.5), leaf2, bevel=0.3)
    # parked car
    red = mat("CarRed", (190, 40, 40), 0.3); glass = mat("CarGlass", (40, 50, 70), 0.1); tire = mat("Tire", (25, 25, 25), 0.8)
    box("carBody", (8, 3.4, 1.8), (-8, 21, 1.6), red, bevel=0.2); box("carCab", (4.4, 3.2, 1.6), (-8.4, 21, 3.2), red, bevel=0.2)
    box("carWin", (4.5, 3.25, 1.1), (-8.4, 21, 3.25), glass)
    for wx in (-10.6, -5.4):
        for wy in (19.3, 22.7): cyl(f"wheel{wx}{wy}", 0.85, 0.6, (wx, wy, 0.85), tire, 16, rot=(PI / 2, 0, 0))
    box("mailbox", (0.8, 1.4, 0.9), (4.0, 15.0, 3.6), mat("Mailbox", (40, 60, 120), 0.4), bevel=0.1)
    cyl("mailPost", 0.15, 3.2, (4.0, 15.0, 1.6), mat("Trunk", (96, 66, 40), 0.9))
    for i, x in enumerate((-4.0, -3.2, 3.2, 4.0)):
        box(f"bush{i}", (1.8, 1.4, 1.8), (x * 1.6, 9.2, 0.9), leaf, bevel=0.3)
    P["sun"] = light("sun", "SUN", (0, 0, 50), 0, (255, 150, 90), 2.0, rot=(-1.05, 0, 0.35))

# ================================================================ kitchen (x = -60)
def build_kitchen(P):
    X = -60
    box("kFloor", (22, 16, 0.2), (X, 0, -0.1), tiled("Tiles", "tiles.png", 0.25, 0.4))
    kw = mat("KitchenWall", (220, 222, 200), 0.85)
    box("kWallB", (22, 0.5, 11), (X, 7.25, 5.5), kw); box("kCeil", (22, 16, 0.3), (X, 0, 11.15), mat("Ceiling", (226, 220, 206), 0.9))
    for sx in (-1, 1): box(f"kWallS{sx}", (0.5, 16, 11), (X + sx * 10.75, 0, 5.5), kw)
    box("kWallF", (22, 0.5, 11), (X, -8.25, 5.5), kw)
    white = mat("FridgeWhite", (236, 238, 240), 0.3); icy = mat("Icy", (214, 232, 250), 0.35, emit=(190, 220, 255), emit_strength=0.6)
    box("fridgeLow", (3.6, 3.0, 6.0), (X, 5.0, 3.0), white, bevel=0.1)
    box("fzBack", (3.6, 0.2, 3.0), (X, 6.4, 7.5), icy); box("fzTop", (3.6, 3.0, 0.2), (X, 5.0, 8.9), white)
    for sx in (-1, 1): box(f"fzSide{sx}", (0.2, 3.0, 3.0), (X + sx * 1.7, 5.0, 7.5), white)
    box("fzFloor", (3.2, 2.8, 0.06), (X, 5.0, 6.03), icy)
    box("fzWallL", (0.06, 2.8, 2.8), (X - 1.58, 5.0, 7.5), icy); box("fzWallR", (0.06, 2.8, 2.8), (X + 1.58, 5.0, 7.5), icy)
    box("fzCeil", (3.2, 2.8, 0.06), (X, 5.0, 8.77), icy)
    box("fridgeHandle", (0.15, 0.25, 2.2), (X + 1.4, 3.35, 4.0), mat("Silver", (200, 200, 205), 0.2))
    for i, (mx, mz, c) in enumerate(((-0.9, 4.6, (230, 60, 60)), (0.4, 5.0, (60, 160, 230)), (-0.3, 3.8, (250, 210, 60)))):
        box(f"magnet{i}", (0.3, 0.08, 0.3), (X + mx, 3.48, mz), mat(f"Mag{i}", c, 0.4))
    box("kidDrawing", (1.2, 0.04, 1.5), (X - 0.5, 3.47, 3.3), mat("Paper", (250, 250, 245), 0.9))
    hinge = empty("fzHinge", (X - 1.8, 3.5, 7.5))
    box("fzDoor", (3.6, 0.3, 2.95), (1.8, -0.15, 0), white, hinge, bevel=0.08)
    box("fzHandle", (0.15, 0.25, 1.2), (3.3, -0.4, 0), mat("Silver", (200, 200, 205), 0.2), hinge)
    P["fz_hinge"] = hinge
    rem = empty("remote", (X - 0.2, 4.7, 6.15)); rem.rotation_euler = (0, 0, 0.45)
    box("remBody", (0.55, 1.6, 0.18), (0, 0, 0), mat("Remote", (30, 30, 34), 0.4), rem, bevel=0.05)
    sphere("remPower", 0.08, (0.12, -0.6, 0.09), (1, 1, 0.5), mat("Red", (200, 30, 30), 0.4)).parent = rem
    for i in range(9): box(f"remBtn{i}", (0.1, 0.1, 0.05), (-0.12 + 0.12 * (i % 3), -0.2 + 0.18 * (i // 3), 0.1), mat("Btn", (130, 130, 136), 0.4), rem)
    frost = mat("FrostFlake", (245, 250, 255), 0.4, emit=(220, 235, 255), emit_strength=0.5)
    rnd = random.Random(11)
    for i in range(26):
        box(f"remFrost{i}", (rnd.uniform(0.05, 0.14),) * 2 + (0.03,), (rnd.uniform(-0.25, 0.25), rnd.uniform(-0.75, 0.75), 0.11), frost, rem).rotation_euler = (0, 0, rnd.random())
    ice = mat("Ice", (200, 225, 250), 0.1)
    for i in range(9):
        o = box(f"ice{i}", (0.4, 0.4, 0.35), (X + rnd.uniform(-1.3, 1.3), rnd.uniform(4.0, 6.0), 6.25), ice, bevel=0.06)
        o.rotation_euler = (0, 0, rnd.random())
    box("peasBag", (1.0, 0.8, 0.3), (X + 0.95, 5.6, 6.2), mat("PeasBag", (60, 150, 70), 0.6), bevel=0.08)
    cab = mat("Cabinet", (150, 110, 74), 0.5); top = mat("Counter", (60, 60, 66), 0.3)
    for sx in (-1, 1):
        box(f"counter{sx}", (6.0, 3.0, 3.2), (X + sx * 5.2, 5.4, 1.6), cab, bevel=0.04)
        box(f"ctop{sx}", (6.2, 3.2, 0.25), (X + sx * 5.2, 5.4, 3.3), top)
        box(f"upper{sx}", (6.0, 1.8, 2.6), (X + sx * 5.2, 6.1, 8.0), cab, bevel=0.04)
    P["kitchen"] = light("kitchenL", "POINT", (X, 0, 10.4), 500, (255, 210, 160), 0.5, cutoff=30)
    P["freezer"] = light("freezerL", "POINT", (X, 5.0, 8.4), 0, (170, 210, 255), 0.2, cutoff=9)

# ================================================================ staircase + hallway (x = 60)
def build_stairs(P):
    X = 60; rise = 10 / 12
    sw = tiled("StairWood", "stairwood.png", 0.3, 0.5)
    hw = tiled("Wallpaper2", "wallpaper.png", 0.2, 0.85)
    for i in range(12):
        box(f"step{i}", (6, 1, rise * (i + 1)), (X, i + 0.5, rise * (i + 1) / 2), sw)
        box(f"nose{i}", (6.1, 0.15, 0.1), (X, i + 0.06, rise * (i + 1) - 0.02), mat("StairNose", (80, 52, 34), 0.5))
    box("sFloor", (7, 12, 0.2), (X, -6, -0.1), tiled("Floor", "floor.png", 0.18, 0.55))
    box("hFloor", (7, 12.5, 0.3), (X, 18.25, 9.85), tiled("Floor", "floor.png", 0.18, 0.55))
    for sx in (-1, 1): box(f"sWall{sx}", (0.4, 37, 22), (X + sx * 3.2, 6, 11), hw)
    box("sWallEnd", (7, 0.4, 22), (X, 24.6, 11), hw); box("sWallBack", (7, 0.4, 22), (X, -12.4, 11), hw)
    box("sCeil", (7, 37, 0.3), (X, 6, 21.15), mat("Ceiling", (226, 220, 206), 0.9))
    box("hallDoor", (2.6, 0.2, 5.0), (X, 24.35, 12.5), mat("DoorDark", (40, 26, 20), 0.5))
    box("hallDoorFrame", (3.1, 0.18, 5.3), (X, 24.38, 12.6), mat("TrimWhite", (236, 232, 222), 0.5))
    rail = mat("Rail", (90, 56, 34), 0.45)
    d = Vector((0, 12, 10)); mid = Vector((X + 2.6, 6, 5 + 3.2))
    o = box("handrail", (0.25, d.length, 0.25), mid, rail); o.rotation_euler = (math.atan2(10, 12), 0, 0)
    for i in range(0, 12, 2): box(f"baluster{i}", (0.14, 0.14, 3.2), (X + 2.6, i + 0.5, rise * (i + 1) + 1.6), rail)
    for i, (yy, zz) in enumerate(((2, 6.5), (7, 10.5))):
        box(f"sPic{i}", (0.12, 1.8, 1.4), (X - 2.95, yy, zz), mat("Frame", (60, 40, 24), 0.4))
        box(f"sPicC{i}", (0.14, 1.5, 1.1), (X - 2.95, yy, zz), mat(f"SPicC{i}", ((160, 120, 90), (110, 140, 170))[i], 0.8))
    # light switch
    box("switchPlate", (0.08, 0.5, 0.75), (X + 2.96, 14.5, 13.5), mat("SwitchPlate", (240, 238, 230), 0.4))
    sw_e = empty("switchToggle", (X + 2.9, 14.5, 13.5))
    box("switchLever", (0.12, 0.12, 0.28), (0, 0, 0.1), mat("SwitchLever", (225, 222, 212), 0.4), sw_e)
    P["switch"] = sw_e
    sphere("hallBulb", 0.35, (X, 18, 20.6), material=emissive("HallBulb", (255, 210, 150), 25))
    P["hallbulb_m"] = bpy.data.materials["HallBulb"]
    P["hall"] = light("hallL", "POINT", (X, 18, 20.2), 0, (255, 190, 120), 0.4, cutoff=30)
    P["stairwin"] = light("stairWin", "AREA", (X - 2.6, 4, 16), 0, (180, 200, 255), 4, rot=(0, PI / 2, 0), cutoff=30)
    P["stairfill"] = light("stairFill", "POINT", (X, -6, 8), 0, (150, 170, 230), 1.0, cutoff=25)

def build_world(P):
    w = bpy.data.worlds.new("W"); bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes["Background"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.6
    ramp = nt.nodes.new("ShaderNodeValToRGB"); el = ramp.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*srgb((255, 150, 90)), 1)
    el[1].position = 1.0; el[1].color = (*srgb((36, 44, 104)), 1)
    e = el.new(0.3); e.color = (*srgb((196, 104, 140)), 1)
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.name = "Mix"
    mix.inputs[7].default_value = (*srgb((176, 204, 236)), 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], ramp.inputs["Fac"]); nt.links.new(ramp.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bg.inputs["Color"])
    P["world"] = w

def build_all():
    P = {}
    sc = bpy.context.scene
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    build_world(P); build_dining(P); build_exterior(P); build_kitchen(P); build_stairs(P)
    C = {}
    for n, fn in (("Narrator", hair_narrator), ("Sister", hair_sister), ("Grandpa", hair_grandpa), ("Mom", hair_mom), ("Dad", hair_dad)):
        C[n] = make_char(n, fn)
    gm = bpy.data.objects["Grandpa_shL"]
    P["glue_hand"] = glue("glueHand"); P["glue_hand"].parent = gm; P["glue_hand"].location = (0, 0, -500)
    return P, C
