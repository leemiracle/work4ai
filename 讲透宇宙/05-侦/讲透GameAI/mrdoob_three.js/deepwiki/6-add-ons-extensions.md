<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 6 Add-ons & Extensions · fetched 2026-11-12 -->

# Add-ons & Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/files.json
- examples/jsm/Addons.js
- examples/jsm/misc/SculptGL.LICENSE.txt
- examples/jsm/misc/Sculptor.js
- examples/jsm/misc/SculptorMesh.js
- examples/jsm/misc/SculptorTools.js
- examples/jsm/misc/SculptorUtils.js
- examples/screenshots/webgl_sculpt.jpg
- examples/screenshots/webgpu_renderer_pathtracer.jpg
- examples/screenshots/webgpu_sculpt.jpg
- examples/screenshots/webxr_xr_sculpt.jpg
- examples/tags.json
- examples/webgl_sculpt.html
- examples/webgpu_renderer_pathtracer.html
- test/e2e/puppeteer.js

</details>



The Three.js core library provides a streamlined and efficient foundation for 3D graphics rendering with a focus on performance and minimal footprint. To support a broad array of advanced use cases, the `examples/jsm` folder hosts an extensive ecosystem of modular add-ons and extensions [examples/jsm/Addons.js:1-172](). These add-ons are designed as ES modules, importable on demand, augmenting the core with specialized functionalities without inflating the core package.

This ecosystem includes enhanced camera controls, scene helpers, special render objects, physics integrations, interactive utilities, and audio features. Collectively, these extensions empower developers to implement rich, interactive, and compelling 3D experiences. This page provides a high-level overview that contextualizes these add-ons, serving as a parent page with links to detailed child pages for each major category.

---

### Camera Controls

Camera controls help users navigate and interact with a 3D scene by wrapping and manipulating a camera (or other objects) using various input devices: mouse, keyboard, touch, or device sensors.

They offer different interaction paradigms:
- **OrbitControls**: Enables orbiting a target point with damped rotation, zoom, and pan.
- **TrackballControls**: Allows free rotation without keeping camera "up" fixed.
- **TransformControls**: Translates, rotates, or scales an attached 3D object via a draggable gizmo (used commonly for editors).
- **DragControls**: Click-and-drag 3D objects directly.
- **FlyControls & FirstPersonControls**: Simulate flying or first-person navigation, with six degrees of freedom.
- **ArcballControls**: A virtual trackball with advanced navigation features including focus and zoom-facing angles.
- **MapControls**: Similar to OrbitControls but tailored for map-style camera movements.
- **PointerLockControls**: Locks the mouse pointer and interprets movements as camera rotation, ideal for FPS-style controls.
- **DeviceOrientationControls**: Uses device sensors to orient the camera.

They improve user interaction experiences varying from simple model inspection to immersive navigation and editing of scene objects [examples/jsm/controls/OrbitControls.js:88-108](), [examples/jsm/controls/TrackballControls.js:49-56](), [examples/jsm/controls/TransformControls.js:69-94](), [examples/jsm/controls/ArcballControls.js:96-104](), [examples/jsm/controls/FlyControls.js:19-26](), [examples/jsm/controls/FirstPersonControls.js:14-19](), [examples/jsm/controls/MapControls.js:38-45](), [examples/jsm/controls/PointerLockControls.js:38-61]().

For detailed usage and API, see [Camera Controls](#6.1).

Sources:  
[examples/jsm/Addons.js:1-172]()  
[examples/jsm/controls/OrbitControls.js:88-108]()  
[examples/jsm/controls/TrackballControls.js:49-56]()  
[examples/jsm/controls/TransformControls.js:69-94]()  
[examples/jsm/controls/ArcballControls.js:96-104]()  
[examples/jsm/controls/FlyControls.js:19-26]()  
[examples/jsm/controls/FirstPersonControls.js:14-19]()  
[examples/jsm/controls/MapControls.js:38-45]()  
[examples/jsm/controls/PointerLockControls.js:38-61]()

---

### Scene Helpers & Special Objects

This collection includes:

- **Helpers**: Visual aids that assist in debugging and understanding spatial organization, including:
  - Directional helpers (`ArrowHelper`, `AxesHelper`, `GridHelper`).
  - Camera frustum helpers (`CameraHelper`).
  - Light visualization helpers for different light types (`DirectionalLightHelper`, `PointLightHelper`, `SpotLightHelper`, `RectAreaLightHelper`).
  - Bone and skeleton visualization via `SkeletonHelper`.

- **Special Objects**: Advanced objects built for rendering high-quality environmental or procedural effects:
  - `Reflector` and `ReflectorForSSRPass`: For planar reflections.
  - `Refractor`: Simulates refractive surfaces like glass.
  - `Water` and `Water2`: Dynamic water surfaces with realistic wave and distortion effects.
  - `Sky`: Atmospheric sky rendering.
  - `Lensflare`: Simulated lens flare effects.
  - `MarchingCubes`: Implementation of the marching cubes algorithm for implicit surface extraction.
  - `GaussianSplat`: Point cloud splatting and visualization.

- **Renderers**: `CSS2DRenderer` and `CSS3DRenderer` enable rendering of DOM-based interfaces and labels within 3D scenes, integrating HTML/CSS in spatial contexts.

Together, these components enable developers to enrich scenes visually and assist in scene development/debugging [examples/jsm/Addons.js:56-83](), [examples/jsm/objects/Reflector.js:36-116](), [examples/jsm/objects/Refractor.js:38-60](), [examples/jsm/objects/Water.js:32-170](), [examples/jsm/objects/GaussianSplat.js:78-94]().

For complete information, see [Scene Helpers & Special Objects](#6.2).

Sources:  
[examples/jsm/Addons.js:56-83]()  
[examples/jsm/objects/Reflector.js:36-116]()  
[examples/jsm/objects/Refractor.js:38-60]()  
[examples/jsm/objects/Water.js:32-170]()  
[examples/jsm/objects/GaussianSplat.js:78-94]()

---

### Physics & Interaction

Physics and interaction add-ons integrate physics engines and provide interactive utilities to simplify building immersive experiences:

- **Physics Engine Integrations**:
  - Wrappers for popular physics engines (`Rapier`, `Ammo`, `Jolt`) that synchronize physics simulation with `Object3D` transforms [examples/jsm/helpers/RapierHelper.js:1-59]().

- **Interactive Utilities**:
  - `SelectionBox` and `SelectionHelper`: Tools to select multiple objects via drag marquee [examples/jsm/interactive/SelectionBox.js:1-25]().
  - `InteractiveGroup` and `HTMLMesh`: Allow embedding interactive UI elements within 3D scenes and support complex interaction patterns [examples/jsm/interactive/HTMLMesh.js:1-67]().
  
- **GPGPU Compute**:
  - `GPUComputationRenderer`: Enables leveraging GPU for general-purpose computations such as particle simulations, fluid dynamics, or other parallelizable tasks [examples/jsm/misc/GPUComputationRenderer.js:1-100]().

These components make it easier to add physics-driven behaviors and rich interaction to 3D scenes without reinventing integration layers or input handling.

For details, see [Physics & Interaction](#6.3).

Sources:  
[examples/jsm/helpers/RapierHelper.js:1-59]()  
[examples/jsm/interactive/SelectionBox.js:1-25]()  
[examples/jsm/interactive/HTMLMesh.js:1-67]()  
[examples/jsm/misc/GPUComputationRenderer.js:1-100]()

---

### Audio System

The audio subsystem leverages the Web Audio API for spatial sound integration into 3D scenes:

- **`AudioListener`**: Acts as the listener in the scene representing the user's ears (typically attached to the camera).
- **`Audio` and `PositionalAudio`**: Audio sources that support spatialization.
- **`AudioAnalyser`**: Processes audio data for visualization and reactive effects.
- **`AudioLoader`**: Loads audio buffers for playback.
- **`PositionalAudioHelper`**: Visualizes the emission cone and range of `PositionalAudio` sources [examples/jsm/helpers/PositionalAudioHelper.js:1-50]().

This suite provides a straightforward API for adding immersive and spatially aware audio content within Three.js scenes.

For more, see [Audio System](#6.4).

Sources:  
[examples/jsm/helpers/PositionalAudioHelper.js:1-50]()

---

### Code Entity Mapping: Controls Input Flow

Camera and Object Manipulation Flow

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserInputMouseEvent"]
        B["VisualGizmoUI"]
    end

    subgraph "CodeEntitySpace"
        A --> D["OrbitControls"]
        A --> E["TrackballControls"]
        A --> K["DragControls"]
        A --> L["TransformControls"]
        D --> F["Camera.position"]
        D --> G["OrbitControls.target"]

        L --> H["TransformControlsGizmo"]
        H --> I["Object3D.matrixWorld"]
    end

    subgraph "Files"
        D --- F1["examples/jsm/controls/OrbitControls.js:88-108"]
        E --- F2["examples/jsm/controls/TrackballControls.js:49-56"]
        K --- F3["examples/jsm/controls/DragControls.js:57-65"]
        L --- F4["examples/jsm/controls/TransformControls.js:69-94"]
    end
```

Sources:  
[examples/jsm/controls/OrbitControls.js:88-108]()  
[examples/jsm/controls/TrackballControls.js:49-56]()  
[examples/jsm/controls/DragControls.js:57-65]()  
[examples/jsm/controls/TransformControls.js:69-94]()

---

### Code Entity Mapping: Helper & Interaction Logic

Interactive Utilities and Physics Bridge

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SelectionMarquee"]
        B["RigidBodySimulation"]
        C["GPGPUCalculations"]
    end

    subgraph "CodeEntitySpace"
        A --> D["SelectionBox"]
        B --> E["RapierPhysics"]
        C --> F["GPUComputationRenderer"]
        
        D --> G["SelectionBox.select()"]
        E --> H["RapierHelper"]
        F --> I["GPUComputationRenderer.compute()"]
    end

    subgraph "Files"
        D --- F1["examples/jsm/interactive/SelectionBox.js:10-25"]
        E --- F2["examples/jsm/helpers/RapierHelper.js:1-20"]
        F --- F3["examples/jsm/misc/GPUComputationRenderer.js:46-100"]
    end
```

Sources:  
[examples/jsm/interactive/SelectionBox.js:10-25]()  
[examples/jsm/helpers/RapierHelper.js:1-20]()  
[examples/jsm/misc/GPUComputationRenderer.js:46-100]()

---

### Summary of Major Add-on Categories

| Category                    | Key Classes & Modules                                                                                                                                                                  | Role & Purpose                                |
|-----------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------|
| **Camera Controls**          | `OrbitControls`, `TrackballControls`, `TransformControls`, `DragControls`, `FlyControls`, `FirstPersonControls`, `ArcballControls`, `MapControls`, `PointerLockControls`, `DeviceOrientationControls` | Handling camera and object navigation         |
| **Scene Helpers & Special Objects** | `ArrowHelper`, `AxesHelper`, `GridHelper`, `CameraHelper`, `DirectionalLightHelper`, `PointLightHelper`, `SpotLightHelper`, `HemisphereLightHelper`, `SkeletonHelper`, `Reflector`, `Refractor`, `Sky`, `Water`, `Water2`, `Lensflare`, `MarchingCubes`, `GaussianSplat`, `CSS2DRenderer`, `CSS3DRenderer` | Visual aids, environmental effects, specialized rendering |
| **Physics & Interaction**   | `AmmoPhysics`, `RapierPhysics`, `JoltPhysics`, `SelectionBox`, `SelectionHelper`, `InteractiveGroup`, `HTMLMesh`, `GPUComputationRenderer`                                             | Physics wrappers, interactive selection, GPGPU utilities |
| **Audio System**             | `Audio`, `AudioListener`, `PositionalAudio`, `AudioAnalyser`, `AudioLoader`, `PositionalAudioHelper`                                                                                    | Web Audio API integration for 3D sound       |

---

For in-ended documentation on each category, visit the respective child pages:
- [Camera Controls](#6.1)
- [Scene Helpers & Special Objects](#6.2)
- [Physics & Interaction](#6.3)
- [Audio System](#6.4)

---

