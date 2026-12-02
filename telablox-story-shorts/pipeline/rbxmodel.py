"""Minimal Roblox model reader (XML .rbxmx and binary .rbxm) -> tree of dict(class, props, children).
Only the property types needed for accessories: String/Content, Vector3, CFrame."""
import struct, re
import xml.etree.ElementTree as ET

# ---------------------------------------------------------------- XML
def _xml_val(el):
    tag = el.tag
    if tag in ("string", "ProtectedString", "BinaryString"): return el.text or ""
    if tag == "Content":
        u = el.find("url"); return (u.text or "") if u is not None else ""
    if tag == "Vector3": return tuple(float(el.find(k).text) for k in "XYZ")
    if tag in ("CoordinateFrame", "CFrame"):
        g = lambda k: float(el.find(k).text)
        return ((g("X"), g("Y"), g("Z")), [[g("R00"), g("R01"), g("R02")], [g("R10"), g("R11"), g("R12")], [g("R20"), g("R21"), g("R22")]])
    return None

def _xml_item(it):
    props = {}
    pr = it.find("Properties")
    if pr is not None:
        for c in pr:
            v = _xml_val(c)
            if v is not None: props[c.get("name")] = v
    return dict(cls=it.get("class"), props=props, children=[_xml_item(c) for c in it.findall("Item")])

# ---------------------------------------------------------------- binary
def _lz4(src, n):
    dst = bytearray(); i = 0; L = len(src)
    while i < L:
        tok = src[i]; i += 1; l = tok >> 4
        if l == 15:
            while True:
                b = src[i]; i += 1; l += b
                if b != 255: break
        dst += src[i:i + l]; i += l
        if i >= L: break
        off = src[i] | (src[i + 1] << 8); i += 2
        m = tok & 15
        if m == 15:
            while True:
                b = src[i]; i += 1; m += b
                if b != 255: break
        m += 4; st = len(dst) - off
        if off >= m: dst += dst[st:st + m]
        else:
            for k in range(m): dst.append(dst[st + k])
    return bytes(dst)

def _deint(b, n, w=4):
    return [bytes(b[j * n + i] for j in range(w)) for i in range(n)]

def _ints(b, n):
    out = []
    for raw in _deint(b, n):
        u = int.from_bytes(raw, "big"); out.append((u >> 1) ^ -(u & 1))
    return out

def _refs(b, n):
    vals = _ints(b, n); acc = 0; out = []
    for v in vals: acc += v; out.append(acc)
    return out

def _floats(b, n):
    out = []
    for raw in _deint(b, n):
        u = int.from_bytes(raw, "big"); u = ((u >> 1) | ((u & 1) << 31)) & 0xFFFFFFFF
        out.append(struct.unpack("<f", struct.pack("<I", u))[0])
    return out

_ROT = {}
def _special_rot(i):
    axes = [(1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1)]
    if not _ROT:
        ids = [0x02, 0x03, 0x05, 0x06, 0x07, 0x09, 0x0a, 0x0c, 0x0d, 0x0e, 0x10, 0x11, 0x14, 0x15, 0x17, 0x18, 0x19, 0x1b, 0x1c, 0x1e, 0x1f, 0x20, 0x22, 0x23]
        for rid in ids:
            r = axes[(rid - 1) // 6]; u = axes[(rid - 1) % 6]
            bx = (r[1] * u[2] - r[2] * u[1], r[2] * u[0] - r[0] * u[2], r[0] * u[1] - r[1] * u[0])
            # rows: R00 R01 R02 = (right.x, up.x, back.x) etc. Roblox stores right/up/back columns
            _ROT[rid] = [[r[0], u[0], bx[0]], [r[1], u[1], bx[1]], [r[2], u[2], bx[2]]]
    return _ROT.get(i, [[1, 0, 0], [0, 1, 0], [0, 0, 1]])

def _binary(b):
    nclass, ninst = struct.unpack_from("<ii", b, 16); p = 32
    classes, inst_cls, props, parent = {}, {}, {}, {}
    while p < len(b):
        name = b[p:p + 4]; cl, ul = struct.unpack_from("<II", b, p + 4); p += 16
        if cl == 0: data = b[p:p + ul]; p += ul
        else:
            raw = b[p:p + cl]; p += cl
            if raw[:4] == b"\x28\xb5\x2f\xfd": raise RuntimeError("zstd chunk not supported")
            data = _lz4(raw, ul)
        if name == b"INST":
            cid, = struct.unpack_from("<i", data, 0); sl, = struct.unpack_from("<I", data, 4)
            cname = data[8:8 + sl].decode(); q = 8 + sl + 1; cnt, = struct.unpack_from("<i", data, q); q += 4
            refs = _refs(data[q:q + 4 * cnt], cnt); classes[cid] = (cname, refs)
            for r in refs: inst_cls[r] = cname; props[r] = {}
        elif name == b"PROP":
            cid, = struct.unpack_from("<i", data, 0); sl, = struct.unpack_from("<I", data, 4)
            pname = data[8:8 + sl].decode(); q = 8 + sl; t = data[q]; q += 1
            cname, refs = classes[cid]; n = len(refs)
            vals = None
            if t == 0x01:  # String
                vals = []
                for _ in range(n):
                    l, = struct.unpack_from("<I", data, q); q += 4; vals.append(data[q:q + l].decode("latin1")); q += l
            elif t == 0x0E:  # Vector3
                xs = _floats(data[q:q + 4 * n], n); ys = _floats(data[q + 4 * n:q + 8 * n], n); zs = _floats(data[q + 8 * n:q + 12 * n], n)
                vals = list(zip(xs, ys, zs))
            elif t == 0x10:  # CFrame
                rots = []
                for _ in range(n):
                    rid = data[q]; q += 1
                    if rid == 0:
                        m = struct.unpack_from("<9f", data, q); q += 36; rots.append([list(m[0:3]), list(m[3:6]), list(m[6:9])])
                    else: rots.append(_special_rot(rid))
                xs = _floats(data[q:q + 4 * n], n); ys = _floats(data[q + 4 * n:q + 8 * n], n); zs = _floats(data[q + 8 * n:q + 12 * n], n)
                vals = [((xs[i], ys[i], zs[i]), rots[i]) for i in range(n)]
            elif t == 0x22 or t == 0x23:  # Content (newer): try to find ids as text
                txt = data[q:].decode("latin1"); found = re.findall(r"rbxassetid://\d+|asset/\?id=\d+", txt)
                vals = (found + [""] * n)[:n]
            if vals is not None:
                for r, v in zip(refs, vals): props[r][pname] = v
        elif name == b"PRNT":
            cnt, = struct.unpack_from("<i", data, 1)
            ch = _refs(data[5:5 + 4 * cnt], cnt); pa = _refs(data[5 + 4 * cnt:5 + 8 * cnt], cnt)
            for c, pp in zip(ch, pa): parent[c] = pp
        elif name == b"END\x00": break
    nodes = {r: dict(cls=inst_cls[r], props=props[r], children=[]) for r in inst_cls}
    roots = []
    for r in inst_cls:
        pp = parent.get(r, -1)
        (nodes[pp]["children"] if pp in nodes else roots).append(nodes[r])
    return roots

def load(b):
    if b.startswith(b"<roblox!"): return _binary(b)
    root = ET.fromstring(b.decode("latin1"))
    return [_xml_item(it) for it in root.findall("Item")]
