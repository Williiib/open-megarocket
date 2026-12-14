#!/usr/bin/env python3
"""Generate the SolidCraft command scripts for the Starship V3 stack (outer shape only).

Writes cad/stack/starship-v3/*.json, one file per build stage. Each file has a
batch's shape ({"commands": [...]}) and can be run with the SolidCraft MCP `batch`
tool (path) or with `solidcraft-cli run`.

All shared sizes are model parameters named after reference/dimensions.toml
entries. Shapes that are not yet sourced (nose profile, flap outlines, grid fin
size) are marked PROVISIONAL in the parameter comments and below.
"""
from __future__ import annotations

import json
import math
import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent / "starship-v3"
sys.path.insert(0, str(ROOT / "cad" / "engines"))
from raptor import BASE_EXIT_DIAMETER, BASE_HEIGHT, combined_raptor_steps  # noqa: E402

_raw = tomllib.loads((ROOT / "reference" / "dimensions.toml").read_text())
ref = {f"{a}.{b}": v for a, sub in _raw.items() for b, v in sub.items()}


def mm(name: str) -> str:
    return f"{ref[name]['value']} mm"


R = ref["vehicle.diameter"]["value"] / 2
NOSE_L = ref["ship.nosecone_length"]["value"]
NOSE_TIP_R = ref["ship.nose_tip_radius"]["value"]

# --------------------------------------------------------------------------
# Parameters (name, expression, comment)
# --------------------------------------------------------------------------
PARAMS = [
    ("vehicle_diameter", mm("vehicle.diameter"), "reference: vehicle.diameter"),
    ("booster_length", mm("booster.length"), "reference: booster.length (V3)"),
    ("ship_length", mm("ship.length"), "reference: ship.length"),
    ("ship_nosecone_length", mm("ship.nosecone_length"), "reference: ship.nosecone_length (PROVISIONAL)"),
    ("hot_stage_height", mm("booster.hot_stage_height"), "reference: booster.hot_stage_height (PROVISIONAL)"),
    ("engine_bay_depth", "1800 mm", "PROVISIONAL: how far the ship's engine bells sit recessed in its aft skirt"),
    ("booster_engine_recess", mm("booster.engine_recess"), "reference: booster.engine_recess (PROVISIONAL)"),
    ("grid_fin_span", mm("booster.grid_fin_span"), "reference: booster.grid_fin_span (PROVISIONAL)"),
    ("grid_fin_width", mm("booster.grid_fin_width"), "reference: booster.grid_fin_width (PROVISIONAL)"),
    ("grid_fin_thickness", mm("booster.grid_fin_thickness"), "reference: booster.grid_fin_thickness (PROVISIONAL)"),
    ("grid_fin_drop", mm("booster.grid_fin_drop"), "reference: booster.grid_fin_drop (PROVISIONAL)"),
    ("aft_flap_thickness", "500 mm", "PROVISIONAL"),
    ("fwd_flap_thickness", "400 mm", "PROVISIONAL"),
    ("heat_shield_thickness", "60 mm", "Exaggerated tile layer so it shows at display scale"),
]

SHIP_BASE = "booster_length"
NOSE_BASE = "booster_length + ship_length - ship_nosecone_length"


def step(command: str, **params) -> dict:
    return {"command": command, "params": params}


# --------------------------------------------------------------------------
# Nose profile: tangent ogive with a spherical tip, total length NOSE_L
# --------------------------------------------------------------------------
def blunted_ogive(total_len: float, radius: float, tip_r: float, n: int = 40):
    """Points (r, z) from the base (radius, 0) to the tip (0, total_len)."""

    def build(sharp_len: float):
        rho = (radius**2 + sharp_len**2) / (2 * radius)
        # x measured from the sharp tip, along the axis towards the base
        x0 = sharp_len - math.sqrt((rho - tip_r) ** 2 - (rho - radius) ** 2)
        y_t = tip_r * (rho - radius) / (rho - tip_r)
        x_t = x0 - math.sqrt(tip_r**2 - y_t**2)
        x_apex = x0 - tip_r
        return rho, x0, x_t, y_t, x_apex

    # find the sharp length whose blunted nose is total_len long
    lo, hi = total_len, total_len * 2
    for _ in range(200):
        mid = (lo + hi) / 2
        _, _, _, _, x_apex = build(mid)
        if mid - x_apex > total_len:
            hi = mid
        else:
            lo = mid
    sharp = (lo + hi) / 2
    rho, x0, x_t, y_t, x_apex = build(sharp)

    pts = []
    # ogive part, from base (x = sharp) to the tangent point x_t
    for i in range(n + 1):
        x = sharp - (sharp - x_t) * (i / n) ** 0.8
        r = math.sqrt(rho**2 - (sharp - x) ** 2) + radius - rho
        pts.append((r, sharp - x))
    # spherical cap, from the tangent point to the apex
    a0 = math.atan2(y_t, x_t - x0)  # angle of tangent point about sphere centre
    for i in range(1, 9):
        a = a0 + (math.pi - a0) * i / 8
        x = x0 + tip_r * math.cos(a)
        r = tip_r * math.sin(a)
        pts.append((max(r, 0.0), sharp - x))
    pts[-1] = (0.0, total_len)
    pts[0] = (radius, 0.0)
    # z measured from nose base
    return [(round(r, 3), round(z, 3)) for r, z in pts]


NOSE_PTS = blunted_ogive(NOSE_L, R, NOSE_TIP_R)


def nose_r(z: float) -> float:
    """Hull radius of the nose at height z above the nose base."""
    for (r0, z0), (r1, z1) in zip(NOSE_PTS, NOSE_PTS[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return 0.0


def ring(n: int, radius: float, phase_deg: float = 0.0):
    return [
        (round(radius * math.cos(math.radians(phase_deg + 360 * k / n)), 3),
         round(radius * math.sin(math.radians(phase_deg + 360 * k / n)), 3))
        for k in range(n)
    ]


# --------------------------------------------------------------------------
# Stage 1: parameters, booster hull, booster engines
# --------------------------------------------------------------------------
stage1 = [step("parameters.add", name=n, expression=e, comment=c) for n, e, c in PARAMS]
stage1 += [
    step("solid.cylinder", name="Booster hull", body_name="Booster hull",
         radius="vehicle_diameter / 2", height="booster_length - hot_stage_height",
         base=[0, 0, 0], operation="new"),
    step("solid.cylinder", name="Booster engine bay", radius="vehicle_diameter / 2 - 150 mm",
         height="booster_engine_recess + 1 mm", base=[0, 0, "-1 mm"], operation="cut",
         targets=["Booster hull"]),
    step("solid.cylinder", name="Booster thrust plate", body_name="Booster engines",
         radius="vehicle_diameter / 2 - 150 mm", height="100 mm",
         base=[0, 0, "booster_engine_recess - 100 mm"], operation="new"),
]
# 33 Raptors hanging below the aft skirt: 3 centre, 10 middle ring, 20 outer ring.
# One engine (cad/engines/raptor.py) is built at the origin, joined into one body,
# copied to its ring and patterned. Each engine's side turbopump faces the centre,
# except the 3 centre engines, which face outwards, so neighbours never touch.
RAPTOR_SCALE = ref["booster.engine_exit_diameter"]["value"] / BASE_EXIT_DIAMETER
RAPTOR_H = round(BASE_HEIGHT * RAPTOR_SCALE, 3)
ENGINE_Z = f"booster_engine_recess - 100 mm - {RAPTOR_H} mm"   # nozzle exit plane
ENGINE_RINGS = [  # (body, count, radius, phase in degrees, turn so the turbopump faces the centre)
    ("Booster Raptor C", 3, ref["booster.engine_ring_radius_centre"]["value"], 90, 180),
    ("Booster Raptor M", 10, ref["booster.engine_ring_radius_middle"]["value"], 18, 0),
    ("Booster Raptor", 20, ref["booster.engine_ring_radius_outer"]["value"], 9, 0),
]
stage1 += combined_raptor_steps(step, RAPTOR_SCALE, prefix="Booster Raptor", body="Booster Raptor")
BOOSTER_RAPTORS = []
for body, count, radius, phase, turn in ENGINE_RINGS:
    a = math.radians(phase)
    move = dict(name=f"{body} place", bodies=["Booster Raptor"], angle=f"{phase + turn} deg",
                translate=[round(radius * math.cos(a), 3), round(radius * math.sin(a), 3), ENGINE_Z])
    if body != "Booster Raptor":
        move.update(copy=True, body_name=body)
    stage1.append(step("solid.move", **move))
ENGINE_PLACEMENTS = {}  # body -> where it sits; scripts/instance_glb_engines.py reads this
engine_z = ref["booster.engine_recess"]["value"] - 100 - RAPTOR_H
for body, count, radius, phase, turn in ENGINE_RINGS:
    stage1.append(step("solid.pattern.circular", name=f"{body} ring", bodies=[body], axis="Z", count=count))
    for i in range(count):
        name = body if i == 0 else f"{body} ({i + 1})"
        BOOSTER_RAPTORS.append(name)
        a = math.radians(phase + 360 * i / count)
        ENGINE_PLACEMENTS[name] = {
            "angle_deg": round((phase + turn + 360 * i / count) % 360, 6),
            "translate_mm": [round(radius * math.cos(a), 3), round(radius * math.sin(a), 3), round(engine_z, 3)],
        }

# --------------------------------------------------------------------------
# Stage 2: hot-stage ring with vents
# --------------------------------------------------------------------------
stage2 = [
    step("solid.cylinder", name="Hot-stage ring", body_name="Hot-stage ring",
         radius="vehicle_diameter / 2", height="hot_stage_height",
         base=[0, 0, "booster_length - hot_stage_height"], operation="new"),
    step("solid.cylinder", name="Hot-stage ring bore", radius="vehicle_diameter / 2 - 200 mm",
         height="hot_stage_height + 2 mm", base=[0, 0, "booster_length - hot_stage_height - 1 mm"],
         operation="cut", targets=["Hot-stage ring"]),
    step("solid.box", name="Hot-stage vent", length=700, width=900,
         height="hot_stage_height - 600 mm",
         center=["vehicle_diameter / 2 - 100 mm", 0, "booster_length - hot_stage_height / 2"],
         operation="cut", targets=["Hot-stage ring"]),
    step("solid.pattern.circular", name="Hot-stage vents", features=["Hot-stage vent"],
         axis="Z", count=20),
]

# --------------------------------------------------------------------------
# Stage 3: grid fins (3, at 90 / 180 / 270 deg: the open side faces the tower, +X)
# --------------------------------------------------------------------------
stage3 = [
    step("solid.box", name="Grid fin", body_name="Grid fin",
         length="grid_fin_span", width="grid_fin_width", height="grid_fin_thickness",
         center=["-(vehicle_diameter / 2 + 150 mm + grid_fin_span / 2)", 0,
                 "booster_length - grid_fin_drop"], operation="new"),
    step("sketch.create", name="Grid fin lattice field", plane="XY",
         offset="booster_length - grid_fin_drop + grid_fin_thickness / 2"),
    step("sketch.rectangle.center", center=[-(R + 150 + 1800), 0],
         corner=[-(R + 150 + 1800) + 1800 - 180, 2400 - 180]),
    step("sketch.finish"),
    step("solid.cell_grid", name="Grid fin lattice", sketch="Grid fin lattice field",
         shape="square", size=330, web=70, angle="45 deg", through_all=True,
         direction="negative", clip="snap", targets=["Grid fin"]),
    step("solid.pattern.circular", name="Grid fins", bodies=["Grid fin"], axis="Z",
         count=3, angle="180 deg", alignment="center"),
]

# --------------------------------------------------------------------------
# Stage 4: ship hull, ship engines, nosecone
# --------------------------------------------------------------------------
stage4 = [
    step("solid.cylinder", name="Ship hull", body_name="Ship hull",
         radius="vehicle_diameter / 2", height="ship_length - ship_nosecone_length",
         base=[0, 0, SHIP_BASE], operation="new"),
    step("solid.cylinder", name="Ship engine bay", radius="vehicle_diameter / 2 - 150 mm",
         height="engine_bay_depth + 1 mm", base=[0, 0, "booster_length - 1 mm"],
         operation="cut", targets=["Ship hull"]),
    step("solid.cylinder", name="Ship thrust plate", body_name="Ship engines",
         radius="vehicle_diameter / 2 - 150 mm", height="100 mm",
         base=[0, 0, "booster_length + engine_bay_depth - 100 mm"], operation="new"),
]
for i, (x, y) in enumerate(ring(3, 1100, 0), 1):  # sea-level Raptors, ~1.3 m exit
    stage4.append(step("solid.cone", name=f"Ship SL bell {i}", radius=650, top_radius=280,
                       height="engine_bay_depth - 100 mm", base=[x, y, SHIP_BASE],
                       operation="join", targets=["Ship engines"]))
for i, (x, y) in enumerate(ring(3, 2950, 60), 1):  # RVacs, ~2.3 m exit
    stage4.append(step("solid.cone", name=f"Ship RVac bell {i}", radius=1150, top_radius=380,
                       height="engine_bay_depth - 100 mm", base=[x, y, SHIP_BASE],
                       operation="join", targets=["Ship engines"]))

NL = NOSE_PTS[-1][1]
stage4 += [
    step("sketch.create", name="Nose profile",
         plane={"origin": [0, 0, NOSE_BASE], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}),
    step("sketch.line", points=[[0, NL], [0, 0], [R, 0]]),
    step("sketch.spline.fit_point",
         points=["l2.end"] + [[r, z] for r, z in NOSE_PTS[1:-1]] + ["l1.start"]),
    step("sketch.finish"),
    step("solid.revolve", name="Nosecone", body_name="Nosecone", sketch="Nose profile",
         axis={"type": "sketch_axis", "axis": "y"}, operation="new"),
]

# --------------------------------------------------------------------------
# Stage 5: flaps (windward side is -X)
# --------------------------------------------------------------------------
AFT_X = -1200  # flap plane, shifted windward
AFT = [[4000, 1300], [8000, 1800], [8000, 11300], [4000, 13300]]
FWD_ZB, FWD_ZT = 1500.0, 9500.0
FWD = [
    [round(nose_r(FWD_ZB) - 300, 1), FWD_ZB],
    [round(nose_r(FWD_ZB) + 2600, 1), FWD_ZB + 600],
    [round(nose_r(FWD_ZT) + 1800, 1), FWD_ZT - 800],
    [round(nose_r(FWD_ZT) - 300, 1), FWD_ZT],
]
FWD_AZ = 70.0  # forward flaps shifted leeward: 140 deg apart about +X
ca, sa = math.cos(math.radians(FWD_AZ)), math.sin(math.radians(FWD_AZ))
stage5 = [
    step("sketch.create", name="Aft flap outline",
         plane={"origin": [AFT_X, 0, SHIP_BASE], "x_dir": [0, 1, 0], "y_dir": [0, 0, 1]}),
    step("sketch.line", points=AFT, closed=True),
    step("sketch.finish"),
    step("solid.extrude", name="Aft flap", body_name="Aft flap +Y", sketch="Aft flap outline",
         distance="aft_flap_thickness", direction="symmetric", operation="new"),
    step("solid.mirror", name="Aft flap mirror", features=["Aft flap"], plane="XZ"),
    step("sketch.create", name="Forward flap outline",
         plane={"origin": [0, 0, NOSE_BASE], "x_dir": [round(ca, 9), round(sa, 9), 0],
                "y_dir": [0, 0, 1]}),
    step("sketch.line", points=FWD, closed=True),
    step("sketch.finish"),
    step("solid.extrude", name="Forward flap", body_name="Forward flap +Y",
         sketch="Forward flap outline", distance="fwd_flap_thickness",
         direction="symmetric", operation="new"),
    step("solid.mirror", name="Forward flap mirror", features=["Forward flap"], plane="XZ"),
    step("body.rename", body="Body1", name="Aft flap -Y"),
    step("body.rename", body="Body2", name="Forward flap -Y"),
]

# --------------------------------------------------------------------------
# Stage 6: heat shield on the windward half of the ship barrel
# --------------------------------------------------------------------------
stage6 = [
    step("solid.cylinder", name="Heat shield", body_name="Heat shield",
         radius="vehicle_diameter / 2 + heat_shield_thickness",
         height="ship_length - ship_nosecone_length - 300 mm",
         base=[0, 0, "booster_length + 300 mm"], operation="new"),
    step("solid.cylinder", name="Heat shield bore", radius="vehicle_diameter / 2",
         height="ship_length", base=[0, 0, "booster_length"], operation="cut",
         targets=["Heat shield"]),
    step("solid.box", name="Heat shield leeward cut", length="vehicle_diameter",
         width="2 * vehicle_diameter", height="ship_length + 2 mm",
         corner=[0, "-vehicle_diameter", "booster_length - 1 mm"], operation="cut",
         targets=["Heat shield"]),
    step("appearance.assign", bodies=["Booster hull", "Ship hull", "Nosecone", "Aft flap +Y",
                                      "Aft flap -Y", "Forward flap +Y", "Forward flap -Y"],
         color="#c9ced3", pbr={"metallic": 0.9, "roughness": 0.35, "dielectric_ior": 1.5}),
    step("appearance.assign", bodies=["Hot-stage ring"], color="#9ea4aa"),
    step("appearance.assign", bodies=["Grid fin", "Grid fin (2)", "Grid fin (3)"], color="#5f646a"),
    step("appearance.assign", bodies=["Booster engines", "Ship engines"] + BOOSTER_RAPTORS, color="#3d4045"),
    step("appearance.assign", bodies=["Heat shield"], color="#1b1c1f"),
]

OUT.mkdir(exist_ok=True)
for name, steps in [("1-booster", stage1), ("2-hot-stage-ring", stage2),
                    ("3-grid-fins", stage3), ("4-ship", stage4),
                    ("5-flaps", stage5), ("6-heat-shield", stage6)]:
    (OUT / f"{name}.json").write_text(json.dumps({"commands": steps}, indent=1) + "\n", newline="\n")
(OUT / "booster-engine-placements.json").write_text(
    json.dumps({"reference": "Booster Raptor", "engines": ENGINE_PLACEMENTS}, indent=1) + "\n", newline="\n")
all_steps = stage1 + stage2 + stage3 + stage4 + stage5 + stage6
(OUT.parent / "starship-v3.json").write_text(json.dumps({"commands": all_steps}, indent=1) + "\n",
                                             newline="\n")
print(f"nose: {len(NOSE_PTS)} points, length {NL:.1f}; fwd flap outline {FWD}")
