# Engines — outer shape only

Engine bells and the visible engine layout at the base of the booster and ship. **Outer appearance only** — no internals (see SAFETY.md).

## Raptor

- `raptor.py` builds one Raptor (bell, chamber, both turbopump stacks, manifolds, ducts, gimbal block) at any scale. Proportions are estimated from photos; overall size from `raptor.exit_diameter` and `raptor.length` in `reference/dimensions.toml`.
- `build_raptor.py` writes `raptor.json`, one engine at 1:1 (exit 1300 mm, 3050 mm tall), joined into a single body.
- The booster's 33 engines (`cad/stack/build_starship_v3.py`) use the same engine scaled to `booster.engine_exit_diameter`, hanging below the aft skirt in rings of 3, 10 and 20. Each turbopump stack faces the centre (the 3 centre engines face out) so neighbours never touch.
- `raptor.sc` is the saved design and `raptor-front.png` / `raptor-back.png` its renders.

<img src="raptor-front.png" alt="Raptor engine render, front" width="220"> <img src="raptor-back.png" alt="Raptor engine render, back" width="220">
