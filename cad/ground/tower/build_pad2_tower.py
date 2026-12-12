#!/usr/bin/env python3
"""Generate SolidCraft command scripts for a Starbase Pad 2 style launch tower,
chopsticks and launch mount, in the project's world frame (see docs/conventions.md).

Outputs (next to this file):
  tower.json             tower, chopsticks, ship QD arm, launch mount, pad. It uses the
                         stack parameters (booster_length, grid_fin_*, vehicle_diameter),
                         so run it after cad/stack/starship-v3.json.
  pad2-with-stack.json   the V3 stack script followed by tower.json: the whole scene.

World frame: z = 0 is the launch mount deck, where the booster stands; the ground is
at z = -launch_mount_height. The tower stands on +X ("tower side"). The chopsticks are
modelled closed, in the catch position, with their tops under the booster's +Y and -Y
grid fins.
"""
from __future__ import annotations

import json
import pathlib
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
_raw = tomllib.loads((ROOT / "reference" / "dimensions.toml").read_text())
ref = {f"{a}.{b}": v for a, sub in _raw.items() for b, v in sub.items()}


def mm(name: str) -> str:
    return f"{ref[name]['value']} mm"


def step(command: str, **params) -> dict:
    return {"command": command, "params": params}


CHOPSTICK_OPEN_DEG = 60  # PROVISIONAL
CHOPSTICK_TRACK_H = 500  # mm, PROVISIONAL

PARAMS = [
    ("tower_height", mm("tower.height"), "reference: tower.height"),
    ("tower_lightning_rod_height", mm("tower.lightning_rod_height"), "reference (PROVISIONAL)"),
    ("tower_width", mm("tower.width"), "reference: tower.width (PROVISIONAL)"),
    ("tower_offset", mm("tower.offset"), "reference: tower.offset (PROVISIONAL)"),
    ("tower_section_count", str(ref["tower.section_count"]["value"]), "reference (PROVISIONAL)"),
    ("launch_mount_height", mm("pad.launch_mount_height"), "reference (PROVISIONAL)"),
    ("launch_mount_width", mm("pad.launch_mount_width"), "reference (PROVISIONAL)"),
    ("tower_column", "1500 mm", "PROVISIONAL: corner column size"),
    ("tower_top_platform", "2000 mm", "PROVISIONAL: top platform thickness"),
    ("tower_section_height",
     "(tower_height - tower_lightning_rod_height - tower_top_platform) / tower_section_count",
     "derived"),
    ("chopstick_depth", "3500 mm", "PROVISIONAL: arm truss depth"),
    ("chopstick_width", "2500 mm", "PROVISIONAL: arm width"),
    ("chopstick_clearance", "750 mm", "PROVISIONAL: gap between an arm and the booster hull"),
    ("chopstick_open_angle", f"{CHOPSTICK_OPEN_DEG} deg", "PROVISIONAL: how far each arm swings open from the catch position"),
    ("chopstick_track_width", "800 mm", "PROVISIONAL: width of the track on top of each arm"),
    ("chopstick_track_height", f"{CHOPSTICK_TRACK_H} mm", "PROVISIONAL: height of the track on top of each arm"),
]

G = "-launch_mount_height"                      # ground level
CL = "(tower_width / 2 - tower_column / 2)"      # column centre line, from tower centre
SPAN = "(tower_width - tower_column)"            # column centre to column centre
RISE = "(tower_section_height - 900 mm)"         # diagonal rise in one section
DIAG = f"sqrt({SPAN} * {SPAN} + {RISE} * {RISE})"
FIN_BOTTOM = "booster_length - grid_fin_drop - grid_fin_thickness / 2"
ARM_TOP = f"{FIN_BOTTOM} - chopstick_track_height"   # the tracks on top reach the fins

steps = [step("parameters.add", name=n, expression=e, comment=c,
               **({"unit": ""} if n == "tower_section_count" else {}))
         for n, e, c in PARAMS]

# ---- corner columns -------------------------------------------------------
col_h = "tower_height - tower_lightning_rod_height - tower_top_platform"
for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)], 1):
    x = "tower_offset - tower_width / 2" if sx < 0 else "tower_offset + tower_width / 2 - tower_column"
    y = "-tower_width / 2" if sy < 0 else "tower_width / 2 - tower_column"
    kw = dict(body_name="Tower", operation="new") if i == 1 else dict(operation="join", targets=["Tower"])
    steps.append(step("solid.box", name=f"Tower column {i}", length="tower_column",
                      width="tower_column", height=col_h, corner=[x, y, G], **kw))

# ---- one truss section: 4 girts + 8 diagonals, then patterned up the tower --
section = []
for sx in (-1, 1):  # faces normal to X
    xf = f"tower_offset {'-' if sx < 0 else '+'} {CL}"
    n = f"Girt X{'-' if sx < 0 else '+'}"
    section.append(n)
    steps.append(step("solid.box", name=n, length="900 mm", width="tower_width", height="900 mm",
                      center=[xf, 0, f"{G} + 450 mm"], operation="join", targets=["Tower"]))
    for k, sy in enumerate((-1, 1)):
        n = f"Brace X{'-' if sx < 0 else '+'} {k + 1}"
        section.append(n)
        steps.append(step("solid.cylinder", name=n, radius="300 mm", height=DIAG,
                          base=[xf, f"{'-' if sy < 0 else ''}{CL}", f"{G} + 900 mm"],
                          axis=[0, f"{'' if sy < 0 else '-'}{SPAN} / 1 mm", f"{RISE} / 1 mm"],
                          operation="join", targets=["Tower"]))
for sy in (-1, 1):  # faces normal to Y
    yf = f"{'-' if sy < 0 else ''}{CL}"
    n = f"Girt Y{'-' if sy < 0 else '+'}"
    section.append(n)
    steps.append(step("solid.box", name=n, length="tower_width", width="900 mm", height="900 mm",
                      center=["tower_offset", yf, f"{G} + 450 mm"], operation="join", targets=["Tower"]))
    for k, sx in enumerate((-1, 1)):
        n = f"Brace Y{'-' if sy < 0 else '+'} {k + 1}"
        section.append(n)
        steps.append(step("solid.cylinder", name=n, radius="300 mm", height=DIAG,
                          base=[f"tower_offset {'-' if sx < 0 else '+'} {CL}", yf, f"{G} + 900 mm"],
                          axis=[f"{'' if sx < 0 else '-'}{SPAN} / 1 mm", 0, f"{RISE} / 1 mm"],
                          operation="join", targets=["Tower"]))
steps.append(step("solid.pattern.rectangular", name="Tower sections", features=section,
                  dir1=[0, 0, 1], count1="tower_section_count", spacing1="tower_section_height"))

# ---- top platform and lightning rod ----------------------------------------
top = f"{G} + tower_height - tower_lightning_rod_height"
steps += [
    step("solid.box", name="Tower top platform", length="tower_width + 2000 mm",
         width="tower_width + 2000 mm", height="tower_top_platform",
         center=["tower_offset", 0, f"{top} - tower_top_platform / 2"],
         operation="join", targets=["Tower"]),
    step("solid.cylinder", name="Lightning rod", radius="300 mm", height="tower_lightning_rod_height",
         base=["tower_offset", 0, top], operation="join", targets=["Tower"]),
]

# ---- chopsticks: carriage ring + two arms, closed (catch position) ----------
steps += [
    step("solid.box", name="Chopstick carriage", body_name="Chopsticks",
         length="tower_width + 3000 mm", width="tower_width + 3000 mm", height="5000 mm",
         center=["tower_offset", 0, f"{ARM_TOP} - 2500 mm"], operation="new"),
    step("solid.box", name="Chopstick carriage bore", length="tower_width + 400 mm",
         width="tower_width + 400 mm", height="5002 mm",
         center=["tower_offset", 0, f"{ARM_TOP} - 2500 mm"], operation="cut", targets=["Chopsticks"]),
]
ARM_X0 = "-(vehicle_diameter / 2 + 3500 mm)"
# Each arm is its own body and ends at the carriage's front face, where it is hinged.
CARRIAGE_FACE = "tower_offset - tower_width / 2 - 1500 mm"
ARM_LEN = f"{CARRIAGE_FACE} + vehicle_diameter / 2 + 3500 mm"
ARMS = ["Chopstick arm +Y", "Chopstick arm -Y"]
for name, y in zip(ARMS, ("vehicle_diameter / 2 + chopstick_clearance",
                          "-(vehicle_diameter / 2 + chopstick_clearance + chopstick_width)")):
    steps.append(step("solid.box", name=name, body_name=name, length=ARM_LEN,
                      width="chopstick_width", height="chopstick_depth",
                      corner=[ARM_X0, y, f"{ARM_TOP} - chopstick_depth"], operation="new"))

# lattice windows through both arms (sketch on XZ: sketch y = -world z)
zc = (ref["booster.length"]["value"] - ref["booster.grid_fin_drop"]["value"]
      - ref["booster.grid_fin_thickness"]["value"] / 2 - CHOPSTICK_TRACK_H)   # ARM_TOP
x0 = -(ref["vehicle.diameter"]["value"] / 2 + 3500) + 500
x1 = ref["tower.offset"]["value"] - ref["tower.width"]["value"] / 2 - 1500 - 500
steps += [
    step("sketch.create", name="Chopstick lattice field", plane="XZ"),
    step("sketch.rectangle.two_point", p0=[x0, -(zc - 400)], p1=[x1, -(zc - 3100)]),
    step("sketch.finish"),
    step("solid.cell_grid", name="Chopstick lattice", sketch="Chopstick lattice field",
         shape="square", size=1300, web=350, angle="45 deg", through_all=True,
         direction="symmetric", clip="snap", targets=ARMS),
]

# tracks along the top of each arm, centred on its width; the grid fins rest on them
ARM_MID_Y = "vehicle_diameter / 2 + chopstick_clearance + chopstick_width / 2"
for name, sy in zip(ARMS, ("", "-")):
    steps.append(step("solid.box", name=f"{name} track", length=ARM_LEN,
                      width="chopstick_track_width", height="chopstick_track_height",
                      corner=[ARM_X0, f"{sy}({ARM_MID_Y}) - chopstick_track_width / 2", ARM_TOP],
                      operation="join", targets=[name]))

# ---- ship quick disconnect arm ---------------------------------------------
steps.append(step("solid.box", name="Ship QD arm", body_name="Ship QD arm",
                  length="tower_offset - tower_width / 2 - vehicle_diameter / 2 + 200 mm",
                  width="3000 mm", height="3000 mm",
                  corner=["vehicle_diameter / 2", "-1500 mm", "booster_length + 1000 mm"],
                  operation="new"))

# ---- launch mount: square deck with a central opening, on 4 legs -------------
steps += [
    step("solid.box", name="Launch mount deck", body_name="Launch mount",
         length="launch_mount_width", width="launch_mount_width", height="6000 mm",
         center=[0, 0, "-3000 mm"], operation="new"),
    # The booster's engines hang down into the opening (outer bells reach 4420 mm from the axis)
    step("solid.cylinder", name="Launch mount opening", radius="vehicle_diameter / 2 - 30 mm",
         height="6002 mm", base=[0, 0, "-6001 mm"], operation="cut", targets=["Launch mount"]),
]
for i, (sx, sy) in enumerate([(-1, -1), (1, -1), (1, 1), (-1, 1)], 1):
    steps.append(step("solid.box", name=f"Launch mount leg {i}", length="5000 mm", width="5000 mm",
                      height="launch_mount_height - 6000 mm",
                      center=[f"{'-' if sx < 0 else ''}(launch_mount_width / 2 - 2500 mm)",
                              f"{'-' if sy < 0 else ''}(launch_mount_width / 2 - 2500 mm)",
                              "-(launch_mount_height + 6000 mm) / 2"],
                      operation="join", targets=["Launch mount"]))

# ---- pad slab with the flame trench (exhaust leaves towards -X) --------------
steps += [
    step("solid.box", name="Pad", body_name="Pad", length="100000 mm", width="90000 mm",
         height="10000 mm", corner=["-60000 mm", "-45000 mm", f"{G} - 10000 mm"], operation="new"),
    step("solid.box", name="Flame trench", length="67000 mm", width="14000 mm", height="8001 mm",
         corner=["-60001 mm", "-7000 mm", f"{G} - 8000 mm"], operation="cut", targets=["Pad"]),
]

# ---- colours ----------------------------------------------------------------
steps += [
    step("appearance.assign", bodies=["Tower", "Ship QD arm"], color="#3a3f45"),
    step("appearance.assign", bodies=["Chopsticks"] + ARMS, color="#2b2e33"),
    step("appearance.assign", bodies=["Launch mount"], color="#8c9094"),
    step("appearance.assign", bodies=["Pad"], color="#c2bcae"),
]

# ---- chopstick hinges: the arms swing open about vertical axes on the carriage --
# The tower and carriage form one grounded component; each arm is a component of its own.
# A hinge sits at the arm's outer corner on the carriage face. Its axis points down for
# the +Y arm and up for the -Y arm, so a positive angle opens both arms away from the
# booster. 0 is the catch position as modelled; the -Y arm mirrors the +Y arm.
# Joint origins take plain numbers, so the hinge points are worked out here from the
# reference values (and the PROVISIONAL sizes in PARAMS): regenerate after changing them.
v = lambda name: ref[name]["value"]  # noqa: E731
hinge_x = v("tower.offset") - v("tower.width") / 2 - 1500
hinge_y = v("vehicle.diameter") / 2 + 750 + 2500          # + chopstick_clearance + chopstick_width
hinge_z = zc - 3500 / 2                                   # ARM_TOP - chopstick_depth / 2
steps += [
    step("component.create", name="Tower structure", parent="root", activate=False),
    step("component.move_bodies", bodies=["Tower", "Chopsticks"], component="Tower structure"),
    step("occurrence.ground", occurrence="Tower structure:1", grounded=True),
]
for arm in ARMS:
    steps += [step("component.create", name=arm, parent="root", activate=False),
              step("component.move_bodies", bodies=[arm], component=arm)]
for arm, sy, hinge in ((ARMS[0], 1, "Chopstick hinge +Y"), (ARMS[1], -1, "Chopstick hinge -Y")):
    point = [hinge_x, sy * hinge_y, hinge_z]
    axis = [0, 0, -sy]
    steps.append(step("joint.create", type="revolute", name=hinge, flip=True,
                      limits=[[0, "chopstick_open_angle"]],
                      a={"occurrence": "Tower structure", "point": point, "z": axis},
                      b={"occurrence": arm, "point": point, "z": axis}))
steps += [
    step("joint.motion_link", a="Chopstick hinge +Y", b="Chopstick hinge -Y", ratio=1),
    step("motion.study", name="Chopsticks open and close", steps=20,
         keys=[{"joint": "Chopstick hinge +Y",
                "points": [[0, 0], [10, CHOPSTICK_OPEN_DEG], [20, 0]]}]),
]


def write(path: pathlib.Path, data: dict) -> None:
    # LF line endings on every OS, so a regenerated script matches the committed one.
    path.write_text(json.dumps(data, indent=1) + "\n", newline="\n")


write(HERE / "tower.json", {"commands": steps})
stack = json.loads((ROOT / "cad" / "stack" / "starship-v3.json").read_text())["commands"]
write(HERE / "pad2-with-stack.json", {"commands": stack + steps})
print(f"tower: {len(steps)} steps; scene: {len(stack) + len(steps)} steps")
