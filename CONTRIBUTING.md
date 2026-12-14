# Contributing to Open Megarocket

Open Megarocket is a community project to build a complete 3D model of Starship, its launch tower and the factory that builds it, from public data only. **Anyone can contribute, and you don't need permission to start.** You don't need to know rocket science, and most tasks need no CAD.

Agents: start from [AGENTS.md](AGENTS.md). This page is the full human guide.

## Pick a way in

| Time you have | What you can do | Tools you need |
|---|---|---|
| 5 minutes | Fix a typo or a broken link with the ✏️ button on any file on GitHub | A browser |
| 30 minutes | Measure one dimension from public photos ([good first issues](https://github.com/Williiib/open-megarocket/labels/good%20first%20issue)) | A browser and an image viewer |
| An evening | Model a part: a grid fin, a flap hinge, a transport stand | SolidCraft or any CAD tool that exports STEP |
| A weekend | Model a building at Starbase: Starfactory, Mega Bay, Massey's ([Milestone 4](https://github.com/Williiib/open-megarocket/milestone/5)) | CAD |
| Ongoing | Review pull requests, answer questions, look after a subsystem | Become a maintainer ([GOVERNANCE.md](GOVERNANCE.md)) |

Every open task is a [GitHub issue](https://github.com/Williiib/open-megarocket/issues), grouped into [milestones](https://github.com/Williiib/open-megarocket/milestones). Each issue says what to do, what's known, where to look and when it counts as done.

## The rules that aren't negotiable

1. **Public sources only.** Every size comes from a public source or is measured from a public photo, and the source is recorded. No leaked or proprietary material, ever. See [SOURCING.md](SOURCING.md).
2. **Outer shape only.** No engine internals, propulsion details or performance data. See [SAFETY.md](SAFETY.md).
3. **No logos or markings** of SpaceX or anyone else, and link to photos rather than copying them into the repository.
4. **Sizes live in one place.** A size shared between parts goes in `reference/dimensions.toml` and the models read it from there. Never type it into a model by hand.
5. **One frame for everything.** Millimetres, 1:1 scale, z = 0 at the launch mount deck, +X toward the tower. See [docs/conventions.md](docs/conventions.md).

## Claim an issue first

So two people don't model the same thing:

1. Find an open issue with no assignee. Tracking issues (label `tracking`) can't be claimed; pick one of the issues in their checklist instead.
2. Comment **`/claim`** on it. The bot assigns you, adds `in progress`, and tells you when the claim runs out.
3. Open a pull request within **7 days**, even a draft (the bot picks up pull requests from forks within 15 minutes). A pull request that says `Closes #N` keeps the claim for as long as it is open. No pull request after 7 days, and the bot frees the issue for someone else; comment `/claim` again to keep it.
4. Changed your mind? Comment **`/unclaim`**. No hard feelings.

Opening a pull request that says `Closes #N` or ends its title with `(#N)` also claims issue N.

## Edit in your browser (no install)

Good for documentation, reference values and sources:

1. Open the file on GitHub, for example [reference/dimensions.toml](reference/dimensions.toml).
2. Click the ✏️ pencil. GitHub makes your own copy (a fork) automatically.
3. Make the change, then **Propose changes** and **Create pull request**.

Need to run the scripts too? Open the repository in a free GitHub Codespace (**Code → Codespaces → Create codespace on main**). It starts with Python, Node and the GitHub CLI set up.

## Work on your own computer

```bash
git clone https://github.com/<you>/open-megarocket && cd open-megarocket   # your fork
git switch -c part/booster-grid-fin                                         # one branch per topic
```

Branch names: `part/…` for a model, `dim/…` for a dimension, `site/…` for a factory or test site, `docs/…` for documentation.

**Where things go:**

| What | Where |
|---|---|
| A size used by more than one part | `reference/dimensions.toml`, with its source and status |
| A rocket part | `cad/<booster/ship/engines/stack>/` |
| Tower, mount, pad | `cad/ground/` |
| Factories, test sites, transport | `cad/site/<building>/` |
| The website | `site/` |
| Exports (STEP, STL) | Nowhere: CI and releases make them. Don't commit `exports/`. |

Commit the **editable source**: a generator script or a SolidCraft command script (`.json`) that rebuilds the model, and the `.sc` file. Any CAD tool is welcome; if yours can't write `.sc`, commit its native file and a STEP export in the part's folder, and say so in the pull request.

**Before you push, run the checks** (the same ones CI runs):

```bash
python3 scripts/check_dimensions.py                 # the reference file is valid
python3 cad/engines/build_raptor.py
python3 cad/stack/build_starship_v3.py              # regenerate the model scripts…
python3 cad/ground/tower/build_pad2_tower.py
git status                                          # …and commit any .json that changed
```

New to measuring? Follow [docs/guides/measuring-from-photos.md](docs/guides/measuring-from-photos.md).

## Send a pull request

1. Keep it to **one topic**: one part, one building or one set of related dimensions.
2. Write the title for someone who hasn't read the issue: what changes, in plain words. `Booster: add the V3 grid fins at their measured size`, not `fins update`.
3. Fill in the template: what changed, a **render or screenshot** for any model change, the **public source** for every new or changed size, and `Closes #N`.
4. The checks run automatically. A maintainer may need to approve them once for your first pull request. If one fails, its log says what to fix.
5. **CodeRabbit**, an AI reviewer, comments within a few minutes: a summary and suggestions checked against the project rules. Its comments are advice; reply to it like a person (`@coderabbitai` answers questions), and resolve what you've handled.
6. A maintainer of that area reviews it (see [.github/CODEOWNERS](.github/CODEOWNERS)). Expect questions about sources; that's normal, not a rejection.
7. Once it's approved and green, a maintainer merges it, and you appear in the contributors list.

The bot labels each pull request by the area it changes, which also sorts it into the release notes.

## Model checklist

- [ ] 1:1 scale, millimetres, shared coordinate frame
- [ ] Shared sizes read from `reference/dimensions.toml`
- [ ] Closed solids, with named bodies and features (`Grid fin`, not `Body3`)
- [ ] Outer shape only; no logos or markings
- [ ] Rebuilds from its script after a reference value changes

## Using an AI agent

Agents are welcome; this project's first models were built with Claude driving SolidCraft. The rules above apply to agents the same way. Point your agent at [AGENTS.md](AGENTS.md), check its sources yourself, and put the evidence (renders, measured numbers) in the pull request.

## Labels

| Label | Means |
|---|---|
| `good first issue` | A small, well-described task for a first contribution |
| `help wanted` | Open for anyone |
| `in progress` | Someone has claimed it (`/claim`) |
| `dimension`, `new part`, `proposal` | The kind of work |
| `subsystem: …`, `website`, `area: tooling` | The part of the project (added to pull requests automatically) |
| `tracking` | A milestone's checklist; not claimable |

## Licence of your contribution

By sending a pull request you agree that your contribution is licensed under the project's licences: CERN-OHL-S-2.0 for CAD, CC-BY-SA-4.0 for docs and reference data, MIT for scripts. See the [README](README.md#licences).
