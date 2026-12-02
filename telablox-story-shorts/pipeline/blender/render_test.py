"""blender -b the_last_laugh.blend -P render_test.py -- 290,200,... outdir : renders listed frames, prints seconds/frame"""
import bpy, sys, time, os
a = sys.argv[sys.argv.index("--") + 1:]; frames = [int(x) for x in a[0].split(",")]; out = os.path.abspath(a[1]); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; t0 = time.time()
for f in frames:
    sc.frame_set(f); sc.render.filepath = os.path.join(out, f"f_{f:04d}.jpg")
    t = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - t, 2), "s"); time.sleep(0.25)
print("TOTAL", round(time.time() - t0, 1))
