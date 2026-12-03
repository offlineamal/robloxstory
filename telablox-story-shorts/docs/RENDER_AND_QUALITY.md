# Render and quality

Target machine: Windows 10, **GTX 1650 with 4 GB**, Blender 5.3 Eevee.

## Safe settings (already set in `pipeline/blender/build_scene.py`)
| Setting | Value | Why |
|---|---|---|
| Eevee samples | 12 (`TLL_SAMPLES`) | Smooth when used with small lights. Each extra sample costs time. |
| Shadow rays / steps | 1 / 4 | Higher values (2 / 6) caused GPU resets. |
| Shadow pool | 1024 (`TLL_POOL`) | 2048 together with ray tracing caused `VK_ERROR_DEVICE_LOST` on the street set. |
| Ray tracing | **OFF** (`TLL_RT=0`) | It crashes this GPU. |
| Light size | point/spot `soft_size` ≤ 0.1, area ≤ 3 | Small lights remove penumbra speckle more cheaply than extra samples do. |
| Colour | AgX, "Medium High Contrast" | Rich, but highlights don't clip. |
| Output | JPEG 97, filter size 1.2 | |
| Motion blur | off | |

These settings give **about 1.4 s per frame, roughly 55 min for 2310 frames**. The user wants a full render to take **50-60 min, not 2-3 h**.

## Running renders
- Use `render.ps1`. It runs at **BelowNormal** priority so the PC stays usable, and **auto-resumes** after a GPU reset.
- `gentle.py` turns overwrite off, so finished frames are skipped, and sleeps 0.25 s between frames.
- Run one GPU render at a time. Never run renders in parallel.
- Run everything headless (`blender -b`). Don't drive the GUI on the user's desktop.

## Final encode (`make_video.sh`)
- **No grain or `noise` filter.** The user found it cheap-looking and wants it "smooth and perfect".
- Soft glow: split the video, scale it down, apply gblur σ6, scale it back up, then screen-blend it at 0.35.
- **Blend in RGB, not YUV.** Put `format=gbrp` before the `split` and `format=yuv420p` after the `blend`. Screen-blending the U/V planes of a YUV video shifts the whole picture pink/magenta (it happened on Coke Town).
- Light vignette (PI/6).
- Grade each section with `eq`/`colorbalance`, timed to the story's turns.
- Encode: libx264 `-preset slow -crf 15 -tune animation`, yuv420p, AAC 192k, faststart.

## When the GPU driver gets stuck
- Symptom: `render.ps1` prints `blender exited ... resuming` on every try, and `render.log` ends with `EXCEPTION_ACCESS_VIOLATION` right after "Start rendering", always on the same frame.
- Test: `blender -b --factory-startup --python-expr "..."` rendering the default cube. If that crashes too, the driver is wedged and nothing in the scene is wrong.
- Fix: the user restarts the PC (or presses Win+Ctrl+Shift+B to reset the driver). Then re-run `render.ps1`: finished frames are skipped, so it carries on from the crash.
- Never re-assemble the video until the frame count matches the expected total. A half-rendered frame folder still makes a full-length mp4 with the audio.

## Geometry rules (from the Coke Town review)
- **No coplanar surfaces.** Two faces at (nearly) the same height flicker against each other (z-fighting), worst on far shots. Keep at least 0.1 between any two floors that overlap: the grass top sits at -0.1, set floors at 0, the sea at -0.06 and only where no other set stands. Overlapping paths and sidewalks must differ in height too. Camera `clip_start` is 0.2.
- **Give characters room.** An R6 character with arms is about 4 studs wide. Seat or stand people at least 4.2 apart side by side. To make two people huddle or whisper, turn them toward each other (rz ±0.45); never slide their bodies into each other.
- **Check the line of sight.** A chair back, a tree or another character between the camera and the subject ruins the shot. Move the actors or raise the camera rather than hoping it reads.
- **Effect lights cast no shadows.** The fire's point light with shadows on overflowed the shadow pool, and the sun's shadows then dropped out on every other frame: a fast bright/dark strobe that single test frames never show. Pass `shadow=False` to `light()` for fire, glow and other effect lights. To catch strobing, render a short run with `-a` (not single frames) and compare the mean brightness of neighbouring frames.
- **Fire:** use `fx.flame` (animated shader sheets + smoke). Solid emissive cones look fake, and strong red emission turns pink or white under AgX.

## Faces and decals
- Face decals **cast no shadows** (`visible_shadow = False`). With shadows on, they smeared brown halos.
- The face atlas is premultiplied and colour-bled when it is upscaled (`gen_face_atlas.py`), so the faces have no dark fringes.

## Review checklist (run before the long render)
Render one frame per shot with `render_test.py`, plus a few seconds of motion on the calm shots. Check each one for:
- A black or blown-out frame (e.g. the camera inside or above geometry).
- Characters intersecting furniture, floating, or with hands through the table.
- Faces not readable at phone size, or turned away.
- Props in the wrong place (e.g. teeth on a plate must be ivory, narrow and visible against a dark mouth cavity).
- Fast jitter on calm shots. These shots should only drift slowly.
- Flickering floors or walls (z-fighting): look at the far ground in every wide shot.
- Characters overlapping each other, especially seated rows and huddles.
- Anything (furniture, trees, other people) blocking the subject.
- Effects (fire, glow, water) at their biggest moment, not only at the start of the shot.
