"""Horror thumbnail: Grandpa's evil grin up front, red under-light, terrified family in the dark, vertical 1080x1920 -> test/thumb_chars.png"""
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
CAST = [("Narrator", sets.hair_narrator, -2.95, 3.0, 1.75, "terrified", 0.22), ("Mom", sets.hair_mom, -1.55, 1.2, 0.75, "crying", 0.14),
        ("Grandpa", sets.hair_grandpa, 0.0, -0.6, 0.0, "evilgrin", 0.0), ("Dad", sets.hair_dad, 1.55, 1.2, 0.75, "terrified", -0.14),
        ("Sister", sets.hair_sister, 2.95, 3.0, 1.75, "tremble", -0.22)]
for n, fn, x, y, z, face, rz in CAST:
    c = sets.make_char(n, fn)
    c.root.location = (x, y, z); c.root.rotation_euler = (0, 0, rz)
    c.fork.location = (0, 0, -500)
    for s_ in (c.shR, c.shL): s_.rotation_euler = (0, 0, 0)
    mp = c.face_nt.nodes["Mapping"].inputs[1].default_value; mp[0], mp[1] = sets.face_offset(face)
    if n == "Grandpa":  # glasses off (the grin face has its own eyes), head tilted like the horror shots
        for o in c.acc: o.hide_render = True
        c.neck.rotation_euler = (0.08, 0, 0.16)
wall = sets.tiled("WallpaperT", "wallpaper.png", 0.2, 0.85)
box("wallT", (40, 0.3, 30), (0, 5.2, 12), wall)
box("floorT", (40, 20, 0.2), (0, 0, -0.1), sets.tiled("FloorT", "floor.png", 0.18, 0.55))
box("wainscot", (40, 0.35, 2.6), (0, 5.0, 1.3), sets.mat("Wainscot", (110, 66, 40), 0.5))
sp = light("redUnderT", "SPOT", (0.0, -2.1, 3.4), 520, (255, 30, 20), 0.1, rot=(math.radians(135), 0, 0))
sp.data.spot_size = math.radians(38); sp.data.spot_blend = 0.6
light("redFace", "SPOT", (0.0, -3.6, 2.2), 1400, (255, 40, 25), 0.1, rot=(math.radians(62), 0, 0)) if False else None
light("moon", "AREA", (6, -6, 9), 260, (110, 140, 255), 3, rot=(math.radians(55), 0, math.radians(40)))
light("backBlue", "AREA", (0, 4.0, 8), 220, (90, 120, 255), 3, rot=(math.radians(-70), 0, 0))
P["world"].node_tree.nodes["Background"].inputs[1].default_value = 0.03
cd = bpy.data.cameras.new("C"); cam = bpy.data.objects.new("C", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (0, -4.6, 4.75); cd.lens = 30; cd.sensor_fit = "AUTO"; cd.sensor_width = 36
cam.rotation_euler = (Vector((0, 0.6, 5.35)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.dof.use_dof = True; cd.dof.focus_distance = 4.0; cd.dof.aperture_fstop = 2.2
r = sc.render; r.engine = "BLENDER_EEVEE"; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
sc.eevee.taa_render_samples = 48
try: sc.eevee.shadow_pool_size = "1024"
except Exception: pass
sc.view_settings.view_transform = "AgX"
try: sc.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
r.filepath = os.path.join(D, "..", "test", "thumb_horror.png"); r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
