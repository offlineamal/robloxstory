"""Thumbnail background: the family posed against the dining-room wallpaper, vertical 1080x1920 -> test/thumb_chars.png"""
import sys, os, math
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy
from mathutils import Vector
import sets
from lib import light, box
sc = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
P = {}; sets.build_world(P)
# (name, hair fn, x, y, face, turn)
CAST = [("Narrator", sets.hair_narrator, -2.95, 3.0, 1.75, "terrified", 0.22), ("Mom", sets.hair_mom, -1.55, 1.2, 0.75, "shocked", 0.14),
        ("Grandpa", sets.hair_grandpa, 0.0, -0.6, 0.0, "laughbig", 0.0), ("Dad", sets.hair_dad, 1.55, 1.2, 0.75, "worried", -0.14),
        ("Sister", sets.hair_sister, 2.95, 3.0, 1.75, "holding", -0.22)]
for n, fn, x, y, z, face, rz in CAST:
    c = sets.make_char(n, fn)
    c.root.location = (x, y, z); c.root.rotation_euler = (0, 0, rz)
    c.fork.location = (0, 0, -500)
    for s_ in (c.shR, c.shL): s_.rotation_euler = (0, 0, 0)
    mp = c.face_nt.nodes["Mapping"].inputs[1].default_value; mp[0], mp[1] = sets.face_offset(face)
    if n == "Grandpa":  # arms up, mid-laugh
        c.neck.rotation_euler = (-0.1, 0, 0)
wall = sets.tiled("WallpaperT", "wallpaper.png", 0.2, 0.85)
box("wallT", (40, 0.3, 30), (0, 5.2, 12), wall)
box("floorT", (40, 20, 0.2), (0, 0, -0.1), sets.tiled("FloorT", "floor.png", 0.18, 0.55))
box("wainscot", (40, 0.35, 2.6), (0, 5.0, 1.3), sets.mat("Wainscot", (110, 66, 40), 0.5))
light("key", "AREA", (-5, -9, 11), 2200, (255, 214, 160), 3, rot=(math.radians(50), 0, math.radians(-25)))
light("fillT", "AREA", (7, -8, 5), 500, (190, 210, 255), 3, rot=(math.radians(70), 0, math.radians(40)))
light("rimT", "AREA", (0, 2.6, 9), 350, (255, 200, 150), 3, rot=(math.radians(-60), 0, 0))
light("lampT", "POINT", (0, -1.5, 9.5), 600, (255, 180, 110), 0.1)
cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -8.2, 6.6); cd.lens = 30; cd.sensor_fit = "AUTO"; cd.sensor_width = 36
cam.rotation_euler = (Vector((0, 0.6, 5.3)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = 7.9; cd.dof.aperture_fstop = 4.0
r = sc.render; r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.eevee.taa_render_samples = 48
try: sc.eevee.shadow_pool_size = "1024"
except Exception: pass
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
r.filepath = os.path.join(D, "..", "test", "thumb_chars.png"); r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
