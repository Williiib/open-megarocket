# Open Megarocket

*Open Megarocket, also written Open Mega Rocket.*

**A community-built, open-source CAD replica of SpaceX's Starship and Super Heavy, with its launch tower. Made for scale models, display pieces and hobby builds.**

**Website and live 3D viewer:** https://williiib.github.io/open-megarocket/

> Open Megarocket is an independent fan project. It is **not affiliated with, endorsed by, or connected to SpaceX**. "Starship", "Super Heavy", "Raptor" and "Mechazilla" are trademarks or names of Space Exploration Technologies Corp. They are used here only to describe what this replica represents. No SpaceX logos, markings or proprietary data are used.

<img src="cad/ground/tower/pad2-tower.png" alt="V3 stack on the launch mount next to the tower" width="300" align="right">

## Built from public information only

Everything here was built from **public sources**:

- published figures: SpaceX's own public statements, FAA filings, and press and encyclopedia articles
- **measurements taken from publicly available photos**, scaled against known sizes such as the 9 m hull diameter

The photos themselves are **linked, never copied** into the repository. Every number lives in [`reference/dimensions.toml`](reference/dimensions.toml), together with:

- **where it came from**
- **its status:**
  - `sourced`: a public source states it
  - `derived`: computed from other values
  - `unverified`: an estimate that still needs checking

No leaked, confidential or proprietary material is accepted. See [SOURCING.md](SOURCING.md).

The first prototype models (V3 stack and Pad 2 tower) were drafted with AI assistance (Claude) and checked numerically: dimensions, volumes, clearances and rebuilds. Treat every `unverified` value as a best guess that is waiting for your measurement.

## What exists today

| Model | Folder | Status |
|---|---|---|
| **Starship V3 full stack**: booster with 33 engine bells, vented hot-stage ring and 3 grid fins; ship with 6 bells, nosecone, 4 flaps and heat shield | [`cad/stack`](cad/stack) | ✅ prototype v0.1 |
| **Launch tower, Pad 2 style**: truss tower, chopsticks, ship QD arm, launch mount, pad and flame trench | [`cad/ground/tower`](cad/ground/tower) | ✅ prototype v0.1 |
| Detailed booster parts (chines, raceways, catch points…) | [`cad/booster`](cad/booster) | 🟡 looking for contributors |
| Detailed ship parts (tiles, docking ports, flap hinges…) | [`cad/ship`](cad/ship) | 🟡 looking for contributors |
| Engine outer shapes | [`cad/engines`](cad/engines) | 🟡 looking for contributors |
| Printable scale kits (1:200 first) | [`scales`](scales) | 🟡 planned |

**Status:** 8 of 22 reference values are sourced, 1 is derived, and 13 still need measuring. See the [roadmap](docs/ROADMAP.md) for the milestones.

## How the project is built (and how you can add to it)

```
reference/dimensions.toml  ──▶  build_*.py generators  ──▶  *.json command scripts  ──▶  SolidCraft models (.sc)
  numbers + sources              shapes from numbers          rebuild from scratch          STEP / STL exports
```

1. **Measure:** improve a number in `reference/dimensions.toml`. No CAD needed. This is the most valuable thing you can do right now: see the [photo measuring guide](docs/guides/measuring-from-photos.md).
2. **Model:** change the shapes in a `build_*.py` generator, or add a new part model in the right `cad/` folder.
3. **Check:** CI checks every pull request. It confirms that the reference file is valid and that the committed model scripts still match the numbers.
4. **Release:** maintainers tag snapshots, and each release carries STEP files for download.

Because every size flows from one file, a corrected measurement updates the stack, the tower and every future scale kit at once.

## Get involved

**Anyone can contribute, and no permission is needed.** Pick an issue, comment `/claim`, and send a pull request. Most tasks need no CAD.

- 📏 **Measure a dimension** from public photos: [good first issues](https://github.com/Williiib/open-megarocket/labels/good%20first%20issue)
- 🧩 **Model a part** of the rocket or tower: [help wanted](https://github.com/Williiib/open-megarocket/labels/help%20wanted)
- 🏭 **Model the factory:** Starfactory, Mega Bays, Gigabay, Massey's ([Milestone 4](https://github.com/Williiib/open-megarocket/milestone/5))
- ✏️ **Fix something small** with the pencil button on any file, right in your browser
- 🖨️ **Print a model** and share it with a *Print report* issue
- 💬 **Talk** in [Discussions](https://github.com/Williiib/open-megarocket/discussions)

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/Williiib/open-megarocket) [![CodeRabbit reviews](https://img.shields.io/coderabbit/prs/github/Williiib/open-megarocket?labelColor=171717&color=FF570A&label=CodeRabbit+reviews)](https://coderabbit.ai)

Every pull request gets a friendly first review from CodeRabbit, an AI reviewer that checks the project rules. A maintainer makes the final call.

Read [CONTRIBUTING.md](CONTRIBUTING.md) for the whole guide, and [GOVERNANCE.md](GOVERNANCE.md) for how regular contributors become maintainers.

### Contributors

[![Contributors](https://contrib.rocks/image?repo=Williiib/open-megarocket)](https://github.com/Williiib/open-megarocket/graphs/contributors)

## Ground rules (short version)

1. **Public sources only.** Every value cites its source. See [SOURCING.md](SOURCING.md).
2. **Outer shape, not rocket engineering.** We model what the vehicles look like, with no propulsion internals or performance data. See [SAFETY.md](SAFETY.md).
3. **One master, one frame.** 1:1 scale, millimetres, one shared coordinate system. See [docs/conventions.md](docs/conventions.md).
4. **Be kind.** See the [Code of Conduct](CODE_OF_CONDUCT.md).

## Repository layout

```
reference/   dimensions.toml: the single source of truth, every value with a source
cad/         parametric source models and their generators, one folder per subsystem
variants/    differences between vehicle versions (V1, V2, V3…)
scales/      print-ready kits generated from the 1:1 master
exports/     STEP / STL / 3MF generated for releases, never edited by hand
docs/        conventions, roadmap, guides, decision records
scripts/     checks and tooling used locally and in CI
```

## Tools

The models are built in [SolidCraft](https://github.com/tangency-labs/solidcraft): parametric CAD that can be driven by command scripts. Every model can be rebuilt from its `.json` script, and the `.step` files in each release open in any CAD program (FreeCAD, Fusion, Onshape, SolidWorks…).

## Licences

| What | Licence |
|---|---|
| CAD and hardware files (`cad/`, `variants/`, `scales/`, `exports/`) | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Documentation, renders, reference data | [CC-BY-SA-4.0](LICENSES/CC-BY-SA-4.0.txt) |
| Scripts and tooling (`scripts/`, `.github/`, `build_*.py`) | [MIT](LICENSES/MIT.txt) |

The root [LICENSE](LICENSE) file holds the CERN-OHL-S-2.0 text, the licence of the models themselves, so GitHub can show it; the table above says which licence covers which files.

By contributing, you agree that your contribution is released under these licences.
