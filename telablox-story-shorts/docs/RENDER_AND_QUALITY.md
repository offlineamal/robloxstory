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
- Light vignette (PI/6).
- Grade each section with `eq`/`colorbalance`, timed to the story's turns.
- Encode: libx264 `-preset slow -crf 15 -tune animation`, yuv420p, AAC 192k, faststart.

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
