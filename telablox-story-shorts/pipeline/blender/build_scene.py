"""blender -b -P build_scene.py  -> builds, animates and saves the_last_laugh.blend"""
import sys, os, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import bpy, math
import sets, shots

t0 = time.time()
sc = bpy.context.scene
P, C = sets.build_all()
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = "AUTO"; cd.sensor_width = 36; cd.clip_start = 0.1; cd.clip_end = 600
cd.dof.use_dof = True
cuts = shots.animate(P, C, cam)
print("animated in", round(time.time() - t0, 1), "s;", len(cuts), "shots")

sc.frame_start, sc.frame_end = 1, shots.NF
r = sc.render
r.fps = 30; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
for eng in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
    try: r.engine = eng; break
    except TypeError: pass
ee = sc.eevee
HQ = dict(taa_render_samples=int(os.environ.get("TLL_SAMPLES", "12")), use_shadows=True, shadow_ray_count=1, shadow_step_count=4,
          use_raytracing=os.environ.get("TLL_RT", "0") == "1", ray_tracing_method="SCREEN", fast_gi_method="GLOBAL_ILLUMINATION",
          shadow_pool_size=os.environ.get("TLL_POOL", "1024"), use_volumetric_shadows=False, clamp_surface_indirect=10.0)
for k, v in HQ.items():
    try: setattr(ee, k, v)
    except Exception as e: print("eevee skip", k, e)
r.use_motion_blur = False
# smaller light sources: crisper shadows, far less penumbra noise at low sample counts (fast + smooth)
for l in bpy.data.lights:
    if l.type in ("POINT", "SPOT"): l.shadow_soft_size = min(l.shadow_soft_size, 0.1)
    if l.type == "AREA": l.size = min(l.size, 3.0); l.size_y = min(l.size_y, 3.0)
try:
    ro = ee.ray_tracing_options; ro.resolution_scale = "2"; ro.use_denoise = True; ro.trace_max_roughness = 0.6
except Exception as e: print("rt opts skip", e)
r.filter_size = 1.2
r.image_settings.file_format = "JPEG"; r.image_settings.quality = 97
r.filepath = os.path.join(D, "..", "frames", "f_")
vs = sc.view_settings
try:
    vs.view_transform = "AgX"; vs.look = "AgX - Medium High Contrast"
except Exception as e: print("look skip", e)
with open(os.path.join(D, "cuts.txt"), "w") as f:
    for fr, where in cuts: f.write(f"{fr} {where}\n")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "the_last_laugh.blend"))
print("saved in", round(time.time() - t0, 1), "s")
