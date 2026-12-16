<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 1 Three.js Overview · fetched 2026-11-12 -->

# Three.js Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/three.cjs
- build/three.core.js
- build/three.module.js
- build/three.tsl.js
- build/three.webgpu.js
- build/three.webgpu.nodes.js
- editor/sw.js
- package-lock.json
- package.json
- src/Three.Legacy.js
- src/Three.WebGPU.Nodes.js
- src/Three.WebGPU.js
- src/Three.js
- src/constants.js
- src/scenes/Fog.js
- src/scenes/FogExp2.js
- src/scenes/Scene.js
- test/unit/three.source.unit.js
- utils/build/rollup.config.js

</details>



## Purpose and Scope

Three.js is a JavaScript 3D graphics library that provides an abstraction layer over WebGL and WebGPU for rendering interactive 3D content in web browsers [build/three.module.js:1-7](), [package.json:1-10](). Its primary aim is to offer an easy-to-use, lightweight, and general-purpose 3D graphics API. The library implements a complete scene graph system, geometry processing pipeline, material and shader system, asset loading framework, and rendering engine to support a wide range of web-based 3D applications [build/three.module.js:6-7](), [build/three.core.js:1-50]().

This overview introduces the architecture, design philosophy, and major components of Three.js. Detailed discussions on individual build systems, distribution targets, and repository workflows can be found in dedicated child pages:  
- For build system internals, Rollup build targets (`three.module.js`, `three.cjs`, `three.webgpu.js`, `three.tsl.js`, `three.core.js`), conditional exports, and constant distribution, see [Build System & Distribution](#1.1).  
- For repository layout (`src/`, `examples/`, `editor/`, `docs/`, `manual/`, `test/`, `utils/`, `devtools/`, `tsl/`), npm scripts, linting, and contribution workflows, see [Repository Layout & Contribution Workflow](#1.2).

Sources: [build/three.module.js:1-7](), [package.json:1-10](), [build/three.core.js:1-50]()

## Library Architecture Philosophy

Three.js employs a modular and layered architecture that emphasizes separation of concerns and extensibility:

1. **Separation of Data from Rendering**  
   Core data structures such as `Object3D` (scene nodes), `BufferGeometry` (vertex data), and `Material` (surface appearance) are defined independently of specific rendering backends. This separation allows multiple rendering implementations to share the same scene representation [build/three.module.js:6-7]().

2. **Declarative Scene Graph Structure**  
   Applications construct hierarchical scene graphs composed of `Scene` and `Object3D` instances [build/three.module.js:6-7](). This structured graph represents spatial relationships and enables hierarchical transformations, which the renderer traverses during frame execution [build/three.module.js:7]().

3. **Extensible Base Classes**  
   Many core classes (e.g., `Material`, `Loader`) serve as extensible bases that applications or addons subclass for custom behaviors [build/three.module.js:7](). The extensive collection of addons in `examples/jsm` demonstrates this extensibility [package.json:14-16]().

4. **Multiple Rendering Backends**  
   The library supports a mature WebGL backend (`WebGLRenderer`) and a modern Node-based renderer backend targeting WebGPU (`WebGPURenderer`) [build/three.module.js:6-7](), [build/three.webgpu.js:1-7]().

Sources: [build/three.module.js:6-7](), [build/three.webgpu.js:1-7](), [package.json:14-16]()

## Distribution Targets and Entry Points

### Package Exports Structure

The Three.js package exports multiple entry points to accommodate different usage patterns, rendering backends, and module systems [build/three.cjs:6-17](), [package.json:8-20](). While `three.cjs` is provided for legacy compatibility, the library uses ES modules as its primary distribution format [build/three.cjs:6-17]().

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        ThreeModule["three.module.js"]
        ThreeWebGPU["three.webgpu.js"]
        ThreeTSL["three.tsl.js"]
    end

    subgraph CoreDependency["Core Dependency"]
        ThreeCore["three.core.js"]
    end

    subgraph Compatibility["Compatibility"]
        ThreeCJS["three.cjs"]
    end

    ThreeModule -->|"imports core classes"| ThreeCore
    ThreeWebGPU -->|"imports core classes"| ThreeCore
    ThreeModule -->|"re-exported by"| ThreeCJS
```

Sources: [build/three.module.js:1-7](), [build/three.cjs:6-17](), [build/three.webgpu.js:1-7](), [utils/build/rollup.config.js:65-108]()

### Distribution Files Summary

| Build Target     | File                | Purpose                                                                                     |
|------------------|---------------------|---------------------------------------------------------------------------------------------|
| ES Module        | `three.module.js`   | Standard build including WebGLRenderer and core classes [build/three.module.js:1-7]()         |
| CommonJS         | `three.cjs`         | Deprecated legacy compatibility build [build/three.cjs:6-17]()                              |
| WebGPU + Node    | `three.webgpu.js`   | Modern renderer supporting WebGPU and node-based materials [build/three.webgpu.js:1-7]()     |
| TSL              | `three.tsl.js`      | Three.js Shading Language build for declarative shader composition [utils/build/rollup.config.js:65-108]() |

Sources: [build/three.module.js:1-7](), [build/three.cjs:6-17](), [build/three.webgpu.js:1-7](), [utils/build/rollup.config.js:65-108]()

### Build Pipeline

The Three.js build system processes source files into optimized output bundles using Rollup [utils/build/rollup.config.js:65-108](). The core foundation `three.core.js` contains fundamental classes and is reused across different build targets.

```mermaid
graph LR
    ThreeCoreSrc["src/Three.Core.js"] --> Rollup["Rollup Build System"]
    ThreeJS["src/Three.js"] --> Rollup
    Rollup --> ThreeModule["build/three.module.js"]
    Rollup --> ThreeWebGPU["build/three.webgpu.js"]
    Rollup --> ThreeTSL["build/three.tsl.js"]
```

Sources: [utils/build/rollup.config.js:65-108]()

For in-depth information on the build system, package conditional exports, and distribution patterns, see the child page [Build System & Distribution](#1.1). For details on repository layout, linting, and contribution workflows, see [Repository Layout & Contribution Workflow](#1.2).

## Core System Layers

### Foundation: Math and Primitives

A comprehensive math library underpins Three.js, providing all necessary spatial primitives and mathematical operations for 3D graphics [build/three.module.js:6-7](). This includes classes for vectors (`Vector2`, `Vector3`, `Vector4`), matrices (`Matrix3`, `Matrix4`), quaternions, eulers, colors, and spatial bounding volumes such as `Box3`, `Sphere`, and `Frustum`.

```mermaid
graph TB
    subgraph MathPrimitives["Math Primitives"]
        Vector3["Vector3"]
        Matrix4["Matrix4"]
        Quaternion["Quaternion"]
        Color["Color"]
    end

    subgraph SpatialVolumes["Spatial Volumes"]
        Box3["Box3"]
        Sphere["Sphere"]
        Frustum["Frustum"]
        Ray["Ray"]
    end

    subgraph Utilities["Utilities"]
        EventDispatcher["EventDispatcher"]
    end

    Object3D["Object3D"] -->|"uses"| Vector3
    Object3D -->|"uses"| Quaternion
    Object3D -->|"dispatches events via"| EventDispatcher
```

Sources: [build/three.module.js:6-7](), [build/three.webgpu.js:1-7]()

### Scene Graph: Object3D Hierarchy

At the core of Three.js is the `Object3D` class, representing nodes in the scene graph with support for transformation (translation, rotation, scale), hierarchical parent-child structure, and event dispatching. Typical classes organized here include:

| Class      | Description                                                                                |
|------------|--------------------------------------------------------------------------------------------|
| `Object3D` | Base class representing a hierarchical 3D object node with transformation and events      |
| `Scene`    | Root object that contains all objects in a scene to be rendered                           |
| `Group`    | Utility class for grouping objects without geometry or materials                          |
| `Mesh`     | A visible 3D object combining geometry and material                                      |
| `Camera`   | Abstract base class for view objects (with derived classes like PerspectiveCamera, etc.) |

These classes support constructing complex scenes, enabling hierarchical spatial transformations and efficient rendering traversal [build/three.module.js:6-7](), [build/three.webgpu.js:1-7]().

Sources: [build/three.module.js:6-7](), [build/three.webgpu.js:1-7]()

## Rendering Pipeline Overview

Three.js supports multiple rendering backends unified by a shared scene representation:

- **WebGLRenderer:**  
  The stable and widely-used WebGL backend that uses imperative rendering flows and traditional GLSL shaders [build/three.module.js:1-7]().

- **Node-Based Renderer (WebGPURenderer):**  
  A modern renderer targeting WebGPU, featuring a node-based material system for declarative shader composition and supporting fallback to WebGL [build/three.webgpu.js:1-7]().

```mermaid
graph TB
    AppCode["Application"] -->|"provides scene & camera"| Renderer["Renderer"]

    subgraph WebGLRendererPath["WebGL Rendering Path"]
        WebGLRenderer["WebGLRenderer"]
        WebGLState["WebGLState"]
        WebGLPrograms["WebGLPrograms"]
        WebGLAttributes["WebGLAttributes"]
        
        WebGLRenderer -->|"manages state"| WebGLState
        WebGLRenderer -->|"handles shader programs"| WebGLPrograms
        WebGLRenderer -->|"handles vertex buffers"| WebGLAttributes
    end

    subgraph NodeRendererPath["Node-Based Renderer Path"]
        WebGPURenderer["WebGPURenderer"]
        NodeMaterials["NodeMaterial System"]
        GPUBackend["GPU Backend (WebGPU / WebGL)"]

        WebGPURenderer -->|"manages materials"| NodeMaterials
        NodeMaterials -->|"compiles to WGSL / GLSL shaders"| GPUBackend
    end
```

Sources: [build/three.module.js:1-7](), [build/three.webgpu.js:1-7]()

## Constants and Configuration

Three.js consolidates many rendering constants and enumerations, such as culling modes, blending modes, shadow filtering types, and depth testing functions, in the core build to standardize configuration across components [src/constants.js:1-334](), [build/three.core.js:1-349]().

| Category         | Notable Constants                                 | Example Usage                               |
|------------------|--------------------------------------------------|---------------------------------------------|
| Shadow Map Types  | `BasicShadowMap`, `PCFShadowMap`, `VSMShadowMap`| Shadow filtering modes                       |
| Faces & Sides     | `FrontSide`, `BackSide`, `DoubleSide`            | Material side rendering                       |
| Blending Modes   | `NoBlending`, `NormalBlending`, `AdditiveBlending`| Transparency and blend configuration         |
| Blend Equations  | `AddEquation`, `SubtractEquation`, `MinEquation` | Shader blend equation setup                   |
| Depth Functions  | `NeverDepth`, `AlwaysDepth`, `LessEqualDepth`    | Depth testing modes                           |

```mermaid
graph LR
    Constants["Rendering Constants"] --> ShadowMap["Shadow Map Types"]
    Constants --> Sides["Side Constants"]
    Constants --> Blending["Blending Modes"]
    Constants --> Equations["Blend Equations"]
    Constants --> DepthFuncs["Depth Test Functions"]
```

Sources: [src/constants.js:1-334](), [build/three.core.js:1-349]()

## Summary Diagram: Key System to Code Entity Mapping

```mermaid
graph TD
    subgraph CoreData["Core Data"]
        O3D["Object3D"]
        Geometry["BufferGeometry / BufferAttribute"]
        Material["Material"]
        Scene["Scene"]
    end

    subgraph Renderers["Renderers"]
        WebGL["WebGLRenderer"]
        WebGPU["WebGPURenderer"]
    end

    subgraph BuildArtifacts["Build Outputs"]
        EntryPoints["three.module.js / three.webgpu.js / three.tsl.js"]
        CoreLib["three.core.js"]
    end

    O3D --> Scene
    Scene --> WebGL
    Scene --> WebGPU
    Geometry --> WebGL
    Material --> WebGL
    Material --> WebGPU

    EntryPoints --> WebGL
    EntryPoints --> WebGPU
    EntryPoints --> CoreLib
```

Sources: [build/three.module.js:1-7](), [build/three.webgpu.js:1-7](), [build/three.core.js:1-50]()

---

For further details on the build system, file distribution, and constants definition, see the child page [Build System & Distribution](#1.1). For detailed repository structure and contribution workflow, see [Repository Layout & Contribution Workflow](#1.2).

---

