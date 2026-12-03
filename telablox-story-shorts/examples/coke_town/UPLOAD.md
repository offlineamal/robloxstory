# Coke Town: upload info

- **Title:** The New Kid Drank WATER At Lunch
- **Description:** In this town, everyone drinks Coke instead of water... until the new kid opened a clear bottle.
- **Hashtags:** #roblox #shorts #robloxstory #funny #meme
- **Length:** 86.5 s, 1080x1920, loops seamlessly ("Water? Never heard of it." flows into "In this town...").
- **Tone:** comedy / meme. One meme SFX on every punchline, fun faces only (no creepy decals).
- **Thumbnail:** `thumbnail.jpg`. The new kid raises a glowing bottle of water in the cafeteria while everyone else holds cola. Text: "THE TOWN THAT / DRINKS ONLY / COKE" at the top (last word huge and red). The user rejected a second block of text at the bottom: keep the text to one block.

## Files here
- `SCRIPT.md`: the approved v2 script (the user asked to "make it funnier" after v1) with SFX cues and shot ideas.
- `narration.txt`, `words.json` (whisper timings of the user's recording), `cuts.txt` (first frame + set of each shot).
- `make_audio.py`, `make_music.py`: this episode's SFX `PLAN`, caption hot words and music sections. Copy them over `pipeline/` to rebuild the mix.

## Episode code (in `pipeline/`)
| File | What it is |
|---|---|
| `blender/coke_sets.py` | 13-character cast, sets (street + water tower + fire truck, pool, crib, classroom with toilets, cafeteria, sea + yachts), props |
| `blender/coke_shots.py` | `story()`, `lights()`, `SHOTS` (41 shots) |
| `blender/build_coke.py` | builds `blender/coke_town.blend` + `cuts_coke.txt` |
| `blender/thumb_coke.py` + `make_thumb_coke.py` | thumbnail still + text layout |
| `make_video_coke.sh` | final assembly with this episode's grade times |
| `blender/fx.py` (engine) | the animated fire + smoke made for this episode, reusable |

Rebuild: `blender -b -P blender/build_coke.py`, then `powershell -ExecutionPolicy Bypass -File render.ps1 -Blend coke_town.blend -Out frames_coke -End 2595`, then `sh make_video_coke.sh`.

## Fixes the user asked for after the first full render (all now rules in the docs)
- Floors flickering at the start: the sea box ran under the whole map almost level with the grass (z-fighting).
- NPCs merged together in the cafeteria: seated kids were 3.2 apart; R6 with arms is about 4 wide.
- "Fire looks so stupid": emissive cones replaced with `fx.flame`.
- Pink tint over the whole video: the glow was screen-blended in YUV.
