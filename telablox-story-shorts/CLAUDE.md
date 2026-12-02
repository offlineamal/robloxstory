# Telablox Animationz story Shorts kit

When the user asks for a new story, short, episode or animation "in this format", follow `skills/roblox-story-short/SKILL.md`. It has the workflow, the hard rules and which files to rewrite. Read the four files in `docs/` before writing the script. `examples/the_last_laugh/` is the approved reference episode.

Key rules, in short (the details are in the skill):
- **Script:** approve it with the user first. The user records the narration themselves, and every timing comes from `pipeline/transcribe.py`.
- **Assets:** real Roblox-made assets only, faces from transparent packs only, and never the user's Roblox login or cookies.
- **Machine:** headless Blender only (don't take over the desktop). One render at a time, at low priority. Ray tracing stays off on the 4 GB GPU, and a full render takes about 50-60 min.
- **Look:** smooth renders with no grain. Calm shots drift slowly and shake only on hits. Review every shot before the long render.
- **Loop:** the video loops seamlessly, with no fade-out.
