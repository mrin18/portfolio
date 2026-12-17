# A40 Automatic · Revision I · Web models

## Use on your website

For the complete interactive watch, put index.html, viewer.min.js, Three-LICENSE.txt and A40_Assembly.glb together in a public folder named a40. No external CDN, plugins or build step are required. The rest of this archive is optional for that viewer. Only the full assembly is requested by the viewer. Your hosting service should serve .glb as model/gltf-binary.

Embed the page in your portfolio with this HTML, adapting the path to your host.

```html
<iframe src="/a40/index.html" title="A40 automatic watch in 3D"
  loading="lazy" style="border:0;width:100%;height:clamp(420px,70vh,820px)">
</iframe>
```

To preview locally, serve this directory over HTTP. For example, on Windows open a terminal in the extracted folder, run `py -m http.server 8000 --bind 127.0.0.1` and open http://127.0.0.1:8000/. Opening index.html by double-click can prevent the model from loading. The viewer requires WebGL 2. Drag to orbit and pinch or scroll to zoom. The four buttons reset the camera and visibility.

The bundled viewer uses Three.js 0.187.0. The optional viewer-source.js file is provided for editing. Rebuild with Three.js and esbuild installed using `npx esbuild viewer-source.js --bundle --minify --outfile=viewer.min.js`.

## Choose a GLB

- A40_Assembly.glb contains the whole watch, with 153 positioned component nodes, 115 shared mesh definitions, ten groups and 333,518 triangles counting instances. Use this file for front and rear close-ups.
- A40_Movement.glb omits the Case and Display groups. It retains the setting stem.
- A40_Dial_View.glb is a lightweight front-only presentation with hands, dial and selected case components. It omits the internal mechanism and rear assembly. Limit rotation when using this version.
- Parts contains one GLB per distinct CAD master. Subassemblies contains the ten groups in the watch coordinate system. Load them together at the origin for a modular presentation.
- Placements.csv maps all 153 instances to the individual files. Its translations are in millimetres. Divide by 1,000 for glTF. Every instance has identity rotation. The small seconds hand was recentered on its shaft and its placement compensated. All three hands pivot about local Z. Their initial angles are baked into the mesh at 10:08:36.
- Parts.csv records quantities and conversion measurements. All GLBs are self-contained glTF 2.0 meshes with vertex normals, metallic-roughness materials and embedded colours. No geometry decoder is required. The crystal uses alpha blending. Add environment lighting to show the metals well.

## Coordinates and checks

The watch uses metres. Case diameter is 0.040 m. +Y points toward twelve o'clock and +Z toward the dial viewer. The example scales the scene by 1,000 for its camera. If you use another viewer, fit its camera to the model bounds.

All 128 GLBs passed Khronos glTF Validator with zero errors and warnings. The largest difference between corresponding axis-aligned bounding-box limits of the assembly mesh and CAD was below 0.0008 mm. This checks overall dimensions only. The full assembly was tested in Chromium with the included viewer.

These are static visualization meshes of a CAD concept. No mechanical mates, working escapement, simulated timekeeping, or embedded motion tracks are included. Use the STEP source for engineering changes.
