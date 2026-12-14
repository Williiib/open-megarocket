# Website

The project website, served by GitHub Pages at https://williiib.github.io/open-megarocket/.
Plain HTML, CSS and one ES module: no build step. The 3D viewer uses three.js from a CDN.

- `models/open-megarocket.glb`: the Pad 2 + V3 stack scene, exported from SolidCraft
  (`file.export`, format `glb`, chord 40 mm). Re-export it when the CAD models change.
  The booster's 33 Raptors then share one mesh: export the engine alone as well
  (`bodies: ["Booster Raptor"]`, chord 2 mm) and run
  `python3 scripts/instance_glb_engines.py scene.glb site/models/open-megarocket.glb engine.glb`
  (about 7 MB down to 3 MB).
- Preview locally: `python3 -m http.server 8765 --directory site`, then open http://localhost:8765.
- Pushing changes under `site/` to `main` redeploys it (`.github/workflows/pages.yml`).
