"""Renders a lineup preview of the 5 characters (front, 3/4) -> test/characters.png"""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy
from mathutils import Vector
import sets
from lib import light, srgb
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P = {}; sets.build_world(P)
C = {}
order = [("Grandpa", sets.hair_grandpa), ("Dad", sets.hair_dad), ("Mom", sets.hair_mom), ("Narrator", sets.hair_narrator), ("Sister", sets.hair_sister)]
for i, (n, fn) in enumerate(order):
    c = sets.make_char(n, fn); C[n] = c
    c.root.location = ((i - 2) * 3.2, 0, 0); c.root.rotation_euler = (0, 0, 0.25 * (i - 2) / 2)
    c.fork.location = (0, 0, -500)
    for s_ in (c.shR, c.shL): s_.rotation_euler = (0, 0, 0)
    face = ["stern", "neutral", "smile", "neutral", "laughbig"][i]
    c.face_nt.nodes["Mapping"].inputs[1].default_value[0], c.face_nt.nodes["Mapping"].inputs[1].default_value[1] = sets.face_offset(face)
if n == "Sister": pass
C["Sister"].root.scale = (1, 1, 1)
sets.box("floorP", (40, 20, 0.2), (0, 0, -0.1), sets.mat("Studio", (110, 116, 124), 0.8))
sets.box("wallP", (40, 0.2, 20), (0, 6, 10), sets.mat("StudioWall", (150, 168, 190), 0.9))
light("key", "AREA", (-6, -12, 12), 2500, (255, 236, 214), 8, rot=(math.radians(55), 0, math.radians(-25)))
light("fillP", "AREA", (8, -10, 6), 700, (200, 220, 255), 8, rot=(math.radians(70), 0, math.radians(35)))
light("rim", "AREA", (0, 8, 10), 900, (255, 255, 255), 10, rot=(math.radians(-50), 0, 0))
P["world"].node_tree.nodes["Background"].inputs[1].default_value = 0.4
cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -22, 4.2); cd.lens = 50
cam.rotation_euler = (Vector((0, 0, 2.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
r = sc.render; r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y = 1920, 1080
sc.eevee.taa_render_samples = 32
sc.view_settings.view_transform = "AgX"
r.filepath = os.path.join(D, "..", "test", "characters.png"); r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
# close-up of heads
cam.location = (0, -12, 5.2); cd.lens = 60
cam.rotation_euler = (Vector((0, 0, 4.7)) - cam.location).to_track_quat("-Z", "Y").to_euler()
r.filepath = os.path.join(D, "..", "test", "characters_heads.png"); bpy.ops.render.render(write_still=True)
