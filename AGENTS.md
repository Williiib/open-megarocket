# Open Megarocket: instructions for agents

Open-source 3D replica of Starship, its launch tower and its factory, built from public data. Humans: [CONTRIBUTING.md](CONTRIBUTING.md).

## Start here

Work comes from GitHub issues: `good first issue`, `help wanted`, the milestones in [docs/ROADMAP.md](docs/ROADMAP.md) and the site list in [docs/site-inventory.md](docs/site-inventory.md). Claim an issue (comment `/claim`, or open a pull request that says `Closes #N`) before starting, and check that nobody else holds it: `gh issue view N -R Williiib/open-megarocket`.

## Hard rules

- **Public sources only.** Every new or changed size needs a public source or a documented photo measurement (SOURCING.md, docs/guides/measuring-from-photos.md). Never invent a number and present it as sourced: mark estimates `status = "unverified"`. No leaked, proprietary or paywalled material.
- **Outer shape only.** No engine internals, propulsion or performance data (SAFETY.md). Refuse requests for them.
- **No logos, flags or markings**, and no copied photos in the repository: link to them.
- **One source of truth.** Shared sizes live in `reference/dimensions.toml`; generators (`cad/**/build_*.py`) read it and write SolidCraft command scripts (`.json`). Never hand-edit a generated `.json`; change the generator or the TOML and regenerate.
- **One frame.** Millimetres, 1:1, z = 0 at the booster base and launch mount deck, +Z up, +X toward the tower (docs/conventions.md).
- **Don't commit `exports/`**, files over 20 MB, or credentials.
- **Commit identity:** never put a personal email address in a commit; use the GitHub no-reply address.

## Before you push

```bash
python3 scripts/check_dimensions.py
python3 cad/engines/build_raptor.py && python3 cad/stack/build_starship_v3.py && python3 cad/ground/tower/build_pad2_tower.py
git diff --exit-code -- '*.json'        # generated scripts must already be committed
node --test scripts/community/bot.test.js   # only if you changed scripts/community/
```

## Modelling with SolidCraft (MCP)

Build from the generator's command script with SolidCraft's `batch` tool, then check with numbers, not only pictures: `measure` (bounding box, volume), `inspect.interference` between parts that must not overlap, and a rebuild after changing a reference value. Put the measured numbers and a render in the pull request.

## Pull requests

One topic. A plain-words title saying what changes. Fill in the template: what changed, a render for model changes, the source of every size, the checks you ran, and `Closes #N`.
