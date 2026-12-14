# Full stack

## Starship V3 prototype (current)

<img src="starship-v3.png" alt="Starship V3 stack render" width="240" align="right">

The first detailed prototype of the whole stack. It is outer shape only, built from `reference/dimensions.toml`, with V3 / Block 3 as the baseline. Every subsystem model is positioned against it.

| File | What |
|---|---|
| `starship-v3.sc` | SolidCraft source with parameters |
| `starship-v3.json` | Command script that rebuilds it from scratch (141 steps) |
| `starship-v3/*.json` | The same script split into build stages |
| `build_starship_v3.py` | Generates the scripts from the reference file. Run it after changing a reference value |
| `starship-v3/booster-engine-placements.json` | Where each of the 33 booster Raptors sits (written by the generator, used by `scripts/instance_glb_engines.py`) |
| `starship-v3.png`, `starship-v3-upper.png`, `booster-raptors.png`, `booster-raptors-bottom.png` | Renders |

What it contains (47 bodies):

- **Booster:**
  - 9 m hull with a recessed aft skirt and **33 Raptor engines** hanging below it (`cad/engines/raptor.py`, scaled to a 1180 mm exit): 3 centre, 10 middle ring, 20 outer ring
  - integrated **hot-stage ring** with 20 vents
  - **3 lattice grid fins** at 90°/180°/270°, with the open side towards the tower (+X)
- **Ship:**
  - hull with an aft skirt holding **3 sea-level + 3 vacuum bells**
  - blunted ogive **nosecone**
  - **2 aft flaps**, 180° apart
  - **2 forward flaps**, 140° apart and shifted leeward
  - black **heat shield** on the windward (−X) side

### Parameters

| Parameter | Value | Status |
|---|---|---|
| `vehicle_diameter` | 9000 mm | sourced |
| `booster_length` | 72300 mm | sourced (Block 3) |
| `ship_length` | 52100 mm | sourced (Block 2; matches the stack-height cross-check) |
| `ship_nosecone_length` | 18000 mm | **provisional** |
| `hot_stage_height` | 2000 mm | **provisional** |
| `grid_fin_span`, `grid_fin_width`, `grid_fin_thickness`, `grid_fin_drop` | 3600, 4800, 900, 9000 mm | **provisional** |
| `engine_bay_depth`, flap thicknesses, `heat_shield_thickness` | 1800, 500/400, 60 mm | **provisional** (model-only) |

### Checks (passing)

- **Height:** 14 closed bodies, overall height **124 400 mm** = `stack.height`. V3 is reported at about 408 ft (124.4 m).
- **Volumes:**
  - The booster base volume equals the hand calculation exactly (hull − engine bay + plate + 33 bell frustums).
  - The hot-stage ring, flap and heat shield volumes match their analytic values.
  - Each grid fin keeps 56 % of its solid block after the lattice cut.
- **Parameter change:** with `booster_length` changed from 72300 to 71000 mm, the ship, flaps, nose and grid fins move down 1300 mm and the tip lands at 123 100 mm.
- **Rebuild:** `starship-v3.json` rebuilds the identical model in an empty design: 14 bodies, same volume to 1 × 10⁻⁶.

### Known simplifications (good first contributions)

- **Estimated shapes:** the flap outlines, nose profile, grid fin size and bell sizes are estimates from photos. The bells are about 1.15 m on the booster and 1.3 m / 2.3 m on the ship. Measure them and update the reference file.
- **Sketches that don't follow their size parameters:** the flap outlines, the nose profile points and the grid fin lattice field are fixed numbers in their sketches. They follow the stack height but not their own size parameters yet.
- **Not modelled yet:**
  - booster chines and raceways
  - chopstick catch points
  - tiles on the nosecone
  - the ship's docking ports
  - the forward-flap hinge fairings

## Stack envelope (superseded)

`stack-envelope.*` is the first plain-cylinder envelope, at V2 lengths (71 m booster). It is kept for reference; use the V3 prototype above.
