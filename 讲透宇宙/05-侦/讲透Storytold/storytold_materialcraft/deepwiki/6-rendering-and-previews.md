<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/materialcraft · page 6 Rendering and Previews · fetched 2026-11-16 -->

# Rendering and Previews

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/engine/src/view_cmds.rs](crates/engine/src/view_cmds.rs)
- [crates/engine/src/wire_cmds.rs](crates/engine/src/wire_cmds.rs)
- [crates/render/src/lib.rs](crates/render/src/lib.rs)
- [crates/render/src/preview.rs](crates/render/src/preview.rs)
- [crates/ui-egui/src/view3d.rs](crates/ui-egui/src/view3d.rs)
- [docs/wires-and-alpha.md](docs/wires-and-alpha.md)

</details>



The rendering and preview subsystem of MaterialCraft provides interactive visual feedback for materials through both a CPU ray tracing renderer and dedicated 2D/3D viewports. Because the primary renderer (`crates/render`) is implemented entirely on the CPU without requiring GPU graphics APIs, the desktop application, command-line interface, MCP server, and web assembly builds all render identical pixels [crates/render/src/lib.rs:3-5]().

For detailed technical specifications, consult the child pages:
- [CPU Ray Tracing Renderer](#6.1)
- [3D Viewport](#6.2)
- [2D Viewport](#6.3)

---

## 6.1. CPU Ray Tracing Renderer

The CPU ray tracing pipeline (`crates/render`) transforms compiled material maps into shaded imagery using a built-in mesh scene, a Content-Addressed BVH acceleration structure, and image-based lighting (IBL) [crates/render/src/preview.rs:1-5](). It computes GGX microfacet specular and Lambertian diffuse shading under an environment map, applies exposure adjustments, and performs ACES tone mapping [crates/render/src/preview.rs:1-5](). Additionally, height maps can displace actual mesh geometry using configurable tessellation and relief depth settings via `Scene::with_relief` [crates/render/src/preview.rs:140-149]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    MapStruct["Maps struct<br/>crates/render/src/preview.rs:20-29"] --> SceneBuild["Scene::with_relief<br/>crates/render/src/preview.rs:140-149"]
    SceneBuild --> BvhStructure["Bvh struct<br/>crates/render/src/preview.rs:58-64"]
    BvhStructure --> RayTracer["preview::render / render_cancellable<br/>crates/render/src/lib.rs:17"]
    RayTracer --> Tonemap["ACES Tonemapping & IBL<br/>crates/render/src/preview.rs:1-5"]
```

For complete implementation details on BVH traversal, shader evaluations, relief displacement, and cancellation tokens, see [CPU Ray Tracing Renderer](#6.1).

**Sources:** `crates/render/src/lib.rs:1-18`, `crates/render/src/preview.rs:1-150`

---

## 6.2. 3D Viewport

The 3D viewport (`crates/ui-egui/src/view3d.rs`) manages the interactive presentation of materials mapped onto built-in or custom 3D geometries (such as rounded cubes, spheres, and cylinders) [crates/ui-egui/src/view3d.rs:1-12, crates/engine/src/view_cmds.rs:11-19]. It employs dynamic resolution scaling during camera movement (rendering at reduced pixel counts and ray counts via `MOVE_LEVELS`) and automatically settles into full supersampled quality on a background worker thread once camera interaction pauses [crates/ui-egui/src/view3d.rs:1-10, 31-36]. 

State management and parameter modifications are driven by session commands such as `view.3d` and `view.3d.loadMesh`, handling properties like camera yaw, pitch, distance, environment maps, normal map Y-axis flipping, and transparency alpha blending [crates/engine/src/view_cmds.rs:27-36, docs/wires-and-alpha.md:87-116].

```mermaid
graph TD
    subcode["Code Entity Space"]
    CmdView3d["view.3d command<br/>crates/engine/src/view_cmds.rs:27-35"] --> SessionState["Session.view3d<br/>crates/engine/src/view_cmds.rs:89-166"]
    SessionState --> ViewState["View3dState struct<br/>crates/ui-egui/src/view3d.rs:56-83"]
    ViewState --> BackgroundJob["Job & ReliefJob threads<br/>crates/ui-egui/src/view3d.rs:101-116"]
    BackgroundJob --> TextureUpdate["TextureHandle<br/>crates/ui-egui/src/view3d.rs:64"]
```

For further details regarding UI state tracking, camera preference clamping, asynchronous relief building, and transparency rendering, see [3D Viewport](#6.2).

**Sources:** `crates/ui-egui/src/view3d.rs:1-126`, `crates/engine/src/view_cmds.rs:24-174`, `docs/wires-and-alpha.md:87-120`

---

## 6.3. 2D Viewport

The 2D viewport (`crates/ui-egui/src/view2d.rs`) provides texture inspection, channel isolation (RGBA, R, G, B, A), histogram generation, and tiling validation checks for individual node outputs [crates/engine/src/view_cmds.rs:26, 63-87]. Controlled via the `view.2d` command, it caches textures for efficient rendering and supports direct image export functionalities [crates/engine/src/view_cmds.rs:26].

For details on texture caching strategies, channel mask extraction, and auxiliary inspection tools, see [2D Viewport](#6.3).

**Sources:** `crates/engine/src/view_cmds.rs:24-87`

---

