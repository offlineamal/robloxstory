# "In This Town" Roblox Shorts: Style Analysis

8 shorts picked as the best-looking out of the 15 most-viewed (top 5 per channel), downloaded at 1080×1920 to `shorts/`.
Each was decoded at **30 fps** (33,846 frames total) and measured frame by frame (`analysis/<video>/frames.csv`, per-shot data in `summary.json`, the first frame of every shot saved as `shot_*.jpg`).

| Short | Look | Length | Shots | Avg / median shot | Cuts per 10 s | Moving shots | Push-in speed | Brightness | Shadow area | Saturation | Warmth (b*) | Shallow DoF shots |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| r6rants – The Sitter | warm day/dusk town | 151 s | 170 | 0.89 / 0.83 s | 11.2 | 91% | ×1.19/s | 0.41 | 30% | 0.58 | +1 (magenta +16) | 51% |
| r6rants – The Walls | warm interior | 157 s | 110 | 1.42 / 1.17 s | 7.0 | 97% | ×1.11/s | 0.46 | 20% | 0.62 | +14 | 62% |
| r6rants – The Hollows | dark horror | 152 s | 101 | 1.50 / 0.97 s | 6.6 | 91% | ×1.25/s | 0.17 | 62% | 0.59 | +5 | 96% |
| GreenBro – The Kids Table | golden interior | 146 s | 53 | 2.76 / 1.53 s | 3.6 | 100% | ×1.13/s | 0.43 | 22% | 0.79 | +38 | 64% |
| GreenBro – Noted | day town | 147 s | 96 | 1.54 / 1.30 s | 6.4 | 97% | ×1.13/s | 0.41 | 27% | 0.53 | +9 | 55% |
| GreenBro – Hartwell Academy | warm school → night street | 139 s | 77 | 1.80 / 1.53 s | 5.5 | 90% | ×1.07/s | 0.53 | 15% | 0.61 | +30 | 67% |
| HaroTalks – Town HATED The Sound | cool night town | 148 s | 126* | 1.17 s | 8.5* | 59% | ×1.24/s | 0.29 | 26% | 0.37 | 0 | 85% |
| HaroTalks – Own Dog GROWLED | dark horror | 89 s | 77 | 1.15 / 1.03 s | 8.6 | 94% | ×1.28/s | 0.18 | 60% | 0.56 | +8 | 87% |

\*Flicker and fire in this short trigger false cuts, so its shot count is overstated.
Brightness is mean L in 0–1. Shadow area is the share of pixels with L < 0.15. Warmth is the Lab b* offset (positive = yellow). "Shallow DoF" counts shots whose edges are less than 30% as sharp as the center.

## The rules behind them, written as formulas

**Editing**
- Cut every **≈1.2 s** (median of medians). r6rants runs fastest (0.8 s), GreenBro slowest (1.5 s, but its camera never stops moving).
- Cuts land on narrator words, not on beats. Each caption change is one word or short phrase, at **1.7–2.7 changes/s**.
- Length is **90–157 s**. The hook is the premise sentence ("In this town…", "Every night…") in the first 2 s, over a wide establishing shot of the town.

**Camera**: 90–100% of shots move, and the dominant move is a slow push-in.
- Zoom per second: `s(t) = r^t`, with **r ≈ 1.07–1.13** for calm or warm shots and **r ≈ 1.20–1.28** for tense or horror shots. In Roblox terms: `FOV(t) = FOV0 / r^t` (e.g. 50° → 44.6° over 1 s at r = 1.12), or dolly the CFrame forward by an equivalent distance.
- About 25% of push-ins add a lateral drift of 0.25–0.5 screen widths per shot, an arc.
- Camera noise: a steady jitter of **≈0.6% of frame width (σ)** in calm shots. Horror shots (The Hollows) go up to **≈3%**: handheld or Perlin noise at 2–4 Hz.
- Shot types:
  - Low-angle close-ups on faces (head fills 50–70% of the frame).
  - Over-the-shoulder shots for dialogue.
  - Top-down shots of tables and beds.
  - High wide shots of the street for establishing.
  - POV insert shots of hands, notes and phones.

**Lighting**: these are Roblox Studio **Future** lighting renders.
- **Warm look** (GreenBro, r6 day):
  - Low sun at golden hour or dusk.
  - Brightness 0.41–0.53, black point at 5–10%, white point at 75–80% (highlights never clip).
  - Saturation boosted to 0.53–0.79, warm grade of b* +9…+38 with a magenta tint of +6…+27.
  - In Studio: `ColorCorrection` Saturation ≈ +0.2…+0.4, TintColor around RGB(255, 235, 215). `Atmosphere` Density ≈ 0.3 with an orange or pink horizon. Bloom intensity is low.
- **Horror look** (Hollows, Dog):
  - Brightness 0.17–0.18, with 60% of the frame in deep shadow and the white point at only ~45%.
  - Practical lights do all the lighting: lanterns, flashlights, window glow, single lamps.
  - Exposure is negative, contrast high, desaturation light.
- Shadows are always on: hard sun shadows outdoors and soft PointLight or SpotLight shadows indoors.
- Vignetting only shows up in the dark shorts (corners about 0.77–0.88× the center's brightness). The warm shorts have no vignette.

**Depth of field**: 50–96% of shots have a clearly blurred background (edges 0.07–0.40× as sharp as the center). Use `DepthOfFieldEffect` with the focus distance set on the speaking character, FarIntensity around 0.3–0.6, and InFocusRadius kept small.

**Effects seen**:
- Snow and rain particles, dust motes, fire, sun rays through windows.
- Flickering lights and a flashlight cone, lens flare.
- Glowing neon objects (lanterns, string lights).
- Phone-screen UI inserts and sweat or tear face decals for emotion.

**Captions**:
- r6rants and GreenBro: **one word at a time**, white bold sans with a thin dark outline, centered at about 55–70% of the frame height, with no box behind it.
- HaroTalks: two short lines, the keyword in CAPS and a random accent color (red, green, yellow, magenta), heavy black shadow.

**Story format**: a first-person narrator and one strange town rule or condition. Escalation runs over about 2 minutes to a twist. The cast is 3–6 recurring characters, each with a distinctive classic outfit so they read instantly at phone size.

## Avatars
The 3 avatar videos contain **193 outfit cards**. Numbered contact sheets are in `avatars/sheets/`.
- The cards list item names and prices, not IDs. I resolve IDs through the Roblox catalog search, keeping only **classic Shirt (asset type 11) and classic Pants (asset type 12)** and matching on name and price. 3D layered clothing is excluded.
- I look items up once the story's cast is known.
- Bundles or body parts listed on a card get used as the matching body.
