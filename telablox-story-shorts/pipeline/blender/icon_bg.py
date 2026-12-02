"""Daytime render of the street map for the profile-icon background -> test/icon_bg.png (square)"""
import bpy, math, os, sys
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(1)
D = os.path.dirname(bpy.data.filepath)
w = sc.world; nt = w.node_tree
ramp = [n for n in nt.nodes if n.type == "VALTORGB"][0]; el = ramp.color_ramp.elements
def lin(c): return tuple(((v / 255) ** 2.2) for v in c) + (1,)
el[0].color = lin((200, 230, 255)); el[-1].color = lin((70, 150, 245))
for e in el[1:-1]: e.color = lin((140, 195, 255))
nt.nodes["Background"].inputs[1].default_value = 1.4
for l in bpy.data.lights:
    if l.type == "SUN": l.energy = 4.5; l.color = (1.0, 0.96, 0.88)
    elif l.name.startswith(("street", "porch")): l.energy *= 0.2
cam = sc.camera
if cam.animation_data: cam.animation_data_clear()
if cam.data.animation_data: cam.data.animation_data_clear()
cam.location = (-14, 30, 6.5); cam.data.lens = 24
cam.rotation_euler = (Vector((6, 8, 5.5)) - cam.location).to_track_quat("-Z", "Y").to_euler()
cam.data.dof.use_dof = False
r = sc.render; r.resolution_x = r.resolution_y = 1080; sc.eevee.taa_render_samples = 16
r.filepath = os.path.join(D, "..", "test", "icon_bg.png"); r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
