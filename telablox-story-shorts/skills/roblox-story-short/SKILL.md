---
name: roblox-story-short
description: Make a vertical "In this town..." Roblox story Short for the Telablox Animationz channel - script, Blender R6 animation, music, SFX, one-word captions, seamless loop, thumbnail, title and description. Use when the user asks for a new story, short, episode or animation "in this format", or to re-render or edit one made with this kit.
---

# Roblox story Short ("In this town...")

The format: a 75-100 s vertical (1080x1920, 30 fps) Short. The user records the narration as a first-person storyteller. Classic R6 Roblox characters act it out in Blender, with slow push-in camera moves, warm golden light that flips to horror, meme SFX on the beats, and one-word captions. The video loops seamlessly: the last line runs straight back into the first.

There are two reference episodes:
- `examples/the_last_laugh/` (horror). It has the script with shot plan, word timings, the cut list and the thumbnail. The story files in `pipeline/` (`narration.txt`, `make_audio.py`, `make_music.py`, `sets.py`, `shots.py`) are the working code of that episode.
- `examples/coke_town/` (comedy / meme, 13 characters, 41 shots). Its scene code is in `pipeline/blender/coke_sets.py`, `coke_shots.py` and `build_coke.py`; its audio files are in the example folder. Start from it for a comedy, or for a big cast with many sets. A new story reuses the engine files as they are and rewrites the story files (see "What changes per story").

Read these before starting. They are short and every rule in them came from the user's feedback:
- `docs/SCRIPT_RULES.md`: how to write the story.
- `docs/STYLE_GUIDE.md`: measured numbers from the reference channels (cuts, push-in, light, captions).
- `docs/RENDER_AND_QUALITY.md`: render settings that are safe on the user's PC, and the quality bar.
- `docs/ROBLOX_ASSETS.md`: characters, clothes, hair and faces, and what can be downloaded without a login.

## Hard rules (the user asked for each of these)

1. **Script:**
   - Never use a narrator-tutorial voice.
   - One rule, one exception, one cost.
   - Write images, not feelings.
   - At least 75 s, with pause time budgeted.
   - Any number planted early must pay off at the end.
   - Show the user the script with its word count and pause budget, and wait for approval before building anything.
2. **Narration is recorded by the user** (they record it in FL Studio and give you an mp3). Don't use TTS unless they ask. Every timing comes from their recording through `transcribe.py`, never from estimates.
3. **Faces:** only natively transparent face decals, in one consistent style. Never cut a background out of a random decal.
4. **Assets:** use real Roblox classic shirt/pants templates and real accessory meshes. Only Roblox-made items (creator id 1) download without a login. Never use or ask for the user's Roblox cookie or password.
5. **Camera:**
   - Calm shots get a slow drift (0.3-0.5 Hz), never fast jitter.
   - Visible shake is only for hits (sneeze, boom, horror), as short decaying jolts.
   - Hold 3-5 s on silent beats and on pauses of 1 s or more. Cut fast (1.3 s or less) only in comedy or violence bursts.
6. **Quality:**
   - Smooth render, with no grain or noise filters.
   - Review every shot (a frame from each shot, plus a short motion preview) before starting the long render. One shot once rendered fully black because the camera was above the ceiling.
   - No flickering surfaces, no merged characters, no fake-looking effects. The user spots all three. Follow the geometry rules in `docs/RENDER_AND_QUALITY.md`: floors at least 0.1 apart, people at least 4.2 apart, and `fx.flame` for fire.
7. **The user's PC** (GTX 1650, 4 GB):
   - Eevee 12 samples, ray tracing OFF, shadow pool 1024, small light sources.
   - Only one GPU render at a time, at BelowNormal priority, with auto-resume (`render.ps1`).
   - The full render should take about 50-60 min.
8. **Comedy is comedy.** Fun faces only (no creepy decals like `evilgrin`), and a thumbnail with one block of bold text at the top, no second block at the bottom.
9. **Don't take over the user's desktop.** Run everything headless from the command line (`blender -b`). Don't drive Blender or Roblox Studio through the GUI.
10. **Loop:**
   - Make the video exactly as long as the narration plus a short tail (`LOOP_LEN`).
   - Don't fade out at the end. Music and reverb wrap around so the loop point can't be heard.
   - Write the last line so it flows into the first ("...Still laughing." then "In this town...").

## Workflow

Run everything from `pipeline/`. You need: Blender 5.x (`$env:BLENDER` or the default install path), Python 3 with `numpy pillow opencv-python faster-whisper`, and ffmpeg on PATH.

1. **Story.**
   - Write `narration.txt`, using `[pause]` and `[long pause]` markers.
   - Write `SCRIPT.md`, modelled on `examples/the_last_laugh/SCRIPT.md`. It holds the title, narration, a shot plan with holds, the SFX list (each used once) and the cast.
   - Check the script against `docs/SCRIPT_RULES.md` and get the user's OK.
2. **Recording.** The user records the narration. Then run `python transcribe.py "<their mp3>"` to get `audio/words.json`. Read the printed word times and build every timing from them.
3. **Cast assets** (first time only, or for a new cast):
   - Edit `ACC` and `CLOTHES` in `fetch_rbx.py`, then run `python fetch_rbx.py` and `python blender/gen_from_templates.py`.
   - Run `python fetch_faces.py`, then `python blender/gen_face_atlas.py`.
   - Run `python blender/gen_env.py` to make the environment textures.
   - Run `sh fetch_sfx.sh` to get the meme SFX.
   - Check the lineup: `blender -b -P blender/char_preview.py` writes `test/characters.png`. Look at it.
4. **Scene.**
   - Write the new sets in `blender/sets.py` and the story in `blender/shots.py`: behaviour per character, lights per set, and the `SHOTS` table of `(start_seconds, set, camera_fn)` with starts on word times.
   - Then run `blender -b -P blender/build_scene.py`. It saves `blender/<story>.blend` and `blender/cuts.txt`.
5. **Review before the long render.**
   - Run `blender -b blender/<story>.blend -P blender/render_test.py -- <one frame per shot> test/review`.
   - Look at every image: positions, intersections, black frames, faces readable, nothing floating.
   - Fix the problems and rebuild. Tell the user the seconds per frame and the estimated total time.
6. **Render:** `powershell -ExecutionPolicy Bypass -File render.ps1 -Blend <story>.blend -Out frames_<story> -End <frames>`. It can resume after a crash, and finished frames are skipped. Report progress when asked (count the frames and time the last few); don't poll in a tight loop.
   - When it finishes, **count the frames before assembling**. If it stopped early and Blender crashes even on an empty scene, the GPU driver is stuck: ask the user to restart the PC, then re-run the same command (see `docs/RENDER_AND_QUALITY.md`).
7. **Music:** `LOOP_LEN=<s> python make_music.py` writes an original A-minor piano, pad and music-box bed, about 70 BPM, with no beat. Its section envelopes follow the story beats. Edit the section times.
8. **Audio and captions:** in `make_audio.py`, edit `PLAN` (SFX cues as file, start, volume, filter) and run it. It writes `sfx/mix.wav`, with the music ducked under the voice by sidechain, and `subs.ass` with one word per caption.
9. **Video:** `sh make_video.sh <story>.mp4 <LOOP_LEN>`.
   - Edit the per-section colour-grade times in it first: warm, then drained on the turn, then horror contrast, then a cool morning.
   - The script adds a soft screen-blend glow (done in RGB, otherwise the video turns pink), a light vignette and burned-in captions, and encodes at CRF 15 with `-tune animation`.
10. **Thumbnail:** render a still (see `blender/thumb_horror.py`), then run `python make_thumb.py <render.png> <out.jpg>`.
    - Use the story's hook as 2-3 lines of bold text.
    - Make the last line red with a red glow, for horror.
    - For comedy, stage the gag in Blender (`blender/thumb_coke.py` poses everyone by hand on a frozen frame) and use one text block at the top, e.g. "THE TOWN THAT / DRINKS ONLY / COKE" (`make_thumb_coke.py`).
11. **Deliver:**
    - The mp4, the thumbnail, a title in the reference style (e.g. "His Grandpa LAUGHED LAST At DINNER", with one caps word), a 1-2 line description and 3-5 hashtags (#roblox #shorts #robloxstory #horror ...).
    - Send the files. Mention the length, that it loops, and anything not checked.

## What changes per story vs. what stays

| Stays as it is (engine) | Rewrite per story |
|---|---|
| `blender/lib.py`: materials, boxes, lights, fast keyframing, noise | `narration.txt`, `SCRIPT.md` |
| `blender/fx.py`: `flame()` animated fire + smoke | |
| `sets.make_char`: R6 rig with atlas clothes, face decal, real accessories | `sets.py`: sets (`build_*`), seats/positions, props |
| `shots.cam_look`: push-in `FOV0/r^t`, slow drift, decaying spikes, DoF | `shots.py`: `story()`, `lights()`, `SHOTS`, `END` |
| `build_scene.py`: render settings | `fetch_rbx.py` `ACC`/`CLOTHES` (cast) |
| `transcribe.py`, `fetch_*.py`, `render.ps1`, `gentle.py`, `render_test.py` | `make_audio.py` `PLAN`; `make_music.py` sections; `make_video.sh` grade times; `make_thumb.py` `LINES` |

Face expressions available (`sets.FACES`, a 5x5 atlas; switch per frame with `face_offset`): neutral, blank, worried, terrified, crying, shocked, laughcry, laughbig, holding, twitch, stern, smile, talk, tremble, squint, evilgrin (horror only), hearts, derp, tongue, smug, kawaii, grin, cheeky, dizzy, zany.

Check the cast with `blender -b -P blender/cast_preview.py` (`test/cast.png`, everyone in `rbx/out/manifest.json`). Look for hair textures with white patches (fix in `docs/ROBLOX_ASSETS.md`).

## Camera cheat sheet (from `docs/STYLE_GUIDE.md`)

| Shot type | Push rate r per s | Shake (share of frame width) | f-stop |
|---|---|---|---|
| Calm hold | 1.03-1.08 | 0.004 | 4-8 |
| Warm action | 1.10-1.12 | 0.006 | 2.8 |
| Tense close-up | 1.15-1.25 | 0.01 | 2.0-2.8 |
| Horror flip | 1.25-1.30 | 0.02-0.025, roll about 8-10° | 2.8 |
| Snap zoom | 1.4-1.6 over 0.3 s | spike on the hit | |

- **Shot types:** low-angle face close-ups (the head fills 50-70% of the frame), over-the-shoulder shots, top-down shots of the table, high wide shots of the street to establish, and POV inserts.
- **Hook:** the premise sentence in the first 2 s, over a wide shot of the town.

## Channel

The channel is **Telablox Animationz**, with a pizza mascot: a white flat pizza slice with sharp, cartoon shades on a red gradient. The profile picture and banner are made by `branding/make_brand.py`.
