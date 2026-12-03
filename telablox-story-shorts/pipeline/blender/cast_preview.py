"""Lineup of every character in rbx/out/manifest.json -> test/cast.png (front, slight 3/4)."""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy
from mathutils import Vector
import sets
from lib import light
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P = {}; sets.build_world(P)
names = list(sets.MAN.keys()); n = len(names)
for i, nm in enumerate(names):
    c = sets.make_char(nm, None); c.root.location = ((i - (n - 1) / 2) * 3.0, 0, 0); c.root.rotation_euler = (0, 0, 0.15)
    c.fork.location = (0, 0, -500)
    m = c.face_nt.nodes["Mapping"].inputs[1].default_value; m[0], m[1] = sets.face_offset("smile")
sets.box("floorP", (60, 20, 0.2), (0, 0, -0.1), sets.mat("Studio", (110, 116, 124), 0.8))
sets.box("wallP", (60, 0.2, 20), (0, 6, 10), sets.mat("StudioWall", (150, 168, 190), 0.9))
light("key", "AREA", (-6, -14, 12), 3500, (255, 236, 214), 3, rot=(math.radians(55), 0, math.radians(-20)))
light("fillP", "AREA", (10, -12, 6), 1200, (200, 220, 255), 3, rot=(math.radians(70), 0, math.radians(35)))
P["world"].node_tree.nodes["Background"].inputs[1].default_value = 0.5
cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -40, 4.0); cd.lens = 42
cam.rotation_euler = (Vector((0, 0, 3.0)) - cam.location).to_track_quat("-Z", "Y").to_euler()
r = sc.render; r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y = 2400, 700
sc.eevee.taa_render_samples = 16; sc.view_settings.view_transform = "AgX"
r.filepath = os.path.join(D, "..", "test", "cast.png"); r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
print("CAST", names)
