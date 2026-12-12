#!/usr/bin/env python3
"""Shrink a SolidCraft GLB export by sharing one mesh between the booster's 33 Raptors.

SolidCraft writes every body as its own mesh in world coordinates, so 33 copies
of the same engine cost 33 meshes. This script keeps the reference engine's mesh,
moves it into the engine's own frame, and points every engine node at it with
its own rotation and translation (read from
cad/stack/starship-v3/booster-engine-placements.json, written by the generator).
Unused meshes and buffer data are dropped. Standard library only.

    python3 scripts/instance_glb_engines.py export.glb site/models/open-megarocket.glb [engine.glb]

engine.glb (optional): a second export holding the reference engine at a coarser
mesh (file.export with `bodies: ["Booster Raptor"]` and a `chord`), used as the
shared mesh instead of the one in export.glb.
"""
from __future__ import annotations

import json
import math
import pathlib
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLACEMENTS = ROOT / "cad" / "stack" / "starship-v3" / "booster-engine-placements.json"


def read_glb(path):
    data = pathlib.Path(path).read_bytes()
    magic, _version, _length = struct.unpack_from("<III", data, 0)
    assert magic == 0x46546C67, "not a GLB file"
    jlen, jtype = struct.unpack_from("<II", data, 12)
    assert jtype == 0x4E4F534A
    gltf = json.loads(data[20:20 + jlen])
    off = 20 + jlen
    blen, btype = struct.unpack_from("<II", data, off)
    assert btype == 0x004E4942
    return gltf, bytearray(data[off + 8:off + 8 + blen])


def write_glb(path, gltf, binary):
    js = json.dumps(gltf, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    binary = bytes(binary) + b"\0" * (-len(binary) % 4)
    total = 12 + 8 + len(js) + 8 + len(binary)
    out = struct.pack("<III", 0x46546C67, 2, total)
    out += struct.pack("<II", len(js), 0x4E4F534A) + js
    out += struct.pack("<II", len(binary), 0x004E4942) + binary
    pathlib.Path(path).write_bytes(out)


def accessor_bytes(gltf, binary, index):
    acc = gltf["accessors"][index]
    view = gltf["bufferViews"][acc["bufferView"]]
    assert "byteStride" not in view or acc["type"] != "VEC3" or view["byteStride"] == 12
    sizes = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}
    comp = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[acc["componentType"]]
    start = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
    return bytes(binary[start:start + acc["count"] * sizes[acc["type"]] * comp])


def main(src, dst, engine_src=None):
    gltf, binary = read_glb(src)
    spec = json.loads(PLACEMENTS.read_text())
    places, ref_name = spec["engines"], spec["reference"]
    nodes = {n.get("name"): n for n in gltf["nodes"]}
    missing = [name for name in places if name not in nodes]
    if missing:
        sys.exit(f"engines not in the GLB: {missing[:5]}")

    # The reference engine's mesh, moved from world into the engine's own frame.
    ref = places[ref_name]
    a = math.radians(ref["angle_deg"])
    c, s = math.cos(-a), math.sin(-a)
    tx, ty, tz = ref["translate_mm"]
    if engine_src:
        egltf, ebinary = read_glb(engine_src)
        enode = next(n for n in egltf["nodes"] if n.get("name") == ref_name)
    else:
        egltf, ebinary, enode = gltf, binary, nodes[ref_name]
    mesh = json.loads(json.dumps(egltf["meshes"][enode["mesh"]]))
    new_views = []  # (bytes, target)
    for prim in mesh["primitives"]:
        if egltf is not gltf:
            if "material" in prim:
                gltf.setdefault("materials", []).append(egltf["materials"][prim["material"]])
                prim["material"] = len(gltf["materials"]) - 1
            if "indices" in prim:
                acc = dict(egltf["accessors"][prim["indices"]])
                acc.pop("byteOffset", None)
                acc["bufferView"] = len(gltf["bufferViews"]) + len(new_views)
                new_views.append((accessor_bytes(egltf, ebinary, prim["indices"]), 34963))
                gltf["accessors"].append(acc)
                prim["indices"] = len(gltf["accessors"]) - 1
        for key in list(prim["attributes"]):
            if key not in ("POSITION", "NORMAL"):
                if egltf is not gltf:
                    del prim["attributes"][key]
                continue
            raw = accessor_bytes(egltf, ebinary, prim["attributes"][key])
            vals = struct.unpack(f"<{len(raw) // 4}f", raw)
            out = []
            for i in range(0, len(vals), 3):
                x, y, z = vals[i:i + 3]
                if key == "POSITION":
                    x, y, z = x - tx, y - ty, z - tz
                out += [c * x - s * y, s * x + c * y, z]
            acc = dict(egltf["accessors"][prim["attributes"][key]])
            if key == "POSITION":
                acc["min"] = [min(out[k::3]) for k in range(3)]
                acc["max"] = [max(out[k::3]) for k in range(3)]
            acc.pop("byteOffset", None)
            acc["bufferView"] = len(gltf["bufferViews"]) + len(new_views)
            new_views.append((struct.pack(f"<{len(out)}f", *out), 34962))
            gltf["accessors"].append(acc)
            prim["attributes"][key] = len(gltf["accessors"]) - 1
    mesh["name"] = "Raptor (shared)"
    for data, target in new_views:
        gltf["bufferViews"].append({"buffer": 0, "byteOffset": len(binary), "byteLength": len(data),
                                    "target": target})
        binary += data + b"\0" * (-len(data) % 4)
    gltf["meshes"].append(mesh)
    shared = len(gltf["meshes"]) - 1

    for name, place in places.items():
        node = nodes[name]
        half = math.radians(place["angle_deg"]) / 2
        node["mesh"] = shared
        node.pop("matrix", None)
        node["rotation"] = [0.0, 0.0, math.sin(half), math.cos(half)]
        node["translation"] = place["translate_mm"]

    # Drop meshes, accessors and buffer views nothing uses any more, then repack.
    used_meshes = sorted({n["mesh"] for n in gltf["nodes"] if "mesh" in n})
    mesh_map = {old: new for new, old in enumerate(used_meshes)}
    gltf["meshes"] = [gltf["meshes"][i] for i in used_meshes]
    for n in gltf["nodes"]:
        if "mesh" in n:
            n["mesh"] = mesh_map[n["mesh"]]
    used_acc = sorted({i for m in gltf["meshes"] for p in m["primitives"]
                       for i in list(p["attributes"].values()) + ([p["indices"]] if "indices" in p else [])})
    acc_map = {old: new for new, old in enumerate(used_acc)}
    gltf["accessors"] = [gltf["accessors"][i] for i in used_acc]
    for m in gltf["meshes"]:
        for p in m["primitives"]:
            p["attributes"] = {k: acc_map[v] for k, v in p["attributes"].items()}
            if "indices" in p:
                p["indices"] = acc_map[p["indices"]]
    used_views = sorted({a["bufferView"] for a in gltf["accessors"]})
    view_map, packed, views = {}, bytearray(), []
    for old in used_views:
        v = dict(gltf["bufferViews"][old])
        chunk = binary[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
        packed += b"\0" * (-len(packed) % 4)
        v["byteOffset"] = len(packed)
        packed += chunk
        view_map[old] = len(views)
        views.append(v)
    gltf["bufferViews"] = views
    for a in gltf["accessors"]:
        a["bufferView"] = view_map[a["bufferView"]]
    gltf["buffers"] = [{"byteLength": len(packed) + (-len(packed) % 4)}]
    write_glb(dst, gltf, packed)
    print(f"{src}: {pathlib.Path(src).stat().st_size:,} bytes -> {dst}: {pathlib.Path(dst).stat().st_size:,} bytes; "
          f"{len(places)} engines share one mesh")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(*sys.argv[1:])
