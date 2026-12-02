import bpy, time
r = bpy.context.scene.render
r.use_overwrite = False; r.use_placeholder = False
def pause(scene, *a): time.sleep(0.1)   # give the desktop GPU time between frames
bpy.app.handlers.render_post.append(pause)
