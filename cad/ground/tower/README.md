# Launch tower (Starbase Pad 2 style)

<img src="pad2-tower.png" alt="Tower with the V3 stack on the launch mount" width="260" align="right">

A first prototype of the launch and catch tower ("Mechazilla") with its launch mount, modelled outer shape only. It sits in the project's world frame next to the V3 stack:

- **z = 0** is the launch mount deck, where the booster stands. The ground is at z = −`launch_mount_height`.
- The tower stands on the **+X** ("tower") side, `tower_offset` from the vehicle axis.

| File | What |
|---|---|
| `pad2-with-stack.sc` | SolidCraft scene: V3 stack + tower, mount and pad (21 bodies), saved with the arms closed |
| `pad2-with-stack.json` | Script that rebuilds the whole scene (162 steps) |
| `tower.json` | The tower steps only; run them after `cad/stack/starship-v3.json`, whose parameters they use |
| `build_pad2_tower.py` | Generates both scripts from `reference/dimensions.toml` |
| `pad2-tower.png`, `pad2-chopsticks.png`, `pad2-chopsticks-open.png`, `pad2-chopstick-tracks.png` | Renders |
| `pad2-chopsticks.gif` | The arms opening and closing (motion study *Chopsticks open and close*) |

## What it contains

<img src="pad2-chopsticks.png" alt="Chopsticks holding the booster under its grid fins" width="360" align="right">

- **Tower:**
  - a 12 m square truss: 4 corner columns, and 10 sections of girts and X-bracing
  - a top platform and a lightning rod, 146 m above the ground
- **Chopsticks:**
  - a carriage ring around the tower
  - two lattice-truss arms, shown closed in the catch position.
  - **A track along the top of each arm**, centred on its width (`chopstick_track_width` 800 mm × `chopstick_track_height` 500 mm, both PROVISIONAL). The track tops sit exactly under the booster's ±Y grid fins, which rest on them. Each track is part of its arm's body, so it swings with the arm.
  - The arm height is tied to `booster_length − grid_fin_drop − grid_fin_thickness / 2 − chopstick_track_height`, so the arms follow the booster when it changes.

<img src="pad2-chopstick-tracks.png" alt="Grid fins resting on the tracks along the top of the arms" width="360" align="right">
  - **The arms open and close.** Each arm is a component on a vertical revolute joint (*Chopstick hinge +Y* / *−Y*) at its outer corner on the carriage face. The −Y hinge follows the +Y hinge through a motion link, so one value drives both: 0° is the catch position, and positive angles swing the arms away from the booster up to `chopstick_open_angle` (60°, PROVISIONAL). The tower and carriage are the grounded component *Tower structure*.
  - To move them: drive *Chopstick hinge +Y* (`joint.drive`), or play the motion study *Chopsticks open and close* (0° → 60° → 0° over 20 steps).

<img src="pad2-chopsticks-open.png" alt="Chopsticks swung open, seen from above" width="360" align="right">
- **Ship quick-disconnect arm** reaching from the tower to the ship's aft section.
- **Launch mount:** a square deck with a central opening, on four legs, as on Pad 2.
- **Pad slab with a flame trench** that leads the exhaust away from the tower (−X).

## Checks (passing)

- **Volumes:** the QD arm, launch mount and pad match their hand calculations exactly.
- **No collisions:** 0 interferences between the tower, chopsticks, QD arm, mount or pad and any part of the rocket.
- **Contacts and gaps:**
  - The booster stands on the mount deck (gap 0).
  - The grid fins rest on the arm tracks (gap 0); each track's top face is 22 500 × 800 mm at the fins' underside.
  - The arms clear the booster hull by 750 mm.
  - The QD arm meets the ship hull.
  - The tower clears the mount by 3 m and the hull by 11.8 m.
- **Parameter change:** with `booster_length` set to 71 000 mm, the arms drop 1.3 m with the fins, which still rest on them, and nothing collides.
- **Arm motion:**
  - Each arm has 1 degree of freedom; no joint conflicts.
  - Joining the arms does not move them: at 0° each arm's box, track included, is x −8 000…14 500, |y| 5 250…7 750, z 58 850…62 850, as modelled.
  - At 60° the arm tips reach x 1 084.9, |y| 27 235.6, matching the hand calculation (a 22.5 m arm turned 60° about its hinge at (14 500, ±7 750)). The −Y arm mirrors the +Y arm exactly.
  - Driving past 60° is held at the limit.
  - **No collisions over the whole motion:** both arms against every other body (36 pairs) at 41 samples from 0° to 60° and back.
  - The arms end at the carriage face (gap 0), so they never cut into it as they turn.
  - With `booster_length` at 71 000 mm the arms still open to the same positions, 1.3 m lower, with no collisions.

## Sources and what is still estimated

- **Sourced:** the tower height is 146 m (479 ft), from the FAA determination and Guinness World Records, via [Wikipedia: SpaceX Starbase](https://en.wikipedia.org/wiki/SpaceX_Starbase).
- **Layout (qualitative):** steel truss sections, a lightning rod, two arms on a carriage driven by a winch, tracks on the arms, and a QD arm. From [Wikipedia: SpaceX Starship](https://en.wikipedia.org/wiki/SpaceX_Starship), Launch sites.
- **Pad 2 specifics:** a square launch mount with a water-cooled deck, a flame trench, and shorter arms than Pad 1. From [spaceexplored.com, Pad A vs Pad B](https://spaceexplored.com/2025/07/28/the-key-differences-between-starships-pad-a-and-b/).
- **Proportions:** tower width and section count were judged from [Wikimedia Commons photos](https://commons.wikimedia.org/w/index.php?search=Starbase+orbital+launch+tower&title=Special:MediaSearch&type=image).
- **Estimated:** tower width, offset, section count, rod height, mount size and height, the arm and carriage sizes, and the hinge position and opening angle of the arms are all marked **PROVISIONAL**. Measuring them from aerial and side photos is a good first contribution.
- **Arm lattice:** the lattice windows are a grid fixed in the world, not on the arm, so they change when the arm moves up or down (adding the tracks lowered the arms 500 mm and gave larger windows). Making the lattice follow the arm is a known simplification, like the other sketches with fixed numbers.
- **Hinge points:** joint origins take plain numbers, so `build_pad2_tower.py` works them out from the reference values. They follow a change to `booster_length` (the hinges are vertical), but after changing `tower.offset`, `tower.width` or `vehicle.diameter`, regenerate the scripts.

## Not modelled yet

- the carriage moving up and down the tower (a slider joint)
- the carts that ride on the arm tracks
- the booster quick-disconnect and hold-down clamps
- the deluge plate
- the tank farm
- the Pad 2 "W" flame diverter shape
- the pulley housing on top
