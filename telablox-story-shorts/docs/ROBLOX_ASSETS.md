# Roblox assets: characters, clothes, hair, faces

The user wants **real Roblox textures and meshes**, not procedural look-alikes, and real **R6** blocky characters.

## What downloads without a login
- `https://assetdelivery.roblox.com/v1/asset/?id=<id>` works **only for items created by Roblox (user id 1)**, along with their meshes and templates. UGC items need authentication.
- The thumbnails API (`thumbnails.roblox.com/v1/assets`) is public. Faces are downloaded from it as 420x420 PNGs.
- **Never use or ask for the user's Roblox cookie or password.**

## Clothes (`fetch_rbx.py` → `blender/gen_from_templates.py`)
- Use **classic Shirt (asset type 11) and Pants (asset type 12)** made by Roblox. `rbx/roblox_made.json` lists candidates.
- The shirt or pants asset is a model, and its `ShirtTemplate`/`PantsTemplate` points at the 585x559 template image.
- `gen_from_templates.py` composites skin, then pants, then shirt into the atlas for each part. Each atlas is 3x2 cells of 256 px: [front, back, right] / [left, top, bottom].
- Skin colour is RGB(234, 184, 146).

## Hair and accessories
- Use Roblox-made hair and face accessories (`ACC` in `fetch_rbx.py`). `rbxmodel.py` reads `.rbxm` and `.rbxmx` files.
- The mesh is converted to OBJ in head space.
- **Placement:**
  - Handle CFrame = head attachment × inverse(handle attachment).
  - HairAttachment and HatAttachment are at (0, 0.6, 0). FaceFrontAttachment is at (0, 0, -0.6).
  - Axes map from Roblox to Blender as (x, y, z) → (-x, z, y).
- **Check hair textures** in the cast lineup (`blender -b -P blender/cast_preview.py` writes `test/cast.png`). Some Roblox hair textures have big white or grey areas that look like bald patches. Fix: in `rbx/out/acc_<id>.png`, replace the bright pixels (min channel > 150) with the mean colour of the rest of the hair.
- **Avoid accessories that cover the mouth** on characters whose expressions matter, such as big beards.

## Faces (`fetch_faces.py` → `blender/gen_face_atlas.py`)
- Use **only natively transparent face images** (ObliviousHD / DetectivePandaHD style packs), in one consistent style. Check that more than 30% of the pixels are fully transparent.
- **Never** cut the white background out of a random Creator Store decal.
- `faces/faces.json` maps 25 expressions to decal IDs. The atlas is 5x5 cells (`gen_face_atlas.py`, `sets.FACES`, `sets.face_offset`).
- The 9 fun faces added for comedy: hearts, derp, tongue, smug, kawaii, grin, cheeky, dizzy, zany.
- **Comedy episodes use fun faces only.** The user rejected creepy ones (the bloody `evilgrin`) in a comedy; keep `evilgrin` for horror. Use `smug` for a comedic villain.
- To find more, render `faces/obl/ids.json` candidates as a numbered contact sheet and pick by index. Double-check the row/column you read off the sheet: it is easy to be off by one row. `faces/obl/ids.json` is the wider pool of candidate IDs, already checked as transparent.
- To swap an expression, change its `decal_id` and re-run both scripts.

## Cast used in "The Last Laugh"
| Role | Hair or accessory id | Shirt / pants ids |
|---|---|---|
| Narrator | 376548738 | 398633584 / 382538503 |
| Dad | 62743701 | 398635081 / 129458426 |
| Mom | 62724852 | 398634295 / 398634487 |
| Sister | 48474294 | 855773575 / 144076512 |
| Grandpa | 62690529 | 667687733 / 667684668 |

## Extra cast used in "Coke Town"
| Role | Hair or accessory ids | Shirt / pants ids |
|---|---|---|
| Grandma | 81688919, 12520031 (hair texture greyed) | 4047886060 / 667684668 |
| NewKid | 30332157 (hair texture fixed, see above) | 855778084 / 855780360 |
| Principal | 12270145, 22151904 | 607785314 / 129459077 |
| LunchLady | 80922251 | 424456640 / 382537569 |
| Fairy | 280658331, 3798251754 (+ wings in `coke_sets.py`) | 7551987362 / 855782253 |
| Kid1 | 23636507 | 382538059 / 382537806 |
| Kid2 | 185893592 | 382537085 / 398633812 |
| Kid3 | 65941324 | 855768342 / 855780360 |

Find more Roblox-made items with the public catalog search: `AssetTypes=41&CreatorName=Roblox&CreatorType=User` (hair). Category/subcategory filters return an error; use `AssetTypes`.

## Not in the repo (fetched on demand)
These belong to Roblox, the face artists or the SFX sites, so they are git-ignored and downloaded again by the scripts:
- `rbx/raw`, `rbx/out`
- The character atlases (`blender/tex/<Name>_*.png`) and `faces_atlas.png`
- `faces/set`
- `sfx/raw`, `sfx/wav`

The environment textures in `blender/tex/` are generated procedurally by `gen_env.py`, so they are ours to commit.
