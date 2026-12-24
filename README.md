# office-furniture-3d

Twelve lightweight, real-size pieces of office furniture for floor plans on the web: desks, meeting tables, chairs, a glass door you can open, and more.

![The twelve pieces in the three.js example](preview.jpg)

Most free furniture models are made for renders: tens of thousands of triangles, textures, arbitrary scale. A floor plan needs the opposite, because it draws the same chair three hundred times on a phone. These pieces are built for that:

- **Light.** 212 to 2,720 triangles each, no textures. All twelve GLB files together weigh 471 KB.
- **Real size.** In metres, standing on the floor, centred, facing +Z. Put a desk at `x = 3` and it is a 1.40 m desk at 3 m.
- **Recolourable.** One mesh per material (`oak`, `metal`, `fabric`, `accent` and so on), so you can show an occupied seat by changing one colour.
- **2D too.** `topviews/` holds the matching top views at 160 pixels per metre, with a transparent background, for plans drawn from above.

## Pieces

| Piece | Width × depth × height (m) | Triangles | GLB |
|---|---|---|---|
| `auditorium-seat` | 0.65 × 0.76 × 0.91 | 2,330 | 56 KB |
| `bookcase` | 1.60 × 0.35 × 1.80 | 2,128 | 114 KB |
| `cafe-table` | 0.70 × 0.70 × 0.74 | 880 | 28 KB |
| `chair` | 0.47 × 0.51 × 0.80 | 2,040 | 44 KB |
| `desk` | 1.40 × 0.70 × 0.74 | 838 | 25 KB |
| `glass-door` | 0.98 × 0.15 × 2.14 | 460 | 16 KB |
| `lectern` | 0.62 × 0.50 × 1.14 | 338 | 13 KB |
| `meeting-table` | 2.40 × 1.10 × 0.74 | 2,720 | 64 KB |
| `monitor` | 0.62 × 0.17 × 0.47 | 480 | 16 KB |
| `planter` | 0.43 × 0.43 × 1.02 | 1,400 | 30 KB |
| `sofa` | 1.64 × 0.79 × 0.85 | 2,652 | 56 KB |
| `whiteboard` | 1.80 × 0.08 × 1.00 | 212 | 9 KB |

`catalog.json` has the same data in a machine-readable form.

Good to know: the glass door is a frame plus a leaf whose origin is its hinge, so rotate the `glass-door-leaf` nodes to open it. The monitor stands on the desk at `y = 0.74`. The whiteboard hangs 0.90 m above the floor in the model. The planter comes without foliage.

## Use it with three.js

```js
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

const { scene: desk } = await new GLTFLoader().loadAsync("glb/desk.glb");
desk.position.set(3, 0, 2); // metres
desk.traverse((node) => {
  if (node.isMesh && node.material.name === "oak") node.material.color.set("#8a1596");
});
scene.add(desk);
```

To see the example, serve the folder and open `examples/viewer.html`:

```bash
npx serve .
```

For hundreds of seats, load a piece once and draw its meshes with `InstancedMesh`.

## Rebuild the files

The STL parts in `stl/` (millimetres, Z up, one file per piece and material) are the reference. With Blender 5:

```bash
blender -b --factory-startup -P scripts/build_glb.py
blender -b --factory-startup -P scripts/top_views.py   # Apple GPU by default
```

`sources/` keeps the original scripts that describe the shapes for Claude's 3D Builds and simplify the result. They use French identifiers; `sources/names.json` maps them to the English names used here.

## Where it comes from

We drew these pieces at KBEEN for the floor plans of [K-work](https://kwork.fr), where people book desks and meeting rooms, with help from Claude. This is our first open-source project. Issues and pull requests are welcome: a phone booth, a standing desk and foliage for the planter are the first things we miss.

## Licence

MIT, models included. See [LICENSE](LICENSE).
