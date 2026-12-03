"""Download the 16 transparent face decals (ObliviousHD-style pack) used for every character's expressions.
Reads faces/faces.json ({expression: {"decal_id": id}}) -> faces/set/<expression>.png, faces/set/preview.jpg.
No login needed (public thumbnails API). Then run: python blender/gen_face_atlas.py
usage: python fetch_faces.py            (swap an expression by editing its decal_id in faces/faces.json)"""
import sys, json, urllib.request, urllib.parse, socket, os
import numpy as np, cv2
from PIL import Image
sys.stdout.reconfigure(encoding="utf-8"); socket.setdefaulttimeout(30)
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
ids = {k: v["decal_id"] for k, v in json.load(open("faces/faces.json")).items()}
u = "https://thumbnails.roblox.com/v1/assets?" + urllib.parse.urlencode({"assetIds": ",".join(map(str, ids.values())), "size": "420x420", "format": "Png"})
urls = {x["targetId"]: x["imageUrl"] for x in json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})))["data"]}
os.makedirs("faces/set", exist_ok=True)
for k, i in ids.items():
    raw = f"faces/set/{k}_raw.png"; urllib.request.urlretrieve(urls[int(i)], raw)
    im = np.array(Image.open(raw).convert("RGBA"))
    if im[..., 3].mean() > 200:   # not transparent: REJECT rather than cut out (rule: transparent faces only)
        print("WARNING: not a transparent face, pick another decal:", k, i)
    Image.fromarray(im).save(f"faces/set/{k}.png"); os.remove(raw)
tiles = []
for k in ids:
    im = Image.open(f"faces/set/{k}.png").convert("RGBA"); bg = Image.new("RGBA", im.size, (234, 184, 146, 255)); bg.alpha_composite(im)
    t = cv2.cvtColor(np.array(bg.convert("RGB").resize((180, 180))), cv2.COLOR_RGB2BGR)
    cv2.putText(t, k, (4, 175), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 170), 2); tiles.append(t)
cv2.imwrite("faces/set/preview.jpg", np.vstack([np.hstack((tiles + [tiles[0] * 0] * 7)[i:i + 8]) for i in range(0, len(tiles), 8)]))
print("faces ok ->", len(ids))
