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
- Some furniture models: Amazon Berkeley Objects (ABO) dataset, © Amazon.com, licensed CC BY-NC 4.0 (non-commercial) (https://amazon-berkeley-objects.s3.amazonaws.com/index.html). Models were resized/compressed. To be replaced before any commercial use.
- Sketchfab models (resized/compressed):
  - "Modern Sofa" by 3dimentionalben, CC BY 4.0, https://sketchfab.com/3d-models/ac92f6e97eaa43c4ad6cb8f7c65ac43f
  - "Scandinavian Corner Sofa" by Stuffin3D.com, CC0, https://sketchfab.com/3d-models/e106818c22574e16aebbd7d2ce4d2599
  - "366 Armchair" by hectopod, CC BY 4.0, https://sketchfab.com/3d-models/97e53f749df14e8c9de7a22bf99be753
  - "Noguchi Coffee Table" by Deborah Kumagai, CC BY 4.0, https://sketchfab.com/3d-models/8f8a3dbd45534152b5771c36cc4742d9
  - "Round side coffee table marble top" by 3DTechDesign, CC BY 4.0, https://sketchfab.com/3d-models/49e5ede6a16d4dd39386d6aa705fdbeb
- Other models and textures: Poly Haven (CC0).
- Extra floor, wall-tile and plaster textures: ambientCG (CC0, https://ambientcg.com).
- Real-site surroundings: satellite imagery © Esri, Maxar, Earthstar Geographics (World Imagery).

### User-supplied textures (assets/tex/user)
Walnut crust, wood 04, wood 08, Venetian plaster, fabric 181, gold velvet, natural canvas and leather 23 maps were supplied by Sweilam Engineering, used with the permission of the account that posted them.

### User-supplied models (assets/models/u)
Extracted, reduced and re-textured from files supplied by Sweilam Engineering (used with the posters' permission):
- Curved sofas, oval oak / stone coffee tables, branch side table, oak column floor lamp: "modern living room" scene (Unreal export)
- Cognac corner sofa: sofa_8.blend
- Two-seater sofa and kitchen appliances/accessories: kitchen scene (Fab model, materials re-assigned)
- Blush tufted bed and bedside cube: bedroom_2.blend
- Leafy tree and ornamental grass plants: "Modern Bathroom" by dylanheyes (Sketchfab), CC BY 4.0
