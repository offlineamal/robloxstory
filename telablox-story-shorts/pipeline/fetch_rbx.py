"""Download real Roblox-made accessories + classic clothing, convert meshes to OBJ in head space (Blender axes).
Output: rbx/out/<name>.obj/.png, rbx/out/clothes/<id>.png, rbx/out/manifest.json"""
import os, re, io, gzip, json, struct, time, urllib.request
import xml.etree.ElementTree as ET

D = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(D, "rbx", "raw"); OUT = os.path.join(D, "rbx", "out")
os.makedirs(RAW, exist_ok=True); os.makedirs(os.path.join(OUT, "clothes"), exist_ok=True)

ACC = {  # character -> accessory asset ids (all creator: Roblox)
    "Narrator": [376548738], "Dad": [62743701], "Mom": [62724852], "Sister": [48474294],
    "Grandpa": [62690529], "Grandma": [81688919, 12520031], "NewKid": [30332157],
    "Principal": [12270145, 22151904], "LunchLady": [80922251], "Fairy": [280658331, 3798251754],
    "Kid1": [23636507], "Kid2": [185893592], "Kid3": [65941324],
}
CLOTHES = {"Narrator": (398633584, 382538503), "Dad": (398635081, 129458426), "Mom": (398634295, 398634487),
           "Sister": (855773575, 144076512), "Grandpa": (667687733, 667684668),
           "Grandma": (4047886060, 667684668), "NewKid": (855778084, 855780360), "Principal": (607785314, 129459077),
           "LunchLady": (424456640, 382537569), "Fairy": (7551987362, 855782253),
           "Kid1": (382538059, 382537806), "Kid2": (382537085, 398633812), "Kid3": (855768342, 855780360)}
HEAD_ATT = {"HairAttachment": (0, 0.6, 0), "HatAttachment": (0, 0.6, 0), "FaceFrontAttachment": (0, 0, -0.6),
            "FaceCenterAttachment": (0, 0, 0)}

def get(aid):
    p = os.path.join(RAW, f"{aid}.bin")
    if os.path.exists(p) and os.path.getsize(p) > 200: return open(p, "rb").read()
    for attempt in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(f"https://assetdelivery.roblox.com/v1/asset/?id={aid}",
                                       headers={"User-Agent": "Mozilla/5.0", "Accept-Encoding": "gzip"}), timeout=30)
            b = r.read()
            if b[:2] == b"\x1f\x8b": b = gzip.decompress(b)
            if b.startswith(b'{"errors"'): raise RuntimeError(b[:120])
            open(p, "wb").write(b); time.sleep(0.4); return b
        except Exception as e:
            print("retry", aid, e); time.sleep(3)
    raise RuntimeError(f"download failed {aid}")

def ids_in(s): return re.findall(r"(?:id=|rbxassetid://)(\d+)", s)

# ---------------------------------------------------------------- mesh parsing
def parse_mesh(b):
    head = b[:12].decode("latin1")
    if head.startswith("version 1"):
        txt = b.decode("latin1").splitlines(); n = int(txt[1]); nums = [float(x) for x in re.findall(r"-?[\d.]+(?:e-?\d+)?", txt[2])]
        sc = 0.5 if head.startswith("version 1.00") else 1.0
        V, UV, F = [], [], []
        for i in range(n * 3):
            k = i * 9; V.append((nums[k] * sc, nums[k + 1] * sc, nums[k + 2] * sc)); UV.append((nums[k + 6], 1 - nums[k + 7]))
        F = [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(n)]
        return V, UV, F
    nl = b.index(b"\n"); ver = b[8:nl].decode().strip(); p = nl + 1
    if ver.startswith("2"):
        hs, vs, fs, nv, nf = struct.unpack_from("<HBBII", b, p); p += hs; lods = None
    elif ver.startswith("3"):
        hs, vs, fs, ls, nl_, nv, nf = struct.unpack_from("<HBBHHII", b, p); p += hs; lods = nl_
    else:  # 4.x / 5.x
        hs, lodt, nv, nf, nl_, nb, bns, nsub, nhq, _ = struct.unpack_from("<HHIIHHIHBB", b, p); p += hs; vs = 40; lods = nl_
    V, UV = [], []
    for i in range(nv):
        x, y, z, nx, ny, nz, u, v = struct.unpack_from("<8f", b, p + i * vs)
        V.append((x, y, z)); UV.append((u, 1 - v))
    p += nv * vs
    if not ver.startswith(("2", "3")) and nb > 0: p += nv * 8
    F = [struct.unpack_from("<3I", b, p + i * 12) for i in range(nf)]; p += nf * 12
    if lods and lods > 1:
        lo = struct.unpack_from(f"<{lods}I", b, p); F = F[lo[0]:lo[1]]
    return V, UV, F

# ---------------------------------------------------------------- rbx XML helpers
def cframe(el):
    g = lambda k: float(el.find(k).text)
    pos = (g("X"), g("Y"), g("Z")); R = [[g("R00"), g("R01"), g("R02")], [g("R10"), g("R11"), g("R12")], [g("R20"), g("R21"), g("R22")]]
    return pos, R

def mat_vec(R, v): return tuple(sum(R[i][j] * v[j] for j in range(3)) for i in range(3))
def mat_T(R): return [[R[j][i] for j in range(3)] for i in range(3)]
def mat_mul(A, B): return [[sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
def cf_inv(cf):
    p, R = cf; Rt = mat_T(R); q = mat_vec(Rt, p); return ((-q[0], -q[1], -q[2]), Rt)
def cf_mul(a, b):
    (pa, Ra), (pb, Rb) = a, b; v = mat_vec(Ra, pb); return ((pa[0] + v[0], pa[1] + v[1], pa[2] + v[2]), mat_mul(Ra, Rb))
I3 = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]

import sys; sys.path.insert(0, D)
import rbxmodel

def walk(n):
    yield n
    for c in n["children"]: yield from walk(c)

def accessory(aid):
    roots = rbxmodel.load(get(aid)); acc = roots[0]; ap = acc["props"]
    handle = [n for n in walk(acc) if n["props"].get("Name") == "Handle"][0]; hp = handle["props"]
    meshes = [c for c in handle["children"] if c["cls"] == "SpecialMesh"]
    size = hp.get("size") or hp.get("Size")
    if meshes:
        mp = meshes[0]["props"]; mesh_id = ids_in(mp.get("MeshId", ""))[0]; tex_ids = ids_in(mp.get("TextureId", ""))
        sc = mp.get("Scale", (1, 1, 1)); off = mp.get("Offset", (0, 0, 0))
    else:
        mesh_id = ids_in(hp.get("MeshId", "") or hp.get("MeshID", ""))[0]
        tex_ids = ids_in(hp.get("TextureID", "") or hp.get("TextureId", "")); sc, off = (1, 1, 1), (0, 0, 0)
    place = None
    for a in handle["children"]:
        nm = a["props"].get("Name")
        if a["cls"] == "Attachment" and nm in HEAD_ATT:
            place = cf_mul((HEAD_ATT[nm], I3), cf_inv(a["props"]["CFrame"])); break
    if place is None:
        place = cf_mul(((0, 0.5, 0), I3), cf_inv(ap.get("AttachmentPoint", ((0, 0, 0), I3))))
    mesh_el = meshes
    V, UV, F = parse_mesh(get(mesh_id))
    if not mesh_el:  # MeshPart: scale mesh bbox to part size
        mn = [min(v[i] for v in V) for i in range(3)]; mx = [max(v[i] for v in V) for i in range(3)]
        if size: sc = tuple(size[i] / max(1e-6, mx[i] - mn[i]) for i in range(3)); off = tuple(-(mn[i] + mx[i]) / 2 * sc[i] for i in range(3))
    name = f"acc_{aid}"
    tex = None
    if tex_ids:
        tb = get(tex_ids[0]); tex = name + ".png"; open(os.path.join(OUT, tex), "wb").write(tb)
    with open(os.path.join(OUT, name + ".obj"), "w") as f:
        f.write(f"mtllib none\no {name}\n")
        for v in V:
            hv = (v[0] * sc[0] + off[0], v[1] * sc[1] + off[1], v[2] * sc[2] + off[2])
            w = mat_vec(place[1], hv); w = (w[0] + place[0][0], w[1] + place[0][1], w[2] + place[0][2])
            f.write(f"v {-w[0]:.5f} {w[2]:.5f} {w[1]:.5f}\n")   # Roblox (x,y,z) -> Blender (-x, z, y)
        for u in UV: f.write(f"vt {u[0]:.5f} {u[1]:.5f}\n")
        for a, b2, c in F: f.write(f"f {a+1}/{a+1} {c+1}/{c+1} {b2+1}/{b2+1}\n")   # axis flip keeps handedness; reverse to keep normals out
    print("acc", aid, ap.get("Name"), "mesh", mesh_id, "tex", tex_ids[:1], "verts", len(V))
    return dict(obj=name + ".obj", tex=tex)

def clothing(aid):
    s = get(aid).decode("latin1")
    tid = ids_in(s)[0]; b = get(tid)
    p = os.path.join(OUT, "clothes", f"{aid}.png"); open(p, "wb").write(b)
    print("cloth", aid, "template", tid, len(b)); return p

man = {}
for ch, accs in ACC.items():
    man[ch] = dict(acc=[accessory(a) for a in accs], shirt=clothing(CLOTHES[ch][0]), pants=clothing(CLOTHES[ch][1]))
json.dump(man, open(os.path.join(OUT, "manifest.json"), "w"), indent=1)
print("ok")
