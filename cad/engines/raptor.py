"""Raptor engine, outer shape only (see SAFETY.md): nozzle bell, chamber, the two
turbopump stacks, the visible manifolds and ducts, and the gimbal block.

Used by build_raptor.py (one engine) and cad/stack/build_starship_v3.py (the 33
booster engines). Proportions are estimated from photos (status "unverified");
the overall size comes from reference/dimensions.toml (raptor.exit_diameter,
raptor.length).

Local frame, at scale 1: mm, engine axis +Z, z = 0 at the nozzle exit,
exit diameter 1300 mm, height 3050 mm, the side turbopump stack on -X and the
thin vertical line on +X. `s` scales every size.
"""
from __future__ import annotations

import math

BASE_EXIT_DIAMETER = 1300.0
BASE_HEIGHT = 3050.0
BASE_REACH = 820.0       # farthest point from the axis (the oval manifold, on -X)


def raptor_steps(step, s: float = 1.0, prefix: str = "Raptor"):
    """Return (steps, body_names) that build one engine at the origin."""
    C: list[dict] = []
    bodies: list[str] = []

    def k(v):
        return round(v * s, 3)

    def P(pts):
        return [[k(a) for a in p] for p in pts]

    def nm(part):
        return f"{prefix} {part}"

    def add(command, part, **p):
        if "body_name" in p:
            bodies.append(p["body_name"])
        C.append(step(command, name=nm(part), **p))

    xz = {"origin": [0, 0, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]}

    def cyl(part, r, z0, h, x=0.0, y=0.0, axis=None):
        p = dict(body_name=nm(part), radius=k(r), height=k(h), base=[k(x), k(y), k(z0)], operation="new")
        if axis:
            p["axis"] = axis
        add("solid.cylinder", part, **p)

    def cone(part, r0, r1, z0, h, x=0.0):
        add("solid.cone", part, body_name=nm(part), radius=k(r0), top_radius=k(r1), height=k(h),
            base=[k(x), 0, k(z0)], operation="new")

    def torus(part, major, minor, z, x=0.0):
        add("solid.torus", part, body_name=nm(part), major=k(major), minor=k(minor),
            center=[k(x), 0, k(z)], operation="new")

    def pipe(part, plane, pts, fillet, dia, closed=False):
        """A planar polyline with filleted corners, swept as a round pipe."""
        plane = dict(plane, origin=[k(v) for v in plane["origin"]])
        C.append(step("sketch.create", name=nm(part) + " path", plane=plane))
        C.append(step("sketch.line", points=P(pts), closed=closed))
        n = len(pts) if closed else len(pts) - 1
        corners = n if closed else n - 1
        for i in range(corners):
            C.append(step("sketch.fillet", a=f"l{i + 1}", b=f"l{(i + 1) % n + 1}", radius=k(fillet)))
        path = []
        for i in range(n):
            path.append(f"l{i + 1}")
            if i < corners:
                path.append(f"a{i + 1}")
        C.append(step("sketch.finish"))
        add("solid.pipe", part, body_name=nm(part), path_sketch=nm(part) + " path", path=path,
            diameter=k(dia), operation="new")

    def ribs(part, body, cx, r_in, r_out, z0, h, count, width=30):
        add("solid.box", part, length=k(r_out - r_in), width=k(width), height=k(h),
            center=[k(cx + (r_in + r_out) / 2), 0, k(z0 + h / 2)], operation="join", targets=[nm(body)])
        C.append(step("solid.pattern.circular", name=nm(part) + " ring", features=[nm(part)], count=count,
                      axis={"origin": [k(cx), 0, 0], "dir": [0, 0, 1]}))

    # Parts that meet overlap a little rather than touching face to face, so the
    # join stays one piece at any scale (rounding can open a 0.001 mm gap).

    # Nozzle bell: a thin wall of revolution
    outer = [[650, 0], [645, 150], [625, 380], [590, 620], [540, 860], [480, 1080], [425, 1260], [395, 1340]]
    inner = [[365, 1340], [395, 1260], [450, 1080], [510, 860], [560, 620], [595, 380], [615, 150], [620, 0]]
    C += [
        step("sketch.create", name=nm("bell profile"), plane=xz),
        step("sketch.spline.fit_point", points=P(outer)),
        step("sketch.line", points=P([outer[-1], inner[0]])),
        step("sketch.spline.fit_point", points=P(inner)),
        step("sketch.line", points=P([inner[-1], outer[0]])),
        step("sketch.finish"),
    ]
    add("solid.revolve", "nozzle bell", body_name=nm("nozzle bell"), sketch=nm("bell profile"),
        axis={"type": "sketch_axis", "axis": "y"}, operation="new")

    # Throat and combustion chamber
    C += [
        step("sketch.create", name=nm("chamber profile"), plane=xz),
        step("sketch.line", points=P([[0, 2120], [0, 1330], [395, 1330]])),
        step("sketch.spline.fit_point", points=["l2.end"] + P(
            [[380, 1400], [300, 1510], [215, 1600], [200, 1650], [235, 1720],
             [258, 1800], [258, 1950], [230, 2060], [185, 2120]]) + ["l1.start"]),
        step("sketch.finish"),
    ]
    add("solid.revolve", "chamber", body_name=nm("chamber"), sketch=nm("chamber profile"),
        axis={"type": "sketch_axis", "axis": "y"}, operation="new")

    torus("nozzle manifold", 405, 45, 1335)
    torus("chamber ring low", 262, 35, 1830)
    torus("chamber ring high", 268, 40, 1965)

    # Main powerhead on the axis, up to the gimbal block
    cyl("main powerhead", 168, 2100, 550)
    cyl("main flange 1", 190, 2320, 110)
    cyl("main flange 2", 182, 2530, 100)
    ribs("main ribs 1", "main flange 1", 0, 180, 212, 2320, 110, 24)
    ribs("main ribs 2", "main flange 2", 0, 172, 204, 2530, 100, 24)
    cyl("main cap", 178, 2630, 30)
    cyl("gimbal shaft", 95, 2650, 260)
    add("solid.box", "gimbal block", body_name=nm("gimbal block"), length=k(360), width=k(360),
        height=k(150), center=[0, 0, k(2975)], operation="new")
    C.append(step("solid.chamfer", name=nm("gimbal block chamfer"), body=nm("gimbal block"), distance=k(60),
                  edges=P([[0, 180, 2900], [0, -180, 2900], [180, 0, 2900], [-180, 0, 2900]])))

    # Side turbopump stack
    S = -560
    cyl("side pump lower", 145, 1640, 600, x=S)
    cyl("side flange 1", 172, 1950, 40, x=S)
    cyl("side flange 2", 172, 2010, 40, x=S)
    torus("side pump ring", 160, 55, 2290, x=S)
    cone("side crown", 150, 210, 2335, 175, x=S)
    ribs("side crown ribs", "side crown", S, 150, 222, 2340, 165, 20)
    cyl("side cap", 215, 2505, 35, x=S)
    cyl("side turret", 120, 2535, 95, x=S)
    cyl("side turret cap", 100, 2625, 35, x=S)

    # Ducts and lines
    pipe("oval manifold", {"origin": [0, 0, 2130], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]},
         [[S - 210, -210], [310, -210], [310, 210], [S - 210, 210]], 190, 100, closed=True)
    pipe("side elbow", xz, [[S, 1760], [S, 1410], [-300, 1410]], 150, 170)
    add("solid.cylinder", "cross-over duct", body_name=nm("cross-over duct"), radius=k(70), height=k(330),
        base=[k(S + 110), k(-60), k(2290)], axis=[1, 0, 0], operation="new")
    for i, (y, dz) in enumerate([(-215, 0), (-280, -70)], 1):
        pipe(f"front tube {i}", {"origin": [0, y, 0], "x_dir": [1, 0, 0], "y_dir": [0, 0, 1]},
             [[S + 90, 2180 + dz], [-260, 2100 + dz], [-60, 1890 + dz]], 140, 70)
    start, end = [S, 0, 2420], [230, 250, 1720]
    d = [e - a for a, e in zip(start, end)]
    length = math.sqrt(sum(v * v for v in d))
    h = math.hypot(d[0], d[1])
    pipe("back duct", {"origin": start, "x_dir": [round(v / length, 6) for v in d],
                       "y_dir": [round(-d[1] / h, 6), round(d[0] / h, 6), 0]},
         [[0, 0], [300, 230], [780, 230], [round(length, 3), 0]], 250, 140)
    pipe("side line", xz, [[312, 1335], [312, 2480], [150, 2600]], 90, 50)
    cyl("side line sleeve", 40, 2020, 90, x=312)

    return C, bodies


def combined_raptor_steps(step, s: float = 1.0, prefix: str = "Raptor", body: str | None = None):
    """Steps that build one engine and join it into a single body named `body`."""
    steps, bodies = raptor_steps(step, s, prefix)
    target = f"{prefix} chamber"
    steps.append(step("solid.combine", name=f"{prefix} join", target=target,
                      tools=[b for b in bodies if b != target], operation="join", touching="one_body"))
    steps.append(step("body.rename", body=target, name=body or prefix))
    return steps
