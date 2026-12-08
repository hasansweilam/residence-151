# Residence 151 — 3D residential showcase

Interactive 3D presentation by **Sweilam Engineering**: pick a floor and an apartment, walk through finished rooms, switch between three design packages and finish palettes, play the construction sequence, and review a preliminary bill of quantities.

Live page: https://hasansweilam.github.io/residence-151/

Built as a single `index.html` with three.js r147 (loaded from jsDelivr). All project data — floors, room outlines, doors, windows, furniture — sits in the `PROJECT` object at the top of the script, so the page works as a template for other buildings.

Finishes, furniture and the structural grid are illustrative. Quantities are preliminary estimates generated from the model and must be checked against the final drawings.

Textures, sky HDRIs and some furniture/plant models are from Poly Haven (CC0).
Photo render uses three-gpu-pathtracer 0.0.16 and three-mesh-bvh 0.5.24 (MIT), bundled in lib/.


---
© 2026 Sweilam Engineering. All rights reserved. Proprietary: no copying, derivative works or AI/ML training or scraping without written permission. See [LICENSE](LICENSE).

## Third-party assets
- Some furniture models: Amazon Berkeley Objects (ABO) dataset, © Amazon.com, licensed CC BY 4.0 (https://amazon-berkeley-objects.s3.amazonaws.com/index.html). Models were resized/compressed.
- Other models and textures: Poly Haven (CC0).
- Extra floor, wall-tile and plaster textures: ambientCG (CC0, https://ambientcg.com).
- Real-site surroundings: satellite imagery © Esri, Maxar, Earthstar Geographics (World Imagery).
