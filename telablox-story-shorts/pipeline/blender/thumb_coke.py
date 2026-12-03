"""Coke Town thumbnail still: the new kid raises a glowing bottle of WATER in the cafeteria, everyone else is stunned
holding red cans, the principal smirks behind him.  blender -b coke_town.blend -P thumb_coke.py  -> test/thumb_coke.png"""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import sets
from lib import light, srgb

sc = bpy.context.scene
sc.frame_set(1430)
# freeze everything at this frame, then pose by hand
for idb in list(bpy.data.objects) + list(bpy.data.materials) + list(bpy.data.lights) + list(bpy.data.cameras) + list(bpy.data.worlds):
    if idb.animation_data: idb.animation_data_clear()
    nt = getattr(idb, "node_tree", None)
    if nt is not None and nt.animation_data: nt.animation_data_clear()
O = bpy.data.objects
PI = math.pi

def face(n, f):
    mp = bpy.data.materials[n + "_face"].node_tree.nodes["Mapping"].inputs[1].default_value
    mp[0], mp[1] = sets.face_offset(f)

def place(n, loc, rz, sitting=True, shR=(0, 0, 0), shL=(0, 0, 0), neck=(0, 0, 0)):
    O[n + "_root"].location = loc; O[n + "_root"].rotation_euler = (0, 0, rz); O[n + "_root"].scale = (1, 1, 1)
    h = -PI / 2 if sitting else 0.0
    O[n + "_hipR"].rotation_euler = (h, 0, 0); O[n + "_hipL"].rotation_euler = (h, 0, 0)
    O[n + "_shR"].rotation_euler = shR; O[n + "_shL"].rotation_euler = shL; O[n + "_neck"].rotation_euler = neck

def hide(n): O[n + "_root"].location = (0, 0, -500)

for n in ("Mom", "Dad", "Grandpa", "Grandma", "Fairy", "Kid2", "Kid3", "Sister"): hide(n)
# hero: the new kid, bottle raised high
place("NewKid", (201.2, -3.2, 0), PI, True, shR=(-2.8, 0, -0.12), shL=(-0.5, 0, -0.35), neck=(0.12, 0, 0.12)); face("NewKid", "grin")
bot = O["newBottle"]; bot.location = (0, -0.1, -2.0); bot.rotation_euler = (PI / 2 + 0.35, 0, 0); bot.scale = (2.1, 2.1, 2.1)
O["newBottle_c"].location = (0, 0, -500)
bm = bpy.data.materials["ClearWater"].node_tree.nodes["Principled BSDF"]; bm.inputs["Emission Strength"].default_value = 4.0
bm.inputs["Emission Color"].default_value = (*srgb((150, 215, 255)), 1)
# everyone else: stunned, holding cola
place("Narrator", (198.9, -3.3, 0), PI, True, shR=(-1.45, 0, 0.1), shL=(-1.2, 0, 0), neck=(0.25, 0, -0.45)); face("Narrator", "shocked")
O["narrCan"].location = (0, -0.1, -1.75)
place("Kid1", (197.0, -6.0, 0), PI - 0.3, False, shR=(-1.3, 0, 0), shL=(-2.6, 0, -0.5), neck=(0.2, 0, -0.35)); face("Kid1", "terrified")
place("Principal", (202.75, -8.2, 0), PI + 0.15, False, shR=(-1.45, 0, 0.2), shL=(0, 0, -0.05), neck=(0.05, 0, 0.3)); face("Principal", "smug")
O["prinCan"].location = (0, -0.1, -1.75)
place("LunchLady", (199.2, -8.6, 0), PI - 0.35, False, shR=(-2.7, 0, 0.3), shL=(-2.7, 0, -0.3), neck=(0.1, 0, -0.2)); face("LunchLady", "shocked")
for i in range(10): O[f"stackCan{i}"].location = (0, 0, -500)
O["ladyTray"].location = (0, 0, -500)
for i in range(5): O[f"tableTray{i}"].location = (0, 0, -500); O["toothSparkle"].location = (0, 0, -500)
# lights: cold blue water glow vs warm cola-red rim
for nm, e in (("glowL", 0), ("rainbowL", 0), ("evilL", 0)): bpy.data.lights[nm].energy = e
light("waterGlow", "POINT", (202.9, -2.4, 7.4), 2600, (140, 210, 255), 0.1, cutoff=25)
light("waterFace", "AREA", (201.2, 1.0, 6.5), 900, (170, 220, 255), 2, rot=(math.radians(-60), 0, 0))
light("colaRimL", "AREA", (195.5, -9.5, 7), 2200, (255, 40, 30), 3, rot=(math.radians(60), 0, math.radians(-150)))
light("colaRimR", "AREA", (207.5, -9.5, 7), 2200, (255, 40, 30), 3, rot=(math.radians(60), 0, math.radians(150)))
for nm in ("cafeA", "cafeB", "cafeC", "cafeD"): bpy.data.lights[nm].energy *= 0.45
w = bpy.data.worlds["W"].node_tree.nodes["Background"]; w.inputs[1].default_value = 0.05
# camera: low on the table side, looking up at the raised bottle
cam = sc.camera; cd = cam.data
cam.location = (201.0, 2.6, 5.4); cd.lens = 22
tgt = Vector((201.0, -3.6, 5.9))
cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = (Vector((201.2, -3.2, 4.8)) - cam.location).length; cd.dof.aperture_fstop = 2.8
ee = sc.eevee; ee.taa_render_samples = 48
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.file_format = "PNG"; r.filepath = os.path.join(D, "..", "test", "thumb_coke.png")
bpy.context.view_layer.update()
p = world_to_camera_view(sc, cam, O["newBottle"].matrix_world.translation)
print("BOTTLE_PX", round(p.x * 1080), round((1 - p.y) * 1920))
h = O["NewKid_neck"].matrix_world.translation + Vector((0, 0, 0.6))
p = world_to_camera_view(sc, cam, h); print("HEAD_PX", round(p.x * 1080), round((1 - p.y) * 1920))
bpy.ops.render.render(write_still=True)
