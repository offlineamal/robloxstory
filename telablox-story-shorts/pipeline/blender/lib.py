"""Helpers: meshes, materials, fast keyframing (Blender 4.4+/5.x)."""
import bpy, bmesh, math
from mathutils import Vector, Quaternion, Euler

FPS = 30

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.55, emit=None, emit_strength=0.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(color), 1)
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = 0.25
    except KeyError: pass
    if emit is not None:
        b.inputs["Emission Color"].default_value = (*srgb(emit), 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def srgb(c):
    """0-255 sRGB tuple -> linear floats."""
    def f(v):
        v = v / 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return tuple(f(v) for v in c[:3])

def img_mat(name, path, rough=0.6, alpha=False):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tex = nt.nodes.new("ShaderNodeTexImage"); tex.image = bpy.data.images.load(path, check_existing=True)
    tex.interpolation = "Closest" if not alpha else "Linear"
    nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    try: b.inputs["Specular IOR Level"].default_value = 0.2
    except KeyError: pass
    if alpha:
        nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
    return m, tex

# ---------------------------------------------------------------- meshes
def light(name, kind, loc, energy, color, size=0.5, rot=(0, 0, 0), cutoff=None, shadow=True):
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = srgb(color)
    if kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    elif kind == "AREA": ld.size = size
    elif kind == "SUN": ld.angle = math.radians(size)
    ld.use_shadow = shadow
    if cutoff:
        try: ld.use_custom_distance = True; ld.cutoff_distance = cutoff
        except AttributeError: pass
    ob = link(bpy.data.objects.new(name, ld)); ob.location = loc; ob.rotation_euler = rot
    return ob

def emit_index(m):
    b = m.node_tree.nodes["Principled BSDF"]
    return list(b.inputs).index(b.inputs["Emission Strength"])

def link(ob, coll=None):
    (coll or bpy.context.scene.collection).objects.link(ob); return ob

def box(name, size, loc=(0, 0, 0), material=None, parent=None, coll=None, bevel=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), coll); ob.location = loc
    if material: me.materials.append(material)
    if parent: ob.parent = parent
    if bevel > 0:
        md = ob.modifiers.new("bev", "BEVEL"); md.width = bevel; md.segments = 2
    return ob

def atlas_box(name, size, material, coll=None):
    """Box whose 6 faces map to a 3x2 atlas: [front(-Y), back(+Y), right(-X)] / [left(+X), top, bottom]."""
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    V = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz), (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)]
    F = {  # verts in CCW order seen from outside, starting bottom-left of the texture cell
        "front": (0, 1, 5, 4), "back": (2, 3, 7, 6), "right": (3, 0, 4, 7),
        "left": (1, 2, 6, 5), "top": (4, 5, 6, 7), "bottom": (3, 2, 1, 0)}
    cell = {"front": (0, 1), "back": (1, 1), "right": (2, 1), "left": (0, 0), "top": (1, 0), "bottom": (2, 0)}
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bv = [bm.verts.new(v) for v in V]
    uvl = bm.loops.layers.uv.new("UVMap")
    for k, idx in F.items():
        f = bm.faces.new([bv[i] for i in idx])
        cx, cy = cell[k]
        uvs = [(0, 0), (1, 0), (1, 1), (0, 1)]
        for loop, (u, v) in zip(f.loops, uvs):
            loop[uvl].uv = ((cx + u) / 3.0, (cy + v) / 2.0)
    bm.normal_update(); bm.to_mesh(me); bm.free()
    me.materials.append(material)
    return link(bpy.data.objects.new(name, me), coll)

def cyl(name, r, h, loc=(0, 0, 0), material=None, verts=24, coll=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r, depth=h)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), coll); ob.location = loc; ob.rotation_euler = rot
    if material: me.materials.append(material)
    return ob

def cone(name, r1, r2, h, loc=(0, 0, 0), material=None, verts=24, coll=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r1, radius2=r2, depth=h)
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), coll); ob.location = loc; ob.rotation_euler = rot
    if material: me.materials.append(material)
    return ob

def sphere(name, r, loc=(0, 0, 0), scale=(1, 1, 1), material=None, coll=None, seg=24, rings=12):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for f in bm.faces: f.smooth = True
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me), coll); ob.location = loc; ob.scale = scale
    if material: me.materials.append(material)
    return ob

def empty(name, loc=(0, 0, 0), parent=None, coll=None):
    ob = link(bpy.data.objects.new(name, None), coll); ob.empty_display_size = 0.3
    if parent: ob.parent = parent
    ob.location = loc
    return ob

def smooth(ob):
    for p in ob.data.polygons: p.use_smooth = True

# ---------------------------------------------------------------- animation (fast path)
_INTERP = {"CONSTANT": 0, "LINEAR": 1, "BEZIER": 2}

def _keep(values, interp):
    n = len(values); keep = []
    for i in range(n):
        if i == 0 or i == n - 1: keep.append(i); continue
        if interp == "CONSTANT":
            if values[i] != values[i - 1]: keep.append(i)
        elif not (values[i] == values[i - 1] == values[i + 1]):
            keep.append(i)
    return keep

def curve(idblock, path, index, values, interp="LINEAR", start_frame=1):
    """Write one value per frame (frame = start_frame + i); redundant keys are dropped."""
    if idblock.animation_data is None: idblock.animation_data_create()
    ad = idblock.animation_data
    if ad.action is None:
        ad.action = bpy.data.actions.new(idblock.name + "_act")
    act = ad.action
    try:
        fc = act.fcurve_ensure_for_datablock(idblock, path, index=index)
    except AttributeError:
        fc = act.fcurves.find(path, index=index) or act.fcurves.new(path, index=index)
    keep = _keep(values, interp)
    fc.keyframe_points.clear()
    fc.keyframe_points.add(len(keep))
    co = []
    for i in keep: co += [start_frame + i, float(values[i])]
    fc.keyframe_points.foreach_set("co", co)
    fc.keyframe_points.foreach_set("interpolation", [_INTERP[interp]] * len(keep))
    fc.update()
    return fc

def smoothstep(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def lerp(a, b, x):
    return a + (b - a) * x

def vlerp(a, b, x):
    return Vector(a).lerp(Vector(b), x)

def noise1(t, seed=0.0):
    """Smooth pseudo-noise in [-1,1]."""
    return (math.sin(t * 1.7 * 6.283 + seed * 3.1) * 0.5 + math.sin(t * 2.9 * 6.283 + seed * 7.7) * 0.3
            + math.sin(t * 4.3 * 6.283 + seed * 1.3) * 0.2)
