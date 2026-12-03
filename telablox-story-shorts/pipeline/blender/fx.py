"""Reusable effects. flame(): real-looking animated fire + smoke for any set.

Fire = crossed billboard planes with a procedural shader (4D noise scrolling upward, tapering
flame shape, red -> orange -> yellow ramp, blended alpha, no shadows). Time comes from a driver
on #frame, so it animates in headless renders without baking. Keep emission modest: under AgX,
strong red/orange emission washes out to pink/white.

Usage (in a sets file):   from fx import flame
    fires = [flame("fire0", (x, y, z), 1.0), ...]   # each is an empty; animate its scale to grow / flicker / hide
    # e.g. per frame: scale = (0.7*grow, 0.7*grow, 0.7*grow*(1 + 0.12*noise1(t*3, i))), or (0,0,0) when off
Pair it with an orange point light (soft_size <= 0.3, shadow=False) whose energy flickers gently.
Keep that light's shadows OFF: with shadows it overflowed the shadow pool and strobed the scene every other frame.
"""
import bpy, bmesh, random, math
from lib import link, empty, srgb
PI = math.pi

def fire_mat(name="FireFX", smoke=False):
    """Animated procedural flame / smoke for crossed billboard planes (UV v = 0 bottom .. 1 top).
    Time comes from a driver on #frame, so it animates in headless renders without baking."""
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links.new
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial")
    uv = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); L(uv.outputs["UV"], sep.inputs[0])
    tval = N.new("ShaderNodeValue"); tval.name = "FireTime"
    d = tval.outputs[0].driver_add("default_value").driver; d.type = "SCRIPTED"; d.expression = "frame/30"
    oi = N.new("ShaderNodeObjectInfo")
    def M(op, a, b=None, clamp=False):
        n = N.new("ShaderNodeMath"); n.operation = op; n.use_clamp = clamp
        for k, v in enumerate((a, b)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[k].default_value = v
            else: L(v, n.inputs[k])
        return n.outputs[0]
    u, v = sep.outputs[0], sep.outputs[1]
    # noise coords scroll upward over time
    speed = 0.9 if smoke else 2.6
    sx = M("MULTIPLY", u, 2.2 if not smoke else 1.6)
    sy = M("SUBTRACT", M("MULTIPLY", v, 3.0 if not smoke else 2.0), M("MULTIPLY", tval.outputs[0], speed))
    comb = N.new("ShaderNodeCombineXYZ"); L(sx, comb.inputs[0]); L(sy, comb.inputs[1]); L(M("MULTIPLY", oi.outputs["Random"], 37.0), comb.inputs[2])
    nz = N.new("ShaderNodeTexNoise"); nz.noise_dimensions = "4D"
    nz.inputs["Scale"].default_value = 2.4 if not smoke else 1.8
    nz.inputs["Detail"].default_value = 6.0; nz.inputs["Roughness"].default_value = 0.6
    nz.inputs["Distortion"].default_value = 0.6 if not smoke else 0.3
    L(comb.outputs[0], nz.inputs["Vector"]); L(M("MULTIPLY", tval.outputs[0], 0.7), nz.inputs["W"])
    n = M("SUBTRACT", nz.outputs["Fac"], 0.5)
    # flame body: wide at the bottom, tapering, wobbling sideways with the noise
    du = M("ABSOLUTE", M("SUBTRACT", M("ADD", u, M("MULTIPLY", n, M("MULTIPLY", v, 0.5))), 0.5))
    if not smoke:
        width = M("SUBTRACT", 0.5, M("MULTIPLY", v, 0.42))
        side = M("SUBTRACT", 1.0, M("DIVIDE", du, width), clamp=True)
        vert = M("SUBTRACT", 1.0, v, clamp=True)
        base = M("MULTIPLY", M("POWER", side, 0.8), M("POWER", vert, 0.55))
        bottom = M("MINIMUM", M("MULTIPLY", v, 8.0), 1.0)
        I = M("ADD", M("MULTIPLY", base, bottom), M("MULTIPLY", n, 1.1), clamp=True)
        ramp = N.new("ShaderNodeValToRGB"); L(I, ramp.inputs[0]); cr = ramp.color_ramp; cr.interpolation = "EASE"
        stops = [(0.0, (0, 0, 0), 0.0), (0.2, (0, 0, 0), 0.0), (0.28, (170, 30, 0), 0.8), (0.42, (255, 80, 0), 1.0),
                 (0.62, (255, 140, 10), 1.0), (0.85, (255, 200, 70), 1.0)]
        while len(cr.elements) < len(stops): cr.elements.new(0.5)
        for el, (p, c, a) in zip(cr.elements, stops): el.position = p; el.color = (*srgb(c), a)
        em = N.new("ShaderNodeEmission"); L(ramp.outputs["Color"], em.inputs["Color"])
        L(M("ADD", 0.9, M("MULTIPLY", I, 2.4)), em.inputs["Strength"])
        tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
        L(ramp.outputs["Alpha"], mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2])
        L(mix.outputs[0], out.inputs["Surface"])
    else:
        width = M("ADD", 0.2, M("MULTIPLY", v, 0.3))
        side = M("SUBTRACT", 1.0, M("DIVIDE", du, width), clamp=True)
        fade = M("MULTIPLY", M("MINIMUM", M("MULTIPLY", v, 4.0), 1.0), M("SUBTRACT", 1.0, v, clamp=True))
        a = M("MULTIPLY", M("MULTIPLY", side, fade), M("ADD", 0.35, M("MULTIPLY", nz.outputs["Fac"], 1.0)))
        a = M("MULTIPLY", M("SUBTRACT", a, 0.15, clamp=True), 0.9, clamp=True)
        dif = N.new("ShaderNodeBsdfDiffuse"); dif.inputs["Color"].default_value = (*srgb((66, 62, 60)), 1)
        tr = N.new("ShaderNodeBsdfTransparent"); mix = N.new("ShaderNodeMixShader")
        L(a, mix.inputs[0]); L(tr.outputs[0], mix.inputs[1]); L(dif.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = "BLENDED"
    except Exception: m.blend_method = "BLEND"
    try: m.use_backface_culling = False
    except Exception: pass
    return m

def billboard(name, w, h, material, parent, rz, z0=0.0):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((-w / 2, 0, z0), (w / 2, 0, z0), (w / 2, 0, z0 + h), (-w / 2, 0, z0 + h))]
    f = bm.faces.new(vs); uvl = bm.loops.layers.uv.new("UVMap")
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uvl].uv = c
    bm.to_mesh(me); bm.free()
    ob = link(bpy.data.objects.new(name, me)); me.materials.append(material)
    ob.parent = parent; ob.rotation_euler = (0, 0, rz); ob.visible_shadow = False
    return ob

def flame(name, loc, s=1.0):
    """Real-looking fire: 3 crossed animated flame sheets + a smaller hot core + a rising smoke column."""
    e = empty(name, loc)
    fm, sm = fire_mat("FireFX"), fire_mat("SmokeFX", smoke=True)
    rnd = random.Random(hash(name) & 0xffff)
    for k in range(3):
        billboard(name + f"_f{k}", 4.4 * s, 6.8 * s, fm, e, k * PI / 3 + rnd.uniform(-0.2, 0.2))
    for k in range(2):
        o = billboard(name + f"_c{k}", 2.6 * s, 4.2 * s, fm, e, PI / 6 + k * PI / 2); o.location = (rnd.uniform(-0.3, 0.3) * s, 0, 0)
    for k in range(2):
        billboard(name + f"_s{k}", 9.0 * s, 15.0 * s, sm, e, k * PI / 2 + 0.3, z0=3.4 * s)
    return e
