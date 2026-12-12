#!/usr/bin/env python3
"""Generate cad/engines/raptor.json: one Raptor engine, outer shape only, 1:1.

The engine stands on its nozzle exit (z = 0), axis +Z, side turbopump on -X.
Its size comes from reference/dimensions.toml (raptor.exit_diameter); the
shape itself is in raptor.py.
"""
from __future__ import annotations

import json
import pathlib
import tomllib

from raptor import BASE_EXIT_DIAMETER, combined_raptor_steps

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ref = tomllib.loads((ROOT / "reference" / "dimensions.toml").read_text())


def step(command: str, **params) -> dict:
    return {"command": command, "params": params}


s = ref["raptor"]["exit_diameter"]["value"] / BASE_EXIT_DIAMETER
steps = combined_raptor_steps(step, s, prefix="Raptor", body="Raptor")
steps.append(step("appearance.assign", bodies=["Raptor"], color="#3d4045"))
(HERE / "raptor.json").write_text(json.dumps({"commands": steps}, indent=1) + "\n", newline="\n")
print(f"raptor: {len(steps)} steps, scale {s:.4f}")
