# Telablox Animationz: Roblox story Shorts kit

This kit makes vertical **"In this town..."** Roblox horror and comedy Shorts. It does the script, the R6 Blender animation, original music, meme SFX, one-word captions, a seamless loop and the thumbnail. Everything runs from the command line.

Reference episodes:
- **The Last Laugh** (horror, 76.5 s): `examples/the_last_laugh/`.
- **Coke Town** (comedy / meme, 86.5 s, 13 characters): `examples/coke_town/`, scene code in `pipeline/blender/coke_*.py`.

Each has the full script, shot plan, word timings and thumbnail.

## Use it with Claude (the easy way)
1. Clone this repo and open the folder in Claude Code (desktop app or `claude` in a terminal). `CLAUDE.md` loads automatically and points Claude to the skill.
2. Say something like: **"Make a new story in this format about a town where you can't say your neighbour's name."**
3. Claude writes the script with a shot plan. You approve it, record the narration and give Claude the mp3. Claude builds, reviews, renders and assembles the video, then sends the mp4, the thumbnail, a title and a description.

**Optional:** to make the skill available in *any* folder, copy `skills/roblox-story-short` into `%USERPROFILE%\.claude\skills\`.

## Requirements
- Windows 10/11 with Blender 5.x. The default path is `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`; set `$env:BLENDER` to use another one.
- Python 3.10+ with `pip install numpy pillow opencv-python faster-whisper`.
- ffmpeg on PATH.
- sh and curl, which come with Git for Windows.
- Tested on a GTX 1650 (4 GB). `docs/RENDER_AND_QUALITY.md` has the settings that are safe on it.

## Pipeline (run inside `pipeline/`)
| Step | Command | Output |
|---|---|---|
| 1. Script | write `narration.txt` (+ a SCRIPT.md like the example) | |
| 2. Word timings from your recording | `python transcribe.py my_take.mp3` | `audio/words.json` |
| 3. Cast clothes and hair (Roblox-made, no login) | `python fetch_rbx.py` then `python blender/gen_from_templates.py` | `blender/tex/<Name>_*.png` |
| 4. Faces (transparent pack) | `python fetch_faces.py` then `python blender/gen_face_atlas.py` | `blender/tex/faces_atlas.png` |
| 5. Environment textures and SFX | `python blender/gen_env.py` and `sh fetch_sfx.sh` | `blender/tex/*.png`, `sfx/wav/*.wav` |
| 6. Build and animate the scene | `blender -b -P blender/build_scene.py` | `blender/the_last_laugh.blend`, `cuts.txt` |
| 7. Review one frame per shot | `blender -b blender/the_last_laugh.blend -P blender/render_test.py -- 30,300,600 test/review` | `test/review/*.jpg` |
| 8. Render (resumes after a crash, low priority) | `powershell -ExecutionPolicy Bypass -File render.ps1` | `frames_hq/f_####.jpg` |
| 9. Music bed (loops) | `LOOP_LEN=76.5 python make_music.py` | `sfx/wav/music.wav` |
| 10. SFX mix and captions | `LOOP_LEN=76.5 python make_audio.py` | `sfx/mix.wav`, `subs.ass` |
| 11. Final video | `sh make_video.sh out.mp4 76.5` | `out.mp4` |
| 12. Thumbnail | `python make_thumb.py render.png thumb.jpg` | `thumb.jpg` |

The engine files stay the same for every story: `lib.py`, the character rig in `sets.py`, the camera in `shots.py`, `build_scene.py` and the tools. A new story rewrites the sets, the `story()` and `SHOTS` sections of `shots.py`, the SFX `PLAN`, the music sections, the grade times and the thumbnail text. The skill file has the full table.

## Layout
```
skills/roblox-story-short/SKILL.md   the workflow + hard rules Claude follows
docs/        SCRIPT_RULES, STYLE_GUIDE (measured from top channels), RENDER_AND_QUALITY, ROBLOX_ASSETS, BRANDING
pipeline/    all code (+ procedural env textures, face/clothing ID lists)
examples/the_last_laugh/   horror example: approved script, word timings, cut list, thumbnail, upload info
examples/coke_town/        comedy example: same, plus its SFX plan and music sections
branding/    pizza mascot pfp + banner generator
```

## What is not included
Roblox clothing templates and meshes, face decals and meme SFX are **not committed**, because they belong to Roblox, the face artists and the SFX sites. The fetch scripts download them again in a few minutes. Renders, frames and videos are git-ignored too.
