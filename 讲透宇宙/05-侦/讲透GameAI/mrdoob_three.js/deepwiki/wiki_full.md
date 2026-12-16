# Page: Three.js Overview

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

# Page: Build System & Distribution

# Build System & Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/codeql-config.yml
- .github/renovate.json
- .github/workflows/ci.yml
- .github/workflows/codeql-code-scanning.yml
- .github/workflows/protected-folders.yml
- .github/workflows/read-size.yml
- .github/workflows/report-size.yml
- .gitignore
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
- test/rollup.treeshake.config.js
- test/treeshake/index.webgpu.nodes.js
- test/treeshake/index.webgpu.tsl.js
- test/treeshake/utils/format-diff.js
- test/treeshake/utils/format-size.js
- test/treeshake/utils/formatBytes.js
- test/unit/three.source.unit.js
- utils/build/rollup.config.js
- utils/docs/template/package.json
- utils/docs/template/static/scripts/linenumber.js

</details>



The purpose of this page is to explain the Rollup-based build system of Three.js, detailing how source files located in `src/` are transformed into various bundled distributions under the `build/` directory. It covers build targets such as `three.module.js`, `three.cjs`, `three.webgpu.js`, `three.tsl.js`, and `three.core.js`, conditional exports in `package.json`, and how global constants and revisioning are defined and distributed.

---

## Build Tool and Configuration

### Rollup Configuration

The Three.js build system uses Rollup as its bundler, configured in `utils/build/rollup.config.js`. The build can be triggered with:

```bash
npm run build
# which executes: rollup -c utils/build/rollup.config.js
```

Rollup processes various entry points to output multiple bundled files in the `build/` folder [package.json:47](), [utils/build/rollup.config.js:65-108]().

#### Rollup Plugins

Two key custom plugins transform the build output:

- **`glsl()` plugin:**  
  This plugin targets files ending with `.glsl.js`. It processes GLSL shader code embedded in tagged template literals, stripping comments (`//` and `/* */`) and trimming excessive empty lines to produce compact JSON string outputs suitable for efficient shader embedding. This is done by manipulating the code using `MagicString` for precise source transformation [utils/build/rollup.config.js:3-35]().

- **`header()` plugin:**  
  Prepends the Three.js MIT license comment header to all emitted chunks during the build, ensuring licensing information is present in every distributed file [utils/build/rollup.config.js:37-60]().

### Build Pipeline Data Flow

Below is a flow diagram showing the source inputs, plugin transformations, and final build outputs produced by Rollup:

```mermaid
graph LR
    subgraph "Source_Files[src]"
        CoreSrc["src/Three.Core.js"]
        ModuleSrc["src/Three.js"]
        WebGPUSrc["src/Three.WebGPU.js"]
        NodesSrc["src/Three.WebGPU.Nodes.js"]
        TSLSrc["src/Three.TSL.js"]
        GLSLShaders["*.glsl.js"]
    end

    subgraph "Rollup_Plugins"
        GLSL["glsl()"]
        Header["header()"]
    end

    subgraph "Build_Outputs[build/]"
        CoreOut["three.core.js"]
        ModuleOut["three.module.js"]
        WebGPUOut["three.webgpu.js"]
        NodesOut["three.webgpu.nodes.js"]
        TSLOut["three.tsl.js"]
        CJSOut["three.cjs"]
    end

    CoreSrc --> GLSL
    ModuleSrc --> GLSL
    WebGPUSrc --> GLSL
    NodesSrc --> GLSL
    TSLSrc --> GLSL
    GLSLShaders --> GLSL

    GLSL --> Header
    Header --> CoreOut
    Header --> ModuleOut
    Header --> WebGPUOut
    Header --> NodesOut
    Header --> TSLOut
    Header --> CJSOut
```

**Figure:** Build pipeline showing source entry points processed by the `glsl()` and `header()` plugins to produce the output files in the `build/` directory.

Sources: [utils/build/rollup.config.js:1-108](), [package.json:47]()

---

## Build Targets and Module Formats

### Entry Points and Outputs

The Rollup configuration defines multiple input entry points and outputs. Key bundles produced include:

| Entry Point              | Output File              | Module Format | Purpose and Contents                                                            |
|-------------------------|-------------------------|--------------|--------------------------------------------------------------------------------|
| `src/Three.Core.js`      | `build/three.core.js`    | ESM          | Core mathematical classes, constants, and fundamental abstractions [utils/build/rollup.config.js:68]() |
| `src/Three.WebGPU.Nodes.js` | `build/three.webgpu.nodes.js` | ESM          | Modules related to WebGPU node materials and extensions [utils/build/rollup.config.js:69]()               |
| `src/Three.js`           | `build/three.module.js`  | ESM          | The main WebGL-based build aggregating core and rendering systems [utils/build/rollup.config.js:88]()    |
| `src/Three.WebGPU.js`    | `build/three.webgpu.js`  | ESM          | Build targeting the WebGPU renderer path [utils/build/rollup.config.js:89]()                             |
| `src/Three.TSL.js`       | `build/three.tsl.js`     | ESM          | The Three.js Shading Language support library and authoring environment [utils/build/rollup.config.js:90]() |

All ES module outputs preserve internal export names (`minifyInternalExports: false`) for consistency [utils/build/rollup.config.js:80]().

### CommonJS Legacy Wrapper

For backwards compatibility with CommonJS environments, the package includes `build/three.cjs`, which acts as a legacy export forwarding:

- It emits a runtime deprecation warning advising migration to ES modules.
- It requires and re-exports `three.module.js`, maintaining API surface with warning [build/three.cjs:12-17]().

```js
process.emitWarning(
	'`require("three")` is deprecated and will be removed.\n' +
	'Replace `const THREE = require("three")` with `import * as THREE from "three"`.',
	{ type: 'DeprecationWarning', code: 'THREE_CJS_DEPRECATED' }
);
module.exports = require( './three.module.js' );
```

Sources: [utils/build/rollup.config.js:65-106](), [build/three.cjs:1-17]()

---

## Package Distribution Structure

### Conditional Exports in `package.json`

To enable modern package resolution and environment targeting, the `"exports"` field in `package.json` defines conditional exports for different import specifiers:

```json
"exports": {
  ".": {
    "import": "./build/three.module.js",
    "require": "./build/three.cjs"
  },
  "./examples/fonts/*": "./examples/fonts/*",
  "./examples/jsm/*": "./examples/jsm/*",
  "./addons": "./examples/jsm/Addons.js",
  "./addons/*": "./examples/jsm/*",
  "./src/*": "./src/*",
  "./webgpu": "./build/three.webgpu.js",
  "./tsl": "./build/three.tsl.js"
}
```

- The main import (`"."`) supports ES modules via `three.module.js` and legacy CommonJS via `three.cjs`.
- Additional entry points provide subpath imports for `webgpu`, `tsl` builds, example fonts, add-ons, and raw source files [package.json:8-20]().

### Conditional Exports Resolution Diagram

```mermaid
graph LR
    subgraph Import_Specifiers
        MainImport["'three'"]
        WebGPUImport["'three/webgpu'"]
        TSLImport["'three/tsl'"]
        AddonsImport["'three/addons'"]
    end

    subgraph PackageJSON_Exports
        MainExport["exports['.']"]
        WebGPUExport["exports['./webgpu']"]
        TSLExport["exports['./tsl']"]
        AddonsExport["exports['./addons']"]
    end

    subgraph Final_Output_Files
        ESMMain["build/three.module.js"]
        CJSMain["build/three.cjs"]
        WebGPUOut["build/three.webgpu.js"]
        TSLOut["build/three.tsl.js"]
        AddonsOut["examples/jsm/Addons.js"]
    end

    MainImport --> MainExport
    MainExport -->|import| ESMMain
    MainExport -->|require| CJSMain

    WebGPUImport --> WebGPUExport --> WebGPUOut
    TSLImport --> TSLExport --> TSLOut
    AddonsImport --> AddonsExport --> AddonsOut
```

**Figure:** Resolution flow of package specifiers configured in `package.json` mapping imports to output files.

Sources: [package.json:8-20]()

---

## Constants and Revisioning

### Versioning Constant

- The npm package version in `package.json` and `package-lock.json` is currently `"0.186.0"` [package.json:3](), [package-lock.json:3]().
- Internally, the constant `REVISION` defined in `src/constants.js` and bundled into `build/three.core.js` records the current development revision string (`'187dev'`) representing the build version [src/constants.js:1](), [build/three.core.js:6]().
- The revision constant is exported transversally, e.g., accessible from `three.module.js` via internal exports [build/three.module.js:6]().

### Core Constants Exported

Frequently used constants are defined centrally in `src/constants.js` and distributed through `build/three.core.js` to represent enumerations and flags used through the engine:

- Input device bitflags and mappings such as `MOUSE` and `TOUCH` [src/constants.js:9-17]().
- Rendering and culling flags like `CullFaceNone`, `CullFaceBack`, `CullFaceFront` for face culling modes [src/constants.js:25-41]().
- Shadow map filters: `BasicShadowMap`, `PCFShadowMap`, `VSMShadowMap` [src/constants.js:57-84]().
- Blending modes and blend equations: `NoBlending`, `NormalBlending`, `AdditiveBlending`, `AddEquation`, `ZeroFactor`, `SrcAlphaFactor` [src/constants.js:117-246]().
- Depth test functions: `NeverDepth`, `AlwaysDepth` [src/constants.js:340-348]().

These constants are declared as numeric constants and tagged with JSDoc for documentation and type awareness [src/constants.js:1-334]().

Sources: [package.json:3](), [package-lock.json:3](), [src/constants.js:1-334](), [build/three.core.js:1-349](), [build/three.module.js:6]()

---

## Build Variants and Their Usage

### Imports and Dependency Relations between Built Targets

Higher-level build outputs depend on the core builds:

```mermaid
graph TB
    subgraph Core_Build
        coreOut["build/three.core.js"]
        nodesOut["build/three.webgpu.nodes.js"]
    end

    subgraph Module_Builds
        moduleOut["build/three.module.js"]
        webgpuOut["build/three.webgpu.js"]
        tslOut["build/three.tsl.js"]
    end

    coreOut -->|imported by| moduleOut
    coreOut -->|imported by| webgpuOut
    coreOut -->|imported by| tslOut
    nodesOut -->|imported by| webgpuOut
```

- `three.core.js` is the foundational core, imported by all higher-level bundles [utils/build/rollup.config.js:68-90]().
- `three.webgpu.nodes.js` provides additional extensions specifically imported by `three.webgpu.js` [utils/build/rollup.config.js:69-89]().
- The main `three.module.js` includes the core WebGL functionality, while `three.webgpu.js` targets the WebGPU path [utils/build/rollup.config.js:88-89]().
- `three.tsl.js` supports the specialized shading language tooling using core modules [utils/build/rollup.config.js:90]().

Sources: [build/three.module.js:6-7](), [build/three.webgpu.js:6-7](), [build/three.webgpu.nodes.js:6-7](), [utils/build/rollup.config.js:65-108]()

---

# Sources

- [package.json:1-118]()
- [package-lock.json:1-40]()
- [src/constants.js:1-334]()
- [build/three.module.js:1-7]()
- [build/three.cjs:1-17]()
- [build/three.webgpu.js:1-7]()
- [build/three.webgpu.nodes.js:1-7]()
- [build/three.core.js:1-349]()
- [utils/build/rollup.config.js:1-108]()

---

# Page: Repository Layout & Contribution Workflow

# Repository Layout & Contribution Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/codeql-config.yml
- .github/renovate.json
- .github/workflows/ci.yml
- .github/workflows/codeql-code-scanning.yml
- .github/workflows/protected-folders.yml
- .github/workflows/read-size.yml
- .github/workflows/report-size.yml
- .gitignore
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
- test/rollup.treeshake.config.js
- test/treeshake/index.webgpu.nodes.js
- test/treeshake/index.webgpu.tsl.js
- test/treeshake/utils/format-diff.js
- test/treeshake/utils/format-size.js
- test/treeshake/utils/formatBytes.js
- test/unit/three.source.unit.js
- utils/build/rollup.config.js
- utils/docs/template/package.json
- utils/docs/template/static/scripts/linenumber.js

</details>



## Purpose and Scope
This document serves as an onboarding guide for engineers contributing to the `mrdoob/three.js` codebase. It details the physical layout of the repository directories, essential `npm` scripts for building and development, code quality and linting standards, and the automated CI/CD pipeline, including unit, end-to-end (E2E), and tree-shaking test suites.

Sources: [package.json:1-116](), [.github/workflows/ci.yml:1-80]()

---

## Repository Directory Structure
The Three.js repository is organized into distinct subdirectories, separating source implementation, examples, build tools, tests, and documentation.

| Directory    | Description                                                                                                   |
|--------------|---------------------------------------------------------------------------------------------------------------|
| `src/`       | Core library source code, including fundamental classes (math, cameras, core systems), renderers (WebGL, WebGPU), and node materials. It contains entry points like `src/Three.js`, `src/Three.WebGPU.js`, and `src/Three.TSL.js` aggregating exports. |
| `examples/`  | Standalone HTML examples demonstrating usage patterns, plus the modular `examples/jsm/` add-on ecosystem containing controls, loaders, post-processing effects, helper utilities, and more. The add-ons are exported from `examples/jsm/Addons.js`. |
| `editor/`    | The visual Three.js Editor web application source, featuring UI components, signal-based event system, command pattern for undo/redo, material and geometry editing, script editing, and IndexedDB persistence. |
| `docs/`      | API documentation source files and templates used to generate the official docs site. |
| `manual/`    | User guides and tutorial articles complementing the API docs. |
| `test/`      | Testing infrastructure: unit tests in `test/unit/` (mostly headless Puppeteer tests), end-to-end (E2E) visual regression tests in `test/e2e/`, and tree-shaking test cases in `test/treeshake/`. |
| `utils/`     | Build scripts, Rollup configurations (`utils/build/rollup.config.js` handles the core builds), local development server, and documentation builders. |
| `devtools/`  | The Three.js Chrome DevTools extension code for inspecting scenes and WebGL/WebGPU renderers inside the browser devtools. |
| `tsl/`       | Three.js Shading Language (TSL) transpiler tools and interactive documentation, enabling node-based shader authoring and compilation to GLSL/WGSL targets. |

```mermaid
graph TD
    Root["three.js root"] --> Src["src/"]
    Root --> Examples["examples/"]
    Root --> Editor["editor/"]
    Root --> Docs["docs/"]
    Root --> Manual["manual/"]
    Root --> Test["test/"]
    Root --> Utils["utils/"]
    Root --> Devtools["devtools/"]
    Root --> Tsl["tsl/"]

    Src --> EntryPoints["Entry Points: src/Three.js, src/Three.WebGPU.js, src/Three.TSL.js"]
    Examples --> JSMAddons["examples/jsm/ Add-ons ecosystem"]
    Test --> UnitTests["test/unit/"]
    Test --> E2eTests["test/e2e/"]
    Test --> TreeshakeTests["test/treeshake/"]
    Utils --> RollupConfig["utils/build/rollup.config.js (Rollup builds)"]
```
Sources: [package.json:28-40](), [utils/build/rollup.config.js:65-108](), [src/Three.WebGPU.js:1-1]()

---

## NPM Scripts & Development Workflow
The root `package.json` defines various essential scripts to manage development servers, code compilation with Rollup, linting, and test execution.

| Script                      | Command / Description                                                                                  |
|-----------------------------|-------------------------------------------------------------------------------------------------------|
| `npm start` / `npm run dev` | Starts the local development server serving examples and live-reloading development code [package.json:44-50](). |
| `npm run build`              | Builds multiple core and platform-specific packages using Rollup with glsl and header plugins (`utils/build/rollup.config.js`). Outputs variants including `three.module.js`, `three.core.js`, `three.webgpu.js`, and `three.tsl.js` [package.json:47](), [utils/build/rollup.config.js:65-108](). |
| `npm run test`               | Runs linting on core code and executes Puppeteer unit tests for both core and add-ons [package.json:46]().                |
| `npm run test-e2e`           | Executes end-to-end visual tests with Puppeteer comparing rendered example outputs for regression [package.json:67]().    |
| `npm run test-treeshake`     | Tests tree-shakability of the core bundles using Rollup-based treeshake test cases in `test/treeshake/` [package.json:70](). |

Additionally, linting can be targeted per directory, and fixing can be applied automatically:
- `npm run lint-core` for `src/` [package.json:52]()
- `npm run lint-addons` for `examples/jsm/` [package.json:53]()
- `npm run lint-fix` to fix formatting issues across all parts [package.json:61]()

```mermaid
graph LR
    Dev["Developer"] -->|"npm run build"| Rollup["utils/build/rollup.config.js"]
    Rollup --> BuildOutputs["build/three.module.js, three.webgpu.js, three.tsl.js"]
    Dev -->|"npm run test"| TestSuite["Lint & Puppeteer Unit Tests"]
    Dev -->|"npm run test-e2e"| E2ETests["test/e2e/puppeteer.js Visual Regression"]
```
Sources: [package.json:44-71](), [utils/build/rollup.config.js:65-108]()

---

## Linting & Code Quality Infrastructure
Three.js enforces consistent code style and quality through ESLint, configured for different parts of the repo. This is integrated in CI and run locally via npm scripts.

- **Core linting**: Targets `src/` via `npm run lint-core` [package.json:52-52]()
- **Addon linting**: Targets `examples/jsm` via `npm run lint-addons` [package.json:53-53]()
- **Examples, Editor, Manual, Test, Utils, TSL linting**: Dedicated targets exist to run lint across these directories [package.json:54-60]()
- **Automated fixing**: Running `npm run lint-fix` applies auto-fixable corrections on all lint-targeted areas [package.json:61-61]()
- **Security scans**: GitHub Actions runs a CodeQL security analysis on all pull requests on the `dev` branch, configured in `.github/workflows/codeql-code-scanning.yml` [.github/workflows/codeql-code-scanning.yml:1-48]()

This setup helps maintain high code quality and security standards proactively.

Sources: [package.json:52-61](), [.github/workflows/codeql-code-scanning.yml:1-48]()

---

## Contribution, Testing & Review Workflow
Contributions to Three.js go through a strict CI/CD pipeline enforced by GitHub Actions before merging into the `dev` branch. The process verifies code quality, correctness, visual consistency, and bundle integrity.

```mermaid
graph TD
    PR["Pull Request Submitted"] --> LintCI["Linting Checks: npm run lint"]
    PR --> UnitCI["Unit Tests: npm run test-unit & test-unit-addons"]
    PR --> E2ECI["End-to-End Visual Tests: npm run test-e2e"]
    PR --> SizeCI["Bundle Size & Tree-shaking: Read size workflow"]

    LintCI --> Review["Maintainer Review"]
    UnitCI --> Review
    E2ECI --> Review
    SizeCI --> Review

    Review --> Merge["Merge to 'dev' branch"]
```
Sources: [.github/workflows/ci.yml:1-80](), [.github/workflows/read-size.yml:1-77]()

### Key Validation Steps in CI:

1. **Linting**: Validates code style across `src/`, `examples/jsm/`, and other folders [.github/workflows/ci.yml:30-32]()

2. **Unit Tests**: Executes headless Puppeteer-driven unit tests for core and add-ons on pages like `UnitTests.html` and `UnitTestsAddons.html`. This ensures testing of core classes and functionality [.github/workflows/ci.yml:33-38]()

3. **E2E Visual Regression Tests**: Runs the `test/e2e/puppeteer.js` script in parallel jobs in a headless environment. It compares rendered screenshots of examples to baselines to detect rendering regressions [.github/workflows/ci.yml:42-80]()

4. **Tree-Shaking & Bundle Size Reporting**: The `Read size` workflow measures minified and gzipped sizes of production builds (`three.core.js`, `three.module.js`, `three.webgpu.js`, etc.) to ensure bundle size remains stable. Differences from base branch builds are posted as comments on PRs for maintainers to assess [.github/workflows/read-size.yml:1-77](), [.github/workflows/report-size.yml:1-145]()

These automated gates ensure high code health and maintainable progression of the library.

Sources: [.github/workflows/ci.yml:1-80](), [.github/workflows/read-size.yml:1-77](), [.github/workflows/report-size.yml:1-145]()

---

# Appendix: Relation of Natural Language Systems to Code Entities

### Repository Layout to Code Entrypoints and Major Components

```mermaid
graph TB
    subgraph Repo Layout
        Src["src/ directory"]
        Examples["examples/jsm/ add-ons"]
        Editor["editor/ app"]
        Docs["docs/ & manual/"]
        Test["test/ & test/e2e/"]
        Utils["utils/build/"]
        Devtools["devtools/ Extension"]
        Tsl["tsl/ Shading Language"]
    end

    subgraph Core Entry Points
        ThreeJS["src/Three.js (WebGL core)"]
        WebGPU["src/Three.WebGPU.js (WebGPU core)"]
        TSLCore["src/Three.TSL.js (TSL nodes & transpiler)"]
    end

    Src --> ThreeJS
    Src --> WebGPU
    Src --> TSLCore
    Examples --> Addons["examples/jsm/Addons.js"]
    Utils --> RollupCfg["utils/build/rollup.config.js"]

    ThreeJS -. exports .-> CoreClasses["Core classes: Scene, Camera, Geometry, Material, Renderer..."]
    WebGPU -. exports .-> WebGPURenderer["WebGPURenderer, WebGPUBackend, NodeMaterial system"]
    TSLCore -. exports .-> TSLSystem["TSL transpiler & compiler nodes"]
    Addons -. exports .-> Controls["Controls, Loaders, Geometry, Effects, Helpers"]
```
Sources: [package.json:28-40](), [src/Three.WebGPU.js:1-1](), [utils/build/rollup.config.js:65-108]()

---

### CI Workflow and NPM Scripts Mapping to Infrastructure

```mermaid
flowchart LR
    Dev["Developer"] --> PR["Create Pull Request"]
    PR --> LintCI["GitHub Actions: Run Linting"]
    PR --> UnitCI["Run Unit Tests (Puppeteer)"]
    PR --> E2ECI["Run End-to-End Visual Regression"]
    PR --> SizeCI["Run Tree-shaking & Bundle Size Tests"]
    
    LintCI --> Review["Code Review & Maintainer Checks"]
    UnitCI --> Review
    E2ECI --> Review
    SizeCI --> Review
    
    Review --> Merge["Maintainer Merge to 'dev' branch"]

    subgraph Locally
        Dev --> NpmLint["npm run lint"]
        Dev --> NpmBuild["npm run build"]
        Dev --> NpmTest["npm run test"]
        Dev --> NpmE2E["npm run test-e2e"]
        Dev --> NpmTreeshake["npm run test-treeshake"]
    end

    NpmBuild -. uses .-> Rollup["utils/build/rollup.config.js"]
    NpmTest -. runs .-> PuppeteerUnit["test/unit/puppeteer.unit.js"]
    NpmE2E -. runs .-> PuppeteerE2E["test/e2e/puppeteer.js"]
```
Sources: [package.json:44-73](), [.github/workflows/ci.yml:1-80](), [.github/workflows/read-size.yml:1-77](), [.github/workflows/report-size.yml:1-145]()

---

In summary, understanding the repository layout, build system scripts, linting rules, and contribution CI gates is critical for onboarding engineers to effectively contribute to the Three.js project. The modular organization promotes clear boundaries among the core library, add-ons, examples, documentation, and tooling, while the robust automated testing infrastructure maintains the library’s stability and quality.

---

# Page: Core Library

# Core Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/webgl_geometry_colors.html
- src/core/BufferAttribute.js
- src/core/BufferGeometry.js
- src/core/GLBufferAttribute.js
- src/core/InstancedBufferAttribute.js
- src/core/InstancedBufferGeometry.js
- src/core/InstancedInterleavedBuffer.js
- src/core/InterleavedBuffer.js
- src/core/InterleavedBufferAttribute.js
- src/core/Object3D.js
- src/loaders/ObjectLoader.js
- src/renderers/webgl/WebGLAttributes.js
- test/unit/src/core/BufferAttribute.tests.js
- test/unit/src/core/BufferGeometry.tests.js
- test/unit/src/core/InterleavedBuffer.tests.js
- test/unit/src/core/Object3D.tests.js
- test/unit/src/loaders/BufferGeometryLoader.tests.js
- test/unit/src/loaders/ObjectLoader.tests.js
- test/unit/utils/qunit-utils.js

</details>



The Core Library forms the foundation of Three.js, providing fundamental classes, constants, math primitives, and the aggregation point for the entire engine. It encompasses the scene graph architecture, geometry and material systems, texture management, event handling, and essential mathematical operations.

For information about the rendering pipeline built on top of these core classes, see [Rendering Architecture](#3). For asset loading systems that create core objects from external formats, see [Asset Pipeline](#5).

## Architecture Overview

The Core Library is organized into several interconnected subsystems that transition from abstract mathematical concepts to concrete renderable objects. The library is aggregated in `src/Three.js`, which exports the core classes from `src/Three.Core.js` and the primary renderers [src/Three.js:1-10]().

### Code Entity Space Mapping – System to Core Classes

This diagram illustrates how the main conceptual systems in Three.js correspond to key classes and files within the codebase, bridging natural language domain concepts to primary JavaScript classes.

```mermaid
graph TD
    subgraph "CoreEntityMapping"
        SceneGraph["SceneGraph"] --- Object3D["Object3D"]
        GeometrySystem["GeometrySystem"] --- BufferGeometry["BufferGeometry"]
        MaterialSystem["MaterialSystem"] --- Material["Material"]
        MathLib["MathLibrary"] --- Vector3["Vector3"]
        EventSystem["EventSystem"] --- EventDispatcher["EventDispatcher"]
        SceneRoot["SceneRoot"] --- Scene["Scene"]
    end

    Scene -->|extends| Object3D
    Object3D -->|contains| BufferGeometry
    Object3D -->|contains| Material
    Object3D -.->|extends| EventDispatcher
    
    Object3D -->|transformsWith| Vector3
```

Sources: [src/Three.js:1-10](), [src/core/Object3D.js:64-273](), [src/core/BufferGeometry.js:48-211]()

### Geometry & Material Code Mapping

This second system-to-code diagram maps the geometry and material storage domains directly to their concrete implementation classes and structural files.

```mermaid
graph TD
    subgraph "GeometryAndMaterialCodeSpace"
        GeoDomain["GeometryDataDomain"] --- BufferAttr["BufferAttribute"]
        MeshDomain["RenderableMeshDomain"] --- MeshClass["Mesh"]
        PBRDomain["PhysicallyBasedShading"] --- StandardMat["MeshStandardMaterial"]
        TexDomain["TextureSourceDomain"] --- TextureClass["Texture"]
    end

    MeshClass -->|references| BufferGeometry["BufferGeometry"]
    MeshClass -->|references| Material["Material"]
    BufferGeometry -->|contains| BufferAttr
    Material -->|linksTo| TextureClass
    StandardMat -->|extends| Material
```

Sources: [src/core/BufferAttribute.js:21-139](), [src/loaders/ObjectLoader.js:1-66]()

---

## Fundamental Class Hierarchies

Three.js builds all its 3D content atop a few fundamental class hierarchies which provide common interfaces and shared behaviors.

### EventDispatcher Pattern

At the root, `EventDispatcher` provides event management capabilities enabling classes to listen for and respond to changes. Major classes inherit from it to allow event-driven behavior.

| Class             | Purpose                      | Key Property / Event          |
|-------------------|------------------------------|-------------------------------|
| `Object3D`        | Base class for scene graph nodes  | `isObject3D`, events `added`, `removed` |
| `BufferGeometry`  | Base class for geometry data       | `isBufferGeometry`            |
| `Material`        | Base class for materials            | `isMaterial`                  |
| `Texture`         | Base class for textures             | `isTexture`                   |

These base classes implement a rich set of methods for managing event listeners and dispatching custom events, e.g., when an object is added or removed from the scene graph [src/core/Object3D.js:26-57]().

Sources: [src/core/Object3D.js:64-273](), [src/core/BufferGeometry.js:48-211]()

### Specialized Object Types Extending Object3D

`Object3D` serves as the universal node in the scene graph hierarchy and is extended by specialized classes that represent shape or functionality:

- **Mesh**: Polygonal geometry combined with material for rendering solid objects.
- **SkinnedMesh**: Mesh supporting skeleton-based animation for skinning [src/loaders/ObjectLoader.js:33-33]().
- **Line**, **LineSegments**, **LineLoop**: Represent continuous or segmented line primitives [src/loaders/ObjectLoader.js:28-30]().
- **Points**: Render points, such as particles [src/loaders/ObjectLoader.js:27-27]().
- **Sprite**: Camera-facing billboard planes useful for particles and effects [src/loaders/ObjectLoader.js:26-26]().
- **InstancedMesh**: Efficient rendering of many identical meshes using GPU instancing [src/loaders/ObjectLoader.js:24-24]().
- **BatchedMesh**: High-performance rendering of many geometries with reduced draw calls [src/loaders/ObjectLoader.js:25-25]().
- **LOD**: Level-of-detail management switching models based on camera distance [src/loaders/ObjectLoader.js:31-31]().
- **Scene**: Specialized root node holding all objects, lights, and fog [src/loaders/ObjectLoader.js:37-48]().

These classes inherit transform properties (`position`, `rotation`, `scale`) and hierarchical parenting from `Object3D`. Objects automatically update their local and world transformation matrices every frame unless explicitly disabled [src/core/Object3D.js:160-265]().

Sources: [src/core/Object3D.js:64-273](), [src/loaders/ObjectLoader.js:22-52]()

---

## Core Subsystems Overview

The Core Library is divided into several interconnected systems to manage different aspects of 3D data and processing.

### Constants & Configuration (#2.1)

A centralized constants system defines enumerations and configuration values used throughout the library, including rendering modes (`FrontSide`, `BackSide`), texture formats (`RGBAFormat`), blending (`NormalBlending`), and mapping modes (`UVMapping`) [src/loaders/ObjectLoader.js:1-18](). These constants provide a common language across rendering backends and abstraction layers.

For details, see [Constants & Configuration](#2.1).

Sources: [src/loaders/ObjectLoader.js:1-18]()

### Scene Graph & Object3D (#2.2)

Three.js organizes the 3D world via a hierarchical tree of `Object3D` instances. Each node stores local transforms (position, rotation, scale), and parent/child references, enabling complex scene graphs [src/core/Object3D.js:115-144](). Transformations propagate to produce world transforms. Event dispatching mechanisms allow nodes to respond to addition and removal events within the graph [src/core/Object3D.js:26-57]().

The `Scene` class acts as the root container managing backgrounds, environment maps, and fog. It extends `Object3D` for standard graph behaviors [src/loaders/ObjectLoader.js:37-48]().

For details, see [Scene Graph & Object3D](#2.2).

Sources: [src/core/Object3D.js:26-241](), [src/loaders/ObjectLoader.js:37-48]()

### Geometry System (#2.3)

Geometry is represented and managed primarily by `BufferGeometry`, which encapsulates vertex data stored as `BufferAttribute` instances backed by typed arrays for efficient GPU upload [src/core/BufferGeometry.js:22-132](). It supports grouping for multi-material rendering and bounding volume calculations for culling [src/core/BufferGeometry.js:154-180]().

Related classes handle interleaved buffer attributes (`InterleavedBuffer`, `InterleavedBufferAttribute`) and instancing (`InstancedBufferGeometry`, `GLBufferAttribute`) to optimize GPU usage and memory layout [src/core/BufferAttribute.js:21-139](), [src/core/GLBufferAttribute.js:1-169]().

For details, see [Geometry System](#2.3).

Sources: [src/core/BufferGeometry.js:22-211](), [src/core/BufferAttribute.js:21-139](), [src/core/GLBufferAttribute.js:1-169]()

### Material System (#2.4)

Materials define surface appearance and shading models for objects. The base `Material` class is extended by various subclasses implementing physical shading (`MeshStandardMaterial`, `MeshPhysicalMaterial`), shader-based materials (`ShaderMaterial`), and others.

Materials maintain references to `Texture` objects that encompass image data and sampler state. The system supports the new node-based material architecture for flexible shading networks.

For details, see [Material System](#2.4).

Sources: [src/loaders/ObjectLoader.js:49-56]()

### Math & Spatial Primitives (#2.5)

The extensive math library provides vector and matrix classes (`Vector2`, `Vector3`, `Vector4`, `Matrix3`, `Matrix4`), rotation representations (`Quaternion`, `Euler`), and color manipulation classes [src/core/Object3D.js:1-8]().

Spatial primitives like `Box3` (bounding boxes), `Sphere`, `Frustum`, `Ray`, and `Plane` facilitate spatial queries, culling, and collision testing [src/loaders/ObjectLoader.js:63-65]().

```mermaid
graph LR
    subgraph "MathPrimitives"
        V3["Vector3"]
        M4["Matrix4"]
        Q["Quaternion"]
        Euler["Euler"]
        ColorLib["Color"]
        BoundingVolumes["Box3 and Sphere"]
    end

    Object3D["Object3D"] -->|uses| V3
    Object3D -->|uses| Q
    Object3D -->|uses| Euler
    Object3D -->|uses| M4
    BufferGeometry["BufferGeometry"] -->|uses| BoundingVolumes
```

For details, see [Math & Spatial Primitives](#2.5).

Sources: [src/core/Object3D.js:1-8](), [src/core/BufferGeometry.js:1-6](), [src/loaders/ObjectLoader.js:63-65]()

### Cameras & Projection (#2.6)

Cameras represent viewpoints into the 3D scene and provide projection matrices for transforming world coordinates into normalized device coordinates [src/loaders/ObjectLoader.js:46-47]().

Common camera classes include `PerspectiveCamera` and `OrthographicCamera`, both extending `Object3D` [src/loaders/ObjectLoader.js:46-47](). Specialized cameras like `CubeCamera`, `StereoCamera`, and `ArrayCamera` provide additional viewing configurations.

For details, see [Cameras & Projection](#2.6).

Sources: [src/loaders/ObjectLoader.js:46-47]()

### Animation System (#2.7)

The animation subsystem enables timed interpolation and playback of property changes on objects through `AnimationMixer`, `AnimationClip`, and related classes [src/loaders/ObjectLoader.js:55-55](). It supports a variety of property types, including vectors, colors, boolean values, and quaternions. This framework integrates morph targets and skinning for skeletal animations [src/loaders/ObjectLoader.js:33-33]().

For details, see [Animation System](#2.7).

Sources: [src/loaders/ObjectLoader.js:33-33](), [src/loaders/ObjectLoader.js:55-55]()

---

## Core Systems Links

- **[Constants & Configuration](#2.1)** — Document the `constants.js` system defining enumerations for rendering behaviors and formats [src/loaders/ObjectLoader.js:1-18]().
- **[Scene Graph & Object3D](#2.2)** — Explain the hierarchy, transformation system, and `Object3D` base behaviors [src/core/Object3D.js:64-273]().
- **[Geometry System](#2.3)** — Detail `BufferGeometry`, `BufferAttribute`, and typed array configurations [src/core/BufferGeometry.js:48-211]().
- **[Material System](#2.4)** — Cover `Material` base class, physical shaders, and textures [src/loaders/ObjectLoader.js:49-56]().
- **[Math & Spatial Primitives](#2.5)** — Document the math library, vector/matrix classes, and bounding volumes [src/core/Object3D.js:1-8]().
- **[Cameras & Projection](#2.6)** — Document camera types and projection matrices [src/loaders/ObjectLoader.js:46-47]().
- **[Animation System](#2.7)** — Explain clips, mixers, and skeletal/morph animation pipelines [src/loaders/ObjectLoader.js:33-55]().

Sources: [src/Three.js:1-10](), [src/core/Object3D.js:64-273](), [src/core/BufferGeometry.js:48-211]()

---

# Page: Constants & Configuration

# Constants & Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/sw.js
- examples/jsm/libs/zstddec.module.js
- examples/jsm/loaders/KTX2Loader.js
- examples/screenshots/webgpu_loader_texture_ktx2.jpg
- examples/textures/ktx2/2d_r11g11b10_linear.ktx2
- examples/textures/ktx2/2d_rgb9e5_linear.ktx2
- examples/textures/ktx2/2d_rgba16unorm_linear.ktx2
- examples/textures/ktx2/2d_uastc_hdr4x4.ktx2
- examples/webgl_loader_texture_ktx2.html
- examples/webgpu_loader_texture_ktx2.html
- package-lock.json
- package.json
- src/Three.Legacy.js
- src/Three.WebGPU.Nodes.js
- src/Three.WebGPU.js
- src/Three.js
- src/constants.js
- src/extras/TextureUtils.js
- src/nodes/geometry/RangeNode.js
- src/nodes/pmrem/PMREMNode.js
- src/renderers/webgl-fallback/utils/WebGLUtils.js
- src/renderers/webgl/WebGLUtils.js
- src/scenes/Fog.js
- src/scenes/FogExp2.js
- src/scenes/Scene.js
- test/unit/src/constants.tests.js
- test/unit/three.source.unit.js
- utils/build/rollup.config.js

</details>



This page documents the `constants.js` system in Three.js, defining enumerations and configuration values that standardize rendering behaviors, blending modes, texture formats, color spaces, input interactions, and other critical settings used consistently throughout the library. This centralization assures that all systems—rendering, materials, shaders, textures, input handling, etc.—reference a single source of truth for these values.

For details on how these constants are built and distributed across build targets, see [1.1 Build System & Distribution]().

---

## Purpose and Organization

Three.js stores its global enumerated constants in a unified module `src/constants.js`. This export module declares numeric and symbolic constants used as configuration flags and parameters everywhere in the codebase. These constants cover domains including rendering options, face culling, blending, depth test functions, shadow mapping, texture formats, and input device codes.

The benefits of centralizing constants include:

- Ensuring consistency of configured values across modules.
- Avoiding magic numbers or duplicated literals scattered throughout.
- Improving maintainability and developer ergonomics.
- Enabling clear documentation and discoverability.

To help developers navigate, the constants are arranged in logical groups by domain within the file.

Sources: `[src/constants.js:1-1774]()`


---

## Constant Categories

The constants are logically grouped by their usage contexts as follows:

Diagram: Constant Categories and Subsystems
```mermaid
graph TB
    Constants["src/constants.js"]

    Constants --> Rendering["Rendering & Culling"]
    Constants --> Blending["Blending Modes & Equations"]
    Constants --> Depth["Depth Testing & Functions"]
    Constants --> Shadows["Shadow Map Types"]
    Constants --> Textures["Texture Mapping & Filtering"]
    Constants --> TextureFormats["Texture Formats & Types"]
    Constants --> Materials["Material-Related"]
    Constants --> Animation["Animation Loop & Interpolation"]
    Constants --> Input["Input Device Mappings"]
    Constants --> ColorSpace["Color Spaces & Transfers"]
    Constants --> Geometry["Geometry Draw Modes"]
    Constants --> CoordinateSystem["Coordinate Systems"]

    Rendering --> Culling["Face Culling"]
    Rendering --> SideRendering["Face Sides"]

    Blending --> BlendModes["Blending Modes"]
    Blending --> BlendEquations["Blend Equations"]
    Blending --> BlendFactors["Blend Factors"]

    Depth --> DepthFuncs["Depth Functions"]

    Textures --> TextureMapping["Texture Mappings"]
    Textures --> TextureWrapping["Texture Wrapping Modes"]
    Textures --> TextureFiltering["Texture Filtering Modes"]

    TextureFormats --> DataTypes["Data Types for Textures"]

    Animation --> LoopModes["Animation Loop Modes"]
    Animation --> InterpolationModes["Interpolation Types"]
    Animation --> AnimationBlendModes["Animation Blend Modes"]

    Input --> MouseButtons["Mouse Buttons & Actions"]
    Input --> TouchActions["Touch Interaction Types"]
```

Sources: `[src/constants.js:1-1774]()`


---

## Version and Input Constants

These define the current library revision and input device identifiers used in control systems such as `OrbitControls` and other interaction modules.

| Constant | Type | Value | Purpose |
|---------|------|--------|---------|
| `REVISION` | string | `'187dev'` | Development version identifier used for diagnostics, logs, and runtime versioning. |
| `MOUSE` | object | `{LEFT:0, MIDDLE:1, RIGHT:2, ROTATE:0, DOLLY:1, PAN:2}` | Standard mouse button codes and semantic interaction mapping for rotation, zoom (dolly), and panning actions. |
| `TOUCH` | object | `{ROTATE:0, PAN:1, DOLLY_PAN:2, DOLLY_ROTATE:3}` | Touch gesture codes representing different combined interactions in touch controls. |

These constants enable consistent interpretation of user input events.

Sources: `[src/constants.js:1-18]()`


---

## Face Culling and Rendering Sides

Face culling controls which triangle faces are rendered, based on their orientation relative to the camera. This is critical for both performance and correct visual rendering.

| Constant | Value | Description |
|----------|-------|-------------|
| `CullFaceNone` | 0 | Disables face culling; both front and back faces are drawn. |
| `CullFaceBack` | 1 | Back faces are culled; only front faces are rendered (default behavior). |
| `CullFaceFront` | 2 | Front faces are culled; only back faces are rendered. |
| `CullFaceFrontBack` | 3 | Both front and back faces are culled; effectively disables rendering of these faces. |

Three.js materials also specify which face sides to render using these constants:

| Constant  | Value | Description |
|-----------|-------|-------------|
| `FrontSide` | 0 | Render only front faces (default for most materials). |
| `BackSide` | 1 | Render only back faces. |
| `DoubleSide` | 2 | Render both front and back faces, disabling culling. |

These constants integrate into the rendering pipeline, influencing GPU state and shader behavior (`Material.side`). 

Sources: `[src/constants.js:25-108](), [src/materials/Material.js:1-25]()`


---

## Shadow Mapping Constants

Shadow mapping requires configuration of different filtering and shadow map quality algorithms:

| Constant | Value | Description |
|----------|-------|-------------|
| `BasicShadowMap` | 0 | Unfiltered shadow map; fastest but lowest quality shadows. |
| `PCFShadowMap` | 1 | Percentage-Closer Filtering (PCF) soft shadows (default). |
| `PCFSoftShadowMap` | 2 | Legacy PCF soft shadow variant; deprecated as of r186, replaced by `PCFShadowMap`. |
| `VSMShadowMap` | 3 | Variance Shadow Mapping (VSM); allows soft shadows with self-shadowing support.|

These constants inform the shadow map rendering algorithms in `WebGLShadowMap` and material shadow interaction.

Sources: `[src/constants.js:51-85]()`


---

## Blending System

Blending defines how a new pixel color generated by a fragment shader is combined with the existing framebuffer content. This affects opacity, transparency, and advanced material effects.

### Blending Modes

| Constant | Value | Description |
|----------|-------|-------------|
| `NoBlending` | 0 | Disable blending; fragments overwrite the destination directly. |
| `NormalBlending` | 1 | Standard alpha blending. |
| `AdditiveBlending` | 2 | Additive blend mode: source colors added to destination colors. |
| `SubtractiveBlending` | 3 | Subtract source color from destination color. |
| `MultiplyBlending` | 4 | Multiply source and destination colors. |
| `CustomBlending` | 5 | Use custom blending equations and source/destination factors. |
| `MaterialBlending` | 6 | Internal material blending mode. |

### Blending Equations

| Constant | Value | Description |
|----------|-------|-------------|
| `AddEquation` | 100 | Blend equation: source + destination. |
| `SubtractEquation` | 101 | Blend equation: source - destination. |
| `ReverseSubtractEquation` | 102 | Blend equation: destination - source. |
| `MinEquation` | 103 | Take minimum of source and destination. |
| `MaxEquation` | 104 | Take maximum of source and destination. |

### Blending Factors

| Constant | Value | Description |
|----------|-------|-------------|
| `ZeroFactor` | 200 | Multiply by zero (transparent). |
| `OneFactor` | 201 | Multiply by one (identity). |
| `SrcColorFactor` | 202 | Multiply by source color. |
| `OneMinusSrcColorFactor` | 203 | Multiply by (1 - source color). |
| `SrcAlphaFactor` | 204 | Multiply by source alpha. |
| `OneMinusSrcAlphaFactor` | 205 | Multiply by (1 - source alpha). |
| `DstAlphaFactor` | 206 | Multiply by destination alpha. |
| `OneMinusDstAlphaFactor` | 207 | Multiply by (1 - destination alpha). |
| `DstColorFactor` | 208 | Multiply by destination color. |
| `OneMinusDstColorFactor` | 209 | Multiply by (1 - destination color). |
| `SrcAlphaSaturateFactor` | 210 | RGB by min(src alpha, 1 - dst alpha), alpha = 1. |
| `ConstantColorFactor` | 211 | Multiply by a constant color. |
| `OneMinusConstantColorFactor` | 212 | Multiply by (1 - constant color). |
| `ConstantAlphaFactor` | 213 | Multiply by constant alpha. |
| `OneMinusConstantAlphaFactor` | 214 | Multiply by (1 - constant alpha). |

Materials declare blending with these constants (e.g., `Material.blending`, `Material.blendEquation`) and the renderer translates them to WebGL state.

Sources: `[src/constants.js:109-326]()`


---

## Depth Testing Constants

Depth testing controls whether a pixel should be drawn based on its depth values relative to the current framebuffer content. It is crucial for proper occlusion.

| Constant | Value | Condition |
|----------|-------|-----------|
| `NeverDepth` | 0 | Never pass the depth test; pixel is discarded. |
| `AlwaysDepth` | 1 | Always passes the depth test; pixel is drawn regardless. |
| `LessDepth` | 2 | Pass if fragment depth < existing depth. |
| `LessEqualDepth` | 3 | Pass if fragment depth ≤ existing depth. (Default) |
| `EqualDepth` | 4 | Pass if fragment depth == existing depth. |
| `GreaterEqualDepth` | 5 | Pass if fragment depth ≥ existing depth. |
| `GreaterDepth` | 6 | Pass if fragment depth > existing depth. |
| `NotEqualDepth` | 7 | Pass if fragment depth != existing depth. |

Depth functions are configured on the GPU via state changes, typically driven by `Material.depthFunc`.

Sources: `[src/constants.js:328-390]()`


---

## Coordinate Systems

Three.js supports multiple coordinate system conventions for different rendering backends:

| Constant | Value | Description |
|----------|-------|-------------|
| `WebGLCoordinateSystem` | 2000 | Standard WebGL coordinate system: right-handed, Y-up, Z-out of screen. |
| `WebGPUCoordinateSystem` | 2001 | WebGPU coordinate system: right-handed, Y-up, but clip space with Y-down (different from WebGL). |

These constants are used to abstract coordinate system differences in the renderer and shader code.

Sources: `[src/constants.js:1335-1339]()`


---

## Data Flow and Usage in the Rendering Pipeline

Constants serve as foundational flags and codes that propagate through core rendering modules, configuring GPU pipeline states, shader programs, material behaviors, and texture handling.

Diagram: Constants Data Flow to Code Entities
```mermaid
graph TD
    ConstantsModule["src/constants.js"]
    WebGLRenderer["src/renderers/WebGLRenderer.js"]
    WebGLTextures["src/renderers/webgl/WebGLTextures.js"]
    WebGLProgram["src/renderers/webgl/WebGLProgram.js"]
    WebGLPrograms["src/renderers/webgl/WebGLPrograms.js"]
    WebGLState["src/renderers/webgl/WebGLState.js"]
    Material["src/materials/Material.js"]

    ConstantsModule -->|"imports REVISION, FrontSide, UnsignedByteType"| WebGLRenderer
    ConstantsModule -->|"imports texture filters and formats"| WebGLTextures
    ConstantsModule -->|"imports tone mapping & color space"| WebGLProgram
    ConstantsModule -->|"imports blending and format constants"| WebGLPrograms
    ConstantsModule -->|"imports depth testing, culling, blending"| WebGLState
    ConstantsModule -->|"imports default side and blending"| Material

    WebGLRenderer -->|"calls WebGLState methods"| WebGLState
    WebGLTextures -->|"maps constants for gl.texImage2D"| NativeTexture["WebGLTexture"]
    WebGLProgram -->|"injects #defines into shaders"| ShaderPrograms["CompiledShaderPrograms"]
    WebGLPrograms -->|"manages shader selection"| WebGLProgram
    WebGLState -->|"wraps gl.* calls"| GLContext["WebGLRenderingContext"]
    Material -->|"consumed by"| WebGLPrograms
```

- `WebGLRenderer` imports constants and uses them to set up rendering configurations.
- `WebGLTextures` uses constants for texture filtering modes and internal formats.
- `WebGLProgram` includes constants for defining shader macros and encoding functions.
- `WebGLPrograms` manages shaders, using constants to decide permutations.
- `WebGLState` reflects constants through WebGL state settings (blend modes, depth test funcs).
- `Material` defines default constants, e.g., `side`, `blending`, blending factors, etc.

Sources:  
`[src/constants.js:1-1775]`,  
`[src/renderers/webgl/WebGLTextures.js:1-6]`,  
`[src/renderers/webgl/WebGLProgram.js:1-5]`,  
`[src/renderers/webgl/WebGLPrograms.js:1-9]`,  
`[src/materials/Material.js:1-3]()`


---

## Distribution Through the Build System

The constants module (`src/constants.js`) is integrated into all Three.js build variants via the Rollup build system (`utils/build/rollup.config.js`). This allows the constants to be uniformly available across ESM, WebGPU, CommonJS, and TSL builds.

Diagram: Build Distribution of Constants
```mermaid
graph TD
    SRC["src/constants.js"]
    ROLLUP["utils/build/rollup.config.js"]

    ROLLUP --> CORE["src/Three.Core.js"]
    CORE --> MODULE["build/three.module.js"]
    CORE --> WEBGPU["build/three.webgpu.js"]
    CORE --> CJS["build/three.cjs"]
    CORE --> TSL["build/three.tsl.js"]

    MODULE --> NPM["npm package distribution"]
    WEBGPU --> NPM
    CJS --> NPM
    TSL --> NPM

    NPM --> ImportESM["import * as THREE from 'three'"]
    NPM --> RequireCJS["require('three')"]
    NPM --> ImportWebGPU["import 'three/webgpu'"]
    NPM --> ImportTSL["import 'three/tsl'"]
```

This setup guarantees that constants remain synchronized across different runtime environments and usage patterns.

Sources:  
`[src/constants.js:1-1775]`,  
`[utils/build/rollup.config.js:65-106]`,  
`[package.json:8-20]()`


---

# Summary

The constants and configuration system centralized in `src/constants.js` forms a foundational backbone for Three.js. It rigorously defines enumerations for rendering states, texture management, blending operations, input interaction, and more. This ensures consistent semantics and numerical values library-wide.

Key components rely on these constants for configuring the GPU pipeline and rendering behavior. The constants are seamlessly distributed to all builds, enabling uniform API usage across environments.

Sources:  
`[src/constants.js:1-1774]()`

---

# Page: Scene Graph & Object3D

# Scene Graph & Object3D

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/sw.js
- examples/webgl_geometry_colors.html
- package-lock.json
- package.json
- src/Three.Legacy.js
- src/Three.WebGPU.Nodes.js
- src/Three.WebGPU.js
- src/Three.js
- src/constants.js
- src/core/BufferAttribute.js
- src/core/BufferGeometry.js
- src/core/GLBufferAttribute.js
- src/core/InstancedBufferAttribute.js
- src/core/InstancedBufferGeometry.js
- src/core/InstancedInterleavedBuffer.js
- src/core/InterleavedBuffer.js
- src/core/InterleavedBufferAttribute.js
- src/core/Object3D.js
- src/extras/core/Curve.js
- src/loaders/ObjectLoader.js
- src/objects/Bone.js
- src/objects/Group.js
- src/objects/InstancedMesh.js
- src/objects/LOD.js
- src/objects/Line.js
- src/objects/LineLoop.js
- src/objects/LineSegments.js
- src/objects/Mesh.js
- src/objects/Points.js
- src/objects/Skeleton.js
- src/objects/SkinnedMesh.js
- src/objects/Sprite.js
- src/renderers/webgl/WebGLAttributes.js
- src/scenes/Fog.js
- src/scenes/FogExp2.js
- src/scenes/Scene.js
- test/unit/src/core/BufferAttribute.tests.js
- test/unit/src/core/BufferGeometry.tests.js
- test/unit/src/core/InterleavedBuffer.tests.js
- test/unit/src/core/Object3D.tests.js
- test/unit/src/loaders/BufferGeometryLoader.tests.js
- test/unit/src/loaders/ObjectLoader.tests.js
- test/unit/three.source.unit.js
- test/unit/utils/qunit-utils.js
- utils/build/rollup.config.js

</details>



## Purpose and Scope

This document covers the design and implementation of the Three.js scene graph system, with a detailed focus on the `Object3D` base class (`src/core/Object3D.js`). The scene graph organizes 3D objects into a hierarchical tree, enabling inheritance of transformations and efficient scene traversal. All objects in Three.js — including meshes, lights, cameras, and groups — extend from `Object3D`.

We explain the transformation system with separate Translation, Rotation, and Scale (TRS) components, parent-child relationships, and lifecycle events integrated via `EventDispatcher` (`src/core/EventDispatcher.js`). Specializations such as the `Scene` (`src/scenes/Scene.js`) and `Fog` (`src/scenes/Fog.js`) classes, Level of Detail (`LOD`) (`src/objects/LOD.js`), skeletal animation classes (`Skeleton`, `Bone`, `SkinnedMesh`), and specialized renderable objects (`Mesh`, `InstancedMesh`, `Points`, `Line`, `Sprite`) are described, detailing how scene objects are organized and managed.

Sources: [src/core/Object3D.js:1-1709]()

---

## Object3D Base Class

The `Object3D` class (`src/core/Object3D.js`) is the fundamental building block for most scene graph entities in Three.js. It extends `EventDispatcher` to incorporate event handling capabilities, which are crucial for reacting to scene graph mutations.

### Core Properties

| Property | Type | Description |
|---|---|---|
| `id` | `number` | Unique auto-incremented identifier, immutable for the instance [src/core/Object3D.js:83-89]() |
| `uuid` | `string` | Universally unique identifier (GUID) generated via `generateUUID()` function [src/core/Object3D.js:91-97]() |
| `name` | `string` | Human-readable identifier used for searching and debugging [src/core/Object3D.js:99-104]() |
| `type` | `string` | Class type string for serialization/discrimination (defaults to `"Object3D"`) [src/core/Object3D.js:106-113]() |
| `parent` | `Object3D \| null` | Reference to the parent node in the scene graph hierarchy [src/core/Object3D.js:115-121]() |
| `children` | `Array<Object3D>` | Child nodes array, allowing n-ary tree construction [src/core/Object3D.js:123-128]() |

### Transformation: TRS Components and Matrices

The transformation of an `Object3D` is maintained using separate Translation, Rotation, and Scale components, which are then composed into local and world transform matrices.

| Property | Type | Description |
|---|---|---|
| `position` | `Vector3` | Local translation vector relative to the parent coordinate system [src/core/Object3D.js:161-172]() |
| `rotation` | `Euler` | Local rotation stored as Euler angles (in radians), with change synchronization to `quaternion` [src/core/Object3D.js:174-184]() |
| `quaternion` | `Quaternion` | Local rotation as a quaternion, synchronized with `rotation` [src/core/Object3D.js:186-195]() |
| `scale` | `Vector3` | Local scale factors for x, y, and z [src/core/Object3D.js:197-207]() |
| `matrix` | `Matrix4` | Local transformation matrix obtained by composing position, quaternion, and scale [src/core/Object3D.js:228-234]() |
| `matrixWorld` | `Matrix4` | Global transformation matrix that includes the transforms of all ancestors [src/core/Object3D.js:236-242]() |
| `modelViewMatrix` | `Matrix4` | Transformation from model space to camera view space (used in rendering) [src/core/Object3D.js:209-216]() |
| `normalMatrix` | `Matrix3` | Matrix for transforming normals, derived from `modelViewMatrix` [src/core/Object3D.js:218-225]() |

To keep `rotation` and `quaternion` consistent, `Object3D` sets up listeners:

- Changes to `rotation` update the `quaternion` under the hood.
- Changes to `quaternion` update the `rotation` accordingly.

This bi-directional synchronization (via `_onChange` hooks) ensures use of whichever rotation representation is convenient without desynchronization.

Flags controlling matrix updates:

| Property | Default | Description |
|---|---|---|
| `matrixAutoUpdate` | `true` | When `true`, local matrix (`matrix`) is automatically recomputed from TRS every frame; otherwise `updateMatrix()` must be called explicitly [src/core/Object3D.js:244-253]() |
| `matrixWorldAutoUpdate` | `true` | When `true`, `matrixWorld` is updated from parent's world matrix and local matrix automatically every frame [src/core/Object3D.js:255-263]() |
| `matrixWorldNeedsUpdate` | `false` | When set `true`, ensures world matrix recomputation on the next update pass [src/core/Object3D.js:265-273]() |

Sources: [src/core/Object3D.js:64-275]()

---

## EventDispatcher Integration

`Object3D` inherits from `EventDispatcher` and integrates important hierarchical lifecycle events.

Predefined event objects reused internally include:

| Event Type | Dispatched On | Purpose |
|---|---|---|
| `added` | Child `Object3D` | Fired when the object is added to a parent [src/core/Object3D.js:27-31]() |
| `removed` | Child `Object3D` | Fired when the object is removed from a parent [src/core/Object3D.js:33-40]() |
| `childadded` | Parent `Object3D` | Fired on parent when a child is added [src/core/Object3D.js:42-48]() |
| `childremoved` | Parent `Object3D` | Fired on parent when a child is removed [src/core/Object3D.js:50-57]() |

These events are dispatched from the `add()` and `remove()` methods to update downstream systems such as the renderer, scene manager, or editor UI.

Sources: [src/core/Object3D.js:27-57]()

---

## Scene Graph Hierarchy and Management

The scene graph is a tree-like structure of `Object3D` instances, where each object has zero or one parent and zero or more children.

### Key Hierarchy Management Methods

| Method | Description |
|---|---|
| `add(...objects)` | Adds one or more children to this object. Removes them from any previous parent if necessary, updates parent references, and dispatches add events [src/core/Object3D.js:746-810]() |
| `remove(...objects)` | Removes one or more children from this object, clears parent reference and dispatches remove events [src/core/Object3D.js:812-850]() |
| `removeFromParent()` | Helper to remove this object from its parent if it has one [src/core/Object3D.js:852-861]() |
| `attach(object)` | Adds the specified object while maintaining its *world* transformation. Adjusts local transform to offset parent's transform [src/core/Object3D.js:863-908]() |

### Scene Graph Hierarchy - Entity Relationship Diagram

Title: Scene Graph Hierarchy Entities

```mermaid
graph TD
    subgraph ApplicationLevel["Application Level"]
        UserCode["User_Application_Code"]
    end

    subgraph ThreeJSSceneGraph["Three.js Scene Graph"]
        Scene["Scene"]
        Parent["Object3D_Parent"]
        Child["Object3D_Child"]

        UserCode -->|"add()"| Scene
        Scene -->|"children[]"| Parent
        Parent -->|"children[]"| Child
        Child -->|"parent"| Parent

        Parent -.->|dispatch| AddedEvent["_addedEvent"]
        Parent -.->|dispatch| ChildAddedEvent["_childaddedEvent"]
    end
```

Sources: [src/core/Object3D.js:746-908](), [src/scenes/Scene.js:1-165]()

---

## Transformation System Implementation

Three.js uses lazy evaluation for matrix computations. The TRS components (`position`, `quaternion`, and `scale`) define the local transform. These are composed into the local matrix (`matrix`) and then combined with parent transforms into the world matrix (`matrixWorld`).

### TRS to MatrixWorld Computation Flow

Title: TRS to MatrixWorld Computation Flow

```mermaid
graph TB
    subgraph LocalTransformComponents["Local Transform Components"]
        Position["position_Vector3"]
        Quaternion["quaternion_Quaternion"]
        Scale["scale_Vector3"]
    end

    subgraph LocalMatrixUpdate["Local Matrix Update"]
        Compose["updateMatrix()"]
        LocalMatrix["matrix_Matrix4"]
    end

    subgraph WorldMatrixUpdate["World Matrix Update"]
        ParentWorldMatrix["parent.matrixWorld_Matrix4"]
        Multiply["updateMatrixWorld(force)"]
        WorldMatrix["matrixWorld_Matrix4"]
    end

    Position --> Compose
    Quaternion --> Compose
    Scale --> Compose
    Compose --> LocalMatrix

    ParentWorldMatrix --> Multiply
    LocalMatrix --> Multiply
    Multiply --> WorldMatrix
```

### Important Methods

- **`updateMatrix()`** [src/core/Object3D.js:694-712]()
  - Composes the local transformation matrix from `position`, `quaternion`, and `scale`.
  - Sets `this.matrixWorldNeedsUpdate = true`.
  - Called automatically each frame if `matrixAutoUpdate` is `true`.

- **`updateMatrixWorld(force)`** [src/core/Object3D.js:1133-1185]()
  - If `matrixAutoUpdate` is `true`, calls `updateMatrix()`.
  - Updates `matrixWorld` by combining parent world matrix and local matrix.
  - Propagates update recursively to children.

- **`lookAt(target)`** [src/core/Object3D.js:1340-1375]()
  - Orients the object so that it faces the target world position using the `up` vector and updates the `quaternion`.

Sources: [src/core/Object3D.js:694-734](), [src/core/Object3D.js:1133-1203]()

---

## Scene and Fog Classes

### Scene

The `Scene` class (`src/scenes/Scene.js`) extends `Object3D` and acts as the root node for scene graph organization. It adds properties related to rendering environment and background.

Key configurable properties include:

| Property | Type | Description |
|---|---|---|
| `background` | `Color \| Texture \| null` | Defines the scene background (color, texture, or cube texture) [src/scenes/Scene.js:31-40]() |
| `environment` | `Texture \| null` | Environment map applied to physical materials for reflections [src/scenes/Scene.js:42-50]() |
| `fog` | `Fog \| FogExp2 \| null` | Fog instance describing atmospheric effects affecting all objects [src/scenes/Scene.js:52-59]() |
| `overrideMaterial` | `Material \| null` | Force override of all objects’ materials, useful for debugging or special effects [src/scenes/Scene.js:107-113]() |
| `backgroundBlurriness` | `number` | Controls background blur, applied to environment maps [src/scenes/Scene.js:62-69]() |
| `backgroundIntensity` | `number` | Attenuates background color intensity [src/scenes/Scene.js:71-77]() |
| `environmentIntensity` | `number` | Attenuates environment map intensity [src/scenes/Scene.js:88-95]() |

### Fog Classes

Two fog types allow atmospheric depth effects:

- **Fog** (`src/scenes/Fog.js`): Linear fog specified by `color`, `near`, and `far` distances.
- **FogExp2** (`src/scenes/FogExp2.js`): Exponential squared fog defined by `color` and `density`.

Sources: [src/scenes/Scene.js:10-165](), [src/scenes/Fog.js:1-96](), [src/scenes/FogExp2.js:1-60]()

---

## Specialized Scene Objects & Component Classes

Several scene objects extend `Object3D` for different roles in rendering and animation.

### Mesh & InstancedMesh

- **`Mesh`** (`src/objects/Mesh.js`): Polygonal objects combining a `BufferGeometry` and a `Material`. Supports morph targets via `morphTargetDictionary` and influence weights [src/objects/Mesh.js:39-108]().
- **`InstancedMesh`** (`src/objects/InstancedMesh.js`): Extends `Mesh` to render multiple instances of the same geometry/material efficiently using `instanceMatrix` [src/objects/InstancedMesh.js:28-108]().

### SkinnedMesh, Skeleton, & Bone

- **`Bone`** (`src/objects/Bone.js`): Specialized `Object3D` representing joints in skeletal animation.
- **`Skeleton`** (`src/objects/Skeleton.js`): Manages arrays of bones and their inverse bind matrices [src/objects/Skeleton.js:37-84]().
- **`SkinnedMesh`** (`src/objects/SkinnedMesh.js`): Extends `Mesh`, binding the mesh to a `Skeleton` for vertex deformation [src/objects/SkinnedMesh.js:38-101]().

### LOD (Level of Detail)

- **`LOD`** (`src/objects/LOD.js`): Manages levels of detail for objects, switching between different child objects based on camera distance [src/objects/LOD.js:33-85]().

### Points, Line, & Sprite

- **`Points`** (`src/objects/Points.js`): Renders point clouds [src/objects/Points.js:19-56]().
- **`Line`, `LineSegments`, `LineLoop`** (`src/objects/Line.js`): Render polylines and segments [src/objects/Line.js:41-78]().
- **`Sprite`** (`src/objects/Sprite.js`): Represents 2D planes always facing the camera [src/objects/Sprite.js:47-121]().

Sources: [src/objects/Mesh.js:39-108](), [src/objects/InstancedMesh.js:28-108](), [src/objects/SkinnedMesh.js:38-101](), [src/objects/Skeleton.js:37-84](), [src/objects/LOD.js:33-85](), [src/objects/Points.js:19-56](), [src/objects/Line.js:41-78](), [src/objects/Sprite.js:47-121]()

---

## Traversal and Scene Graph Querying

The `Object3D` class provides comprehensive traversal and query methods useful for scene management, picking, and editor tools.

| Method | Description |
|---|---|
| `traverse(callback)` | Depth-first traversal. Calls `callback(object)` on this and all descendants recursively [src/core/Object3D.js:917-935]() |
| `traverseVisible(callback)` | Like `traverse()`, but skips objects whose `.visible === false` [src/core/Object3D.js:937-955]() |
| `getObjectById(id)` | Returns the first object in the subgraph with matching `id` [src/core/Object3D.js:1010-1030]() |
| `getObjectByName(name)` | Returns the first object in the subgraph with matching `name` [src/core/Object3D.js:1032-1052]() |

Sources: [src/core/Object3D.js:917-1106]()

---

## Summary Diagram: Key Classes and Their Relationships

Title: Scene Graph Class Inheritance and Composition

```mermaid
graph TD
    subgraph Core3DObjects["Core 3D Objects"]
        Obj3D["Object3D"]
        Mesh["Mesh"]
        Sprite["Sprite"]
        SkinnedMesh["SkinnedMesh"]
        Line["Line"]
        LOD["LOD"]
        Points["Points"]
        Bone["Bone"]
        InstancedMesh["InstancedMesh"]
    end

    subgraph SceneAndEffects["Scene and Effects"]
        Scene["Scene"]
        Fog["Fog"]
        FogExp2["FogExp2"]
    end

    subgraph InheritanceHierarchy["Inheritance Hierarchy"]
        Mesh -->|extends| Obj3D
        Sprite -->|extends| Obj3D
        SkinnedMesh -->|extends| Mesh
        Line -->|extends| Obj3D
        LOD -->|extends| Obj3D
        Points -->|extends| Obj3D
        Bone -->|extends| Obj3D
        InstancedMesh -->|extends| Mesh
        Scene -->|extends| Obj3D
    end

    subgraph Composition["Composition"]
        Scene --- Fog
        Scene --- FogExp2
        Scene --- Obj3D
    end
```

Sources: [src/core/Object3D.js:1-275](), [src/scenes/Scene.js:10-165](), [src/scenes/Fog.js:1-96](), [src/objects/Mesh.js:39-40](), [src/objects/Sprite.js:47-47](), [src/objects/SkinnedMesh.js:38-38](), [src/objects/Line.js:41-41](), [src/objects/LOD.js:33-33](), [src/objects/Points.js:19-19]()

---

# Page: Geometry System

# Geometry System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/libs/mikktspace.README.md
- examples/jsm/libs/mikktspace.module.js
- examples/jsm/utils/BufferGeometryUtils.js
- examples/jsm/utils/ColorUtils.js
- examples/jsm/utils/SortUtils.js
- examples/screenshots/webgl_buffergeometry_glbufferattribute.jpg
- examples/screenshots/webgl_mesh_batch.jpg
- examples/webgl_buffergeometry_glbufferattribute.html
- examples/webgl_geometry_colors.html
- examples/webgl_mesh_batch.html
- src/core/BufferAttribute.js
- src/core/BufferGeometry.js
- src/core/GLBufferAttribute.js
- src/core/InstancedBufferAttribute.js
- src/core/InstancedBufferGeometry.js
- src/core/InstancedInterleavedBuffer.js
- src/core/InterleavedBuffer.js
- src/core/InterleavedBufferAttribute.js
- src/core/Object3D.js
- src/geometries/CircleGeometry.js
- src/geometries/ConeGeometry.js
- src/geometries/CylinderGeometry.js
- src/geometries/DodecahedronGeometry.js
- src/geometries/EdgesGeometry.js
- src/geometries/ExtrudeGeometry.js
- src/geometries/IcosahedronGeometry.js
- src/geometries/LatheGeometry.js
- src/geometries/OctahedronGeometry.js
- src/geometries/PlaneGeometry.js
- src/geometries/PolyhedronGeometry.js
- src/geometries/RingGeometry.js
- src/geometries/ShapeGeometry.js
- src/geometries/SphereGeometry.js
- src/geometries/TorusGeometry.js
- src/geometries/TorusKnotGeometry.js
- src/geometries/TubeGeometry.js
- src/geometries/WireframeGeometry.js
- src/loaders/ObjectLoader.js
- src/objects/BatchedMesh.js
- src/renderers/shaders/ShaderChunk/batching_pars_vertex.glsl.js
- src/renderers/shaders/ShaderChunk/batching_vertex.glsl.js
- src/renderers/shaders/ShaderChunk/color_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/color_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/color_pars_vertex.glsl.js
- src/renderers/shaders/ShaderChunk/color_vertex.glsl.js
- src/renderers/webgl-fallback/WebGLBufferRenderer.js
- src/renderers/webgl/WebGLAttributes.js
- src/renderers/webgl/WebGLBindingStates.js
- src/renderers/webgl/WebGLBufferRenderer.js
- src/renderers/webgl/WebGLIndexedBufferRenderer.js
- src/renderers/webgl/WebGLObjects.js
- test/unit/README.md
- test/unit/UnitTests.html
- test/unit/UnitTestsAddons.html
- test/unit/addons/curves/NURBSCurve.tests.js
- test/unit/addons/exporters/USDZExporter.tests.js
- test/unit/addons/loaders/FBXLoader.tests.js
- test/unit/addons/math/ColorSpaces.tests.js
- test/unit/addons/utils/BufferGeometryUtils.tests.js
- test/unit/addons/utils/ColorUtils.tests.js
- test/unit/src/core/BufferAttribute.tests.js
- test/unit/src/core/BufferGeometry.tests.js
- test/unit/src/core/GLBufferAttribute.tests.js
- test/unit/src/core/InterleavedBuffer.tests.js
- test/unit/src/core/Object3D.tests.js
- test/unit/src/geometries/EdgesGeometry.tests.js
- test/unit/src/loaders/BufferGeometryLoader.tests.js
- test/unit/src/loaders/ObjectLoader.tests.js
- test/unit/utils/qunit-utils.js

</details>



This page details the geometry subsystem of Three.js (`[src/core/BufferGeometry.js:48-211]()`, `[src/core/BufferAttribute.js:21-139]()`, `[src/core/InterleavedBuffer.js:10-140]()`, `[src/core/InterleavedBufferAttribute.js:13-210]`), which manages vertex data storage, CPU-to-GPU data flow, hardware instancing, multi-draw batching, procedural geometry generation, curves, and geometry utilities.

---

## Core Architecture & BufferGeometry

Three.js abstracts low-level WebGL/WebGPU vertex buffers into high-level JavaScript objects. The engine no longer retains polygonal face or edge objects at runtime; instead, it operates on flat typed arrays grouped into attributes within a `BufferGeometry` object—a central class representing mesh, line, or point geometry.

`BufferGeometry` organizes vertex data by storing attributes such as vertex positions, normals, colors, UVs, and optionally indices for indexed rendering. Indexed geometries reuse vertices by index buffers, reducing data duplication and GPU memory usage. Morph target attributes enable vertex animations by storing alternate vertex positions or normals.

```mermaid
classDiagram
    class EventDispatcher {
    }
    class BufferGeometry {
        +number id
        +string uuid
        +BufferAttribute index
        +BufferAttribute indirect
        +Object attributes
        +Object morphAttributes
        +Array groups
        +Box3 boundingBox
        +Sphere boundingSphere
        +Object drawRange
        +setAttribute()
        +getAttribute()
        +setIndex()
        +addGroup()
        +setDrawRange()
        +computeBoundingBox()
        +computeBoundingSphere()
        +computeVertexNormals()
    }
    class BufferAttribute {
        +TypedArray array
        +number itemSize
        +number count
        +boolean normalized
        +number usage
        +number version
        +boolean needsUpdate
        +Array updateRanges
    }
    class InstancedBufferGeometry {
        +number instanceCount
    }
    class InterleavedBufferAttribute {
        +InterleavedBuffer data
        +number itemSize
        +number offset
    }
    EventDispatcher <|-- BufferGeometry
    BufferGeometry <|-- InstancedBufferGeometry
    BufferGeometry o-- BufferAttribute : "index/attributes"
    BufferGeometry o-- InterleavedBufferAttribute : "attributes"
```

- `attributes`: Dictionary of attribute names to `BufferAttribute` or `InterleavedBufferAttribute` instances storing vertex data arrays.
- `index`: Optional `BufferAttribute` that holds indices for indexed drawing.
- `morphAttributes`: Dictionary holding morph targets keyed by attribute name.
- `groups`: Geometry can be split into groups to support multi-material rendering via multiple draw calls.

Key methods include `setAttribute()`, `getAttribute()`, `setIndex()`, `addGroup()`, and routines to compute bounding volumes and normals.

Sources: `[src/core/BufferGeometry.js:48-211]`, `[src/core/BufferAttribute.js:21-139]`, `[src/core/InterleavedBuffer.js:10-140]`, `[src/core/InterleavedBufferAttribute.js:13-210]`

---

## BufferAttribute, Typed Arrays, and Interleaved Buffers

### BufferAttribute

The `BufferAttribute` class encapsulates a typed array (e.g., `Float32Array`, `Uint16Array`) and metadata describing attribute data layout:

| Property    | Type       | Description                                                                           |
|-------------|------------|---------------------------------------------------------------------------------------|
| `array`     | TypedArray | The underlying raw data array holding vertex attribute values.                       |
| `itemSize`  | number     | Number of components per vertex (e.g., 3 for position, 2 for UV).                     |
| `count`     | number     | Number of vertices (array length divided by `itemSize`).                             |
| `normalized`| boolean    | If true, integer data is normalized to GLSL `float` range during rendering.          |
| `usage`     | number     | Usage hint for buffer usage optimization (`StaticDrawUsage` etc.).                    |
| `needsUpdate`| boolean   | Flag to trigger GPU buffer update on next render.                                    |

`BufferAttribute` offers read/write access via `getX/Y/Z/W()` and `setX/Y/Z/W()` for components, copying, cloning, and updating methods.

### Typed Arrays for Vertex Data

Typed arrays provide performant binary storage, essential for WebGL/WebGPU buffer uploads. Common types include:
- `Float32Array` for floating-point attributes like positions, normals, colors.
- `Uint16Array` or `Uint32Array` for indices.

Common subclasses of `BufferAttribute` include `Float32BufferAttribute`, `Uint16BufferAttribute`, and `Uint32BufferAttribute`.

### InterleavedBuffer & InterleavedBufferAttribute

Interleaved buffers pack multiple attributes with possibly different sizes into a single typed array with a fixed stride. `InterleavedBuffer` holds the shared array and stride, while `InterleavedBufferAttribute` references parts of that buffer with offsets.

Interleaving can improve memory coherence and reduce the number of buffer binds.

```mermaid
classDiagram
    class BufferAttribute {
        +TypedArray array
        +number itemSize
        +number count
        +boolean normalized
    }
    class InterleavedBuffer {
        +TypedArray array
        +number stride
        +number count
    }
    class InterleavedBufferAttribute {
        +InterleavedBuffer data
        +number itemSize
        +number offset
        +boolean normalized
    }
    BufferGeometry o-- BufferAttribute : "attributes"
    BufferGeometry o-- InterleavedBufferAttribute : "attributes"
    InterleavedBufferAttribute --> InterleavedBuffer : "data"
```

Sources: `[src/core/BufferAttribute.js:21-139]`, `[src/core/InterleavedBuffer.js:10-140]`, `[src/core/InterleavedBufferAttribute.js:13-210]`

---

## Hardware Instancing and Multi-Draw Batching

To efficiently render many similar or related objects, geometry systems offer instancing and batching.

### InstancedMesh

`InstancedMesh` is a subclass of `Mesh` that renders multiple instances of the same geometry and material with individual transform matrices. It stores per-instance data in `instanceMatrix` and optionally per-instance colors in `instanceColor`. The renderer issues a single draw call with attribute divisors for instanced rendering.

Instantiation internally uses `InstancedBufferGeometry` which extends `BufferGeometry` with an `instanceCount`.

### BatchedMesh

`BatchedMesh` provides multi-draw batch rendering for multiple distinct geometries sharing one material. It aggregates vertex/index buffers and instance matrices into large buffers, minimizing draw calls. Internally, it uses the `MultiDrawRenderList` utility to manage per-instance draw offsets and counts.

Key features:
- Add distinct geometries to a batch (`addGeometry()`).
- Add instances of geometries (`addInstance()`).
- Set per-instance matrix (`setMatrixAt()`) and color (`setColorAt()`).
- Supports per-object frustum culling and sorting for transparency or opaque rendering.

```mermaid
classDiagram
    class Mesh {
    }
    class BatchedMesh {
        +boolean isBatchedMesh
        +number maxInstanceCount
        +number maxVertexCount
        +number maxIndexCount
        +boolean perObjectFrustumCulled
        +boolean sortObjects
        +addGeometry()
        +addInstance()
        +setMatrixAt()
        +setColorAt()
    }
    class MultiDrawRenderList {
        +number index
        +Array pool
        +Array list
        +push()
        +reset()
    }
    Mesh <|-- BatchedMesh
    BatchedMesh o-- MultiDrawRenderList : "manages batched draws"
```

Sources: `[src/objects/BatchedMesh.js:33-78]`, `[src/objects/BatchedMesh.js:182-254]`

---

## Procedural Geometry Classes, Curves, and Paths

Three.js includes extensive procedural geometry generators, specialized classes modeling standard shapes, extrusion, and text, as well as mathematical curve/path classes.

### ExtrudeGeometry

`ExtrudeGeometry` creates 3D geometry by extruding 2D shapes (`Shape`) linearly or along a 3D path (`extrudePath` option).

Features:
- Supports curved shapes with holes.
- Geometry options include curve segments, bevel parameters (size, thickness, segments), steps (depth resolution).
- Processes vertices and holes, merges overlapping points with a threshold to avoid degenerate edges.
- Supports beveling by generating offset contours.
- Computes vertex normals on the resulting geometry.

Key processing includes vertex extraction from shape contours, hole integration, point merging with an empirical threshold, and bevel vector generation.

```mermaid
flowchart TD
    Shape -- extractPoints() --> ExtrudeGeometry
    ExtrudeGeometry --> BufferGeometry
    ExtrudeGeometry -- UVGenerator, Bevel --> Vertex/Index Buffers
    ExtrudeGeometry -- computeVertexNormals() --> Normals
```

### TextGeometry

Built upon `ExtrudeGeometry`, `TextGeometry` generates 3D mesh representations from font glyph shapes loaded at runtime.

### Parametric & Primitive Geometries

Common primitive geometries (`BoxGeometry`, `SphereGeometry`, `CylinderGeometry`, `PlaneGeometry`, `TorusGeometry`, etc.) procedurally create mesh data with calculated vertices, indices, normals, and UVs.

### Curves and Paths

The extras `curves` module provides mathematical 2D/3D curve classes such as:
- `Curve` base class.
- `CatmullRomCurve3`, `QuadraticBezierCurve`, `CubicBezierCurve`, `EllipseCurve`, `SplineCurve`.

These are used for path extrusion (`extrudePath`), tube geometry, animation paths, or user-defined shape outlines.

Sources: `[src/geometries/ExtrudeGeometry.js:32-238]`, `[src/extras/curves/Curves.js]`

---

## Geometry Utilities & Processing

### BufferGeometryUtils

Provides helpers for common geometry tasks:

- `mergeGeometries( geometries, useGroups )`: Merges multiple `BufferGeometry` instances with matching attributes into one geometry, optionally adding draw groups. It verifies attribute and morph target consistency.
- `computeMikkTSpaceTangents( geometry, MikkTSpace, negateSign )`: Computes vertex tangent vectors using the industry standard MikkTSpace algorithm for accurate normal mapping. Requires position, normal, and UV attributes.

### Attribute Copying

Functions like `copyAttributeData(src, target, offset)` safely copy data component-wise or in bulk depending on buffer types and interleaved setups.

Sources: `[examples/jsm/utils/BufferGeometryUtils.js:38-124]`, `[examples/jsm/utils/BufferGeometryUtils.js:133-294]`, `[src/objects/BatchedMesh.js:94-121]`

---

## Renderer Integration & Data Flow

At runtime, the geometry system interfaces closely with the render pipeline to upload buffer data and organize draw calls.

The typical data flow:

```mermaid
flowchart TD
    BufferGeometry["BufferGeometry"] --> BufferAttribute["BufferAttribute/InterleavedBufferAttribute"]
    BufferAttribute --> WebGLObjects["WebGLObjects.update()"]
    WebGLObjects --> WebGLGeometries["WebGLGeometries.update()"]
    WebGLGeometries --> WebGLAttributes["WebGLAttributes.update()"]
    WebGLAttributes --> GPU["GPU Vertex Buffer Objects"]
```

- The 3D object exposes a `BufferGeometry` containing vertex/index attribute buffers.
- The renderer delegates buffer creation and synchronization via `WebGLObjects` and `WebGLGeometries`.
- `WebGLAttributes` manages low-level buffer bindings and attribute state.
- Finally, the GPU receives uploaded buffers and rendering commands.
  
This modular layered architecture enables efficient updates and render batching, essential for real-time performance.

Sources: `[src/core/BufferGeometry.js:48-211]`, `[src/core/BufferAttribute.js:21-139]`, `[src/renderers/webgl/WebGLObjects.js:5-60]`, `[src/renderers/webgl/WebGLGeometries.js:73-85]`, `[src/renderers/webgl/WebGLAttributes.js:1-234]`

---

# Summary

The Geometry System in Three.js forms the foundational layer for 3D object vertex data handling and rendering optimization. It leverages:

- Typed arrays (`BufferAttribute`) abstracted into `BufferGeometry`.
- Interleaved buffers for memory-locality and performance.
- Instanced and batched meshes for scalable multi-object rendering.
- Procedural geometry classes for generating common shapes and complex extrusions.
- A set of geometry utilities enhancing typical mesh workflows.
- Tight integration with renderer subsystems managing GPU buffer lifecycle and draw calls.

Being central to Three.js's render pipeline, understanding `BufferGeometry`, `BufferAttribute`, interleaving concepts, instancing, and batching techniques is crucial for advanced engine usage and custom geometry development.

---

# References

- `src/core/BufferGeometry.js:48-211`
- `src/core/BufferAttribute.js:21-139`
- `src/core/InterleavedBuffer.js:10-140`
- `src/core/InterleavedBufferAttribute.js:13-210`
- `src/objects/BatchedMesh.js:33-78`
- `src/objects/BatchedMesh.js:182-254`
- `src/geometries/ExtrudeGeometry.js:32-238`
- `examples/jsm/utils/BufferGeometryUtils.js:38-294`
- `src/renderers/webgl/WebGLObjects.js`
- `src/renderers/webgl/WebGLGeometries.js`
- `src/renderers/webgl/WebGLAttributes.js`

Sources: `[src/core/BufferGeometry.js:48-211]`, `[src/core/BufferAttribute.js:21-139]`, `[src/core/InterleavedBuffer.js:10-140]`, `[src/core/InterleavedBufferAttribute.js:13-210]`, `[src/objects/BatchedMesh.js:33-78]`, `[src/objects/BatchedMesh.js:182-254]`, `[src/geometries/ExtrudeGeometry.js:32-238]`, `[examples/jsm/utils/BufferGeometryUtils.js:38-294]`

---

# Page: Material System

# Material System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/loaders/MaterialLoader.js
- src/materials/LineBasicMaterial.js
- src/materials/Material.js
- src/materials/MeshBasicMaterial.js
- src/materials/MeshDepthMaterial.js
- src/materials/MeshDistanceMaterial.js
- src/materials/MeshLambertMaterial.js
- src/materials/MeshMatcapMaterial.js
- src/materials/MeshNormalMaterial.js
- src/materials/MeshPhongMaterial.js
- src/materials/MeshPhysicalMaterial.js
- src/materials/MeshStandardMaterial.js
- src/materials/MeshToonMaterial.js
- src/materials/PointsMaterial.js
- src/materials/ShaderMaterial.js
- src/materials/SpriteMaterial.js
- src/renderers/WebGLRenderer.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webxr/WebXRManager.js
- src/textures/CanvasTexture.js
- src/textures/CompressedArrayTexture.js
- src/textures/CompressedTexture.js
- src/textures/CubeTexture.js
- src/textures/Data3DTexture.js
- src/textures/DataArrayTexture.js
- src/textures/DataTexture.js
- src/textures/DepthTexture.js
- src/textures/Texture.js
- src/textures/VideoTexture.js
- src/utils.js

</details>



This wiki page covers the `Material` base class, concrete material implementations including PBR materials (`MeshStandardMaterial`, `MeshPhysicalMaterial`), the `ShaderMaterial` class for custom shaders, the relationship between materials, textures, and texture sources (`TextureSource`), material property management, and an overview of the node-based material system.

For details on how materials compile to GPU shader programs, refer to the **Shader Compilation & Programs** page [3.2](). For textures assigned to material maps, see **Math & Spatial Primitives** (Color) [2.5]() and the asset loading system. The node-based material system, used with newer WebGPU renderer support, is covered in **WebGPU & Node-Based Materials** [3.5]().

---

## Purpose and Role

A material in Three.js defines the visual appearance of a renderable 3D object — encompassing how it interacts with light, which textures it samples, its transparency/blending behavior, and which GPU shader program is used. The renderer reads the material state each frame to configure the GPU pipeline and upload uniforms accordingly.

Sources: [src/materials/Material.js:19-1235]()

---

## The `Material` Base Class

The foundational class for all materials is `Material` [src/materials/Material.js:19-1235](), which extends `EventDispatcher`. It provides common properties, event signaling, and shared methods for all concrete materials.

### Identity and Versioning

Each instance has:

| Property | Type | Description |
|---|---|---|
| `id` | `number` | Auto-incremented unique numeric ID used internally for material tracking. Defined via `Object.defineProperty` for immutability. [src/materials/Material.js:44-45]() |
| `uuid` | `string` | Universally Unique Identifier for serialization usage, generated on construction. [src/materials/Material.js:52-53]() |
| `name` | `string` | Optional descriptive string name for the material. [src/materials/Material.js:59-60]() |
| `type` | `string` | Material class type string, e.g. `"Material"`, used in serialization. [src/materials/Material.js:68-69]() |
| `version` | `number` | Tracks updates; incremented when `needsUpdate` is set to true to signal shader and GPU state recompilation. [src/materials/Material.js:410-411]() |

The `needsUpdate` setter triggers an increment of `version` which is observed by renderers to refresh GPU programs and uniforms:

```js
set needsUpdate( value ) {
  if ( value === true ) {
    this.version++;
  }
}
```

### Transparency and Alpha Control

Materials convey transparency using several interrelated properties:

| Property | Default | Description |
|---|---|---|
| `transparent` | `false` | Enables alpha blending. When `true`, material is rendered in the transparent render pass. [src/materials/Material.js:124]() |
| `opacity` | `1.0` | Controls alpha value, effective only if `transparent` is true. [src/materials/Material.js:111]() |
| `alphaTest` | `0` | Discards pixels with alpha below this threshold for masked transparency. [src/materials/Material.js:256]() |
| `alphaHash` | `false` | Enables stochastic alpha testing to approximate transparency without sorting artifacts. [src/materials/Material.js:135]() |
| `alphaToCoverage` | `false` | Maps alpha into MSAA coverage mask, requiring hardware multi-sample antialiasing support. [src/materials/Material.js:265]() |
| `premultipliedAlpha` | `false` | Indicates color data is multiplied by alpha, affecting blending math. [src/materials/Material.js:273]() |

### Blending Configuration

Controls how fragment output colors blend with the framebuffer colors:

| Property | Default | Description |
|---|---|---|
| `blending` | `NormalBlending` | Specifies the blending mode, e.g., additive, subtractive, custom. [src/materials/Material.js:80]() |
| `blendSrc` | `SrcAlphaFactor` | Source factor for custom blending. [src/materials/Material.js:143]() |
| `blendDst` | `OneMinusSrcAlphaFactor` | Destination factor for custom blending. [src/materials/Material.js:151]() |
| `blendEquation` | `AddEquation` | RGB blend equation (add, subtract, etc.). [src/materials/Material.js:159]() |
| `blendSrcAlpha` | `null` | Source alpha factor. Defaults to blendSrc if null. [src/materials/Material.js:165]() |
| `blendDstAlpha` | `null` | Destination alpha factor. Defaults to blendDst if null. [src/materials/Material.js:173]() |
| `blendEquationAlpha` | `null` | Alpha channel blend equation. Defaults to blendEquation if null. [src/materials/Material.js:181]() |
| `blendColor` | `Color(0,0,0)` | Constant blend color for constant color/alpha modes. [src/materials/Material.js:190]() |
| `blendAlpha` | `0` | Alpha component for constant blend color. [src/materials/Material.js:201]() |

### Depth and Stencil Buffer Settings

Materials also provide control over depth and stencil testing:

| Property | Default | Description |
|---|---|---|
| `depthTest` | `true` | Enables depth testing (fragment depth vs depth buffer). [src/materials/Material.js:220]() |
| `depthWrite` | `true` | Enables writing fragment depth to the depth buffer. [src/materials/Material.js:229]() |
| `depthFunc` | `LessEqualDepth` | Depth comparison function (less, equal, greater, etc.). [src/materials/Material.js:211]() |
| `stencilWrite` | `false` | Enables stencil buffer writes. [src/materials/Material.js:238]() |
| `stencilFunc` | `AlwaysStencilFunc` | Stencil test function. [src/materials/Material.js:246]() |
| `stencilRef` | `0` | Reference value for stencil testing. [src/materials/Material.js:249]() |
| `stencilMask` | `0xff` | Mask applied to stencil bits in testing and writing. [src/materials/Material.js:252]() |
| `stencilFail` | `KeepStencilOp` | Operation on stencil test fail. [src/materials/Material.js:255]() |
| `stencilZFail` | `KeepStencilOp` | Operation on stencil test pass but depth fail. [src/materials/Material.js:259]() |
| `stencilZPass` | `ReplaceStencilOp` | Operation on both stencil and depth pass. [src/materials/Material.js:263]() |

Sources: [src/materials/Material.js:19-1235]()

---

## Concrete Material Classes & PBR

Three.js includes many built-in materials extending `Material`, including both legacy and PBR materials.

### Diagram: Material Inheritance and Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      BaseConcept["\"Base Material Attributes\""]
      PBRConcept["\"Physically Based Rendering\""]
      CustomConcept["\"Custom Shaders\""]
    end

    subgraph "CodeEntitySpace"
      Material["Material\n(src/materials/Material.js)"]
      MeshStandardMaterial["MeshStandardMaterial\n(src/materials/MeshStandardMaterial.js)"]
      MeshPhysicalMaterial["MeshPhysicalMaterial\n(src/materials/MeshPhysicalMaterial.js)"]
      ShaderMaterial["ShaderMaterial\n(src/materials/ShaderMaterial.js)"]
    end

    BaseConcept --> Material
    PBRConcept --> MeshStandardMaterial
    PBRConcept --> MeshPhysicalMaterial
    CustomConcept --> ShaderMaterial

    Material <|-- MeshStandardMaterial
    MeshStandardMaterial <|-- MeshPhysicalMaterial
    Material <|-- ShaderMaterial
```

Sources: [src/materials/Material.js:19-1235](), [src/materials/MeshStandardMaterial.js:8-41](), [src/materials/MeshPhysicalMaterial.js:13-100](), [src/materials/ShaderMaterial.js:45-225]()

### Overview Table

| Class | Lighting Model | Key Properties / Features |
|---|---|---|
| `MeshBasicMaterial` | Unlit | `color`, `map`, `envMap` [src/materials/MeshBasicMaterial.js:41-146]() |
| `MeshLambertMaterial` | Lambertian Diffuse | `color`, `emissive`, `aoMap`, `lightMap` [src/materials/MeshLambertMaterial.js:51-144]() |
| `MeshPhongMaterial` | Blinn-Phong | `color`, `specular`, `shininess`, `bumpMap` [src/materials/MeshPhongMaterial.js:54-71]() |
| `MeshStandardMaterial` | GGX-based PBR | `roughness`, `metalness`, `normalMap` [src/materials/MeshStandardMaterial.js:41-60]() |
| `MeshPhysicalMaterial` | Extended PBR | Adds `clearcoat`, `transmission`, `sheen`, `iridescence` [src/materials/MeshPhysicalMaterial.js:13-100]() |
| `ShaderMaterial` | Custom GLSL shaders | `vertexShader`, `fragmentShader`, `uniforms` [src/materials/ShaderMaterial.js:45-69]() |
| `SpriteMaterial` | Unlit sprites | `color`, `sizeAttenuation`, `map` [src/materials/SpriteMaterial.js:45-64]() |
| `MeshDepthMaterial` | Depth-based | `depthPacking`, `map`, `displacementMap` [src/materials/MeshDepthMaterial.js:37-90]() |
| `MeshNormalMaterial` | Normal-based | `normalMap`, `bumpMap`, `flatShading` [src/materials/MeshNormalMaterial.js:37-151]() |

Sources: [src/materials/MeshBasicMaterial.js:41-146](), [src/materials/MeshLambertMaterial.js:51-144](), [src/materials/MeshPhongMaterial.js:54-71](), [src/materials/MeshStandardMaterial.js:41-60](), [src/materials/MeshPhysicalMaterial.js:13-100](), [src/materials/ShaderMaterial.js:45-69](), [src/materials/SpriteMaterial.js:45-64](), [src/materials/MeshDepthMaterial.js:37-90](), [src/materials/MeshNormalMaterial.js:37-151]()

### Physically Based Rendering (PBR)

- `MeshStandardMaterial` implements the core Metallic-Roughness PBR workflow using GGX microfacet model with physical lighting [src/materials/MeshStandardMaterial.js:8-41]().
- `MeshPhysicalMaterial` extends `MeshStandardMaterial` by adding advanced features like clearcoat layers, subsurface transmission, iridescence, sheen, and dispersion effects [src/materials/MeshPhysicalMaterial.js:13-100]().

These materials use physically accurate BRDFs and energy conservation principles for realistic rendering.

Sources: [src/materials/MeshStandardMaterial.js:8-41](), [src/materials/MeshPhysicalMaterial.js:13-100]()

---

## `ShaderMaterial` and Custom Shaders

`ShaderMaterial` allows specifying custom GLSL shaders for a material, offering maximum flexibility [src/materials/ShaderMaterial.js:45-225]().

### Key Features:

- **Shader Code Strings:** Provide your own GLSL vertex and fragment shader source via `vertexShader` and `fragmentShader` properties. Defaults are minimal pass-through shaders.  
- **Uniforms:** Pass an object mapping uniform names to `{ value: ... }` objects that update every frame.  
- **Defines:** Provide shader preprocessor macros using the `defines` object. These become `#define` lines in GLSL.  
- **Wireframe:** Control wireframe rendering with `wireframe` boolean and line width via `wireframeLinewidth`.  
- **Extensions:** Enable WebGL2 extensions such as `clipCullDistance` and `multiDraw` via the `extensions` property.  
- **Lighting and Fog:** Opt-in to use scene lighting and fog uniforms via `lights` and `fog` flags.  
- **Transparent Material Control:** Supports all blending and transparency features of the base `Material` class.  

Example usage snippet:
```js
const material = new THREE.ShaderMaterial( {
  uniforms: {
    time: { value: 1.0 },
    resolution: { value: new THREE.Vector2() }
  },
  vertexShader: document.getElementById('vertexShader').textContent,
  fragmentShader: document.getElementById('fragmentShader').textContent
} );
```

Sources: [src/materials/ShaderMaterial.js:45-225]()

---

## The Material-Texture-Source Relationship

Three.js materials reference textures to define appearance details such as color, normal maps, roughness, etc. Textures themselves wrap lower-level `TextureSource` instances that manage the actual image, video, or buffer data uploaded to GPU.

This relationship flow:

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
      MaterialConcept["\"Material & Maps\""]
      TextureConcept["\"Texture Sampler Parameters\""]
      SourceConcept["\"Image / Video / Buffer Source\""]
    end

    subgraph "CodeEntitySpace"
      Material["Material\n(src/materials/Material.js)"]
      Texture["Texture\n(src/textures/Texture.js)"]
      TextureSource["TextureSource\n(src/textures/TextureSource.js)"]
      VideoTexture["VideoTexture\n(src/textures/VideoTexture.js)"]
      DepthTexture["DepthTexture\n(src/textures/DepthTexture.js)"]
      RenderTarget["WebGLRenderTarget\n(src/renderers/WebGLRenderTarget.js)"]
    end

    MaterialConcept --> Material
    TextureConcept --> Texture
    SourceConcept --> TextureSource

    Material -- "references" --> Texture
    Texture -- "source" --> TextureSource
    VideoTexture -- "extends" --> Texture
    DepthTexture -- "extends" --> Texture
    RenderTarget -- "creates" --> Texture
```

- `Material` instances contain references to one or more `Texture` maps used for color, emissive, normal, roughness, metalness, etc. [src/materials/Material.js:19-1235]()
- `Texture` objects encapsulate sampler parameters such as wrap modes, filtering, flipY, and their source data via a `TextureSource` instance [src/textures/Texture.js:32-221]().
- `TextureSource` represents the actual image/video/buffer used for texture data upload to GPU [src/textures/TextureSource.js:1-50]().
- Specialized texture types like `VideoTexture` and `DepthTexture` extend `Texture` [src/textures/VideoTexture.js:13-125](), [src/textures/DepthTexture.js:11-104]().
- `WebGLRenderTarget` can produce textures internally for render-to-texture purposes [src/renderers/WebGLRenderTarget.js:1-34]().

### Common Texture Parameters Affecting Materials:

| Parameter | Description |
|---|---|
| `wrapS`, `wrapT` | Texture coordinate wrapping modes (repeat, clamp, mirrored). [src/textures/Texture.js:32-221]() |
| `magFilter`, `minFilter` | Magnification and minification filters (nearest, linear, mipmaps). [src/textures/Texture.js:32-221]() |
| `colorSpace` | Specifies the color space of the texture data such as `SRGBColorSpace` or `NoColorSpace`. [src/textures/VideoTexture.js:13-14]() |

### Image and Video Utilities

- The `ImageUtils` module contains static helpers for image manipulation and conversion (clamping, resizing, format conversion) often used in texture processing [src/extras/ImageUtils.js:11-135]().

Sources: [src/materials/Material.js:19-1235](), [src/textures/Texture.js:32-221](), [src/textures/TextureSource.js:1-50](), [src/textures/VideoTexture.js:13-125](), [src/textures/DepthTexture.js:11-104](), [src/renderers/WebGLRenderTarget.js:1-34](), [src/extras/ImageUtils.js:11-135]()

---

## Node-Based Material System Overview

Three.js includes an advanced node-based material system for modular shader construction and GPU pipeline abstraction, widely used in the WebGPU renderer path.

- **NodeMaterial Base:** Abstract class which composes shader code from interconnected nodes modeling material logic [src/nodes/materials/NodeMaterial.js]().
- **Specialized Node Materials:** Material classes like `MeshStandardNodeMaterial`, `MeshPhysicalNodeMaterial`, and line/sprite variants that implement common PBR and utility materials using node graphs [src/nodes/materials/NodeMaterial.js]().  
- **Three.js Shader Language (TSL):** A shading language abstraction compiling graph-based node descriptions into WGSL for WebGPU or GLSL for WebGL. The system also manages uniform and resource bindings automatically [src/nodes/materials/NodeMaterial.js]().  
- **Shader Compilation & Observability:** Node materials can be dynamically recompiled and inspected using the `NodeMaterialObserver` [src/nodes/materials/NodeMaterial.js]().  

This node-based approach enables extensibility and performance cross-compatibility between WebGL and WebGPU backends.

Sources: [src/nodes/materials/NodeMaterial.js]()

---

# Summary

This page covered:

- The core `Material` base class managing shader parameters and rendering state.  
- Concrete materials including traditional and PBR materials `MeshStandardMaterial` and `MeshPhysicalMaterial`.  
- The flexible `ShaderMaterial` class for custom GLSL-based shaders.  
- Relationships linking materials to textures (`Texture`) and their source content (`TextureSource`).  
- Overview of the advanced node-based material system used in newer rendering pipelines.

For deeper understanding, follow subsequent pages on shader compilation, rendering architecture, and node materials.

Sources: [src/materials/Material.js:19-1235](), [src/materials/MeshStandardMaterial.js:8-41](), [src/materials/MeshPhysicalMaterial.js:13-100](), [src/materials/ShaderMaterial.js:45-225](), [src/textures/Texture.js:32-221](), [src/textures/TextureSource.js:1-50](), [src/nodes/materials/NodeMaterial.js]()

---

# Page: Math & Spatial Primitives

# Math & Spatial Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/math/Capsule.js
- examples/jsm/math/ColorConverter.js
- examples/jsm/math/ColorSpaces.js
- examples/jsm/math/ConvexHull.js
- examples/jsm/math/ImprovedNoise.js
- examples/jsm/math/Lut.js
- examples/jsm/math/MeshSurfaceSampler.js
- examples/jsm/math/OBB.js
- examples/jsm/math/Octree.js
- examples/jsm/math/SimplexNoise.js
- examples/screenshots/webgl_geometry_extrude_splines.jpg
- examples/screenshots/webgl_geometry_text.jpg
- examples/screenshots/webgl_instancing_scatter.jpg
- examples/screenshots/webgl_lensflares.jpg
- examples/screenshots/webgl_loader_ttf.jpg
- examples/screenshots/webgl_lod.jpg
- src/core/Raycaster.js
- src/math/Box2.js
- src/math/Box3.js
- src/math/Color.js
- src/math/ColorManagement.js
- src/math/Euler.js
- src/math/Line3.js
- src/math/MathUtils.js
- src/math/Matrix2.js
- src/math/Matrix3.js
- src/math/Matrix4.js
- src/math/Plane.js
- src/math/Quaternion.js
- src/math/Ray.js
- src/math/Sphere.js
- src/math/Triangle.js
- src/math/Vector2.js
- src/math/Vector3.js
- src/math/Vector4.js
- test/unit/addons/math/ColorConverter.tests.js
- test/unit/addons/math/Octree.tests.js
- test/unit/src/core/Raycaster.tests.js
- test/unit/src/math/Box2.tests.js
- test/unit/src/math/Box3.tests.js
- test/unit/src/math/Color.tests.js
- test/unit/src/math/ColorManagement.tests.js
- test/unit/src/math/Cylindrical.tests.js
- test/unit/src/math/Euler.tests.js
- test/unit/src/math/Frustum.tests.js
- test/unit/src/math/Line3.tests.js
- test/unit/src/math/MathUtils.tests.js
- test/unit/src/math/Matrix3.tests.js
- test/unit/src/math/Matrix4.tests.js
- test/unit/src/math/Quaternion.tests.js
- test/unit/src/math/Ray.tests.js
- test/unit/src/math/Sphere.tests.js
- test/unit/src/math/Triangle.tests.js
- test/unit/src/math/Vector2.tests.js
- test/unit/src/math/Vector3.tests.js
- test/unit/src/math/Vector4.tests.js

</details>



This section documents the mathematical foundation classes in Three.js that provide vector arithmetic, matrix operations, rotation representations, color handling, bounding volumes, geometric primitives, and coordinate system conversions. These classes underpin fundamental operations required by the scene graph, rendering pipeline, and spatial queries including raycasting.

For detailed information on how these primitives integrate with scene transformations, see [Scene Graph & Object3D](#2.2). For raycasting and intersection testing, see [Raycasting & Intersection Testing](#4).

---

## System Overview

The math library consists of a comprehensive set of mutable classes designed for efficient 2D and 3D mathematical computations. The API style favors method chaining by returning `this` where possible. Internal calculations often reuse module-scoped temporary objects to reduce garbage collection overhead and improve performance.

| Category | Classes | Primary Use | Files and Locations |
|---|---|---|---|
| **Vectors** | `Vector2`, `Vector3`, `Vector4` | Positions, directions, UVs, homogeneous coords | [src/math/Vector2.js](), [src/math/Vector3.js](), [src/math/Vector4.js]() |
| **Matrices** | `Matrix3`, `Matrix4` | Linear transformations, projections | [src/math/Matrix3.js](), [src/math/Matrix4.js]() |
| **Rotation Representations** | `Quaternion`, `Euler` | Gimbal-lock-free and human-readable rotations | [src/math/Quaternion.js](), [src/math/Euler.js]() |
| **Color and Color Management** | `Color`, `ColorManagement` | RGB colors, color space conversions | [src/math/Color.js](), [src/math/ColorManagement.js]() |
| **Bounding Volumes & Spatial Primitives** | `Box2`, `Box3`, `Sphere`, `Frustum`, `Ray`, `Plane`, `Triangle`, `Line3` | Intersection testing, bounding, spatial queries | [src/math/Box2.js](), [src/math/Box3.js](), [src/math/Sphere.js](), [src/math/Frustum.js](), [src/math/Ray.js](), [src/math/Plane.js](), [src/math/Triangle.js](), [src/math/Line3.js]() |

Sources: [src/math/Vector2.js](), [src/math/Vector3.js](), [src/math/Vector4.js](), [src/math/Matrix3.js](), [src/math/Matrix4.js](), [src/math/Quaternion.js](), [src/math/Euler.js](), [src/math/Color.js](), [src/math/ColorManagement.js](), [src/math/Box2.js](), [src/math/Box3.js](), [src/math/Sphere.js](), [src/math/Frustum.js](), [src/math/Ray.js](), [src/math/Plane.js](), [src/math/Triangle.js](), [src/math/Line3.js]()

---

## Vector Types

### Vector3: The Primary 3D Vector

The `Vector3` class models a 3-dimensional vector with components `x`, `y`, and `z`. It represents points in 3D space, directions, and supports various vector arithmetic and geometric operations [src/math/Vector3.js:5-16](). Key details:

- Type flag `isVector3` supports runtime type assertions [src/math/Vector3.js:40-40]().
- Methods include vector arithmetic: `add()`, `sub()`, `multiply()`, `divide()`, and `addScaledVector()` for efficient combinations [src/math/Vector3.js:228-286]().
- Geometric calculations like `dot()`, `cross()`, `length()`, `normalize()`, `distanceTo()` enable spatial reasoning.
- Transformation methods involve applying 3x3 and 4x4 matrices, quaternions, and Euler angles to the vector.
- Coordinate system helpers include `setFromSpherical()`, `setFromCylindrical()`, and extracting components from matrices.

#### Vector3 Class Structure Diagram

```mermaid
graph TB
    V3["Vector3"]
    V3_x["x : number"]
    V3_y["y : number"]
    V3_z["z : number"]
    V3_isVector3["isVector3 : boolean"]

    V3 --> V3_x
    V3 --> V3_y
    V3 --> V3_z
    V3 --> V3_isVector3

    subgraph "Methods"
        Arithmetic["add(), sub(), multiply(), divide(), addScaledVector()"]
        Geometric["dot(), cross(), normalize(), length(), distanceTo()"]
        Transform["applyMatrix3(), applyMatrix4(), applyQuaternion(), applyEuler()"]
        CoordSys["setFromSpherical(), setFromCylindrical(), setFromMatrixPosition()"]
    end

    V3 --> Arithmetic
    V3 --> Geometric
    V3 --> Transform
    V3 --> CoordSys
```

Sources: [src/math/Vector3.js:5-16](), [src/math/Vector3.js:40-40](), [src/math/Vector3.js:228-286]()

---

### Vector2 and Vector4

- `Vector2` models 2D vectors with components `x` and `y` for positions and directions on a plane, often used for texture UV coordinates or screen space [src/math/Vector2.js:4-15]().
- It aliases `width` and `height` to `x` and `y` to facilitate 2D dimensional semantics [src/math/Vector2.js:72-99]().
- `Vector4` extends the dimensionality to 4 components (x, y, z, w) used for homogeneous coordinates or RGBA colors [src/math/Vector4.js:4-14]().
- It has aliases `width` for `z` and `height` for `w`, and shares similar vector operations to `Vector3` [src/math/Vector4.js:87-114]().

Both provide APIs for component access, arithmetic operations, cloning, and copying values.

Sources: [src/math/Vector2.js:4-15](), [src/math/Vector2.js:72-99](), [src/math/Vector4.js:4-14](), [src/math/Vector4.js:87-114]()

---

## Matrix Types

### Matrix4: 4x4 Transform and Projection Matrix

`Matrix4` encapsulates a 4×4 matrix primarily for 3D affine transformations including translation, rotation, scaling, shear, reflection, and projection [src/math/Matrix4.js:5-13]().

- Elements are internally stored in column-major order compliant with OpenGL/WebGL conventions but receive parameters as row-major for user convenience. This is reflected in the `.set()` method and constructor, which transpose input accordingly [src/math/Matrix4.js:15-41]().
- Supports setting identity, copying, multiplication, inversion, transposition, and decomposition into translation, rotation, and scale components [src/math/Matrix4.js:140-187]().
- Can be constructed from 3×3 matrices or extracted from camera projection matrices.
- Frequent use in transforming vectors and quaternions.

#### Matrix4 Internal Storage and Input Mapping

```mermaid
graph LR
    Input["Input to constructor/set row-major"]
    Internal["Internal elements array column-major"]

    Input -->|"Mapped by set()"| Internal

    subgraph "Example"
        Ivals["n11, n12, n13, n14, n21, n22, n23, n24, n31, n32, n33, n34, n41, n42, n43, n44"]
        Evals["n11, n21, n31, n41, n12, n22, n32, n42, n13, n23, n33, n43, n14, n24, n34, n44"]
    end

    Ivals --> Input
    Evals --> Internal
```

Sources: [src/math/Matrix4.js:5-41](), [src/math/Matrix4.js:125-136](), [src/math/Matrix4.js:140-187]()

---

### Matrix3: 3x3 Matrix for Normals and UVs

The `Matrix3` class provides 3×3 matrix operations, typically used as normal matrices (the inverse transpose of a 4×4 transform) or for UV transformations [src/math/Matrix3.js]().

- Like `Matrix4`, inputs are accepted in row-major order but stored internally in column-major order.
- Methods include identity, copy, multiplication, determinant, transpose, inversion, and extracting basis vectors.
- Can be set from a `Matrix4` to extract the upper-left 3×3 rotation/scale matrix.
- Plays a critical role in normal vector computations.

Sources: [src/math/Matrix3.js]()

---

## Rotation Representations

### Euler Angles

Euler angles define rotation as three angles around X, Y, and Z axes in a specified order (default 'XYZ'). While intuitive, they can suffer from gimbal lock [src/math/Euler.js:10-24]().

- Properties `_x`, `_y`, `_z` for angles, and `_order` determine the rotation sequence.
- Provides property getters/setters for angles and order with change callbacks [src/math/Euler.js:59-127]().
- Supports setting Euler angles from rotation matrices (`setFromRotationMatrix`) and from Quaternions [src/math/Euler.js:189-310]().
- Allows conversion to Quaternions for transformation application.

Sources: [src/math/Euler.js:10-24](), [src/math/Euler.js:59-127](), [src/math/Euler.js:189-310]()

### Quaternions

`Quaternion` represents rotations as a normalized 4D vector `(x, y, z, w)` which encodes axis-angle rotations without gimbal lock [src/math/Quaternion.js:5-18]().

- Provides direct setters/getters and a flag `isQuaternion` for type checking.
- Supports `setFromAxisAngle`, `setFromEuler`, and `setFromRotationMatrix` methods, enabling various rotation specifications.
- Includes highly optimized static methods to perform fast spherical linear interpolation (`slerpFlat`) and quaternion multiplication on flat numeric arrays for animation systems where rotations are stored in packed buffers [src/math/Quaternion.js:60-163]().
- Instance methods also provide multiplication, normalization, inversion, and rotation application to vectors.

Sources: [src/math/Quaternion.js:5-18](), [src/math/Quaternion.js:60-163]()

---

## Color and Color Management

### Color Class

The `Color` class represents color as RGB components in the linear working color space, typically `LinearSRGBColorSpace` [src/math/Color.js:46-63]().

- Can be initialized from hex values, CSS-style strings (supporting named colors), and numeric RGB or HSL values [src/math/Color.js:68-87]().
- Provides methods for conversions such as `getHex()`, `getStyle()`, and `getHSL()`.
- Components `r`, `g`, and `b` are public for direct access [src/math/Color.js:110-135]().
- Color space conversions are integrated, supporting automatic transformation from sRGB spaces.

### ColorManagement Module

Encapsulates the color space conversion logic and global flags for managing color spaces and related computations [src/math/ColorManagement.js:16-145](). It cooperates closely with the `Color` class to maintain correct color appearance across different devices and rendering contexts.

Sources: [src/math/Color.js:46-135](), [src/math/ColorManagement.js:16-145]()

---

## Spatial Primitives and Bounding Volumes

### Box2 and Box3

- `Box2` models an axis-aligned bounding box in 2D space, defined by `min` and `max` points of type `Vector2`.
- `Box3` models an axis-aligned bounding box defined by `min` and `max` points of type `Vector3` which represent opposing corners [src/math/Box3.js:4-38]().
- Constructors default to empty boxes with min at +∞ and max at -∞ to represent uninitialized state [src/math/Box3.js:14-14]().
- Methods include:
  - `set()`, to define bounds explicitly [src/math/Box3.js:49-56]().
  - `setFromArray()`, `setFromBufferAttribute()`, `setFromPoints()` to compute bounds from vertex data [src/math/Box3.js:65-119]().
  - `setFromObject()` computes world-axis-aligned bounding box for `Object3D` hierarchies, considering world matrices [src/math/Box3.js:155-161]().
  - Query and modify bounds via `getCenter()`, `getSize()`, `expandByPoint()`, and `isEmpty()` [src/math/Box3.js:194-254]().

Sources: [src/math/Box2.js](), [src/math/Box3.js:4-254]()

### Sphere, Frustum, Ray, Plane, Triangle, Line3

- **Sphere**: Represents a sphere bounding volume with properties `center` (`Vector3`) and `radius` (number) [src/math/Sphere.js]().
- **Frustum**: Represents a viewing frustum defined by six planes, used for frustum culling.
- **Ray**: Represents a half-infinite line defined by an `origin` point and a normalized `direction` vector [src/core/Raycaster.js:23-31](). Offers methods to compute points along the ray (`at(t)`), closest points, and intersections [src/math/Ray.js]().
- **Plane**: Represents an infinite plane in 3D space, defined by a normal vector and a constant [src/math/Plane.js]().
- **Triangle**: Represents a triangle in 3D space, defined by three `Vector3` vertices [src/math/Triangle.js:20-53](). Offers methods for computing normals, barycentric coordinates (`getBarycoord`), point containment (`containsPoint`), and interpolation [src/math/Triangle.js:58-212]().
- **Line3**: Represents a line segment in 3D space, defined by two `Vector3` points (`start` and `end`) [src/math/Line3.js]().

#### Integration of Ray and Raycaster

```mermaid
graph TD
    Raycaster["Raycaster src/core/Raycaster.js"]
    Ray["Ray src/math/Ray.js"]
    Object3D["Object3D geometry"]
    Intersection["Intersection Data Raycaster~Intersection"]

    Raycaster -->|"contains"| Ray
    Raycaster -->|"tests intersection with"| Object3D
    Ray -->|"methods: distanceToPoint(), intersect*()"| Object3D
    Object3D -->|"implements raycast()"| Raycaster
    Raycaster -->|"returns sorted intersections"| Intersection
```

Sources: [src/core/Raycaster.js:23-31](), [src/math/Sphere.js](), [src/math/Frustum.js](), [src/math/Ray.js](), [src/math/Plane.js](), [src/math/Triangle.js:20-212](), [src/math/Line3.js]()

---

## Performance and Implementation Patterns

### Module-Level Temporary Objects

To improve performance and reduce memory churn, many math classes use module-scoped temporary vectors and matrices reused inside methods, reducing garbage allocations. Examples include:

- `Ray` reuses temporary vector instances for computations [src/math/Ray.js]().
- `Euler` utilizes `_matrix` and `_quaternion` for conversion routines between rotation representations [src/math/Euler.js:6-7]().
- `Box3` uses `_vector` for various internal calculations [src/math/Box3.js]().
- `Triangle` defines module-scoped temporary vectors `_v0`, `_v1`, `_v2`, `_v3`, and `_v40`-`_v42` for barycentric and interpolation computations [src/math/Triangle.js:4-19]().

### Static Flat Array Methods

`Quaternion` class provides static methods like `slerpFlat` and `multiplyQuaternionsFlat` which operate on flat numeric arrays for optimized performance in animation systems where rotations are stored in packed buffers [src/math/Quaternion.js:60-163]().

Sources: [src/math/Ray.js](), [src/math/Euler.js:6-7](), [src/math/Box3.js](), [src/math/Triangle.js:4-19](), [src/math/Quaternion.js:60-163]()

---

## Summary Mermaid Diagram: Natural Language to Code Entity Mapping

```mermaid
graph TD
    NL_Vectors["Natural Language: Vectors"]
    NL_Matrices["Natural Language: Matrices"]
    NL_Rotations["Natural Language: Rotations"]
    NL_Color["Natural Language: Color"]
    NL_BoundingVolumes["Natural Language: Bounding Volumes & Spatial Primitives"]
    NL_Raycasting["Natural Language: Raycasting"]

    CE_Vector2["Vector2 src/math/Vector2.js"]
    CE_Vector3["Vector3 src/math/Vector3.js"]
    CE_Vector4["Vector4 src/math/Vector4.js"]
    CE_Matrix3["Matrix3 src/math/Matrix3.js"]
    CE_Matrix4["Matrix4 src/math/Matrix4.js"]
    CE_Quaternion["Quaternion src/math/Quaternion.js"]
    CE_Euler["Euler src/math/Euler.js"]
    CE_Color["Color src/math/Color.js"]
    CE_CMgmt["ColorManagement src/math/ColorManagement.js"]
    CE_Box2["Box2 src/math/Box2.js"]
    CE_Box3["Box3 src/math/Box3.js"]
    CE_Sphere["Sphere src/math/Sphere.js"]
    CE_Frustum["Frustum src/math/Frustum.js"]
    CE_Ray["Ray src/math/Ray.js"]
    CE_Plane["Plane src/math/Plane.js"]
    CE_Triangle["Triangle src/math/Triangle.js"]
    CE_Line3["Line3 src/math/Line3.js"]
    CE_Raycaster["Raycaster src/core/Raycaster.js"]

    NL_Vectors --> CE_Vector2
    NL_Vectors --> CE_Vector3
    NL_Vectors --> CE_Vector4
    NL_Matrices --> CE_Matrix3
    NL_Matrices --> CE_Matrix4
    NL_Rotations --> CE_Quaternion
    NL_Rotations --> CE_Euler
    NL_Color --> CE_Color
    NL_Color --> CE_CMgmt
    NL_BoundingVolumes --> CE_Box2
    NL_BoundingVolumes --> CE_Box3
    NL_BoundingVolumes --> CE_Sphere
    NL_BoundingVolumes --> CE_Frustum
    NL_BoundingVolumes --> CE_Plane
    NL_BoundingVolumes --> CE_Triangle
    NL_BoundingVolumes --> CE_Line3
    NL_Raycasting --> CE_Ray
    NL_Raycasting --> CE_Raycaster
```

Sources: [src/math/Vector2.js](), [src/math/Vector3.js](), [src/math/Vector4.js](), [src/math/Matrix3.js](), [src/math/Matrix4.js](), [src/math/Quaternion.js](), [src/math/Euler.js](), [src/math/Color.js](), [src/math/ColorManagement.js](), [src/math/Box2.js](), [src/math/Box3.js](), [src/math/Sphere.js](), [src/math/Frustum.js](), [src/math/Ray.js](), [src/math/Plane.js](), [src/math/Triangle.js](), [src/math/Line3.js](), [src/core/Raycaster.js]()

---

## Coordinate System Conversions

The math primitives are tightly integrated with coordinate system conversions critical for 3D rendering and interaction:

- `Raycaster.setFromCamera()` uses normalized device coordinates (NDC) and camera projection matrices to convert 2D mouse coordinates into a world-space picking ray [src/core/Raycaster.js:119-139]().
- Transformations between translation, rotation, and scale components with 4x4 matrix representations use composition and decomposition routines [src/math/Matrix4.js]().
- Color conversions between sRGB and linear color space are handled transparently via `ColorManagement.convert()`, ensuring color consistency across devices and APIs [src/math/ColorManagement.js:44-77]().

These conversions form the essential bridge between user input, object transformations, and final rendered output.

Sources: [src/core/Raycaster.js:119-139](), [src/math/Matrix4.js](), [src/math/ColorManagement.js:44-77]()

---

## References

- [src/math/Vector2.js]()
- [src/math/Vector3.js]()
- [src/math/Vector4.js]()
- [src/math/Matrix3.js]()
- [src/math/Matrix4.js]()
- [src/math/Quaternion.js]()
- [src/math/Euler.js]()
- [src/math/Color.js]()
- [src/math/ColorManagement.js]()
- [src/math/Box2.js]()
- [src/math/Box3.js]()
- [src/math/Sphere.js]()
- [src/math/Frustum.js]()
- [src/math/Ray.js]()
- [src/math/Plane.js]()
- [src/math/Triangle.js]()
- [src/math/Line3.js]()
- [src/core/Raycaster.js]()

Sources: [src/math/Vector2.js](), [src/math/Vector3.js](), [src/math/Vector4.js](), [src/math/Matrix3.js](), [src/math/Matrix4.js](), [src/math/Quaternion.js](), [src/math/Euler.js](), [src/math/Color.js](), [src/math/ColorManagement.js](), [src/math/Box2.js](), [src/math/Box3.js](), [src/math/Sphere.js](), [src/math/Frustum.js](), [src/math/Ray.js](), [src/math/Plane.js](), [src/math/Triangle.js](), [src/math/Line3.js](), [src/core/Raycaster.js]()

---

# Page: Cameras & Projection

# Cameras & Projection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/cameras/ArrayCamera.js
- src/cameras/Camera.js
- src/cameras/CubeCamera.js
- src/cameras/OrthographicCamera.js
- src/cameras/PerspectiveCamera.js
- src/cameras/StereoCamera.js
- src/extras/PMREMGenerator.js
- src/helpers/ArrowHelper.js
- src/helpers/AxesHelper.js
- src/helpers/Box3Helper.js
- src/helpers/BoxHelper.js
- src/helpers/CameraHelper.js
- src/helpers/DirectionalLightHelper.js
- src/helpers/GridHelper.js
- src/helpers/HemisphereLightHelper.js
- src/helpers/PlaneHelper.js
- src/helpers/PointLightHelper.js
- src/helpers/PolarGridHelper.js
- src/helpers/SkeletonHelper.js
- src/helpers/SpotLightHelper.js
- src/nodes/accessors/Camera.js
- src/nodes/pmrem/PMREMUtils.js
- src/renderers/common/SampledTexture.js
- src/renderers/common/Sampler.js
- src/renderers/common/Storage3DTexture.js
- src/renderers/common/StorageArrayTexture.js
- src/renderers/common/StorageTexture.js
- src/renderers/common/extras/PMREMGenerator.js
- src/renderers/common/nodes/NodeSampledTexture.js
- src/renderers/common/nodes/NodeSampler.js

</details>



This page documents the camera and projection systems in Three.js, covering the abstract `Camera` base class, concrete implementations (`PerspectiveCamera`, `OrthographicCamera`, `CubeCamera`, `StereoCamera`, `ArrayCamera`), projection matrix computations, view frustum derivations, camera helpers, and integration with the node-based shading architecture.

---

## Purpose and Scope

The camera module establishes the viewpoint from which a 3D scene is rendered. It bridges spatial scene graph data in world space to Normalized Device Coordinates (NDC) via projection and view transformations. This document details the architectural contracts of the base `Camera` class, the mathematical models of perspective and orthographic cameras, multi-view and cubemap capture setups, and their runtime integration with WebGL/WebGPU renderers and TSL node accessors.

Sources:  
[src/cameras/Camera.js:11-18]()  
[src/cameras/PerspectiveCamera.js:10-23]()  
[src/cameras/OrthographicCamera.js:3-16]()

---

## Camera Hierarchy and Base Logic

All cameras extend the abstract `Camera` class, which itself inherits from `Object3D`. This design allows cameras to be positioned and transformed within the scene graph hierarchy similarly to other objects.

### Core Responsibilities of `Camera`

- **View Matrix (`matrixWorldInverse`)**: The camera maintains `matrixWorldInverse`, the inverse of its world transform, which converts world-space coordinates into camera (view) space. To comply with glTF conventions, scaling is excluded from this inversion [src/cameras/Camera.js:112-130]().
- **Projection Matrix (`projectionMatrix`)**: Defines how the 3D scene is projected into 2D clip space. Its inverse (`projectionMatrixInverse`) allows unprojection operations [src/cameras/Camera.js:50-58]().
- **Coordinate System Support**: Cameras are aware of and compatible with coordinate systems like `WebGLCoordinateSystem` (default) and `WebGPUCoordinateSystem` [src/cameras/Camera.js:64]().
- **View Direction**: Unlike generic `Object3D` instances that look along their positive Z axis, cameras look along their negative Z axis. This difference is handled in `getWorldDirection()` by negating the computed direction [src/cameras/Camera.js:106-110]().
- **Reversed Depth Buffer**: Cameras have a `_reversedDepth` flag to indicate use of reversed depth buffering (far/near plane swapped) which improves depth precision for large view distances [src/cameras/Camera.js:76-80]().

### Diagram: Camera Class Entity & Execution Flow
```mermaid
graph TD
  Object3D["Object3D (src/core/Object3D.js)"] -->|extends| Camera["Camera (src/cameras/Camera.js)"]
  Camera -->|extends| PerspectiveCamera["PerspectiveCamera (src/cameras/PerspectiveCamera.js)"]
  Camera -->|extends| OrthographicCamera["OrthographicCamera (src/cameras/OrthographicCamera.js)"]
  Camera -->|updateMatrixWorld()| matrixWorldInverse["matrixWorldInverse: Matrix4"]
  Camera -->|updateProjectionMatrix()| projectionMatrix["projectionMatrix: Matrix4"]
  projectionMatrix -->|invert()| projectionMatrixInverse["projectionMatrixInverse: Matrix4"]
```

Sources:  
[src/core/Object3D.js]()  
[src/cameras/Camera.js:18-160]()  
[src/cameras/PerspectiveCamera.js:23-407]()  
[src/cameras/OrthographicCamera.js:17-243]()

---

## PerspectiveCamera

The `PerspectiveCamera` simulates a typical photographic camera lens perspective where objects appear smaller as their distance increases, emulating human eye perception [src/cameras/PerspectiveCamera.js:10-23]().

### Key Parameters

| Parameter      | Description                                                                                  | Default/Constraints                |
| -------------- | -------------------------------------------------------------------------------------------- | --------------------------------- |
| `fov`          | Vertical field of view angle in degrees (bottom to top)                                     | Default: 50                       |
| `aspect`       | Aspect ratio (width / height)                                                               | Default: 1                       |
| `near`         | Near clipping plane distance (greater than 0)                                              | Default: 0.1                     |
| `far`          | Far clipping plane distance (greater than near)                                             | Default: 2000                    |
| `zoom`         | Zoom factor scaling the view frustum                                                       | Default: 1                      |
| `focus`        | Distance used for stereoscopy and DoF effects, does not influence projection matrix alone  | Default: 10                     |
| `filmGauge`    | Size of the camera film (35mm default), used with `filmOffset`                             | Default: 35 mm                  |
| `filmOffset`   | Horizontal off-center offset applied in same units as film gauge                            | Default: 0                      |

### Projection Matrix Computation

The projection matrix is computed in the method `updateProjectionMatrix()`. It incorporates field of view, aspect ratio, zoom, near/far planes, and optional view offsets. This matrix transforms view space coordinates to clip space.

Sources:  
[src/cameras/PerspectiveCamera.js:23-153]()

---

## OrthographicCamera

The `OrthographicCamera` uses parallel projection, where objects retain constant apparent size regardless of distance, useful for 2D renderings or CAD-like views [src/cameras/OrthographicCamera.js:3-16]().

### Key Parameters

| Parameter   | Description                                              | Default / Constraints          |
| ----------- | -------------------------------------------------------- | ----------------------------- |
| `left`      | Left plane coordinate of the orthographic frustum       | Default: -1                   |
| `right`     | Right plane coordinate                                    | Default: 1                    |
| `top`       | Top plane coordinate                                     | Default: 1                    |
| `bottom`    | Bottom plane coordinate                                  | Default: -1                   |
| `near`      | Near clipping plane distance (≥ 0)                       | Default: 0.1                  |
| `far`       | Far clipping plane distance (> near)                     | Default: 2000                 |
| `zoom`      | Zoom factor scaling the frustum                          | Default: 1                   |
| `view`      | Optional view offset object for multi-window setups      | Default: `null`               |

### Projection Matrix Computation

`updateProjectionMatrix()` calculates an orthographic projection matrix using the left, right, top, and bottom planes adjusted by zoom and view offsets if provided [src/cameras/OrthographicCamera.js:195-223]().

Sources:  
[src/cameras/OrthographicCamera.js:17-243]()

---

## CubeCamera & Environment Capture

`CubeCamera` is a utility camera that renders a scene from six directions into a single cubemap render target, useful for dynamic environment mapping and reflections [src/cameras/CubeCamera.js:8-37]().

### Structure & Behavior

- Extends `Object3D`, internally managing six `PerspectiveCamera` instances corresponding to the cube faces: positive/negative X, positive/negative Y, and positive/negative Z [src/cameras/CubeCamera.js:38-100]().
- Supports switching coordinate systems via `updateCoordinateSystem()` between `WebGLCoordinateSystem` and `WebGPUCoordinateSystem`, which updates the orientation and "up" vectors of each face camera appropriately [src/cameras/CubeCamera.js:105-169]().
- The `update(renderer, scene)` method disables XR rendering temporarily, cycles through each cube face by setting the renderer's target to the corresponding face of the cube texture at the active mipmap level, clears depth buffers if necessary, and renders the scene from each sub-camera [src/cameras/CubeCamera.js:178-259]().

### Diagram: CubeCamera Multi-Face Update Loop
```mermaid
graph TD
  CubeCamera["CubeCamera.update(renderer, scene)"] --> CheckSys["CubeCamera.updateCoordinateSystem()"]
  CheckSys --> LoopFaces["For Each Face (cameraPX..cameraNZ)"]
  LoopFaces --> SetTarget["renderer.setRenderTarget(renderTarget, face, activeMipmapLevel)"]
  SetTarget --> ClearDepth["renderer.clearDepth() (if reversedDepthBuffer)"]
  ClearDepth --> RenderFace["renderer.render(scene, subCamera)"]
```

Sources:  
[src/cameras/CubeCamera.js:38-259]()

---

## StereoCamera & ArrayCamera

### StereoCamera

`StereoCamera` provides a pair of side-by-side `PerspectiveCamera` instances (`cameraL` and `cameraR`) configured for stereoscopic rendering [src/cameras/StereoCamera.js:15-145]().

- Updated by setting parameters from a source `PerspectiveCamera` and offsetting lens and projection matrices using interocular and focus distances.
- Left and right cameras are assigned layers `1` and `2` respectively for selective rendering and compositing [src/cameras/StereoCamera.js:49-65]().

### ArrayCamera

`ArrayCamera` is a container camera aggregating multiple sub-cameras, suitable for multi-view rendering, such as VR or tiled displays [src/cameras/ArrayCamera.js:14-50](). It holds an array `cameras` of individual `Camera` instances and applies transforms uniformly.

Sources:  
[src/cameras/StereoCamera.js:15-145]()  
[src/cameras/ArrayCamera.js:14-50]()

---

## Projection Matrices & View Frustum

Both `PerspectiveCamera` and `OrthographicCamera` construct their `projectionMatrix` during `updateProjectionMatrix()`. The view frustum representing the visible 3D volume is derived by combining the projection matrix with `matrixWorldInverse`. Unprojection is performed using `projectionMatrixInverse`.

Sources:  
[src/cameras/PerspectiveCamera.js:131-407]()  
[src/cameras/OrthographicCamera.js:195-223]()

---

## Camera Helpers & Visualization

Three.js provides helper classes to visualize camera parameters and spatial bounds:

- `CameraHelper`: Visualizes camera frustum planes, cone, and up vectors using line segments [src/helpers/CameraHelper.js:32-155]().
- Spatial and light helpers:
  - `BoxHelper` [src/helpers/BoxHelper.js]()
  - `PlaneHelper` [src/helpers/PlaneHelper.js]()
  - `SpotLightHelper` [src/helpers/SpotLightHelper.js:27-151]()
  - `DirectionalLightHelper` [src/helpers/DirectionalLightHelper.js:30-149]()
  - `PointLightHelper` [src/helpers/PointLightHelper.js:21-112]()
  - `SkeletonHelper` [src/helpers/SkeletonHelper.js]()
  - `ArrowHelper` [src/helpers/ArrowHelper.js]()

Sources:  
[src/helpers/CameraHelper.js:32-155]()  
[src/helpers/SpotLightHelper.js:27-151]()  
[src/helpers/DirectionalLightHelper.js:30-149]()  
[src/helpers/PointLightHelper.js:21-112]()

---

## TSL Node System Integration

Cameras integrate into the node-based material system via accessors defined in `src/nodes/accessors/Camera.js`:

- `cameraPosition`
- `cameraProjectionMatrix`
- `cameraViewMatrix`
- `cameraProjectionMatrixInverse`
- `cameraWorldMatrix`
- `cameraIndex` (for `ArrayCamera` / multi-view rendering)

These expose dynamic uniforms and uniform arrays updated per render call, feeding view and projection data directly into TSL node graphs [src/nodes/accessors/Camera.js:32-235]().

Sources:  
[src/nodes/accessors/Camera.js:32-235]()

---

## Summary Table of Camera Classes

| Class               | Description                             | File                        |
| ------------------- | ------------------------------------- | --------------------------- |
| `Camera`            | Abstract base class                    | [src/cameras/Camera.js:18-160]() |
| `PerspectiveCamera` | Perspective lens projection            | [src/cameras/PerspectiveCamera.js:23-407]() |
| `OrthographicCamera`| Parallel orthographic projection       | [src/cameras/OrthographicCamera.js:17-243]() |
| `CubeCamera`        | Six-face cubemap environment capture  | [src/cameras/CubeCamera.js:38-259]() |
| `StereoCamera`      | Stereoscopic paired cameras            | [src/cameras/StereoCamera.js:15-145]() |
| `ArrayCamera`       | Multi-camera container                 | [src/cameras/ArrayCamera.js:14-50]() |

Sources:  
[src/cameras/Camera.js:18-160]()  
[src/cameras/PerspectiveCamera.js:23-407]()  
[src/cameras/OrthographicCamera.js:17-243]()  
[src/cameras/CubeCamera.js:38-259]()  
[src/cameras/StereoCamera.js:15-145]()  
[src/cameras/ArrayCamera.js:14-50]()

---

# Page: Animation System

# Animation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/animation/AnimationClipCreator.js
- examples/jsm/animation/CCDIKSolver.js
- examples/jsm/controls/MapControls.js
- examples/misc_boxselection.html
- examples/misc_controls_map.html
- examples/misc_controls_orbit.html
- examples/misc_controls_pointerlock.html
- examples/misc_controls_trackball.html
- examples/screenshots/misc_boxselection.jpg
- examples/screenshots/misc_controls_map.jpg
- examples/screenshots/misc_controls_orbit.jpg
- examples/screenshots/misc_controls_pointerlock.jpg
- examples/screenshots/misc_controls_trackball.jpg
- examples/screenshots/webgl_custom_attributes_lines.jpg
- examples/screenshots/webgl_modifier_tessellation.jpg
- src/animation/AnimationAction.js
- src/animation/AnimationClip.js
- src/animation/AnimationMixer.js
- src/animation/AnimationObjectGroup.js
- src/animation/AnimationUtils.js
- src/animation/KeyframeTrack.js
- src/animation/PropertyBinding.js
- src/animation/tracks/BooleanKeyframeTrack.js
- src/animation/tracks/ColorKeyframeTrack.js
- src/animation/tracks/NumberKeyframeTrack.js
- src/animation/tracks/QuaternionKeyframeTrack.js
- src/animation/tracks/StringKeyframeTrack.js
- src/animation/tracks/VectorKeyframeTrack.js
- src/core/Clock.js
- src/extras/Earcut.js
- src/extras/core/CurvePath.js
- src/extras/core/Path.js
- src/extras/core/Shape.js
- src/extras/core/ShapePath.js
- src/math/Cylindrical.js
- src/math/Interpolant.js
- src/math/Spherical.js
- src/math/interpolants/BezierInterpolant.js
- src/math/interpolants/CubicInterpolant.js
- src/math/interpolants/DiscreteInterpolant.js
- src/math/interpolants/LinearInterpolant.js
- src/math/interpolants/QuaternionLinearInterpolant.js
- src/renderers/shaders/ShaderChunk/dithering_pars_fragment.glsl.js
- src/renderers/webgl/WebGLUniforms.js
- test/unit/src/animation/AnimationAction.tests.js
- test/unit/src/animation/AnimationClip.tests.js
- test/unit/src/animation/AnimationMixer.tests.js
- test/unit/src/animation/AnimationObjectGroup.tests.js
- test/unit/src/animation/KeyframeTrack.tests.js
- test/unit/src/animation/PropertyBinding.tests.js
- test/unit/src/animation/tracks/ColorKeyframeTrack.tests.js
- test/unit/src/animation/tracks/NumberKeyframeTrack.tests.js
- test/unit/src/math/Interpolant.tests.js

</details>



The Three.js animation system provides a comprehensive property-based animation framework designed to animate any animatable property within the scene graph. It supports keyframe animations, skeletal skinning, morph target blending, layering, and crossfading, enabling sophisticated character movement, facial expressions, and procedural effects.

---

## Overview and Core Components

The primary architectural components of the animation system are:

- **`AnimationMixer`**: Controls playback and blending of animations on a specific scene graph root object [src/animation/AnimationMixer.js:12-15]().
- **`AnimationClip`**: Contains reusable keyframe tracks defining an animation [src/animation/AnimationClip.js:12-14]().
- **`AnimationAction`**: Represents an instance of an `AnimationClip` being played by an `AnimationMixer` [src/animation/AnimationAction.js:3-6]().
- **`KeyframeTrack`**: Holds sequences of time-value pairs animating a specific property [src/animation/KeyframeTrack.js:14-18]().
- **`PropertyBinding`**: Resolves string path expressions to actual properties on objects [src/animation/PropertyBinding.js:109-152]().
- **`PropertyMixer`**: Handles accumulation and blending of property values influenced by multiple animations [src/animation/PropertyMixer.js:6-122]().
- **`AnimationObjectGroup`**: Manages animation of multiple objects collectively [src/animation/AnimationObjectGroup.js:25-42]().
- **Morph Targets**: Supports vertex-level animations blending multiple shape targets [src/animation/AnimationClip.js:162-202]().
- **Skinning / Skeletal Animation**: Animates meshes based on bone transformations within a skeleton [examples/jsm/animation/CCDIKSolver.js:31-38]().

Sources: [src/animation/AnimationMixer.js:12-15](), [src/animation/AnimationClip.js:12-14](), [src/animation/AnimationAction.js:3-6](), [src/animation/KeyframeTrack.js:14-18](), [src/animation/PropertyBinding.js:109-152](), [src/animation/PropertyMixer.js:6-122](), [src/animation/AnimationObjectGroup.js:25-42](), [src/animation/AnimationClip.js:162-202](), [examples/jsm/animation/CCDIKSolver.js:31-38]()

---

## System Architecture

The animation system organizes around a hierarchical structure combining object references, animation data, and interpolation:

### Diagram: Core Animation System Entity Mapping

This diagram bridges conceptual animation components with their corresponding classes and filenames in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Character["Character / Object3D"]
        Clip["AnimationClip (e.g., 'Walk')"]
        MixerControl["AnimationMixer (Playback Control)"]
        Property["Property to animate (e.g., Bone.rotation)"]
    end

    subgraph "CodeEntitySpace"
        Obj3D["Object3D / AnimationObjectGroup"]
        MixerClass["AnimationMixer src/animation/AnimationMixer.js"]
        ActionClass["AnimationAction src/animation/AnimationAction.js"]
        ClipClass["AnimationClip src/animation/AnimationClip.js"]
        TrackClass["KeyframeTrack src/animation/KeyframeTrack.js"]
        PMixer["PropertyMixer src/animation/PropertyMixer.js"]
        PBinding["PropertyBinding src/animation/PropertyBinding.js"]
        ObjGroup["AnimationObjectGroup src/animation/AnimationObjectGroup.js"]
    end

    Character --> Obj3D
    MixerControl --> MixerClass
    MixerControl --> ActionClass
    Clip --> ClipClass
    ClipClass --> TrackClass
    ActionClass --> ClipClass
    ActionClass --> PMixer
    PMixer --> PBinding
    PBinding --> Obj3D
    ObjGroup --> PBinding
    ObjGroup --> Obj3D
```

Sources: [src/animation/AnimationMixer.js:16-23](), [src/animation/AnimationClip.js:15-85](), [src/animation/AnimationAction.js:7-17](), [src/animation/PropertyBinding.js:109-139](), [src/animation/AnimationObjectGroup.js:25-35]()

### Diagram: Property Binding and Mixing Mapping

This diagram illustrates how property paths are resolved, bound, and accumulated across classes.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PathStr["Track Path String (e.g., nodeName.position)"]
        TargetObj["Scene Graph Node"]
        BlendBuffer["Weighted Animation Accumulator"]
    end

    subgraph "CodeEntitySpace"
        ParseFn["PropertyBinding.parseTrackName src/animation/PropertyBinding.js"]
        FindFn["PropertyBinding.findNode src/animation/PropertyBinding.js"]
        BindClass["PropertyBinding src/animation/PropertyBinding.js"]
        MixerClass["PropertyMixer src/animation/PropertyMixer.js"]
    end

    PathStr --> ParseFn
    ParseFn --> BindClass
    TargetObj --> FindFn
    FindFn --> BindClass
    BindClass --> MixerClass
    MixerClass --> BlendBuffer
```

Sources: [src/animation/PropertyBinding.js:109-152](), [src/animation/PropertyMixer.js:6-122]()

---

## AnimationClip

`AnimationClip` is a sharable, reusable container that holds an array of keyframe tracks describing an animation sequence [src/animation/AnimationClip.js:12-14]().

- Stores an array of `KeyframeTrack` objects targeting properties across the scene graph [src/animation/AnimationClip.js:41-45]().
- Duration is automatically computed from tracks if a negative value is passed [src/animation/AnimationClip.js:25-26](), [src/animation/AnimationClip.js:78-83]().
- Supports serialization to and from JSON via `AnimationClip.parse()` and `AnimationClip.toJSON()` [src/animation/AnimationClip.js:94-146]().
- Utilities exist to create clips from morph target sequences (`AnimationClip.CreateFromMorphTargetSequence()`) which generate tracks animating morph target influences [src/animation/AnimationClip.js:162-202]().
- Clip search by name is supported via `AnimationClip.findByName()` [src/animation/AnimationClip.js:214-237]().

```javascript
const clip = new THREE.AnimationClip( "Run", duration, [ /* KeyframeTracks */ ] );
```

Sources: [src/animation/AnimationClip.js:15-85](), [src/animation/AnimationClip.js:94-146](), [src/animation/AnimationClip.js:162-202](), [src/animation/AnimationClip.js:214-237]()

---

## KeyframeTrack

`KeyframeTrack` represents a timeline of keyframes animating a single property [src/animation/KeyframeTrack.js:14-18]().

- Composed of parallel arrays of keyframe times and corresponding values stored in typed arrays [src/animation/KeyframeTrack.js:43-55]().
- Supports multiple interpolation types: `InterpolateLinear`, `InterpolateDiscrete`, `InterpolateSmooth`, and `InterpolateBezier` [src/animation/KeyframeTrack.js:1-10](), [src/animation/KeyframeTrack.js:187-217]().
- Has specialized subclasses for different data types:
  - `VectorKeyframeTrack`
  - `QuaternionKeyframeTrack`
  - `ColorKeyframeTrack`
  - `NumberKeyframeTrack`
  - `BooleanKeyframeTrack`
  - `StringKeyframeTrack`
- Provides JSON serialization (`KeyframeTrack.toJSON()`) and factory methods for generating interpolants [src/animation/KeyframeTrack.js:68-179]().

Sources: [src/animation/KeyframeTrack.js:19-60](), [src/animation/KeyframeTrack.js:68-179](), [src/animation/KeyframeTrack.js:187-217]()

---

## AnimationMixer

The `AnimationMixer` is the central controller that manages playback of animations for a specified root object in the scene graph [src/animation/AnimationMixer.js:12-15]().

- Responsible for playing, blending, scheduling multiple `AnimationAction`s and managing their lifecycle.
- Maintains internal memory pools and caches for active/inactive `PropertyMixer`s, actions, and control interpolants [src/animation/AnimationMixer.js:199-264]().
- Driven every frame by passing elapsed time via `mixer.update(deltaTime)`.
- Handles reference counting for property bindings and local roots (`_localRoot`) [src/animation/AnimationMixer.js:59-125]().
- Dispatches events (inherits from `EventDispatcher`) such as `finished` [src/animation/AnimationMixer.js:16]().

### Core Methods:
- `clipAction(clip, localRoot)` — Creates or retrieves an `AnimationAction` for a given clip bound to the mixer's root.
- `update(deltaTime)` — Advances mixer timeline and updates all active actions and bindings.
- `_activateAction(action)` / `_deactivateAction(action)` — Manage action activation states and reference counts [src/animation/AnimationMixer.js:129-195]().

```javascript
const mixer = new THREE.AnimationMixer( character );
const action = mixer.clipAction( clip );
action.play();
mixer.update( deltaTime );
```

Sources: [src/animation/AnimationMixer.js:16-167](), [src/animation/AnimationMixer.js:199-264]()

---

## AnimationAction

`AnimationAction` represents a playable instance of an `AnimationClip` attached to an `AnimationMixer` [src/animation/AnimationAction.js:3-6]().

- Controls playback parameters: `time`, `timeScale`, `weight`, loop mode (`LoopRepeat`, `LoopOnce`, `LoopPingPong`), and state flags (`paused`, `enabled`, `clampWhenFinished`) [src/animation/AnimationAction.js:63-152]().
- Holds arrays of interpolants and property bindings that sample and apply animation frames [src/animation/AnimationAction.js:31-54]().
- Supports methods for:
  - Playback control: `play()`, `stop()`, `reset()` [src/animation/AnimationAction.js:176-213]().
  - Looping configuration via `setLoop()`.
  - Fading (`fadeIn()`, `fadeOut()`) and cross-fading (`crossFadeTo()`).
  - Scheduling via `startAt()`.

Sources: [src/animation/AnimationAction.js:7-169](), [src/animation/AnimationAction.js:176-249]()

---

## PropertyBinding

`PropertyBinding` resolves string path expressions to actual animatable properties of objects in the scene graph or groups [src/animation/PropertyBinding.js:106-152]().

- Parses property paths matching formats like `"nodeName.property[accessor]"`, `"uuid.material.color"`, or relative path structures [src/animation/PropertyBinding.js:193-227]().
- Supports nested properties, materials, bones, morph target influences, and textures.
- Uses `PropertyBinding.Composite` when bound to an `AnimationObjectGroup` to broadcast values across multiple targets [src/animation/PropertyBinding.js:38-97]().
- Provides `getValue(array, offset)` and `setValue(array, offset)` to read and write target property values efficiently [src/animation/PropertyBinding.js:49-71]().

Sources: [src/animation/PropertyBinding.js:38-97](), [src/animation/PropertyBinding.js:109-175](), [src/animation/PropertyBinding.js:193-227]()

---

## PropertyMixer

`PropertyMixer` is the internal buffer that accumulates and blends multiple animation influences on a single target property [src/animation/PropertyMixer.js:6-122]().

- Manages a structured buffer layout:
  - `incoming` — current interpolated sample.
  - `accu0` / `accu1` — alternating frame accumulators for weighted blending.
  - `orig` — original property value prior to animation.
  - `add` — additive accumulation region [src/animation/PropertyMixer.js:35-50]().
- Supports specific blending routines based on property type (`_lerp`, `_slerp`, `_select`) [src/animation/PropertyMixer.js:51-82]().
- `accumulate()` blends incoming samples into accumulators based on track weights [src/animation/PropertyMixer.js:130-165]().
- `apply()` checks for value changes and updates the target property via `PropertyBinding.setValue()` [src/animation/PropertyMixer.js:198-244]().

Sources: [src/animation/PropertyMixer.js:6-122](), [src/animation/PropertyMixer.js:130-244]()

---

## Animation Update Data Flow

### Diagram: Animation Update Sequence

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Mixer as "AnimationMixer"
    participant Action as "AnimationAction"
    participant Interpolant as "KeyframeTrack Interpolant"
    participant PMixer as "PropertyMixer"
    participant PBinding as "PropertyBinding"
    participant Node as "Scene Graph Object"

    App ->> Mixer: "update(deltaTime)"
    Mixer ->> Action: "_update(currentTime)"
    Action ->> Interpolant: "evaluate(currentTime)"
    Note over Interpolant: "Interpolant samples values by interpolating keyframes"
    Interpolant ->> PMixer: "accumulate(value, weight)"
    Mixer ->> PMixer: "apply(accuIndex)"
    PMixer ->> PBinding: "setValue(buffer, offset)"
    PBinding ->> Node: "Update actual property (position/quaternion/etc)"
```

Sources: [src/animation/AnimationMixer.js]() , [src/animation/PropertyMixer.js:130-244](), [src/animation/PropertyBinding.js:61-71]()

---

## Morph Targets and Skinning

### Morph Targets
- Morph targets allow vertex-level animation by blending multiple shape targets.
- `Mesh` and `SkinnedMesh` maintain `morphTargetInfluences` (blend weights) and `morphTargetDictionary` (name-to-index mapping) to support real-time influence blending.
- The animation system creates `AnimationClip`s animating morph influences via `NumberKeyframeTrack`s targeting `.morphTargetInfluences[targetName]` [src/animation/AnimationClip.js:162-202]().
- `AnimationClip.CreateFromMorphTargetSequence()` automates generating morph target clips from sequences of morph targets [src/animation/AnimationClip.js:162-202]().

### Skeletal Animation and Skinning
- Implemented via `SkinnedMesh`, associating a mesh with a hierarchy of `Bone` objects forming a `Skeleton`.
- Vertex skinning transforms vertices using skin indices and weights weighted against animated bone matrices.
- The animation system updates bone transforms through `AnimationMixer` acting on bone properties (`position`, `quaternion`, `scale`) [src/animation/AnimationMixer.js:12-15]().

Sources: [src/animation/AnimationClip.js:162-202](), [src/animation/AnimationMixer.js:12-15]()

---

## AnimationObjectGroup

`AnimationObjectGroup` enables collective animation of multiple objects sharing animation state [src/animation/AnimationObjectGroup.js:25-42]().

- Combines multiple objects so property updates affect all members simultaneously.
- Simplifies synchronization across instanced objects or duplicated character models.
- Internally uses `PropertyBinding.Composite` bindings to broadcast `setValue` and `getValue` calls across all grouped objects [src/animation/PropertyBinding.js:38-97]().

Sources: [src/animation/AnimationObjectGroup.js:25-42](), [src/animation/PropertyBinding.js:38-97]()

---

## Summary Table of Main Classes

| Class Name             | Role                                             | Key Methods / Properties                        | Source File                                |
|------------------------|--------------------------------------------------|-----------------------------------------------|--------------------------------------------|
| `AnimationMixer`       | Manages animation playback on a root object      | `update()`, `clipAction()`, memory management | [src/animation/AnimationMixer.js:16-167]() |
| `AnimationClip`        | Defines reusable animations from keyframe tracks | `tracks`, `duration`, `CreateFromMorphTargetSequence()` | [src/animation/AnimationClip.js:15-85]() |
| `AnimationAction`      | Controls playback of a clip on the mixer          | `play()`, `stop()`, `setLoop()`, `fadeIn()`  | [src/animation/AnimationAction.js:7-169]() |
| `KeyframeTrack`        | Holds time-value sequences for animating properties | `times`, `values`, `setInterpolation()`       | [src/animation/KeyframeTrack.js:19-60]()   |
| `PropertyBinding`      | Resolves paths to object properties to get/set values | `create()`, `getValue()`, `setValue()`, `Composite` | [src/animation/PropertyBinding.js:109-175]() |
| `PropertyMixer`        | Blends multiple animations influencing a property | `accumulate()`, `apply()`, buffer layout      | [src/animation/PropertyMixer.js:6-122]()   |
| `AnimationObjectGroup` | Groups multiple objects for collective animation  | `add()`, `remove()`, composite bindings       | [src/animation/AnimationObjectGroup.js:25-42]() |

Sources: [src/animation/AnimationMixer.js](), [src/animation/AnimationClip.js](), [src/animation/AnimationAction.js](), [src/animation/KeyframeTrack.js](), [src/animation/PropertyBinding.js](), [src/animation/PropertyMixer.js](), [src/animation/AnimationObjectGroup.js]()

---

# Page: Rendering Architecture

# Rendering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgpu_clipping_stencil.jpg
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/loaders/MaterialLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/nodes/accessors/ClippingNode.js
- src/nodes/accessors/CubeTextureNode.js
- src/nodes/accessors/TextureNode.js
- src/renderers/WebGLRenderer.js
- src/renderers/common/Attributes.js
- src/renderers/common/Backend.js
- src/renderers/common/Bindings.js
- src/renderers/common/ClippingContext.js
- src/renderers/common/Geometries.js
- src/renderers/common/RenderObject.js
- src/renderers/common/RenderObjects.js
- src/renderers/common/Renderer.js
- src/renderers/common/Textures.js
- src/renderers/common/nodes/NodeManager.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl-fallback/WebGLBackend.js
- src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js
- src/renderers/webgl-fallback/utils/WebGLAttributeUtils.js
- src/renderers/webgl-fallback/utils/WebGLState.js
- src/renderers/webgl-fallback/utils/WebGLTextureUtils.js
- src/renderers/webgl-fallback/utils/WebGLVertexArrayUtils.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLGeometries.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webgpu/WebGPUBackend.js
- src/renderers/webgpu/nodes/WGSLNodeBuilder.js
- src/renderers/webgpu/utils/WebGPUAttributeUtils.js
- src/renderers/webgpu/utils/WebGPUBindingUtils.js
- src/renderers/webgpu/utils/WebGPUPipelineUtils.js
- src/renderers/webgpu/utils/WebGPUTextureUtils.js
- src/renderers/webgpu/utils/WebGPUUtils.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js

</details>



This page provides a high-level overview of the rendering architecture in Three.js, explaining the two distinct rendering pipelines (`WebGLRenderer` and the common `Renderer`), their major subsystems, and how they transform scene data into rendered output. Detailed technical coverage of each rendering subsystem is provided in the child pages.

The following child pages cover specific rendering subsystems in depth:

- For WebGLRenderer initialization, render loop flow, and render lists, see [WebGL Rendering Pipeline](#3.1)
- For shader program compilation, caching, and GLSL chunk handling, see [Shader Compilation & Programs](#3.2)
- For WebGL state caching, buffer management, and resource lifecycles, see [WebGL State & Resource Management](#3.3)
- For lighting state, light sorting, and shadow mapping (`WebGLShadowMap`), see [Lighting & Shadow System](#3.4)
- For the modern common renderer, `WebGPUBackend`, and node materials, see [WebGPU & Node-Based Materials](#3.5)
  - For TSL node compilation and builders, see [TSL — Three.js Shading Language](#3.5.1)
  - For compute pipelines and GPGPU storage buffers, see [GPGPU & Compute Pipelines](#3.5.2)
- For effect composer passes and TSL-based post-processing, see [Post-Processing Pipeline](#3.6)
- For WebXR device integration and controllers, see [XR & Immersive Rendering](#3.7)

---

## Two Rendering Paths in Three.js

Three.js supports two distinct rendering pipelines. The legacy path relies on the `WebGLRenderer` class [src/renderers/WebGLRenderer.js:63-94](), which is built on WebGL 2 and integrates numerous bespoke subsystems for state and resource management. The modern and more flexible path uses the `Renderer` base class [src/renderers/common/Renderer.js:55-82]() combined with pluggable backends — notably `WebGPUBackend` [src/renderers/webgpu/WebGPUBackend.js:51-88]() for WebGPU and `WebGLBackend` [src/renderers/webgl-fallback/WebGLBackend.js:27-59]() as a WebGL 2 fallback.

| Aspect | Legacy Path: WebGLRenderer | Modern Path: Renderer + Backend |
|---|---|---|
| Entry point | `WebGLRenderer` | `Renderer` paired with `Backend` |
| Location | `src/renderers/WebGLRenderer.js` | `src/renderers/common/Renderer.js` |
| Backend support | Hardcoded WebGL 2 | Pluggable backends: WebGPU or WebGL 2 |
| Shader system | GLSL shader chunks, ShaderLib | Node-based materials, TSL (Three.js Shading Language) |
| Initialization | Synchronous | Typically asynchronous (`await renderer.init()`) |

### Rendering Architecture Bridge Diagram

Diagram: Rendering Pipeline Bridge

```mermaid
flowchart TD
    App["Application"]
    WGLRenderer["WebGLRenderer\nsrc/renderers/WebGLRenderer.js"]
    Renderer["Renderer\nsrc/renderers/common/Renderer.js"]
    WGPUBackend["WebGPUBackend\nsrc/renderers/webgpu/WebGPUBackend.js"]
    WGLBackend["WebGLBackend\nsrc/renderers/webgl-fallback/WebGLBackend.js"]
    WebGPUAPI["WebGPU API"]
    WebGL2API["WebGL 2 API"]

    App -->|"Legacy path"| WGLRenderer
    App -->|"Modern path"| Renderer
    WGLRenderer --> WebGL2API
    Renderer --> WGPUBackend
    Renderer --> WGLBackend
    WGPUBackend --> WebGPUAPI
    WGLBackend --> WebGL2API
```

Sources: [src/renderers/WebGLRenderer.js:63-94](), [src/renderers/common/Renderer.js:55-82](), [src/renderers/webgpu/WebGPUBackend.js:51-88](), [src/renderers/webgl-fallback/WebGLBackend.js:27-59]()

---

## Legacy Rendering Pipeline: WebGLRenderer

The `WebGLRenderer` class [src/renderers/WebGLRenderer.js:63-94]() implements the traditional WebGL 2 rendering pipeline. It coordinates numerous specialized internal subsystems situated in the `src/renderers/webgl/` directory that handle GPU resource management, state caching, shaders, and rendering details.

### Major Subsystems Orchestrated by WebGLRenderer

- **Capabilities & Extensions:** `WebGLCapabilities` reports hardware and WebGL limits; `WebGLExtensions` manages WebGL extensions.
- **State Management:** `WebGLState` caches GL state to minimize redundant WebGL calls and manages depth, stencil, blending, color masks, and more [src/renderers/webgl/WebGLState.js:6-64]().
- **Shader Program Management:** `WebGLPrograms` caches and compiles shader programs from GLSL source code, handling standard materials and custom shaders, interacting with `WebGLProgram` instances [src/renderers/webgl/WebGLPrograms.js:16-82]() and `WebGLProgram` [src/renderers/webgl/WebGLProgram.js:1-235]().
- **Geometry & Attributes:** `WebGLGeometries`, `WebGLAttributes`, and `WebGLObjects` manage uploading vertex buffers, element arrays, and VAOs.
- **Textures:** `WebGLTextures` wraps texture creation, updating, mipmap generation, and resizing images for GPU upload [src/renderers/webgl/WebGLTextures.js:7-115]().
- **Render Lists and States:** `WebGLRenderLists` and `WebGLRenderStates` maintain sorted lists for opaque and transparent objects and manage render target and blending states.
- **Shadow Mapping:** `WebGLShadowMap` implements various shadow filtering algorithms (PCF, VSM) and manages shadow map render passes.
- **Background and Environment:** `WebGLBackground` handles clearing, environment mapping, and skyboxes.
- **Animation:** `WebGLAnimation` handles updating animation states.
- **XR Support:** `WebXRManager` integrates with WebXR APIs for VR/AR rendering [src/renderers/webxr/WebXRManager.js:25-34]().

The renderer's `render()` method orchestrates these subsystems sequentially — culling and updating scene objects, building render lists, binding states, setting uniforms, rendering shadow maps, and drawing commands to the GPU.

For full architecture and method flow details, see [WebGL Rendering Pipeline](#3.1), [Shader Compilation & Programs](#3.2), [WebGL State & Resource Management](#3.3), and [Lighting & Shadow System](#3.4).

Sources: [src/renderers/WebGLRenderer.js:26-53](), [src/renderers/webgl/WebGLState.js:6-64](), [src/renderers/webgl/WebGLPrograms.js:16-82](), [src/renderers/webgl/WebGLTextures.js:7-115](), [src/renderers/webxr/WebXRManager.js:25-34]()

---

## Modern Rendering Pipeline: Common Renderer & Node Material System

Three.js modernizes rendering with the `Renderer` base class [src/renderers/common/Renderer.js:55-82](), designed to work with different GPU APIs through `Backend` implementations (`WebGPUBackend` [src/renderers/webgpu/WebGPUBackend.js:51-88]() and `WebGLBackend` [src/renderers/webgl-fallback/WebGLBackend.js:27-59]()). This architecture cleanly separates GPU API specifics from renderer logic.

### Core Components

- **Renderer:** Manages the rendering loop, render lists (`RenderLists`), clipping (`ClippingContext`), bundles, bindings, textures, geometries, and animation [src/renderers/common/Renderer.js:1-22]().
- **Backend:** Abstracts GPU device specifics. `WebGPUBackend` targets WebGPU, set up with command encoders, pipelines, and pass descriptors [src/renderers/webgpu/WebGPUBackend.js:55-83](). `WebGLBackend` provides a fallback to WebGL 2 with its own utility classes [src/renderers/webgl-fallback/WebGLBackend.js:27-50]().
- **Node Materials & TSL:** Instead of hardcoded GLSL, materials are graph-based (`NodeMaterial`), with nodes building the shader logic programmatically. The TSL (Three.js Shading Language) system provides float, vector, and function nodes composing shaders that are then compiled to GLSL or WGSL [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-23]().

### Node-Based Architecture Workflow

Diagram: Node Architecture Workflow

```mermaid
flowchart TD
    Renderer["Renderer\nsrc/renderers/common/Renderer.js"]
    Backend["Backend Interface\n(WebGPUBackend or WebGLBackend)"]
    NodeMgr["NodeManager\nNode Graph Processing"]
    TSLBuilder["TSL Node Builders\n(WGSLNodeBuilder / GLSLNodeBuilder)"]
    GPUShaders["Compiled Shaders\nGLSL or WGSL code"]

    Renderer --> Backend
    Backend --> NodeMgr
    NodeMgr --> TSLBuilder
    TSLBuilder --> GPUShaders
    GPUShaders --> Backend
```

### Additional Features

- **Render Contexts & Bundles:** To manage per-frame state and batch rendering commands efficiently.
- **XR Support:** `XRManager` extends rendering capabilities to WebXR devices.
- **Lighting & Shadows:** Managed via a node-based lighting system in the modern path.
- **Post-Processing:** Supports chainable passes implemented with TSL nodes.

For deep technical coverage of WebGPU backend, node materials, TSL compilation, and post-processing, see [WebGPU & Node-Based Materials](#3.5), [TSL — Three.js Shading Language](#3.5.1), [GPGPU & Compute Pipelines](#3.5.2), and [Post-Processing Pipeline](#3.6).

Sources: [src/renderers/common/Renderer.js:1-82](), [src/renderers/webgpu/WebGPUBackend.js:51-88](), [src/renderers/webgl-fallback/WebGLBackend.js:27-59](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-23]()

---

## Summary: Rendering Pipeline Overview

| Step / Concern | Legacy Path (`WebGLRenderer`) | Modern Path (`Renderer` + `Backend`) |
|----------------|-------------------------------|-------------------------------------|
| **Initialization** | Synchronously configures WebGL 2 context, extensions, and state | Asynchronous backend setup, supports WebGPU or WebGL 2 through pluggable backends |
| **Scene Traversal & Culling** | Culls scene, builds render lists, manages clip planes using `Frustum` and `FrustumArray` | Similar, managed inside `Renderer` with node-based clipping context |
| **Resource Allocation** | Uses internal classes for geometry, attributes, textures (`WebGLGeometries`, `WebGLAttributes`, `WebGLTextures`) | Uses modular classes in common renderer and backend to manage buffers and textures |
| **Shader Management** | Uses `WebGLPrograms` caching GLSL programs from `ShaderLib` and custom sources | Node graph generates shaders via TSL, compiled by backend-specific builders |
| **State & Render Execution** | `WebGLState` manages GL state machine efficiently; draws objects via buffer renderers | Backend handles state and command submission; manages render passes, pipelines similarly to native APIs |
| **Lighting & Shadows** | Procedural shader code with GPU shadow maps (PCF, VSM) via `WebGLShadowMap` | Node-based lighting with physical model integration; shadow system implemented in nodes |
| **Postprocessing** | EffectComposer with webgl passes | TSL-based postprocessing nodes chainable in effects graph |
| **XR Integration** | `WebXRManager` integrates WebXR device API | `XRManager` extends to WebGPU backend; supports controllers and inputs |

By splitting the renderer into a common interface and pluggable backends, Three.js unlocks the power of newer GPU APIs like WebGPU, while maintaining compatibility with the established WebGL 2 ecosystem.

---

For in-depth implementation and subsystem details, follow the child pages:

- [WebGL Rendering Pipeline](#3.1)
- [Shader Compilation & Programs](#3.2)
- [WebGL State & Resource Management](#3.3)
- [Lighting & Shadow System](#3.4)
- [WebGPU & Node-Based Materials](#3.5)
- [Post-Processing Pipeline](#3.6)
- [XR & Immersive Rendering](#3.7)

---

Sources:  
[src/renderers/WebGLRenderer.js:63-94](),  
[src/renderers/common/Renderer.js:55-82](),  
[src/renderers/webgl/WebGLState.js:6-64](),  
[src/renderers/webgl/WebGLPrograms.js:16-82](),  
[src/renderers/webgl/WebGLTextures.js:7-115](),  
[src/renderers/webgpu/WebGPUBackend.js:51-88](),  
[src/renderers/webgl-fallback/WebGLBackend.js:27-59]()

---

# Page: WebGL Rendering Pipeline

# WebGL Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/lighting/ClusteredLighting.js
- examples/jsm/loaders/GLTFLoader.js
- examples/jsm/tsl/lighting/ClusteredLightsNode.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgpu_lights_clustered.jpg
- examples/webgl_test_wide_gamut.html
- examples/webgpu_lights_clustered.html
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/loaders/MaterialLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/renderers/WebGLRenderer.js
- src/renderers/common/BufferUtils.js
- src/renderers/common/ComputePipeline.js
- src/renderers/common/Lighting.js
- src/renderers/common/Pipeline.js
- src/renderers/common/ProgrammableStage.js
- src/renderers/common/RenderBundle.js
- src/renderers/common/RenderBundles.js
- src/renderers/common/RenderList.js
- src/renderers/common/RenderLists.js
- src/renderers/shaders/ShaderChunk/colorspace_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/emissivemap_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/envmap_common_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/envmap_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/map_fragment.glsl.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/shaders/ShaderLib/background.glsl.js
- src/renderers/shaders/ShaderLib/backgroundCube.glsl.js
- src/renderers/shaders/UniformsLib.js
- src/renderers/webgl/WebGLBackground.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLRenderLists.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js
- test/unit/src/renderers/webgl/WebGLRenderLists.tests.js

</details>



## Purpose and Scope
This page provides an in-depth technical explanation of the WebGL rendering pipeline implemented in `WebGLRenderer` [src/renderers/WebGLRenderer.js:63-104](). It details the renderer's initialization, the execution flow within the `render()` method, coordination of internal subsystems, management of render lists and GPU state, handling of uniform data, context loss recovery, and integration with WebXR for immersive experiences.

---

## Overview

The `WebGLRenderer` class is the central engine for rendering 3D scenes into WebGL 2 contexts [src/renderers/WebGLRenderer.js:63-104](). WebGL 1 support was removed as of release `r163` [src/renderers/WebGLRenderer.js:100-104](). It orchestrates the transformation of scene graph data into GPU draw calls by coordinating many specialized subsystems which handle resource management, shader compilation, and render state caching.

Key highlights of the renderer pipeline are:

- Scene and camera transformations update.
- Frustum culling and projection of objects.
- Segregation of objects into render lists (opaque, transmissive, transparent).
- Sorting for optimal rendering order.
- Shadow map preparation.
- Lighting setup for shader programs.
- Rendering background, opaque, transmissive, and transparent objects.
- Handling of nested render calls through internal stacks.
- Interaction with WebXR frame loops and views.

### High-Level Render Flow

| Step | Description | Code Reference |
| -----|-------------|----------------|
| 1 | Scene and Camera matrix update | [src/renderers/WebGLRenderer.js:1619-1627]() |
| 2 | Retrieve or initialize render state | [src/renderers/WebGLRenderer.js:1631-1634]() |
| 3 | Frustum update from camera | [src/renderers/WebGLRenderer.js:1636-1637]() |
| 4 | Scene traversal and render list building | [src/renderers/WebGLRenderer.js:1801-1897]() |
| 5 | Render list sorting (opaque and transparent) | [src/renderers/WebGLRenderer.js:1663-1667]() |
| 6 | Shadow map rendering pass | [src/renderers/WebGLRenderer.js:1688-1692]() |
| 7 | Lighting uniforms setup | [src/renderers/WebGLRenderer.js:1705]() |
| 8 | Background rendering | [src/renderers/WebGLRenderer.js:1713-1720]() |
| 9 | Opaque objects rendering | [src/renderers/WebGLRenderer.js:1724-1732]() |
| 10 | Transmission pass (for refractive materials) | [src/renderers/WebGLRenderer.js:1733-1744]() |
| 11 | Transparent objects rendering | [src/renderers/WebGLRenderer.js:1745-1755]() |

### Rendering Flow Diagram

```mermaid
graph LR
    UserCode["User Code"] --> WebGLRenderer["WebGLRenderer.render()"]
    WebGLRenderer --> SceneGraph["SceneGraphTraversal"]
    SceneGraph --> RenderList["WebGLRenderLists"]
    WebGLRenderer --> ShadowMap["WebGLShadowMap"]
    WebGLRenderer --> Programs["WebGLPrograms"]
    WebGLRenderer --> State["WebGLState"]
    State --> GL["WebGL2RenderingContext"]
    Programs --> GL
    RenderList --> GL
```

Sources:  
[src/renderers/WebGLRenderer.js:63-104](),  
[src/renderers/WebGLRenderer.js:1595-1800](),  
[src/renderers/WebGLRenderer.js:1619-1627](),  
[src/renderers/WebGLRenderer.js:1631-1637](),  
[src/renderers/WebGLRenderer.js:1663-1667](),  
[src/renderers/WebGLRenderer.js:1688-1692](),  
[src/renderers/WebGLRenderer.js:1705](),  
[src/renderers/WebGLRenderer.js:1713-1720](),  
[src/renderers/WebGLRenderer.js:1724-1755]()

---

## WebGLRenderer Architecture

### Initialization and Constructor

The `WebGLRenderer` constructor [src/renderers/WebGLRenderer.js:70-146]() takes an optional parameters object allowing configuration of canvas, context attributes (alpha, depth, stencil, antialias), power preferences, and output buffer formats. It performs the following key initialization:

- Creates or uses an existing HTMLCanvasElement or OffscreenCanvas for rendering.
- Ensures the supplied WebGL context is WebGL 2; throws error for WebGL 1 contexts [src/renderers/WebGLRenderer.js:98-104]().
- Initializes internal flags, e.g., `isWebGLRenderer`.
- Sets up internal resource tracking and stacks to handle nested render calls [src/renderers/WebGLRenderer.js:134-142]().
- Manages output buffer types—important for integer formats requiring an internal render target.
- Prepares clear color buffers (float and integer typed arrays).
- Provides debugging options for shader compilation and error callback hooks [src/renderers/WebGLRenderer.js:176-197]().

### Subsystem Initialization: `initGLContext()`

`initGLContext()` [src/renderers/WebGLRenderer.js:423-538]() is responsible for creating and resetting core internal subsystems on initial renderer creation or WebGL context restoration.

Subsystems instantiated include:

- **WebGLTextures**: Management of texture lifecycles, formats, and uploads [src/renderers/webgl/WebGLTextures.js:7]().
- **WebGLAttributes**: Manages vertex attribute buffers and their uploads.
- **WebGLGeometries**: Synchronizes `BufferGeometry` instances with WebGL buffers.
- **WebGLObjects**: Caches object-related GPU resources and states.
- **WebGLState**: Tracks and caches GL state to minimize redundant WebGL calls [src/renderers/webgl/WebGLState.js:6]().
- **WebGLPrograms**: Handles shader program compilation, caching, and retrieval [src/renderers/webgl/WebGLPrograms.js:16]().
- **WebGLBindingStates**: Manages vertex array object (VAO) bindings.
- **WebGLClipping**: Manages clipping planes and related shader code.
- **WebGLRenderLists**: Holds render lists for opaque, transmissive, and transparent objects per scene [src/renderers/webgl/WebGLRenderLists.js:206]().
- **WebGLRenderStates**: Per scene-camera state including lights and fog.
- **WebGLShadowMap**: Handles shadow map rendering passes [src/renderers/webgl/WebGLShadowMap.js:35]().
- **WebGLBackground**: Responsible for rendering scene backgrounds with support for solid colors and environment maps [src/renderers/webgl/WebGLBackground.js:19]().

This modular initialization allows the renderer to respond gracefully to WebGL context loss by re-creating all GPU state and resources.

```mermaid
graph TB
    WebGLRenderer["WebGLRenderer"] --> initGLContext["initGLContext()"]
    initGLContext --> Textures["WebGLTextures"]
    initGLContext --> Attributes["WebGLAttributes"]
    initGLContext --> Geometries["WebGLGeometries"]
    initGLContext --> Objects["WebGLObjects"]
    initGLContext --> State["WebGLState"]
    initGLContext --> Programs["WebGLPrograms"]
    initGLContext --> Binding["WebGLBindingStates"]
    initGLContext --> Clipping["WebGLClipping"]
    initGLContext --> RenderLists["WebGLRenderLists"]
    initGLContext --> RenderStates["WebGLRenderStates"]
    initGLContext --> ShadowMap["WebGLShadowMap"]
    initGLContext --> Background["WebGLBackground"]
```

Sources:  
[src/renderers/WebGLRenderer.js:423-538](),  
[src/renderers/webgl/WebGLTextures.js:7](),  
[src/renderers/webgl/WebGLAttributes.js](),  
[src/renderers/webgl/WebGLGeometries.js](),  
[src/renderers/webgl/WebGLObjects.js:1-58](),  
[src/renderers/webgl/WebGLState.js:6](),  
[src/renderers/webgl/WebGLPrograms.js:16](),  
[src/renderers/webgl/WebGLBindingStates.js](),  
[src/renderers/webgl/WebGLClipping.js](),  
[src/renderers/webgl/WebGLRenderLists.js:206](),  
[src/renderers/webgl/WebGLRenderStates.js](),  
[src/renderers/webgl/WebGLShadowMap.js:35](),  
[src/renderers/webgl/WebGLBackground.js:19]()

---

## Render Loop and Frame Execution

The `render()` method [src/renderers/WebGLRenderer.js:1595-1800]() is the main driver for rendering a complete frame. Its detailed lifecycle includes:

1. **Context Loss Handling:** Detects and aborts rendering early if context is lost to prevent GL errors [src/renderers/WebGLRenderer.js:1601]().

2. **Scene and Camera Updates:**
   - Updates `matrixWorld` for `scene` and `camera` to ensure spatial data correctness.
   - Executes `updateMatrixWorld()` on scene [src/renderers/WebGLRenderer.js:1619-1627]().

3. **Render State Management:**
   - Retrieves or creates `WebGLRenderState` associated with the scene.
   - Initializes the state with the current camera [src/renderers/WebGLRenderer.js:1631-1634]().

4. **Frustum Calculation:**  
   Updates the `Frustum` by applying the combined projection and inverse world matrices of the camera to enable culling [src/renderers/WebGLRenderer.js:1636-1637]().

5. **Scene Graph Traversal & Render List Construction:**  
   Calls `projectObject()` to traverse the entire scene graph recursively, perform frustum culling, and populate the render lists with suitable objects separated by opacity [src/renderers/WebGLRenderer.js:1801-1897]().

6. **Render List Sorting:**
   - Opaque objects sorted front-to-back to improve depth testing and early-z performance.
   - Transparent objects sorted back-to-front for correct blending.
   - Sorting is stable to maintain render order consistency [src/renderers/WebGLRenderer.js:1663-1667]().

7. **Shadow Pass:**
   If shadows are enabled and shadow casting lights present, calls the shadow map system to render shadow maps [src/renderers/WebGLRenderer.js:1688-1692]().

8. **Lighting Setup:**  
   The render state sets up light uniforms and other scene-wide parameters for shader usage [src/renderers/WebGLRenderer.js:1705]().

9. **Background Rendering:**
   The background subsystem renders either a solid color or environment map as the scene background [src/renderers/WebGLRenderer.js:1713-1720]().

10. **Opaque Objects Rendering:**
    Opaque render list is rendered front-to-back for GPU early fragment rejection optimization [src/renderers/WebGLRenderer.js:1724-1732]().

11. **Transmission Pass (Refractive):**
    Objects with transmission material properties render into a separate offscreen buffer before transparent rendering [src/renderers/WebGLRenderer.js:1733-1744]().

12. **Transparent Objects Rendering:**
    Transparent objects are rendered back-to-front to ensure correct alpha blending [src/renderers/WebGLRenderer.js:1745-1755]().

### Nested Render Calls

`WebGLRenderer` supports nested render passes (e.g., reflections or portals) by managing stacks of render lists and states (`renderListStack`, `renderStateStack`), ensuring isolated state and list instances per render invocation [src/renderers/WebGLRenderer.js:134-142]().

Sources:  
[src/renderers/WebGLRenderer.js:134-142](),  
[src/renderers/WebGLRenderer.js:1595-1800](),  
[src/renderers/WebGLRenderer.js:1601](),  
[src/renderers/WebGLRenderer.js:1619-1627](),  
[src/renderers/WebGLRenderer.js:1631-1637](),  
[src/renderers/WebGLRenderer.js:1663-1667](),  
[src/renderers/WebGLRenderer.js:1688-1692](),  
[src/renderers/WebGLRenderer.js:1705](),  
[src/renderers/WebGLRenderer.js:1713-1755](),  
[src/renderers/WebGLRenderer.js:1801-1897]()

---

## Render Lists and State Management

### WebGLRenderLists: Buckets and Sorting

The `WebGLRenderLists` subsystem [src/renderers/webgl/WebGLRenderLists.js:206]() maintains per scene and per render invocation lists of objects categorized into:

- **Opaque:** Objects rendered front-to-back, sorted to leverage depth buffer optimizations.
- **Transmissive:** Objects with transmission effects (e.g., refraction), rendered after opaque.
- **Transparent:** Objects rendered back-to-front ensuring correct blending.

Sorting algorithms are stable and accommodate sorting by material program, render order, and depth [src/renderers/webgl/WebGLRenderLists.js:126-170](). This design allows separate sorting and handling of different material transparency types, improving quality and performance.

Each render call has an isolated render list instance keyed by scene and camera to prevent interference between nested renders [src/renderers/webgl/WebGLRenderLists.js:210-237]().

### WebGLState: GL State Caching and Reduction of Redundant Calls

`WebGLState` [src/renderers/webgl/WebGLState.js:6]() wraps the WebGL 2 context to cache and manage GL states such as:

- **Color Buffer:** Tracks clear color and color mask, avoids redundant `gl.colorMask` and `gl.clearColor` calls [src/renderers/webgl/WebGLState.js:8-65]().
- **Depth Buffer:** Manages depth test enable/disable, write mask, depth function with support for reversed depth buffers via `EXT_clip_control` [src/renderers/webgl/WebGLState.js:67-232]().
- **Stencil Buffer:** Controls stencil testing states, mask, function, operation, and clear with locking mechanisms [src/renderers/webgl/WebGLState.js:234-338]().
- **Polygon Offset:** Supports polygon offset enable/disable and parameter settings [src/renderers/webgl/WebGLState.js:588]().

This caching layer dramatically reduces expensive state switching WebGL calls, improving overall rendering performance.

### WebGLInfo: Statistics for Diagnostics

`WebGLInfo` [src/renderers/webgl/WebGLInfo.js:3]() gathers and provides per-frame and cumulative statistics including:

- Number of draw calls.
- Triangles, points, and lines rendered.
- Memory used by geometry buffers and textures.

This data facilitates performance monitoring and debugging.

### Render Call Graph Snippet

```mermaid
graph TD
    render["WebGLRenderer.render()"] --> renderScene["renderScene()"]
    renderScene --> renderObjects["renderObjects()"]
    renderObjects --> renderObject["renderObject()"]
    renderObject --> renderBufferDirect["renderBufferDirect()"]
    renderBufferDirect --> setup["bindingStates.setup()"]
    renderBufferDirect --> draw["WebGL2RenderingContext.drawElements()"]
```

Sources:  
[src/renderers/WebGLRenderer.js:1160-1328](),  
[src/renderers/WebGLRenderer.js:1711-1755](),  
[src/renderers/webgl/WebGLInfo.js:3](),  
[src/renderers/webgl/WebGLInfo.js:5-50](),  
[src/renderers/webgl/WebGLRenderLists.js:59-61](),  
[src/renderers/webgl/WebGLRenderLists.js:126-170](),  
[src/renderers/webgl/WebGLRenderLists.js:206](),  
[src/renderers/webgl/WebGLRenderLists.js:210-237](),  
[src/renderers/webgl/WebGLState.js:6](),  
[src/renderers/webgl/WebGLState.js:8-65](),  
[src/renderers/webgl/WebGLState.js:67-232](),  
[src/renderers/webgl/WebGLState.js:234-338](),  
[src/renderers/webgl/WebGLState.js:588]()

---

## Resource Management and Subsystems

### Geometry and Attribute Management

- **WebGLGeometries:** Maintains GPU buffers for each `BufferGeometry`. It creates compatible attribute buffers and manages wireframe geometry attributes on demand [src/renderers/webgl/WebGLGeometries.js]().
- **WebGLAttributes:** Handles the creation and update of WebGL buffer objects for `BufferAttribute`s, performing efficient data transfers with `gl.bufferData` and `gl.bufferSubData` calls [src/renderers/webgl/WebGLAttributes.js]().
- **WebGLObjects:** Maps higher-level Three.js objects (`InstancedMesh`, `BatchedMesh`, etc.) to corresponding GPU resource data and state [src/renderers/webgl/WebGLObjects.js:1-58]().

### WebGLTextures Subsystem

`WebGLTextures` [src/renderers/webgl/WebGLTextures.js:7]() manages:

- The lifecycle of WebGL texture objects.
- Resizing oversized images via canvas drawing operations for compatibility with hardware limitations [src/renderers/webgl/WebGLTextures.js:46-106]().
- Internal format resolution based on texture data format, type, color space, and supported extensions [src/renderers/webgl/WebGLTextures.js:132-204]().
- Mipmap generation as-needed [src/renderers/webgl/WebGLTextures.js:111-121]().
- Support for multisampled render targets and compressed texture formats.

### Shader Program Management

- **WebGLPrograms:** Manages compilation, linking, and caching of GLSL shader programs based on material parameters, scene lighting, and other render state [src/renderers/webgl/WebGLPrograms.js:16-80]().
- It selects appropriate shader source code from `ShaderLib` keyed by material type, or uses custom shaders when appropriate [src/renderers/webgl/WebGLPrograms.js:28-90]().

### Uniforms Handling

- **WebGLUniforms:** Responsible for uploading uniform values to GPU programs with type-specific setters (floats, vectors, matrices). It applies caching strategies to minimize redundant uniform updates [src/renderers/webgl/WebGLUniforms.js]().
- **WebGLMaterials:** Integrates material property updates with uniform preparation [src/renderers/webgl/WebGLMaterials.js]().

### Background Rendering

The background subsystem [src/renderers/webgl/WebGLBackground.js]() renders:

- Solid colors.
- Environment maps (cubemap or equirectangular).
- Handles background rotations using matrix uniforms.
- Efficiently switches materials or shaders only when needed.

### Resource Coordination Diagram

```mermaid
graph LR
    WebGLRenderer["WebGLRenderer"] --> WebGLTextures["WebGLTextures"]
    WebGLRenderer --> WebGLAttributes["WebGLAttributes"]
    WebGLRenderer --> WebGLGeometries["WebGLGeometries"]
    WebGLRenderer --> WebGLObjects["WebGLObjects"]
    WebGLRenderer --> WebGLState["WebGLState"]
    WebGLRenderer --> WebGLPrograms["WebGLPrograms"]
    WebGLRenderer --> WebGLMaterials["WebGLMaterials"]
    WebGLRenderer --> WebGLUniforms["WebGLUniforms"]
```

Sources:  
[src/renderers/WebGLRenderer.js:423-459](),  
[src/renderers/webgl/WebGLAttributes.js](),  
[src/renderers/webgl/WebGLGeometries.js](),  
[src/renderers/webgl/WebGLObjects.js:1-58](),  
[src/renderers/webgl/WebGLTextures.js:7](),  
[src/renderers/webgl/WebGLUniforms.js:1-346](),  
[src/renderers/webgl/WebGLBackground.js](),  
[src/renderers/webgl/WebGLPrograms.js:16-80]()

---

## XR Support and Context Handling

### WebXR Integration

The renderer seamlessly integrates with `WebXRManager` [src/renderers/webxr/WebXRManager.js]() to support virtual and augmented reality rendering modes:

- When XR sessions are active, `render()` uses camera arrays and framebuffers provided by the XR API.
- Render loops are scheduled and synchronized with device refresh rates via `setAnimationLoop()` [src/renderers/WebGLRenderer.js:1567]().
- Background rendering adjusts based on XR session blend modes to correctly composite backgrounds [src/renderers/webgl/WebGLBackground.js:62-72]().

### WebGL Context Loss and Restoration

The renderer hooks into WebGL context loss and restoration events [src/renderers/WebGLRenderer.js:1086-1106]():

- Upon context loss, rendering halts and internal GPU caches are disposed via `WebGLProperties.dispose()`.
- On restoration, all subsystems are re-initialized (`initGLContext()` called again), and application data/resources must be re-uploaded.
- This recovery mechanism ensures robustness in environments where GPU resets or context losses are possible.

### Framebuffer Utilities

- **copyFramebufferToTexture():** Copies pixels from the current framebuffer into a specified texture’s mip level via `gl.copyTexSubImage2D` [src/renderers/WebGLRenderer.js:1015-1028]().
- **setRenderTarget():** Switches the rendering output to a given `WebGLRenderTarget` or backbuffer [src/renderers/WebGLRenderer.js:2787]().

Sources:  
[src/renderers/WebGLRenderer.js:1015-1028](),  
[src/renderers/WebGLRenderer.js:1086-1106](),  
[src/renderers/WebGLRenderer.js:1096](),  
[src/renderers/WebGLRenderer.js:1567](),  
[src/renderers/WebGLRenderer.js:1608](),  
[src/renderers/WebGLRenderer.js:2787](),  
[src/renderers/webxr/WebXRManager.js](),  
[src/renderers/webgl/WebGLBackground.js:62-72]()

---

## Summary

The `WebGLRenderer` provides a comprehensive, robust, and efficient rendering engine built atop WebGL 2. It manages a complex pipeline that transforms a Three.js scene graph into GPU commands while minimizing CPU-GPU state changes and maximizing throughput through strategic sorting and batching.

Key features include:

- Strict WebGL 2-only support ensuring advanced GPU features.
- Lifecycle management with subsystem initialization and restoration.
- Sophisticated resource management for geometry, textures, and shaders.
- Render list segregation and sorting for transparency and opaque passes.
- Support for shadows, transmission materials, and physically based shading.
- Seamless integration with WebXR APIs for immersive VR and AR experiences.
- Resilient context loss recovery mechanisms.

This architectural design enables Three.js to deliver performant real-time graphics across a wide range of devices and use cases.

Sources: [src/renderers/WebGLRenderer.js]()

---

# Page: Shader Compilation & Programs

# Shader Compilation & Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgl_custom_attributes_lines.jpg
- examples/screenshots/webgl_modifier_tessellation.jpg
- src/animation/AnimationMixer.js
- src/animation/AnimationObjectGroup.js
- src/animation/PropertyBinding.js
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/extras/Earcut.js
- src/loaders/MaterialLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/math/Cylindrical.js
- src/math/Interpolant.js
- src/math/Spherical.js
- src/math/interpolants/CubicInterpolant.js
- src/math/interpolants/DiscreteInterpolant.js
- src/math/interpolants/LinearInterpolant.js
- src/math/interpolants/QuaternionLinearInterpolant.js
- src/renderers/WebGLRenderer.js
- src/renderers/shaders/ShaderChunk.js
- src/renderers/shaders/ShaderChunk/bumpmap_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/clearcoat_normal_fragment_maps.glsl.js
- src/renderers/shaders/ShaderChunk/dithering_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/normal_fragment_begin.glsl.js
- src/renderers/shaders/ShaderChunk/normal_fragment_maps.glsl.js
- src/renderers/shaders/ShaderChunk/normalmap_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/uv_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/uv_pars_vertex.glsl.js
- src/renderers/shaders/ShaderChunk/uv_vertex.glsl.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/shaders/ShaderLib/depth.glsl.js
- src/renderers/shaders/ShaderLib/linedashed.glsl.js
- src/renderers/shaders/ShaderLib/meshbasic.glsl.js
- src/renderers/shaders/ShaderLib/meshlambert.glsl.js
- src/renderers/shaders/ShaderLib/meshmatcap.glsl.js
- src/renderers/shaders/ShaderLib/meshnormal.glsl.js
- src/renderers/shaders/ShaderLib/meshphong.glsl.js
- src/renderers/shaders/ShaderLib/meshphysical.glsl.js
- src/renderers/shaders/ShaderLib/meshtoon.glsl.js
- src/renderers/shaders/ShaderLib/points.glsl.js
- src/renderers/shaders/ShaderLib/shadow.glsl.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniforms.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js
- test/unit/src/math/Interpolant.tests.js

</details>



This page documents the shader compilation subsystem used by `WebGLRenderer`: how GLSL programs are assembled from reusable snippets, compiled, cached, and managed throughout their lifecycle. It covers `WebGLProgram`, `WebGLPrograms`, `ShaderLib`, `UniformsLib`, and the `ShaderChunk` registry.

For details on how the renderer drives the render loop that invokes this system, see WebGL Rendering Pipeline. For the WebGPU/TSL-based alternative shader system, see WebGPU & Node-Based Materials. For how materials expose their shader parameters, see Material System.

---

## System Overview

Every draw call requires a linked WebGL program. Three.js avoids redundant compilations by caching programs keyed by a hash of shader-affecting parameters. The compilation subsystem consists of three primary layers.

**Shader Compilation System Architecture**

```mermaid
graph TB
  subgraph "Static GLSL Sources"
    ShaderChunk["ShaderChunk"]
    ShaderLib["ShaderLib"]
    UniformsLib["UniformsLib"]
  end

  subgraph "WebGLPrograms Manager"
    getParameters["WebGLPrograms.getParameters()"]
    getProgramCacheKey["WebGLPrograms.getProgramCacheKey()"]
    acquireProgram["WebGLPrograms.acquireProgram()"]
    programsMap["programsMap (cache)"]
    WebGLShaderCache["WebGLShaderCache"]
  end

  subgraph "WebGLProgram Constructor"
    resolveIncludes["WebGLProgram.resolveIncludes()"]
    generateDefines["WebGLProgram.generateDefines()"]
    replaceLightNums["WebGLProgram.replaceLightNums()"]
    WebGLShader["WebGLShader"]
    WebGLUniforms["WebGLUniforms"]
    fetchAttributeLocations["WebGLProgram.fetchAttributeLocations()"]
  end

  ShaderLib --> getParameters
  UniformsLib --> ShaderLib
  getParameters --> getProgramCacheKey
  WebGLShaderCache --> getProgramCacheKey
  getProgramCacheKey --> programsMap
  programsMap --> acquireProgram
  acquireProgram --> resolveIncludes
  ShaderChunk --> resolveIncludes
  resolveIncludes --> generateDefines
  generateDefines --> replaceLightNums
  replaceLightNums --> WebGLShader
  WebGLShader --> WebGLUniforms
  WebGLShader --> fetchAttributeLocations
```
Sources: [src/renderers/WebGLRenderer.js:42-42](), [src/renderers/webgl/WebGLPrograms.js:16-118](), [src/renderers/webgl/WebGLProgram.js:1-235](), [src/renderers/shaders/ShaderLib.js:9-105]()

---

## ShaderChunk — GLSL Snippet Registry

`ShaderChunk` is a flat dictionary object containing GLSL source code snippets used as building blocks for shader programs. Chunks represent reusable pieces of GLSL such as functions, structs, or code blocks related to specific features (e.g. normal maps, fog, shadows). 

Three.js shaders use the GLSL preprocessor directive `#include <chunk_name>` to incorporate these chunks modularly. This system encourages reuse and consistent functionality across different built-in materials.

- **Chunk Types:**
  - Reusable code snippets for injection (`*_pars_vertex`, `*_vertex`, `*_frag`)
  - Complete shader programs for materials (`basic_vert`, `basic_frag`)

**Include Resolution**  
`WebGLProgram` performs recursive string substitution replacing `#include <chunk_name>` directives by the corresponding chunk source code from `ShaderChunk`.

Sources: [src/renderers/webgl/WebGLProgram.js:3-3]()

---

## ShaderLib — Built-in Shader Definitions

`ShaderLib` contains built-in shader program definitions, keyed by shader identifiers (e.g., `basic`, `lambert`, `phong`). Each entry defines:

- `uniforms`: Uniform variable declarations and default values merged from `UniformsLib`.
- `vertexShader`: Vertex shader GLSL source string.
- `fragmentShader`: Fragment shader GLSL source string.

This standard set supports all core materials such as `MeshBasicMaterial`, `MeshPhongMaterial`, `MeshStandardMaterial`, and others. The mapping from material type to `ShaderLib` entry occurs in `WebGLPrograms`.

Example mappings:
- `MeshBasicMaterial` → `basic`
- `MeshLambertMaterial` → `lambert`
- `MeshPhongMaterial` → `phong`
- `MeshStandardMaterial` & `MeshPhysicalMaterial` → `physical`

This arrangement enables using standardized shaders with consistent uniforms and features, enabling efficient management and extension.

Sources: [src/renderers/shaders/ShaderLib.js:9-146](), [src/renderers/webgl/WebGLPrograms.js:26-42]()

---

## UniformsLib — Shared Uniform Groups

`UniformsLib` provides sets of commonly used uniform declarations to facilitate reuse and uniformity across shader programs:

- Common material uniforms (color, opacity, maps)
- Lighting data (directional, point, spot lights)
- Fog parameters
- Environment map properties
- Shadow map parameters
- Special extensions like gradient maps, transmission, clearcoat

Uniforms from these libs are merged into `ShaderLib` and also used by custom shaders and materials for consistent expected uniform blocks.

Sources: [src/renderers/shaders/ShaderLib.js:9-105]()

---

## WebGLPrograms — Program Cache Manager

The `WebGLPrograms` class manages the lifecycle of shader programs: extracting material and scene parameters, building cache keys, compiling or fetching cached compiled programs (`WebGLProgram` instances).

**Key Responsibilities:**

- **Parameter Extraction (`getParameters`)**  
  Gathers all state impacting shader compilation:
  - Material flags (e.g., map presence, normal map, alpha test)
  - Lighting counts and types
  - Geometry attributes (morph targets, instancing)
  - Renderer configuration (precision, tone mapping, logarithmic depth)
  - Shadow properties

- **Cache Key Generation (`getProgramCacheKey`)**  
  Creates a string key uniquely representing shader-affecting parameters.

- **Program Acquisition (`acquireProgram`)**  
  Checks the cache for existing compiled shaders. If missing, constructs and compiles new `WebGLProgram`.

**Supporting Structures:**

- Internal cache `programsMap` associates keys with `WebGLProgram` objects.
- `WebGLShaderCache` caches parsed shader code for custom shader stages.

This system reduces overhead by reusing existing programs wherever possible, maintaining at most one program per unique parameter set.

Sources: [src/renderers/WebGLRenderer.js:42-42](), [src/renderers/webgl/WebGLPrograms.js:16-187]()

---

## WebGLProgram — Individual Program Lifecycle

A `WebGLProgram` instance corresponds to a single linked WebGL program created from vertex and fragment shader sources.

### Key Steps in Program Creation:

1. **Include Resolution:**  
   The source GLSL code undergoes recursive parsing to replace `#include <...>` with corresponding `ShaderChunk` snippets.

2. **Defines Generation:**  
   Shader `#define` directives are constructed from material and renderer parameters to configure compile-time options.

3. **Light and Clipping Number Replacements:**  
   Numeric shader constants like `NUM_POINT_LIGHTS` are replaced with actual counts for optimized compilation.

4. **Encoding and Tone Mapping Functions:**  
   Utility GLSL functions for color space transformations and tone mapping are injected as needed.

5. **Shader Compilation and Linking:**  
   - Vertex and fragment shaders are separately compiled via `WebGLShader`.
   - The compiled shaders are attached to a WebGL program which is then linked.
   - Attribute locations and uniform blocks are queried and cached.

6. **Uniforms Setup:**  
   `WebGLUniforms` wraps uniform locations and supports efficient uniform uploading.

### Program Error Handling & Monitoring

- Compilation and linking are error-checked if `renderer.debug.checkShaderErrors` is enabled.
- Extension `KHR_parallel_shader_compile` is used, if available, to compile shaders asynchronously in parallel.
- Errors are harvested and formatted with line context for easier debugging.
- A user callback for shader errors can be registered.

**Program Initialization Sequence**

```mermaid
sequenceDiagram
  participant WebGLPrograms as "WebGLPrograms"
  participant WebGLProgram as "WebGLProgram"
  participant WebGLShader as "WebGLShader"
  participant gl as "WebGL2RenderingContext"

  WebGLPrograms->>WebGLProgram: "new WebGLProgram(material, parameters)"
  WebGLProgram->>WebGLProgram: "resolveIncludes(vertexShaderSource, fragmentShaderSource)"
  WebGLProgram->>WebGLProgram: "generateDefines(parameters)"
  WebGLProgram->>WebGLProgram: "replaceLightNums(processedShaderSource)"
  WebGLProgram->>gl: "gl.createProgram()"
  WebGLProgram->>WebGLShader: "compileShader(vertexSource)"
  WebGLProgram->>WebGLShader: "compileShader(fragmentSource)"
  WebGLProgram->>gl: "gl.attachShader(program, vertexShader)"
  WebGLProgram->>gl: "gl.attachShader(program, fragmentShader)"
  WebGLProgram->>gl: "gl.linkProgram(program)"
  WebGLPrograms->>WebGLProgram: "fetchUniformsAndAttributes()"
```

Sources: [src/renderers/webgl/WebGLPrograms.js:16-187](), [src/renderers/webgl/WebGLProgram.js:1-235]()

---

## GLSL Preprocessing Details

The preprocessing of shader source in `WebGLProgram` involves several transform steps before compiling:

### 1. Include Resolution

- Uses regular expressions to find `#include <chunk_name>` directives.
- Recursively replaces includes with GLSL snippets from `ShaderChunk` dictionary.

### 2. Defines Injection

- Constructs strings like `#define NAME VALUE` for each relevant parameter.
- Parameters that are `false` are skipped.
- These lines are inserted at the start of shader sources to conditionally enable features.

### 3. Light Number Replacement

- Predefined tokens in shaders such as `NUM_POINT_LIGHTS` get replaced by actual numbers reflecting scene lighting complexity.
- This yields compiler constants improving shader branching efficiency.

### 4. Encoding & Tone Mapping Injection

- Generates GLSL functions for color encoding spaces (e.g. Linear, sRGB) via `getTexelEncodingFunction`.
- Appends appropriate tone mapping GLSL functions for HDR workflows.
- Adds luminance calculation functions using color management.

These preprocess steps produce final GLSL source strings ready for WebGL compilation.

Sources: [src/renderers/webgl/WebGLProgram.js:15-234]()

---

## Material to Compiled WebGL Program — Complete Flow

The typical flow from a material to a compiled WebGL program in the renderer is:

```mermaid
flowchart TD
  render["WebGLRenderer.render(...)"] --> getParams["WebGLPrograms.getParameters(material, scene, object, lights...)"]
  getParams --> getKey["WebGLPrograms.getProgramCacheKey(parameters)"]
  getKey --> cacheLookup{{"programsMap.get(cacheKey)"}}
  cacheLookup -->|"Hit"| returnProg["Return cached WebGLProgram"]
  cacheLookup -->|"Miss"| construct["new WebGLProgram(material, parameters)"]
  construct --> resolve["WebGLProgram.resolveIncludes()"]
  resolve --> defines["WebGLProgram.generateDefines()"]
  defines --> replaceNums["WebGLProgram.replaceLightNums()"]
  replaceNums --> compile["Compile & Link shader"]
  compile --> store["programsMap.set(cacheKey, program)"]
  store --> returnProg
```

### Material Uniform Parameter Flow

The uniform values for materials are refreshed per draw call before rendering by `WebGLMaterials.refreshMaterialUniforms`. This function updates the uniform values passed to compiled shaders, including texture matrices for samplers, colors, lighting coefficients, and other dynamic states.

This clear division between uniform updates and shader program compilation enables reuse of compiled GPU programs without recompilation when uniforms change.

Sources: [src/renderers/WebGLRenderer.js:42-42](), [src/renderers/webgl/WebGLPrograms.js:54-187](), [src/renderers/webgl/WebGLMaterials.js:42-136]()

---

## Program Lifecycle & Resource Management

- **Error Checking & Debugging:**  
  Via `renderer.debug.checkShaderErrors` flag, compilation and linking errors are captured and reported. A callback `renderer.debug.onShaderError` can be installed for custom error handling.

- **Shader Parallel Compilation:**  
  Using the `KHR_parallel_shader_compile` extension, available on some platforms, shaders are compiled asynchronously, reducing hitching during rendering start.

- **Cache Invalidation:**  
  Changes to material state or renderer parameters that impact shader generation cause flags like `material.needsUpdate` to be set. This triggers recompilation to refresh the WebGL program.

- **Reference Counting:**  
  WebGL programs are tracked for usage to allow safe disposal and avoid leaking GPU resources.

This lifecycle management ensures efficient resource usage without unnecessary recompilation or GPU uploads.

Sources: [src/renderers/WebGLRenderer.js:177-196](), [src/renderers/webgl/WebGLProgram.js:10-82]()

---

# Summary

Three.js encapsulates WebGL shader management cleanly into a modular system based on:

- **Shader chunks** for reusable GLSL.
- **ShaderLib** with standard built-in shaders.
- **UniformsLib** for managing shared uniform declarations.
- **WebGLPrograms** for managing program caching keyed by material and renderer state.
- **WebGLProgram** for GLSL preprocessing, compiling, linking, and uniform handling.

This architecture optimizes GPU resource usage via caching and incremental updates, supports flexible material customization, and makes shader compilation robust and manageable for complex scenes.

# References

| Concept / Class        | Code Location                                             |
|-----------------------|------------------------------------------------------------|
| WebGLRenderer         | `src/renderers/WebGLRenderer.js:42-42`                     |
| WebGLPrograms         | `src/renderers/webgl/WebGLPrograms.js:16-187`              |
| WebGLProgram          | `src/renderers/webgl/WebGLProgram.js:1-235`                |
| ShaderChunk           | `src/renderers/shaders/ShaderChunk.js:1-92`                |
| ShaderLib             | `src/renderers/shaders/ShaderLib.js:9-146`                  |
| UniformsLib           | `src/renderers/shaders/ShaderLib.js:9-105`                  |
| WebGLMaterials        | `src/renderers/webgl/WebGLMaterials.js:42-136`             |

---

Sources:  
[src/renderers/WebGLRenderer.js:42-42](),  
[src/renderers/webgl/WebGLPrograms.js:16-187](),  
[src/renderers/webgl/WebGLProgram.js:1-235](),  
[src/renderers/shaders/ShaderLib.js:9-146](),  
[src/renderers/shaders/ShaderChunk.js:1-92](),  
[src/renderers/webgl/WebGLMaterials.js:42-136]()

---

# Page: WebGL State & Resource Management

# WebGL State & Resource Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/models/nrrd/README.txt
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgl_materials_cubemap_dynamic.jpg
- examples/webgl_materials_cubemap_dynamic.html
- examples/webgl_multiple_scenes_comparison.html
- manual/examples/tips-preservedrawingbuffer.html
- src/cameras/ArrayCamera.js
- src/cameras/Camera.js
- src/cameras/CubeCamera.js
- src/cameras/OrthographicCamera.js
- src/cameras/PerspectiveCamera.js
- src/cameras/StereoCamera.js
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/extras/DataUtils.js
- src/extras/ImageUtils.js
- src/extras/PMREMGenerator.js
- src/extras/ShapeUtils.js
- src/extras/core/Interpolations.js
- src/loaders/MaterialLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/nodes/accessors/Arrays.js
- src/nodes/accessors/Camera.js
- src/nodes/core/NodeUtils.js
- src/nodes/core/StructNode.js
- src/nodes/core/StructTypeNode.js
- src/nodes/functions/BSDF/DFGLUT.js
- src/nodes/functions/BSDF/EnvironmentBRDF.js
- src/nodes/pmrem/PMREMUtils.js
- src/renderers/WebGLCubeRenderTarget.js
- src/renderers/WebGLRenderTarget.js
- src/renderers/WebGLRenderer.js
- src/renderers/common/SampledTexture.js
- src/renderers/common/Sampler.js
- src/renderers/common/Storage3DTexture.js
- src/renderers/common/StorageArrayTexture.js
- src/renderers/common/StorageTexture.js
- src/renderers/common/extras/PMREMGenerator.js
- src/renderers/common/nodes/NodeSampledTexture.js
- src/renderers/common/nodes/NodeSampler.js
- src/renderers/shaders/DFGLUTData.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl-fallback/utils/WebGLConstants.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLExtensions.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webgpu/utils/WebGPUConstants.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js
- test/unit/src/extras/DataUtils.tests.js
- test/unit/src/renderers/webgl/WebGLExtensions.tests.js
- utils/generateDFGLUT.js

</details>



This page documents the low-level WebGL state caching and resource management systems within Three.js. These systems are critical for reducing redundant WebGL API calls, efficiently managing GPU resources such as geometry buffers and textures, and generating environment maps for PBR shading through PMREM.

---

## Overview

Three.js employs a "compare-before-call" caching strategy for WebGL global states. The JavaScript layer caches WebGL states and issues WebGL commands only when state changes are detected, reducing expensive GPU state-change calls and improving rendering performance.

Resource management responsibilities are delegated to specialized modules:

| Module                | Description                             | Key Responsibilities                                               |
| --------------------- | ------------------------------------- | ----------------------------------------------------------------- |
| **`WebGLState`**       | Caches WebGL states                    | Minimizes WebGL API calls via state caching and bind checks       |
| **`WebGLGeometries`**  | Manages `BufferGeometry` registration | Registers geometries, manages attribute buffers, handles disposal|
| **`WebGLAttributes`**  | Manages WebGL buffer objects           | Creates, updates, removes WebGL buffers corresponding to attributes|
| **`WebGLTextures`**    | Manages texture lifecycle and uploads | Handles texture internal formats, mipmaps, resizing and updates  |
| **`WebGLMaterials`**   | Updates material uniforms               | Efficiently updates uniform data before draw calls                |
| **`PMREMGenerator`**   | Generates prefiltered radiance maps    | Generates environment textures optimized for image-based lighting|

These modules coordinate tightly with rendering subsystems such as `WebGLRenderer`, `WebGLPrograms`, and scene graph entities to maintain consistent GPU resources.

Sources: [src/renderers/webgl/WebGLAttributes.js:1-237](), [src/renderers/webgl/WebGLGeometries.js:1-211](), [src/extras/PMREMGenerator.js:41-77]()

---

## Geometry & Attribute Management

Three.js represents mesh geometry with CPU-side `BufferGeometry` objects holding typed arrays, which must be uploaded to GPU buffers for rendering. This upload and management of GPU buffers is handled primarily by `WebGLGeometries` and `WebGLAttributes`.

### WebGLObjects Coordination

The `WebGLObjects` subsystem updates GPU-side geometry and mesh instance data once per render frame. During update calls, it delegates to `WebGLGeometries` to get or create GPU metadata for geometry and attributes.

Key behaviors:

- Registers new geometries, creating corresponding WebGL buffers.
- Updates attribute buffers if data is modified, optimizing partial updates.
- For instanced meshes, updates `instanceMatrix` and `instanceColor` buffers.
- For skinned meshes, triggers skeletal `Skeleton.update()` to update bone matrices before upload.

```mermaid
graph TD
    RenderLoop["WebGLRenderer.render()"] --> WebGLObjects["WebGLObjects.update( object )"]
    WebGLObjects --> WebGLGeometries["WebGLGeometries.get( object, geometry )"]
    WebGLGeometries --> WebGLAttributes["WebGLAttributes.update( attribute, bufferType )"]

    subgraph "Specialized Updates"
        InstancedMatrix["WebGLAttributes.update( object.instanceMatrix, gl.ARRAY_BUFFER )"]
        InstancedColor["WebGLAttributes.update( object.instanceColor, gl.ARRAY_BUFFER )"]
        Skeleton["Skeleton.update()"]

        WebGLObjects -- "if object.isInstancedMesh" --> InstancedMatrix
        WebGLObjects -- "if object.isInstancedMesh && object.instanceColor" --> InstancedColor
        WebGLObjects -- "if object.isSkinnedMesh" --> Skeleton
    end
```
Sources: [src/renderers/WebGLRenderer.js:27-58](), [src/renderers/webgl/WebGLAttributes.js:1-237]()

### WebGLAttributes & Buffer Management

`WebGLAttributes` manages the low-level WebGL buffer objects backing vertex attributes:

- **Buffer Creation**: For each attribute, creates a WebGL buffer (`gl.createBuffer()`) and uploads initial data using `gl.bufferData()` [src/renderers/webgl/WebGLAttributes.js:5-78]().
- **Efficient Updates**: Uses `buffer.subData()` when attributes have `updateRange` fields specifying partial updates, minimizing data transfer [src/renderers/webgl/WebGLAttributes.js:80-149]().
- **Interleaved Buffers**: Supports updating attributes backed by `InterleavedBuffer` instances by updating shared underlying buffers rather than individual attributes [src/renderers/webgl/WebGLAttributes.js:157-163]().
- **Versioning**: Attributes maintain a version counter (`version`) incremented via `needsUpdate` setter, driving update logic.

This efficient management ensures minimal buffer bandwidth and WebGL calls to keep buffer data in sync with CPU-side geometry.

Sources: [src/renderers/webgl/WebGLAttributes.js:1-237](), [src/renderers/WebGLRenderer.js:27-30]()

---

## WebGLState Architecture

`WebGLState` encapsulates the full WebGL rendering context global state with comprehensive caching to minimize state changes.

### Specialized Buffer State Objects

Three internal classes shadow WebGL buffer state and mask settings, performing lazy updates only when values change:

| Buffer          | Description                                   | Key Methods                                        |
| --------------- | --------------------------------------------- | ------------------------------------------------- |
| **ColorBuffer** | Manages color write mask and clear color      | `setMask()`, `setClear()`                          |
| **DepthBuffer** | Manages depth testing parameters and function | `setTest()`, `setMask()`, `setFunc()`, `setReversed()` |
| **StencilBuffer** | Tracks stencil test and operations           | `setTest()`, `setMask()`, `setFunc()`, `setOp()` |

### Reversed Depth Handling

The depth buffer supports a reversed depth range mode (where far plane clip is at near depth value, i.e., depth = 1.0) to improve floating-point depth precision. This requires mapping depth test functions to reversed equivalents using a lookup table `ReversedDepthFuncs`.

Sources: [src/renderers/webgl/WebGLState.js:1-310]()

---

## Texture & Render Target Management

### WebGLTextures

`WebGLTextures` oversees all texture objects sent to the GPU:

- Tracks texture uploads, avoiding redundant calls by caching texture states.
- Resizes textures dynamically if exceeding limitations like `maxTextureSize`.
- Automatically determines appropriate internal formats according to texture type, format, and color space.
- Generates mipmaps if requested and supported by the texture filter mode.
- Supports various texture targets: 2D, Cube Map, 3D textures, and 2D Array textures.

Diagram illustrating texture update flow:

```mermaid
graph LR
    subgraph "Natural Language Space"
        TextureObj["Texture Instance"]
        UpdateFlag["Mark for Update"]
        Upload["GPU Transfer"]
    end

    subgraph "Code Entity Space"
        T_Class["Texture.js"]
        T_NeedsUpdate["Texture.needsUpdate = true"]
        W_Textures["WebGLTextures.js"]
        GL_Call["gl.texImage2D() / gl.texSubImage2D()"]
    end

    TextureObj -.-> T_Class
    UpdateFlag -.-> T_NeedsUpdate
    T_NeedsUpdate --> W_Textures
    W_Textures --> GL_Call
```
Sources: [src/textures/Texture.js:32-221](), [src/renderers/webgl/WebGLTextures.js:7-195]()

### Render Targets

The `WebGLRenderTarget` and `WebGLCubeRenderTarget` classes allow rendering into textures rather than the default framebuffer. 

- `WebGLRenderTarget` wraps an offscreen framebuffer with attached 2D texture(s) for color output, optionally with depth and stencil.
- `WebGLCubeRenderTarget` manages cube map framebuffers and textures, allowing environment map capture or dynamic skyboxes.

Operations such as `setRenderTarget()` on the renderer bind the appropriate framebuffer and configure viewport and scissor, coordinating with cached WebGL state.

Render target binding flow diagram:

```mermaid
graph TD
    Renderer["WebGLRenderer.setRenderTarget( target )"] --> State["WebGLState.bindFramebuffer( target )"]
    Renderer --> Textures["WebGLTextures.setupRenderTarget( target )"]
    State --> GL["gl.bindFramebuffer()"]
```
Sources: [src/renderers/WebGLRenderTarget.js:1-34](), [src/renderers/WebGLCubeRenderTarget.js:1-40]()

---

## WebGLMaterials Uniform Updates

`WebGLMaterials` prepares and updates shader uniforms before rendering:

- Extracts material parameters, and scene context (lights, environment, fog) to derive uniform values.
- Maps material types (e.g., `MeshStandardMaterial`) to shader programs from `ShaderLib`.
- Merges standard uniform blocks (common uniforms like model matrix, view matrix, lights) to the active uniform set.
- Updates the GPU uniform blocks/buffers efficiently, only when data changes.

This updates the GLSL shader uniforms to correspond with material settings and scene state reflecting lights, camera, and environment.

Sources: [src/renderers/webgl/WebGLMaterials.js:11-136]()

---

## PMREMGenerator

The `PMREMGenerator` is specialized for creating Prefiltered Mipmapped Radiance Environment Maps (PMREM), used for physically-based image-based lighting:

- Generates cube render targets with mipmap levels representing GGX-filtered radiance at different roughness levels.
- Uses GGX VNDF (Visible Normal Distribution Function) importance sampling following Heitz (2018) for accurate PBR lighting [src/extras/PMREMGenerator.js:41-52]().
- Supports input from Scenes (`fromScene()`), equirectangular textures (`fromEquirectangular()`) and cube maps (`fromCubemap()`).
- Automatically sets cube face resolutions and mipmap counts to cover diffuse irradiance levels with a minimum LOD resolution.

Diagram illustrating PMREM generation modules and flow:

```mermaid
graph TD
    SceneInput["Scene Input"]
    EquirectInput["Equirectangular Texture"]
    CubemapInput["Cubemap Texture"]

    SceneInput --> PMREM["PMREMGenerator.fromScene()"]
    EquirectInput --> PMREM["PMREMGenerator.fromEquirectangular()"]
    CubemapInput --> PMREM["PMREMGenerator.fromCubemap()"]

    PMREM --> CubeRenderTarget["WebGLCubeRenderTarget (PMREM output)"]
    PMREM -.-> GGXFiltering["GGX VNDF Filtering"]
    PMREM -.-> GaussianBlur["Optional Gaussian Blur"]

    GGXFiltering --> PMREM
    GaussianBlur --> PMREM
```
Sources: [src/extras/PMREMGenerator.js:41-190]()

---

## Resource Lifecycle & Disposal

Resource management is tightly coupled with event disposal semantics to allow timely GPU resource freeing:

- **Geometry Disposal**: When a `BufferGeometry` is disposed, it triggers `dispose` events listened to by `WebGLGeometries`. This results in WebGL buffer deletions (`gl.deleteBuffer()`) for all associated attribute buffers [src/renderers/webgl/WebGLGeometries.js:1-211]().
- **Texture Disposal**: Calling `Texture.dispose()` dispatches a `dispose` event which is handled by `WebGLTextures` to delete GPU texture objects and remove references.

The disposal event pipeline ensures GPU memory is reclaimed once resources are no longer used, preventing leaks.

```mermaid
graph LR
    subgraph "Natural Language Space"
        FreeMem["Dispose Geometry"]
        Signal["Trigger Event"]
        CleanGPU["Remove WebGL Buffer"]
    end

    subgraph "Code Entity Space"
        BG_Dispose["BufferGeometry.dispose()"]
        ED_Dispatch["EventDispatcher.dispatchEvent('dispose')"]
        W_Geom["WebGLGeometries"]
        GL_Delete["gl.deleteBuffer()"]
    end

    FreeMem -.-> BG_Dispose
    BG_Dispose --> ED_Dispatch
    ED_Dispatch --> W_Geom
    W_Geom --> GL_Delete
```
Sources: [src/renderers/webgl/WebGLGeometries.js:1-211](), [src/textures/Texture.js:1-221]()

---

# Summary

This page detailed the core subsystems managing WebGL state caching and GPU resource lifecycles within Three.js, covering geometry buffer management, efficient attribute updates, texture handling and resizes, uniforms and materials updates, environment map prefiltering with PMREM, render targets management, and resource disposal patterns. These mechanisms are foundational to the renderer's performance and correctness.

---

# Page: Lighting & Shadow System

# Lighting & System 3.4 (Lighting & Shadow System)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/csm/CSM.js
- examples/jsm/csm/CSMFrustum.js
- examples/jsm/csm/CSMHelper.js
- examples/jsm/csm/CSMShader.js
- examples/jsm/csm/CSMShadowNode.js
- examples/jsm/lighting/LightProbeGrid.js
- examples/jsm/lighting/LightProbeGridUtils.js
- examples/jsm/lighting/LightProbeGridWebGL.js
- examples/jsm/lights/SunLight.js
- examples/jsm/lights/SunLightNode.js
- examples/jsm/lights/SunLightShadow.js
- examples/jsm/lights/SunShadowNode.js
- examples/jsm/tsl/lighting/DynamicLightsNode.js
- examples/jsm/tsl/shadows/TileShadowNode.js
- examples/jsm/tsl/shadows/TileShadowNodeHelper.js
- examples/screenshots/webgl_lightprobes_sponza.jpg
- examples/screenshots/webgl_shadowmap_csm.jpg
- examples/screenshots/webgpu_lightprobes_sponza.jpg
- examples/screenshots/webgpu_lights_sunlight.jpg
- examples/screenshots/webgpu_shadowmap_csm.jpg
- examples/screenshots/webgpu_xr_shadows.jpg
- examples/webgl_lightprobes_sponza.html
- examples/webgl_lights_sunlight.html
- examples/webgl_shadowmap_csm.html
- examples/webgpu_lightprobes_sponza.html
- examples/webgpu_lights_sunlight.html
- examples/webgpu_shadowmap_csm.html
- examples/webgpu_xr_shadows.html
- src/lights/AmbientLight.js
- src/lights/DirectionalLight.js
- src/lights/DirectionalLightShadow.js
- src/lights/HemisphereLight.js
- src/lights/Light.js
- src/lights/LightProbe.js
- src/lights/LightShadow.js
- src/lights/PointLight.js
- src/lights/PointLightShadow.js
- src/lights/RectAreaLight.js
- src/lights/SpotLight.js
- src/lights/SpotLightShadow.js
- src/nodes/core/PropertyNode.js
- src/nodes/functions/PhysicalLightingModel.js
- src/nodes/lighting/PointShadowNode.js
- src/nodes/lighting/ShadowBaseNode.js
- src/nodes/lighting/ShadowFilterNode.js
- src/nodes/lighting/ShadowNode.js
- src/renderers/common/nodes/NodeLibrary.js
- src/renderers/shaders/ShaderChunk/aomap_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/bsdfs.glsl.js
- src/renderers/shaders/ShaderChunk/common.glsl.js
- src/renderers/shaders/ShaderChunk/iridescence_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/lights_fragment_begin.glsl.js
- src/renderers/shaders/ShaderChunk/lights_pars_begin.glsl.js
- src/renderers/shaders/ShaderChunk/lights_physical_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/shadowmap_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/transmission_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/transmission_pars_fragment.glsl.js
- src/renderers/shaders/ShaderLib/vsm.glsl.js
- src/renderers/webgl/WebGLLights.js
- src/renderers/webgl/WebGLRenderStates.js
- src/renderers/webgl/WebGLShadowMap.js
- src/renderers/webgpu/nodes/BasicNodeLibrary.js
- src/renderers/webgpu/nodes/StandardNodeLibrary.js

</details>



This section documents the implementation and state management of the lighting and shadow systems in Three.js, focusing on:

- `WebGLLights` for managing lights and their uniform data
- Light types and their handling
- Light sorting to optimize rendering order
- `WebGLShadowMap` for shadow map rendering including support for VSM and PCF shadow types
- Cascade Shadow Maps (`CSM`) and tiled shadow nodes (`TileShadowNode`) for improved directional light shadows with cascaded frusta or tiles
- Node-based shadowing with `ShadowNode` supporting WebGPU and advanced pipelines
- Clustered lighting and light probes (`LightProbeGrid`, `LightProbe`)
- The physically based lighting model as defined in the shader code and node functions

---

## System Architecture Overview

The lighting & shadow system is composed of the following key components:

- **`WebGLLights`**: Manages per-frame state of all lights, caching their uniforms and shadow data, performing sorting and setup for WebGL rendering `[src/renderers/webgl/WebGLLights.js:159-221]()`.
- **`WebGLShadowMap`**: Responsible for rendering shadow maps for lights that cast shadows with support for various shadow filtering techniques `[src/renderers/webgl/WebGLShadowMap.js:35-226]()`.
- **`CSM` / `TileShadowNode`**: Splits directional or parallel light shadows into cascades or tiles for enhanced shadow quality close to the camera `[examples/jsm/csm/CSM.js:32-191]()`, `[examples/jsm/tsl/shadows/TileShadowNode.js:56-105]()`.
- **TSL Node System ShadowNodes**: Node-based abstraction layering on the physical light and shadow model with node materials `[src/nodes/lighting/ShadowNode.js:129-205]()`.
- **Shader chunks & BRDFs**: GLSL code implementing the physical lighting equations and shadow sampling/filtering `[src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js:1-211]()`.

```mermaid
graph TB
    subgraph SceneData
        Lights["Scene Lights Array"]
        ShadowCasters["Shadow Casting Objects"]
    end

    subgraph WebGLLightsManagement
        Lights --> WebGLLightsSetup["WebGLLights.setup()"]
        WebGLLightsSetup --> LightState["Light Uniforms & Shadow State"]
    end

    subgraph ShadowMapRenderPipeline
        ShadowCasters --> WebGLShadowMap["WebGLShadowMap.render()"]
        WebGLShadowMap --> DepthMaterials["Depth & Distance Materials"]
        WebGLShadowMap --> VSMBlur["VSM Vertical & Horizontal Blur Passes"]
    end

    LightState --> GLSLShaderChunks["ShaderChunk: Physical Lights & Shadows"]
    LightState --> CSMManager["CSM: Cascade Shadow Map System"]
    LightState --> NodeBasedShadow["ShadowNode & ShadowFilterNode (TSL)"]

    GLSLShaderChunks --> FragmentShaderLighting["Fragment Shader Lighting Loop (lights_fragment_begin.glsl.js)"]
```

Sources: `[src/renderers/webgl/WebGLLights.js:159-221]`, `[src/renderers/webgl/WebGLShadowMap.js:35-226]`, `[examples/jsm/csm/CSM.js:32-191]`, `[src/nodes/lighting/ShadowNode.js:37-115]`, `[src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js:1-211]`

---

## Light State Management

### `WebGLLights`: Organization and Uniform Caching

The `WebGLLights` module (`[src/renderers/webgl/WebGLLights.js:159]`) is central to managing scene lights each frame. It ingests lights from the scene graph, organizes them by type, caches uniforms used by shaders, and handles shadow-related states.

Internally, `WebGLLights` uses two helper caches:
- **`UniformsCache`:** Holds uniform-like objects per light to store dynamic data like color, position, and direction `[src/renderers/webgl/WebGLLights.js:8-82]()`.
- **`ShadowUniformsCache`:** Holds shadow-related uniform data like bias, shadow intensity, shadow map size, and camera parameters `[src/renderers/webgl/WebGLLights.js:84-147]()`.

Lights are sorted via `shadowCastingAndTexturingLightsFirst()` to prioritize shadow-casting and texture-mapped lights `[src/renderers/webgl/WebGLLights.js:153-157]()`.

```mermaid
graph LR
    subgraph Uniform Caches
        UniformsCache["UniformsCache (per-light id)"]
        ShadowUniformsCache["ShadowUniformsCache"]
    end
    
    Lights["Scene Lights"] --> Sort["shadowCastingAndTexturingLightsFirst()"]

    Sort --> Categorize["Categorize by Light Types"]
    
    Categorize -->|SunLight/DirectionalLight| UniformsCache
    Categorize -->|SpotLight| UniformsCache
    Categorize -->|PointLight| UniformsCache
    Categorize -->|HemisphereLight| UniformsCache
    Categorize -->|RectAreaLight| UniformsCache

    UniformsCache --> UpdateUniforms["Update Uniform Data"]
    ShadowUniformsCache --> UpdateShadowUniforms["Update Shadow Uniform Data"]
```

#### Light Types and Uniform Structures

Each light type corresponds to custom uniform collections:

| Light Type         | Key Uniform Properties                                              | Notes                              |
|--------------------|-------------------------------------------------------------------|-----------------------------------|
| `DirectionalLight` | `color`, `direction`                                              | Directional infinite light         |
| `SpotLight`        | `color`, `position`, `direction`, `distance`, `coneCos`, `penumbraCos`, `decay` | Spot cone with falloff             |
| `PointLight`       | `color`, `position`, `distance`, `decay`                         | Omnidirectional point source       |
| `HemisphereLight`  | `direction`, `skyColor`, `groundColor`                            | Ambient hemispheric light          |
| `RectAreaLight`    | `color`, `position`, `halfWidth`, `halfHeight`                   | Physically accurate area light     |

Sources: `[src/renderers/webgl/WebGLLights.js:8-147]`, `[src/renderers/webgl/WebGLLights.js:159-304]`

---

## Shadow Map Rendering

### `WebGLShadowMap`: Shadow Map Generation

`WebGLShadowMap` (`[src/renderers/webgl/WebGLShadowMap.js:35]`) manages rendering shadows by rendering depth from lights' viewpoints onto render targets:
- Uses `MeshDepthMaterial` and `MeshDistanceMaterial` to render depth or distance information `[src/renderers/webgl/WebGLShadowMap.js:44-45]()`.
- Supports cube map shadow maps for `PointLight`.
- Handles filtering types like PCF (Percentage Closer Filtering) and VSM (Variance Shadow Maps).
- Manages viewport extents and texture size constraints based on GPU capabilities.

VSM shadows involve two-pass separable Gaussian blur passes (`shadowMaterialVertical` and `shadowMaterialHorizontal`) applied over the rendered shadow map `[src/renderers/webgl/WebGLShadowMap.js:53-68]()`.

```mermaid
graph TD
    LightsWithShadows["Shadow Casting Lights"] --> WebGLShadowMap["WebGLShadowMap.render()"]
    WebGLShadowMap --> RenderDepthPass["Render depth from light viewpoint"]
    RenderDepthPass --> VSMBlurPassPass1["VSM vertical blur pass (shadowMaterialVertical)"]
    VSMBlurPassPass1 --> VSMBlurPassPass2["VSM horizontal blur pass (shadowMaterialHorizontal)"]
    VSMBlurPassPass2 --> FinalShadowMap["Blurred shadow map ready for sampling"]
```

Sources: `[src/renderers/webgl/WebGLShadowMap.js:35-226]`, `[src/constants.js:1-100]`

---

## Advanced Shadows: CSM and TileShadowNode

### Cascade Shadow Maps (`CSM`)
The `CSM` module (`[examples/jsm/csm/CSM.js:32]`) implements advanced directional light shadows by splitting the camera frustum into cascades (`cascades` property), improving resolution near the camera. It manages a collection of `DirectionalLight` instances matching the cascade count.

### Tiled Shadow Mapping (`TileShadowNode`)
`TileShadowNode` (`[examples/jsm/tsl/shadows/TileShadowNode.js:56]`) extends `ShadowBaseNode` to implement tiled shadow mapping. It splits a shadow map into multiple tiles, each with its own light and camera, improving shadow quality and performance for large scenes using array depth textures.

Sources: `[examples/jsm/csm/CSM.js:32-191]`, `[examples/jsm/tsl/shadows/TileShadowNode.js:56-178]`

---

## Node-Based Shadowing System

### `ShadowNode` Overview

- `ShadowNode` (`[src/nodes/lighting/ShadowNode.js:129]`) extends `ShadowBaseNode` and encapsulates shadow map sampling logic using node graph abstractions.
- Supports Basic, PCF, and VSM shadow filter implementations via `ShadowFilterNode`s `[src/nodes/lighting/ShadowNode.js:117]`.
- Implements VSM blur passes as `VSMPassVertical` (`[src/nodes/lighting/ShadowNode.js:37]`) and `VSMPassHorizontal` (`[src/nodes/lighting/ShadowNode.js:84]`) node functions for separable Gaussian blur.

```mermaid
graph TD
    ShadowNode["ShadowNode"]
    ShadowNode -->|Uses| ShadowFilterNode["ShadowFilterNode (Basic, PCF, VSM)"]
    ShadowNode -->|VSM Blur Pass 1| VSMPassVertical["VSMPassVertical Function"]
    ShadowNode -->|VSM Blur Pass 2| VSMPassHorizontal["VSMPassHorizontal Function"]
    ShadowNode -->|Sample| ShadowMapTexture["Shadow Map Texture Node"]
```

Sources: `[src/nodes/lighting/ShadowNode.js:37-115]`, `[src/nodes/lighting/ShadowNode.js:129-205]`, `[src/nodes/lighting/ShadowFilterNode.js:1-40]`

---

## Physical Lighting Model & Shaders

### Physically Based Rendering (PBR) Model
Three.js implements a modern physically based lighting model combining:
- Diffuse and specular BRDFs using GGX microfacet distribution (`D_GGX`, `V_GGX_SmithCorrelated`).
- Energy compensation for multiple scattering (`PhysicalMaterial` struct in `[src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js:5-67]()`).
- Additional material features: clearcoat, iridescence, sheen, anisotropy, transmission, and dispersion (`[src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js:19-65]()`).

### Shader Execution Flow
The main shader chunk `lights_fragment_begin.glsl.js` coordinates light iteration and application:

```mermaid
graph TD
    FragmentShader["lights_fragment_begin.glsl.js"] -->|Loop over lights| PointLightLoop
    PointLightLoop --> SpotLightLoop
    SpotLightLoop --> SunLightLoop
    SunLightLoop --> DirectionalLightLoop

    DirectionalLightLoop --> RE_Direct["RE_Direct evaluation"]
    RE_Direct --> ReflectedLightAccum["Update reflectedLight"]
    ReflectedLightAccum --> IndirectDiffuse["Apply RE_IndirectDiffuse"]
    IndirectDiffuse --> IndirectSpecular["Apply RE_IndirectSpecular"]
    IndirectSpecular --> FinalColorOutput["Output final lit color"]
```

Sources: `[src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js:1-211]`, `[src/renderers/shaders/ShaderChunk/lights_fragment_begin.glsl.js:1-192]`, `[src/nodes/functions/PhysicalLightingModel.js:1-162]`

---

# References

- `src/renderers/webgl/WebGLLights.js:8-319`
- `src/renderers/webgl/WebGLShadowMap.js:35-226`
- `src/nodes/lighting/ShadowNode.js:37-115`, `129-205`
- `examples/jsm/csm/CSM.js:32-191`
- `examples/jsm/tsl/shadows/TileShadowNode.js:56-178`
- `src/renderers/shaders/ShaderChunk/lights_physical_pars_fragment.glsl.js:1-211`
- `src/renderers/shaders/ShaderChunk/lights_fragment_begin.glsl.js:1-192`
- `src/nodes/functions/PhysicalLightingModel.js:1-162`

---

# Page: WebGPU & Node-Based Materials

# WebGPU & Node-Based Materials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/inspector/tabs/Memory.js
- examples/screenshots/webgpu_clipping_stencil.jpg
- examples/webgpu_instance_uniform.html
- examples/webgpu_lights_custom.html
- examples/webgpu_lights_selective.html
- examples/webgpu_materials.html
- examples/webgpu_rtt.html
- examples/webgpu_sandbox.html
- examples/webgpu_skinning.html
- examples/webgpu_skinning_points.html
- src/animation/PropertyMixer.js
- src/lights/webgpu/IESSpotLight.js
- src/materials/nodes/manager/NodeMaterialObserver.js
- src/nodes/accessors/AccessorsUtils.js
- src/nodes/accessors/Bitangent.js
- src/nodes/accessors/ClippingNode.js
- src/nodes/accessors/CubeTextureNode.js
- src/nodes/accessors/MaterialNode.js
- src/nodes/accessors/ModelNode.js
- src/nodes/accessors/ModelViewProjectionNode.js
- src/nodes/accessors/Normal.js
- src/nodes/accessors/ReflectVector.js
- src/nodes/accessors/Tangent.js
- src/nodes/accessors/TangentUtils.js
- src/nodes/accessors/TextureNode.js
- src/nodes/core/ContextNode.js
- src/nodes/display/FrontFacingNode.js
- src/nodes/display/NormalMapNode.js
- src/nodes/lighting/AONode.js
- src/nodes/lighting/AmbientLightNode.js
- src/nodes/lighting/AnalyticLightNode.js
- src/nodes/lighting/BasicEnvironmentNode.js
- src/nodes/lighting/BasicLightMapNode.js
- src/nodes/lighting/DirectionalLightNode.js
- src/nodes/lighting/EnvironmentNode.js
- src/nodes/lighting/HemisphereLightNode.js
- src/nodes/lighting/IrradianceNode.js
- src/nodes/lighting/LightingContextNode.js
- src/nodes/lighting/LightingNode.js
- src/nodes/lighting/LightsNode.js
- src/nodes/lighting/PointLightNode.js
- src/nodes/lighting/RectAreaLightNode.js
- src/nodes/lighting/SpotLightNode.js
- src/renderers/common/Animation.js
- src/renderers/common/Attributes.js
- src/renderers/common/Backend.js
- src/renderers/common/Background.js
- src/renderers/common/Bindings.js
- src/renderers/common/ClippingContext.js
- src/renderers/common/Geometries.js
- src/renderers/common/Info.js
- src/renderers/common/Pipelines.js
- src/renderers/common/ReadbackBuffer.js
- src/renderers/common/RenderObject.js
- src/renderers/common/RenderObjectPipeline.js
- src/renderers/common/RenderObjects.js
- src/renderers/common/Renderer.js
- src/renderers/common/Textures.js
- src/renderers/common/TimestampQueryPool.js
- src/renderers/common/nodes/NodeManager.js
- src/renderers/shaders/ShaderChunk/envmap_physical_pars_fragment.glsl.js
- src/renderers/shaders/ShaderChunk/lights_fragment_end.glsl.js
- src/renderers/shaders/ShaderChunk/lights_fragment_maps.glsl.js
- src/renderers/webgl-fallback/WebGLBackend.js
- src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js
- src/renderers/webgl-fallback/utils/WebGLAttributeUtils.js
- src/renderers/webgl-fallback/utils/WebGLState.js
- src/renderers/webgl-fallback/utils/WebGLTextureUtils.js
- src/renderers/webgl-fallback/utils/WebGLTimestampQueryPool.js
- src/renderers/webgl-fallback/utils/WebGLVertexArrayUtils.js
- src/renderers/webgl/WebGLAnimation.js
- src/renderers/webgl/WebGLGeometries.js
- src/renderers/webgpu/WebGPUBackend.js
- src/renderers/webgpu/nodes/WGSLNodeBuilder.js
- src/renderers/webgpu/utils/WebGPUAttributeUtils.js
- src/renderers/webgpu/utils/WebGPUBindingUtils.js
- src/renderers/webgpu/utils/WebGPUPipelineUtils.js
- src/renderers/webgpu/utils/WebGPUTexturePassUtils.js
- src/renderers/webgpu/utils/WebGPUTextureUtils.js
- src/renderers/webgpu/utils/WebGPUTimestampQueryPool.js
- src/renderers/webgpu/utils/WebGPUUtils.js

</details>



This document describes the WebGPU rendering path and the node-based material system in Three.js. The WebGPU renderer provides a modern GPU API with support for compute shaders and explicit resource handling, while the node-based material system enables programmatic shader construction through computation graphs and Three.js Shading Language (TSL).

---

## Purpose and Scope

The WebGPU and node-based materials system provides:

- **WebGPU Rendering**: A next-generation rendering backend using the WebGPU API via `WebGPUBackend`. It supports advanced features such as compute shaders and explicit resource management [src/renderers/webgpu/WebGPUBackend.js:51-92]().
- **Node-Based Materials**: Programmatic material construction using computation graphs composed of nodes instead of hardcoded shader source strings. This facilitates modularity, reuse, and dynamic shader generation customized per material and object [src/renderers/common/Renderer.js:23-23]().
- **TSL Integration**: The Three.js Shading Language provides a high-level functional API to compose shaders programmatically in JavaScript, abstracting many shader details through nodes and functions. For details, see [TSL — Three.js Shading Language](#3.5.1).
- **Dual Backend Support**: Node materials run on both WebGPU and WebGL through generation of platform-specific shader code using `WGSLNodeBuilder` and `GLSLNodeBuilder` respectively [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:6-41](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-140]().
- **Change Detection**: `NodeMaterialObserver` tracks modifications in node materials and render objects, triggering pipeline or uniform updates as needed to optimize shader recompilation [src/materials/nodes/manager/NodeMaterialObserver.js:118-164]().
- **GPGPU Compute Nodes**: Support for general-purpose GPU compute shaders integrated via nodes, allowing programmable parallel computations used for physics, simulations, and other data processing on GPU. For details, see [GPGPU & Compute Pipelines](#3.5.2).
- **WebGL Compatibility**: A WebGL fallback backend allows the node-based materials to run on traditional WebGL 2 contexts to maximize compatibility [src/renderers/webgl-fallback/WebGLBackend.js:27-62]().

Sources: [src/renderers/webgpu/WebGPUBackend.js:51-92](), [src/renderers/common/Renderer.js:23-23](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:6-41](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-140](), [src/materials/nodes/manager/NodeMaterialObserver.js:118-164](), [src/renderers/webgl-fallback/WebGLBackend.js:27-62]()

---

## System Architecture

The rendering system is architected around a common `Renderer` class that uses a `Backend` abstraction allowing different graphics APIs to be targeted while sharing high-level logic. This modular design supports WebGPU and WebGL through dedicated backends, both integrating the node-based material system seamlessly.

Diagram: Architecture of Renderers and Builders
```mermaid
graph TB
    subgraph "Core_Interface"
        Renderer["Renderer(src/renderers/common/Renderer.js)"]
        Backend["Backend(src/renderers/common/Backend.js)"]
    end
    
    subgraph "Implementation_Layer"
        WebGPUBackend["WebGPUBackend(src/renderers/webgpu/WebGPUBackend.js)"]
        WebGLBackend["WebGLBackend(src/renderers/webgl-fallback/WebGLBackend.js)"]
    end
    
    subgraph "Node_Building_System"
        WGSLNodeBuilder["WGSLNodeBuilder(src/renderers/webgpu/nodes/WGSLNodeBuilder.js)"]
        GLSLNodeBuilder["GLSLNodeBuilder(src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js)"]
    end
    
    Renderer --> Backend
    Backend --> WebGPUBackend
    Backend --> WebGLBackend
    
    WebGPUBackend --> WGSLNodeBuilder
    WebGLBackend --> GLSLNodeBuilder
```
Sources: [src/renderers/common/Renderer.js:55-114](), [src/renderers/webgpu/WebGPUBackend.js:51-92](), [src/renderers/webgl-fallback/WebGLBackend.js:27-62](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-42](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-140]()

- The `Renderer` class [src/renderers/common/Renderer.js:55-114]() initializes and coordinates rendering operations.
- The `Backend` base class defines API-agnostic interfaces.
- `WebGPUBackend` uses the WebGPU API and manages GPU device, pipelines, and resource lifecycle [src/renderers/webgpu/WebGPUBackend.js:51-92]().
- `WebGLBackend` is a fallback for WebGL 2, supporting node materials by emitting GLSL shader code [src/renderers/webgl-fallback/WebGLBackend.js:27-62]().
- The `NodeBuilder` base class is extended by `WGSLNodeBuilder` for WebGPU and `GLSLNodeBuilder` for WebGL to generate WGSL or GLSL shaders respectively [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-42](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-140]().

Sources: [src/renderers/common/Renderer.js:55-114](), [src/renderers/webgpu/WebGPUBackend.js:51-92](), [src/renderers/webgl-fallback/WebGLBackend.js:27-62](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-42](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-140]()

---

## NodeMaterial System & Change Detection

The `NodeMaterial` class provides a modular way to build materials by composing a graph of shader `Node`s, representing shader inputs, operations, or functions. Unlike traditional shader source text, the node graph is dynamic, allowing flexible shader logic construction and reuse.

The `NodeMaterialObserver` watches for changes in both the node graph and related renderer objects, enabling efficient update strategies — minimizing expensive shader recompilations or uniform updates [src/materials/nodes/manager/NodeMaterialObserver.js:118-164]().

Diagram: NodeMaterial Observer Workflow
```mermaid
graph LR
    subgraph "Observer_Management"
        NodeMaterialObserver["NodeMaterialObserver(NodeMaterialObserver.js)"]
        RenderObject["RenderObject(RenderObject.js)"]
    end
    
    subgraph "Cache_Checks"
        GeometryCache["geometryCache"]
        MaterialCache["materialCache"]
        LightsCache["lightsCache"]
    end
    
    NodeMaterialObserver --> RenderObject
    RenderObject --> GeometryCache
    RenderObject --> MaterialCache
    RenderObject --> LightsCache
```
Sources: [src/materials/nodes/manager/NodeMaterialObserver.js:118-164](), [src/renderers/common/RenderObject.js:66-100]()

Key points:
- NodeMaterial's properties like `colorNode`, `normalNode`, and `opacityNode` hold references to respective shader input or calculation nodes.
- These nodes are interconnected forming a computation graph representing shader logic.
- The observer tracks versions at multiple levels: material, node, geometry, and render objects.
- When changes happen (e.g., a texture changed or a uniform updated), observers trigger partial updates or rebuilds.

Sources: [src/materials/nodes/manager/NodeMaterialObserver.js:118-164](), [src/renderers/common/Renderer.js:23-23]()

---

## Shader Code Generation: WGSL vs GLSL

Node materials generate shaders for rendering by traversing their graphs using backend-specific `NodeBuilder` implementations that output target shading languages.

### WGSLNodeBuilder (WebGPU)
- Generates WGSL code compatible with the WebGPU shader pipeline.
- Contains mappings of Three.js node types to WGSL types (e.g. `float` → `f32`, `vec3` → `vec3<f32>`).
- Provides polyfills and utility functions for WGSL language features and limitations, such as custom modular arithmetic, inverse matrix functions, wrapping modes, and bitwise operations [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:1-185]().
- Manages uniform, storage buffer, and sampled texture bindings with proper group and binding indices.

### GLSLNodeBuilder (WebGL Fallback)
- Generates GLSL ES 300 shader code suitable for WebGL 2 fallback.
- Includes polyfills for functions missing in GLSL ES such as `textureGather`, bitcast utilities, and packing/unpacking float formats [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:12-140]().
- Manages precision qualifiers and reserved keyword mappings for GLSL compliance.

Sources: [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:1-185](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:12-140]()

---

## TSL (Three.js Shading Language)

TSL is a functional, high-level domain-specific language embedded in JavaScript designed to simplify shader programming with nodes. It provides abstractions for vectors, arithmetic, control flow, and functions, enabling modular shader graph construction via code.

For full details on the TSL system—including `TSLCore`, node definitions, math/accessor nodes, material nodes, utilities, and shader compilation—see the child page: [TSL — Three.js Shading Language](#3.5.1).

Sources: [src/renderers/common/Renderer.js:35-39]()

---

## GPGPU and Compute Pipelines

The WebGPU backend supports compute shaders natively through the node system with `ComputeNode` support. This enables general-purpose GPU computations such as physics simulations, particle systems, and parallel algorithms.

For comprehensive coverage of `ComputeNode`, storage buffers, atomic/subgroup functions, and WebGPU/WebGL compute examples, see the child page: [GPGPU & Compute Pipelines](#3.5.2).

Sources: [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:7]()

---

## WebGL Compatibility and Fallback

To support a broad range of hardware and browsers, Three.js provides a WebGL 2 fallback backend, `WebGLBackend`, which serves as a target when WebGPU is unavailable or explicitly disabled.

| Feature                | WebGPU Backend               | WebGL Backend (Fallback)   |
|------------------------|-----------------------------|----------------------------|
| Node Material Support  | Full                        | Full                       |
| Shader Language        | WGSL                        | GLSL ES 300                |
| Compute Shaders        | Native support              | Emulated / Limited         |
| Storage Buffers        | Supported                   | Limited                    |

Sources: [src/renderers/webgl-fallback/WebGLBackend.js:27-62](), [src/renderers/webgpu/WebGPUBackend.js:16]()

---

## Summary Diagram: Data Flow from NodeMaterial to Shader Pipelines

```mermaid
graph LR
    NM["NodeMaterial"] --> NB["NodeBuilder"]
    NB --> WGSL["WGSLNodeBuilder"]
    NB --> GLSL["GLSLNodeBuilder"]
    WGSL --> GPU["WebGPUBackend"]
    GLSL --> GPUGL["WebGLBackend"]
    GPU --> Render["Render Commands"]
    GPUGL --> Render
```
Sources: [src/renderers/common/Renderer.js:23-23](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:6-14](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-12](), [src/renderers/webgpu/WebGPUBackend.js:51-92](), [src/renderers/webgl-fallback/WebGLBackend.js:27-62]()

---

For detailed information on TSL (Three.js Shading Language), see [TSL — Three.js Shading Language](#3.5.1).

For details on compute shader nodes and GPGPU pipelines, see [GPGPU & Compute Pipelines](#3.5.2).

---

# Page: TSL — Three.js Shading Language

# TSL — Three.js Shading Language

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/capabilities/WebGL.js
- examples/jsm/capabilities/WebGPU.js
- src/Three.TSL.js
- src/materials/nodes/NodeMaterial.js
- src/nodes/Nodes.js
- src/nodes/TSL.js
- src/nodes/accessors/BufferAttributeNode.js
- src/nodes/accessors/Position.js
- src/nodes/accessors/ReferenceBaseNode.js
- src/nodes/accessors/ReferenceElementNode.js
- src/nodes/accessors/ReferenceNode.js
- src/nodes/accessors/StorageBufferNode.js
- src/nodes/accessors/UniformArrayNode.js
- src/nodes/accessors/UserDataNode.js
- src/nodes/accessors/VertexColorNode.js
- src/nodes/code/CodeNode.js
- src/nodes/code/ExpressionNode.js
- src/nodes/code/FunctionCallNode.js
- src/nodes/code/FunctionNode.js
- src/nodes/core/AssignNode.js
- src/nodes/core/AttributeNode.js
- src/nodes/core/BypassNode.js
- src/nodes/core/IndexNode.js
- src/nodes/core/InputNode.js
- src/nodes/core/InspectorNode.js
- src/nodes/core/IsolateNode.js
- src/nodes/core/MRTNode.js
- src/nodes/core/Node.js
- src/nodes/core/NodeAttribute.js
- src/nodes/core/NodeBuilder.js
- src/nodes/core/NodeFunction.js
- src/nodes/core/NodeParser.js
- src/nodes/core/OutputStructNode.js
- src/nodes/core/StackNode.js
- src/nodes/core/TempNode.js
- src/nodes/core/UniformNode.js
- src/nodes/core/VarNode.js
- src/nodes/core/VaryingNode.js
- src/nodes/core/constants.js
- src/nodes/math/ConditionalNode.js
- src/nodes/math/MathNode.js
- src/nodes/math/OperatorNode.js
- src/nodes/parsers/GLSLNodeFunction.js
- src/nodes/parsers/GLSLNodeParser.js
- src/nodes/tsl/TSLBase.js
- src/nodes/tsl/TSLCore.js
- src/nodes/utils/DebugNode.js
- src/nodes/utils/LoopNode.js
- src/renderers/common/Color4.js
- src/renderers/webgpu/nodes/WGSLNodeFunction.js
- src/renderers/webgpu/nodes/WGSLNodeParser.js
- test/unit/tsl/cases.js
- test/unit/tsl/code.js
- test/unit/tsl/reference.glsl
- test/unit/tsl/reference.wgsl

</details>



The Three.js Shading Language (TSL) is a JavaScript-based node system designed for composing shaders programmatically within Three.js `[src/Three.TSL.js:1-3]`, `[src/nodes/TSL.js:1-57]()`. It abstracts the complexity of raw shader programming by enabling developers to create complex procedural shader graphs, compute pipelines, and post-processing passes through declarative node compositions. These node graphs compile transparently into target shading languages optimized for the rendering backend, including WebGPU Shading Language (WGSL) and GLSL for WebGL.

TSL is tightly integrated into Three.js’s node material system (`[src/materials/nodes/NodeMaterial.js:34-194]()`), offering a rich set of core nodes, math operations, accessor nodes, and utility functions that facilitate modern GPU shader authoring workflows.

Sources: `[src/Three.TSL.js:1-3]()`, `[src/nodes/TSL.js:1-57]()`, `[src/materials/nodes/NodeMaterial.js:34-194]()`


---

## 1. Core Architecture: `Node` & `TSLCore`

### Base `Node` Class

At the foundation of TSL lies the versatile `Node` class defined in `[src/nodes/core/Node.js:18-299]()`. It is an event dispatcher that represents a single node in the shading graph with a defined type (e.g., `float`, `vec3`) and versioning for change tracking. Nodes expose lifecycle hooks for updates (`update`, `updateBefore`, `updateAfter`) and can signal rebuilds by incrementing their version.

The `Node` class supports features essential for shader node graphs:
- Unique IDs and UUIDs for identity (`[src/nodes/core/Node.js:147-153]`, `[src/nodes/core/Node.js:206-216]()`).
- Update semantics via `onUpdate()`, `onFrameUpdate()`, and `onRenderUpdate()` (`[src/nodes/core/Node.js:237-283]()`).
- Cache keys and versioning for efficient reuse (`[src/nodes/core/Node.js:72-78]`, `[src/nodes/core/Node.js:120-144]()`).
- Stack traces to aid debugging shader compilation (`[src/nodes/core/Node.js:154-166]()`).

### TSLCore Extensions & Prototype Enrichment

`TSLCore` (`[src/nodes/tsl/TSLCore.js:1-210]()`) extends the prototype of `Node` dynamically at runtime with expressive syntax features typically reserved for standalone shading languages:
- **Method Chaining**: Via `addMethodChaining(name, nodeElement)` (`[src/nodes/tsl/TSLCore.js:20-57]()`), functions like `add()`, `mul()`, or user-defined semantic operations become chainable methods on nodes, enabling natural shader expression composition.
- **Swizzling**: Properties like `.xyz`, `.rgba`, `.stpq` and their multi-component versions (up to 4 components) are automatically defined for vectors to generate `SplitNode` subnodes that extract component subsets (`[src/nodes/tsl/TSLCore.js:106-210]()`).
- **Array Element Access**: Numeric indices `[0..31]` are added for vector/array nodes, routing to `ArrayElementNode` (`[src/nodes/tsl/TSLCore.js:214-246]()`).
- **Assignment Support**: The `Node.prototype.assign()` method interacts with the current method `StackNode` for statement tracking or falls back with runtime errors if context is missing (`[src/nodes/tsl/TSLCore.js:62-86]()`).

```mermaid
graph TD
  NodeBase["Node"]
  TSLCoreExtension["TSLCore"]
  MethodChaining["addMethodChaining"]
  Swizzling["setProtoSwizzle"]
  Assignment["assign"]

  NodeBase --> TSLCoreExtension
  TSLCoreExtension --> MethodChaining
  TSLCoreExtension --> Swizzling
  TSLCoreExtension --> Assignment
```
*Diagram 1: Mapping from architectural system concepts to `Node` and `TSLCore` code entities (`[src/nodes/core/Node.js:18-299]`, `[src/nodes/tsl/TSLCore.js:1-210]`).*

Sources: `[src/nodes/core/Node.js:18-299]`, `[src/nodes/tsl/TSLCore.js:1-210]()`


---

## 2. Math, Operators, & Expressions

### `MathNode`

Mathematical expressions in TSL utilize the `MathNode` class (`[src/nodes/math/MathNode.js:17-94]()`) which maps common GPU shader math functions like `sin`, `cos`, `normalize`, `dot`, `mix`, and `clamp`. `MathNode` supports one to three inputs, resolving the output type based on input types and promoting scalars to vectors when appropriate (`[src/nodes/math/MathNode.js:102-138]()`).

`MathNode` handles special method variants such as `ONE_MINUS`, `RECIPROCAL`, `DIFFERENCE`, and coordinate system-specific logic (`[src/nodes/math/MathNode.js:174-213]()`).

### `OperatorNode`

`OperatorNode` (`[src/nodes/math/OperatorNode.js:21-86]()`) represents arithmetic and logical operators such as `+`, `-`, `*`, `/`, `%`, relational (`==`, `<`), and logical (`&&`, `||`) operators. It implements type inference extensively via `generateNodeType()` (`[src/nodes/math/OperatorNode.js:109-193]()`), determining the largest component size or matrix/vector dimensionality involved to assign a suitable output node type.

```mermaid
graph TD
  OpNode["OperatorNode"]
  TypeInf["generateNodeType"]
  MatrixCheck["Matrix Operation Inspection"]
  ComponentPromotion["Component Promotion"]
  
  OpNode --> TypeInf
  TypeInf --> MatrixCheck
  TypeInf --> ComponentPromotion
```
*Diagram 2: Operator type inference architecture bridging `OperatorNode` to type resolution logic (`[src/nodes/math/OperatorNode.js:21-193]`).*

Sources: `[src/nodes/math/MathNode.js:17-213]`, `[src/nodes/math/OperatorNode.js:21-193]()`


---

## 3. Control Flow & Stack-Based Operations

Imperative shading programming requires explicit control flow support. Since TSL nodes represent dataflow graphs, control flow constructs are handled by specialized nodes.

### `StackNode`

`StackNode` (`[src/nodes/core/StackNode.js:13-96]()`) implements block scoping, statement ordering, and constructs like `If`, `ElseIf`, `Else`, `Switch`, and `Case` (`[src/nodes/core/StackNode.js:196-291]()`). It allows grouping of nodes into sequential blocks (`[src/nodes/core/StackNode.js:131-187]()`) and manages symbolic stack frames during shader generation.

### `LoopNode`

Loops are encapsulated by `LoopNode` (`[src/nodes/utils/LoopNode.js:42-60]()`) which manages iteration bounds, loop conditions, and encapsulates logical `break` and `continue` functionality across standard counted loops or `while`-style conditional loops (`[src/nodes/utils/LoopNode.js:133-286]()`).

```js
Loop( 10, ( { i } ) => {
    // Loop body statements
});
```

Sources: `[src/nodes/core/StackNode.js:13-291]`, `[src/nodes/utils/LoopNode.js:42-286]()`


---

## 4. Accessors, Material Integration, & Uniform Buffers

TSL integrates with engine data seamlessly via accessor nodes that bind Three.js objects, camera parameters, geometry attributes, textures, and material states into shader code.

### Notable Accessor Nodes
- **Normals**: `normalLocal`, `normalView`, and `normalWorld` provide geometry normal vectors in different coordinate spaces.
- **`ReferenceNode`**: Represents references to uniform or varying system properties, allowing shader variables to bind to runtime engine data.
- **`UniformArrayNode`**: Manages uniform arrays with correct GPU layout padding, vital for passing bulk uniform data efficiently.
- **Screen Metrics**: `ScreenNode` provides screen coordinate information like UVs, size, and viewport rectangles for post-process effects.
- **Textures**: `TextureNode` represents sampled textures with support for UVs, mipmap bias, comparison samplers, array textures, and automatic UV matrix updates.

Sources: `[src/nodes/accessors/TextureNode.js]`, `[src/nodes/accessors/ReferenceNode.js]`, `[src/nodes/accessors/UniformArrayNode.js]`


---

## 5. MaterialX & Procedural Nodes Integration

TSL supports the MaterialX shading language standard by exposing nodes defined in `[src/nodes/materialx/MaterialXNodes.js]` (`[src/nodes/TSL.js:161-163]()`). This includes a variety of procedural and color adjustment nodes that provide composable color transforms, noise functions, range remapping, and texture handling, enabling physically based rendering and material authoring workflows consistent with industry standards.

Sources: `[src/nodes/TSL.js:161-163]`


---

## 6. Node Utilities & Type/Memory Management

Fundamental utility functions manage hashing, type conversions, and GPU memory layout rules essential for shader graph compilation.
- **Hashing Algorithms**: `hashString()` and `hashArray()` implement efficient hashing, caching shader node results and aiding uniform buffer deduplication.
- **Memory Alignment**: Functions compute uniform data size and alignment according to std140/std430 or WGSL UBO layout rules.
- **Typed Array Mapping**: `getTypedArrayFromType()` provides the typed array constructor that corresponds to a node or uniform type, bridging JS data to GPU buffers.

Sources: `[src/nodes/core/NodeUtils.js]`


---

## 7. Compilation Pipeline & Graph Translation (WGSL / GLSL)

The core compilation system transforms TSL node graphs into backend shader code using modular builders.

### `NodeBuilder`

`NodeBuilder` (`[src/nodes/core/NodeBuilder.js:95-278]()`) orchestrates the multi-stage build process for a given `Object3D` and material. It manages node discovery, dependency analysis, update ordering, sequential node lists, source code generation hooks, uniform/attribute management, and state/observer integration (`[src/nodes/core/NodeBuilder.js:104-278]()`).

### WGSL & GLSL Builders

Subclasses like `WGSLNodeBuilder` and `GLSLNodeBuilder` map TSL nodes to target shading languages, handling precision qualifiers, vector/matrix types, storage buffers, uniform groups, and texture samplers.

```mermaid
graph TD
  TSLGraph["TSL Node Graph"]
  NodeBuilder["NodeBuilder"]
  WGSLBuilder["WGSLNodeBuilder"]
  GLSLBuilder["GLSLNodeBuilder"]
  WGSLOutput["WGSL Shader"]
  GLSLOutput["GLSL Shader"]

  TSLGraph --> NodeBuilder
  NodeBuilder --> WGSLBuilder
  NodeBuilder --> GLSLBuilder
  WGSLBuilder --> WGSLOutput
  GLSLBuilder --> GLSLOutput
```
*Diagram 3: Compilation pipeline mapping `NodeBuilder` implementations to WGSL and GLSL shader outputs (`[src/nodes/core/NodeBuilder.js:95-278]`).*

Sources: `[src/nodes/core/NodeBuilder.js:95-278]()`

---

# Summary

TSL provides a comprehensive node-based shader programming framework in Three.js, integrating:
- A strongly-typed base `Node` class enriched by dynamic `TSLCore` prototype extensions.
- Rich math and operator nodes for shader computations.
- Control flow support through stack and loop nodes enabling imperative-style programming.
- Accessor nodes tightly coupled to Three.js scene, material, and geometry data.
- Utilities for memory layout, hashing, and type inference.
- An extensible compilation pipeline targeting modern shading languages WGSL and GLSL.

# References

- `[src/Three.TSL.js:1-3]()`
- `[src/nodes/TSL.js:1-57]()`
- `[src/nodes/core/Node.js:18-299]()`
- `[src/nodes/tsl/TSLCore.js:1-210]()`
- `[src/nodes/math/MathNode.js:17-94]()`
- `[src/nodes/math/OperatorNode.js:21-86]()`
- `[src/nodes/core/StackNode.js:13-96]()`
- `[src/nodes/utils/LoopNode.js:42-60]()`
- `[src/nodes/core/NodeBuilder.js:95-278]()`
- `[src/materials/nodes/NodeMaterial.js:34-194]()`

---

# Page: GPGPU & Compute Pipelines

# GPGPU & Compute Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- eslint.config.js
- examples/jsm/gpgpu/BitonicSort.js
- examples/jsm/loaders/MTLLoader.js
- examples/jsm/misc/ConvexObjectBreaker.js
- examples/jsm/misc/GPUComputationRenderer.js
- examples/jsm/misc/Gyroscope.js
- examples/jsm/misc/MD2Character.js
- examples/jsm/misc/MD2CharacterComplex.js
- examples/jsm/misc/MorphAnimMesh.js
- examples/jsm/misc/MorphBlendMesh.js
- examples/jsm/misc/ProgressiveLightMap.js
- examples/jsm/misc/ProgressiveLightMapGPU.js
- examples/jsm/misc/RollerCoaster.js
- examples/jsm/misc/TubePainter.js
- examples/jsm/misc/Volume.js
- examples/jsm/misc/VolumeSlice.js
- examples/jsm/objects/MarchingCubes.js
- examples/jsm/objects/ShadowMesh.js
- examples/jsm/shaders/ToonShader.js
- examples/jsm/textures/FlakesTexture.js
- examples/screenshots/webgl_gpgpu_birds.jpg
- examples/screenshots/webgl_gpgpu_birds_gltf.jpg
- examples/screenshots/webgl_marchingcubes.jpg
- examples/screenshots/webgpu_compute_birds.jpg
- examples/screenshots/webgpu_compute_cloth.jpg
- examples/screenshots/webgpu_compute_particles_fluid.jpg
- examples/screenshots/webgpu_compute_particles_rain.jpg
- examples/screenshots/webgpu_compute_particles_snow.jpg
- examples/screenshots/webgpu_compute_water.jpg
- examples/screenshots/webgpu_materials_transmission.jpg
- examples/screenshots/webgpu_mrt.jpg
- examples/screenshots/webgpu_postprocessing.jpg
- examples/screenshots/webgpu_tsl_compute_attractors_particles.jpg
- examples/webgl_gpgpu_birds.html
- examples/webgl_gpgpu_birds_gltf.html
- examples/webgl_gpgpu_protoplanet.html
- examples/webgl_gpgpu_water.html
- examples/webgl_marchingcubes.html
- examples/webgl_materials_subsurface_scattering.html
- examples/webgpu_compute_audio.html
- examples/webgpu_compute_birds.html
- examples/webgpu_compute_cloth.html
- examples/webgpu_compute_particles.html
- examples/webgpu_compute_particles_fluid.html
- examples/webgpu_compute_particles_rain.html
- examples/webgpu_compute_particles_snow.html
- examples/webgpu_compute_points.html
- examples/webgpu_compute_sort_bitonic.html
- examples/webgpu_compute_texture_3d.html
- examples/webgpu_compute_water.html
- examples/webgpu_mrt.html
- examples/webgpu_storage_buffer.html
- examples/webgpu_test_memory.html
- examples/webgpu_texturegrad.html
- src/nodes/accessors/StorageTextureNode.js
- src/nodes/core/ConstNode.js
- src/nodes/gpgpu/AtomicFunctionNode.js
- src/nodes/gpgpu/BarrierNode.js
- src/nodes/gpgpu/ComputeBuiltinNode.js
- src/nodes/gpgpu/ComputeNode.js
- src/nodes/gpgpu/SubgroupFunctionNode.js
- src/nodes/gpgpu/WorkgroupInfoNode.js
- src/nodes/math/MathUtils.js
- src/nodes/procedural/Checker.js
- src/nodes/utils/Oscillators.js
- src/nodes/utils/Packing.js
- src/nodes/utils/Timer.js
- test/unit/addons/tsl/GPUSubgroupAllAny.tests.js
- test/unit/addons/tsl/GPUSubgroupBroadcastFirst.tests.js
- test/unit/addons/tsl/GPUTest.tests.js
- test/unit/addons/tsl/GPUWorkgroupAtomic.tests.js
- test/unit/addons/tsl/TSLGainPcurve.tests.js
- test/unit/addons/tsl/TSLLogicBitwise.tests.js
- test/unit/addons/tsl/TSLSinc.tests.js
- test/unit/addons/tsl/TSLTypeConstructors.tests.js
- test/unit/addons/tsl/gpu-test-utils.js
- test/unit/puppeteer.unit.js
- test/unit/three.addons.unit.js

</details>



This page covers General-Purpose computation on Graphics Processing Units (GPGPU) and compute pipelines within Three.js. It details the modern WebGPU compute architecture—including `ComputeNode`, storage buffers, storage textures, atomic and subgroup functions—along with concrete WebGPU compute examples such as particles, birds, water, and bitonic sort. It also discusses the legacy WebGL `GPUComputationRenderer` pattern used for GPGPU in WebGL environments.

---

## 1. ComputeNode & WebGPU Compute Architecture

Three.js integrates compute shader support by leveraging its TypeScript Shading Language (TSL) and WebGPU backend. A compute shader kernel is defined as a TSL function using the `Fn()` helper and executed for a specified number of elements via the `.compute(count)` method. This produces a `ComputeNode` that represents GPU compute work.

The `ComputeNode` encapsulates the compute program, input buffers, bindings, and dispatch dimensions. It is passed to the `WebGPURenderer.compute()` method, which dispatches the compute workload on the GPU's compute pipeline.

The data flow can be summarized as:

```mermaid
graph TD
    A["User TSL kernel function (Fn())"] -->|".compute(count)"| B["ComputeNode (src/nodes/core/ComputeNode.js)"]
    B -->|Passed to| C["WebGPURenderer.compute()"]
    C -->|Dispatches compute work| D["WebGPU Compute Pipeline"]
    D -->|Updates| E["Storage Buffers / Storage Textures"]
```

This model abstracts compute shader dispatches under the familiar node framework, enabling expressive GPU compute workflows using TSL.

Sources: [examples/webgpu_compute_particles.html:84-129](), [src/nodes/core/ComputeNode.js:1-80]()

---

## 2. Storage Buffers and Storage Textures

GPGPU operations require mutable GPU memory resources accessible from compute shaders. Three.js exposes this via two main storage resource types:

### 2.1 Storage Buffers (`instancedArray`)

The `instancedArray(count, type)` function (TSL helper) declares a buffer array on the GPU where each element can be scalars or vectors (e.g., `vec3`, `float`). The buffer acts as a structured storage buffer for compute kernels.

- Each element is indexed in shaders by the built-in `instanceIndex` node.
- Storage buffers are used for large arrays of data updated and read by arbitrary compute invocations.

This enables low-latency, large-scale parallel data mutation inside compute shaders.

### 2.2 Storage Textures (`StorageTextureNode`)

Storage Textures are special GPU textures with read-write capabilities supporting `textureStore()` operations to write texel values in compute shaders.

- `StorageTextureNode` extends `TextureNode` to support storage textures in TSL.
- It enables fine-grained per-texel mutation inside compute shaders.
- Useful for structured data grids like heightmaps, particle states, or arbitrary arrays stored as textures.

```mermaid
graph LR
    subgraph Compute Shader Execution
        A["Compute Kernel"] --> B["StorageTextureNode (src/nodes/accessors/StorageTextureNode.js)"]
    end
    B --> C["textureStore() operation"]
    C --> D["Storage Texture GPU Render Target"]
```

Storage buffers and storage textures are the fundamental data containers for WebGPU GPGPU in Three.js.

Sources: [examples/webgpu_compute_particles.html:74-129](), [src/nodes/accessors/StorageTextureNode.js:1-35]()

---

## 3. Atomic and Subgroup Operations

In parallel GPU computation, multiple invocations may contend to read/write shared memory. To avoid data races and enable cooperative computations, Three.js provides atomic and subgroup function nodes.

### 3.1 Atomic Function Nodes (`AtomicFunctionNode`)

- Implements atomic memory operations such as `atomicAdd`, `atomicLoad`, `atomicStore`, `atomicMin`, and `atomicMax`.
- Supports safe mutation of shared variables without race conditions.
- Wrapped as TSL nodes for easy use in shaders.

Example atomic increment:

```glsl
atomicAdd( pointerNode, 1 );
```

Atomic operations enable counters, reductions, and synchronized accumulations inside compute shaders.

### 3.2 Subgroup Function Nodes (`SubgroupFunctionNode`)

- Provide hardware-accelerated intra-subgroup operations.
- Include ballot, shuffle, and broadcast operations for communication among threads in a subgroup.
- Allow reduction and data sharing without global memory writebacks.

These primitives enable optimized parallel algorithms like prefix sums and workgroup-wide computations.

Sources: [src/nodes/gpgpu/AtomicFunctionNode.js:1-227](), [src/nodes/gpgpu/SubgroupFunctionNode.js:1-110]()

---

## 4. WebGPU Compute Pipeline Examples

Three.js ships with rich WebGPU compute shader examples demonstrating advanced GPGPU use.

### 4.1 Compute Particles

- **webgpu_compute_particles.html** simulates 200k particles using `instancedArray` typed storage buffers for position, velocity, and color.
- Compute shaders implement physics update under gravity, floor collisions, and mouse impulses.
- Particle data is updated entirely on the GPU and rendered with `SpriteNodeMaterial`.

### 4.2 Compute Snow Particles

- **webgpu_compute_particles_snow.html** uses `instancedArray` buffers to simulate 100k snow particles.
- Includes collision detection via depth textures rendered from a collision camera.
- Demonstrates use of storage buffer data and compute dispatch with intricate position and ripple time updates.

### 4.3 Compute Birds (Boids Flocking)

- **webgpu_compute_birds.html** models flocking behavior with 8192 birds.
- Uses three storage buffers for position, velocity, and phase with GPU compute updating boids rules of separation, alignment, and cohesion.
- Uses a custom `BirdGeometry` and instance attributes to visualize computed bird positions and velocities.

### 4.4 Bitonic Sort

Advanced sorting algorithm implemented with compute shaders.

- The **BitonicSort.js** implements a parallel bitonic sorting network for sorting storage buffers on the GPU.
- Efficiently sorts large arrays using multiple compute dispatches.

The table below summarizes key example parameters:

| Example | Particles/Birds Count | Storage Type | Compute Feature |
|---|---|---|---|
| `webgpu_compute_particles.html` | 200,000 particles | Storage Buffers | Physics simulation |
| `webgpu_compute_particles_snow.html` | 100,000 particles | Storage Buffers | Collision detection |
| `webgpu_compute_birds.html` | 8,192 birds | Storage Buffers | Boids flocking rules |
| `BitonicSort.js` | Arbitrary array size | Storage Buffers | Parallel bitonic sort |

Sources: [examples/webgpu_compute_particles.html:45-130](), [examples/webgpu_compute_particles_snow.html:51-176](), [examples/webgpu_compute_birds.html:58-210](), [examples/jsm/gpgpu/BitonicSort.js:1-120]()

---

## 5. Legacy WebGL GPUComputationRenderer Pattern

For environments without native WebGPU support (or WebGL2-based pipelines), Three.js provides a legacy GPGPU abstraction: `GPUComputationRenderer`.

### 5.1 Design and Data Flow

- `GPUComputationRenderer` encodes simulation data as floating-point `WebGLRenderTarget` textures.
- It runs custom GLSL fragment shaders that perform simulation steps by rendering fullscreen quads.
- Supports multiple "variables" (textures) and manages ping-pong render targets (reading from one FBO, writing to another per frame) for simulation state updates.
- Variables declare dependencies for automatic sampler uniform management.
- The output textures serve as inputs for final rendering or GPU-driven visualizations.

### 5.2 Core Mechanism

```mermaid
graph TD
    A["WebGLRenderer"] -->|Render simulation pass| B["GPUComputationRenderer (examples/jsm/misc/GPUComputationRenderer.js)"]
    B -->|Read from| C["Ping-Pong RenderTarget A"]
    B -->|Write to| D["Ping-Pong RenderTarget B"]
    D -->|Swap| C
    D -->|Use as texture| E["Visual Materials (e.g. water, birds vertex shader)"]
```

### 5.3 Key Components

- **Ping-Pong Render Targets**: Two render targets per simulation variable alternate each frame to read and write states.
- **Simulation Fragment Shaders**: Custom GLSL shader snippets calculate next simulation states per texel. Examples include velocity and position update shaders for birds or smoothing and water height for fluid simulations.
- **Data Initialization and Updates**: Initial textures hold starting state, updated each frame by rendering through user-defined fragment shaders.
- **Example Usage**:
  - `webgl_gpgpu_birds.html` employs this pattern with velocity and position textures, updated in two shader passes [examples/webgl_gpgpu_birds.html:36-217]().
  - `webgl_gpgpu_water.html` simulates water waves with a smoothing shader and water level read shader [examples/webgl_gpgpu_water.html:22-130]().

This pattern remains widely used for WebGL2-based GPGPU simulations but is superseded by native WebGPU compute pipelines in modern browsers.

Sources: [examples/jsm/misc/GPUComputationRenderer.js:13-201](), [examples/webgl_gpgpu_birds.html:36-217](), [examples/webgl_gpgpu_water.html:22-130]()

---

# Summary Diagrams Bridging Concepts to Code

```mermaid
graph LR
    NL["User Writes Compute Code (TSL, GLSL)"] --> CN["ComputeNode (src/nodes/core/ComputeNode.js)"]
    CN --> WGPU["WebGPURenderer.compute()"]
    WGPU --> PIPELINE["WebGPU Compute Pipeline"]
    PIPELINE --> BUFFERS["Storage Buffers (instancedArray) & Storage Textures (StorageTextureNode)"]

    NL2["User Writes GPGPU Sim (Fragment Shaders)"] --> GCR["GPUComputationRenderer (examples/jsm/misc/GPUComputationRenderer.js)"]
    GCR --> PINGPONG["Ping-Pong Render Targets"]
    PINGPONG --> FRAGS["Simulation Fragment Shaders (Velocity, Position)"]
```

```mermaid
classDiagram
    class ComputeNode {
      +constructor(fn: Fn)
      +compute(count: int)
      +dispatch()
    }

    class StorageTextureNode {
      +textureStore(...)
    }

    class AtomicFunctionNode {
      +atomicAdd(...)
      +atomicLoad(...)
      +atomicStore(...)
    }

    class GPUComputationRenderer {
      +addVariable(name, fragmentShader, initialTexture)
      +setVariableDependencies(variable, dependencies)
      +init()
      +compute()
      +getCurrentRenderTarget(variable)
    }

    ComputeNode <.. WebGPURenderer : uses
    StorageTextureNode <|-- ComputeNode : data storage
    AtomicFunctionNode <|-- ComputeNode : synchronization
    GPUComputationRenderer -- Uses --> FragmentShaderGl
```

---

# References

- `src/nodes/core/ComputeNode.js` (Compute node implementation)
- `src/nodes/accessors/StorageTextureNode.js` (Storage textures)
- `src/nodes/gpgpu/AtomicFunctionNode.js` (Atomic function nodes)
- `src/nodes/gpgpu/SubgroupFunctionNode.js` (Subgroup function nodes)
- `examples/jsm/misc/GPUComputationRenderer.js` (Legacy WebGL GPGPU pattern)
- `examples/webgpu_compute_particles.html`
- `examples/webgpu_compute_particles_snow.html`
- `examples/webgpu_compute_birds.html`
- `examples/webgl_gpgpu_birds.html`
- `examples/webgl_gpgpu_water.html`
- `examples/jsm/gpgpu/BitonicSort.js`

Sources:  
[examples/webgpu_compute_particles.html:74-129](), [examples/webgpu_compute_particles_snow.html:51-176](), [examples/webgpu_compute_birds.html:58-210](), [src/nodes/core/ComputeNode.js:1-80](), [src/nodes/accessors/StorageTextureNode.js:1-35](), [src/nodes/gpgpu/AtomicFunctionNode.js:1-227](), [src/nodes/gpgpu/SubgroupFunctionNode.js:1-110](), [examples/jsm/misc/GPUComputationRenderer.js:13-201](), [examples/webgl_gpgpu_birds.html:36-217](), [examples/webgl_gpgpu_water.html:22-130]()

---

# Page: Post-Processing Pipeline

# Post-Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/loaders/HDRCubeTextureLoader.js
- examples/jsm/loaders/LUT3dlLoader.js
- examples/jsm/loaders/LUTCubeLoader.js
- examples/jsm/loaders/LUTImageLoader.js
- examples/jsm/loaders/RGBELoader.js
- examples/jsm/postprocessing/AfterimagePass.js
- examples/jsm/postprocessing/BloomPass.js
- examples/jsm/postprocessing/BokehPass.js
- examples/jsm/postprocessing/GTAOPass.js
- examples/jsm/postprocessing/HalftonePass.js
- examples/jsm/postprocessing/LUTPass.js
- examples/jsm/postprocessing/OutlinePass.js
- examples/jsm/postprocessing/OutputPass.js
- examples/jsm/postprocessing/SAOPass.js
- examples/jsm/postprocessing/SMAAPass.js
- examples/jsm/postprocessing/SSAARenderPass.js
- examples/jsm/postprocessing/SSAOPass.js
- examples/jsm/postprocessing/SavePass.js
- examples/jsm/postprocessing/TAARenderPass.js
- examples/jsm/postprocessing/TexturePass.js
- examples/jsm/postprocessing/UnrealBloomPass.js
- examples/jsm/shaders/GTAOShader.js
- examples/jsm/shaders/OutputShader.js
- examples/jsm/shaders/PoissonDenoiseShader.js
- examples/jsm/tsl/display/AfterImageNode.js
- examples/jsm/tsl/display/BloomNode.js
- examples/jsm/tsl/display/ChromaticAberrationNode.js
- examples/jsm/tsl/display/DenoiseNode.js
- examples/jsm/tsl/display/FSR1Node.js
- examples/jsm/tsl/display/GTAONode.js
- examples/jsm/tsl/display/GaussianBlurNode.js
- examples/jsm/tsl/display/LensflareNode.js
- examples/jsm/tsl/display/OutlineNode.js
- examples/jsm/tsl/display/RecurrentDenoiseNode.js
- examples/jsm/tsl/display/SMAANode.js
- examples/jsm/tsl/display/SSAAPassNode.js
- examples/jsm/tsl/display/SSAONode.js
- examples/jsm/tsl/display/SSGINode.js
- examples/jsm/tsl/display/SSRNode.js
- examples/jsm/tsl/display/SSSNode.js
- examples/jsm/tsl/display/SharpenNode.js
- examples/jsm/tsl/display/StereoCompositePassNode.js
- examples/jsm/tsl/display/StereoPassNode.js
- examples/jsm/tsl/display/TAAUNode.js
- examples/jsm/tsl/display/TRAANode.js
- examples/jsm/tsl/display/TemporalReprojectNode.js
- examples/jsm/tsl/display/depthAwareBlur.js
- examples/jsm/tsl/utils/TAAUtils.js
- examples/models/draco/bunny.drc
- examples/models/gltf/steampunk_camera.glb
- examples/models/gltf/tennyson-bust.glb
- examples/screenshots/webgl_loader_draco.jpg
- examples/screenshots/webgl_postprocessing_gtao.jpg
- examples/screenshots/webgpu_postprocessing_ao.jpg
- examples/screenshots/webgpu_postprocessing_smaa.jpg
- examples/screenshots/webgpu_postprocessing_ssgi.jpg
- examples/screenshots/webgpu_postprocessing_ssr.jpg
- examples/screenshots/webgpu_shadowmap_opacity.jpg
- examples/screenshots/webgpu_tsl_halftone.jpg
- examples/screenshots/webgpu_upscaling_fsr1.jpg
- examples/screenshots/webgpu_upscaling_taau.jpg
- examples/webgl_loader_draco.html
- examples/webgl_multiple_elements.html
- examples/webgl_multiple_views.html
- examples/webgl_postprocessing_3dlut.html
- examples/webgl_postprocessing_gtao.html
- examples/webgl_postprocessing_ssaa.html
- examples/webgpu_caustics.html
- examples/webgpu_postprocessing_ao.html
- examples/webgpu_postprocessing_smaa.html
- examples/webgpu_postprocessing_ssgi.html
- examples/webgpu_postprocessing_ssgi_ballpool.html
- examples/webgpu_postprocessing_ssr.html
- examples/webgpu_shadowmap.html
- examples/webgpu_shadowmap_opacity.html
- examples/webgpu_tsl_halftone.html
- examples/webgpu_upscaling_fsr1.html
- examples/webgpu_upscaling_taau.html
- examples/webgpu_volume_caustics.html
- src/nodes/accessors/Object3DNode.js
- src/nodes/accessors/VelocityNode.js
- src/nodes/core/ArrayNode.js
- src/nodes/core/NodeVar.js
- src/nodes/display/ColorSpaceNode.js
- src/nodes/display/PassNode.js
- src/nodes/display/RenderOutputNode.js
- src/nodes/display/ToneMappingNode.js
- src/nodes/display/ToonOutlinePassNode.js
- src/nodes/utils/ArrayElementNode.js
- src/nodes/utils/FunctionOverloadingNode.js
- src/nodes/utils/MemberNode.js
- src/nodes/utils/PostProcessingUtils.js
- src/nodes/utils/RTTNode.js
- src/nodes/utils/ReflectorNode.js
- src/renderers/common/PostProcessing.js
- src/renderers/common/QuadMesh.js
- src/renderers/common/RenderPipeline.js
- src/renderers/shaders/ShaderChunk/tonemapping_pars_fragment.glsl.js
- test/unit/addons/postprocessing/GTAOPass.tests.js

</details>



The post-processing pipeline in Three.js enables the application of advanced visual effects on rendered scenes before presenting the final output. It consists primarily of two major systems tailored for different rendering backends:

- **EffectComposer Pass System** for WebGL-based rendering.
- **TSL-Based Post-Processing Nodes** optimized for WebGPU rendering and shader graph composition.

---

## 1. EffectComposer: WebGL Post-Processing Pass System

### 1.1 Overview

`EffectComposer` is the foundational class for post-processing effects in the WebGL renderer. It manages a sequence of `Pass` instances, each of which performs a rendering operation to an offscreen target. The passes are executed in order to apply chained visual effects to the rendered scene.

This system uses a ping-pong buffering approach to swap between input and output render targets, enabling incremental rendering through passes.

Sources: [examples/jsm/postprocessing/EffectComposer.js:42-131]()

### 1.2 Core Components

| Class | Purpose | File Reference |
|-------|---------|----------------|
| `EffectComposer` | Manages the chain of passes, internal target buffers, and controls the render process. | [examples/jsm/postprocessing/EffectComposer.js:42-131]() |
| `Pass` | Abstract base class defining the interface for post-processing passes. | [examples/jsm/postprocessing/Pass.js:31-48]() |
| `ShaderPass` | Implements a pass that applies a programmable shader, commonly used for full-screen filters. | [examples/jsm/postprocessing/ShaderPass.js:9-10]() |
| `FullScreenQuad` | Utility for rendering screen-filling quads to apply shader effects. | [examples/jsm/postprocessing/Pass.js:132-133]() |

These classes create the workflow for chaining, rendering, and swapping render targets efficiently.

Sources: [examples/jsm/postprocessing/EffectComposer.js:42-131](), [examples/jsm/postprocessing/Pass.js:31-133]()

### 1.3 Rendering Data Flow and Buffer Swapping

`EffectComposer` maintains two render targets internally labeled as `readBuffer` and `writeBuffer` [examples/jsm/postprocessing/EffectComposer.js:79-81](). Each pass reads from `readBuffer` and writes its output to `writeBuffer`.

After a pass with `needsSwap === true`, `EffectComposer` swaps these buffers so the output of the current pass becomes the input to the next pass [examples/jsm/postprocessing/EffectComposer.js:136-142]().

#### EffectComposer Pass Rendering Flow

```mermaid
graph TD
    EC["EffectComposer.render()"]
    P1["Pass 1 (e.g. RenderPass)"]
    SW1{"needsSwap?"}
    SB1["swapBuffers()"]
    P2["Pass 2 (e.g. UnrealBloomPass)"]
    SW2{"needsSwap?"}
    P3["Pass 3 (e.g. OutputPass)"]
    RTS["Render to Screen"]

    EC --> P1 --> SW1
    SW1 -- "Yes" --> SB1 --> P2 --> SW2
    SW2 -- "No" --> P3 --> RTS

    subgraph Buffers
        RB["readBuffer"]
        WB["writeBuffer"]
    end

    P1 -->|"read from"| RB
    P1 -->|"write to"| WB

    SB1 -->|"swap"| RB
    SB1 -->|"swap"| WB

    P2 -->|"read from"| RB
    P2 -->|"write to"| WB

    P3 -->|"read from"| RB
    P3 -->|"write to screen"| RTS
```

Sources: [examples/jsm/postprocessing/EffectComposer.js:42-278](), [examples/jsm/postprocessing/Pass.js:31-48]()

---

## 2. TSL-Based Post-Processing Nodes (WebGPU)

### 2.1 Overview

With Three.js's WebGPU renderer, post-processing is performed using a node-based system built on the Three.js Shading Language (TSL). This system emphasizes modularity, GPU optimization, and composability.

At its core is the `PassNode` class representing passes rendering to `RenderTarget`s, optionally with multiple render targets (MRTs) for efficient data output.

Sources: [src/nodes/display/PassNode.js:182-268]()

### 2.2 Core Node Classes

| Node Class | Description | File Reference |
|------------|-------------|----------------|
| `PassNode` | Represents a render pass of scene and camera, manages a render target or MRTs. | [src/nodes/display/PassNode.js:182-268]() |
| `PassTextureNode` | Represents texture output of a single-target `PassNode`. | [src/nodes/display/PassNode.js:22-28]() |
| `PassMultipleTextureNode` | Manages multiple outputs for MRT config in a `PassNode`. | [src/nodes/display/PassNode.js:83-90]() |

Sources: [src/nodes/display/PassNode.js:22-90](), [src/nodes/display/PassNode.js:182-268]()

### 2.3 Post-Processing Effect Nodes

The TSL system includes a comprehensive library of visual effect nodes, each exposing configurable parameters and supporting chaining by passing texture outputs as inputs.

| Node | Description | File Reference |
|-------|-------------|----------------|
| `GTAONode` | Ground Truth Ambient Occlusion with temporal filtering support. | [examples/jsm/tsl/display/GTAONode.js:49-229]() |
| `SSRNode` | Screen Space Reflections with raymarching and optional stochastic reflections. | [examples/jsm/tsl/display/SSRNode.js:36-170]() |
| `SSGINode` | Screen Space Global Illumination for diffuse indirect lighting. | [examples/jsm/tsl/display/SSGINode.js:43-203]() |
| `GaussianBlurNode` | Separable two-pass Gaussian blur with optional premultiplied alpha. | [examples/jsm/tsl/display/GaussianBlurNode.js:14-248]() |
| `OutlineNode` | Edge outline effect driven by selected object information. | [examples/jsm/tsl/display/OutlineNode.js:14-75]() |
| `BloomNode` | Bloom effect node leveraging multi-resolution blur techniques. | [examples/jsm/tsl/display/BloomNode.js:14-180]() |
| `SMAANode` | Subpixel Morphological Antialiasing (TSL implementation). | [examples/jsm/tsl/display/SMAANode.js:14-110]() |
| `DenoiseNode` | General purpose denoiser for temporal/spatial filtering. | [examples/jsm/tsl/display/DenoiseNode.js:14-95]() |
| `TRAANode` | Temporal Reprojection Anti-Aliasing with velocity buffers. | [examples/jsm/tsl/display/TRAANode.js:14-160]() |
| `AfterImageNode` | Produces afterimage trails on moving objects. | [examples/jsm/tsl/display/AfterImageNode.js:14-67]() |
| `SSAAPassNode` | Supersample Anti-Aliasing pass node. | [examples/jsm/tsl/display/SSAAPassNode.js:14-183]() |

Sources: [examples/jsm/tsl/display/GTAONode.js:49-229](), [examples/jsm/tsl/display/SSRNode.js:36-170](), [examples/jsm/tsl/display/SSGINode.js:43-203](), [examples/jsm/tsl/display/GaussianBlurNode.js:14-248](), [examples/jsm/tsl/display/OutlineNode.js:14-75](), [examples/jsm/tsl/display/BloomNode.js:14-180](), [examples/jsm/tsl/display/SMAANode.js:14-110](), [examples/jsm/tsl/display/DenoiseNode.js:14-95](), [examples/jsm/tsl/display/TRAANode.js:14-160](), [examples/jsm/tsl/display/AfterImageNode.js:14-67](), [examples/jsm/tsl/display/SSAAPassNode.js:14-183]()

### 2.4 Node-Based Post-Processing Architecture

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Effect["Post-Processing Effect"]
        SceneInput["Scene + Camera"]
        Chain["Effect Chain / DAG"]
    end

    subgraph "CodeEntitySpace"
        PassFn["pass(scene, camera)"]
        MRTSet["PassNode.setMRT()"]
        NodeBase["TempNode / PassNode"]
        OutNode["RenderPipeline.outputNode"]
        GTAO["GTAONode"]
        SSR["SSRNode"]
        Blur["GaussianBlurNode"]
        SSGI["SSGINode"]
        Outline["OutlineNode"]
        Bloom["BloomNode"]
        SMAA["SMAANode"]
        Denoise["DenoiseNode"]
        TRAA["TRAANode"]
        AfterImage["AfterImageNode"]
        SSAA["SSAAPassNode"]
    end

    SceneInput --> PassFn
    PassFn --> MRTSet
    MRTSet --> NodeBase

    NodeBase --> GTAO
    NodeBase --> SSR
    NodeBase --> Blur
    NodeBase --> SSGI
    NodeBase --> Outline
    NodeBase --> Bloom
    NodeBase --> SMAA
    NodeBase --> Denoise
    NodeBase --> TRAA
    NodeBase --> AfterImage
    NodeBase --> SSAA

    NodeBase --> OutNode
    
    Effect --> NodeBase
    Chain --> OutNode
```

Sources: [src/nodes/display/PassNode.js:22-90](), [src/nodes/display/PassNode.js:182-268](), [examples/jsm/tsl/display/GTAONode.js:49-229](), [examples/jsm/tsl/display/SSRNode.js:36-170](), [examples/jsm/tsl/display/SSGINode.js:43-203](), [examples/jsm/tsl/display/GaussianBlurNode.js:14-248](), [examples/jsm/tsl/display/OutlineNode.js:14-75](), [examples/jsm/tsl/display/BloomNode.js:14-180](), [examples/jsm/tsl/display/SMAANode.js:14-110](), [examples/jsm/tsl/display/DenoiseNode.js:14-95](), [examples/jsm/tsl/display/TRAANode.js:14-160](), [examples/jsm/tsl/display/AfterImageNode.js:14-67](), [examples/jsm/tsl/display/SSAAPassNode.js:14-183]()

---

## 3. Built-In Post-Processing Effects

### 3.1 Ground Truth Ambient Occlusion (GTAO)

`GTAONode` implements a physically motivated ambient occlusion algorithm with temporal filtering support. It requires:
- A depth texture node representing scene depth.
- An optional normal texture node, allowing normal reconstruction if missing.

Key configurable parameters include `radius`, `thickness`, `scale`, `samples`, `resolutionScale`, and `useTemporalFiltering` [examples/jsm/tsl/display/GTAONode.js:49-229]().

Sources: [examples/jsm/tsl/display/GTAONode.js:49-229]()

### 3.2 Screen Space Reflections (SSR)

`SSRNode` performs screen space raymarching to approximate reflections using color, depth, and normal attachments, alongside optional metalness and roughness inputs [examples/jsm/tsl/display/SSRNode.js:36-170]().

Sources: [examples/jsm/tsl/display/SSRNode.js:36-170]()

### 3.3 Screen Space Global Illumination (SSGI)

`SSGINode` computes diffuse indirect lighting using screen-space depth and normals, working as a complementary effect to AO [examples/jsm/tsl/display/SSGINode.js:43-203]().

Sources: [examples/jsm/tsl/display/SSGINode.js:43-203]()

### 3.4 OutlinePass (WebGL)

Traditional WebGL post-processing provides `OutlinePass` for rendering outlines around selected objects using a combination of depth testing, mask generation, and separable blurring [examples/jsm/postprocessing/OutlinePass.js:42-215]().

Sources: [examples/jsm/postprocessing/OutlinePass.js:42-215]()

### 3.5 GaussianBlurNode (WebGPU)

`GaussianBlurNode` implements a separable Gaussian blur as two sequential passes (horizontal and vertical) with optional premultiplied alpha [examples/jsm/tsl/display/GaussianBlurNode.js:14-248]().

Sources: [examples/jsm/tsl/display/GaussianBlurNode.js:14-248]()

### 3.6 Unreal Bloom Pass (WebGL)

`UnrealBloomPass` generates bloom by extracting bright areas via luminance thresholds, creating a multi-resolution mip chain, blurring passes, and compositing with additive blending [examples/jsm/postprocessing/UnrealBloomPass.js:36-206]().

Sources: [examples/jsm/postprocessing/UnrealBloomPass.js:36-206]()

### 3.7 Other Notable Effects

| Effect | Description | Examples / Files |
|--------|-------------|------------------|
| Depth of Field (DOF) | Simulated lens blur via `BokehPass`. Requires depth texture. | [examples/jsm/postprocessing/BokehPass.js:1-50]() |
| Screen Space Ambient Occlusion (SSAO) | Basic AO using depth buffers, faster but less accurate than GTAO. | [examples/jsm/postprocessing/SSAOPass.js:1-50]() |
| SMAA | Subpixel Morphological Anti-Aliasing via `SMAANode` / `SMAAPass`. | [examples/jsm/tsl/display/SMAANode.js:14-110]() |
| FXAA | Fast Approximate Anti-Aliasing shader pass. | [examples/jsm/postprocessing/ShaderPass.js:9-10]() |
| LUT (Look-Up Table) | Color grading with 3D LUT textures. | [examples/jsm/loaders/LUT3dlLoader.js:1-50]() |

Sources: [examples/jsm/tsl/display/SMAANode.js:14-110]()

---

## 4. Effect Chaining and Composition

### 4.1 Chaining with EffectComposer (WebGL)

Passes are pushed into the `EffectComposer` via `addPass()`, creating an ordered list of rendering steps [examples/jsm/postprocessing/EffectComposer.js:42-131]().

Sources: [examples/jsm/postprocessing/EffectComposer.js:42-131]()

### 4.2 Chaining with TSL Nodes (WebGPU)

Outputs of one node can be used as inputs to other nodes, forming an effect graph or DAG, with the `RenderPipeline.outputNode` defining the final output [examples/webgpu_postprocessing_ssr.html:146-192]().

Sources: [examples/webgpu_postprocessing_ssr.html:146-192]()

---

## 5. Implementation Details: Pass Swapping Logic

### 5.1 EffectComposer Swap Logic

In `EffectComposer`, the swapping of read and write render buffers after each pass with `needsSwap === true` is essential to maintain the correct input-output sequencing.

```mermaid
sequenceDiagram
    participant EffectComposer as EffectComposer
    participant Pass as Pass
    participant RB as readBuffer
    participant WB as writeBuffer

    loop for each Pass
        EffectComposer->>Pass: render(renderer, WB, RB)
        Note right of Pass: Reads from RB<br>Writes to WB
        alt needsSwap is true
            EffectComposer->>EffectComposer: swapBuffers()
            Note right of EffectComposer: RB <-> WB swap
        end
    end
```

Sources: [examples/jsm/postprocessing/EffectComposer.js:120-258](), [examples/jsm/postprocessing/EffectComposer.js:136-142]()

### 5.2 Pass Cleanup and Resource Management

Passes implement `dispose()` to free GPU resources like render targets and shaders when no longer needed, avoiding memory leaks [examples/jsm/postprocessing/Pass.js:49-80]().

Sources: [examples/jsm/postprocessing/Pass.js:49-80]()

---

**Sources:**
- [examples/jsm/postprocessing/EffectComposer.js:42-278]()
- [examples/jsm/postprocessing/Pass.js:31-133]()
- [src/nodes/display/PassNode.js:22-268]()
- [examples/jsm/tsl/display/GTAONode.js:49-229]()
- [examples/jsm/tsl/display/SSRNode.js:36-170]()
- [examples/jsm/tsl/display/SSGINode.js:43-203]()
- [examples/jsm/postprocessing/OutlinePass.js:42-215]()
- [examples/jsm/tsl/display/GaussianBlurNode.js:14-248]()
- [examples/jsm/postprocessing/UnrealBloomPass.js:36-206]()
- [examples/webgpu_postprocessing_ssr.html:146-192]()

---

# Page: XR & Immersive Rendering

# XR & Immersive Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/helpers/ViewHelper.js
- examples/jsm/interactive/HTMLMesh.js
- examples/jsm/interactive/InteractiveGroup.js
- examples/jsm/webxr/ARButton.js
- examples/jsm/webxr/OculusHandModel.js
- examples/jsm/webxr/OculusHandPointerModel.js
- examples/jsm/webxr/Text2D.js
- examples/jsm/webxr/VRButton.js
- examples/jsm/webxr/WebGLXRFallback.js
- examples/jsm/webxr/XRButton.js
- examples/jsm/webxr/XRControllerModelFactory.js
- examples/jsm/webxr/XREstimatedLight.js
- examples/jsm/webxr/XRHandMeshModel.js
- examples/jsm/webxr/XRHandModelFactory.js
- examples/jsm/webxr/XRHandPrimitiveModel.js
- examples/screenshots/webgpu_postprocessing_direct.jpg
- examples/screenshots/webgpu_xr_cubes.jpg
- examples/screenshots/webgpu_xr_native_layers.jpg
- examples/screenshots/webgpu_xr_rollercoaster.jpg
- examples/screenshots/webxr_ar_lighting.jpg
- examples/screenshots/webxr_vr_handinput.jpg
- examples/screenshots/webxr_vr_handinput_cubes.jpg
- examples/screenshots/webxr_vr_handinput_pointerclick.jpg
- examples/screenshots/webxr_vr_handinput_pointerdrag.jpg
- examples/screenshots/webxr_vr_handinput_pressbutton.jpg
- examples/screenshots/webxr_vr_handinput_profiles.jpg
- examples/screenshots/webxr_vr_layers.jpg
- examples/screenshots/webxr_vr_rollercoaster.jpg
- examples/screenshots/webxr_vr_sandbox.jpg
- examples/textures/equirectangular/moonless_golf_1k.hdr
- examples/textures/snellen.png
- examples/webgpu_postprocessing_direct.html
- examples/webgpu_xr_cubes.html
- examples/webgpu_xr_native_layers.html
- examples/webgpu_xr_rollercoaster.html
- examples/webxr_ar_cones.html
- examples/webxr_ar_hittest.html
- examples/webxr_ar_lighting.html
- examples/webxr_ar_plane_detection.html
- examples/webxr_vr_handinput.html
- examples/webxr_vr_handinput_cubes.html
- examples/webxr_vr_handinput_pointerclick.html
- examples/webxr_vr_handinput_pointerdrag.html
- examples/webxr_vr_handinput_pressbutton.html
- examples/webxr_vr_handinput_profiles.html
- examples/webxr_vr_layers.html
- examples/webxr_vr_rollercoaster.html
- examples/webxr_vr_sandbox.html
- src/renderers/common/DirectRenderPipeline.js
- src/renderers/common/XRManager.js
- src/renderers/webgpu/WebGPURenderer.Nodes.js
- src/renderers/webgpu/WebGPURenderer.js
- src/renderers/webxr/WebXRController.js

</details>



The purpose and scope of this section cover the Three.js immersive rendering architecture, providing full technical detail on session and frame management (`WebXRManager` and `XRManager` for WebGPU), controller abstraction (`WebXRController`), user interface triggers (`VRButton` and `ARButton`), hand input models and factories (`XRHandModelFactory`, `XRHandPrimitiveModel`, `XRControllerModelFactory`), and their integration with the WebXR Device API.

## WebXR Integration Architecture

Three.js integrates WebXR by managing the browser's XR session and frame lifecycle, synchronizing XR poses with its scene graph, and managing multi-view rendering across WebGL and WebGPU renderers.

### System Components and Data Flow

The following diagram maps key browser WebXR API components to their Three.js code entities, illustrating the data flow and architectural relationships within Three.js for both WebGL and WebGPU rendering backends.

#### WebXR to Code Entity Mapping

```mermaid
graph TD
    subgraph "Browser_WebXR_API"
        navigator_xr["navigator.xr"] -->|"requestSession()"| xr_session["XRSession"]
        xr_session -->|"requestAnimationFrame()"| xr_frame["XRFrame"]
        xr_viewer_pose["XRViewerPose"] -.->|"provides_pose_data_to"| xr_frame
    end

    subgraph "ThreeJS_Code_Entity_Space"
        webgl_renderer["WebGLRenderer"] -->|"owns"| web_xr_manager["WebXRManager"]
        common_renderer["Renderer"] -->|"owns"| xr_manager["XRManager"]
        xr_manager -->|"setSession(session)"| xr_session
        web_xr_manager -->|"setSession(session)"| xr_session
        xr_manager -->|"update()"| array_camera["ArrayCamera"]
        web_xr_manager -->|"update()"| array_camera
        array_camera -->|"contains"| cam_l["PerspectiveCamera (cameraL)"]
        array_camera -->|"contains"| cam_r["PerspectiveCamera (cameraR)"]
    end

    xr_frame -.->|"updates poses"| xr_manager
    xr_frame -.->|"updates poses"| web_xr_manager
```

**Explanation**  
- The browser exposes `navigator.xr`, which allows requesting an `XRSession` [examples/jsm/webxr/VRButton.js:90-95]().  
- The session schedules animation frames returning `XRFrame` instances each frame.  
- `WebGLRenderer` owns `WebXRManager`, while the common `Renderer` uses `XRManager` [src/renderers/common/XRManager.js:33-41]().  
- These managers handle session lifecycle, update cameras per frame, and manage input controllers.  
- An `ArrayCamera` holds two `PerspectiveCamera`s for stereo rendering (`cameraL` and `cameraR`) [src/renderers/common/XRManager.js:83-111]().

Sources: [src/renderers/common/XRManager.js:33-111](), [examples/jsm/webxr/VRButton.js:90-95]()

### XR Management Classes

| Class          | Renderer Type  | Features                                                                                                  |
|----------------|----------------|-----------------------------------------------------------------------------------------------------------|
| `WebXRManager` | WebGLRenderer  | Manages WebGL-specific XR sessions, depth sensing, GL binding, framebuffer scaling, animation loop, input controllers, reference spaces |
| `XRManager`    | Common Renderer (WebGL, WebGPU) | Backend-agnostic, supports multiview, native layers, WebGPU bindings, session lifecycle, event handling, input sources, XR cameras [src/renderers/common/XRManager.js:30-283]() |

Both classes expose flags for enabling XR, managing presentation state, and camera auto-update behavior. They maintain controller arrays and support multiple reference space types such as `local-floor` and `bounded-floor`.

Sources: [src/renderers/common/XRManager.js:30-283]()

## Input and Controllers

Three.js abstracts the WebXR input system into `WebXRController` instances, each representing an XR input source. These controllers provide multiple coordinate spaces relevant for different interaction modes.

### XR Controller Coordinate Spaces and Accessors

| Coordinate Space           | Usage Description                                         | Accessor Method                        |
|---------------------------|-----------------------------------------------------------|--------------------------------------|
| **Target Ray Space**       | Primary pointing ray for UI interactions and selection   | `renderer.xr.getController(index)`  |
| **Grip Space**             | Represents device grip pose for holding/manipulation     | `renderer.xr.getControllerGrip(index)` |
| **Hand Space**             | Articulated hand joints for hand tracking input          | `renderer.xr.getHand(index)`         |

Each method returns a `Group` that is inserted into the Three.js scene graph, representing the corresponding coordinate system of the controller. The `WebXRController` class internally manages these spaces and updates them on XR frames to reflect the physical device position and orientation [src/renderers/webxr/WebXRController.js:12-118]().

Sources: [src/renderers/webxr/WebXRController.js:12-118]()

### Input Flow and Model Architecture

Visual and logical input components map as follows in the code:

```mermaid
graph TD
    subgraph "Natural_Language_Input"
        laser_pointing["Laser Pointing & UI Interaction"]
        object_grip["Physical Object Grip"]
        hand_gestures["Articulated Hand Gestures"]
    end

    subgraph "Code_Entity_Space"
        xr_input_source["XRInputSource"] -->|"drives"| web_xr_controller["WebXRController"]
        web_xr_controller -->|"getTargetRaySpace()"| target_ray_group["Group (TargetRay)"]
        web_xr_controller -->|"getGripSpace()"| grip_group["Group (Grip)"]
        web_xr_controller -->|"getHandSpace()"| hand_group["Group (Hand)"]
        
        controller_model_factory["XRControllerModelFactory"] -->|"createControllerModel()"| controller_model["XRControllerModel"]
        controller_model -->|"attached_to"| grip_group
        
        hand_model_factory["XRHandModelFactory"] -->|"createHandModel()"| hand_model["XRHandModel"]
        hand_model -->|"attached_to"| hand_group
    end

    laser_pointing -.-> target_ray_group
    object_grip -.-> grip_group
    hand_gestures -.-> hand_group
```

**Explanation**  
- The WebXR API provides `XRInputSource` objects representing physical controllers or hands.  
- `WebXRController` wraps these inputs, exposing coordinate spaces in the Three.js scene graph [src/renderers/webxr/WebXRController.js:224-300]().  
- `XRControllerModelFactory` creates detailed 3D visual models for controller grips.  
- `XRHandModelFactory` generates hand models to visualize tracked hands and joint poses [examples/jsm/webxr/XRHandModelFactory.js:18-194]().

Sources:  
[src/renderers/webxr/WebXRController.js:224-300](),  
[examples/jsm/webxr/XRHandModelFactory.js:18-194]()

## Hand Tracking and Models

Three.js offers advanced hand tracking support via model classes compatible with WebXR Hand Input API.

### XR Hand Model Types

| Model Class               | Description                                                        | File Reference                      |
|---------------------------|--------------------------------------------------------------------|-----------------------------------|
| `XRHandPrimitiveModel`    | Renders hand joints as spheres or boxes using instanced meshes     | [examples/jsm/webxr/XRHandPrimitiveModel.js]() |
| `XRHandMeshModel`         | Loads detailed GLTF-based hand mesh and animates it per joint     | [examples/jsm/webxr/XRHandMeshModel.js]()      |
| `OculusHandModel`         | Oculus-specific detailed hand mesh with interaction utilities     | [examples/jsm/webxr/OculusHandModel.js]()      |
| `OculusHandPointerModel`  | Provides pinch-to-click pointer model for Oculus hands             | [examples/jsm/webxr/OculusHandPointerModel.js]() |

### XRHandPrimitiveModel Details

The `XRHandPrimitiveModel` class (instantiated through the `XRHandModelFactory`) represents a hand using primitive shapes for joints, typically spheres or boxes, rendered as an `InstancedMesh`:

- Contains a mesh with 30 instanced primitives for joints [examples/jsm/webxr/XRHandPrimitiveModel.js:58-75]().  
- Manages 25 named joint identifiers per the XR Hand Input API (e.g., `wrist`, `thumb-tip`, `index-finger-tip`) [examples/jsm/webxr/XRHandPrimitiveModel.js:77-103]().  
- Updates the position, rotation, scale of each joint instance according to the tracked XR joint poses every animation frame [examples/jsm/webxr/XRHandPrimitiveModel.js:110-136]().

Sources: [examples/jsm/webxr/XRHandPrimitiveModel.js:58-136]()

### XRHandModelFactory

This factory encapsulates creation of different hand model types:

- Implements `createHandModel(controller, profile)` with profiles such as `'spheres'`, `'boxes'`, or `'mesh'`.  
- Listens for `connected` and `disconnected` events on the provided controllers to manage model lifecycle [examples/jsm/webxr/XRHandModelFactory.js:154-183]().  
- Optionally uses a provided `GLTFLoader` to load detailed hand meshes in `'mesh'` profile [examples/jsm/webxr/XRHandModelFactory.js:104-112]().

Example usage:
```js
const handModelFactory = new XRHandModelFactory();
const hand = renderer.xr.getHand(0);
hand.add(handModelFactory.createHandModel(hand, 'spheres'));
scene.add(hand);
```

Sources: [examples/jsm/webxr/XRHandModelFactory.js:104-191]()

### Interaction Events and Pinch Detection

The WebXR controllers dispatch standard XR events (`select`, `squeeze`, etc.). Specific to hand input, pinch detection is implemented by measuring the distance between thumb and index finger tips:

- Pinch start and end are detected and dispatched as `pinchstart` and `pinchend` events [src/renderers/webxr/WebXRController.js:263-289]().  
- This logic reads joint positions from the `hand` coordinate space and monitors threshold distances for pinch state changes.

Sources: [src/renderers/webxr/WebXRController.js:263-289]()

## UI Components: VRButton and ARButton

To facilitate XR session initiation through the browser, Three.js provides convenient UI button factories.

| Component | XR Session Type | Default Requested Features                                   | Primary Use                                |
|-----------|-----------------|--------------------------------------------------------------|--------------------------------------------|
| `VRButton` | immersive-vr    | `'local-floor'`, `'bounded-floor'`, `'layers'` [examples/jsm/webxr/VRButton.js:70-75]() | Enter immersive VR sessions                 |
| `ARButton` | immersive-ar    | `'local'`, `'dom-overlay'` [examples/jsm/webxr/ARButton.js:53-60]()                    | Start immersive AR sessions with DOM overlay |

### `VRButton` Implementation

- Exposes a static method `createButton(renderer, sessionInit)` that creates a DOM button element with session lifecycle management [examples/jsm/webxr/VRButton.js:22-227]().  
- Interacts with the WebXR API to check whether immersive VR is supported [examples/jsm/webxr/VRButton.js:180-198]().  
- Handles session start/end events to update UI and manages user clicks to invoke `navigator.xr.requestSession`.  
- Integrates `sessiongranted` event listener to automatically trigger session start when available [examples/jsm/webxr/VRButton.js:234-250]().

Sources: [examples/jsm/webxr/VRButton.js:22-250]()

### `ARButton` Implementation

- Similar to `VRButton`, but tailored for immersive AR sessions [examples/jsm/webxr/ARButton.js:13-247]().  
- Adds support for `dom-overlay` feature, allowing an HTML overlay within AR sessions [examples/jsm/webxr/ARButton.js:53-60]().  
- Styled and managed similarly to `VRButton` with session lifecycle callbacks and UI updates [examples/jsm/webxr/ARButton.js:26-92]().

Sources: [examples/jsm/webxr/ARButton.js:13-247]()

## Advanced Rendering and Layers

### WebXR Native Layers and Bindings Support

- The `XRManager` and `WebXRManager` detect support for native WebXR GL bindings via `XRWebGLBinding` (for WebGL) and `XRGPUBinding` (for WebGPU) [src/renderers/common/XRManager.js:183-184]().  
- These bindings enable efficient integration of textures, depth buffers, and rendering layers for immersive XR displays.  
- The managers maintain support for layers (including non-projection layers) through an internal array of layers to support complex compositing scenarios [src/renderers/common/XRManager.js:165]().

Sources: [src/renderers/common/XRManager.js:165-184]()

### XRControllerModelFactory

`XRControllerModelFactory` provides ready-to-use 3D controller models with animation support. It uses the `@webxr-input-profiles/motion-controllers` library to fetch hardware-specific controller glTF profiles, parsing them via `GLTFLoader` and updating component animations every frame.

Example usage:
```js
const controllerModelFactory = new XRControllerModelFactory();

const controllerGrip = renderer.xr.getControllerGrip(0);
controllerGrip.add(controllerModelFactory.createControllerModel(controllerGrip));
scene.add(controllerGrip);
```

Sources: [examples/jsm/webxr/XRHandModelFactory.js:18-194]()

---

# Summary Diagram: XR Systems to Key Classes

```mermaid
graph LR
    subgraph BrowserWebXR
        XRSession["XRSession"]
        XRFrame["XRFrame"]
        XRInputSource["XRInputSource"]
    end

    subgraph ThreeJS
        WebGLRenderer["WebGLRenderer"]
        WebXRManager["WebXRManager"]
        RendererCommon["Renderer"]
        XRManager["XRManager"]
        WebXRController["WebXRController"]
        XRControllerModelFactory["XRControllerModelFactory"]
        XRHandModelFactory["XRHandModelFactory"]
        VRButton["VRButton"]
        ARButton["ARButton"]
    end

    XRSession -->|session object| WebXRManager
    XRSession -->|session object| XRManager
    XRFrame -->|frame data| WebXRManager
    XRFrame -->|frame data| XRManager
    XRInputSource -->|input source| WebXRController

    WebGLRenderer --> WebXRManager
    RendererCommon --> XRManager
    WebXRManager --> WebXRController
    XRManager --> WebXRController

    WebXRController -->|gesture tracking| XRHandModelFactory
    WebXRController -->|controller grip data| XRControllerModelFactory

    WebGLRenderer --> VRButton
    WebGLRenderer --> ARButton
```

Sources:  
[src/renderers/common/XRManager.js](), [src/renderers/webxr/WebXRController.js](),  
[examples/jsm/webxr/XRControllerModelFactory.js](), [examples/jsm/webxr/XRHandModelFactory.js](),  
[examples/jsm/webxr/VRButton.js](), [examples/jsm/webxr/ARButton.js]()

---

# Additional References and Examples

- Examples demonstrating hand input with profiles and pointer clicks: [examples/webxr_vr_handinput_profiles.html](), [examples/webxr_vr_handinput_pointerclick.html]()  
- WebXR hand primitives, meshes, and Oculus hand models for rich interaction: [examples/jsm/webxr/XRHandPrimitiveModel.js](), [examples/jsm/webxr/XRHandMeshModel.js](), [examples/jsm/webxr/OculusHandModel.js]()  
- WebGPU XR example demonstrating integration with `XRManager`: [examples/webgpu_xr_cubes.html](), [examples/webgpu_xr_native_layers.html]()

Sources:  
[examples/webxr_vr_handinput_profiles.html](), [examples/webxr_vr_handinput_pointerclick.html](), [examples/webgpu_xr_cubes.html]()  

---

# Conclusion

The Three.js XR & Immersive Rendering system offers a comprehensive, layered abstraction over the WebXR Device API that:

- Facilitates session management and lifecycle integration for WebGL and WebGPU renderers.  
- Abstracts multiple coordinate spaces for XR controllers and articulated hands via `WebXRController`.  
- Provides rich controller and hand visual models via model factories that handle asynchronous asset loading and live animation.  
- Offers UI helper components (`VRButton` and `ARButton`) for seamless session activation in web applications.  
- Supports advanced XR rendering features including native layer and texture binding for optimized performance.

This architecture enables developers to build immersive VR and AR experiences with detailed input and rendering control while leveraging the evolving WebXR ecosystem seamlessly.

# End of 3.7 XR & Immersive Rendering

---

# Page: Raycasting & Intersection Testing

# Raycasting & Intersection Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/screenshots/webgl_geometry_text.jpg
- src/core/Raycaster.js
- src/math/Box2.js
- src/math/Box3.js
- src/math/Line3.js
- src/math/MathUtils.js
- src/math/Plane.js
- src/math/Ray.js
- src/math/Sphere.js
- src/math/Triangle.js
- test/unit/src/core/Raycaster.tests.js
- test/unit/src/math/Box2.tests.js
- test/unit/src/math/Box3.tests.js
- test/unit/src/math/Cylindrical.tests.js
- test/unit/src/math/Frustum.tests.js
- test/unit/src/math/Line3.tests.js
- test/unit/src/math/MathUtils.tests.js
- test/unit/src/math/Ray.tests.js
- test/unit/src/math/Sphere.tests.js
- test/unit/src/math/Triangle.tests.js

</details>



This document provides a high-level overview of the raycasting and intersection testing system within Three.js. Raycasting is fundamental for spatial queries such as mouse picking, collision detection, and determining visibility or line-of-sight in 3D scenes. The system combines the `Raycaster` class for interface and configuration, the `Ray` primitive for mathematical operations, geometry-specific intersection algorithms, and bounding volume acceleration techniques.

---

## System Overview

Three.js implements a comprehensive raycasting system that abstracts diverse geometric intersection tests into a uniform API. This design allows objects of various types to define custom ray intersection behavior while enabling efficient broad-phase and fine-grained intersection testing.

### Core Components

- **`Raycaster`**: Main interface class encapsulating a `Ray` instance and configuration parameters to perform intersection tests against `Object3D` hierarchies. It supports filtering by distance (`near`, `far`), type-specific thresholds, and layer masks. The `Raycaster` delegates intersection tests to the objects' own `raycast()` methods [src/core/Raycaster.js:13-96]().
- **`Ray`**: A mathematical half-line defined by an origin point and a normalized direction vector. It provides primitive intersection tests with basic geometry components like spheres, boxes, planes, and triangles, which are used internally by more complex intersection routines [src/math/Ray.js:14-38]().
- **`Object3D.raycast()`**: Polymorphic method implemented by subclasses such as `Mesh`, `Line`, `Points`, and `Sprite` that encapsulate the specific geometry and intersection logic for those object types. This method allows each object class to optimize intersection testing as needed for its primitive form.
- **Bounding Volumes**: Acceleration structures to hasten raycasting by quickly discarding objects whose bounding volumes are not intersected by the ray.
  - `Box3` (Axis-Aligned Bounding Box) is commonly used for quick pruning [src/math/Box3.js:4-6]().
  - `Sphere` bounding volumes provide a fast conservative test [src/math/Sphere.js:8-12]().
  These bounding volumes enable an efficient early-exit mechanism before expensive per-primitive intersection tests are invoked.

Sources: [src/core/Raycaster.js:13-96](), [src/math/Ray.js:14-38](), [src/math/Box3.js:4-6](), [src/math/Sphere.js:8-12]()

---

### Raycasting Execution Flow

```mermaid
graph TD
    subgraph "Input_Layer"
        coords["Vector2 coords (NDC)"] --> SetFromCamera["Raycaster.setFromCamera()"]
        camera["Camera instance"] --> SetFromCamera
        controller["WebXRController"] --> SetFromXR["Raycaster.setFromXRController()"]
    end

    subgraph "Raycaster_System (src/core/Raycaster.js)"
        Raycaster["Raycaster"]
        SetFromCamera --> Raycaster
        SetFromXR --> Raycaster
        Raycaster --> IntersectObj["intersectObject(object, recursive)"]
        Raycaster --> IntersectObjs["intersectObjects(objects, recursive)"]
    end

    subgraph "Object_3D_Implementations"
        MeshCast["Mesh.raycast()"]
        LineCast["Line.raycast()"]
        PointsCast["Points.raycast()"]
        SpriteCast["Sprite.raycast()"]
    end

    IntersectObj --> MeshCast
    IntersectObj --> LineCast
    IntersectObj --> PointsCast
    IntersectObj --> SpriteCast

    MeshCast --> IntersectObjResults["Intersection[] (sorted by distance)"]
```

This diagram summarizes the typical usage pattern where input coordinates or controller poses define a ray, which the `Raycaster` uses to query intersecting objects with polymorphic `raycast()` algorithms.

Sources: [src/core/Raycaster.js:13-202](), [src/objects/Mesh.js:238-247](), [src/objects/Line.js:172-188](), [src/objects/Points.js:110-125](), [src/objects/Sprite.js:141-184]()

---

## Raycaster Class Overview

The `Raycaster` class is the central API for raycasting operations in Three.js. It encapsulates a `Ray` and configuration options that affect intersection queries. For detailed documentation on the API, ray math, and intersection methods, see [Raycaster API & Ray Math](#4.1).

Key properties and methods include:

| Property/Method         | Description                                                                                         | Reference                              |
|------------------------|-------------------------------------------------------------------------------------------------|--------------------------------------|
| `ray`                  | The internal `Ray` instance representing origin and normalized direction.                        | [src/core/Raycaster.js:30]()         |
| `near`                 | Minimum distance threshold for intersections; results closer than `near` are ignored.            | [src/core/Raycaster.js:38]()         |
| `far`                  | Maximum distance threshold for intersections; results farther than `far` are ignored.            | [src/core/Raycaster.js:46]()         |
| `camera`               | Reference to camera used for view-dependent raycasting (e.g., sprites).                         | [src/core/Raycaster.js:56]()         |
| `layers`               | Layer mask to restrict intersection tests to objects on specific layers.                         | [src/core/Raycaster.js:69]()         |
| `params`               | Configuration object with intersection thresholds per object type (e.g., `Line`, `Points`).     | [src/core/Raycaster.js:88-94]()      |
| `set(origin, direction)`   | Sets ray origin and direction explicitly (expects normalized direction).                         | [src/core/Raycaster.js:104-110]()    |
| `setFromCamera(coords, camera)` | Sets ray based on 2D normalized device coordinates and camera parameters.                        | [src/core/Raycaster.js:119-139]()    |
| `setFromXRController(controller)` | Sets ray from a WebXR controller's pose matrix.                                               | [src/core/Raycaster.js:147-156]()    |

Sources: [src/core/Raycaster.js:13-156]()

---

## Intersection Algorithms & Spatial Queries

Intersection testing employs a multi-stage process with object-type specialization to efficiently produce accurate results. Mesh, line, point, and sprite primitives handle ray queries via specialized routines that evaluate geometry buffers or analytical bounds.

Bounding volume tests (e.g., `Box3` and `Sphere`) often preface detailed geometry tests. If bounding volumes are not intersected, the detailed tests are skipped to improve performance. For advanced spatial query patterns, GPU-based picking, bounding volume hierarchies (BVH), and spatial helpers like Octrees, OBBs, and Convex Hulls, see [Picking & Spatial Queries](#4.2).

Sources: [src/core/Raycaster.js:158-202](), [src/math/Box3.js:141-161](), [src/math/Sphere.js:172-195]()

---

## Raycaster Class Relationships

```mermaid
classDiagram
    class Raycaster {
      +Ray ray
      +number near
      +number far
      +intersectObject(object, recursive) Array
      +setFromCamera(coords, camera)
      +setFromXRController(controller)
    }
    class Ray {
      +Vector3 origin
      +Vector3 direction
    }
    class Mesh {
      +raycast(raycaster, intersects)
    }
    class Line {
      +raycast(raycaster, intersects)
    }
    class Points {
      +raycast(raycaster, intersects)
    }
    class Sprite {
      +raycast(raycaster, intersects)
    }

    Raycaster "1" *-- "1" Ray : "has"
    Raycaster ..> Mesh : "intersects"
    Raycaster ..> Line : "intersects"
    Raycaster ..> Points : "intersects"
    Raycaster ..> Sprite : "intersects"
```

This class diagram clarifies how `Raycaster` contains a `Ray` and delegates intersection to various object types implementing `raycast()`.

Sources: [src/core/Raycaster.js:13-30](), [src/objects/Mesh.js:238-247](), [src/objects/Line.js:172-188](), [src/objects/Points.js:110-125](), [src/objects/Sprite.js:141-184]()

---

## Child Pages

For comprehensive technical details on raycasting and intersection testing, see the following child pages:

- [Raycaster API & Ray Math](#4.1) — Covers the full `Raycaster` class API, mathematical `Ray` primitives, detailed intersection algorithms for mesh, line, points, and sprites; including threshold tuning and layer filtering.
- [Picking & Spatial Queries](#4.2) — Discusses GPU-accelerated picking patterns, interactive examples such as voxel painting and cube selection, spatial helpers like Octrees and bounding volume queries, and common mouse-based selection patterns.

Sources: 
[src/core/Raycaster.js:13-202](), 
[src/math/Ray.js:14-38]()

---

# Page: Raycaster API & Ray Math

# Raycaster API & Ray Math

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/screenshots/webgl_geometry_text.jpg
- src/core/Raycaster.js
- src/extras/core/Curve.js
- src/math/Box2.js
- src/math/Box3.js
- src/math/Line3.js
- src/math/MathUtils.js
- src/math/Plane.js
- src/math/Ray.js
- src/math/Sphere.js
- src/math/Triangle.js
- src/objects/Bone.js
- src/objects/Group.js
- src/objects/InstancedMesh.js
- src/objects/LOD.js
- src/objects/Line.js
- src/objects/LineLoop.js
- src/objects/LineSegments.js
- src/objects/Mesh.js
- src/objects/Points.js
- src/objects/Skeleton.js
- src/objects/SkinnedMesh.js
- src/objects/Sprite.js
- test/unit/src/core/Raycaster.tests.js
- test/unit/src/math/Box2.tests.js
- test/unit/src/math/Box3.tests.js
- test/unit/src/math/Cylindrical.tests.js
- test/unit/src/math/Frustum.tests.js
- test/unit/src/math/Line3.tests.js
- test/unit/src/math/MathUtils.tests.js
- test/unit/src/math/Ray.tests.js
- test/unit/src/math/Sphere.tests.js
- test/unit/src/math/Triangle.tests.js

</details>



This page details the `Raycaster` class in Three.js, its underlying `Ray` primitive, and how it performs intersection tests with various 3D objects such as `Mesh`, `Line`, `Points`, and `Sprite`. It covers configuration options including thresholds and layer filtering, and explains how raycasting integrates with the scene graph for object picking and spatial queries.

---

## The Raycaster Class

The `Raycaster` class is a core utility for performing raycasting. It is primarily used for mouse picking, spatial queries, and collision detection within 3D scenes. At its core, `Raycaster` defines a ray with an origin and a normalized direction vector, and provides methods to identify intersections with various objects.

### Constructor and Properties

The constructor takes:

- `origin` (`Vector3`): The starting point of the ray.
- `direction` (`Vector3`): The normalized direction vector of the ray.
- Optional `near` and `far` parameters to limit the valid intersection distances along the ray.

Key properties:

- `ray` (`Ray`): The ray object encapsulating origin and direction used for intersection tests.
- `near` (`number`): Minimum intersection distance to consider.
- `far` (`number`): Maximum intersection distance to consider.
- `camera` (`Camera | null`): Reference camera used for view-dependent object raycasting, like sprites.
- `layers` (`Layers`): Controls object intersection filtering based on layer membership.
- `params` (object): Holds threshold and other parameters for different object types to control intersection sensitivity.

```js
raycaster = new Raycaster( origin, direction, near, far );
```

Full constructor and property definitions are in `[src/core/Raycaster.js:13-96]()`.

Sources: `[src/core/Raycaster.js:13-96]()`

### Methods to Set the Ray

- `set(origin, direction)`: Directly sets the ray origin and direction.
- `setFromCamera(coords, camera)`: Sets the ray from normalized device coordinates and a camera, useful for mouse picking.
- `setFromXRController(controller)`: Sets the ray based on a WebXR controller's world matrix.

These methods update the internal `ray` object for later intersection checks (`[src/core/Raycaster.js:104-156]()`).

Sources: `[src/core/Raycaster.js:104-156]()`

### Raycasting Process Flow

Raycasting occurs by invoking `intersectObject()` or `intersectObjects()`. This triggers polymorphic `raycast()` calls on objects of type `Mesh`, `Line`, `Points`, `Sprite`, and `LOD`. Each type implements its own intersection logic optimized for its geometry.

The general flow is:

```mermaid
graph TD
    Raycaster_intersectObject["Raycaster.intersectObject (src/core/Raycaster.js)"] --> Object_raycast{"object.raycast (Polymorphic method)"}
    Object_raycast -- "Mesh" --> Mesh_raycast["Mesh.raycast (src/objects/Mesh.js)"]
    Object_raycast -- "Line" --> Line_raycast["Line.raycast (src/objects/Line.js)"]
    Object_raycast -- "Points" --> Points_raycast["Points.raycast (src/objects/Points.js)"]
    Object_raycast -- "Sprite" --> Sprite_raycast["Sprite.raycast (src/objects/Sprite.js)"]
    Object_raycast -- "LOD" --> LOD_raycast["LOD.raycast"]

    Mesh_raycast --> SphereTest["BoundingSphere Intersection Test"]
    SphereTest -- "Hit" --> LocalTransform["Transform Ray to Local Space"]
    LocalTransform --> BoxTest["BoundingBox Intersection Test"]
    BoxTest -- "Hit" --> TriangleTest["Ray.intersectTriangle (src/math/Ray.js)"]
    TriangleTest --> AddIntersection["Add Intersection to Results"]

    Line_raycast --> SegmentTest["Ray.distanceSqToSegment (src/math/Ray.js)"]
    SegmentTest --> AddIntersection

    Points_raycast --> PointTest["Ray.distanceSqToPoint (src/objects/Points.js)"]
    PointTest --> AddIntersection

    Sprite_raycast --> SpriteTriangle["Ray.intersectTriangle"]
    SpriteTriangle --> AddIntersection

    AddIntersection --> SortResults["Sort results by distance"]
```

Sources: `[src/core/Raycaster.js:198-204]`, `[src/objects/Mesh.js:238-260]`, `[src/objects/Line.js:172-239]`, `[src/objects/Points.js:110-169]()`

---

## The Ray Primitive

The `Ray` class represents a half-line in 3D space by an origin point and a normalized direction vector. It implements vital mathematical operations for geometric analysis and intersection tests.

### Ray Mathematical Operations

`Ray` provides:

- `at(t, target)`: Computes a point along the ray at distance `t`.
- `lookAt(v)`: Sets ray direction to point towards vector `v`.
- `recast(t)`: Moves the ray origin along the ray by distance `t`.
- `closestPointToPoint(point, target)`: Finds closest point on ray to given point.
- `distanceToPoint(point)`: Distance from ray to a point.
- `distanceSqToSegment(v0, v1, optionalPointOnRay, optionalPointOnSegment)`: Squared distance from ray to a segment.

### Ray Intersection Primitives

The Ray can intersect with various primitives:

- `intersectSphere(sphere, target)`: Returns closest intersection point with a `Sphere`.
- `intersectBox(box, target)`: Returns closest intersection point with an axis-aligned bounding `Box3`.
- `intersectPlane(plane, target)`: Returns intersection point with a `Plane`.
- `intersectTriangle(a, b, c, backfaceCulling, target)`: Intersection with a `Triangle` using Möller–Trumbore algorithm.

This primitive math enables `Raycaster` to implement efficient intersection algorithms.

Sources: `[src/math/Ray.js]()`, `[src/math/Box3.js:6-39]`, `[src/math/Sphere.js]`, `[src/math/Triangle.js]()`

---

## Intersection Methods for 3D Objects

`Raycaster` invokes the method `raycast(raycaster, intersects)` polymorphically on objects inheriting from `Object3D`. These methods perform optimized intersection checks adjusted to the object type and geometry format.

### Mesh Intersection

The `Mesh.raycast()` method is the most involved as it requires polygonal intersection testing against triangles.

Steps involved:

- Check if the mesh's bounding sphere (in world space) intersects the ray. Early exit if no overlap.
- Transform the ray from world space into the mesh's local object space by applying inverse world matrix.
- Check bounding box in local space if present.
- Iterate triangles in geometry. For indexed geometries, use indices; otherwise, linear vertex ordering.
- Compute potential intersections using `Ray.intersectTriangle()` on each face triangle.
- If the mesh has morph targets, vertex positions used for intersection tests account for current morph weights with `getVertexPosition()`.
- Add intersected triangles to the output list with intersection point, distance, UV coordinates, and face info.

Sources: `[src/objects/Mesh.js:238-345]()`, `[src/objects/SkinnedMesh.js:178-211]()`, `[src/objects/InstancedMesh.js:115-180]()`

### Line and Points Intersection

- **Line (`Line.raycast`):**
  Uses `Ray.distanceSqToSegment()` to check the closest distance between the ray and each line segment (`[src/objects/Line.js:172-239]()`).
  The intersection is accepted if this squared distance is less than the squared configured threshold (`raycaster.params.Line.threshold`).

- **Points (`Points.raycast`):**
  Uses `Ray.distanceSqToPoint()` via helper function `testPoint()` to check the distance from the ray to each point vertex (`[src/objects/Points.js:110-238]()`).
  An intersection is recorded if this distance is within the configured point threshold (`raycaster.params.Points.threshold`).

Thresholds allow lines and points, which lack volume, to be "thickened" for picking.

Sources: `[src/objects/Line.js:172-239]`, `[src/objects/Points.js:110-238]`, `[src/core/Raycaster.js:88-94]()`

### Sprite Intersection

Sprites are 2D billboards always facing the camera. Intersection testing requires the `Raycaster.camera` to be set for correct ray-to-sprite intersection (`[src/objects/Sprite.js]()`).

- Transforms the sprite quad vertices into camera/view space accounting for sprite center, scale, and rotation.
- Performs triangle intersection tests against the two triangles forming the sprite quad using `ray.intersectTriangle()`.
- If intersection occurs within the near/far clipping range, intersection info including UV coordinates is returned.

Sources: `[src/objects/Sprite.js]()`

---

## Threshold Configuration

The `Raycaster.params` object provides hit-test configuration per object type, allowing adjustment of hit tolerances for lines, points, and other special cases (`[src/core/Raycaster.js:88-94]()`).

| Object Type | Parameter | Description |
| ----------- | --------- | ----------- |
| `Line`      | `threshold` | World units thickness used for accepting ray-line intersections. Default `1`. |
| `Points`    | `threshold` | World units radius for point hit detection. Default `1`. |
| `Mesh`      | (no threshold) | Filled polygonal intersection, no threshold needed. |
| `Sprite`    | (no threshold) | Ray-triangle intersection with size depending on sprite scale. |

Example:

```js
raycaster.params.Line.threshold = 2; // Hit radius doubles
```

Diagram of `Raycaster.params` structure:

```mermaid
graph LR
    subgraph "RaycasterParams [src/core/Raycaster.js]"
        RaycasterParams["Raycaster.params"] --> MeshParams["Mesh: {}"]
        RaycasterParams --> LineParams["Line: { threshold: 1 }"]
        RaycasterParams --> LODParams["LOD: {}"]
        RaycasterParams --> PointsParams["Points: { threshold: 1 }"]
        RaycasterParams --> SpriteParams["Sprite: {}"]
    end
```

Sources: `[src/core/Raycaster.js:88-94]()`

---

## Layers Filtering

The `Raycaster` includes a `layers` property (an instance of `Layers`) which restricts intersection queries to objects matching at least one enabled layer (`[src/core/Raycaster.js:69]()`).

When `raycaster.intersectObject()` is invoked, the object's `layers` property is tested against the raycaster's `layers` mask. Objects failing the test are skipped to avoid unnecessary raycast calls.

Illustrative sequence diagram:

```mermaid
sequenceDiagram
    participant RC as "Raycaster [src/core/Raycaster.js]"
    participant OBJ as "Object3D [src/core/Object3D.js]"
    participant L as "Layers [src/core/Layers.js]"

    RC->>OBJ: intersectObject(object)
    OBJ->>L: test(raycaster.layers, object.layers)
    alt Layers match
        OBJ->>OBJ: raycast(raycaster, intersects)
    else No match
        Note right of OBJ: skip object from raycasting
    end
```

Layers filtering is fundamental for selective picking or visibility filtering before geometric hits.

Sources: `[src/core/Raycaster.js:69]`, `[src/core/Raycaster.js:198-204]()`

---

## Integration with the Scene Graph

The raycasting process integrates tightly with the scene graph traversal. The method `raycaster.intersectObject(object, recursive = false)` performs:

- If the object's layers pass the raycaster filter, its `raycast(raycaster, intersects)` method is invoked.
- If `recursive` is `true`, the method recurses into the object's children to accumulate hits.
- After all tests, the intersection results array is sorted by ascending distance from the ray origin, ensuring closer intersections appear first for picking.

This depth-first traversal with layer filtering and per-object polymorphic testing enables flexible and efficient spatial queries in complex scenes.

Sources: `[src/core/Raycaster.js:198-204]`, `[src/objects/Mesh.js:238-260]()`

---

## Raycaster API & Ray Math Summary Diagram

This diagram associates the core system concepts with their implementation classes and methods:

```mermaid
graph TD
    subgraph "Raycaster API"
        Raycaster["class Raycaster [src/core/Raycaster.js]"]
        Raycaster --> ray["property ray: Ray"]
        Raycaster --> layers["property layers: Layers"]
        Raycaster --> params["property params"]
        Raycaster --> intersectObject["method intersectObject(object, recursive)"]
        Raycaster --> setFromCamera["method setFromCamera(coords, camera)"]
    end

    subgraph "Ray Math Primitives"
        Ray["class Ray [src/math/Ray.js]"]
        Ray --> intersectTriangle["intersectTriangle(...)"]
        Ray --> distanceSqToSegment["distanceSqToSegment(...)"]
        Ray --> intersectSphere["intersectSphere(...)"]
    end

    subgraph "Object Raycast Methods"
        Mesh["class Mesh [src/objects/Mesh.js]"]
        Mesh --> raycastMesh["method raycast(raycaster, intersects)"]
        Line["class Line [src/objects/Line.js]"]
        Line --> raycastLine["method raycast(raycaster, intersects)"]
        Points["class Points [src/objects/Points.js]"]
        Points --> raycastPoints["method raycast(raycaster, intersects)"]
        Sprite["class Sprite [src/objects/Sprite.js]"]
        Sprite --> raycastSprite["method raycast(raycaster, intersects)"]
    end

    Raycaster --> Ray
```

Sources: `[src/core/Raycaster.js]`, `[src/math/Ray.js]`, `[src/objects/Mesh.js]`, `[src/objects/Line.js]`, `[src/objects/Points.js]`, `[src/objects/Sprite.js]()`

---

## References & Sources

- `Raycaster` implementation: `[src/core/Raycaster.js:13-156,198-204]()`
- `Ray` math: `[src/math/Ray.js]()`
- `Mesh` raycast: `[src/objects/Mesh.js:238-345]()`
- `Line` raycast: `[src/objects/Line.js:172-239]()`
- `Points` raycast: `[src/objects/Points.js:110-238]()`
- `Sprite` raycast: `[src/objects/Sprite.js]()`
- Threshold configuration: `[src/core/Raycaster.js:88-94]()`
- Layers filtering: `[src/core/Raycaster.js:69]()`

---

# Page: Picking & Spatial Queries

# Picking & Spatial Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/interactive/SelectionBox.js
- examples/jsm/interactive/SelectionHelper.js
- examples/jsm/lights/LightProbeGenerator.js
- examples/jsm/lights/RectAreaLightTexturesLib.js
- examples/jsm/lights/RectAreaLightUniformsLib.js
- examples/jsm/math/Capsule.js
- examples/jsm/math/ColorConverter.js
- examples/jsm/math/ColorSpaces.js
- examples/jsm/math/ConvexHull.js
- examples/jsm/math/ImprovedNoise.js
- examples/jsm/math/Lut.js
- examples/jsm/math/MeshSurfaceSampler.js
- examples/jsm/math/OBB.js
- examples/jsm/math/Octree.js
- examples/jsm/math/SimplexNoise.js
- examples/jsm/misc/TileCreasedNormalsPlugin.js
- examples/screenshots/webgl_batch_lod_bvh.jpg
- examples/screenshots/webgl_buffergeometry.jpg
- examples/screenshots/webgl_geometry_csg.jpg
- examples/screenshots/webgl_geometry_extrude_splines.jpg
- examples/screenshots/webgl_geometry_teapot.jpg
- examples/screenshots/webgl_instancing_raycast.jpg
- examples/screenshots/webgl_instancing_scatter.jpg
- examples/screenshots/webgl_interactive_buffergeometry.jpg
- examples/screenshots/webgl_lensflares.jpg
- examples/screenshots/webgl_loader_3dtiles.jpg
- examples/screenshots/webgl_loader_fbx.jpg
- examples/screenshots/webgl_loader_fbx_nurbs.jpg
- examples/screenshots/webgl_loader_ttf.jpg
- examples/screenshots/webgl_lod.jpg
- examples/screenshots/webgl_modifier_subdivision.jpg
- examples/screenshots/webgl_raycaster_bvh.jpg
- examples/screenshots/webgpu_lightprobe_cubecamera.jpg
- examples/textures/cesiumion.png
- examples/textures/google_on_non_white_hdpi.png
- examples/webgl_batch_lod_bvh.html
- examples/webgl_buffergeometry.html
- examples/webgl_buffergeometry_drawrange.html
- examples/webgl_buffergeometry_indexed.html
- examples/webgl_buffergeometry_uint.html
- examples/webgl_geometry_csg.html
- examples/webgl_geometry_teapot.html
- examples/webgl_instancing_raycast.html
- examples/webgl_lightprobe_cubecamera.html
- examples/webgl_lights_rectarealight.html
- examples/webgl_loader_3dtiles.html
- examples/webgl_loader_fbx_nurbs.html
- examples/webgl_materials_cubemap.html
- examples/webgl_materials_envmaps.html
- examples/webgl_modifier_subdivision.html
- examples/webgl_raycaster_bvh.html
- examples/webgl_raycaster_sprite.html
- examples/webgl_raycaster_texture.html
- src/math/Color.js
- src/math/ColorManagement.js
- src/renderers/webgl/WebGLOutput.js
- test/unit/addons/math/ColorConverter.tests.js
- test/unit/addons/math/Octree.tests.js
- test/unit/src/math/Color.tests.js
- test/unit/src/math/ColorManagement.tests.js

</details>



This leaf page details advanced techniques for object interaction, picking, and spatial querying within Three.js scenes. It covers CPU-based raycasting, GPU-based picking, high-performance Bounding Volume Hierarchy (BVH) raycasting via external extensions, spatial partitioning helpers (`Octree`, `OBB`, `ConvexHull`, `MeshSurfaceSampler`), and interactive selection tools (`SelectionBox`, `SelectionHelper`).

---

## CPU-Based Picking & Mouse Selection Patterns

Three.js provides the `Raycaster` class as the central tool for CPU-based picking. It casts rays into the scene and tests intersections with various geometry types, supporting meshes, lines, points, and sprites.

### Basic Object Selection Workflow

The generic steps to select objects using mouse or pointer events involve:

1. **Normalize Coordinates**: Screen coordinates are converted to Normalized Device Coordinates (NDC) in the `[-1, +1]` range for both X and Y, by using utilities like `Vector2` for the pointer [examples/webgl_interactive_cubes.html:49,117-118]().
2. **Configure Ray**: The method `Raycaster.setFromCamera(pointer, camera)` configures the `Raycaster` to create a ray from the camera through the NDC point, supporting both perspective and orthographic cameras [examples/webgl_interactive_cubes.html:144]().
3. **Query Intersections**: Invoke `raycaster.intersectObjects(objects, recursive)` to perform intersection tests against scene objects. It returns an ordered array of intersection objects sorted by distance [examples/webgl_interactive_cubes.html:146]().
4. **Process Closest Result**: The closest intersection (first element) can be inspected for hit object, intersection point, face information, and UV coordinates [examples/webgl_interactive_cubes.html:148-166]().

The intersection data contains:
- `distance`: the distance from the ray origin to the intersection point,
- `point`: the intersection position in world coordinates,
- `face`: face information (vertex indices and normals),
- `faceIndex`: index of the intersected face,
- `object`: the intersected Three.js object reference,
- `uv`: UV coordinates at the intersection.

### Interactive Example: Voxel Painter

The **Voxel Painter** example demonstrates adding/removing voxels via picking and interaction:
- It uses raycaster intersections against helper planes and existing voxels.
- When placing new voxels, it calculates the spawn position by offsetting the intersection point by the face normal [examples/webgl_interactive_voxelpainter.html:180-182]().
- The position is snapped to a grid using vector math (`divideScalar(50).floor().multiplyScalar(50).addScalar(25)`) for voxel alignment [examples/webgl_interactive_voxelpainter.html:182]().
- Holding the `Shift` key modifies interaction for voxel removal, which updates the scene and associated object arrays [examples/webgl_interactive_voxelpainter.html:166-172]().
- Roll-over mesh visualizes the next voxel placement position dynamically during pointer movement [examples/webgl_interactive_voxelpainter.html:143-145]().

### Threshold Adjustments for Line and Points Picking

- Lines: The `raycaster.params.Line.threshold` property can be increased to enlarge the hit-test radius around lines for better picking results on thin geometry [examples/webgl_interactive_lines.html:134]().
- Points: Similarly, `raycaster.params.Points.threshold` adapts picking sensitivity for point clouds to reliably detect intersections [examples/webgl_interactive_raycasting_points.html:44]().

### Raycasting Process Flow & Code Entity Mapping

```mermaid
graph TD
    PointerEvent["PointerEvent"] --> Normalize["NormalizeToNDC"]
    Normalize --> RaycasterSet["Raycaster.setFromCamera"]
    RaycasterSet --> Intersect["Raycaster.intersectObjects"]
    Intersect --> IntersectionResult["IntersectionArray"]
    IntersectionResult --> ProcessHit["ProcessIntersectionPoint"]

    subgraph CodeEntities
        Normalize["Vector2 pointer coord conversion"]
        RaycasterSet["Raycaster.setFromCamera(pointer, camera)"]
        Intersect["Raycaster.intersectObjects(objects, recursive)"]
        IntersectionResult["Sorted intersection objects"]
    end
```
Sources: [examples/webgl_interactive_cubes.html:49,115-166](), [examples/webgl_interactive_voxelpainter.html:131-182](), [examples/webgl_interactive_lines.html:134](), [examples/webgl_interactive_raycasting_points.html:44]()

---

## GPU-Based Picking Patterns

For scenes with thousands of dynamic objects, CPU-based raycasting can become expensive. Three.js supports GPU picking patterns using an integer framebuffer render target to encode object IDs per pixel, enabling fast screen-space queries.

### Implementation Details

- A **picking scene** is constructed by replicating the main scene geometry but assigning each mesh a specialized `ShaderMaterial`. This shader encodes each vertex's ID into a flat varying passed to the fragment shader [examples/webgl_interactive_cubes_gpu.html:85-93]().
- Geometries gain a custom vertex attribute `id` via `Int16BufferAttribute`, and the material is set to use integer types (`THREE.IntType`) enabling integer output [examples/webgl_interactive_cubes_gpu.html:121-131]().
- The fragment shader outputs the integer ID per pixel using GLSL 3.0 features in `out uvec4 out_id` format. This maintains a one-to-one mapping between pixel and object instance IDs [examples/webgl_interactive_cubes_gpu.html:93-119]().
- A `WebGLRenderTarget` with `type: THREE.IntType`, `format: THREE.RGBAIntegerFormat`, and `internalFormat: 'RGBA32I'` captures this integer ID render pass [examples/webgl_interactive_cubes_gpu.html:86-92]().
- Pixel readback via `renderer.readRenderTargetPixels()` fetches the unique object ID under the cursor, enabling direct object ID queries without CPU raycasting [examples/webgl_interactive_cubes_gpu.html:194-196]().

### GPU Picking Architecture & Code Entities

```mermaid
graph LR
    Mesh["MeshGeometry"] --> PickingScene["ShaderMaterialEncodingIDs"]
    PickingScene --> IntRenderTarget["WebGLRenderTarget_RGBA32I"]
    IntRenderTarget --> PixelReadback["renderer.readRenderTargetPixels"]
    PixelReadback --> PickingResult["ObjectID"]
```
Sources: [examples/webgl_interactive_cubes_gpu.html:85-131](), [examples/webgl_interactive_cubes_gpu.html:194-196]()

---

## BVH (Bounding Volume Hierarchy) & High-Performance Spatial Queries

For dense polygon meshes (such as scanned models or complex CAD assets), standard CPU raycasting against raw triangles is slow ($O(N)$). The `three-mesh-bvh` ecosystem provides hardware-accelerated BVH construction and raycasting.

### BVH Extension Integration

- **`BufferGeometry.prototype.computeBoundsTree`**: Extends `BufferGeometry` to build a hierarchical spatial tree over triangle indices [examples/webgl_raycaster_bvh.html:51]().
- **`BufferGeometry.prototype.disposeBoundsTree`**: Cleans up BVH memory buffers [examples/webgl_raycaster_bvh.html:52]().
- **`Mesh.prototype.raycast`**: Overrides default mesh raycasting (`acceleratedRaycast`) to traverse the BVH tree logarithmically ($O(\log N)$) instead of looping through all triangles [examples/webgl_raycaster_bvh.html:53]().
- **`BVHHelper`**: Visualizes the spatial nodes of the BVH at configurable depths for debugging intersection trees [examples/webgl_raycaster_bvh.html:145-148]().

### BVH Raycasting Workflow

```mermaid
graph TD
    Geometry["BufferGeometry"] --> ComputeTree["geometry.computeBoundsTree()"]
    ComputeTree --> BVHInstance["geometry.boundsTree (BVH)"]
    BVHInstance --> OverrideRaycast["Mesh.prototype.raycast = acceleratedRaycast"]
    OverrideRaycast --> Query["Raycaster.intersectObject(mesh)"]
    Query --> LogarithmicTraversal["Fast BVH Tree Traversal"]
```
Sources: [examples/webgl_raycaster_bvh.html:51-54](), [examples/webgl_raycaster_bvh.html:133-148]()

---

## Spatial Partitioning, Bounding Volumes, and Helpers

To improve performance and enable fast spatial queries, Three.js includes several helpers and data structures:

### Bounding Volumes & Octree Partitioning

- **`Box3`** and **`Sphere`**: Axis-aligned bounding box (AABB) and bounding sphere classes are foundational for broad-phase culling and intersection preliminaries. Geometry often computes bounds via `computeBoundingBox()` and `computeBoundingSphere()`.
- **`Octree`**: Defined in `examples/jsm/math/Octree.js`, the `Octree` recursively partitions space into octants:
  - Supports up to 16 split levels.
  - Stores up to a configured number of triangles per leaf (typically 8).
  - `octree.build()` calculates scene bounding boxes and subdivides recursively [examples/jsm/math/Octree.js:104,280-287]().
  - The method `getRayTriangles(ray, triangles)` gathers triangles intersecting a given ray, allowing rapid pruning of intersection tests to relevant primitives [examples/jsm/math/Octree.js:291]().
- **`OBB` (Oriented Bounding Box)**: Provided by `examples/jsm/math/OBB.js`, the `OBB` allows bounding box queries aligned arbitrarily in world space:
  - Implements intersection tests with `Box3`, `Sphere`, and other `OBB`s.
  - Offers methods like `clampPoint()` for closest point queries to the box surface [examples/jsm/math/OBB.js:45-228]().
- **`ConvexHull`**: Located in `examples/jsm/math/ConvexHull.js`, `ConvexHull` builds minimal convex hulls for arbitrarily distributed points using Quickhull:
  - Exposes `setFromPoints(points)` and `setFromObject(object)` to generate hulls.
  - Supports ray intersection tests on the hull [examples/jsm/math/ConvexHull.js:26-243]().

### Surface Sampling (`MeshSurfaceSampler`)

`MeshSurfaceSampler` in `examples/jsm/math/MeshSurfaceSampler.js` provides weighted sampling over mesh surfaces:
- **Construction**: Initialized with a mesh and optionally a weight attribute.
- **Build phase**: Computes face areas and weights, then creates a cumulative distribution for weighted random sampling in $O(n)$ time [examples/jsm/math/MeshSurfaceSampler.js:94-154]().
- **Sampling**: Uses binary search and barycentric interpolation to sample a random point on the mesh surface efficiently in $O(\log n)$ time [examples/jsm/math/MeshSurfaceSampler.js:180-241]().

### Spatial Query Class Architecture

```mermaid
graph TD
    Octree["Octree"] --> Box3["Box3Bounds"]
    OBB["OBB"] --> Matrix3["RotationMatrix"]
    ConvexHull["ConvexHull"] --> VertexNode["HullVertices"]
    MeshSurfaceSampler["MeshSurfaceSampler"] --> BufferGeometry["MeshGeometry"]

    Octree --> QueryOctree["octree.getRayTriangles"]
    OBB --> QueryOBB["obb.intersectsBox3"]
    ConvexHull --> QueryHull["convexhull.intersectRay"]
    MeshSurfaceSampler --> SamplePoints["sampler.sample"]
```
Sources: [examples/jsm/math/Octree.js:104-292](), [examples/jsm/math/OBB.js:45-228](), [examples/jsm/math/ConvexHull.js:26-243](), [examples/jsm/math/MeshSurfaceSampler.js:46-241]()

---

## Interactive Helpers & Box Selection

### SelectionBox & SelectionHelper

- **`SelectionBox`**: Located in `examples/jsm/interactive/SelectionBox.js`, this class computes a view frustum from 2D screen start and end points to select multiple 3D objects in a scene [examples/jsm/interactive/SelectionBox.js:32-39]().
  - It constructs 6 clipping planes representing a selection frustum [examples/jsm/interactive/SelectionBox.js:136-231]().
  - Traverses the scene hierarchy to collect intersecting objects or instanced mesh indices [examples/jsm/interactive/SelectionBox.js:83-100,128]().
- **`SelectionHelper`**: Located in `examples/jsm/interactive/SelectionHelper.js`, it renders a DOM `div` element overlay to visualize the user's dragging selection box on screen [examples/jsm/interactive/SelectionHelper.js:3-10]().
- **`HTMLMesh`**: Located in `examples/jsm/interactive/HTMLMesh.js`, it renders a DOM element onto a canvas texture attached to a mesh plane, bridging DOM interactivity with 3D picking [examples/jsm/interactive/HTMLMesh.js:28-77]().

Sources: [examples/jsm/interactive/SelectionBox.js:32-132](), [examples/jsm/interactive/SelectionHelper.js:3-51](), [examples/jsm/interactive/HTMLMesh.js:28-77]()

---

# Summary

This page covers:
- **CPU-based picking** with `Raycaster`, including interaction patterns for voxel painting, line/points picking thresholds, and basic mouse picking workflows.
- **GPU-based picking**, leveraging integer render targets and custom shaders to encode object IDs for fast picking of many objects.
- **BVH spatial acceleration** using `three-mesh-bvh` for logarithmic-time raycasting against complex geometries.
- **Spatial partitioning helpers** like `Octree` for broad-phase culling, `OBB` and `ConvexHull` for orientation-aware bounding volumes, plus `MeshSurfaceSampler` for random surface sampling.
- **Interactive selection tools** such as `SelectionBox`, `SelectionHelper`, and `HTMLMesh`.

---

**References to source files used in this page:**
- [examples/webgl_interactive_cubes.html:49,115-166]()
- [examples/webgl_interactive_voxelpainter.html:131-182]()
- [examples/webgl_interactive_lines.html:134]()
- [examples/webgl_interactive_raycasting_points.html:44]()
- [examples/webgl_interactive_cubes_gpu.html:85-131,194-196]()
- [examples/webgl_raycaster_bvh.html:51-54,133-148]()
- [examples/jsm/math/Octree.js:104-292]()
- [examples/jsm/math/OBB.js:45-228]()
- [examples/jsm/math/ConvexHull.js:26-243]()
- [examples/jsm/math/MeshSurfaceSampler.js:46-241]()
- [examples/jsm/interactive/SelectionBox.js:32-132]()
- [examples/jsm/interactive/SelectionHelper.js:3-51]()
- [examples/jsm/interactive/HTMLMesh.js:28-77]()

---

# Page: Asset Pipeline

# Asset Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/loaders/GLTFLoader.js
- examples/jsm/loaders/TGALoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgl_loader_texture_tga.jpg
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/loaders/AnimationLoader.js
- src/loaders/AudioLoader.js
- src/loaders/BufferGeometryLoader.js
- src/loaders/Cache.js
- src/loaders/CompressedTextureLoader.js
- src/loaders/CubeTextureLoader.js
- src/loaders/DataTextureLoader.js
- src/loaders/FileLoader.js
- src/loaders/ImageBitmapLoader.js
- src/loaders/ImageLoader.js
- src/loaders/Loader.js
- src/loaders/LoaderUtils.js
- src/loaders/LoadingManager.js
- src/loaders/MaterialLoader.js
- src/loaders/TextureLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/renderers/WebGLRenderer.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js
- test/unit/src/loaders/LoaderUtils.tests.js
- test/unit/src/loaders/LoadingManager.tests.js

</details>



## Purpose and Scope

The Asset Pipeline system in Three.js manages the loading, parsing, and exporting of 3D assets—handling the conversion between external file formats and Three.js scene graph objects (`Object3D`, `BufferGeometry`, `Material`, `Texture`, etc.) and vice versa. This ecosystem encompasses low-level binary and image fetching, through to interpreting complex formats like glTF, and eventually producing fully functional scenes.

Key components include loaders specialized by asset type and format, an extensible plugin system primarily exposed through the glTF loaders and exporters, and support for scene serialization. This modular design enables flexible asset processing tailored to diverse application needs.

For detailed technical coverage of specific areas, see the child pages:
- [Loader Architecture](#5.1) — Base classes (`Loader`), `LoadingManager` coordination, HTTP/caching (`FileLoader`), image and texture loaders (`ImageLoader`, `TextureLoader`, `ImageBitmapLoader`, `CompressedTextureLoader`), and the layered loading architecture.
- [GLTF Import & Export](#5.2) — Industry standard `GLTFLoader` and `GLTFExporter`, the plugin system for extensions, parsing pipeline, material/texture/animation processing, `DRACOLoader`, `KTX2Loader`, and bidirectional scene conversion.
- [Additional Format Loaders](#5.3) — Support for `FBXLoader`, `OBJLoader`/`MTLLoader`, `EXRLoader`, `STLLoader`, `PLYLoader`, `ColladaLoader`, `3MFLoader`, `SVGLoader`, `LDrawLoader`, `VRMLLoader`, USD loaders, `MaterialXLoader`, `3DMLoader`, Gaussian splat loaders, and format-specific compression support.
- [Scene Serialization & Utilities](#5.4) — `ObjectLoader` for bidirectional scene serialization, exporters (`OBJExporter`, `PLYExporter`, `ColladaExporter`, `DRACOExporter`, `USDZExporter`, `KTX2Exporter`), texture utilities (`ImageUtils`), geometry modifiers, and procedural utilities.

Sources: [src/loaders/Loader.js:8-194]()



---

## Loader Class Hierarchy

All asset loaders extend the abstract base `Loader` class (`src/loaders/Loader.js`), which manages common loading mechanics such as request options, progress callbacks, and integration with the centralized `LoadingManager` [src/loaders/Loader.js:8-194](). This base class sets the stage for format-specific and asset-specific loaders.

### Loader Class Hierarchy Diagram

```mermaid
graph TB
    subgraph "Base Class"
        Loader["Loader<br/>src/loaders/Loader.js"]
    end
    
    subgraph "Scene-Level Loaders"
        GLTFLoader["GLTFLoader<br/>examples/jsm/loaders/GLTFLoader.js"]
    end
    
    subgraph "Primitive-Level Loaders"
        TextureLoader["TextureLoader<br/>src/loaders/TextureLoader.js"]
        ImageLoader["ImageLoader<br/>src/loaders/ImageLoader.js"]
        DataTextureLoader["DataTextureLoader<br/>src/loaders/DataTextureLoader.js"]
        CompressedTextureLoader["CompressedTextureLoader<br/>src/loaders/CompressedTextureLoader.js"]
    end
    
    subgraph "General Utility Loaders"
        FileLoader["FileLoader<br/>src/loaders/FileLoader.js"]
        ImageBitmapLoader["ImageBitmapLoader<br/>src/loaders/ImageBitmapLoader.js"]
    end
    
    Loader --> GLTFLoader
    Loader --> TextureLoader
    Loader --> ImageLoader
    Loader --> DataTextureLoader
    Loader --> CompressedTextureLoader
    Loader --> FileLoader
    Loader --> ImageBitmapLoader
```

Sources: [src/loaders/Loader.js:8-194](), [examples/jsm/loaders/GLTFLoader.js:128-253](), [src/loaders/FileLoader.js:33-272](), [src/loaders/ImageLoader.js:20-165](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/DataTextureLoader.js:17-182](), [src/loaders/ImageBitmapLoader.js:35-223]()


### Base Loader Properties and Responsibilities

The `Loader` base class [src/loaders/Loader.js:15-70]() defines the common interface and shared properties for all loaders:

| Property          | Type         | Description                                                        |
|-------------------|--------------|--------------------------------------------------------------------|
| `manager`         | `LoadingManager` | Manages concurrent loads and progress coordination.              |
| `path`            | `string`     | Base path for loading primary assets.                             |
| `resourcePath`    | `string`     | Base path for associated resources like textures or binaries.    |
| `crossOrigin`     | `string`     | CORS setting for loading assets from external domains.           |
| `requestHeader`   | `Object`     | Custom HTTP headers for requests.                                 |
| `withCredentials` | `boolean`    | Whether requests use credentials such as cookies or auth headers. |

Loaders implement `load()` methods for fetching assets and optionally `parse()` methods for converting the loaded data into Three.js objects. The base class also provides an asynchronous `loadAsync()` method that returns a Promise [src/loaders/Loader.js:91-101]().

For details, see [Loader Architecture](#5.1).

Sources: [src/loaders/Loader.js:15-101]()



---

## Loading Manager and Progress Tracking

The `LoadingManager` class (`src/loaders/LoadingManager.js`) acts as a central hub to orchestrate and monitor multiple simultaneous loading tasks [src/loaders/LoadingManager.js:1-283](). It provides essential support for progress reporting, error handling, URL resolution, request concurrency, cancellable fetch requests via AbortController, and resource caching coordination.

### LoadingManager and Loader Interaction Diagram

```mermaid
graph LR
    LoadingManager["LoadingManager<br/>src/loaders/LoadingManager.js"]
    
    subgraph "Loaders"
        GLTFLoader["GLTFLoader<br/>examples/jsm/loaders/GLTFLoader.js"]
        FileLoader["FileLoader<br/>src/loaders/FileLoader.js"]
        ImageLoader["ImageLoader<br/>src/loaders/ImageLoader.js"]
    end
    
    subgraph "Manager API"
        itemStart["itemStart<br/>src/loaders/LoadingManager.js"]
        itemEnd["itemEnd<br/>src/loaders/LoadingManager.js"]
        itemError["itemError<br/>src/loaders/LoadingManager.js"]
        resolveURL["resolveURL<br/>src/loaders/LoadingManager.js"]
        addHandler["addHandler<br/>src/loaders/LoadingManager.js"]
    end
    
    GLTFLoader -->|"calls"| itemStart
    FileLoader -->|"calls"| itemStart
    ImageLoader -->|"calls"| itemStart
    
    itemStart --> LoadingManager
    itemEnd --> LoadingManager
    itemError --> LoadingManager
    
    GLTFLoader -->|"uses"| resolveURL
    ImageLoader -->|"uses"| resolveURL
    FileLoader -->|"uses"| resolveURL
    
    LoadingManager -->|"dispatches to"| addHandler
```

Sources: [src/loaders/LoadingManager.js:1-283](), [src/loaders/ImageLoader.js:49-49](), [src/loaders/FileLoader.js:84-84](), [src/loaders/FileLoader.js:133-134](), [src/loaders/Loader.js:23-23]()

This manager enables:

- Tracking load start and end events per resource to support progress bars and concurrency metrics via `itemStart` and `itemEnd` [src/loaders/LoadingManager.js:86-132]().
- Error management with `itemError` reporting [src/loaders/LoadingManager.js:140-148]().
- URL processing and rewriting for resource requests (e.g., blob URLs or proxies) through `resolveURL` [src/loaders/LoadingManager.js:157-171]().
- Propagation of abort signals to loaders supporting fetch/AbortController to cancel requests safely [src/loaders/FileLoader.js:133-134]().
- Associating file extensions or URL patterns with specific loaders via `addHandler` mechanisms [src/loaders/LoadingManager.js:230-236]().

For details, see [Loader Architecture](#5.1).

Sources: [src/loaders/LoadingManager.js:1-283](), [src/loaders/FileLoader.js:133-134]()


---

## glTF 2.0 Import System

The `GLTFLoader` (`examples/jsm/loaders/GLTFLoader.js`) is the primary loader for the glTF 2.0 format, widely adopted as the industry standard for efficient delivery of 3D assets [examples/jsm/loaders/GLTFLoader.js:71-125](). It loads either JSON (.gltf) or binary (.glb) containers, supports multiple scenes, and manages external resources such as textures (.png, .jpg) and binary buffers.

### GLTFLoader Workflow Diagram

```mermaid
graph TB
    URL["Asset URL"]
    FileLoader["FileLoader<br/>src/loaders/FileLoader.js"]
    
    subgraph "GLTFLoader Internal"
        Parser["GLTFParser<br/>examples/jsm/loaders/GLTFLoader.js"]
        Extensions["Extensions Plugins"]
        GeometryLoad["loadGeometries<br/>examples/jsm/loaders/GLTFLoader.js"]
        MaterialLoad["loadMaterials<br/>examples/jsm/loaders/GLTFLoader.js"]
        TextureLoad["loadTextures<br/>examples/jsm/loaders/GLTFLoader.js"]
        AnimationLoad["loadAnimations<br/>examples/jsm/loaders/GLTFLoader.js"]
    end
    
    URL --> FileLoader
    FileLoader --> Parser
    Parser --> Extensions
    Extensions --> GeometryLoad
    GeometryLoad --> MaterialLoad
    MaterialLoad --> TextureLoad
    TextureLoad --> AnimationLoad
```

Sources: [examples/jsm/loaders/GLTFLoader.js:128-253](), [src/loaders/FileLoader.js:33-272]()

`GLTFLoader` uses an internal parsing pipeline with extensible plugin support to handle a wide array of official Khronos extensions such as:
- `KHR_draco_mesh_compression` for compressed geometry [examples/jsm/loaders/GLTFLoader.js:85-85](),
- `KHR_texture_basisu` and `KHR_texture_transform` for improved texture handling [examples/jsm/loaders/GLTFLoader.js:100-101](),
- material extensions for clearcoat, transmission, volume, and others [examples/jsm/loaders/GLTFLoader.js:86-97]().

The loader integrates decoders for DRACO (`DRACOLoader`), meshopt, and KTX2 textures for performance and size benefits. Its design supports complete scene reconstruction with lights, cameras, skins, morph targets, and animations from glTF assets.

For details, see [GLTF Import & Export](#5.2).

Sources: [examples/jsm/loaders/GLTFLoader.js:30-253](), [examples/jsm/loaders/GLTFLoader.js:117-123]()


---

## glTF Export System

The complementary `GLTFExporter` (`examples/jsm/exporters/GLTFExporter.js`) converts Three.js scenes or objects back into the glTF 2.0 format, either JSON (.gltf) or binary (.glb) [examples/jsm/exporters/GLTFExporter.js:66-100]().

### GLTFExporter Architecture Diagram

```mermaid
graph TB
    Scene["Scene<br/>src/scenes/Scene.js"]
    GLTFWriter["GLTFWriter<br/>examples/jsm/exporters/GLTFExporter.js"]
    
    subgraph "Plugins"
        LightExt["GLTFLightExtension<br/>examples/jsm/exporters/GLTFExporter.js"]
        MaterialExt["GLTFMaterialsExtension<br/>examples/jsm/exporters/GLTFExporter.js"]
        InstancingExt["GLTFMeshGpuInstancing<br/>examples/jsm/exporters/GLTFExporter.js"]
    end
    
    Scene --> GLTFWriter
    GLTFWriter --> LightExt
    GLTFWriter --> MaterialExt
    GLTFWriter --> InstancingExt
    InstancingExt --> Output["glTF or GLB Output Data"]
```

Sources: [examples/jsm/exporters/GLTFExporter.js:104-205]()

The exporter employs a plugin callback mechanism analogous to the loader [examples/jsm/exporters/GLTFExporter.js:119-225](). It supports many material and lighting extensions as well as GPU instancing [examples/jsm/exporters/GLTFExporter.js:76-92](). Integration with texture utilities (`WebGLTextureUtils` or `WebGPUTextureUtils`) ensures proper exporting of textures, including compressed formats [examples/jsm/exporters/GLTFExporter.js:111-117]().

For usage, the exporter parses scenes or arrays of scenes asynchronously, yielding ready-to-save buffer or JSON output [examples/jsm/exporters/GLTFExporter.js:263-266]().

For details, see [GLTF Import & Export](#5.2) and [Scene Serialization & Utilities](#5.4).

Sources: [examples/jsm/exporters/GLTFExporter.js:104-205]()


---

## Summary of Specialized Loaders and Exporters

Three.js includes a rich set of loaders and exporters targeting different asset types and formats:

| Loader / Exporter          | File Type / Asset                  | Result / Output Type              | Source Reference                           |
|---------------------------|----------------------------------|---------------------------------|--------------------------------------------|
| `FileLoader`              | Any file                         | Raw data (ArrayBuffer, JSON, text) | [src/loaders/FileLoader.js:33-272]()       |
| `ImageLoader`             | Images (.png, .jpg)              | `HTMLImageElement`              | [src/loaders/ImageLoader.js:20-165]()      |
| `TextureLoader`           | Images                          | `Texture`                      | [src/loaders/TextureLoader.js:21-71]()     |
| `DataTextureLoader`       | Binary texture formats (RGBE, EXR, TGA) | `DataTexture`                 | [src/loaders/DataTextureLoader.js:17-182]()|
| `CompressedTextureLoader` | Compressed texture formats (KTX2, DDS, etc.) | `CompressedTexture`        | [src/loaders/CompressedTextureLoader.js:17-28]() |
| `ImageBitmapLoader`       | Images                          | `ImageBitmap`                  | [src/loaders/ImageBitmapLoader.js:35-223]()|
| `MaterialLoader`          | Material JSON                   | `Material`                      | [src/loaders/MaterialLoader.js:39-207]()   |
| `GLTFLoader`              | glTF 2.0 (.gltf, .glb)          | Full scene / Object graph      | [examples/jsm/loaders/GLTFLoader.js:128-253]() |
| `GLTFExporter`            | glTF 2.0 export                 | `.gltf` JSON or `.glb` binary | [examples/jsm/exporters/GLTFExporter.js:104-205]() |

For details on other format-specific loaders and scene serialization utilities, see [Additional Format Loaders](#5.3) and [Scene Serialization & Utilities](#5.4).

Sources: [src/loaders/FileLoader.js:33-272](), [src/loaders/ImageLoader.js:20-165](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/DataTextureLoader.js:17-182](), [src/loaders/CompressedTextureLoader.js:17-28](), [src/loaders/ImageBitmapLoader.js:35-223](), [src/loaders/MaterialLoader.js:39-207](), [examples/jsm/loaders/GLTFLoader.js:128-253](), [examples/jsm/exporters/GLTFExporter.js:104-205]()

---

# Page: Loader Architecture

# Loader Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/js/Loader.js
- examples/jsm/loaders/3DMLoader.js
- examples/jsm/loaders/TGALoader.js
- examples/jsm/loaders/USDLoader.js
- examples/jsm/loaders/usd/USDAParser.js
- examples/jsm/loaders/usd/USDCParser.js
- examples/jsm/loaders/usd/USDComposer.js
- examples/models/3dm/Rhino_Logo.3dm
- examples/screenshots/webgl_loader_3dm.jpg
- examples/screenshots/webgl_loader_texture_tga.jpg
- examples/screenshots/webgl_multiple_views.jpg
- examples/screenshots/webxr_vr_teleport.jpg
- examples/webgl_loader_3dm.html
- examples/webxr_vr_teleport.html
- src/loaders/AnimationLoader.js
- src/loaders/AudioLoader.js
- src/loaders/BufferGeometryLoader.js
- src/loaders/Cache.js
- src/loaders/CompressedTextureLoader.js
- src/loaders/CubeTextureLoader.js
- src/loaders/DataTextureLoader.js
- src/loaders/FileLoader.js
- src/loaders/ImageBitmapLoader.js
- src/loaders/ImageLoader.js
- src/loaders/Loader.js
- src/loaders/LoaderUtils.js
- src/loaders/LoadingManager.js
- src/loaders/TextureLoader.js
- test/unit/addons/loaders/USDLoader.tests.js
- test/unit/src/loaders/LoaderUtils.tests.js
- test/unit/src/loaders/LoadingManager.tests.js

</details>



This page documents the foundational loader architecture in Three.js, explaining the abstract base `Loader` class, `LoadingManager` coordination, `FileLoader` HTTP/caching behavior, specialized loaders (`ImageLoader`, `ImageBitmapLoader`, `TextureLoader`, `CubeTextureLoader`, `DataTextureLoader`, `CompressedTextureLoader`), and the layered loading architecture.

---

## Architecture Overview

The loader architecture follows a modular, hierarchical design. The abstract base class `Loader` (`src/loaders/Loader.js`) defines common configuration properties (such as `crossOrigin`, `path`, and headers) and lifecycle methods (`load`, `loadAsync`, `parse`) [src/loaders/Loader.js:8-194](). Concrete loaders extend `Loader` to fetch and parse specific asset types, utilizing `LoadingManager` (`src/loaders/LoadingManager.js`) for global lifecycle and progress tracking [src/loaders/LoadingManager.js:1-285]().

### Loader System Entity Map

```mermaid
graph TB
    Loader["Loader"]
    LoadingManager["LoadingManager"]
    DefaultLoadingManager["DefaultLoadingManager"]
    Cache["Cache"]
    
    FileLoader["FileLoader"]
    ImageLoader["ImageLoader"]
    TextureLoader["TextureLoader"]
    CubeTextureLoader["CubeTextureLoader"]
    CompressedTextureLoader["CompressedTextureLoader"]
    ImageBitmapLoader["ImageBitmapLoader"]
    DataTextureLoader["DataTextureLoader"]
    
    Loader --> FileLoader
    Loader --> ImageLoader
    Loader --> TextureLoader
    Loader --> CubeTextureLoader
    Loader --> CompressedTextureLoader
    Loader --> ImageBitmapLoader
    Loader --> DataTextureLoader
    
    LoadingManager --> DefaultLoadingManager
    
    FileLoader -.->|"uses"| Cache
    ImageLoader -.->|"uses"| Cache
    ImageBitmapLoader -.->|"uses"| Cache
    
    FileLoader -.->|"itemStart / itemEnd"| LoadingManager
    ImageLoader -.->|"itemStart / itemEnd"| LoadingManager
    TextureLoader -.->|"uses ImageLoader"| ImageLoader
    CubeTextureLoader -.->|"uses ImageLoader"| ImageLoader
    CompressedTextureLoader -.->|"uses FileLoader"| FileLoader
    DataTextureLoader -.->|"uses FileLoader"| FileLoader
```

Sources: [src/loaders/Loader.js:8-194](), [src/loaders/LoadingManager.js:1-285](), [src/loaders/FileLoader.js:33-287](), [src/loaders/Cache.js:7-88](), [src/loaders/ImageLoader.js:20-165](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/CubeTextureLoader.js:32-100](), [src/loaders/CompressedTextureLoader.js:16-152](), [src/loaders/ImageBitmapLoader.js:35-223](), [src/loaders/DataTextureLoader.js:17-182]()

---

## Base Loader Class

The `Loader` class is the abstract foundation for all loading utilities in Three.js [src/loaders/Loader.js:8](). It manages shared configuration and lifecycle hooks.

### Core Properties

Initialized in the constructor [src/loaders/Loader.js:15-70]():

| Property | Type | Default | Description |
|---|---|---|---|
| `manager` | `LoadingManager` | `DefaultLoadingManager` | Coordinates loading state and progress [src/loaders/Loader.js:23](). |
| `crossOrigin` | `string` | `'anonymous'` | CORS setting for cross-origin requests [src/loaders/Loader.js:32](). |
| `withCredentials` | `boolean` | `false` | Whether XMLHttpRequest / fetch uses credentials [src/loaders/Loader.js:40](). |
| `path` | `string` | `''` | Base path prefix for asset requests [src/loaders/Loader.js:47](). |
| `resourcePath` | `string` | `''` | Base path for dependent resources (e.g., textures) [src/loaders/Loader.js:54](). |
| `requestHeader` | `Object` | `{}` | Custom HTTP request headers [src/loaders/Loader.js:62](). |

### Abstract Methods & Async Wrappers

- `load(url, onLoad, onProgress, onError)`: Abstract method implemented by concrete subclasses to perform asset retrieval [src/loaders/Loader.js:82]().
- `parse(data)`: Abstract method to convert raw binary or textual data into Three.js scene entities [src/loaders/Loader.js:110]().
- `loadAsync(url, onProgress)`: Returns a `Promise` wrapping `load()` for async/await workflows [src/loaders/Loader.js:91-101]().
- `DEFAULT_MATERIAL_NAME`: Static string property set to `'__DEFAULT'` used by loaders when creating materials for loaded 3D objects [src/loaders/Loader.js:220]().

Sources: [src/loaders/Loader.js:8-222]()

---

## LoadingManager Coordination

`LoadingManager` tracks pending and completed loading operations, orchestrating global events such as loading bars and batch completion [src/loaders/LoadingManager.js:1-285]().

### Lifecycle Tracking Methods

- `itemStart(url)`: Increments `itemsTotal`, fires `onStart` on the first item, and marks loading as active [src/loaders/LoadingManager.js:86-102]().
- `itemEnd(url)`: Increments `itemsLoaded`, invokes `onProgress`, and triggers `onLoad` when `itemsLoaded === itemsTotal` [src/loaders/LoadingManager.js:110-132]().
- `itemError(url)`: Triggers `onError` callbacks upon request failure [src/loaders/LoadingManager.js:140-148]().

### URL Resolution and Handlers

- `resolveURL(url)`: Normalizes Unicode URIs using NFC form and applies custom URL transforms if registered [src/loaders/LoadingManager.js:157-172]().
- `setURLModifier(transform)`: Registers a callback to dynamically rewrite resource URLs (e.g., mapping asset paths to Blob URLs from ZIP archives or data URIs) [src/loaders/LoadingManager.js:208-214]().
- `addHandler(regex, loader)`: Associates specific loaders with file patterns (e.g., custom texture loaders via regex matching) [src/loaders/LoadingManager.js:230-236]().

Sources: [src/loaders/LoadingManager.js:1-285]()

---

## FileLoader HTTP & Caching

`FileLoader` provides low-level HTTP fetching using the Fetch API [src/loaders/FileLoader.js:19-141](). It underpins texture, model, and data loaders.

### Caching and Request Deduplication

- **Cache Integration**: When `THREE.Cache.enabled = true`, fetched resources are cached in `Cache` under `file:${url}` keys [src/loaders/Cache.js:7-44](), [src/loaders/FileLoader.js:86]().
- **Request Deduplication**: If multiple identical requests are issued concurrently while a fetch is pending, callbacks are pushed to a `loading[url]` queue so that only a single network request is executed [src/loaders/FileLoader.js:104-127]().
- **Progress Streaming**: When `ReadableStream` is available, `FileLoader` reads response bodies in chunks, calculating download progress and dispatching `ProgressEvent` instances to `onProgress` listeners [src/loaders/FileLoader.js:155-214]().
- **Response Decoding**: Depending on `responseType` (`'arraybuffer'`, `'blob'`, `'document'`, `'json'`, or text/charset-decoded strings), the fetch response is transformed accordingly [src/loaders/FileLoader.js:227-268]().

### Detailed Data Flow in FileLoader

1. **URL Construction**: The base path (`this.path`) is prepended to `url`, then resolved through `this.manager.resolveURL()` to allow global URL modifiers.
2. **Cache Check**: Attempts to retrieve the cached resource with `Cache.get('file:' + url)`. If found, callback is called asynchronously and loading manager's item counters updated.
3. **Duplicate Requests**: If the URL is already in the `loading` dictionary, the callback functions are appended to the existing array to share the ongoing fetch.
4. **Fetch Request**: Creates a `Request` object with headers, credentials, and abort signals from both `FileLoader` and `LoadingManager` combined using `AbortSignal.any` if supported.
5. **Response Handling**:
   - On HTTP 200 or 0 (local/data URLs), checks support for streaming response (`ReadableStream`).
   - If supported, reads and buffers chunks, emitting progress event callbacks.
   - Otherwise returns response directly.
6. **Decoding**: Returns promised response variant depending on `responseType`: arraybuffer, blob, parsed document (via DOMParser), JSON, or text with optional charset decoding.
7. **Callbacks**: All registered callbacks for the URL are invoked with loaded data or error.

Sources: [src/loaders/FileLoader.js:33-287](), [src/loaders/Cache.js:7-88]()

---

## Specialized Loaders Layering

Three.js provides a variety of specialized loaders built on top of `FileLoader`, `ImageLoader`, and `Loader`.

### ImageLoader & ImageBitmapLoader

- **ImageLoader** loads images via an HTML `<img>` element, supports caching under the key `image:${url}` and manages event callbacks on load or error. When cached images are already loaded, callbacks fire asynchronously immediately [src/loaders/ImageLoader.js:20-165]().
- **ImageBitmapLoader** loads images as `ImageBitmap` objects via `fetch` and `createImageBitmap()`. Cache keys are `image-bitmap:${url}`, and promises are cached so concurrent requests are shared. It sets options like `premultiplyAlpha` and `imageOrientation` prior to loading, ignoring some texture flags like `flipY` [src/loaders/ImageBitmapLoader.js:35-223]().

### TextureLoader & CubeTextureLoader

- **TextureLoader** creates a `Texture`, uses `ImageLoader` to load the underlying image, then attaches it to the texture and marks it as `needsUpdate` [src/loaders/TextureLoader.js:21-71]().
- **CubeTextureLoader** loads 6 images simultaneously (positive/negative x/y/z cube faces). It updates the `CubeTexture` only when all images are loaded and sets properties such as the color space. It reuses `ImageLoader` for each face [src/loaders/CubeTextureLoader.js:32-100]().

### DataTextureLoader & CompressedTextureLoader

- **DataTextureLoader** is an abstract base class for binary texture loaders (like RGBE, EXR, TGA). It uses `FileLoader` with `responseType = 'arraybuffer'` to obtain raw buffer data. Subclasses override `parse()` to interpret the buffers and return texture parameters and data in a standard form. `_applyTexData()` applies parsed data to the `DataTexture` instance [src/loaders/DataTextureLoader.js:17-182]().
- **CompressedTextureLoader** similarly abstracts GPU compressed texture formats. It also uses `FileLoader` with `responseType = 'arraybuffer'` and derived loaders override `parse()` to process mipmaps and format data [src/loaders/CompressedTextureLoader.js:16-152]().

Sources: [src/loaders/ImageLoader.js:20-165](), [src/loaders/ImageBitmapLoader.js:35-223](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/CubeTextureLoader.js:32-100](), [src/loaders/DataTextureLoader.js:17-182](), [src/loaders/CompressedTextureLoader.js:16-152]()

---

## Layered Loading Architecture & Data Flow

The following diagram illustrates the code entity architecture mapping from loader invocations to low-level fetch, cache, and loading manager coordination.

### Code Entity Architecture Mapping

```mermaid
graph TB
    Loader["Loader class in src/loaders/Loader.js"]
    LoadingMgr["LoadingManager class in src/loaders/LoadingManager.js"]
    FileLoad["FileLoader class in src/loaders/FileLoader.js"]
    ImageLoad["ImageLoader class in src/loaders/ImageLoader.js"]
    ImageBitmapLoad["ImageBitmapLoader class in src/loaders/ImageBitmapLoader.js"]
    TextureLoad["TextureLoader class in src/loaders/TextureLoader.js"]
    CubeTextureLoad["CubeTextureLoader class in src/loaders/CubeTextureLoader.js"]
    CompressedTextureLoad["CompressedTextureLoader class in src/loaders/CompressedTextureLoader.js"]
    DataTextureLoad["DataTextureLoader class in src/loaders/DataTextureLoader.js"]
    Cache["Cache utility in src/loaders/Cache.js"]

    Loader -->|extends| FileLoad
    Loader -->|extends| ImageLoad
    Loader -->|extends| ImageBitmapLoad
    Loader -->|extends| TextureLoad
    Loader -->|extends| CubeTextureLoad
    Loader -->|extends| CompressedTextureLoad
    Loader -->|extends| DataTextureLoad
    
    TextureLoad -->|instantiates| ImageLoad
    CubeTextureLoad -->|instantiates| ImageLoad
    CompressedTextureLoad -->|instantiates| FileLoad
    DataTextureLoad -->|instantiates| FileLoad
    
    FileLoad -.->|Cache.get / Cache.add| Cache
    ImageLoad -.->|Cache.get / Cache.add| Cache
    ImageBitmapLoad -.->|Cache.get / Cache.add| Cache
    
    FileLoad -.->|itemStart / itemEnd| LoadingMgr
    ImageLoad -.->|itemStart / itemEnd| LoadingMgr
    ImageBitmapLoad -.->|itemStart / itemEnd| LoadingMgr
```

Sources: [src/loaders/Loader.js:8-194](), [src/loaders/LoadingManager.js:1-285](), [src/loaders/FileLoader.js:33-287](), [src/loaders/Cache.js:7-88](), [src/loaders/ImageLoader.js:20-165](), [src/loaders/TextureLoader.js:21-71](), [src/loaders/CubeTextureLoader.js:32-100](), [src/loaders/CompressedTextureLoader.js:16-152](), [src/loaders/ImageBitmapLoader.js:35-223](), [src/loaders/DataTextureLoader.js:17-182]()

---

# Page: GLTF Import & Export

# GLTF Import & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/exporters/GLTFExporter.js
- examples/jsm/libs/zstddec.module.js
- examples/jsm/loaders/GLTFLoader.js
- examples/jsm/loaders/KTX2Loader.js
- examples/jsm/loaders/MD2Loader.js
- examples/jsm/loaders/UltraHDRLoader.js
- examples/misc_exporter_gltf.html
- examples/models/gltf/IridescenceLamp.glb
- examples/models/gltf/ShaderBall.glb
- examples/screenshots/misc_exporter_gltf.jpg
- examples/screenshots/webgl_loader_gltf.jpg
- examples/screenshots/webgl_loader_gltf_instancing.jpg
- examples/screenshots/webgl_loader_gltf_iridescence.jpg
- examples/screenshots/webgl_loader_gltf_transmission.jpg
- examples/screenshots/webgl_loader_gltf_variants.jpg
- examples/screenshots/webgl_materials_envmaps_exr.jpg
- examples/screenshots/webgl_materials_physical_clearcoat.jpg
- examples/screenshots/webgl_materials_physical_transmission.jpg
- examples/screenshots/webgl_postprocessing_3dlut.jpg
- examples/screenshots/webgpu_loader_texture_ktx2.jpg
- examples/textures/ktx2/2d_r11g11b10_linear.ktx2
- examples/textures/ktx2/2d_rgb9e5_linear.ktx2
- examples/textures/ktx2/2d_rgba16unorm_linear.ktx2
- examples/textures/ktx2/2d_uastc_hdr4x4.ktx2
- examples/webgl_loader_gltf.html
- examples/webgl_loader_gltf_instancing.html
- examples/webgl_loader_gltf_iridescence.html
- examples/webgl_loader_gltf_transmission.html
- examples/webgl_loader_gltf_variants.html
- examples/webgl_loader_texture_ktx2.html
- examples/webgl_materials_physical_clearcoat.html
- examples/webgl_materials_physical_transmission.html
- examples/webgpu_loader_gltf.html
- examples/webgpu_loader_texture_ktx2.html
- src/core/RenderTarget.js
- src/core/UniformsGroup.js
- src/extras/TextureUtils.js
- src/loaders/MaterialLoader.js
- src/materials/Material.js
- src/materials/ShaderMaterial.js
- src/nodes/geometry/RangeNode.js
- src/nodes/pmrem/PMREMNode.js
- src/renderers/WebGLRenderer.js
- src/renderers/shaders/ShaderLib.js
- src/renderers/webgl-fallback/utils/WebGLUtils.js
- src/renderers/webgl/WebGLCapabilities.js
- src/renderers/webgl/WebGLMaterials.js
- src/renderers/webgl/WebGLProgram.js
- src/renderers/webgl/WebGLPrograms.js
- src/renderers/webgl/WebGLState.js
- src/renderers/webgl/WebGLTextures.js
- src/renderers/webgl/WebGLUniformsGroups.js
- src/renderers/webgl/WebGLUtils.js
- src/renderers/webxr/WebXRManager.js
- src/textures/Texture.js
- src/utils.js
- test/unit/src/constants.tests.js

</details>



This page details `GLTFLoader` and `GLTFExporter`, the primary classes for reading and writing glTF 2.0 assets in Three.js. Both are add-ons located under `examples/jsm/` and operate outside the core library build.

---

## Overview

glTF (GL Transmission Format) is a JSON-based specification optimized for real-time delivery of 3D content. Assets are structured in two primary forms:

- **`.gltf`** — JSON text file referencing external `.bin` buffers and image files.  
- **`.glb`** — Self-contained binary container combining a JSON header chunk and a binary data chunk.

Three.js provides bidirectional translation support through dedicated loader and exporter implementations:

| Class           | File Path                                 | Architectural Role                                                                                     |
|-----------------|-------------------------------------------|--------------------------------------------------------------------------------------------------------|
| `GLTFLoader`    | `[examples/jsm/loaders/GLTFLoader.js:129-254]()`    | Parses `.gltf`/`.glb` containers into Three.js scene graphs, meshes, materials, textures, skins, animations, and cameras. |
| `GLTFExporter`  | `[examples/jsm/exporters/GLTFExporter.js:104-205]()` | Serializes Three.js scenes into `.gltf` or `.glb` byte streams, mapping materials, animations, and extensions.    |

Sources: `[examples/jsm/loaders/GLTFLoader.js:71-128]()`, `[examples/jsm/exporters/GLTFExporter.js:66-103]()`

---

## GLTFLoader & Parsing Pipeline

### Basic Usage

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const loader = new GLTFLoader();
const gltf = await loader.loadAsync( 'model.glb' );
scene.add( gltf.scene );
```

Sources: `[examples/webgl_loader_gltf.html:139-140]()`

### Load Result Object

The `load()` and `loadAsync()` asynchronous methods return a `gltf` descriptor object containing:

| Property    | Type                  | Description                                  |
|-------------|-----------------------|----------------------------------------------|
| `scene`     | `Group`               | Root scene instance designated by `json.scene`. |
| `scenes`    | `Group[]`             | Array of all scene groups parsed from the asset. |
| `animations`| `AnimationClip[]`     | Animation clips ready for `AnimationMixer`. |
| `cameras`   | `Camera[]`            | Camera objects defined in the asset.         |
| `asset`     | `Object`              | Metadata dictionary from the glTF header.     |
| `parser`    | `GLTFParser`          | Internal parsing context instance.           |
| `userData`  | `Object`              | Custom metadata mapped from `extras` fields. |

Sources: `[examples/jsm/loaders/GLTFLoader.js:129-254]()`

### Parsing Workflow

1. **File Retrieval**: `GLTFLoader` invokes `FileLoader` to fetch binary data arrays or text content `[examples/jsm/loaders/GLTFLoader.js:12-12]()`.
2. **Container Detection**: Determines file type via magic byte matching (`0x46546C67` for binary `.glb`).
3. **Parser Initialization**: Instantiates `GLTFParser` with the loaded JSON and buffer views.
4. **Extension Registration**: Registers built-in extension plugins for PBR features, compression, and instancing.
5. **Entity Construction**: Resolves buffers, accessors, meshes, materials, textures, skins, and animations sequentially.

**Diagram: GLTFLoader Import Pipeline (Natural Language to Code Entities)**

```mermaid
flowchart TD
    UserCallsGLTFLoaderLoad["UserCallsGLTFLoader.load()"] --> FileLoaderFetch["FileLoader.load()"]
    FileLoaderFetch --> GLTFLoaderParse["GLTFLoader.parse()"]
    GLTFLoaderParse --> MagicCheck{"Check Magic Bytes"}
    MagicCheck -->|Binary GLB| BinaryExtension["GLTFBinaryExtension: Split JSON and BIN"]
    MagicCheck -->|JSON GLTF| JSONParse["JSON.parse()"]
    BinaryExtension --> JSONParse
    JSONParse --> ParserCreate["new GLTFParser()"]
    ParserCreate --> PluginSetup["Parser.registerPlugins()"]
    PluginSetup --> ParserParse["Parser.parse()"]
    ParserParse --> LoadScene["Parser.loadScene()"]
    LoadScene --> LoadNode["Parser.loadNode()"]
    LoadNode --> LoadMesh["Parser.loadMesh()"]
    LoadMesh --> LoadMaterial["Parser.loadMaterial()"]
    LoadMaterial --> LoadTexture["Parser.loadTexture()"]
    LoadTexture --> OnLoadComplete["Resolve gltf Descriptor Object"]
```

Sources: `[examples/jsm/loaders/GLTFLoader.js:129-254]()`

---

## GLTFExporter & Export Pipeline

`GLTFExporter` serializes Three.js scene graphs into glTF 2.0 JSON or binary `.glb` buffers, supporting geometry, node hierarchies, animations, lights, and standard extensions.

### Basic Usage

```js
import { GLTFExporter } from 'three/addons/exporters/GLTFExporter.js';

const exporter = new GLTFExporter();
const options = { binary: true, onlyVisible: true };

exporter.parse( scene, ( result ) => {
    if ( result instanceof ArrayBuffer ) {
        // Binary .glb output
    } else {
        // JSON .gltf output
    }
}, ( error ) => {
    console.error( error );
}, options );
```

Sources: `[examples/misc_exporter_gltf.html:38-71]()`

### Export Execution Flow

- Entry points include `parse()` and `parseAsync()`.
- Instantiates a private `GLTFWriter` and injects registered extension plugins (`[examples/jsm/exporters/GLTFExporter.js:104-205]()`).
- Traverses the scene graph recursively, converting `Object3D` transforms, geometries, materials, and active animation tracks.
- Assembles typed array views into buffer blobs and writes output descriptors.

**Diagram: GLTFExporter Export Pipeline (Natural Language to Code Entities)**

```mermaid
flowchart TD
    UserCallsParse["UserCallsGLTFExporter.parse()"] --> WriterCreate["new GLTFWriter()"]
    WriterCreate --> PluginSetup["Writer.registerPlugins()"]
    PluginSetup --> SetTextureUtils["Writer.setTextureUtils()"]
    SetTextureUtils --> WriteAsync["Writer.writeAsync()"]
    WriteAsync --> ProcessInput["Iterate Scene Graph Nodes"]
    ProcessInput --> ProcessNode["Process Node Transform"]
    ProcessNode --> ProcessMesh["Process Mesh & Attributes"]
    ProcessMesh --> ProcessMaterial["Process Material & Extensions"]
    ProcessMaterial --> ProcessTexture["Process Texture Maps"]
    ProcessTexture --> ProcessBufferView["Process BufferView & Accessor"]
    ProcessBufferView --> Assemble["Assemble JSON Header & Binary Blob"]
    Assemble --> OnDone["Execute onDone(result)"]
```

Sources: `[examples/jsm/exporters/GLTFExporter.js:104-205]()`

---

## Material, Texture, and Extension Processing

### Material and Texture Mapping
- Translates glTF PBR parameters into `MeshStandardMaterial` and `MeshPhysicalMaterial` instances.
- Automatically handles texture color spaces, mapping color textures to `SRGBColorSpace` and data maps (such as normal and roughness maps) to linear space `[examples/jsm/loaders/GLTFLoader.js:29-65]()`.
- Utilizes `ImageBitmapLoader` by default when available to accelerate asynchronous GPU upload.

### Extension Plugin System
Both `GLTFLoader` and `GLTFExporter` use a registration callback pattern to support modular glTF extensions:

| Extension Name               | Loader / Exporter Integration Class | Primary Functionality |
|------------------------------|-------------------------------------|-----------------------|
| `KHR_lights_punctual`        | `GLTFLightsExtension` / `GLTFLightExtension` | Punctual light sources (Directional, Point, Spot) `[examples/jsm/loaders/GLTFLoader.js:239-241]()`, `[examples/jsm/exporters/GLTFExporter.js:121-125]()` |
| `KHR_materials_clearcoat`    | `GLTFMaterialsClearcoatExtension`   | Multi-layer clearcoat surface property `[examples/jsm/loaders/GLTFLoader.js:147-151]()`, `[examples/jsm/exporters/GLTFExporter.js:159-163]()` |
| `KHR_materials_transmission` | `GLTFMaterialsTransmissionExtension`| Optical glass-like transmission and refraction `[examples/jsm/loaders/GLTFLoader.js:191-193]()`, `[examples/jsm/exporters/GLTFExporter.js:133-137]()` |
| `EXT_mesh_gpu_instancing`    | `GLTFMeshGpuInstancing`             | Hardware-accelerated instanced meshes `[examples/jsm/loaders/GLTFLoader.js:257-259]()`, `[examples/jsm/exporters/GLTFExporter.js:199-203]()` |

Sources: `[examples/jsm/loaders/GLTFLoader.js:147-261]`, `[examples/jsm/exporters/GLTFExporter.js:119-205]()`

---

## DRACOLoader & KTX2Loader Integration

### DRACOLoader
- Decodes compressed mesh geometries encoded with Google Draco via Web Workers and WASM/JS decoders.
- Attached to `GLTFLoader` via `loader.setDRACOLoader( dracoLoader )` `[examples/jsm/loaders/GLTFLoader.js:140-142]()`.

### KTX2Loader
- Transcodes KTX 2.0 container files holding Basis Universal GPU compressed textures.
- Uses a `WorkerPool` and a Basis Universal WASM transcoder to target hardware-supported compressed formats (ASTC, BC7, ETC2, etc.) `[examples/jsm/loaders/KTX2Loader.js:142-228]()`.
- Requires calling `loader.detectSupport( renderer )` prior to loading assets `[examples/jsm/loaders/KTX2Loader.js:223-228]()`.
- Registered to `GLTFLoader` via `loader.setKTX2Loader( ktx2Loader )` `[examples/jsm/loaders/KTX2Loader.js:116-228]()`.

---

Sources:
- `[examples/jsm/loaders/GLTFLoader.js:71-261]()`
- `[examples/jsm/exporters/GLTFExporter.js:66-205]()`
- `[examples/jsm/loaders/KTX2Loader.js:142-228]()`

---

# Page: Additional Format Loaders

# Additional Format Loaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/js/Loader.js
- examples/jsm/loaders/3DMLoader.js
- examples/jsm/loaders/3MFLoader.js
- examples/jsm/loaders/AMFLoader.js
- examples/jsm/loaders/ColladaLoader.js
- examples/jsm/loaders/DRACOLoader.js
- examples/jsm/loaders/EXRLoader.js
- examples/jsm/loaders/FBXLoader.js
- examples/jsm/loaders/HDRLoader.js
- examples/jsm/loaders/KMZLoader.js
- examples/jsm/loaders/LDrawLoader.js
- examples/jsm/loaders/MaterialXLoader.js
- examples/jsm/loaders/NRRDLoader.js
- examples/jsm/loaders/OBJLoader.js
- examples/jsm/loaders/PCDLoader.js
- examples/jsm/loaders/PDBLoader.js
- examples/jsm/loaders/PLYLoader.js
- examples/jsm/loaders/STLLoader.js
- examples/jsm/loaders/SVGLoader.js
- examples/jsm/loaders/USDLoader.js
- examples/jsm/loaders/USDZLoader.js
- examples/jsm/loaders/VOXLoader.js
- examples/jsm/loaders/VRMLLoader.js
- examples/jsm/loaders/VTKLoader.js
- examples/jsm/loaders/XYZLoader.js
- examples/jsm/loaders/materialx/MaterialXArchive.js
- examples/jsm/loaders/materialx/MaterialXDocument.js
- examples/jsm/loaders/materialx/MaterialXHextile.js
- examples/jsm/loaders/materialx/MaterialXInterfaceValidation.js
- examples/jsm/loaders/materialx/MaterialXLog.js
- examples/jsm/loaders/materialx/MaterialXNodeInterfaceRegistry.js
- examples/jsm/loaders/materialx/MaterialXSurfaceMappings.js
- examples/jsm/loaders/materialx/MaterialXUtils.js
- examples/jsm/loaders/materialx/compile/MaterialXCompileRegistry.js
- examples/jsm/loaders/usd/USDAParser.js
- examples/jsm/loaders/usd/USDCParser.js
- examples/jsm/loaders/usd/USDComposer.js
- examples/jsm/tsl/utils/Raymarching.js
- examples/jsm/utils/LDrawUtils.js
- examples/jsm/utils/SceneOptimizer.js
- examples/materialx/displacement.mtlx
- examples/materialx/standard_surface_image_exr_test.mtlx
- examples/materialx/standard_surface_image_hdr_emission_test.mtlx
- examples/materialx/standard_surface_image_tiff_test.mtlx
- examples/models/3dm/Rhino_Logo.3dm
- examples/models/fbx/Head_69.fbx
- examples/models/fbx/RotationTest.fbx
- examples/models/fbx/ball_anims_asc_2018.fbx
- examples/models/fbx/exampleWindow.fbx
- examples/models/fbx/monkey.fbm/UVTexture.png
- examples/models/fbx/monkey.fbx
- examples/models/fbx/monkey_embedded_texture.fbx
- examples/models/fbx/morph-translation.fbx
- examples/models/fbx/vCube.fbx
- examples/models/gltf/AnisotropyBarnLamp.glb
- examples/models/ifc/rac_advanced_sample_project.ifc
- examples/models/ldraw/officialLibrary/models/6156-1-WindowBrick.mpd_Packed.mpd
- examples/models/svg/blueprint.svg
- examples/models/svg/emoji.svg
- examples/models/svg/styled-paths.svg
- examples/models/svg/tests/ellipseTransform.svg
- examples/models/svg/tests/letter.svg
- examples/models/svg/tests/wideStroke.svg
- examples/models/usdz/saeukkang.usdz
- examples/models/vox/monu10.vox
- examples/models/vox/teapot.vox
- examples/models/vrml/camera.wrl
- examples/models/vrml/linesTransparent.wrl
- examples/models/vrml/multilineString.wrl
- examples/screenshots/webgl_effects_ascii.jpg
- examples/screenshots/webgl_geometry_colors_lookuptable.jpg
- examples/screenshots/webgl_geometry_extrude_shapes.jpg
- examples/screenshots/webgl_helpers.jpg
- examples/screenshots/webgl_interactive_lines.jpg
- examples/screenshots/webgl_loader_3dm.jpg
- examples/screenshots/webgl_loader_collada_kinematics.jpg
- examples/screenshots/webgl_loader_collada_skinning.jpg
- examples/screenshots/webgl_loader_gcode.jpg
- examples/screenshots/webgl_loader_gltf_anisotropy.jpg
- examples/screenshots/webgl_loader_ifc.jpg
- examples/screenshots/webgl_loader_imagebitmap.jpg
- examples/screenshots/webgl_loader_kmz.jpg
- examples/screenshots/webgl_loader_ldraw.jpg
- examples/screenshots/webgl_loader_pcd.jpg
- examples/screenshots/webgl_loader_stl.jpg
- examples/screenshots/webgl_loader_usdz.jpg
- examples/screenshots/webgl_loader_vox.jpg
- examples/screenshots/webgl_loader_vrml.jpg
- examples/screenshots/webgl_materials_physical_transmission_alpha.jpg
- examples/screenshots/webgl_materials_wireframe.jpg
- examples/screenshots/webgl_multiple_views.jpg
- examples/screenshots/webgl_multisampled_renderbuffers.jpg
- examples/screenshots/webgl_video_kinect.jpg
- examples/screenshots/webgl_volume_cloud.jpg
- examples/screenshots/webgl_volume_instancing.jpg
- examples/screenshots/webgl_volume_perlin.jpg
- examples/screenshots/webgpu_loader_materialx.jpg
- examples/screenshots/webgpu_textures_anisotropy.jpg
- examples/screenshots/webxr_vr_teleport.jpg
- examples/screenshots/webxr_xr_dragging_custom_depth.jpg
- examples/webgl_geometry_colors_lookuptable.html
- examples/webgl_geometry_extrude_shapes.html
- examples/webgl_loader_3dm.html
- examples/webgl_loader_collada.html
- examples/webgl_loader_collada_kinematics.html
- examples/webgl_loader_collada_skinning.html
- examples/webgl_loader_fbx.html
- examples/webgl_loader_gltf_anisotropy.html
- examples/webgl_loader_ifc.html
- examples/webgl_loader_imagebitmap.html
- examples/webgl_loader_kmz.html
- examples/webgl_loader_ldraw.html
- examples/webgl_loader_svg.html
- examples/webgl_loader_texture_pvrtc.html
- examples/webgl_loader_usdz.html
- examples/webgl_loader_vox.html
- examples/webgl_loader_vrml.html
- examples/webgl_lod.html
- examples/webgl_materials_envmaps_exr.html
- examples/webgl_materials_envmaps_hdr.html
- examples/webgl_materials_matcap.html
- examples/webgl_materials_physical_transmission_alpha.html
- examples/webgl_materials_wireframe.html
- examples/webgl_video_kinect.html
- examples/webgl_volume_cloud.html
- examples/webgl_volume_instancing.html
- examples/webgl_volume_perlin.html
- examples/webgpu_loader_materialx.html
- examples/webgpu_materials_matcap.html
- examples/webgpu_textures_anisotropy.html
- examples/webgpu_volume_cloud.html
- examples/webgpu_volume_perlin.html
- examples/webxr_vr_teleport.html
- test/unit/addons/loaders/HDRLoader.tests.js
- test/unit/addons/loaders/MaterialXLoader.tests.js
- test/unit/addons/loaders/USDLoader.tests.js

</details>



This page documents the loaders for 3D file formats beyond glTF, including mesh formats (FBX, OBJ, STL, PLY), vector graphics (SVG), high-dynamic-range imaging (EXR), industrial design (3DM), manufacturing formats (3MF), procedural materials (MaterialX), and point-based or gaussian splat representations. These loaders handle diverse parsing strategies from ASCII text to binary/WASM-decompressed data, supporting materials, animations, and format-specific features.

For glTF loading and export capabilities, see GLTF Import & Export. For base loader patterns and loading manager, see Loader Architecture. For JSON-based scene serialization, see Scene Serialization & Utilities.

## Loader Architecture Overview

All additional format loaders extend the `Loader` base class and follow a consistent pattern with `load()` and `parse()` methods. They use `FileLoader` for data retrieval and support both callback-based and promise-based APIs.

### Common Loader Pattern

```mermaid
graph TB
    subgraph "Base_Pattern"
        Loader["Loader"]
        FileLoader["FileLoader"]
        LoadingManager["LoadingManager"]
    end
    
    subgraph "Format_Loaders"
        FBXLoader["FBXLoader"]
        OBJLoader["OBJLoader"]
        STLLoader["STLLoader"]
        PLYLoader["PLYLoader"]
        Rhino3dmLoader["Rhino3dmLoader"]
        ThreeMFLoader["ThreeMFLoader"]
        SVGLoader["SVGLoader"]
        LDrawLoader["LDrawLoader"]
        VRMLLoader["VRMLLoader"]
        USDLoader["USDLoader"]
        EXRLoader["EXRLoader"]
        MaterialXLoader["MaterialXLoader"]
    end
    
    subgraph "Output_Types"
        Group["Group"]
        BufferGeometry["BufferGeometry"]
        Object3D["Object3D"]
        DataTexture["DataTexture"]
        Scene["Scene"]
    end
    
    Loader --> FBXLoader
    Loader --> OBJLoader
    Loader --> STLLoader
    Loader --> PLYLoader
    Loader --> Rhino3dmLoader
    Loader --> ThreeMFLoader
    Loader --> SVGLoader
    Loader --> LDrawLoader
    Loader --> VRMLLoader
    Loader --> USDLoader
    Loader --> EXRLoader
    Loader --> MaterialXLoader
    
    FileLoader --> FBXLoader
    FileLoader --> OBJLoader
    FileLoader --> STLLoader
    FileLoader --> PLYLoader
    FileLoader --> Rhino3dmLoader
    FileLoader --> ThreeMFLoader
    FileLoader --> EXRLoader
    FileLoader --> SVGLoader
    FileLoader --> VRMLLoader
    
    LoadingManager --> FileLoader
    
    FBXLoader --> Group
    OBJLoader --> Group
    STLLoader --> BufferGeometry
    PLYLoader --> BufferGeometry
    Rhino3dmLoader --> Object3D
    ThreeMFLoader --> Group
    SVGLoader --> Group
    LDrawLoader --> Group
    VRMLLoader --> Scene
    USDLoader --> Group
    EXRLoader --> DataTexture
    MaterialXLoader --> Group
```

**Diagram: Loader Class Hierarchy and Output Types**

Sources: [examples/jsm/loaders/FBXLoader.js:78-89](), [examples/jsm/loaders/3DMLoader.js:57-66](), [examples/jsm/loaders/EXRLoader.js:97-106](), [examples/jsm/loaders/SVGLoader.js:66-75](), [examples/jsm/loaders/VRMLLoader.js:54-65]()

### Response Types and Parsing Strategies

| Format | Response Type | Data Format | Compression Support | Loader File |
|---|---|---|---|---|
| FBX | `arraybuffer` | Binary/ASCII | zlib (via fflate) | [examples/jsm/loaders/FBXLoader.js]() |
| 3MF | `arraybuffer` | ZIP archive (XML) | Built-in ZIP (via fflate) | [examples/jsm/loaders/3MFLoader.js]() |
| EXR | `arraybuffer` | Binary | ZIP, RLE, PIZ, B44, DWA (via fflate) | [examples/jsm/loaders/EXRLoader.js]() |
| SVG | `text` | XML/ASCII | None | [examples/jsm/loaders/SVGLoader.js]() |
| 3DM | `arraybuffer` | Binary/WASM | openNURBS/WASM based decoding | [examples/jsm/loaders/3DMLoader.js]() |
| LDraw | `text` | ASCII | None | [examples/jsm/loaders/LDrawLoader.js]() |
| VRML | `text` | ASCII | None (chevrotain parser) | [examples/jsm/loaders/VRMLLoader.js]() |
| USD | `arraybuffer` | Binary/ASCII | USDB/USDA parsing | [examples/jsm/loaders/USDLoader.js]() |

Sources: [examples/jsm/loaders/FBXLoader.js:118](), [examples/jsm/loaders/3DMLoader.js:152](), [examples/jsm/loaders/EXRLoader.js:84-88](), [examples/jsm/loaders/SVGLoader.js:108-112](), [examples/jsm/loaders/VRMLLoader.js:82-86]()

---

## FBX Loader

The `FBXLoader` supports Autodesk FBX files version 7.0 and above. It parses complex scenes including hierarchical nodes, meshes, materials, and skeletal animations.

### FBX Parsing Pipeline

The loader detects the format (binary vs ASCII) and uses internal parser classes to generate a tree structure (`fbxTree`) before building the Three.js scene graph.

```mermaid
graph TB
    FBXBuffer["FBXArrayBuffer"]
    
    FormatDetect{"DetectFormat"}
    
    BinaryParser["BinaryParser"]
    TextParser["TextParser"]
    
    FBXTree["fbxTree"]
    
    FBXTreeParser["FBXTreeParser"]
    
    subgraph "ParsingSteps"
        ParseConnections["parseConnections"]
        ParseImages["parseImages"]
        ParseTextures["parseTextures"]
        ParseMaterials["parseMaterials"]
        ParseDeformers["parseDeformers"]
        GeometryParser["GeometryParser"]
        ParseScene["parseScene"]
    end
    
    SceneGraph["sceneGraph"]
    
    FBXBuffer --> FormatDetect
    FormatDetect -->|Binary| BinaryParser
    FormatDetect -->|ASCII| TextParser
    
    BinaryParser --> FBXTree
    TextParser --> FBXTree
    
    FBXTree --> FBXTreeParser
    
    FBXTreeParser --> ParseConnections
    ParseConnections --> ParseImages
    ParseImages --> ParseTextures
    ParseTextures --> ParseMaterials
    ParseMaterials --> ParseDeformers
    ParseDeformers --> GeometryParser
    GeometryParser --> ParseScene
    ParseScene --> SceneGraph
```

Key functions:
- `load()`: loads via `FileLoader` as `arraybuffer` and invokes `parse()` [examples/jsm/loaders/FBXLoader.js:110-146]().
- `parse()`: inspects format and executes `BinaryParser` or `TextParser` [examples/jsm/loaders/FBXLoader.js:155-187]().
- `FBXTreeParser`: constructs the final hierarchy [examples/jsm/loaders/FBXLoader.js:192-216]().

Sources: [examples/jsm/loaders/FBXLoader.js:78-216]()

---

## OBJLoader and MTLLoader

`OBJLoader` parses Wavefront `.obj` files, defining 3D geometry. It works alongside `MTLLoader` to assign materials from `.mtl` descriptors.

- `OBJLoader`: Processes vertices, normals, UV attributes, and group structures [examples/jsm/loaders/OBJLoader.js]().
- `MTLLoader`: Parses text-based material definitions including texture paths [examples/jsm/loaders/MTLLoader.js]().

Sources: [examples/jsm/loaders/OBJLoader.js](), [examples/jsm/loaders/MTLLoader.js]()

---

## STLLoader

The `STLLoader` ingests `.stl` geometry used in rapid prototyping.

- Handles both binary and ASCII encodings via `parse()` [examples/jsm/loaders/STLLoader.js]().
- Returns a `BufferGeometry` populated with position and normal attributes [examples/jsm/loaders/STLLoader.js]().

Sources: [examples/jsm/loaders/STLLoader.js]()

---

## PLYLoader

The `PLYLoader` reads Polygon File Format (`.ply`) files containing vertex arrays and properties.

- Parses the ASCII header to build property maps [examples/jsm/loaders/PLYLoader.js:146-264]().
- Supports `setPropertyNameMapping()` and `setCustomPropertyNameMapping()` for custom attributes [examples/jsm/loaders/PLYLoader.js:112-136]().

Sources: [examples/jsm/loaders/PLYLoader.js:35-144]()

---

## ColladaLoader

`ColladaLoader` handles `.dae` XML files.

- Extracts scenes, nodes, geometries, materials, and animation channels [examples/jsm/loaders/ColladaLoader.js]().
- Yields a structured `Group` hierarchy [examples/jsm/loaders/ColladaLoader.js]().

Sources: [examples/jsm/loaders/ColladaLoader.js]()

---

## 3MF Loader

`ThreeMFLoader` parses `.3mf` manufacturing packages [examples/jsm/loaders/3MFLoader.js]().

- Unzips container contents using `fflate` [examples/jsm/loaders/3MFLoader.js]()
- Extracts mesh data, materials, and color specifications [examples/jsm/loaders/3MFLoader.js]().

Sources: [examples/jsm/loaders/3MFLoader.js:62-276]()

---

## SVG Loader

`SVGLoader` translates SVG vectors into Three.js paths and shapes [examples/jsm/loaders/SVGLoader.js:66-93]().

- Parses element nodes like `<path>`, `<rect>`, and `<circle>` into `ShapePath` instances [examples/jsm/loaders/SVGLoader.js:149-239]().
- Exposes `SVGLoader.createFillMaterial()` and `SVGLoader.pointsToStroke()` for mesh generation [examples/webgl_loader_svg.html:185-217]().

Sources: [examples/jsm/loaders/SVGLoader.js:66-296](), [examples/webgl_loader_svg.html:169-235]()

---

## LDraw Loader

`LDrawLoader` reads LEGO structure files [examples/jsm/loaders/LDrawLoader.js]().

- Implements ray-based quantization and `smoothNormals()` to compute smooth vertex normals while respecting hard edge constraints [examples/jsm/loaders/LDrawLoader.js:78-177]().
- Supports `ConditionalLineSegments` for specialized edge representation [examples/jsm/loaders/LDrawLoader.js:46-55]().

Sources: [examples/jsm/loaders/LDrawLoader.js:1-250]()

---

## VRML Loader

`VRMLLoader` interprets `.wrl` scenes using a `chevrotain`-based grammar parser [examples/jsm/loaders/VRMLLoader.js:40-156]().

- Evaluates token streams to resolve DEF/USE node references and construct a `Scene` [examples/jsm/loaders/VRMLLoader.js:120-156]().

Sources: [examples/jsm/loaders/VRMLLoader.js:54-237]()

---

## USDZ Loader and USD Loaders

`USDLoader` and legacy `USDZLoader` process Universal Scene Description formats [examples/jsm/loaders/USDLoader.js](), [examples/jsm/loaders/USDZLoader.js:5-14]().

- `USDComposer` builds hierarchies, maps time samples to `AnimationClip` tracks, and handles `xformOpOrder` matrix evaluations [examples/jsm/loaders/usd/USDComposer.js:80-177]().

Sources: [examples/jsm/loaders/USDLoader.js](), [examples/jsm/loaders/usd/USDComposer.js:80-177]()

---

## MaterialX Loader

`MaterialXLoader` ingests `.mtlx` documents and `.mtlx.zip` archives [examples/jsm/loaders/MaterialXLoader.js:33-52]().

- Handles archive extraction via `readMtlxArchive()` and delegates node translation to `MaterialXDocument` [examples/jsm/loaders/MaterialXLoader.js:186-193]().
- Produces node-based materials compatible with `WebGPURenderer` [examples/jsm/loaders/MaterialXLoader.js:21-28]().

Sources: [examples/jsm/loaders/MaterialXLoader.js:1-70]()

---

## MMDLoader

`MMDLoader` loads MikuMikuDance models and motions.

- Parses `.pmd`/`.pmx` models and `.vmd` motion sequences.
- Integrates with physics via `MMDPhysics` and synchronizes audio/camera via `MMDAnimationHelper`.

Sources: [examples/jsm/loaders/MMDLoader.js]()

---

## Rhino 3DM Loader

`Rhino3dmLoader` reads `.3dm` files via openNURBS WASM bindings [examples/jsm/loaders/3DMLoader.js:37-56]().

### Architecture and Worker-Based Decoding

```mermaid
graph TB
    Input["3DMBuffer"]
    
    subgraph "MainThread"
        Rhino3dmLoader["Rhino3dmLoader"]
        WorkerPool["WorkerPool"]
        CreateGeometry["_createGeometry"]
    end
    
    subgraph "WorkerThread"
        RhinoWASM["rhino3dm.wasm"]
        DecodeTask["decodeTask"]
    end
    
    Input --> Rhino3dmLoader
    Rhino3dmLoader --> WorkerPool
    WorkerPool --> DecodeTask
    DecodeTask --> RhinoWASM
    RhinoWASM --> CreateGeometry
    CreateGeometry --> Output["Object3D"]
```

- `setLibraryPath()` configures the WASM runtime location [examples/jsm/loaders/3DMLoader.js:98-104]().
- `decodeObjects()` distributes parsing payloads across a pool of Web Workers [examples/jsm/loaders/3DMLoader.js:198-252]().

Sources: [examples/jsm/loaders/3DMLoader.js:57-252]()

---

## EXR Loader

`EXRLoader` handles High Dynamic Range OpenEXR texture inputs [examples/jsm/loaders/EXRLoader.js:83-96]().

- Inherits from `DataTextureLoader` [examples/jsm/loaders/EXRLoader.js:97]().
- Decodes ZIP, RLE, PIZ, B44, and DWA compression blocks using `fflate` [examples/jsm/loaders/EXRLoader.js:86]().

Sources: [examples/jsm/loaders/EXRLoader.js:97-132]()

---

## Gaussian Splat and Point Cloud Loaders

Specialized loaders for unorganized points and volumetric representations:

- `SPLAT`, `KSPLAT`, and `SPZ` loaders parse Gaussian Splatting data.
- `PCDLoader` parses Point Cloud Data formats [examples/jsm/loaders/PCDLoader.js]().
- `XYZLoader` reads coordinate matrices from raw text.

Sources: [examples/jsm/loaders/PCDLoader.js]()

---

## Format Summary Table

| Loader | Primary Output | Features | Source File |
|---|---|---|---|
| `FBXLoader` | `Group` | Animations, Skinned Meshes | [examples/jsm/loaders/FBXLoader.js]() |
| `OBJLoader` | `Group` | Wavefront geometry | [examples/jsm/loaders/OBJLoader.js]() |
| `STLLoader` | `BufferGeometry` | 3D Printing standard | [examples/jsm/loaders/STLLoader.js]() |
| `PLYLoader` | `BufferGeometry` | Stanford PLY | [examples/jsm/loaders/PLYLoader.js]() |
| `ColladaLoader` | `Group` | DAE scenes & clips | [examples/jsm/loaders/ColladaLoader.js]() |
| `ThreeMFLoader` | `Group` | ZIP extraction & PBR | [examples/jsm/loaders/3MFLoader.js]() |
| `EXRLoader` | `DataTexture` | HDR imaging | [examples/jsm/loaders/EXRLoader.js]() |
| `SVGLoader` | `Group` | Vector paths to shapes | [examples/jsm/loaders/SVGLoader.js]() |
| `LDrawLoader` | `Group` | LEGO models | [examples/jsm/loaders/LDrawLoader.js]() |
| `VRMLLoader` | `Scene` | Grammar parser | [examples/jsm/loaders/VRMLLoader.js]() |
| `USDLoader` | `Group` | USD parsing | [examples/jsm/loaders/USDLoader.js]() |
| `MaterialXLoader` | `Material` | Procedural node graphs | [examples/jsm/loaders/MaterialXLoader.js]() |
| `Rhino3dmLoader` | `Object3D` | WASM worker decoding | [examples/jsm/loaders/3DMLoader.js]() |

Sources: [examples/jsm/loaders/FBXLoader.js](), [examples/jsm/loaders/3DMLoader.js](), [examples/jsm/loaders/EXRLoader.js](), [examples/jsm/loaders/SVGLoader.js](), [examples/jsm/loaders/LDrawLoader.js](), [examples/jsm/loaders/VRMLLoader.js](), [examples/jsm/loaders/USDLoader.js](), [examples/jsm/loaders/OBJLoader.js](), [examples/jsm/loaders/STLLoader.js](), [examples/jsm/loaders/PLYLoader.js](), [examples/jsm/loaders/ColladaLoader.js](), [examples/jsm/loaders/MaterialXLoader.js]()

---

# Page: Scene Serialization & Utilities

# Scene Serialization & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- editor/js/Menubar.Help.js
- examples/files/arkit.png
- examples/jsm/exporters/DRACOExporter.js
- examples/jsm/exporters/OBJExporter.js
- examples/jsm/exporters/PLYExporter.js
- examples/jsm/exporters/STLExporter.js
- examples/jsm/exporters/USDZExporter.js
- examples/jsm/libs/fflate.module.js
- examples/jsm/modifiers/EdgeSplitModifier.js
- examples/jsm/modifiers/SimplifyModifier.js
- examples/jsm/modifiers/TessellateModifier.js
- examples/jsm/objects/Lensflare.js
- examples/jsm/utils/CameraUtils.js
- examples/jsm/utils/GeometryCompressionUtils.js
- examples/jsm/utils/GeometryUtils.js
- examples/jsm/utils/SceneUtils.js
- examples/jsm/utils/ShadowMapViewer.js
- examples/jsm/utils/SkeletonUtils.js
- examples/jsm/utils/UVsDebug.js
- examples/misc_exporter_draco.html
- examples/misc_exporter_obj.html
- examples/misc_exporter_ply.html
- examples/misc_exporter_stl.html
- examples/misc_exporter_usdz.html
- examples/models/gltf/CarbonFrameBike.glb
- examples/models/gltf/coffeemat.glb
- examples/models/gltf/facecap.glb
- examples/screenshots/misc_exporter_ply.jpg
- examples/screenshots/misc_exporter_usdz.jpg
- examples/screenshots/webgl_framebuffer_texture.jpg
- examples/screenshots/webgl_interactive_cubes_gpu.jpg
- examples/screenshots/webgl_loader_gltf_compressed.jpg
- examples/screenshots/webgl_loader_texture_lottie.jpg
- examples/screenshots/webgl_materials_cubemap.jpg
- examples/screenshots/webgl_materials_cubemap_refraction.jpg
- examples/screenshots/webgl_modifier_curve.jpg
- examples/screenshots/webgl_modifier_curve_instanced.jpg
- examples/screenshots/webgl_modifier_edgesplit.jpg
- examples/screenshots/webgl_modifier_simplifier.jpg
- examples/screenshots/webgl_morphtargets_face.jpg
- examples/screenshots/webgl_morphtargets_webcam.jpg
- examples/screenshots/webgl_shadowmap.jpg
- examples/screenshots/webgl_sprites.jpg
- examples/screenshots/webgpu_animation_retargeting.jpg
- examples/screenshots/webgpu_morphtargets_face.jpg
- examples/textures/lottie/24017-lottie-logo-animation.json
- examples/webgl_framebuffer_texture.html
- examples/webgl_geometry_colors.html
- examples/webgl_loader_gltf_compressed.html
- examples/webgl_loader_texture_lottie.html
- examples/webgl_modifier_edgesplit.html
- examples/webgl_modifier_simplifier.html
- examples/webgl_modifier_tessellation.html
- examples/webgl_morphtargets_face.html
- examples/webgl_morphtargets_webcam.html
- examples/webgl_portal.html
- examples/webgpu_animation_retargeting.html
- examples/webgpu_loader_gltf_compressed.html
- examples/webgpu_morphtargets_face.html
- examples/webgpu_textures_2d-array_compressed.html
- src/core/BufferAttribute.js
- src/core/BufferGeometry.js
- src/core/GLBufferAttribute.js
- src/core/InstancedBufferAttribute.js
- src/core/InstancedBufferGeometry.js
- src/core/InstancedInterleavedBuffer.js
- src/core/InterleavedBuffer.js
- src/core/InterleavedBufferAttribute.js
- src/core/Object3D.js
- src/loaders/ObjectLoader.js
- src/renderers/webgl/WebGLAttributes.js
- src/textures/FramebufferTexture.js
- test/unit/src/core/BufferAttribute.tests.js
- test/unit/src/core/BufferGeometry.tests.js
- test/unit/src/core/InterleavedBuffer.tests.js
- test/unit/src/core/Object3D.tests.js
- test/unit/src/loaders/BufferGeometryLoader.tests.js
- test/unit/src/loaders/ObjectLoader.tests.js
- test/unit/utils/qunit-utils.js

</details>



This page documents the scene serialization and utility systems in Three.js, focusing on bidirectional serialization through `ObjectLoader`, various exporters for interoperability, texture utility classes, geometry modifiers, and procedural utilities.

The core component for JSON scene serialization and deserialization is `ObjectLoader`, which can recreate complex scene graphs including geometries, materials, textures, cameras, lights, and animations from JSON [src/loaders/ObjectLoader.js:85-197](). The page also covers exporters such as `OBJExporter`, `PLYExporter`, `ColladaExporter`, `DRACOExporter`, `USDZExporter`, and `KTX2Exporter`. Additionally, texture utilities and geometry modifier classes facilitate advanced runtime processing and compression.

---

## ObjectLoader Architecture & Flow

`ObjectLoader` is the primary class for loading a Three.js scene serialized in JSON in the native Three.js object/scene format [src/loaders/ObjectLoader.js:69-197](). It can load scenes asynchronously or via callbacks and reconstructs the entire scene graph hierarchy, as well as auxiliary resources like geometries, materials, textures, and animations.

### Key Features

- **Async and callback loading**:
  - `load(url, onLoad, onProgress, onError)`: Loads from a URL and invokes callbacks on success or failure [src/loaders/ObjectLoader.js:106-150]().
  - `loadAsync(url, onProgress)`: Returns a Promise resolving with the reconstructed scene [src/loaders/ObjectLoader.js:160-196]().
- **Parsing subcomponents**:
  - `parse()` and `parseAsync()` rebuild the scene graph recursively.
  - Handles shapes, animations, geometries, materials, images, textures.
- **Delegation to sub-loaders and helpers**:
  - Uses `BufferGeometryLoader` to parse geometries [src/loaders/ObjectLoader.js:58-58]().
  - Uses `MaterialLoader` for materials [src/loaders/ObjectLoader.js:56-56]().
  - Uses `ImageLoader` for images [src/loaders/ObjectLoader.js:53-53]().
- **Supports many object types** including standard `Object3D` subclasses like `Mesh`, `Points`, `Line`, `Group`, `Scene`, `LOD`, `SkinnedMesh` [src/loaders/ObjectLoader.js:22-48]().

### Serialization and Parsing Data Flow

The general flow in bidirectional serialization includes:

1. **Serialization** via `Object3D.toJSON()` and subcomponents aggregates the root object, its descendants, and unique geometries, materials, and textures into a metadata dictionary to avoid duplication.
2. **Deserialization** with `ObjectLoader` parses the JSON metadata for geometries, materials, images, and textures, rebuilds resource maps, and recursively recreates the object hierarchy.

Diagram: ObjectLoader & Serialization Code Entity Bridge
```mermaid
graph TD
  subgraph Serialization_CodeSpace
    OBJ_TOJSON["Object3D.toJSON()"] -->|generates| OBJ_JSON["Serialized Object3D JSON"]
    MAT_TOJSON["Material.toJSON()"] -->|generates| MAT_JSON["Serialized Material JSON"]
    TEX_TOJSON["Texture.toJSON()"] -->|generates| TEX_JSON["Serialized Texture JSON"]
  end

  subgraph Meta_Resources
    META["meta object (shared resource map)"] --> META_GEOM["meta.geometries"]
    META --> META_MAT["meta.materials"]
    META --> META_TEX["meta.textures"]
    META --> META_IMG["meta.images"]
  end

  OBJ_JSON -->|references| META_GEOM
  OBJ_JSON -->|references| META_MAT
  OBJ_JSON -->|references| META_TEX
  MAT_JSON -->|references| META_TEX
  TEX_JSON -->|references| META_IMG

  META --> FINAL_JSON["Final JSON Output with hierarchy and resource metadata"]
```
Sources: [src/loaders/ObjectLoader.js:85-197](), [src/core/Object3D.js:64-128](), [src/loaders/BufferGeometryLoader.js:27-228]()

### Parsing with ObjectLoader: Detailed Pipeline

```mermaid
graph LR
  JSON["Input JSON file or object"] --> OL["ObjectLoader.parse()"]

  OL --> ParseGeom["parseGeometries(json.geometries)"]
  OL --> ParseMat["parseMaterials(json.materials)"]
  OL --> ParseImg["parseImages(json.images)"]
  OL --> ParseTex["parseTextures(json.textures)"]

  ParseGeom --> GEOM["BufferGeometry instances"]
  ParseMat --> MAT["Material instances"]
  ParseImg --> IMG["Image instances"]
  ParseTex --> TEX["Texture instances"]

  OL --> ParseObj["parseObject(json.object, GEOM, MAT, TEX, animations)"]

  ParseObj --> OBJ_TREE["Reconstructed Object3D hierarchy / Scene"]
```
Sources: [src/loaders/ObjectLoader.js:85-197](), [src/loaders/BufferGeometryLoader.js:27-228]()

---

## Exporters: Format Support & Architecture

Three.js supports exporting scenes and geometries to multiple standard 3D asset formats for interoperability or web distribution. These exporters are located in `examples/jsm/exporters/`.

### USDZExporter

- Generates Apple USDZ archives suitable for AR Quick Look.
- Core class: `USDZExporter` [examples/jsm/exporters/USDZExporter.js:138-279]().
- Uses helper class `USDNode` to build the hierarchical USD ASCII scenegraph [examples/jsm/exporters/USDZExporter.js:13-126]().
- Supports embedding textures and animations.
- Integrates with external texture utilities like `WebGLTextureUtils` for compressed texture handling during export [examples/jsm/exporters/USDZExporter.js:138-167]().

Diagram: USDZExporter Parsing & Building Pipeline
```mermaid
graph TD
  Scene["Input Scene Object3D"] --> USDZParse["USDZExporter.parseAsync()"]
  USDZParse --> BuildAnimation["buildAnimationTracks()"]
  USDZParse --> BuildNodes["buildHierarchy()"]
  BuildNodes --> USDNodes["USDNode Hierarchy"]
  USDZParse --> BuildMaterials["buildMaterials()"]
  BuildMaterials --> MaterialsNode["Material USDNode"]
  USDZParse --> CreateUSDAModel["Build model.usda text"]
  CreateUSDAModel --> ZipArchive["fflate.zipSync()"]
  ZipArchive --> USDZFile["Final USDZ ArrayBuffer"]
```
Sources: [examples/jsm/exporters/USDZExporter.js:13-279]()

### Other Exporters Overview

| Exporter | Output Format | Description | File path |
|---------|--------------|--------------|-----------|
| `OBJExporter` | `.obj` Wavefront OBJ | Exports geometry as OBJ format, mainly for mesh data | `examples/jsm/exporters/OBJExporter.js` |
| `PLYExporter` | `.ply` Polygon File Format | Supports ASCII and binary PLY formats [examples/jsm/exporters/PLYExporter.js:12-68]() | `examples/jsm/exporters/PLYExporter.js` |
| `ColladaExporter` | `.dae` COLLADA XML | XML based 3D asset exchange format for scenes and meshes | `examples/jsm/exporters/ColladaExporter.js` |
| `DRACOExporter` | Draco compression | Exports compressed geometry using Draco | `examples/jsm/exporters/DRACOExporter.js` |
| `KTX2Exporter` | `.ktx2` texture format | Exports KTX2 compressed textures | `examples/jsm/exporters/KTX2Exporter.js` |

Sources: [examples/jsm/exporters/PLYExporter.js:1-68]()

---

## Texture Utilities, Geometry Modifiers & Procedural Utilities

### Texture Utilities

- The base `Texture` class encapsulates image data and texture parameters (mapping, wrapping, filtering, color space) [src/textures/Texture.js:32-221]().
- Textures use a `TextureSource` object holding the raw image data for potential sharing across multiple textures [src/loaders/ObjectLoader.js:51-51]().
- Texture properties such as `mapping`, `wrapS`, `wrapT`, `magFilter`, `minFilter`, `format`, `type`, `anisotropy`, and `colorSpace` influence texture sampling and are crucial for serialization and export workflows.

```mermaid
graph TD
  Texture["Texture"] --> TextureSource["TextureSource image data"]
  Texture --> Mapping["mapping"]
  Texture --> Wrapping["wrapS, wrapT"]
  Texture --> Filtering["magFilter, minFilter"]
  Texture --> ColorSpace["colorSpace"]
  Texture --> Anisotropy["anisotropy"]
```
Sources: [src/textures/Texture.js:32-221]()

---

### Geometry Modifiers

Located in `examples/jsm/modifiers/`, these classes enable procedural runtime processing and optimization of meshes:

- **SimplifyModifier**: Simplifies meshes based on the `meshoptimizer` library by reducing vertex count while preserving visual quality [examples/jsm/modifiers/SimplifyModifier.js:8-33]().
- **EdgeSplitModifier**: Splits vertices at edges exceeding a cutoff angle to create sharp edges in geometry normals for flat shading effects.
- **TessellateModifier**: Subdivides triangles where edge lengths exceed a limit, increasing mesh density for smoother surfaces or displacement support.

These modifiers operate by manipulating `BufferGeometry` attributes (positions, indices, normals) and creating new geometry buffers [examples/jsm/modifiers/SimplifyModifier.js:107-133]().

Sources: [examples/jsm/modifiers/SimplifyModifier.js:8-137]()

---

### Procedural & Utility Functions

- **BufferGeometryUtils**: Provides utility functions for merging, cloning, and manipulating buffer geometries [examples/jsm/modifiers/SimplifyModifier.js:6-6](), including tangents generation, buffer concatenation, and transformation application.
- **GeometryCompressionUtils**: Helps prepare geometry vertex attributes for compression and quantization, optimizing GPU memory usage.
- **SkeletonUtils**: A utility set for cloning skeletons, retargeting animations via `retarget()` and `retargetClip()`, and managing bone hierarchies across skinned meshes [examples/jsm/utils/SkeletonUtils.js:39-226]().

Sources: [examples/jsm/modifiers/SimplifyModifier.js:6-6](), [examples/jsm/utils/SkeletonUtils.js:39-226]()

---

# References and Sources

- Main serialization and `ObjectLoader`: [src/loaders/ObjectLoader.js:85-197]()
- Core `Object3D` class: [src/core/Object3D.js:64-128]()
- Texture base class: [src/textures/Texture.js:32-221]()
- `USDZExporter` and `USDNode`: [examples/jsm/exporters/USDZExporter.js:13-279]()
- `PLYExporter`: [examples/jsm/exporters/PLYExporter.js:1-68]()
- `SimplifyModifier`: [examples/jsm/modifiers/SimplifyModifier.js:8-137]()
- `SkeletonUtils`: [examples/jsm/utils/SkeletonUtils.js:39-226]()

---

# Page: Add-ons & Extensions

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

# Page: Camera Controls

# Camera Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/animation/AnimationClipCreator.js
- examples/jsm/animation/CCDIKSolver.js
- examples/jsm/controls/ArcballControls.js
- examples/jsm/controls/DragControls.js
- examples/jsm/controls/FirstPersonControls.js
- examples/jsm/controls/FlyControls.js
- examples/jsm/controls/MapControls.js
- examples/jsm/controls/OrbitControls.js
- examples/jsm/controls/PointerLockControls.js
- examples/jsm/controls/TrackballControls.js
- examples/jsm/controls/TransformControls.js
- examples/jsm/libs/potpack.module.js
- examples/misc_boxselection.html
- examples/misc_controls_arcball.html
- examples/misc_controls_drag.html
- examples/misc_controls_map.html
- examples/misc_controls_orbit.html
- examples/misc_controls_pointerlock.html
- examples/misc_controls_trackball.html
- examples/misc_controls_transform.html
- examples/models/gltf/ShadowmappableMesh.glb
- examples/models/gltf/kira.glb
- examples/screenshots/misc_boxselection.jpg
- examples/screenshots/misc_controls_arcball.jpg
- examples/screenshots/misc_controls_map.jpg
- examples/screenshots/misc_controls_orbit.jpg
- examples/screenshots/misc_controls_pointerlock.jpg
- examples/screenshots/misc_controls_trackball.jpg
- examples/screenshots/misc_controls_transform.jpg
- examples/screenshots/webaudio_timing.jpg
- examples/screenshots/webgl_animation_skinning_ik.jpg
- examples/screenshots/webgl_shadowmap_progressive.jpg
- examples/webgl_animation_skinning_ik.html
- examples/webgl_clipping_stencil.html
- examples/webgl_geometry_spline_editor.html
- examples/webgl_loader_3ds.html
- examples/webgl_modifier_curve.html
- examples/webgl_modifier_curve_instanced.html
- examples/webgl_shadowmap_progressive.html
- examples/webgl_shadowmesh.html
- src/extras/Controls.js

</details>



The Three.js camera control system provides interactive components located in `examples/jsm/controls/` that translate user input (mouse, touch, keyboard) into camera transformations or object manipulations. These controls extend the base `Controls` class and provide a variety of navigation and manipulation paradigms tailored for different use cases ranging from orbital camera movement to first-person navigation and object transformation.

## Architecture Overview

Camera controls follow a standardized lifecycle:

1. **Initialization**: Instantiated with a `Camera` (or `Object3D`) and a target `domElement` for event binding. This ties user input events to the controls logic.
2. **Connection**: The `connect(domElement)` method registers event listeners for pointer, wheel, keyboard, and touch events.
3. **State Management**: Internal state enums manage the current control interaction mode (e.g., rotate, pan, dolly), processing raw input into spatial deltas and transformations.
4. **Update Loop**: Some controls use damping or inertia, requiring the `update()` method to be called in the animation loop to smoothly progress transformations over time.

### Control Input to Camera Transformation Flow

```mermaid
graph TD
    PointerEvent["PointerEvents & WheelEvents"] --> OnPointerMove["OrbitControls._onPointerMove()"]
    OnPointerMove --> StateEnum["OrbitControls._STATE"]
    StateEnum --> SphericalCalc["Spherical & Vector Math Calculations"]
    SphericalCalc --> UpdateMethod["OrbitControls.update()"]
    UpdateMethod --> CameraTransform["PerspectiveCamera position & quaternion"]
    CameraTransform --> MatrixUpdate["Object3D.updateMatrixWorld()"]
```

**Explanation:** User input received via browser pointer and wheel events is processed in internal pointer move handlers that update control state. The control state determines which transformation calculations to perform, commonly using spherical coordinate math and vector operations to compute new camera positions and orientations. The update method applies these transformations, updating the camera's position and quaternion before the scene renders.

Sources: [examples/jsm/controls/OrbitControls.js:45-100](), [examples/jsm/controls/TrackballControls.js:208-270]()

---

## Orbital and Trackball Controls

### OrbitControls

`OrbitControls` allow the camera to orbit smoothly around a configurable `target` `Vector3`, maintaining a consistent "up" direction (`object.up`, +Y by default). The camera's position is represented in spherical coordinates relative to this target, enabling rotations constrained by minimum/maximum polar and azimuth angles.

**Key Features:**

- **Rotation**: Controlled by mouse/touch input for orbiting.
- **Dolly (zoom)**: Supports smooth zooming with mouse wheel or pinch gestures.
- **Panning**: Moves the target point in the 3D space.
- **Damping**: Enables inertial smoothing; requires calling `update()` in the animation loop.
- **Constraints**: Allows setting limits on distance, angles, and zoom.

**Important Properties:**

| Property            | Description                                    |
|---------------------|------------------------------------------------|
| `target`            | `Vector3` focal point for orbiting.              |
| `minDistance`        | Minimum camera distance (perspective only).    |
| `maxDistance`        | Maximum camera distance (perspective only).    |
| `minPolarAngle`      | Minimum vertical orbit angle (radians).        |
| `maxPolarAngle`      | Maximum vertical orbit angle (radians).        |
| `enableDamping`      | Enables inertia for smoother motion.           |
| `dampingFactor`      | Damping inertia coefficient (0.05 default).    |

**Core Methods:**

- `constructor(object, domElement)`: Creates controls for a given 3D object (camera) attached to a DOM element for event listening.
- `update()`: Applies damping and recalculates camera position; must be called in the render loop if `enableDamping` is true.

```mermaid
classDiagram
class OrbitControls {
  +Vector3 target
  +bool enableDamping
  +float dampingFactor
  +constructor(Object3D object, HTMLElement domElement)
  +update()
}
OrbitControls --|> Controls
```

Sources: [examples/jsm/controls/OrbitControls.js:88-276](), [examples/misc_controls_orbit.html:65-82]()

---

### TrackballControls

`TrackballControls` provide freeform rotation around all axes without maintaining a fixed up vector. Unlike `OrbitControls`, it allows the camera to roll over poles, creating a virtual trackball experience.

**Key Features:**

- Rotation, zoom, pan with user-configurable speeds.
- Multi-touch and mouse gesture support.
- Optional inertia with damping.

**Important Properties:**

| Property                | Description                         |
|-------------------------|------------------------------------|
| `rotateSpeed`           | Speed multiplier for rotation.     |
| `zoomSpeed`             | Speed multiplier for zooming.      |
| `panSpeed`              | Speed multiplier for panning.      |
| `staticMoving`          | If true, disables damping.         |
| `dynamicDampingFactor`  | Damping intensity for momentum.    |

**Core Methods:**

- `handleResize()`: Updates screen dimensions used in calculation.
- `update()`: Performs damping and applies deltas from input to camera transformation.

```mermaid
classDiagram
class TrackballControls {
  +Vector3 target
  +float rotateSpeed
  +float zoomSpeed
  +float panSpeed
  +bool staticMoving
  +float dynamicDampingFactor
  +constructor(Object3D object, HTMLElement domElement)
  +handleResize()
  +update()
}
TrackballControls --|> Controls
```

Sources: [examples/jsm/controls/TrackballControls.js:56-269](), [examples/misc_controls_trackball.html:135-145]()

---

### MapControls

`MapControls` is a specialization of `OrbitControls` adapted for map-style interaction. The key difference is the default setting of `screenSpacePanning` to `false` so that panning moves the camera parallel to the ground plane instead of the screen plane, mimicking traditional map navigation.

Sources: [examples/jsm/controls/MapControls.js:1-10](), [examples/jsm/controls/OrbitControls.js:286-290]()

---

## Manipulation Controls

### TransformControls

`TransformControls` enables interactive manipulation of objects in 3D space (translation, rotation, scaling) via an attached gizmo widget. It is designed for scene editors rather than camera control; it manipulates `Object3D`s through mouse or touch input.

**Architecture:**

- Control is composed of a root `Object3D` (`TransformControlsRoot`), a gizmo (`TransformControlsGizmo`) for visual handles, and a raycasting plane (`TransformControlsPlane`) for interaction.
- Manages states for current mode (`translate`, `rotate`, `scale`), snapping, and coordinate space (`local` or `world`).

**Key API:**

- `.attach(object)`: Attach an object to be controlled.
- `.detach()`: Detach the controlled object.
- `.setMode(mode)`: Switch between transformation modes.
- `.getHelper()`: Access the gizmo `Object3D` for scene adding.

```mermaid
classDiagram
class Controls {
  +connect()
  +disconnect()
}
class TransformControls {
  +Camera camera
  +Object3D object
  +string mode
  +string space
  +attach(Object3D object)
  +detach()
  +setMode(string mode)
  +Object3D getHelper()
}
class TransformControlsRoot {
  +TransformControls controls
}
class TransformControlsGizmo {
  +update()
}
class TransformControlsPlane {
  +update()
}
TransformControls --|> Controls
TransformControls *-- TransformControlsRoot : "_root"
TransformControlsRoot *-- TransformControlsGizmo : "_gizmo"
TransformControlsRoot *-- TransformControlsPlane : "_plane"
```

Sources: [examples/jsm/controls/TransformControls.js:77-215](), [examples/misc_controls_transform.html:83-96]()

---

### DragControls

`DragControls` provides drag-and-drop mechanics for arrays of `Object3D` instances under mouse or touch interaction. Using raycasting for picking, it translates input movements to object position changes or rotation.

**Key Features:**

- Configurable draggable `objects` array.
- Property `recursive` allows children of draggable objects to be dragged independently.
- Emits events: `dragstart`, `drag`, `dragend`, `hoveron`, `hoveroff`.

**Important Properties:**

| Property      | Description                              |
|---------------|-----------------------------------------|
| `objects`     | Array of draggable `Object3D`s.         |
| `recursive`   | Allow dragging children independently.  |
| `rotateSpeed` | Speed multiplier for rotate dragging.   |

```mermaid
classDiagram
class DragControls {
  +Array<Object3D> objects
  +bool recursive
  +float rotateSpeed
  +constructor(Array<Object3D> objects, Camera camera, HTMLElement domElement)
}
DragControls --|> Controls
```

Sources: [examples/jsm/controls/DragControls.js:57-113](), [examples/misc_controls_drag.html:35-81]()

---

## First-Person and Navigation Controls

### PointerLockControls

`PointerLockControls` wraps the browser Pointer Lock API to provide first-person movement and camera control using mouse movement deltas (`movementX`, `movementY`). It rotates the camera using Euler angles, locking the pointer to the viewport.

**Key Features:**

- `lock()` and `unlock()` methods to control pointer capture.
- Events `lock` and `unlock` emitted on change.
- Consumes raw mouse movement, suppresses cursor visibility for immersive movement.

**Typical Usage:** First-person shooter style navigation.

```mermaid
classDiagram
class PointerLockControls {
  +lock()
  +unlock()
  +getObject()
}
PointerLockControls --|> Controls
```

Sources: [examples/jsm/controls/PointerLockControls.js:1-40](), [examples/misc_controls_pointerlock.html:97-120]()

---

### FlyControls

`FlyControls` simulate a flight navigation model with six degrees of freedom, supporting translation and rotation along all axes with keyboard and mouse input.

**Key Features:**

- Movement speed and look speed configurable.
- Requires calling `.update(delta)` every frame.
- No gravity or collision logic; purely kinematic control.

Sources: [examples/jsm/controls/FlyControls.js:19-171]()

---

### FirstPersonControls

An alternative mouselook implementation similar to `FlyControls` and `PointerLockControls` with configurable vertical look limits and optional altitude-dependent movement speed.

Sources: [examples/jsm/controls/FirstPersonControls.js:14-128]()

---

## Advanced Controls

### ArcballControls

`ArcballControls` provide an intuitive virtual trackball experience, advanced touch support, field-of-view manipulation, z-axis rotation, and double-click auto-focus. It adds UI gizmos and animations for smooth navigation.

**Key Features:**

- Advanced multi-touch gestures and smoothing.
- Gizmo display implemented via `EllipseCurve` and lines.
- Maintains consistent behavior by returning camera orientation to the start point after a controlled rotation.

Sources: [examples/jsm/controls/ArcballControls.js:112-250]()

---

### DeviceOrientationControls

This control reads the device's orientation sensors via the `deviceorientation` event on `window` and updates camera orientation accordingly, enabling mobile device motion to drive camera rotation.

Sources: [examples/jsm/controls/DeviceOrientationControls.js:1-200]()

---

## Summary Comparison Table

| Control Class           | Primary Logic           | Preserves Up-Vector | Target Audience     |
| ----------------------- | -----------------------| ------------------- | ------------------- |
| `OrbitControls`         | Spherical Coordinates   | Yes                 | Product Viewers     |
| `TrackballControls`     | Virtual Trackball       | No                  | 3D Modeling         |
| `TransformControls`     | Raycast Gizmos          | N/A                  | Scene Editors       |
| `PointerLockControls`   | Mouse Deltas            | Yes                 | FPS Games           |
| `FlyControls`           | 6-DOF Axis Motion       | No                  | Flight Simulators   |
| `FirstPersonControls`   | Mouselook               | Yes                 | FPS Navigation      |
| `ArcballControls`       | Virtual Trackball       | Yes                 | Advanced Inspection |
| `MapControls`           | Ground-plane Panning    | Yes                 | GIS Applications    |
| `DragControls`          | Raycasting UI           | N/A                  | Interactive UI      |
| `DeviceOrientationControls` | Sensor API          | Yes                 | Mobile / XR         |

Sources: [examples/jsm/controls/OrbitControls.js:88](), [examples/jsm/controls/TrackballControls.js:56](), [examples/jsm/controls/TransformControls.js:77](), [examples/jsm/controls/DragControls.js:57](), [examples/jsm/controls/FlyControls.js:19](), [examples/jsm/controls/FirstPersonControls.js:19](), [examples/jsm/controls/ArcballControls.js:112](), [examples/jsm/controls/MapControls.js:1](), [examples/jsm/controls/PointerLockControls.js:1](), [examples/jsm/controls/DeviceOrientationControls.js:1]()

---

## Control Class Hierarchy

```mermaid
classDiagram
    direction LR
    class Controls {
        +Object3D object
        +HTMLElement domElement
        +boolean enabled
        +connect(HTMLElement)
        +disconnect()
        +dispose()
    }
    class OrbitControls {
        +Vector3 target
        +boolean enableDamping
        +update()
    }
    class TrackballControls {
        +Vector3 target
        +number dynamicDampingFactor
        +update()
    }
    class TransformControls {
        +Camera camera
        +string mode
        +attach(Object3D)
    }
    class DragControls {
        +Array objects
        +boolean recursive
    }
    class FlyControls {
        +number movementSpeed
        +update(number)
    }
    class FirstPersonControls {
        +number movementSpeed
        +update(number)
    }
    class ArcballControls {
        +Vector3 target
        +update()
    }
    class MapControls {
        +boolean screenSpacePanning
    }
    class PointerLockControls {
        +lock()
        +unlock()
    }
    class DeviceOrientationControls {
        +update()
    }

    OrbitControls --|> Controls
    TrackballControls --|> Controls
    TransformControls --|> Controls
    DragControls --|> Controls
    FlyControls --|> Controls
    FirstPersonControls --|> Controls
    ArcballControls --|> Controls
    MapControls --|> OrbitControls
    PointerLockControls --|> Controls
    DeviceOrientationControls --|> Controls
```

Sources: [examples/jsm/controls/OrbitControls.js:88](), [examples/jsm/controls/TrackballControls.js:56](), [examples/jsm/controls/TransformControls.js:77](), [examples/jsm/controls/DragControls.js:57](), [examples/jsm/controls/FlyControls.js:19](), [examples/jsm/controls/FirstPersonControls.js:19](), [examples/jsm/controls/ArcballControls.js:112](), [examples/jsm/controls/MapControls.js:1](), [examples/jsm/controls/PointerLockControls.js:1](), [examples/jsm/controls/DeviceOrientationControls.js:1]()

---

# Page: Scene Helpers & Special Objects

# Scene Helpers & Special Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/css2d_label.html
- examples/css3d_orthographic.html
- examples/css3d_sandbox.html
- examples/jsm/lines/Line2.js
- examples/jsm/lines/LineGeometry.js
- examples/jsm/lines/LineMaterial.js
- examples/jsm/lines/LineSegments2.js
- examples/jsm/lines/LineSegmentsGeometry.js
- examples/jsm/lines/Wireframe.js
- examples/jsm/lines/WireframeGeometry2.js
- examples/jsm/lines/webgpu/Line2.js
- examples/jsm/lines/webgpu/LineSegments2.js
- examples/jsm/lines/webgpu/Wireframe.js
- examples/jsm/objects/GroundedSkybox.js
- examples/jsm/objects/LensflareMesh.js
- examples/jsm/objects/Reflector.js
- examples/jsm/objects/ReflectorForSSRPass.js
- examples/jsm/objects/Refractor.js
- examples/jsm/objects/Sky.js
- examples/jsm/objects/SkyMesh.js
- examples/jsm/objects/Water.js
- examples/jsm/objects/Water2.js
- examples/jsm/objects/Water2Mesh.js
- examples/jsm/objects/WaterMesh.js
- examples/jsm/postprocessing/SSRPass.js
- examples/jsm/renderers/CSS2DRenderer.js
- examples/jsm/renderers/CSS3DRenderer.js
- examples/jsm/renderers/Projector.js
- examples/jsm/renderers/SVGRenderer.js
- examples/jsm/shaders/SSRShader.js
- examples/screenshots/css2d_label.jpg
- examples/screenshots/svg_sandbox.jpg
- examples/screenshots/webaudio_sandbox.jpg
- examples/screenshots/webaudio_visualizer.jpg
- examples/screenshots/webgl_camera.jpg
- examples/screenshots/webgl_effects_stereo.jpg
- examples/screenshots/webgl_lightprobe.jpg
- examples/screenshots/webgl_lines_fat.jpg
- examples/screenshots/webgl_lines_fat_raycasting.jpg
- examples/screenshots/webgl_materials_car.jpg
- examples/screenshots/webgl_materials_displacementmap.jpg
- examples/screenshots/webgl_materials_envmaps_groundprojected.jpg
- examples/screenshots/webgl_materials_envmaps_hdr.jpg
- examples/screenshots/webgl_postprocessing_ssr.jpg
- examples/screenshots/webgl_shaders_ocean.jpg
- examples/screenshots/webgl_shaders_sky.jpg
- examples/screenshots/webgpu_lensflares.jpg
- examples/screenshots/webgpu_lines_fat_raycasting.jpg
- examples/screenshots/webgpu_ocean.jpg
- examples/screenshots/webgpu_shadow_contact.jpg
- examples/screenshots/webgpu_sky.jpg
- examples/svg_lines.html
- examples/svg_sandbox.html
- examples/textures/equirectangular/quarry_01_1k.hdr
- examples/webgl_camera.html
- examples/webgl_effects_stereo.html
- examples/webgl_lightprobe.html
- examples/webgl_lines_fat.html
- examples/webgl_lines_fat_raycasting.html
- examples/webgl_lines_fat_wireframe.html
- examples/webgl_loader_texture_tga.html
- examples/webgl_materials_car.html
- examples/webgl_materials_envmaps_groundprojected.html
- examples/webgl_postprocessing_ssr.html
- examples/webgl_shaders_ocean.html
- examples/webgl_shaders_sky.html
- examples/webgpu_lensflares.html
- examples/webgpu_lightprobe.html
- examples/webgpu_lines_fat_raycasting.html
- examples/webgpu_ocean.html
- examples/webgpu_shadow_contact.html
- examples/webgpu_sky.html
- src/helpers/ArrowHelper.js
- src/helpers/AxesHelper.js
- src/helpers/Box3Helper.js
- src/helpers/BoxHelper.js
- src/helpers/CameraHelper.js
- src/helpers/DirectionalLightHelper.js
- src/helpers/GridHelper.js
- src/helpers/HemisphereLightHelper.js
- src/helpers/PlaneHelper.js
- src/helpers/PointLightHelper.js
- src/helpers/PolarGridHelper.js
- src/helpers/SkeletonHelper.js
- src/helpers/SpotLightHelper.js
- src/materials/nodes/Line2NodeMaterial.js
- test/e2e/image.js

</details>



This page provides a detailed technical explanation of scene helpers, special objects, and alternative rendering subsystems available in Three.js. It covers their implementation details, core classes involved, data flow, and how they integrate into the rendering architecture.

---

## 1. Scene Helpers

Scene helpers are utility objects extending `Object3D` that provide visual aids for debugging and scene understanding. They typically render simple geometries or visual markers representing important scene properties like light positions, camera frusta, bounding volumes, or coordinate axes.

### 1.1 Light and Camera Helpers

- **PointLightHelper**  
  Visualizes a `PointLight` as a wireframe sphere, centered on the light's position. It helps in visually locating point light sources in the scene. Implementation extends `Object3D` and uses a `SphereGeometry` with a basic line material to draw the sphere [src/helpers/PointLightHelper.js:25-27]().

- **SpotLightHelper**  
  Shows the spotlight cone shape, including angle and distance, using `LineSegments` to draw a conical volume aligned with the spotlight direction. It requires explicit `update()` calls to sync its representation with spotlight properties like angle and distance changes [src/helpers/SpotLightHelper.js:85-151]().

- **DirectionalLightHelper**  
  Represents a `DirectionalLight` by rendering a small quad (`lightPlane`) and a line (`targetLine`) indicating the direction towards the target object. Uses basic geometries and materials and updates its transformation in response to light changes [src/helpers/DirectionalLightHelper.js:30-96]().

- **CameraHelper**  
  Creates a wireframe outline of a camera’s viewing frustum by extracting the 8 corner points from the camera’s projection matrix and rendering line segments between them. This is essential for visualizing shadow cameras and secondary camera views during debugging [src/helpers/CameraHelper.js:18-184]().

- **HemisphereLightHelper**  
  Displays a diamond-shaped mesh colored differently on the top and bottom halves to represent sky and ground colors of a hemisphere light. It uses a simple geometry and a custom shader-like material for the color interpolation [src/helpers/HemisphereLightHelper.js:20-22]().

Sources:
[src/helpers/PointLightHelper.js:25-27](), [src/helpers/SpotLightHelper.js:85-151](), [src/helpers/DirectionalLightHelper.js:30-96](), [src/helpers/CameraHelper.js:18-184](), [src/helpers/HemisphereLightHelper.js:20-22]()

### 1.2 Geometry & Structural Helpers

- **BoxHelper**  
  Visualizes the bounding box of an object’s geometry as a wireframe box. It uses `Box3.setFromObject()` to compute the bounding box iteratively across the object’s world transform, then updates line segments to depict edges [src/helpers/BoxHelper.js:63-69]().

- **Box3Helper**  
  An adjacent helper that visualizes a given `Box3` bounding volume, rather than computing from geometry, for simpler usage when the bounding box is predefined [src/helpers/Box3Helper.js:15-17]().

- **PlaneHelper**  
  Renders a helper for `Plane` objects, showing the plane's position and orientation. It creates a square mesh with an overlaid edge line, orienting it using a `lookAt` based on the plane normal and offsetting by the plane constant [src/helpers/PlaneHelper.js:67-79]().

- **GridHelper**  
  Draws a planar grid in the XZ plane to provide a ground reference or orientation aid. It creates line segments subdivided in a regular grid pattern which is scalable in size and divisions [src/helpers/GridHelper.js:15-17]().

- **PolarGridHelper**  
  Similar to `GridHelper`, but renders a circular grid subdivided radially and angularly, useful for polar coordinate visualization and orientations [src/helpers/PolarGridHelper.js:15-17]().

- **AxesHelper**  
  Draws X (red), Y (green), and Z (blue) axes intersecting at the origin using line segments. It helps quickly identify orientation and transformations of the coordinate system [src/helpers/AxesHelper.js:14-16]().

- **ArrowHelper**  
  Visualizes a directional vector as an arrow composed of a line (shaft) and a cone (head). The arrow originates at a given position and points along the direction vector. Useful for depicting vectors like normals or forces [src/helpers/ArrowHelper.js:19-32]().

- **SkeletonHelper**  
  Visualizes the bone structure of `SkinnedMesh` objects by drawing line segments connecting bones according to the skeleton hierarchy. This is vital for debugging skeletal animations and skinning [src/helpers/SkeletonHelper.js:20-22]().

Sources:
[src/helpers/BoxHelper.js:63-69](), [src/helpers/Box3Helper.js:15-17](), [src/helpers/PlaneHelper.js:67-79](), [src/helpers/GridHelper.js:15-17](), [src/helpers/PolarGridHelper.js:15-17](), [src/helpers/AxesHelper.js:14-16](), [src/helpers/ArrowHelper.js:19-32](), [src/helpers/SkeletonHelper.js:20-22]()

---

## 2. Special Scene Objects

These are objects that implement complex rendering effects, simulations, or advanced visual phenomena by leveraging custom shaders, offscreen rendering, or sophisticated scene management.

### 2.1 Planar Reflection and Refraction

- **Reflector**  
  Implements a flat, mirror-like reflective surface that renders the scene from a reflected camera viewpoint and outputs to an offscreen render target texture. This texture is then applied on the reflector geometry.  
  Key features:  
  - Computes the reflected camera position using the reflector plane and camera matrix transformations.  
  - Uses an oblique near-plane clipping projection matrix to avoid unwanted artifacts behind the mirror [examples/jsm/objects/Reflector.js:36-215]().  
  - Manages caching of reflection cameras per viewer camera in a weak map.  
  - Updates texture matrix uniform for projective texture mapping during rendering.  

- **Refractor**  
  Similar in concept to `Reflector`, but simulates refraction through transparent surfaces. It renders the scene from the refracted view into a texture, which is used with distortion in the shader to simulate bending light through the surface [examples/jsm/objects/Refractor.js:36-218]().

Sources:
[examples/jsm/objects/Reflector.js:36-215](), [examples/jsm/objects/Refractor.js:36-218]()

### 2.2 Environmental Effects: Sky and Water

- **Sky**  
  Implements the Preetham analytical sky model simulating atmospheric scattering using parameters such as turbidity, rayleigh scattering, mie scattering coefficients, and sun position.  
  It provides realistic daytime sky coloration and sun glow effects.  
  For WebGL, the `Sky` class uses a shader material with uniforms for these parameters [examples/jsm/objects/Sky.js:33]().  
  For WebGPU, a TSL/NodeMaterial-based version exists as `SkyMesh` which uses nodes and uniform properties to calculate scattering [examples/jsm/objects/SkyMesh.js:1-48]().

- **Water**  
  Simulates dynamic water surfaces with moving normal maps and Fresnel-based reflection/refraction highlighting. It leverages a moving water normal texture, sun direction vector, and other shader uniforms to achieve realistic water surface appearances, including distortion and wave effects [examples/webgl_shaders_ocean.html:84-100](), [examples/jsm/objects/Water.js:37]().  
  A WebGPU counterpart exists as `WaterMesh` supporting modern rendering pipelines [examples/jsm/objects/WaterMesh.js:1]().

- **Lensflare**  
  Produces lens flare effects by compositing multiple textured flare elements at different distances and sizes relative to a light source position. It consists of `LensflareElement` instances managed by the main `Lensflare` object [examples/jsm/objects/Lensflare.js:1-105]().

- **MarchingCubes**  
  Implements an isosurface extraction algorithm for generating mesh surfaces from a scalar field stored in a volumetric 3D grid. Commonly used for metaball and fluids visualization within the Three.js ecosystem [examples/jsm/objects/MarchingCubes.js:1]().

Sources:
[examples/jsm/objects/Sky.js:33](), [examples/jsm/objects/SkyMesh.js:1-48](), [examples/webgl_shaders_ocean.html:84-100](), [examples/jsm/objects/Water.js:37](), [examples/jsm/objects/WaterMesh.js:1](), [examples/jsm/objects/Lensflare.js:1-105](), [examples/jsm/objects/MarchingCubes.js:1]()

### 2.3 Specialized Line Rendering (Fat Lines)

Standard GL lines are rendered with 1-pixel width and limited control over thickness. Three.js extensions provide "fat lines" with world-space or screen-space widths.

- **LineSegments2 and Line2**  
  These classes extend `Mesh` to draw lines as ribbon-like quads. They use custom buffer geometries (`LineSegmentsGeometry`, `LineGeometry`) and a specialized material (`LineMaterial`) that controls thickness and coloring. The geometry holds start/end points for each line segment, and the material shader handles screen-space expansions and correct perspective projection [examples/jsm/lines/LineSegments2.js:228-236]().

- **LineMaterial**  
  A specialized `ShaderMaterial` that implements vertex and fragment shaders for drawing thick lines. Key functions:  
  - Accepts uniforms like `linewidth`, `resolution`, and dash parameters (`dashOffset`, `dashScale`, `dashSize`, `gapSize`).  
  - Handles perspective projection clipping and edge trimming to avoid artifacts near the camera near plane.  
  - Supports dashed line rendering with correct interpolation of distance along the line [examples/jsm/lines/LineMaterial.js:9-27](), [examples/jsm/lines/LineMaterial.js:98-252]().

Sources:
[examples/jsm/lines/LineSegments2.js:228-236](), [examples/jsm/lines/LineMaterial.js:9-27](), [examples/jsm/lines/LineMaterial.js:98-252]()

---

## 3. Alternative Renderers (CSS & SVG)

These renderers integrate Three.js’ scene graph with DOM elements or vector graphics, enabling hybrid rendering approaches.

### 3.1 CSS3DRenderer

- **CSS3DObject**  
  Extends `Object3D` and wraps a DOM `HTMLElement`. Provides hierarchical 3D transformations using CSS `transform` properties, allowing DOM elements to be positioned and rotated in 3D space according to the scene graph [examples/jsm/renderers/CSS3DRenderer.js:20-52]().

- **CSS3DSprite**  
  A subclass of `CSS3DObject` that simulates sprites by enforcing the element to always face the camera and includes 2D rotation controls [examples/jsm/renderers/CSS3DRenderer.js:93-121]().

- **CSS3DRenderer**  
  Implements rendering by traversing the scene graph, extracting `CSS3DObject` instances, and updating their DOM elements with 3D CSS transforms based on camera matrices. It builds a composite CSS matrix from the camera and applies it to a container div representing the camera transform, thus combining DOM 3D transforms with WebGL-rendered scenes [examples/jsm/renderers/CSS3DRenderer.js:157-265]().

Sources:
[examples/jsm/renderers/CSS3DRenderer.js:20-52](), [examples/jsm/renderers/CSS3DRenderer.js:93-121](), [examples/jsm/renderers/CSS3DRenderer.js:157-265]()

### 3.2 CSS2DRenderer

- **CSS2DObject**  
  A DOM element wrapper supporting only translation and 2D rotation. It is simpler than `CSS3DObject` and is suitable for labels or annotations attached to 3D objects. It has properties like `center` defining the pivot for rotations [examples/jsm/renderers/CSS2DRenderer.js:14-64]().

- **CSS2DRenderer**  
  Projects 3D object world positions into 2D screen space, then updates the CSS `transform` property of associated DOM elements according to translation and rotation. It handles visibility (culling based on camera frustum and layers) and can optionally sort rendered objects by camera distance for proper `z-index` layering [examples/jsm/renderers/CSS2DRenderer.js:122-260]().

Sources:
[examples/jsm/renderers/CSS2DRenderer.js:14-64](), [examples/jsm/renderers/CSS2DRenderer.js:122-260]()

### 3.3 SVGRenderer

- A renderer that translates Three.js scene information into SVG elements. It converts 3D primitives such as faces, lines, and sprites into SVG paths or elements. This is useful for vector-based rendering within web pages, preserving CSS/SVG styling and event handling [examples/jsm/renderers/SVGRenderer.js:77-123]().

Sources:
[examples/jsm/renderers/SVGRenderer.js:77-123]()

---

## Data Flow: Mapping Scene Helpers and Special Objects to Code Entities

```mermaid
graph TD
    subgraph "Scene Helpers"
        ArrowHelper["ArrowHelper (src/helpers/ArrowHelper.js)"]
        AxesHelper["AxesHelper (src/helpers/AxesHelper.js)"]
        GridHelper["GridHelper (src/helpers/GridHelper.js)"]
        CameraHelper["CameraHelper (src/helpers/CameraHelper.js)"]
        SpotLightHelper["SpotLightHelper (src/helpers/SpotLightHelper.js)"]
        SkeletonHelper["SkeletonHelper (src/helpers/SkeletonHelper.js)"]
        PointLightHelper["PointLightHelper (src/helpers/PointLightHelper.js)"]
        DirectionalLightHelper["DirectionalLightHelper (src/helpers/DirectionalLightHelper.js)"]
        HemisphereLightHelper["HemisphereLightHelper (src/helpers/HemisphereLightHelper.js)"]
        BoxHelper["BoxHelper (src/helpers/BoxHelper.js)"]
        Box3Helper["Box3Helper (src/helpers/Box3Helper.js)"]
        PlaneHelper["PlaneHelper (src/helpers/PlaneHelper.js)"]
        PolarGridHelper["PolarGridHelper (src/helpers/PolarGridHelper.js)"]
    end

    subgraph "Special Scene Objects"
        Reflector["Reflector (examples/jsm/objects/Reflector.js)"]
        Refractor["Refractor (examples/jsm/objects/Refractor.js)"]
        Sky["Sky (examples/jsm/objects/Sky.js)"]
        SkyMesh["SkyMesh (examples/jsm/objects/SkyMesh.js)"]
        Water["Water (examples/jsm/objects/Water.js)"]
        WaterMesh["WaterMesh (examples/jsm/objects/WaterMesh.js)"]
        Lensflare["Lensflare (examples/jsm/objects/Lensflare.js)"]
        MarchingCubes["MarchingCubes (examples/jsm/objects/MarchingCubes.js)"]
        LineSegments2["LineSegments2 (examples/jsm/lines/LineSegments2.js)"]
        LineMaterial["LineMaterial (examples/jsm/lines/LineMaterial.js)"]
    end

    subgraph "DOM Integration"
        CSS3DObject["CSS3DObject (examples/jsm/renderers/CSS3DRenderer.js)"]
        CSS3DSprite["CSS3DSprite (examples/jsm/renderers/CSS3DRenderer.js)"]
        CSS3DRenderer["CSS3DRenderer (examples/jsm/renderers/CSS3DRenderer.js)"]
        CSS2DObject["CSS2DObject (examples/jsm/renderers/CSS2DRenderer.js)"]
        CSS2DRenderer["CSS2DRenderer (examples/jsm/renderers/CSS2DRenderer.js)"]
        SVGRenderer["SVGRenderer (examples/jsm/renderers/SVGRenderer.js)"]
    end

    Object3D["THREE.Object3D"] --> ArrowHelper
    Object3D --> AxesHelper
    Object3D --> GridHelper
    Object3D --> CameraHelper
    Object3D --> SpotLightHelper
    Object3D --> SkeletonHelper
    Object3D --> PointLightHelper
    Object3D --> DirectionalLightHelper
    Object3D --> HemisphereLightHelper
    Object3D --> BoxHelper
    Object3D --> Box3Helper
    Object3D --> PlaneHelper
    Object3D --> PolarGridHelper

    Mesh["THREE.Mesh"] --> Reflector
    Mesh --> Refractor
    Mesh --> Sky
    Sky --> SkyMesh
    Mesh --> Water
    Water --> WaterMesh
    Object3D --> Lensflare
    Mesh --> MarchingCubes
    Mesh --> LineSegments2
    LineSegments2 --> LineMaterial

    Object3D --> CSS3DObject
    CSS3DObject --> CSS3DSprite
    Object3D --> CSS2DObject

    CSS3DRenderer --> CSS3DObject
    CSS3DRenderer --> CSS3DSprite
    CSS2DRenderer --> CSS2DObject
    SVGRenderer --> Object3D
```

Sources:  
[src/helpers/ArrowHelper.js:19](), [src/helpers/AxesHelper.js:14](), [src/helpers/GridHelper.js:15](), [src/helpers/CameraHelper.js:18](), [src/helpers/SpotLightHelper.js:85-151](), [src/helpers/SkeletonHelper.js:20](), [src/helpers/PointLightHelper.js:25](), [src/helpers/DirectionalLightHelper.js:30](), [src/helpers/HemisphereLightHelper.js:20](), [src/helpers/BoxHelper.js:63](), [src/helpers/Box3Helper.js:15](), [src/helpers/PlaneHelper.js:67](), [src/helpers/PolarGridHelper.js:15](), [examples/jsm/objects/Reflector.js:36](), [examples/jsm/objects/Refractor.js:36](), [examples/jsm/objects/Sky.js:33](), [examples/jsm/objects/SkyMesh.js:1](), [examples/jsm/objects/Water.js:37](), [examples/jsm/objects/WaterMesh.js:1](), [examples/jsm/objects/MarchingCubes.js:1](), [examples/jsm/renderers/CSS3DRenderer.js:20](), [examples/jsm/renderers/CSS3DRenderer.js:93](), [examples/jsm/renderers/CSS3DRenderer.js:157](), [examples/jsm/renderers/CSS2DRenderer.js:14](), [examples/jsm/renderers/CSS2DRenderer.js:122](), [examples/jsm/renderers/SVGRenderer.js:77](), [examples/jsm/objects/Lensflare.js:1](), [examples/jsm/lines/LineSegments2.js:228](), [examples/jsm/lines/LineMaterial.js:9]()

---

## System Architecture: Helper and Special Object Update Cycle

Scene helpers and special objects integrate tightly into Three.js's render loop. Their updates and rendering steps flow as follows:

```mermaid
graph TD
    subgraph "Main Render Loop"
        Update["Object3D.updateMatrixWorld()"]
        BeforeRender["Object3D.onBeforeRender(renderer, scene, camera)"]
    end

    subgraph "Helper Logic"
        SH_Update["SpotLightHelper.update()"]
        BH_Update["BoxHelper.update()"]
        CH_Update["CameraHelper.update()"]
        PH_Update["PlaneHelper.updateMatrixWorld()"]
    end

    subgraph "Special Object Logic"
        Refl_Render["Reflector.onBeforeRender()"]
        Refl_Cam["Update reflectionCamera"]
        Refl_Target["Render to WebGLRenderTarget"]
        Refr_Render["Refractor.onBeforeRender()"]
        Refr_Target["Render to WebGLRenderTarget"]
        Water_Update["Water.onBeforeRender()"]
        Water_Uniforms["Update water.material.uniforms.time"]
    end

    Update --> SH_Update
    Update --> BH_Update
    Update --> CH_Update
    Update --> PH_Update

    BeforeRender --> Refl_Render
    Refl_Render --> Refl_Cam
    Refl_Cam --> Refl_Target

    BeforeRender --> Refr_Render
    Refr_Render --> Refr_Target

    BeforeRender --> Water_Update
    Water_Update --> Water_Uniforms
```

- Helpers typically recalc their geometry or transformations during the `updateMatrixWorld()` call triggered in the render loop update stage.
- Special objects like `Reflector` and `Refractor` intercept `onBeforeRender` to update their internal offscreen cameras and perform render-to-texture operations before the scene rendering completes.
- The `Water` object updates time-based uniforms dynamically to animate wave effects just before rendering.

Sources:  
[src/helpers/SpotLightHelper.js:109-151](), [src/helpers/BoxHelper.js:63-69](), [src/helpers/CameraHelper.js:170-184](), [src/helpers/PlaneHelper.js:67-79](), [examples/jsm/objects/Reflector.js:116-215](), [examples/jsm/objects/Refractor.js:116-218](), [examples/webgl_shaders_ocean.html:81-100]()

---

# Summary

This documentation has detailed the implementation and role of key scene helpers and special scene objects in Three.js. These utilities serve both to improve developer experience during scene construction (via helpers) and to provide visually rich effects (via special objects and alternative renderers). The data flow and architecture sections show the integration points and update mechanisms, essential for understanding and extending these systems in the Three.js ecosystem.

---

# Page: Physics & Interaction

# Physics & Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/games_fps.html
- examples/jsm/helpers/ViewHelper.js
- examples/jsm/interactive/HTMLMesh.js
- examples/jsm/interactive/InteractiveGroup.js
- examples/jsm/interactive/SelectionBox.js
- examples/jsm/interactive/SelectionHelper.js
- examples/jsm/lights/LightProbeGenerator.js
- examples/jsm/lights/RectAreaLightTexturesLib.js
- examples/jsm/lights/RectAreaLightUniformsLib.js
- examples/jsm/physics/AmmoPhysics.js
- examples/jsm/physics/JoltPhysics.js
- examples/jsm/physics/RapierPhysics.js
- examples/misc_animation_groups.html
- examples/misc_animation_keys.html
- examples/misc_controls_fly.html
- examples/physics_ammo_break.html
- examples/physics_ammo_cloth.html
- examples/physics_ammo_instancing.html
- examples/physics_ammo_rope.html
- examples/physics_ammo_terrain.html
- examples/physics_ammo_volume.html
- examples/physics_rapier_instancing.html
- examples/physics_rapier_terrain.html
- examples/screenshots/games_fps.jpg
- examples/screenshots/misc_controls_fly.jpg
- examples/screenshots/physics_ammo_break.jpg
- examples/screenshots/physics_ammo_cloth.jpg
- examples/screenshots/physics_ammo_instancing.jpg
- examples/screenshots/physics_ammo_rope.jpg
- examples/screenshots/physics_ammo_terrain.jpg
- examples/screenshots/physics_ammo_volume.jpg
- examples/screenshots/physics_rapier_instancing.jpg
- examples/screenshots/physics_rapier_terrain.jpg
- examples/screenshots/webgl_buffergeometry.jpg
- examples/screenshots/webgl_geometry_teapot.jpg
- examples/screenshots/webgl_instancing_raycast.jpg
- examples/screenshots/webgl_interactive_buffergeometry.jpg
- examples/screenshots/webgpu_lightprobe_cubecamera.jpg
- examples/screenshots/webxr_vr_layers.jpg
- examples/screenshots/webxr_vr_sandbox.jpg
- examples/textures/equirectangular/moonless_golf_1k.hdr
- examples/textures/snellen.png
- examples/webaudio_timing.html
- examples/webaudio_visualizer.html
- examples/webgl_buffergeometry.html
- examples/webgl_buffergeometry_drawrange.html
- examples/webgl_buffergeometry_indexed.html
- examples/webgl_buffergeometry_uint.html
- examples/webgl_geometry_teapot.html
- examples/webgl_instancing_raycast.html
- examples/webgl_lightprobe_cubecamera.html
- examples/webgl_lights_rectarealight.html
- examples/webgl_materials_cubemap.html
- examples/webgl_materials_envmaps.html
- examples/webgl_math_orientation_transform.html
- examples/webxr_ar_cones.html
- examples/webxr_ar_hittest.html
- examples/webxr_ar_plane_detection.html
- examples/webxr_vr_layers.html
- examples/webxr_vr_sandbox.html

</details>



This page documents the systems within Three.js used for simulating physical behaviors, managing complex user interactions, handling specialized spatial utilities like decals, DOM-to-WebGL mapping, and building interactive game-like experiences.

## Physics Integrations

Three.js provides standardized wrappers for popular physics engines in the `examples/jsm/physics` directory. These modules synchronize the physics simulation with Three.js scene graph objects, supporting both individual `Mesh` and batched `InstancedMesh` objects, facilitating efficient physics simulations in complex scenes.

### Supported Physics Engines

- **AmmoPhysics**

  Wrapper for Ammo.js, a Bullet Physics port compiled with WebAssembly. It initializes a discrete dynamics world (`btDiscreteDynamicsWorld`) managing rigid bodies (`btRigidBody`) and collision shapes (`btCollisionShape`). Only supports common shapes like boxes and spheres by default.

  `[examples/jsm/physics/AmmoPhysics.js:17-43]()`

- **RapierPhysics**

  Integration with Rapier, a Rust-written WASM physics engine. Supports a wide variety of shapes, including trimeshes generated from `BufferGeometry` attributes, rounded boxes, cylinders, and capsules. Creates a `RAPIER.World` to manage physics bodies and colliders.

  `[examples/jsm/physics/RapierPhysics.js:96-110]()`

- **JoltPhysics**

  Wrapper for the Jolt physics engine in WASM. Emphasizes configurable collision filtering via object and broad phase layers, and supports basic geometry types (box, sphere). It sets up a `JoltInterface` and handles bodies with specific motion types.

  `[examples/jsm/physics/JoltPhysics.js:76-93]()`

### Physics Integration Architecture and Data Flow

Each integration exposes the following core API components:

- `addScene(scene)`: Traverses a Three.js scene, finds meshes with `userData.physics` metadata, and registers them in the physics world.
- `addMesh(mesh, mass, restitution)`: Creates the physics shape from mesh geometry, makes a rigid body with specified mass & restitution, and adds to the physics simulation.
- `setMeshPosition(mesh, position, index)`: Teleports the mesh or an individual instance (for `InstancedMesh`) to a new position, resetting its physics velocity.
- `step()`: Advances the physics simulation by a frame step, updates transforms of all physics-enabled meshes accordingly.

The `getShape(geometry)` helper converts Three.js geometries into corresponding physics engine shapes or colliders, enabling consistent shape representation across engines.

#### Collision Shape Mapping by Engine

| Geometry Type          | Ammo Physics Shape      | Rapier Collider          | Jolt Physics Shape         |
| ---------------------- | ---------------------- | ----------------------- | -------------------------- |
| `BoxGeometry`          | `btBoxShape`           | `cuboid`                | `BoxShape`                 |
| `RoundedBoxGeometry`   | [unsupported]          | `roundCuboid`           | [unsupported]              |
| `SphereGeometry`       | `btSphereShape`        | `ball`                  | `SphereShape`              |
| `IcosahedronGeometry`  | `btSphereShape`        | `ball`                  | `SphereShape`              |
| `CylinderGeometry`     | [unsupported]          | `cylinder`              | [unsupported]              |
| `CapsuleGeometry`      | [unsupported]          | `capsule`               | [unsupported]              |
| `BufferGeometry`       | [unsupported]          | `trimesh`               | [unsupported]              |

Sources:  
`[examples/jsm/physics/AmmoPhysics.js:48-80]()`, `[examples/jsm/physics/RapierPhysics.js:12-80]()`, `[examples/jsm/physics/JoltPhysics.js:9-35]()`

### Diagram: Physics Engine Synchronization

```mermaid
graph LR
    subgraph ThreeJS["Three.js Space"]
        Mesh["Mesh / InstancedMesh"]
        Geometry["BufferGeometry"]
        UData["userData.physics (mass, restitution)"]
    end

    subgraph PhysicsEngine["Physics Engine"]
        World["Physics World (Ammo/Rapier/Jolt)"]
        Body["RigidBody"]
        Shape["Collision Shape"]
    end

    Geometry -->|"getShape()"| Shape
    UData -->|Set mass/restitution| Body
    Body -->|"Uses"| Shape
    World -->|"Steps Simulation"| Body
    Body -->|"Updates Transform"| Mesh
```

Sources:  
`[examples/jsm/physics/AmmoPhysics.js:105-155]()`, `[examples/jsm/physics/RapierPhysics.js:137-162]()`, `[examples/jsm/physics/JoltPhysics.js:123-138]()`

---

## Interactive Utilities

Three.js provides various utilities facilitating user interaction, including selection helpers, interaction groups, and a utility to incorporate DOM elements as textures within 3D scenes.

### Selection Utilities

- **SelectionBox**

  Implements 3D object selection within a rectangular screen region by constructing a frustum from two screen coordinates. Works by unprojecting rectangle corners with the camera and building six frustum planes to cull objects inside the selection.

  API: `select(startPoint, endPoint) → Array<Object3D>`

  `[examples/jsm/interactive/SelectionBox.js:43-132]()`

- **SelectionHelper**

  Visualizes the selection rectangle on screen using a floating DOM `div`. It listens to pointer events on the renderer DOM element and updates the visual rectangle accordingly.

  `[examples/jsm/interactive/SelectionHelper.js:1-100]()`

- **InteractiveGroup**

  Extends `Group` to offer an event propagation model for pointer and controller interactions, simplifying handling events on multiple interactive objects grouped logically.

  `[examples/jsm/interactive/InteractiveGroup.js:1-20]()`

### HTMLMesh: Rendering DOM Elements as 3D Textures

The `HTMLMesh` class enables rendering HTML DOM elements onto a Three.js plane mesh by converting the element into an updatable canvas texture:

- Internally uses `HTMLTexture` extending `CanvasTexture`.
- `html2canvas(dom)` clones and rasterizes the DOM tree to a Canvas.
- A `MutationObserver` watches the DOM for changes and triggers async texture updates.
- Pointer events on the mesh (e.g., `mousedown`, `mousemove`) are intercepted and dispatched back to the original DOM element mimicking DOM events for live interaction.

Typical usage involves creating a GUI or HUD in DOM and representing it in the 3D scene, compatible with VR environments.

```js
const mesh = new HTMLMesh(gui.domElement);
scene.add(mesh);
```

API key methods: `constructor(dom)`, `dispose()`, event forwarding via `dispatchDOMEvent(event)`.

Sources:  
`[examples/jsm/interactive/HTMLMesh.js:28-75]()`, `[examples/jsm/interactive/HTMLMesh.js:79-160]()`

### Diagram: DOM to 3D Event Flow through HTMLMesh

```mermaid
graph TD
    UserInput["User Input (Pointer/Mouse)"] --> Raycaster["Raycaster Intersection"]
    Raycaster --> HTMLMeshObject["HTMLMesh (Plane Mesh)"]
    HTMLMeshObject -->|dispatchDOMEvent()| HTMLTextureObject["HTMLTexture (CanvasTexture)"]
    HTMLTextureObject -->|htmlevent()| OriginalDOMElement["Original HTMLElement"]
    OriginalDOMElement -->|MutationObserver| ScheduleUpdate["Schedule update for canvas texture"]
    ScheduleUpdate --> CanvasElement["Canvas (html2canvas clone)"]
    CanvasElement -->|Update| CanvasTexture
```

Sources:  
`[examples/jsm/interactive/HTMLMesh.js:28-75]()`, `[examples/jsm/interactive/HTMLMesh.js:79-145]()`

---

## Games Examples & Spatial Queries

Three.js includes examples demonstrating full game patterns, particularly first-person controls and collision detection using spatial acceleration structures like `Octree` and primitive shapes like `Capsule`.

### Octree and Capsule Collisions

- **Octree**: Used for spatial partitioning of static triangle meshes, allowing rapid ray or capsule intersection queries against complex geometry (`worldOctree.capsuleIntersect(playerCollider)`).
- **Capsule**: Represents character bodies for collision testing against environment geometry.

In `examples/games_fps.html`, a player controller uses a `Capsule` collider tested against an `Octree` built from a loaded GLTF environment, handling sliding, gravity, floor checks, and shooting projectiles (`Sphere` colliders).

Sources:  
`[examples/games_fps.html:38-42]()`, `[examples/games_fps.html:119-122]()`, `[examples/games_fps.html:202-220]()`

---

## Decal & Interaction Patterns

Three.js also includes facilities and examples for decals — projecting textures onto arbitrary geometry surfaces to simulate layered detail such as bullet holes or stickers — and for handling spatial input interactions.

### Decal Geometry

- **DecalGeometry**

  A specialized `BufferGeometry` subclass that projects a 2D decal onto a mesh surface based on a given position, orientation, and size vector. It slices geometry and generates modified vertices and UVs fitting the decal's extent.

  `[examples/webgl_decals.html:39-80]()`

### Interaction Flow in Decal Splatter Example

In decal interaction examples:

1. Mouse or pointer 2D screen coordinates are normalized and passed to a `Raycaster`.
2. The ray intersects the target mesh, producing an intersection point and face normal.
3. At the intersection, a decal pose (`position + orientation`) is computed, with orientation aligned to the face normal.
4. `DecalGeometry` is instantiated with this pose and a size vector to produce the decal geometry.
5. The decal is rendered using a material with polygon offset enabled to prevent z-fighting over the underlying geometry.

This dynamic projection allows interactive placement of decals in the 3D view.

Sources:  
`[examples/webgl_decals.html:39-80]()`, `[examples/webgl_decals.html:178-210]()`

---

## Summary Table of Key Classes and Utilities

| Class / Module           | Purpose                            | Key API / Methods                           |
|-------------------------|----------------------------------|---------------------------------------------|
| `AmmoPhysics`            | Ammo.js physics integration       | `addScene()`, `addMesh()`, `setMeshPosition()`, `step()` |
| `RapierPhysics`          | Rapier WASM physics integration   | `addScene()`, `addMesh()`, `setMeshPosition()`, `step()` |
| `JoltPhysics`            | Jolt WASM physics integration     | `addScene()`, `addMesh()`, `setMeshPosition()`, `step()` |
| `SelectionBox`           | Frustum-based 3D selection        | `select(startPoint, endPoint)`             |
| `SelectionHelper`        | DOM selection rectangle overlay   | Visual overlay on pointer drag              |
| `InteractiveGroup`       | Container with event propagation  | Group with pointer/controller event management |
| `HTMLMesh`               | Render DOM elements as 3D textures | `constructor(dom)`, `dispose()`, events forwarding |
| `DecalGeometry`          | Project decals onto mesh surfaces | `constructor(mesh, position, orientation, size)` |
| `Octree`                 | Spatial partitioning & collisions | `capsuleIntersect()`, `rayIntersect()`      |

Sources:  
`[examples/jsm/physics/AmmoPhysics.js:17-278]()`, `[examples/jsm/physics/RapierPhysics.js:1-282]()`, `[examples/jsm/physics/JoltPhysics.js:76-270]()`, `[examples/jsm/interactive/SelectionBox.js:43-132]()`, `[examples/jsm/interactive/SelectionHelper.js:1-100]()`, `[examples/jsm/interactive/HTMLMesh.js:28-147]()`, `[examples/jsm/interactive/InteractiveGroup.js:1-20]()`, `[examples/webgl_decals.html:39-80]()`, `[examples/games_fps.html:38-42]`.

---

This concludes the detailed documentation of physics integrations, interactive utilities, game patterns, and interaction techniques in Three.js.

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/loaders/TGALoader.js
- examples/screenshots/webgl_loader_texture_tga.jpg
- src/audio/Audio.js
- src/audio/AudioAnalyser.js
- src/audio/AudioListener.js
- src/audio/PositionalAudio.js
- src/loaders/AnimationLoader.js
- src/loaders/AudioLoader.js
- src/loaders/BufferGeometryLoader.js
- src/loaders/Cache.js
- src/loaders/CompressedTextureLoader.js
- src/loaders/CubeTextureLoader.js
- src/loaders/DataTextureLoader.js
- src/loaders/FileLoader.js
- src/loaders/ImageBitmapLoader.js
- src/loaders/ImageLoader.js
- src/loaders/Loader.js
- src/loaders/LoaderUtils.js
- src/loaders/LoadingManager.js
- src/loaders/TextureLoader.js
- test/unit/src/loaders/LoaderUtils.tests.js
- test/unit/src/loaders/LoadingManager.tests.js

</details>



The Three.js Audio System provides comprehensive integration of the Web Audio API ([https://www.w3.org/TR/webaudio-1.1/](https://www.w3.org/TR/webaudio-1.1/)) to enable spatial 3D audio in scenes. It supports global (non-positional) audio, spatialized positional audio, real-time audio analysis, and audio asset loading. The system leverages Three.js’s scene graph hierarchy (`Object3D`), allowing attached audio sources to automatically update their positions and orientations in sync with the visual scene.

---

## 1. System Architecture

Central to the audio system is the `AudioListener` class (`[src/audio/AudioListener.js:14-24]()`), representing the virtual ears in the 3D world. Typically, a single `AudioListener` resides in a scene and is attached to a camera or user viewpoint.

Audio sources come in two flavors: `Audio` (`[src/audio/Audio.js:29-286]()`) for global (non-positional) playback, and `PositionalAudio` for spatialized audio sources that emit sound from specific 3D positions. Both inherit from `Object3D`, participating fully in the scene graph.

Audio nodes connect to native Web Audio API objects, forming a directed graph that routes audio data from sources through optional filters and panners to the hardware output via the listener.

### Diagram: Entity Mapping: Three.js Audio System to Web Audio API

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Listener["Virtual Ears Listener"]
        GlobalSound["Global Ambient Sound"]
        SpatialSound["Spatial 3D Sound Source"]
        Analyzer["Real-time Audio Analyzer"]
    end

    subgraph "Code_Entity_Space"
        AL["AudioListener"]
        A["Audio"]
        PA["PositionalAudio"]
        AA["AudioAnalyser"]
        AC["AudioContext.getContext()"]
        GN["GainNode"]
        PN["PannerNode"]
    end

    Listener --> AL
    GlobalSound --> A
    SpatialSound --> PA
    Analyzer --> AA

    AL -- "manages singleton" --> AC
    AL -- "creates input" --> GN
    A -- "extends Object3D" --> AL
    PA -- "extends Audio" --> A
    PA -- "creates panner" --> PN
```

Sources: [src/audio/AudioListener.js:14-24](), [src/audio/Audio.js:27-65](), [src/audio/AudioContext.js:1-40]()

---

## 2. Core Classes and Their Roles

### AudioContext

- Manages the global native audio context singleton within Three.js, lazily creating or reusing an instance of `window.AudioContext` or `window.webkitAudioContext`.
- Provides a static method `AudioContext.getContext()` to access this singleton.
- Supports external context injection with `AudioContext.setContext(value)`.

Sources: [src/audio/AudioContext.js:1-40]()

---

### AudioListener

- Extends `Object3D` (`[src/audio/AudioListener.js:24-24]()`) representing the audio listener’s position and orientation in 3D space, typically attached to the camera.
- Holds the native audio `AudioContext` instance (`[src/audio/AudioListener.js:38-41]`) and a master `GainNode` controlling output volume (`[src/audio/AudioListener.js:43-50]()`).
- An optional audio filter node can be inserted into the output path (`[src/audio/AudioListener.js:53-61]()`).
- Updates the native audio listener’s spatial parameters each frame by decomposing its world transform and applying smooth linear ramps (`[src/audio/AudioListener.js:175-214]()`).

**Key properties and methods:**

| Property / Method       | Description                                                                                  |
|------------------------|----------------------------------------------------------------------------------------------|
| `context`              | Native `AudioContext` instance managed via `AudioContext.getContext()`                     |
| `gain`                 | Global `GainNode` controlling output volume connected to `context.destination`             |
| `filter`               | Optional inserted `AudioNode` filter between gain and destination                          |
| `getInput()`           | Returns the gain node to which audio sources connect (`[src/audio/AudioListener.js:79-87]()`) |
| `setFilter(value)`     | Sets or replaces the optional audio filter node (`[src/audio/AudioListener.js:128-147]()`)  |
| `removeFilter()`       | Disconnects and removes the current filter (`[src/audio/AudioListener.js:92-108]()`)         |
| `getMasterVolume()`    | Gets the current master volume from the gain node (`[src/audio/AudioListener.js:154-158]()`) |
| `setMasterVolume(value)` | Smoothly sets the application's master volume (`[src/audio/AudioListener.js:167-173]()`)    |
| `updateMatrixWorld()`  | Updates listener spatial position and orientation in native audio context (`[src/audio/AudioListener.js:175-214]()`) |

Sources: [src/audio/AudioListener.js:14-218]()

---

### Audio

- Extends `Object3D` (`[src/audio/Audio.js:27-29]()`) as a base class for global (non-positional) audio sources.
- Uses the listener’s audio context and connects its internal `GainNode` to the listener’s input (`[src/audio/Audio.js:50-65]()`).
- Supports multiple source types: `audioName`, `mediaNode`, `mediaStreamNode`, `buffer`, and `empty` (`[src/audio/Audio.js:192-200]()`).
- Provides playback control APIs: `play()`, `pause()`, `stop()`.
- Supports audio properties: `loop`, `volume`, `detune`, `playbackRate` (`[src/audio/Audio.js:86-154]()`).
- Supports applying an array of `AudioNode` filters (`[src/audio/Audio.js:206-215]()`).

Usage sample to create and play a global audio source (`[src/audio/Audio.js:9-24]()`):
```js
const listener = new THREE.AudioListener();
camera.add(listener);
const sound = new THREE.Audio(listener);
const audioLoader = new THREE.AudioLoader();
audioLoader.load('sounds/ambient.ogg', function(buffer) {
    sound.setBuffer(buffer);
    sound.setLoop(true);
    sound.setVolume(0.5);
    sound.play();
});
```

Sources: [src/audio/Audio.js:1-282]()

---

### PositionalAudio

- Extends `Audio` to represent spatialized audio sources positioned in 3D.
- Creates a native `PannerNode` configured with panning models, inserted before the gain node.
- Updates the `PannerNode` position and orientation each frame by decomposing the world transform.
- Supports spatial parameters: reference distance, rolloff factor, max distance, distance model, and directional cones.

Sources: [src/audio/Audio.js:29-282](), [src/audio/AudioListener.js:175-214]()

---

### AudioAnalyser

- Wraps a native `AnalyserNode` to obtain frequency data from an audio source.
- Connects to an `Audio` or `PositionalAudio` output node for real-time frequency analysis and audio visualization.

Sources: [src/audio/Audio.js:220-228]()

---

### AudioLoader

- Extends Three.js `Loader` (`[src/loaders/Loader.js:8-8]()`) to load audio files via `FileLoader` (`[src/loaders/FileLoader.js:33-33]()`).
- Loads audio source files using binary array buffer responses (`[src/loaders/AudioLoader.js:50-51]()`) and decodes audio data to an `AudioBuffer` via `AudioContext.decodeAudioData` (`[src/loaders/AudioLoader.js:62-67]()`).
- Integrates with `LoadingManager` to track decoding tasks (`[src/loaders/AudioLoader.js:65-70]()`).

Usage sample (`[src/loaders/AudioLoader.js:10-19]()`):
```js
const audioListener = new THREE.AudioListener();
const ambientSound = new THREE.Audio( audioListener );

const loader = new THREE.AudioLoader();
const audioBuffer = await loader.loadAsync( 'audio/ambient_ocean.ogg' );

ambientSound.setBuffer( audioBuffer );
ambientSound.play();
```

Sources: [src/loaders/AudioLoader.js:1-105](), [src/loaders/FileLoader.js:33-68](), [src/loaders/Loader.js:8-22](), [src/audio/AudioContext.js:1-40]()

---

## 3. Audio Signal Graph Flow

The audio output routing flows through a chain of native audio nodes managed by Three.js audio objects:

### Diagram: Audio Signal Flow Covering Key Nodes

```mermaid
graph LR
    Source["Audio Source Node"]
    Filters["Audio.filters (optional)"]
    Panner["PositionalAudio.panner (if positional)"]
    Gain["Audio.gain (local volume control)"]
    Filter["AudioListener.filter (master filter)"]
    MasterGain["AudioListener.gain (master volume)"]
    Destination["AudioContext.destination (hardware output)"]

    Source --> Filters
    Filters --> Panner
    Panner --> Gain
    Gain --> Filter
    Filter --> MasterGain
    MasterGain --> Destination
```

Sources: [src/audio/Audio.js:64-65](), [src/audio/AudioListener.js:49-50]()

---

## 4. Transform and Orientation Synchronization

To provide a realistic 3D audio experience, spatial audio nodes synchronize their state with the Three.js scene graph transforms each frame (`[src/audio/AudioListener.js:175-214]()`).

- **AudioListener:**  
  In its `updateMatrixWorld()` override, the listener extracts its global position and orientation from the scene graph and updates native audio listener parameters (`positionX`, `forwardX`, `upX`, etc.) using smooth `linearRampToValueAtTime` calls (`[src/audio/AudioListener.js:191-205]()`).

- **PositionalAudio:**  
  Decomposes its world matrix and updates its native `PannerNode` position and orientation similarly.

### Diagram: Frame Update Sequence for Spatial Audio Synchronization

```mermaid
sequenceDiagram
    participant SceneGraph as "Scene Graph"
    participant AL as "AudioListener (Object3D)"
    participant PAL as "PositionalAudio (Object3D)"
    participant NativeAL as "Native AudioListener"
    participant PannerNode as "Native PannerNode"

    SceneGraph->>AL: updateMatrixWorld(force)
    AL->>NativeAL: linearRampToValueAtTime(position, orientation)

    SceneGraph->>PAL: updateMatrixWorld(force)
    PAL->>PannerNode: linearRampToValueAtTime(position, orientation)
```

Sources: [src/audio/AudioListener.js:175-214]()

---

## 5. Summary Table of Audio System Classes

| Class             | Description                                   | Major Features                            | Typical Use Case                                  |
|-------------------|-----------------------------------------------|------------------------------------------|--------------------------------------------------|
| `AudioContext`    | Global audio context singleton                | Manage native AudioContext reuse          | Underlying audio context management               |
| `AudioListener`   | Virtual listener acting as "ears"             | Position/orientation sync, Master gain, filter support | Attached to camera or user viewpoint               |
| `Audio`           | Non-positional (global) audio source          | Buffer source, media/microphone streams, gain, playback control | Ambient music, UI sounds                            |
| `PositionalAudio` | Spatial 3D audio source                        | 3D panning, distance models, directional cones | Attached to moving objects for spatial sound     |
| `AudioAnalyser`   | Real-time frequency analysis                   | FFT spectrum data, average frequency      | Visualizers, audio-driven effects                  |
| `AudioLoader`     | Loader for audio files                         | Fetch & decode audio into `AudioBuffer`  | Loading audio assets from server or local filesystem |

Sources: [src/audio/AudioListener.js:24-218](), [src/audio/Audio.js:29-286](), [src/loaders/AudioLoader.js:23-105](), [src/audio/AudioContext.js:1-40]()

---

# Page: Developer Tools

# Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/css/main.css
- editor/index.html
- editor/js/Config.js
- editor/js/Editor.js
- editor/js/EditorControls.js
- editor/js/Menubar.Add.js
- editor/js/Menubar.Edit.js
- editor/js/Menubar.File.js
- editor/js/Menubar.Render.js
- editor/js/Sidebar.Geometry.BufferGeometry.js
- editor/js/Sidebar.Geometry.CapsuleGeometry.js
- editor/js/Sidebar.Geometry.js
- editor/js/Sidebar.Material.js
- editor/js/Sidebar.Object.js
- editor/js/Sidebar.Project.Renderer.js
- editor/js/Sidebar.Project.Resources.js
- editor/js/Sidebar.Project.js
- editor/js/Sidebar.Properties.js
- editor/js/Sidebar.Scene.js
- editor/js/Sidebar.Settings.Shortcuts.js
- editor/js/Sidebar.Settings.js
- editor/js/Sidebar.js
- editor/js/Strings.js
- editor/js/TextureParametersDialog.js
- editor/js/Viewport.Controls.js
- editor/js/Viewport.Pathtracer.js
- editor/js/Viewport.ViewHelper.js
- editor/js/Viewport.js
- editor/js/commands/Commands.js
- editor/js/commands/SetShadowValueCommand.js
- editor/js/commands/SetTextureParametersCommand.js
- editor/js/libs/app.js
- editor/js/libs/ui.js
- editor/js/libs/ui.three.js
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



Three.js provides a comprehensive suite of development tools to assist developers in creating, visualizing, testing, and documenting 3D web applications. This wiki page offers a high-level overview of the primary developer tools: the Visual Editor Application, Examples Browser and Testing Infrastructure, the Documentation System, TSL Transpiler & Inspector tools, and the Chrome DevTools Extension.

For foundational references, see the [Build System & Distribution](#1.1) for build details and [Rendering Architecture](#3) for core rendering subsystems that underpin many developer tools.

---

## Overview

The Three.js developer ecosystem supports the entire development lifecycle: from scene composition through validation and documentation. Below is an overview of key components with their purpose and entry points:

| Tool                          | Purpose                                                               | Entry Point                                 | Key Technologies / Concepts                              |
|-------------------------------|-----------------------------------------------------------------------|---------------------------------------------|----------------------------------------------------------|
| **Visual Editor Application**  | Interactive 3D scene builder with import/export, undo/redo, property editing, scripting, and persistence | `editor/index.html` [editor/index.html:1-115]() | Signal-based event system, Command pattern, CodeMirror, IndexedDB  |
| **Examples Browser & Testing Infrastructure** | Gallery of live examples organized with metadata, used also for automated visual regression testing | `examples/index.html` [examples/index.html:1-130]() | JSON manifests (`files.json`, `tags.json`), iframe sandbox, Puppeteer, GitHub Actions CI  |
| **Documentation System**       | API reference and conceptual manual with multilingual support and search | `docs/index.html` [docs/index.html:1-15]() | Static HTML UI, JSON search index, manual in multiple languages  |
| **TSL Transpiler & Inspector** | Shader transpiler for Three.js Shader Language and renderer profiling/debugging UI | `build/three.tsl.js` and inspector UI       | GLSL/WGSL decoding, ShaderToy parsing, Linker, RendererInspector  |
| **Chrome DevTools Extension** | Browser extension for real-time scene graph visualization and renderer inspection | `devtools/` directory                        | Background/content scripts, bridge, DevTools panel UI     |

Sources: [editor/index.html:1-115](), [examples/index.html:1-130](), [docs/index.html:1-15]()

---

## Architecture Overview

The following diagram illustrates the major developer tool components and their relationships to the Three.js core and each other. It bridges between natural language system names and concrete code entities.

### Developer Tools Ecosystem

```mermaid
graph TB
    subgraph "Visual_Editor_(editor/)"
        IE["editor/index.html App Bootstrap"]
        ED["Editor (editor/js/Editor.js)"]
        VP["Viewport (editor/js/Viewport.js)"]
        SB["Sidebar (editor/js/Sidebar.js)"]
        HS["History (editor/js/History.js)"]
        ST["Storage (editor/js/Storage.js)"]
        LD["Loader (editor/js/Loader.js)"]
    end
    
    subgraph "Examples_&_Testing"
        FJ["files.json Example Manifest"]
        TJ["tags.json Metadata Tags"]
        EX["examples/index.html Examples Browser UI"]
    end

    subgraph "Documentation_System"
        DX["docs/index.html API Browser UI"]
        MN["manual/ Conceptual Manual"]
    end

    subgraph "TSL_&_Inspector"
        TSL["build/three.tsl.js Shader Language Tools"]
        INS["RendererInspector UI"]
    end

    subgraph "Browser_Extension"
        DEV["devtools/ Chrome Extension"]
    end

    IE --> ED
    ED --> VP
    ED --> SB
    ED --> HS
    ED --> ST
    ED --> LD

    EX --> FJ
    EX --> TJ

    DX --> MN
```

Sources: [editor/index.html:60-115](), [editor/js/Editor.js:104-110](), [examples/index.html:73-74](), [docs/index.html:22-26]()

---

## Visual Editor Application

The Three.js Editor is a fully interactive browser app designed for visually building and editing 3D scenes. It supports workflows including scene composition, material and geometry editing, scripting, undo/redo, and persistent storage.

- **UI Components**: Core UI parts include:
  - `Viewport` — 3D canvas rendering and interactive control [editor/js/Viewport.js:24-150]()  
  - `Sidebar` — Property panels for objects, geometry, materials, scripts [editor/js/Sidebar.Material.js:16-178]()  
  - `Menubar` and `Toolbar` — File operations and editing tools [editor/js/Menubar.File.js:4-256]()  
- **Event System**: Uses a centralized signal/event pattern to decouple components. The `Editor` class maintains a `signals` registry for all app-wide events [editor/js/Editor.js:20-102]().
- **Command Pattern & History**: User actions modify state through command objects (e.g., `SetPositionCommand`, `SetMaterialCommand`) enabling reliable undo/redo functionality managed by a `History` class [editor/js/Editor.js:105](), [editor/js/Viewport.js:110-145]().
- **Persistence**: Scene state is serialized to and from IndexedDB via a `Storage` module to maintain work across browser sessions [editor/index.html:140-211]().
  
For full technical details and architecture, see the dedicated [Visual Editor Application](#7.1) child page.

**Core Editor Object Model**

```mermaid
graph TB
    ED["Editor (editor/js/Editor.js)"]
    SIG["signals: SignalRegistry (signals.Signal)"]
    HIS["history: _History (editor/js/History.js)"]
    SCN["scene: THREE.Scene"]
    CAM["camera: THREE.PerspectiveCamera"]
    SEL["selector: Selector (editor/js/Selector.js)"]
    GEO["geometries: Object<uuid, BufferGeometry>"]
    MAT["materials: Object<uuid, Material>"]
    SCR["scripts: Object<uuid, Script[]>"]
    LOADER["loader: Loader (editor/js/Loader.js)"]
    STORAGE["storage: _Storage (editor/js/Storage.js)"]

    ED --> SIG
    ED --> HIS
    ED --> SCN
    ED --> CAM
    ED --> SEL
    ED --> GEO
    ED --> MAT
    ED --> SCR
    ED --> LOADER
    ED --> STORAGE
```

Sources: [editor/js/Editor.js:16-144](), [editor/js/Viewport.js:24-45](), [editor/index.html:60-115](), [editor/js/Menubar.File.js:4-100]()

---

## Examples & Testing Infrastructure

Three.js maintains a substantial collection of examples, serving as both a live demo browser and an automated testing suite.

- **Examples Browser**: Hosted at `examples/index.html`, it loads example metadata from `files.json` and tags from `tags.json` for filtering [examples/files.json:1-10](), [examples/tags.json:1-20](). The examples run in an isolated iframe allowing safe rendering with proper permissions, including XR features.

- **End-to-End Testing**: Visual regression tests use Puppeteer to load examples, capture screenshots, and compare to reference images. Tests run headlessly in CI with parallelization and handle WebGPU-exclusive examples conditionally [test/e2e/puppeteer.js:1-247]().

- **CI Integration**: Testing is integrated with GitHub Actions workflows for automated validation of PRs and main branch stability [test/e2e/puppeteer.js:95-205]().

For a deep dive into example organization, tagging, and testing, see [Examples & Testing Infrastructure](#7.2).

Sources: [examples/files.json:1-10](), [examples/tags.json:1-20](), [test/e2e/puppeteer.js:1-247]()

---

## Documentation System

The Three.js documentation system provides both an API reference and a conceptual manual, optimized for discoverability and ease of use.

- **API Browser**: The entry point `docs/index.html` exposes categories and classes through a searchable UI [docs/index.html:1-15]().

- **Manual**: A conceptual manual with tutorials and explanations is linked from the API browser and supports multiple languages with search indexing.

For the architecture of the documentation system and its tooling, see [Documentation System](#7.3).

Sources: [docs/index.html:1-15]()

---

## TSL Transpiler & Inspector

TSL (Three.js Shader Language) is a node-based shading system designed to target modern APIs. The developer toolchain includes:

- **TSL Transpiler**: Compiles TSL nodes and shader graphs into GLSL and WGSL code suitable for the Three.js backend, located in `build/three.tsl.js` [test/e2e/puppeteer.js:243-247]().

- **Renderer Inspector**: A profiling and debugging tool providing deep insight into the renderer’s inner workings, shader performance, and resource bindings.

For comprehensive details, see the [TSL Transpiler & Inspector](#7.4) child page.

Sources: [test/e2e/puppeteer.js:243-247]()

---

## Chrome DevTools Extension

The Three.js Chrome DevTools extension integrates Three.js debugging capabilities directly into the browser.

- **Detection**: It hooks into pages running Three.js by detecting `window.__THREE_DEVTOOLS__` presence in the target page’s context [editor/index.html:80-85]().

- **Features**: The extension panel visualizes the scene graph hierarchy, inspects renderer state, material parameters, and light sources in real-time.

For installation, usage, and internal architecture details, see [Chrome DevTools Extension](#7.5).

Sources: [editor/index.html:80-85]()

---

## Child Pages for Details

For in-depth technical documentation on specific developer tools, see the dedicated child pages:

- [Visual Editor Application](#7.1) — Full architecture of the editor app including UI components, signals, commands, and persistence.
- [Examples & Testing Infrastructure](#7.2) — Organization of examples, tagging, Puppeteer E2E testing, CI workflows.
- [Documentation System](#7.3) — Structure of the API browser, manual, multi-language support, and search.
- [TSL Transpiler & Inspector](#7.4) — Details on TSL shader graph compilation and renderer profiling.
- [Chrome DevTools Extension](#7.5) — Internal architecture and usage instructions for the extension.

Sources: [editor/js/Editor.js:1-144](), [test/e2e/puppeteer.js:1-247](), [docs/index.html:1-15]()

---

This overview equips developers with a map of the robust toolset Three.js provides to simplify and accelerate 3D web development. Each tool encapsulates powerful functionality and integrates tightly with the core library for seamless workflows.

---

# Page: Visual Editor Application

# Visual Editor Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/css/main.css
- editor/index.html
- editor/js/Animation.js
- editor/js/AnimationResizer.js
- editor/js/Config.js
- editor/js/Editor.js
- editor/js/EditorControls.js
- editor/js/History.js
- editor/js/Loader.js
- editor/js/Menubar.Add.js
- editor/js/Menubar.Edit.js
- editor/js/Menubar.File.js
- editor/js/Menubar.Render.js
- editor/js/Menubar.View.js
- editor/js/Menubar.js
- editor/js/Player.js
- editor/js/Resizer.js
- editor/js/Sidebar.Geometry.BufferGeometry.js
- editor/js/Sidebar.Geometry.CapsuleGeometry.js
- editor/js/Sidebar.Geometry.js
- editor/js/Sidebar.Material.js
- editor/js/Sidebar.Object.js
- editor/js/Sidebar.Project.App.js
- editor/js/Sidebar.Project.Renderer.js
- editor/js/Sidebar.Project.Resources.js
- editor/js/Sidebar.Project.js
- editor/js/Sidebar.Properties.js
- editor/js/Sidebar.Scene.js
- editor/js/Sidebar.Script.js
- editor/js/Sidebar.Settings.History.js
- editor/js/Sidebar.Settings.Shortcuts.js
- editor/js/Sidebar.Settings.js
- editor/js/Sidebar.js
- editor/js/Strings.js
- editor/js/TextureParametersDialog.js
- editor/js/Toolbar.js
- editor/js/Viewport.Controls.js
- editor/js/Viewport.Info.js
- editor/js/Viewport.Pathtracer.js
- editor/js/Viewport.ViewHelper.js
- editor/js/Viewport.XR.js
- editor/js/Viewport.js
- editor/js/commands/Commands.js
- editor/js/commands/SetSceneCommand.js
- editor/js/commands/SetShadowValueCommand.js
- editor/js/commands/SetTextureParametersCommand.js
- editor/js/libs/app.js
- editor/js/libs/app/index.html
- editor/js/libs/ui.js
- editor/js/libs/ui.three.js
- examples/jsm/helpers/AnimationPathHelper.js
- examples/jsm/loaders/3DMLoader.js
- examples/jsm/loaders/USDLoader.js
- examples/jsm/loaders/usd/USDAParser.js
- examples/jsm/loaders/usd/USDCParser.js
- examples/jsm/loaders/usd/USDComposer.js
- examples/models/3dm/Rhino_Logo.3dm
- examples/screenshots/webgl_loader_3dm.jpg
- examples/screenshots/webgl_multiple_views.jpg
- examples/screenshots/webxr_vr_teleport.jpg
- examples/webgl_loader_3dm.html
- examples/webxr_vr_teleport.html
- test/unit/addons/loaders/USDLoader.tests.js

</details>



The Three.js editor (`editor/`) is a complex web-based visual scene editor for creating, modifying, and exporting Three.js 3D scenes interactively. This page presents a comprehensive technical overview of the editor's architecture, focusing on key UI components, the signal-based event system, the command pattern implementation for undo/redo, material and geometry editing panels, scripting support, and the persistence mechanisms leveraging IndexedDB.

The documentation covers component initialization, core state management, event propagation, viewport rendering and interaction, file loading, UI construction, command execution, script editing, runtime playing, and session persistence.

---

## Application Bootstrap & UI Layout

The editor's starting point is the `editor/index.html` file, where all primary components are instantiated and attached to the document body as DOM nodes [editor/index.html:81-114]().

### Component Initialization

| Variable | Class / Module | Description |
| -------- | -------------- | ----------- |
| `editor` | `Editor` ([editor/js/Editor.js:16-144]()) | Centralized application state manager, orchestrates scene, selection, signals, history, and storage. |
| `viewport` | `Viewport(editor)` ([editor/js/Viewport.js:25-36]()) | 3D canvas rendering, orbit controls, transform gizmos, selection handling, and WebXR support. |
| `toolbar` | `Toolbar(editor)` ([editor/index.html:91-92]()) | Toolbar panel providing transform mode buttons and viewport shading toggles. |
| `script` | `Script(editor)` ([editor/js/Script.js]()) | Script editor panel embedding CodeMirror with JS/GLSL syntax and event hook editing. |
| `player` | `Player(editor)` ([editor/js/Player.js]()) | Runtime scene playback component driven by exported app JSON specifications. |
| `sidebar` | `Sidebar(editor)` ([editor/js/Sidebar.js]()) | Property inspector area with tabbed panels: Scene, Object, Geometry, Material, Project. |
| `menubar` | `Menubar(editor)` ([editor/js/Menubar.js]()) | Top menu bar for file, edit, add, view, render, and help operations. |
| `resizer` | `Resizer(editor)` ([editor/js/Resizer.js]()) | Draggable divider enabling dynamic layout resizing between viewport and sidebar. |
| `animation` | `Animation(editor)` ([editor/js/Animation.js]()) | Animation timeline panel for clip editing and playback controls. |

This startup sequence also initializes storage (`editor.storage.init()`) which triggers asynchronous restoration of the persisted scene state or sets default environment parameters if none found [editor/index.html:140-155]().

Sources: [editor/index.html:81-114](), [editor/index.html:140-155]()

---

## Core State Management - `Editor` Class

The `Editor` class ([editor/js/Editor.js:16-144]()) is the heart of the editor's runtime state management. It aggregates scene data, object mappings, material references, UI signals, input selectors, history stacks, and storage handlers.

### Key Properties

| Property | Type | Role |
| -------- | ---- | ---- |
| `scene` | `THREE.Scene` | Root of the 3D object graph that users manipulate. |
| `sceneHelpers` | `THREE.Scene` | Holds editor-only visual helpers like grids, bounding boxes, and gizmos. |
| `camera` | `THREE.Camera` | Default camera and viewport camera. |
| `signals` | `signals.Signal` instances | Decoupled event dispatch system for editor-wide notifications. |
| `history` | `History` instance | Command history manager for undo/redo functionality. |
| `storage` | `Storage` instance | Abstraction over IndexedDB for persistent storage of editor state. |
| `selector` | `Selector` instance | Handles object selection and raycasting logic. |
| `selected` | `THREE.Object3D` or `null` | Currently selected object or `null`. |
| `geometries`, `materials`, `textures`, `scripts` | Maps keyed by UUID | Object caches for editor scene resources. |
| `materialsRefCounter` | `Map` | Tracks usage counts of materials in the scene graph. |

### Scene Graph Manipulation

- `addObject(object, parent, index)`: Recursively traverses all descendants. Registers geometries via `addGeometry()`, materials via `addMaterial()`, and cameras/helpers. Adds to the scene root or specified parent and dispatches `objectAdded` and `sceneGraphChanged` signals [editor/js/Editor.js:180-208]().
- `removeObject(object)`: Handles cleanup for helpers, cameras, and material usage counts before removing the object from the scene. Dispatches `objectRemoved` and `sceneGraphChanged` [editor/js/Editor.js:217-237]().

### Signal Hub

The editor maintains a rich signaling system where UI components and internal logic communicate in a loosely-coupled fashion. Signals include selection changes, object transformations, material updates, script edits, scene graph mutations, and history changes.

Sources: [editor/js/Editor.js:16-144](), [editor/js/Editor.js:180-237]()

---

## Signal-Based Event System

Editor components observe various signals for state synchronization, UI updates, and reactive logic. The signals are encapsulated in `editor.signals` and are instances of `signals.Signal`, a pub-sub implementation.

### Key Signals Table

| Signal | Description |
|--------|-------------|
| `objectSelected` | Emitted when the selected object changes, typically from Outliner or Viewport interaction [editor/js/Editor.js:63](). |
| `objectChanged` | Fired after modifications to object properties (transform, visibility, etc.) occur [editor/js/Editor.js:67](). |
| `sceneGraphChanged` | Triggered when nodes are added, removed, or reordered in the scene graph [editor/js/Editor.js:55](). |
| `materialChanged` | Broadcast when material properties are altered through the UI panels [editor/js/Editor.js:77](). |
| `scriptChanged` | Propagated upon script text edits in the Script editor panel [editor/js/Editor.js:81](). |
| `historyChanged` | Indicates undo/redo stack updates after command executions [editor/js/Editor.js:88](). |

### Signal Flow during Object Transformation

```mermaid
flowchart TD
    User["User manipulates an object in Viewport"] --> TC["TransformControls (editor/js/Viewport.js:78-150)"]
    TC --> SIG1["editor.signals.objectChanged (editor/js/Editor.js:67)"]
    SIG1 --> STOR["editor.storage autosave triggered (editor/index.html:168-210)"]
    TC --> CU["mouseUp event triggers command creation"]
    CU --> CMD["SetPositionCommand / SetRotationCommand / SetScaleCommand"]
    CMD --> EXEC["editor.execute(command) (editor/js/Editor.js)"]
    EXEC --> HIST["History stack push (editor/js/History.js)"]
    HIST --> SIG2["editor.signals.historyChanged (editor/js/Editor.js:88)"]
```
Sources: [editor/js/Editor.js:20-102](), [editor/js/Viewport.js:78-150](), [editor/index.html:168-210]()

---

## Viewport Subsystem - Rendering & Interaction

The `Viewport` module ([editor/js/Viewport.js:25-36]()) provides a fully interactive 3D canvas serving as the main user visual interface.

### Responsibilities

- **Rendering Context**: Encapsulates a WebGL or WebGPU context rendering the scene.
- **Camera Control**: Maintains cameras and handles aspect ratio updates for viewport resizing.
- **Transform Gizmos**: Uses `TransformControls` for object translation, rotation, and scaling interaction. Tracks initial object states on mouse down and commits commands on mouse up for undo/redo [editor/js/Viewport.js:78-150]().
- **Selection Raycasting**: Uses `Selector` for pointer intersection tests for object selection.
- **Scene Helpers**: Displays grids, bounding boxes, and other visualization aids.
- **XR Support**: Manages immersive VR/AR sessions through the `Viewport.XR` extension [editor/js/Viewport.js:156]().
- **Pathtracing**: Supports pathtracer integration for realistic rendering [editor/js/Viewport.js:23]().

### Key Classes and Functions

- `TransformControls`: Attached to the editor's active camera; emits events for interaction lifecycle (`mouseDown`, `objectChange`, `mouseUp`) [editor/js/Viewport.js:78-150]().
- On `mouseUp`, the `Viewport` builds one or multiple commands (`SetPositionCommand`, `SetRotationCommand`, `SetScaleCommand`, or `MultiCmdsCommand`) capturing transform changes since `mouseDown` and executes them via `editor.execute()` to ensure undo stack integration [editor/js/Viewport.js:105-146]().
- The viewport listens to DOM mouse and touch events to trigger selection and camera control updates [editor/js/Viewport.js:201-252]().

Sources: [editor/js/Viewport.js:25-156](), [editor/js/Viewport.js:201-252]()

---

## File Import & Loader Pipeline

The `Loader` class ([editor/js/Loader.js:14-160]()) supports importing external assets to augment the scene. This includes drag-and-drop file lists and single file selection.

### Loading Process Overview

- `loadItemList(items)`: Accepts a raw `DataTransferItemList` from drag-and-drop events, extracting files and mapping their URLs [editor/js/Loader.js:20-28]().
- `loadFiles(files, filesMap)`: Normalizes asset paths, builds a `LoadingManager` with a custom `setURLModifier` for resolving dependent assets using blob URLs [editor/js/Loader.js:30-148]().
- `loadFile(file)`: Detects file type by extension and delegates to specific loader implementations, e.g., `Rhino3dmLoader`, `TDSLoader`, `ThreeMFLoader`, `AMFLoader`, etc [editor/js/Loader.js:161-271]().
- Each loaded object is wrapped in an `AddObjectCommand` and executed on the editor, ensuring integration into the undo/redo history [editor/js/Loader.js:194]().

### File Loading Flow Diagram

```mermaid
flowchart TD
    Drop["User drops files"] --> LoadItemList["Loader.loadItemList (editor/js/Loader.js:20)"]
    LoadItemList --> FilesMap["LoaderUtils.getFilesFromItemList (editor/js/LoaderUtils.js)"]
    FilesMap --> LoadingMgr["THREE.LoadingManager (editor/js/Loader.js:132)"]
    LoadingMgr --> URLMod["setURLModifier resolves asset URLs"]
    UserFiles["Files array"] --> LoadFiles["Loader.loadFiles (editor/js/Loader.js:30)"]
    LoadFiles --> LoadFile["Loader.loadFile (editor/js/Loader.js:161)"]
    LoadFile --> CmdExec["editor.execute(AddObjectCommand)"]
```
Sources: [editor/js/Loader.js:14-160]()

---

## UI Framework and Sidebar Panels

### UI Framework

The editor UI employs a lightweight custom UI framework defined in `editor/js/libs/ui.js` [editor/js/libs/ui.js:1-383](), built on top of native DOM elements. Core classes include:

- `UIElement`: Base wrapper managing a DOM element with support for adding/removing child UIElements, styling, classes, IDs, and event listeners [editor/js/libs/ui.js:1-163]().
- `UIPanel`, `UIRow`, `UIText`, `UIInput`, `UISelect`, `UITextArea`, etc., provide specialized UI widgets for layout and user interaction [editor/js/libs/ui.js:206-383]().

This abstraction simplifies creating the complex, responsive UI needed for editor tabs and property panels.

### Sidebar (`Sidebar.js`)

The `Sidebar` is the docked tabbed panel housing collapsible inspector panels for scene and object properties [editor/js/Sidebar.js]().

Included inspector panels:

| Panel | Description | Example File |
|-------|-------------|--------------|
| Scene | Displays the scene hierarchy outliner; controls background color, textures, environment maps; manages fog and lighting settings. | [editor/js/Sidebar.Scene.js:6-244]() |
| Object | Property editing for Object3D transformations, hierarchy, visibility, frustum culling, render order, and userdata. | [editor/js/Sidebar.Object.js]() |
| Geometry | Customizes procedural geometries like BoxGeometry, SphereGeometry, TubeGeometry, etc. Allows vertex normal computations and name editing. | [editor/js/Sidebar.Geometry.js]() |
| Material | Material editor managing material slots, dynamic property panels based on material type (e.g., MeshStandardMaterial, ShaderMaterial). Supports color, numeric, boolean, range, texture map properties, and shader program editing. | [editor/js/Sidebar.Material.js:16-178]() |
| Script | Script inspector allowing editing of attached JavaScript or GLSL scripts per object. Enables syntax highlighting and validation powered by CodeMirror. | [editor/js/Sidebar.Script.js]() |
| Project | Shows project-level settings including renderer options, app configuration, resources overview. | [editor/js/Sidebar.Project.js]() |

### Example: Material Sidebar Structure

The `SidebarMaterial` class builds a dynamic UI panel for the current material, including:

- Material slot selector (for multi-material Mesh) [editor/js/Sidebar.Material.js:32-40]().
- Material class/type dropdown [editor/js/Sidebar.Material.js:44-50]().
- UUID with renaming [editor/js/Sidebar.Material.js:54-68]().
- Editable name [editor/js/Sidebar.Material.js:72-82]().
- Shader program editor tabs [editor/js/Sidebar.Material.js:86]().
- Color pickers for standard color properties like `color`, `emissive`, `specular` [editor/js/Sidebar.Material.js:91-107]().
- Numeric sliders for roughness, metalness, clearcoat, ior, transmission, and more [editor/js/Sidebar.Material.js:114-177]().
- Map textures selectors with thumbnail previews.

All changes are committed through command pattern classes such as `SetMaterialValueCommand` to ensure history tracking [editor/js/Sidebar.Material.js:73-76]().

Sources: [editor/js/libs/ui.js:1-383](), [editor/js/Sidebar.Scene.js:6-244](), [editor/js/Sidebar.Material.js:16-178]()

---

## Command Pattern for Undo/Redo

The editor leverages the Command pattern to serialize user actions into discrete reversible commands tracked by the `History` class ([editor/js/History.js]()).

### Command Life Cycle

- Command classes implement `execute()`, `undo()`, and optionally `redo()` interfaces.
- Examples include `SetPositionCommand`, `SetRotationCommand`, `SetMaterialValueCommand`, `AddObjectCommand`, `RemoveObjectCommand`, etc [editor/js/Viewport.js:16-19](), [editor/js/Loader.js:5-6](), [editor/js/Sidebar.Material.js:5-6]().
- Commands are created typically upon user input completion, such as releasing a mouse button after transform manipulation in the viewport [editor/js/Viewport.js:105-146]().
- The editor's `execute(cmd)` method invokes command execution and pushes the command onto the `History` stack, enabling multi-level undo/redo.
- Commands dispatch `historyChanged` signals after mutations for UI updates [editor/js/Editor.js:88]().

### Integration Example: TransformControls Commit

- On `TransformControls.mouseUp` event, differential comparison between initial and current states produces a list of commands (position, rotation, scale) [editor/js/Viewport.js:105-146]().
- If multiple changes occurred, a `MultiCmdsCommand` bundles them [editor/js/Viewport.js:19](), [editor/js/Viewport.js:140-144]().
- This command is then passed to `editor.execute()` [editor/js/Viewport.js:138](), which forwards to history.

Sources: [editor/js/History.js](), [editor/js/Viewport.js:78-150](), [editor/js/Editor.js:88]()

---

## Script Editor and Runtime Player

### Script Editor

- The `Script` panel facilitates editing per-object event scripts in JavaScript or GLSL.
- It embeds the CodeMirror editor ([editor/index.html:31-36]()) and integrates syntax parsing tools like Esprima ([editor/index.html:37]()) and Acorn.
- The editor supports error highlighting and interactive palettes for script APIs.
- Script changes dispatch `scriptChanged` signals to synchronize with engine execution [editor/js/Editor.js:81]().

### Runtime Player

- The `Player` panel hosts a runtime playback environment for running the current scene exported as a self-contained app JSON.
- Separation ensures editing and playback states do not interfere.
- Provides controls to start/stop simulation with event hooks into editor signals [editor/js/Editor.js:28-29]().

Sources: [editor/js/Script.js](), [editor/js/Player.js](), [editor/index.html:31-57]()

---

## IndexedDB Persistence & Autosaving

### Configuration Storage

- User preferences such as UI language, autosave toggle, and viewport settings are persisted via `Config` module using browser `localStorage` [editor/js/Config.js]().

### Scene & Resource Persistence

- The editor's `Storage` class (`_Storage`) abstracts over IndexedDB for persistent storage of the entire scene graph, materials, geometries, scripts, and editor history [editor/js/Storage.js]().
- On editor state changes (`geometryChanged`, `objectChanged`, `materialChanged`, `scriptChanged`), debounced autosave routines serialize current JSON state to IndexedDB asynchronously [editor/index.html:170-210]().
- Signals like `savingStarted` and `savingFinished` help UI provide save progress feedback [editor/index.html:182](), [editor/index.html:188]().

### Service Worker

- A service worker script (`sw.js`) unregisters itself and clears any cached assets immediately on activation, ensuring fresh session data loading upon update [editor/sw.js:1-17]().

Sources: [editor/js/Config.js](), [editor/js/Editor.js:107](), [editor/index.html:168-210](), [editor/sw.js:1-17]()

---

# Architecture Diagrams

### Editor System to Code Entities Mapping

```mermaid
graph TD
    EditorApp["Editor Application"] --> EditorClass["Editor (editor/js/Editor.js)"]
    EditorClass --> Signals["Signals (editor.signals)"]
    EditorClass --> History["History Stack (editor/js/History.js)"]
    EditorClass --> Storage["Storage (IndexedDB, editor/js/Storage.js)"]
    EditorClass --> Loader["Loader (editor/js/Loader.js)"]
    EditorClass --> Selector["Selector (editor/js/Selector.js)"]
    EditorClass --> Scene["THREE.Scene Graph"]

    EditorApp --> ViewportUI["Viewport (editor/js/Viewport.js)"]
    EditorApp --> SidebarUI["Sidebar (editor/js/Sidebar.js)"]
    EditorApp --> MenubarUI["Menubar (editor/js/Menubar.js)"]
    EditorApp --> ToolbarUI["Toolbar (editor/js/Toolbar.js)"]
    EditorApp --> ScriptEditor["Script (editor/js/Script.js)"]
    EditorApp --> PlayerRuntime["Player (editor/js/Player.js)"]
```
Sources: Multiple editor JS files as cited above

---

### Signal Flow from UI to Command Execution

```mermaid
flowchart TD
    UserInput["User manipulates UI (e.g., transform gizmo)"] --> SignalDispatch["TransformControls emits 'objectChange' signal"]
    SignalDispatch --> CommandCreation["Detect property changes on mouseUp"]
    CommandCreation --> CmdClasses["Create SetPosition/SetRotation/SetScaleCommand"]
    CmdClasses --> EditorExec["Call editor.execute(command)"]
    EditorExec --> HistoryStack["Push command to History stack"]
    HistoryStack --> SignalUpdate["Dispatch 'historyChanged' and 'objectChanged' signals"]
    SignalUpdate --> UIUpdate["Sidebar, Viewport, Toolbar update accordingly"]
    HistoryStack --> UndoRedo["Enables Undo/Redo via History"]
```
Sources: [editor/js/Viewport.js:78-150](), [editor/js/Editor.js:88](), [editor/js/History.js]()

---

# Summary

The Three.js editor is architected as a modular, event-driven single-page application. At its core, the `Editor` class manages mutable scene state and resource registries while broadcasting change notifications via an elaborate signal system. The viewport provides interactive 3D rendering with manipulable transform controls linked to command classes for undo/redo management.

The UI utilizes a custom lightweight DOM abstraction layered with tabbed sidebars for scene, object, geometry, material, and scripting inspectors. A dedicated loader handles drag-and-drop import of assets with intelligent dependency resolution.

Persistence is robustly handled through IndexedDB for scene storage, complemented by a script editor powered by CodeMirror and runtime player for simulation playback.

This structured architecture enables complex editing workflows and extensibility within a clean MVC-like separation, promoting maintainability and enhanced user experience.

---

# References

- [editor/index.html:15-114]()
- [editor/index.html:140-210]()
- [editor/js/Editor.js:16-144]()
- [editor/js/Editor.js:180-237]()
- [editor/js/Viewport.js:25-156]()
- [editor/js/Loader.js:14-160]()
- [editor/js/libs/ui.js:1-383]()
- [editor/js/Sidebar.Scene.js:6-244]()
- [editor/js/Sidebar.Material.js:16-178]()
- [editor/js/History.js]()
- [editor/js/Script.js]()
- [editor/js/Player.js]()
- [editor/js/Config.js]()
- [editor/sw.js:1-17]()

---

# Page: Examples & Testing Infrastructure

# Examples & Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/codeql-config.yml
- .github/renovate.json
- .github/workflows/ci.yml
- .github/workflows/codeql-code-scanning.yml
- .github/workflows/protected-folders.yml
- .github/workflows/read-size.yml
- .github/workflows/report-size.yml
- .gitignore
- eslint.config.js
- examples/files.json
- examples/jsm/Addons.js
- examples/jsm/libs/mikktspace.README.md
- examples/jsm/libs/mikktspace.module.js
- examples/jsm/misc/SculptGL.LICENSE.txt
- examples/jsm/misc/Sculptor.js
- examples/jsm/misc/SculptorMesh.js
- examples/jsm/misc/SculptorTools.js
- examples/jsm/misc/SculptorUtils.js
- examples/jsm/utils/BufferGeometryUtils.js
- examples/jsm/utils/ColorUtils.js
- examples/screenshots/webgl_sculpt.jpg
- examples/screenshots/webgpu_renderer_pathtracer.jpg
- examples/screenshots/webgpu_sculpt.jpg
- examples/screenshots/webxr_xr_sculpt.jpg
- examples/tags.json
- examples/webgl_sculpt.html
- examples/webgpu_renderer_pathtracer.html
- src/nodes/accessors/StorageTextureNode.js
- src/nodes/gpgpu/AtomicFunctionNode.js
- src/nodes/gpgpu/BarrierNode.js
- src/nodes/gpgpu/ComputeBuiltinNode.js
- src/nodes/gpgpu/ComputeNode.js
- src/nodes/gpgpu/SubgroupFunctionNode.js
- src/nodes/gpgpu/WorkgroupInfoNode.js
- src/nodes/math/MathUtils.js
- test/e2e/puppeteer.js
- test/rollup.treeshake.config.js
- test/treeshake/index.webgpu.nodes.js
- test/treeshake/index.webgpu.tsl.js
- test/treeshake/utils/format-diff.js
- test/treeshake/utils/format-size.js
- test/treeshake/utils/formatBytes.js
- test/unit/README.md
- test/unit/UnitTests.html
- test/unit/UnitTestsAddons.html
- test/unit/addons/curves/NURBSCurve.tests.js
- test/unit/addons/exporters/USDZExporter.tests.js
- test/unit/addons/loaders/FBXLoader.tests.js
- test/unit/addons/math/ColorSpaces.tests.js
- test/unit/addons/tsl/GPUSubgroupAllAny.tests.js
- test/unit/addons/tsl/GPUSubgroupBroadcastFirst.tests.js
- test/unit/addons/tsl/GPUTest.tests.js
- test/unit/addons/tsl/GPUWorkgroupAtomic.tests.js
- test/unit/addons/tsl/TSLGainPcurve.tests.js
- test/unit/addons/tsl/TSLSinc.tests.js
- test/unit/addons/utils/BufferGeometryUtils.tests.js
- test/unit/addons/utils/ColorUtils.tests.js
- test/unit/puppeteer.unit.js
- test/unit/three.addons.unit.js
- utils/docs/template/package.json
- utils/docs/template/static/scripts/linenumber.js

</details>



This page documents the Three.js examples collection, its categorization and metadata systems, and the automated testing infrastructure that ensures rendering consistency, unit test coverage, tree-shaking validation, and code quality across releases. The repository hosts over 650 live example pages demonstrating library capabilities, supported by a Puppeteer-based end-to-end (E2E) visual regression pipeline and GitHub Actions workflows.

---

## 1. Examples Collection Structure

The examples ecosystem primarily resides in the `examples/` directory [package.json:38](), serving both as a demonstration gallery and as an automated regression test suite.

```mermaid
graph TB
  subgraph "Natural Language Space"
    NL_Cats["Example Categories"]
    NL_Tags["Keyword Tags"]
    NL_Pages["Interactive 3D Demos"]
  end

  subgraph "Code Entity Space"
    CE_Files["examples/files.json"]
    CE_Tags["examples/tags.json"]
    CE_Html["examples/*.html"]
    CE_Jsm["examples/jsm/"]
  end

  NL_Cats --> CE_Files
  NL_Tags --> CE_Tags
  NL_Pages --> CE_Html
  CE_Files --> CE_Jsm
  CE_Tags --> CE_Jsm

  classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [examples/files.json:1-223](), [examples/tags.json:1-139](), [package.json:38]()

### HTML Example Pages

Each live demonstration is a standalone `.html` file inside the `examples/` folder [test/e2e/puppeteer.js:171](). These pages share a common structure:

- They use import maps to resolve local builds and the add-on modules in `examples/jsm/` [package.json:14]().
- Minimal HTML boilerplate includes stats overlays and some helper UI.
- Inline `<script type="module">` initializes scenes, loaders, controls, and starts rendering.

### files.json Registry

The `examples/files.json` file serves as the authoritative index mapping category names to arrays of example base filenames. This data drives the categorization UI in the examples browser and testing infrastructure.

Example structure excerpt:

```json
{
  "webgl": [
    "webgl_animation_keyframes",
    "webgl_camera",
    "webgl_loader_gltf",
    ...
  ],
  "webgpu": [
    ...
  ]
}
```

Sources: [examples/files.json:1-223]()

### tags.json Metadata

The `examples/tags.json` file assigns each example a list of descriptive keyword tags to support searching and filtering. Tags can indicate subsystem usage, feature highlights, or community contributions.

Example snippet:

```json
{
  "misc_controls_transform": [ "scale", "rotate", "translate" ],
  "webgl_geometry_csg": [ "community", "bvh", "constructive" ],
  "webgpu_compute_birds": [ "gpgpu" ]
}
```

These tags augment the browser UI's filtering capabilities [examples/tags.json:1-139]().

Sources: [examples/tags.json:1-139]()

---

## 2. Examples Browser Implementation

The interactive examples browser is implemented in `examples/index.html`, which dynamically loads the data from `files.json` and `tags.json` to build and manage the user interface [examples/index.html:1-256]().

### Key Behaviors

- Fetches `files.json` and `tags.json` asynchronously on page load to obtain example files and metadata [examples/index.html:73-74]().
- Dynamically constructs navigation headers for each category and example thumbnail cards with images and tags [examples/index.html:76-99]().
- Applies client-side filtering with text and tag matching for real-time search [examples/index.html:131-139]().
- Loads the selected example within an `<iframe>` for live preview [examples/index.html:45, 238-240]().
- Provides a "View source" button linking to the example's GitHub source page [examples/index.html:250-254]().

The browser also supports toggling between a minimal view and a full card view for browsing many examples efficiently.

Sources: [examples/index.html:1-256](), [examples/files.json:1-223](), [examples/tags.json:1-139]()

---

## 3. Visual Regression Testing with Puppeteer

Three.js implements an automated E2E visual regression test suite utilizing Puppeteer to launch Chromium and verify consistent rendering output [test/e2e/puppeteer.js:1-248](). This suite supports continuous integration and quality assurance by comparing rendered screenshots pixel-by-pixel against baseline images.

```mermaid
sequenceDiagram
  participant CI as "GitHub Actions (.github/workflows/ci.yml)"
  participant Runner as "test/e2e/puppeteer.js"
  participant Browser as "puppeteer.launch()"
  participant Server as "utils/server.js"

  CI->>Runner: Run test-e2e
  Runner->>Server: createServer()
  Runner->>Browser: Launch Chromium with Vulkan/GPU flags
  loop For Each Example File
    Runner->>Browser: page.goto(exampleURL)
    Browser->>Server: Fetch HTML, JS, and assets
    Runner->>Browser: Evaluate deterministic-injection.js
    Runner->>Browser: page.screenshot()
    Runner->>Runner: Compare output against reference image
  end
  Runner->>CI: Exit 0 or Exit 1

  classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [test/e2e/puppeteer.js:1-248](), [.github/workflows/ci.yml:1-80]()

### Execution Configuration & Parameters

- **Example Dimensions & Scaling:** Tests render examples at `400x250` logical pixels scaled by 2x for high-DPI (effective 800x500 physical pixels) [test/e2e/puppeteer.js:97-99]().
- **Pixel Comparison Thresholds:** Allowed per-channel pixel color difference is `0.1`, permitting `0.1%` of different pixels up to this threshold [test/e2e/puppeteer.js:87-88]().
- **Timeouts:** Network and rendering timeouts ensure tests do not stall indefinitely [test/e2e/puppeteer.js:93-94]().
- **CI Parallelization:** Tests shard across 5 parallel jobs using the `CI` environment variable to split the example list [test/e2e/puppeteer.js:95,196-204]().

### Deterministic Behavior in Tests

To ensure stability, `deterministic-injection.js` is evaluated on each page after load to override `Math.random()` and disable WebGPU timestamp queries that cause flaky results [test/e2e/puppeteer.js:234-241]().

### Exception Handling

Some examples that require specific hardware features or exceed normal timing budgets are excluded from automated tests via an `exceptionList` in the Puppeteer script [test/e2e/puppeteer.js:8-82]().

---

## 4. Unit Testing & Tree-shaking Validation

### Unit Testing Infrastructure

Three.js uses QUnit test pages run with Puppeteer for unit testing:

- `test/unit/puppeteer.unit.js` runs core tests in `UnitTests.html` [package.json:62-65]().
- Add-on and loader tests run in `UnitTestsAddons.html` [package.json:64](), covering extensions and nodes [test/unit/three.addons.unit.js:1-53]().
- Tests verify proper class inheritance, matrix computations, transform hierarchy, and other API correctness properties. For example, `BufferGeometryUtils.tests.js` verifies functions like `computeMikkTSpaceTangents` and `mergeGeometries` [test/unit/addons/utils/BufferGeometryUtils.tests.js:1-10](), [examples/jsm/utils/BufferGeometryUtils.js:40-147](), [examples/jsm/utils/BufferGeometryUtils.js:156-216]().

### Tree-shaking Tests

To verify proper tree-shaking, specialized Rollup configs bundle minimal test cases validating that unused code is eliminated [package.json:70](), and the bundles are minified and analyzed for size regression [.github/workflows/read-size.yml:1-77](). The `test/treeshake/` directory contains the test setup, with output bundles like `index.bundle.min.js` and `three.module.bundle.min.js` being generated and analyzed [test/treeshake/index.bundle.min.js](), [test/treeshake/three.module.bundle.min.js](), [.gitignore:14-24]().

Sources: [package.json:62-71](), [test/unit/three.addons.unit.js:1-53](), [.github/workflows/read-size.yml:1-77](), [test/unit/addons/utils/BufferGeometryUtils.tests.js:1-10](), [examples/jsm/utils/BufferGeometryUtils.js:40-147](), [examples/jsm/utils/BufferGeometryUtils.js:156-216](), [.gitignore:14-24]()

---

## 5. GitHub Actions Workflows

The project uses multiple workflows defined in `.github/workflows/` to coordinate testing, linting, and size metrics:

| Workflow Name | File Path | Description |
|---------------|-----------|-------------|
| **CI** | `.github/workflows/ci.yml` | Runs linting, unit tests for core & add-ons, and parallelized E2E visual tests for examples [`.github/workflows/ci.yml:1-80`]() |
| **CodeQL** | `.github/workflows/codeql-code-scanning.yml` | Performs static security and quality analysis on JavaScript [`.github/workflows/codeql-code-scanning.yml:1-48`]() |
| **Read size** | `.github/workflows/read-size.yml` | Builds distributions, runs tree-shaking tests, and captures minified/gzip bundle sizes [`.github/workflows/read-size.yml:1-79`]() |
| **Report size** | `.github/workflows/report-size.yml` | Posts PR comments comparing bundle size changes to the base branch [`.github/workflows/report-size.yml:1-60`]() |

Sources: [.github/workflows/ci.yml:1-80](), [.github/workflows/codeql-code-scanning.yml:1-48](), [.github/workflows/read-size.yml:1-77](), [.github/workflows/report-size.yml:1-60]()

---

## 6. Contribution Guidelines & Maintenance

To contribute new examples or modify existing ones, adhere to the workflow:

1.  **Create Example HTML:** Add a `.html` file inside `examples/` following category naming conventions, e.g., `webgl_*` or `webgpu_*` [test/e2e/puppeteer.js:171]().
2.  **Register Example:** Add the new filename to the appropriate category array in `examples/files.json`.
3.  **Assign Tags:** Update `examples/tags.json` with relevant keywords for filtering.
4.  **Generate Reference Screenshot:** Locally run `npm run make-screenshot` to produce baseline images for visual regression [package.json:70]().
5.  **Run Verification:** Execute `npm test` to run linting, core unit tests, and add-on tests before opening a pull request [package.json:46]().

Following this process ensures the example appears in the browser and is validated during CI runs.

Sources: [package.json:44-71](), [examples/files.json:1-223](), [examples/tags.json:1-139](), [test/e2e/puppeteer.js:171]()

---

# Diagrams Bridging Natural Language to Code Entities

```mermaid
graph TD
  NL_ExamplesBrowser["Examples Browser (UI)"]
  NL_ExampleFiles["Example Files (HTML)"]
  NL_CategorySystem["Categories & Tags"]

  CE_FilesJson["examples/files.json"]
  CE_TagsJson["examples/tags.json"]
  CE_HtmlFiles["examples/*.html"]
  CE_JsmModules["examples/jsm/ Addons & Modules"]

  NL_ExamplesBrowser -->|reads| CE_FilesJson
  NL_ExamplesBrowser -->|reads| CE_TagsJson
  NL_ExamplesBrowser -->|loads| CE_HtmlFiles
  NL_ExampleFiles --> CE_HtmlFiles
  NL_CategorySystem --> CE_FilesJson
  NL_CategorySystem --> CE_TagsJson
  CE_FilesJson --> CE_JsmModules
  CE_TagsJson --> CE_JsmModules

  classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [examples/files.json:1-223](), [examples/tags.json:1-139](), [examples/index.html:1-256]()

---

```mermaid
sequenceDiagram
  participant GitHub as "GitHub Actions CI"
  participant PuppeteerScript as "test/e2e/puppeteer.js"
  participant Browser as "Chromium + Puppeteer"
  participant LocalServer as "utils/server.js"
  participant ExamplesDisk as "examples/*.html and assets"

  GitHub->>PuppeteerScript: Trigger E2E Tests (CI run)
  PuppeteerScript->>LocalServer: Start local HTTP server
  PuppeteerScript->>Browser: Launch headless browser with flags
  loop Per Example in shard
    PuppeteerScript->>Browser: Navigate to example URL
    Browser->>LocalServer: HTTP requests for HTML, JS, assets
    PuppeteerScript->>Browser: Inject deterministic randomness override
    PuppeteerScript->>Browser: Take screenshot of render
    PuppeteerScript->>PuppeteerScript: Compare screenshot with baseline
  end
  PuppeteerScript->>GitHub: Return pass/fail result

  classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: [test/e2e/puppeteer.js:1-248](), [.github/workflows/ci.yml:1-80]()

---

This completes the technical overview of the examples and testing infrastructure in the Three.js codebase.

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/index.html
- docs/pages/ImageBitmapLoader.html
- docs/pages/PixelationNode.html
- docs/pages/Quaternion.html
- docs/pages/Renderer.html
- docs/pages/TSL.html
- docs/pages/TSL.html.md
- docs/pages/TextureNode.html
- docs/pages/Uniform.html
- docs/pages/UniformsGroup.html
- docs/pages/WebGLRenderer.html
- docs/pages/global.html
- docs/pages/module-VignetteShader.html
- docs/scenes/bones-browser.html
- docs/scenes/ccdiksolver-browser.html
- docs/scenes/geometry-browser.html
- docs/scenes/material-browser.html
- docs/scripts/page.js
- docs/search.json
- docs/styles/page.css
- [editor/docs/Implementing additional commands for undo-redo.md](editor/docs/Implementing additional commands for undo-redo.md)
- examples/css3d_mixed.html
- examples/files/thumbnails.svg
- examples/index.html
- examples/screenshots/css3d_mixed.jpg
- files/favicon_white.ico
- files/main.css
- manual/index.html
- manual/list.json
- manual/resources/lang.css
- manual/resources/lesson.css
- src/geometries/CapsuleGeometry.js
- src/geometries/Geometries.js
- test/unit/src/geometries/CapsuleGeometry.tests.js
- utils/docs/jsdoc.config.json
- utils/docs/template/publish.js
- utils/docs/template/static/index.html
- utils/docs/template/static/scripts/page.js
- utils/docs/template/static/styles/page.css
- utils/docs/template/tmpl/container.tmpl
- utils/docs/template/tmpl/details.tmpl
- utils/docs/template/tmpl/layout.tmpl
- utils/docs/template/tmpl/members.tmpl
- utils/docs/template/tmpl/method.tmpl
- utils/docs/template/tmpl/params.tmpl
- utils/docs/template/tmpl/properties.tmpl
- utils/docs/template/tmpl/returns.tmpl

</details>



## Purpose and Scope

This page documents the Three.js documentation ecosystem, detailing the implementation and interaction of the documentation browser UI (`docs/index.html`), JSDoc-based API reference generation with templates in `utils/docs/`, the interactive `docs/scenes/` browsers, the manual system with multi-language support, search indexing, and the static website assets provided in `files/`.

Sources: [docs/index.html:1-45](), [manual/list.json:1-87](), [utils/docs/jsdoc.config.json:1-41]()

---

## Documentation Architecture

The Three.js documentation system comprises primarily:

- **API Documentation Browser:** Implemented as `docs/index.html`, serving as a dynamic frontend to browse the API reference with integrated search.
- **Manual Browser:** Located at `manual/index.html`, presenting tutorials and conceptual guides structured in multiple languages.
- **Interactive Scenes Browsers:** WebGL-powered browser applications under `docs/scenes/` for exploring geometry, materials, and skeletons.
- **Static Resources:** CSS, fonts, icons, and assets served under the `files/` directory.
- **JSDoc Generation Pipeline:** Uses `utils/docs/jsdoc.config.json` and templates in `utils/docs/template/` to generate static HTML API pages and aggregated search data.

### System Components Diagram

```mermaid
graph TD
    subgraph "Natural Language Space (Documentation UI)"
        DocsIndex["docs/index.html"]
        ManualIndex["manual/index.html"]
        ExamplesIndex["examples/index.html"]
        ScenesBrowsers["docs/scenes/*.html"]
    end

    subgraph "Code Entity Space (Data & Generated Content)"
        JSDocSource["src/, examples/jsm/"]
        JSDocConfig["utils/docs/jsdoc.config.json"]
        PublishScript["utils/docs/template/publish.js"]
        APIHtmlFiles["docs/api/en/*.html"]
        SearchJSON["docs/search.json"]
        ManualListJSON["manual/list.json"]
        ExamplesFilesJSON["examples/files.json"]
        ExamplesTagsJSON["examples/tags.json"]
        StaticAssets["files/* (CSS, icons, fonts)"]
    end

    DocsIndex --> SearchJSON
    DocsIndex --> APIHtmlFiles
    DocsIndex -.-> StaticAssets
    ScenesBrowsers -.-> StaticAssets
    ManualIndex --> ManualListJSON
    ManualIndex -.-> StaticAssets
    ExamplesIndex --> ExamplesFilesJSON
    ExamplesIndex --> ExamplesTagsJSON
    ExamplesIndex -.-> StaticAssets

    JSDocSource --> JSDocConfig
    JSDocConfig --> PublishScript
    PublishScript --> APIHtmlFiles
    PublishScript --> SearchJSON
```

Sources: [docs/index.html:1-45](), [manual/list.json:1-87](), [utils/docs/jsdoc.config.json:1-41](), [utils/docs/template/publish.js:1-247]()

---

## Documentation Browser UI: `docs/index.html`

### UI Structure and Navigation

- A fixed side panel (`div#panel`) contains the API hierarchy navigation and search input (`input#filterInput`).
- The main content area is an iframe (`iframe#viewer`) that loads selected API HTML pages.
- The JavaScript frontend dynamically populates the navigation with links to API pages, filtering live based on search input.
- State is managed via the URL hash, enabling deep-linking to specific API classes or members.
- The script imports the compiled `three.module.js` to expose a live `THREE` global in `window` for console experimentation.

### Key Elements and Features

| UI Element           | Purpose                                     | Reference                         |
|----------------------|---------------------------------------------|----------------------------------|
| `div#panel`          | Navigation panel container                   | [docs/index.html:17-31]()        |
| `input#filterInput`   | Live search input to filter API entries     | [docs/index.html:34-37]()        |
| `iframe#viewer`      | Displays detailed API documentation          | [docs/index.html:45]()           |
| `window.THREE`       | Exposes library in global scope for console  | [docs/index.html:11-14]()        |
| Navigation selection | Updates iframe and URL hash on selection     | [utils/docs/template/static/index.html:216-233]() |

### Filtering and Search

- The panel provides live filtering to reduce the visible API entries based on input strings.
- Clearing the search input restores the full navigation tree.
- The search interface includes a clear button (`#clearSearchButton`) and panel expand toggle.

### Styling

- The page imports styles from `files/main.css` and sets appropriate favicons for light/dark modes.
- Search UI icons are implemented using mask images from SVG assets.
- Responsive user interaction handlers manage panel opening/closing.

Sources: [docs/index.html:1-45](), [files/main.css:137-148](), [files/main.css:250-266]()

---

## JSDoc-Generated API Reference and Templates

### JSDoc Configuration

- Defined in `utils/docs/jsdoc.config.json`, which configures:

  - Input sources: `src/` and `examples/jsm/` directories.
  
  - Exclusions for internal libraries, helpers, and glsl/WebGPU renderers for relevance.
  
  - Custom template directory: `utils/docs/template`.
  
  - Option to ignore inherited symbols to reduce clutter.

- Markdown plugin enabled for enhanced formatting.

Sources: [utils/docs/jsdoc.config.json:1-41]()

### Template System

- Located in `utils/docs/template/`, contains:

  - Layout templates (`tmpl/`) for container, members, methods, properties, details, and returns.
  - Static assets under `static/` such as CSS (`page.css`) and JavaScript (`page.js`) that handle UI interactivity and theming.
  - A `publish.js` script which compiles doclets into HTML pages and builds a search index JSON (`docs/search.json`).

### Publishing Script Workflow

- Parses the JSDoc JSON and groups code entities into functional categories: Core, Addons, Global, TSL (Three.js Shader Language).
- Filters out "is"-prefixed boolean flags unless explicitly considered useful (like `isPlaying` or `isDisposed`).
- The search index is enriched to enhance discoverability with entity type tags (classes, methods, properties).
  
```mermaid
graph TD
    SourceCode["src/ + examples/jsm"]
    JSDocConfig["utils/docs/jsdoc.config.json"]
    JSDocTool["JSDoc tool"]
    PublishJS["utils/docs/template/publish.js"]
    APIHtml["docs/api/en/*.html"]
    SearchJSON["docs/search.json"]

    SourceCode --> JSDocTool
    JSDocConfig --> JSDocTool
    JSDocTool --> PublishJS
    PublishJS --> APIHtml
    PublishJS --> SearchJSON
```

Sources: [utils/docs/jsdoc.config.json:1-41](), [utils/docs/template/publish.js:1-247]()

---

## Manual System & Multi-language Support

### Structure and Navigation

- The manual uses `manual/list.json` as a structured manifest for topics and lessons.
  
- Lessons are grouped by categories like "Getting Started," "Fundamentals," and "WebGPU," with internal IDs guiding navigation.
  
- Multi-language support enables choosing language variants like `en`, `zh`, `fr`, `ja`, `ko`, `ru`.
  
- The manual app (`manual/index.html`) loads this list and dynamically builds the sidebar navigation, filtering based on user input and language selection.

### Interaction Diagram

```mermaid
graph TD
    ManualIndex["manual/index.html"]
    ManualListJSON["manual/list.json"]
    LangSelect["select#language"]

    init["createNavigation()"]
    filter["updateFilter()"]

    ManualIndex --> ManualListJSON
    ManualListJSON --> init
    ManualIndex --> LangSelect
    init --> filter
```

Sources: [manual/list.json:1-87]()

---

## Documentation Scene Browsers (`docs/scenes/`)

Three.js provides interactive scene browsers as WebGL applications for exploring concepts graphically in the docs, primarily:

- **Material Browser** (`docs/scenes/material-browser.html`): Loads a scene showcasing various material properties with GUI controls for user manipulation.
  
- **Geometry Browser** (`docs/scenes/geometry-browser.html`): Demonstrates parametric geometries, allowing parameters to be adjusted live.
  
- **Bones Browser** (`docs/scenes/bones-browser.html`): Visualizes skeletons and bone objects with appropriate controls.

### Implementation Highlights

- Each browser loads `three.module.js` and related addons via ECMAScript imports / import maps.
- GUI panels (via `lil-gui`) offer parameter tweaking linked to Three.js object properties.
- Scene and camera setup code instantiate visualizations interactively.
- These run standalone in the browser with no backend dependencies.

Sources: [docs/scenes/material-browser.html:36-122](), [docs/scenes/geometry-browser.html:37-80]()

---

## Search Indexing

### Search Data Generation

- The search index is built during JSDoc publishing (`utils/docs/template/publish.js`).
- It generates a flat JSON array that indexes all relevant symbols categorized by type and group.
- Filtering criteria exclude most `is*` boolean properties unless valuable flags.
- The search JSON is consumed by the browser UI (`docs/index.html`) to provide quick completion and filtering.

### Search Flow Diagram

```mermaid
flowchart LR
    JSDocDoclets["JSDoc parsed doclets"]
    SearchIndexFunction["buildSearchListForData() in publish.js"]
    SearchJSON["docs/search.json"]
    DocsBrowser["docs/index.html"]

    JSDocDoclets --> SearchIndexFunction
    SearchIndexFunction --> SearchJSON
    SearchJSON --> DocsBrowser
```

Sources: [utils/docs/template/publish.js:145-247](), [docs/index.html:34-37]()

---

## Static Website Assets (`files/` directory)

The `files/` directory provides shared static files for docs, examples, and the manual:

| File                     | Purpose                                            | Notes/Details                                             |
|--------------------------|---------------------------------------------------|-----------------------------------------------------------|
| `main.css`               | Base CSS styling for layout, typography, and dark mode styles | Defines CSS variables such as `--panel-width` (300px), `--header-height` (48px) [files/main.css:1-299]() |
| `favicon.ico` & `favicon_white.ico` | Favicons for dark and light mode tabs              | Included and referenced in `docs/index.html` and `examples/index.html` [docs/index.html:7-9]() |
| `RobotoMono-Regular.woff2`/`RobotoMono-Medium.woff2` | Monospace font for code and UI elements             | Used in docs and examples [files/main.css:41-53]()        |
| SVG icons (`ic_search_black_24dp.svg`, `ic_close_black_24dp.svg`, `ic_menu_black_24dp.svg`, `ic_code_black_24dp.svg`) | Used for UI input masks, buttons, expand toggle, and "view source" links | Utilized via mask-image CSS properties in the UI            |

### Dark Mode Handling

- Dark mode support is implemented with modern CSS media queries targeting `prefers-color-scheme: dark`.
- Color variables adjust accordingly, e.g., `--background-color` changes from white (#fff) to dark (#222).
- Icon inversion filters are applied to ensure visibility on dark backgrounds.

Sources: [files/main.css:1-46](), [files/main.css:22-37](), [docs/index.html:7-9]()

---

# Summary Mermaid Diagram: Bridging Natural Language Terms to Code Entities

```mermaid
graph TD
    DocsUI["docs/index.html (Documentation Browser UI)"]
    ManualUI["manual/index.html (Manual Browser UI)"]
    SceneBrowsers["docs/scenes/*.html (Material, Geometry, Bone Browsers)"]
    SearchData["docs/search.json (Search Index JSON)"]
    APIPages["docs/api/en/*.html (API Documentation HTML)"]
    ManualList["manual/list.json (Manual entries)"]
    SourceCode["src/, examples/jsm (Source code inputs)"]
    JSDocConfig["utils/docs/jsdoc.config.json (JSDoc config)"]
    PublishJS["utils/docs/template/publish.js (Doc publishing script)"]
    StaticAssets["files/ (CSS, icons, fonts, static assets)"]

    DocsUI --> SearchData
    DocsUI --> APIPages
    DocsUI -.-> StaticAssets

    ManualUI --> ManualList
    ManualUI -.-> StaticAssets

    SceneBrowsers -.-> StaticAssets

    SourceCode --> JSDocConfig
    JSDocConfig --> PublishJS
    PublishJS --> APIPages
    PublishJS --> SearchData
```

---

This completes the full technical coverage of the Three.js documentation system, including architecture, data flow, key code entities, and UI components.

# Sources

- [docs/index.html:1-45]()
- [manual/list.json:1-87]()
- [files/main.css:1-299]()
- [docs/scenes/material-browser.html:36-122]()
- [docs/scenes/geometry-browser.html:37-80]()
- [utils/docs/jsdoc.config.json:1-41]()
- [utils/docs/template/publish.js:1-247]()
- [utils/docs/template/static/scripts/page.js:78-114]()
- [utils/docs/template/static/index.html:216-233]()

---

# Page: TSL Transpiler & Inspector

# TSL Transpiler & Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/jsm/inspector/Extension.js
- examples/jsm/inspector/Inspector.js
- examples/jsm/inspector/RendererInspector.js
- examples/jsm/inspector/Storage.js
- examples/jsm/inspector/extensions/tsl-graph/TSLGraphEditor.js
- examples/jsm/inspector/extensions/tsl-graph/TSLGraphLoader.js
- examples/jsm/inspector/tabs/Console.js
- examples/jsm/inspector/tabs/Parameters.js
- examples/jsm/inspector/tabs/Performance.js
- examples/jsm/inspector/tabs/Settings.js
- examples/jsm/inspector/tabs/Timeline.js
- examples/jsm/inspector/tabs/Viewer.js
- examples/jsm/inspector/ui/Item.js
- examples/jsm/inspector/ui/Profiler.js
- examples/jsm/inspector/ui/Style.js
- examples/jsm/inspector/ui/Tab.js
- examples/jsm/inspector/ui/Values.js
- examples/jsm/inspector/ui/utils.js
- examples/jsm/transpiler/AST.js
- examples/jsm/transpiler/GLSLDecoder.js
- examples/jsm/transpiler/Linker.js
- examples/jsm/transpiler/ShaderToyDecoder.js
- examples/jsm/transpiler/TSLEncoder.js
- examples/jsm/transpiler/Transpiler.js
- examples/jsm/transpiler/TranspilerUtils.js
- examples/jsm/transpiler/WGSLEncoder.js
- examples/screenshots/webgpu_shadertoy.jpg
- examples/screenshots/webgpu_tsl_editor.jpg
- examples/screenshots/webgpu_tsl_transpiler.jpg
- examples/webgpu_tsl_editor.html
- examples/webgpu_tsl_transpiler.html
- src/Three.TSL.js
- src/nodes/Nodes.js
- src/nodes/TSL.js
- src/nodes/code/FunctionCallNode.js
- src/nodes/code/FunctionNode.js
- src/nodes/core/InspectorNode.js
- src/nodes/core/IsolateNode.js
- src/nodes/core/NodeFunction.js
- src/nodes/core/NodeParser.js
- src/nodes/math/BitcastNode.js
- src/nodes/parsers/GLSLNodeFunction.js
- src/nodes/parsers/GLSLNodeParser.js
- src/nodes/tsl/TSLBase.js
- src/nodes/utils/DebugNode.js
- src/renderers/common/InspectorBase.js
- src/renderers/webgpu/nodes/WGSLNodeFunction.js
- src/renderers/webgpu/nodes/WGSLNodeParser.js

</details>



The **TSL (Three.js Shader Language)** transpiler system and the **Renderer Inspector** provide an integrated developer environment for authoring, cross-compiling, profiling, and debugging shaders within Three.js's WebGPU rendering architecture. TSL represents shaders as strongly typed Abstract Syntax Tree (AST) nodes that compile to target shading languages such as WGSL and GLSL. The Renderer Inspector supplies a real-time profiling UI, resource viewer, and debugging suite for `WebGPURenderer`.

---

## 1. TSL Transpiler System

The transpiler system processes source code from various shading languages, builds an intermediate Abstract Syntax Tree (AST), links variable references, and emits target code.

### 1.1 Core Architecture and Components

- **`Transpiler`**: The orchestrator class that coordinates a decoder and an encoder to translate shader code [examples/jsm/transpiler/Transpiler.js:10-30]().
- **AST Nodes**: Defined in `AST.js`, these include container nodes like `Program`, control structures (`For`, `While`, `Switch`, `Return`, `Discard`), expressions (`Operator`, `FunctionCall`, `Unary`, `Conditional`), and declarations (`VariableDeclaration`, `Uniform`, `Accessor`) [examples/jsm/transpiler/AST.js:1-423]().
- **`Linker`**: Resolves variable scopes, function overloading, and cross-references across the AST before encoding [examples/jsm/transpiler/Linker.js:5-12]().

Sources: [examples/jsm/transpiler/Transpiler.js:10-30](), [examples/jsm/transpiler/AST.js:1-423](), [examples/jsm/transpiler/Linker.js:5-12]()

### 1.2 Decoders and Encoders

- **`GLSLDecoder`**: Parses GLSL ES 3.0 source strings via a regex-driven `Tokenizer`, building AST nodes for functions, structs, and control flows [examples/jsm/transpiler/GLSLDecoder.js:133-142](), [examples/jsm/transpiler/GLSLDecoder.js:251-260]().
- **`ShaderToyDecoder`**: Extends `GLSLDecoder` to adapt ShaderToy inputs and main image functions [examples/jsm/transpiler/ShaderToyDecoder.js:5-15]().
- **`TSLEncoder`**: Converts AST nodes into TSL JavaScript code, mapping operators to fluent method calls (e.g., `+` to `.add()`, texture lookups to `.sample()`) and managing `three/tsl` imports [examples/jsm/transpiler/TSLEncoder.js:7-76](), [examples/jsm/transpiler/TSLEncoder.js:193-217]().
- **`WGSLEncoder`**: Emits WGSL code with proper address spaces and layout qualifiers [examples/jsm/transpiler/WGSLEncoder.js:7-20]().

Sources: [examples/jsm/transpiler/GLSLDecoder.js:133-142](), [examples/jsm/transpiler/GLSLDecoder.js:251-260](), [examples/jsm/transpiler/ShaderToyDecoder.js:5-15](), [examples/jsm/transpiler/TSLEncoder.js:7-76](), [examples/jsm/transpiler/TSLEncoder.js:193-217](), [examples/jsm/transpiler/WGSLEncoder.js:7-20]()

### 1.3 Transpiler Pipeline Overview

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        GLSL["GLSLShaderSource"]
    end

    subgraph "CodeEntitySpace"
        TOK["Tokenizer (GLSLDecoder.js)"]
        AST["ASTNodes (AST.js)"]
        LINK["Linker (Linker.js)"]
        ENC["TSLEncoder (TSLEncoder.js)"]
    end

    GLSL --> TOK
    TOK --> AST
    AST --> LINK
    LINK --> ENC
    ENC --> TSL["TSLShaderCode (three/tsl)"]
```

Sources: [examples/jsm/transpiler/GLSLDecoder.js:1-1718](), [examples/jsm/transpiler/AST.js:1-423](), [examples/jsm/transpiler/Linker.js:1-100](), [examples/jsm/transpiler/TSLEncoder.js:1-1055]()

---

## 2. Renderer Inspector

The `RendererInspector` and its UI companion `Inspector` provide inspection and performance tracking for WebGPU rendering contexts [examples/jsm/inspector/Inspector.js:15-85](), [examples/jsm/inspector/RendererInspector.js:72-98]().

### 2.1 Core Inspector Architecture

- **`Inspector`**: Extends `RendererInspector` to manage DOM containers, console interception, and tab routing [examples/jsm/inspector/Inspector.js:16-105]().
- **`Profiler`**: Manages panel positioning, orientation changes on mobile, resizing, and window detaching [examples/jsm/inspector/ui/Profiler.js:6-126]().
- **Tabs Ecosystem**: Encapsulates specific profiling features (`Performance`, `Memory`, `Parameters`, `Timeline`, `Console`, `Viewer`, `Settings`) [examples/jsm/inspector/Inspector.js:35-60]().

Sources: [examples/jsm/inspector/Inspector.js:15-105](), [examples/jsm/inspector/ui/Profiler.js:6-126]()

### 2.2 Inspector UI to Code Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UI_PROF["ProfilingUI"]
        UI_TABS["InspectorTabs"]
    end

    subgraph "CodeEntitySpace"
        PROF["Profiler (Profiler.js)"]
        INSP["Inspector (Inspector.js)"]
        RIND["RendererInspector (RendererInspector.js)"]
        TIMELINE["TimelineTab (Timeline.js)"]
        VIEWER["ViewerTab (Viewer.js)"]
    end

    UI_PROF --> UI_TABS
    UI_TABS --> TIMELINE
    UI_TABS --> VIEWER

    PROF --> INSP
    INSP --> RIND
```

Sources: [examples/jsm/inspector/Inspector.js:15-85](), [examples/jsm/inspector/ui/Profiler.js:6-126](), [examples/jsm/inspector/RendererInspector.js:72-98](), [examples/jsm/inspector/tabs/Timeline.js:35-60](), [examples/jsm/inspector/tabs/Viewer.js:46-100]()

---

## 3. Implementation Details

### 3.1 Profiling and Timestamp Handling

- **Frame Lifecycle**: `begin()` and `finish()` methods in `RendererInspector` bracket frame execution, recording CPU delta times and frame markers [examples/jsm/inspector/RendererInspector.js:106-148]().
- **GPU Timestamps**: `resolveTimestamp()` asynchronously polls GPU pipeline timestamp queries from the renderer backend for compute and render passes [examples/jsm/inspector/RendererInspector.js:264-292]().
- **Overdraw Diagnostics**: `_renderOverdraw()` renders the scene with additive blending to quantify pixel overdraw [examples/jsm/inspector/RendererInspector.js:150-186]().

Sources: [examples/jsm/inspector/RendererInspector.js:106-186](), [examples/jsm/inspector/RendererInspector.js:264-292]()

### 3.2 UI Components & Tabs

- **`Values.js`**: Provides form controls (`ValueNumber`, `ValueSlider`, `ValueCheckbox`) for live uniform adjustments [examples/jsm/inspector/ui/Values.js:3-315]().
- **`Graph.js`**: Canvas-based plotting engine used by `Timeline` for rendering FPS, draw calls, and triangle counts [examples/jsm/inspector/tabs/Timeline.js:54-60]().
- **`Viewer`**: Renders isolated views of textures, node outputs, and scene buffers [examples/jsm/inspector/tabs/Viewer.js:46-100]().

Sources: [examples/jsm/inspector/ui/Values.js:3-315](), [examples/jsm/inspector/tabs/Timeline.js:54-60](), [examples/jsm/inspector/tabs/Viewer.js:46-100]()

---

## 4. Tour of TSL (`tsl/` Directory)

The `tsl/` directory contains the building blocks for authoring declarative node graphs in JavaScript.

### 4.1 Core Classes and Node System

- **`Node`**: Base class for all shader expressions, handling type inferencing, lifecycle triggers (`setup()`, `generate()`), and memory disposal [src/nodes/core/Node.js:22-297]().
- **`NodeBuilder`**: Traverses node trees, resolves dependencies, and compiles code for vertex, fragment, and compute shaders [src/nodes/core/NodeBuilder.js:94-103](), [src/nodes/core/NodeBuilder.js:161-268]().
- **`TSLCore`**: Monkey-patches node prototypes with fluent swizzling and arithmetic chaining [src/nodes/tsl/TSLCore.js:38-246]().

Sources: [src/nodes/core/Node.js:22-297](), [src/nodes/core/NodeBuilder.js:94-268](), [src/nodes/tsl/TSLCore.js:38-246]()

### 4.2 Shader Graph Build Flow

```mermaid
graph TD
    MAT["NodeMaterial"] --> BUILD["NodeBuilder.build()"]
    BUILD --> SETUP["NodeBuilder.setup()"]
    SETUP --> NODE_SETUP["Node.setup()"]
    NODE_SETUP --> ANALYZE["NodeBuilder.analyze()"]
    ANALYZE --> GEN["NodeBuilder.generate()"]
    GEN --> CODE["ShaderOutput (WGSL/GLSL)"]
```

Sources: [src/nodes/core/NodeBuilder.js:94-268](), [src/nodes/core/Node.js:22-297]()

---

# Summary

The **TSL Transpiler & Inspector** ecosystem bridges high-level JavaScript/TSL shader graphs with low-level GPU backends. The Transpiler converts GLSL and ShaderToy code into structured AST representations for cross-compilation, while the Renderer Inspector supplies real-time profiling, timeline tracking, and live parameter manipulation.

---

# References & Sources

- Transpiler and AST: [examples/jsm/transpiler/Transpiler.js:10-30](), [examples/jsm/transpiler/AST.js:1-423](), [examples/jsm/transpiler/Linker.js:5-12]()
- Decoders and Encoders: [examples/jsm/transpiler/GLSLDecoder.js:133-142](), [examples/jsm/transpiler/ShaderToyDecoder.js:5-15](), [examples/jsm/transpiler/TSLEncoder.js:7-76](), [examples/jsm/transpiler/WGSLEncoder.js:7-20]()
- Inspector and Profiler: [examples/jsm/inspector/Inspector.js:15-105](), [examples/jsm/inspector/ui/Profiler.js:6-126](), [examples/jsm/inspector/RendererInspector.js:72-186]()
- Tabs and UI: [examples/jsm/inspector/tabs/Timeline.js:35-60](), [examples/jsm/inspector/tabs/Viewer.js:46-100](), [examples/jsm/inspector/ui/Values.js:3-315]()
- TSL Core: [src/nodes/core/Node.js:22-297](), [src/nodes/core/NodeBuilder.js:94-268](), [src/nodes/tsl/TSLCore.js:38-246]()

---

# Page: Chrome DevTools Extension

# Chrome DevTools Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- editor/css/main.css
- editor/index.html
- editor/js/Config.js
- editor/js/Editor.js
- editor/js/EditorControls.js
- editor/js/Menubar.Add.js
- editor/js/Menubar.Edit.js
- editor/js/Menubar.File.js
- editor/js/Menubar.Render.js
- editor/js/Sidebar.Geometry.BufferGeometry.js
- editor/js/Sidebar.Geometry.CapsuleGeometry.js
- editor/js/Sidebar.Geometry.js
- editor/js/Sidebar.Material.js
- editor/js/Sidebar.Object.js
- editor/js/Sidebar.Project.Renderer.js
- editor/js/Sidebar.Project.Resources.js
- editor/js/Sidebar.Project.js
- editor/js/Sidebar.Properties.js
- editor/js/Sidebar.Scene.js
- editor/js/Sidebar.Settings.Shortcuts.js
- editor/js/Sidebar.Settings.js
- editor/js/Sidebar.js
- editor/js/Strings.js
- editor/js/TextureParametersDialog.js
- editor/js/Viewport.Controls.js
- editor/js/Viewport.Pathtracer.js
- editor/js/Viewport.ViewHelper.js
- editor/js/Viewport.js
- editor/js/commands/Commands.js
- editor/js/commands/SetShadowValueCommand.js
- editor/js/commands/SetTextureParametersCommand.js
- editor/js/libs/app.js
- editor/js/libs/ui.js
- editor/js/libs/ui.three.js
- examples/jsm/inspector/Extension.js
- examples/jsm/inspector/Inspector.js
- examples/jsm/inspector/RendererInspector.js
- examples/jsm/inspector/Storage.js
- examples/jsm/inspector/extensions/tsl-graph/TSLGraphEditor.js
- examples/jsm/inspector/extensions/tsl-graph/TSLGraphLoader.js
- examples/jsm/inspector/tabs/Console.js
- examples/jsm/inspector/tabs/Parameters.js
- examples/jsm/inspector/tabs/Performance.js
- examples/jsm/inspector/tabs/Settings.js
- examples/jsm/inspector/tabs/Timeline.js
- examples/jsm/inspector/tabs/Viewer.js
- examples/jsm/inspector/ui/Item.js
- examples/jsm/inspector/ui/Profiler.js
- examples/jsm/inspector/ui/Style.js
- examples/jsm/inspector/ui/Tab.js
- examples/jsm/inspector/ui/Values.js
- examples/jsm/inspector/ui/utils.js
- src/renderers/common/InspectorBase.js

</details>



The Three.js Chrome DevTools extension provides an advanced developer utility integrated into the browser’s developer tools environment. It facilitates real-time inspection, debugging, and performance profiling of Three.js scenes and renderers directly within Chrome. This tool bridges the gap between the browser DevTools UI and the runtime Three.js instances, exposing scene graphs, renderer internals, material parameters, and animation states.

---

## Architecture and Data Flow

The extension’s architecture is composed of multiple intercommunicating layers spanning different browser execution contexts:

### Components Overview

1. **Panel UI (DevTools Panel)**
   - A modern frontend displayed inside Chrome’s Developer Tools.
   - Provides the interactive user interface to visualize and manipulate the Three.js scene graph, renderer states, and performance metrics.
   - Implemented in `examples/jsm/inspector/Profiler.js`, `Inspector.js`, and related UI modules [examples/jsm/inspector/Inspector.js:1-75]().

2. **Background Script**
   - Runs persistently in the extension’s background context.
   - Facilitates messaging channels to content scripts and the DevTools panel.
   - Uses Chrome extension APIs for tab connections and messaging.

3. **Content Script**
   - Injected into the inspected webpage.
   - Acts as a mediator between the extension’s background and the page’s JavaScript environment.
   - Forwards messages bidirectionally using DOM messaging.

4. **Injected Script**
   - Executed inside the inspected page’s main JavaScript context ("Main World").
   - Directly accesses Three.js instances and internal APIs such as `window.__THREE_DEVTOOLS__`.
   - Exposes hooks and serializes scene data for the panel to consume.

### Communication Flow Diagram

```mermaid
graph TB
    UI_Panel["DevTools Panel UI (Profiler, Inspector)"]
    Background["Background Script"]
    Content["Content Script (Injected in Page Context)"]
    InjectedScript["Injected Script (Main World)"]
    ThreeJS["Three.js Runtime Instances"]

    UI_Panel -- "chrome.runtime.connect" --> Background
    Background -- "chrome.tabs.sendMessage" --> Content
    Content -- "window.postMessage" --> InjectedScript
    InjectedScript -- "access via window.__THREE_DEVTOOLS__" --> ThreeJS
```
*Sources: [examples/jsm/inspector/Inspector.js:1-75](), [examples/jsm/inspector/ui/Style.js:1-50]()*

---

## Three.js Runtime Detection via `window.__THREE_DEVTOOLS__`

At page runtime, Three.js renderers and other core instances register themselves on the global `window.__THREE_DEVTOOLS__` object to expose metadata and runtime APIs to the extension.

### How Registration Works

- The extension’s **injected script** polls and watches for existence of Three.js core instances.
- When a renderer is created, it registers itself with the hook.
- The hook exposes:
  - The scene graph root (`Scene`).
  - Renderer statistics through `renderer.info`.
  - Renderer DOM canvas element for display association.
  - Access to material and geometry instances for property introspection and modification [examples/jsm/inspector/Inspector.js:286-313]().

```js
// Example of renderer exposing itself on the devtools hook
window.__THREE_DEVTOOLS__ = window.__THREE_DEVTOOLS__ || {};
window.__THREE_DEVTOOLS__.renderers = window.__THREE_DEVTOOLS__.renderers || [];
window.__THREE_DEVTOOLS__.renderers.push(renderer);
```

Browsers with this extension installed will detect any page running Three.js that registers with this hook.

### Properties Exposed and Their Role

| Property                    | Purpose                                            |
|-----------------------------|--------------------------------------------------|
| `window.__THREE_DEVTOOLS__` | Root namespace for detection and communication.  |
| `renderer.info`             | The info object containing draw call stats, triangle counts, texture counts, etc. |
| `renderer.domElement`       | The canvas element managed by the renderer.       |

*Sources: [examples/jsm/inspector/Inspector.js:286-313]()*

---

## Scene Graph Visualization and Interaction

The DevTools extension constructs a complete visual scene graph by traversing from the root `Scene` instance. This structure mirrors the Three.js object hierarchy, allowing developers to explore any active scene, inspect object properties, and effect changes.

### Core Behavior

- Recursively visits all descendants of the `Scene` (`Object3D` instances).
- Displays metadata: object type, name, transformation parameters, bounding info, visibility, and attached material details [editor/js/Sidebar.Scene.js:87-118]().
- Supports in-place editing of transforms (position, rotation, scale) and material toggles (wireframe, opacity) [editor/js/Editor.js:180-208]().

### Property Update Flow

```mermaid
graph LR
    UI_Input["DevTools UI Input (e.g., translation or opacity change)"]
    Object3D_Instance["Object3D Instance"]
    Material_Instance["Material Instance"]
    BufferGeometry_Instance["BufferGeometry Instance"]
    Editor_Refs["Editor Components (e.g., Sidebar)"]

    UI_Input -- "calls setPosition(), setRotation()" --> Object3D_Instance
    UI_Input -- "modifies .opacity, .wireframe" --> Material_Instance
    UI_Input -- "views buffer formats & attributes" --> BufferGeometry_Instance

    Object3D_Instance -.-> Editor_Refs
    Material_Instance -.-> Editor_Refs
    BufferGeometry_Instance -.-> Editor_Refs
```
*Sources: [editor/js/Editor.js:180-208](), [editor/js/Sidebar.Material.js:70-82](), [editor/js/Sidebar.Scene.js:87-118]()*

---

## Renderer Inspection and Subsystem Debugging

Besides the scene graph, the extension probes deeply into the rendering pipeline internals, exposing detailed diagnostics and profiling information.

### Features Include

- **Shader Program Inspection**: Displays shaders and compile errors managed by the renderer pipeline.
- **GPU Resource Tracking**: Monitors statistics on buffers, textures, and attribute bindings via internal resource managers.
- **State Management Visualization**: Renders current state cache to catch redundant or erroneous state changes.
- **Runtime Profiling**: The in-page `RendererInspector` module gathers frame-level timing, GPU workload, and draw call breakdowns [examples/jsm/inspector/Inspector.js:16-101]().

### Modules of Interest

- `examples/jsm/inspector/RendererInspector.js` implements renderer monitoring interfaces.
- `examples/jsm/inspector/Inspector.js` provides the main inspection orchestration and tab management [examples/jsm/inspector/Inspector.js:1-75]().

*Sources: [examples/jsm/inspector/Inspector.js:1-101]()*

---

## Installation and Usage

### Installing the Chrome Extension

To use the Three.js Chrome DevTools extension, follow these steps:

1. Open Chrome and navigate to `chrome://extensions`.
2. Enable **Developer mode** using the toggle in the top-right corner.
3. Click **Load unpacked** and browse to the `devtools/` folder within a local clone of the Three.js repository.
4. The extension will load and become available in Chrome DevTools panels.

### Usage at Runtime

- The extension automatically detects Three.js scenes and renderers running on any inspected page via the global hook `window.__THREE_DEVTOOLS__`.
- When you open the DevTools panel named "Three.js" (added by the extension), you'll see tabs for scene graph inspection, renderer statistics, and performance profiling.

*Sources: [examples/jsm/inspector/Inspector.js:1-30]()*

---

## Diagrams Summary

### 1. DevTools Extension Architecture to Code Entities

```mermaid
graph LR
    A["DevTools Panel UI"] -->|connects| B["Background Script"]
    B -->|message relay| C["Content Script"]
    C -->|postMessage| D["Injected Script window.__THREE_DEVTOOLS__"]
    D -->|accesses| E["Three.js Renderer RendererInspector"]
    E -->|implements| F["examples/jsm/inspector/RendererInspector.js"]
    E -->|collects stats| G["examples/jsm/inspector/Inspector.js"]
```
*Sources: [examples/jsm/inspector/Inspector.js:1-75]()*

### 2. Scene Graph Inspection Layers to Code

```mermaid
graph LR
    UI["DevTools UI Scene Graph Panel"] -->|requests| Hook["__THREE_DEVTOOLS__ Hook Object"]
    Hook -->|traverses| Scene["Three.js Scene Object3D"]
    Scene -->|contains| Object3D["Object3D Instances"]
    Object3D -->|has| Material["Material Instances"]
    Object3D -->|has| Geometry["BufferGeometry Instances"]

    UI -->|mutates properties| Object3D
    UI -->|toggles flags| Material

    Object3D -.-> EditorSidebar["editor/js/Sidebar.Scene.js"]
    Material -.-> EditorMaterialSidebar["editor/js/Sidebar.Material.js"]
```
*Sources: [editor/js/Editor.js:180-208](), [editor/js/Sidebar.Material.js:70-82](), [editor/js/Sidebar.Scene.js:87-118]()*

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build/three.cjs
- build/three.core.js
- build/three.module.js
- build/three.tsl.js
- build/three.webgpu.js
- build/three.webgpu.nodes.js
- examples/screenshots/webgpu_clipping_stencil.jpg
- src/materials/nodes/NodeMaterial.js
- src/nodes/accessors/ClippingNode.js
- src/nodes/accessors/CubeTextureNode.js
- src/nodes/accessors/Position.js
- src/nodes/accessors/TextureNode.js
- src/nodes/core/AssignNode.js
- src/nodes/core/Node.js
- src/nodes/core/NodeBuilder.js
- src/nodes/core/StackNode.js
- src/nodes/core/VarNode.js
- src/nodes/core/VaryingNode.js
- src/nodes/math/ConditionalNode.js
- src/nodes/math/MathNode.js
- src/nodes/math/OperatorNode.js
- src/nodes/tsl/TSLCore.js
- src/nodes/utils/LoopNode.js
- src/renderers/common/Attributes.js
- src/renderers/common/Backend.js
- src/renderers/common/Bindings.js
- src/renderers/common/ClippingContext.js
- src/renderers/common/Geometries.js
- src/renderers/common/RenderObject.js
- src/renderers/common/RenderObjects.js
- src/renderers/common/Renderer.js
- src/renderers/common/Textures.js
- src/renderers/common/nodes/NodeManager.js
- src/renderers/webgl-fallback/WebGLBackend.js
- src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js
- src/renderers/webgl-fallback/utils/WebGLAttributeUtils.js
- src/renderers/webgl-fallback/utils/WebGLState.js
- src/renderers/webgl-fallback/utils/WebGLTextureUtils.js
- src/renderers/webgl-fallback/utils/WebGLVertexArrayUtils.js
- src/renderers/webgl/WebGLGeometries.js
- src/renderers/webgpu/WebGPUBackend.js
- src/renderers/webgpu/nodes/WGSLNodeBuilder.js
- src/renderers/webgpu/utils/WebGPUAttributeUtils.js
- src/renderers/webgpu/utils/WebGPUBindingUtils.js
- src/renderers/webgpu/utils/WebGPUPipelineUtils.js
- src/renderers/webgpu/utils/WebGPUTextureUtils.js
- src/renderers/webgpu/utils/WebGPUUtils.js
- test/unit/tsl/cases.js
- test/unit/tsl/code.js
- test/unit/tsl/reference.glsl
- test/unit/tsl/reference.wgsl

</details>



This page provides technical definitions and implementation details for codebase-specific terms, abbreviations, and domain concepts used within Three.js. It serves as a detailed reference for onboarding engineers to understand how these concepts map to specific classes and files, focusing on implementation, data flow, and integration points.

---

## Rendering Technologies

### TSL (Three.js Shader Language)
Three.js Shader Language (TSL) is a node-based, unified shader abstraction layer that allows developers to author shader logic once and transpile it into either WGSL or GLSL. TSL abstracts away shader language peculiarities and provides a node graph representation of shader programs.

- **Implementation**: The core constructs include the `Node`, `NodeBuilder`, and shader code generation logic implemented in files like `src/nodes/core/NodeBuilder.js`. TSLCore modules (`float`, `vec3`, `Fn`) provide foundational shader data types and functions [src/renderers/common/Renderer.js:35-38](), [src/nodes/core/NodeBuilder.js:90-278]().
- **Data Flow**: Developers create node graphs representing shader computations which are compiled by backend-specific builders:
  - `WGSLNodeBuilder` compiles TSL node graphs into WGSL for WebGPU [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:1-185]().
  - `GLSLNodeBuilder` (in `src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js`) compiles to GLSL for WebGL.
- **Integration**: NodeMaterial integrates TSL with material systems; `NodeMaterial` adapts node graphs as materials usable in renderers [src/materials/nodes/NodeMaterial.js:1-300]().

Sources: [src/nodes/core/NodeBuilder.js:90-278](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:1-185](), [src/renderers/common/Renderer.js:35-38](), [src/materials/nodes/NodeMaterial.js:1-300]().

### WGSL & GLSL

- **WGSL (WebGPU Shading Language)** is the native shading language for the WebGPU API. In Three.js, WGSL shaders are generated by `WGSLNodeBuilder` which converts the node graphs into WGSL source tailored for the WebGPU backend pipelines [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-77]().
- **GLSL (OpenGL Shading Language)** is the traditional shading language for WebGL rendering. Three.js employs shader build infrastructure via `GLSLNodeBuilder` and `WebGLBackend` for GLSL execution [src/renderers/webgl-fallback/WebGLBackend.js:1-22]() and `src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js`.

Sources: [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:9-77](), [src/renderers/webgl-fallback/WebGLBackend.js:1-22]().

### PBR (Physically Based Rendering)
PBR is a shading model simulating realistic interactions of light with surfaces based on physical properties.

- **Implementation**: Three.js provides PBR through `MeshStandardMaterial` and `MeshPhysicalMaterial`, subclasses of `Material` [build/three.module.js:6-7]().
- **Key parameters** such as `roughness`, `metalness`, and environment reflections are managed in node-based or traditional shader material implementations.
- **Data Flow**: Materials compute PBR lighting in shader code generated by node-based material graphs or standard shader chunks.

Sources: [build/three.module.js:6-7]().

---

## Lighting & Shadows

### PMREM (Prefiltered Mipmapped Radiance Environment Map)
PMREM is a technique to prefilter environment maps for efficient accurate reflections under varying roughness levels.

- **Implementation**: Managed by PMREM generators and texture utility modules that create mipmapped radiance textures for environment reflections [src/renderers/webgpu/utils/WebGPUTextureUtils.js:1-120]().

Sources: [src/renderers/webgpu/utils/WebGPUTextureUtils.js:1-120]().

### VSM (Variance Shadow Map) & PCF (Percentage Closer Filtering)
- **VSM** uses statistical variance of depth in shadow maps to approximate filtered shadows, improving softness and quality [build/three.core.js:78-90]().
- **PCF** filters shadows by averaging depth comparisons in a kernel, reducing aliased edges [build/three.core.js:60-78]().
- **Integration**: Three.js references these shadow map types as constants (`VSMShadowMap`, `PCFShadowMap`, `PCFSoftShadowMap`) and configures shadow renderers adaptively [build/three.core.js:60-90]().

Sources: [build/three.core.js:60-90]().

### CSM (Cascaded Shadow Maps)
CSM increases shadow quality by splitting the camera frustum into cascades, each with a separate shadow map to cover different depth ranges.

- **Implementation**: Coordinated by directional light shadow systems and scene renderers that update split frustum ranges and projection matrices.
- This technique is integrated using projection logic within the shadow mapping system and shadow camera updates.

Sources: [src/renderers/common/Renderer.js:30-48]()

---

## Architecture & Math

### TRS (Translation, Rotation, Scale)
Standard decomposition of an object's local transform into translation vector, rotation quaternion (or Euler), and scale vector.

- **Implementation**: Core in `Object3D` which maintains `position`, `quaternion`, and `scale` properties. Matrix computations occur in update routines preparing the model matrix sent to shaders.

Sources: [src/renderers/common/Renderer.js:35-50]()

### BVH (Bounding Volume Hierarchy)
A spatial data structure organizing geometry into hierarchical bounding volumes (e.g., boxes or spheres) to accelerate queries like ray intersections or frustum culling.

- **Implementation**: Bounding volumes like `Box3` and `Sphere` are defined in core constants [build/three.core.js:5-100](). The `Frustum` class is used in rendering to test object visibility by testing bounding volumes against the camera frustum [src/renderers/common/Renderer.js:25-45]().
- **Data Flow**: Raycaster uses these volumes to optimize intersection tests.

Sources: [build/three.core.js:5-100](), [src/renderers/common/Renderer.js:25-45]().

### MRT (Multiple Render Targets)
MRT allows rendering outputs of a shader program to several render targets in one pass.

- **Implementation**: Managed within modern and fallback renderers using framebuffer configurations supporting multiple color attachments.

Sources: [src/renderers/common/Renderer.js:30-40]()

---

## General Terms

| Term | Definition | Code Pointer |
|-------|------------|--------------|
| **GPGPU** | General purpose computations on the GPU using compute shaders. In Three.js, handled via `ComputeNode` and compute passes [build/three.webgpu.nodes.js:1-50](). | `ComputeNode` in WebGPU nodes |
| **Instancing** | Rendering multiple copies of the same geometry efficiently with per-instance variations via `InstancedMesh` [build/three.module.js:6-7](). | `InstancedMesh` class |
| **Batching** | Combining multiple geometries into single draw calls for performance, implemented by `BatchedMesh` [build/three.module.js:6-7](). | `BatchedMesh` class |
| **Uniforms** | Global shader variables constant per draw call; managed by `NodeUniform` and uniform buffers [src/nodes/core/NodeBuilder.js:1-20](). | `NodeUniform` module |
| **Attributes** | Per-vertex data such as positions or normals; represented by `BufferAttribute` and variants [build/three.core.js:40-70](). | `BufferAttribute` class |
| **Raycasting** | Calculating intersections between rays and scene objects; via `Raycaster` [build/three.module.js:5-15](). | `Raycaster` class |
| **XR** | Extended Reality support including VR and AR through `XRManager` [src/renderers/common/Renderer.js:18-20](). | `XRManager` |

Sources: [build/three.webgpu.nodes.js:1-50](), [build/three.module.js:6-7](), [src/nodes/core/NodeBuilder.js:1-20](), [build/three.core.js:40-70](), [src/renderers/common/Renderer.js:18-20]().

---

## System Mapping Diagrams

### Rendering System Entity Mapping Diagram
Mapping high-level rendering concepts to code entities managing them for both WebGL and WebGPU pathways.

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        ShaderSource["Shader Source"]
        MaterialDefinition["Material Definition"]
        TextureManagement["Texture Management"]
    end

    subgraph CodeEntitySpace
        ShaderSource --> WGSLBuilder["WGSLNodeBuilder"]
        ShaderSource --> GLSLBuilder["GLSLNodeBuilder"]
        MaterialDefinition --> MaterialClass["Material / NodeMaterial"]
        MaterialDefinition --> NodeBuilder["NodeBuilder"]
        TextureManagement --> WebGPUTextureUtils["WebGPUTextureUtils"]
        TextureManagement --> RenderTarget["RenderTarget"]
    end

    WGSLBuilder --- "src/renderers/webgpu/nodes/WGSLNodeBuilder.js"
    GLSLBuilder --- "src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js"
    MaterialClass --- "src/materials/nodes/NodeMaterial.js"
    NodeBuilder --- "src/nodes/core/NodeBuilder.js"
    WebGPUTextureUtils --- "src/renderers/webgpu/utils/WebGPUTextureUtils.js"
    RenderTarget --- "src/core/RenderTarget.js"
```

Sources: [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:1-185](), [src/renderers/webgl-fallback/nodes/GLSLNodeBuilder.js:1-10](), [src/materials/nodes/NodeMaterial.js:1-300](), [src/nodes/core/NodeBuilder.js:90-278](), [src/renderers/webgpu/utils/WebGPUTextureUtils.js:86-120](), [src/core/RenderTarget.js:1-30]().

---

### Math and Spatial Entity Mapping Diagram
Mapping math concepts like vectors, quaternions, matrices, and bounding volumes to core Three.js classes.

```mermaid
graph LR
    subgraph MathematicalConcepts
        M1["3D Position / Direction"]
        M2["Orientation"]
        M3["Transform Matrix"]
        M4["Bounding Volumes"]
    end

    subgraph CodeEntities
        M1 --> Vector3["Vector3"]
        M2 --> Quaternion["Quaternion"]
        M2 --> Euler["Euler"]
        M3 --> Matrix4["Matrix4"]
        M4 --> Box3["Box3"]
        M4 --> Sphere["Sphere"]
    end

    Vector3 --- "build/three.core.js"
    Quaternion --- "build/three.core.js"
    Euler --- "build/three.core.js"
    Matrix4 --- "build/three.core.js"
    Box3 --- "build/three.core.js"
    Sphere --- "build/three.core.js"
```

Sources: [build/three.core.js:1-150]().

---

# Summary of Definitions

| Term   | Description                                                                                                         | Key Classes / Files                               |
|--------|---------------------------------------------------------------------------------------------------------------------|--------------------------------------------------|
| **TSL**   | Node-based shader language compiling to WGSL or GLSL.                                                              | `Node`, `NodeBuilder`, `WGSLNodeBuilder`         |
| **WGSL**  | WebGPU native shading language, generated by WGSLNodeBuilder.                                                      | `WGSLNodeBuilder.js`                             |
| **GLSL**  | WebGL shading language supported by `GLSLNodeBuilder` and backend modules.                                         | `GLSLNodeBuilder.js`, `WebGLBackend.js`          |
| **PBR**   | Physically based rendering modeling light-matter interaction.                                                      | `MeshStandardMaterial`, `MeshPhysicalMaterial`   |
| **PMREM** | Prefiltered Mipmapped Radiance Environment Maps for environment reflections.                                       | `WebGPUTextureUtils.js`                           |
| **CSM**   | Cascaded Shadow Maps using multiple shadow cascades to improve quality across depth.                               | Shadow systems in renderers                       |
| **VSM**   | Variance Shadow Maps for soft shadow filtering using variance statistics.                                          | Constants and shadow mapping modules               |
| **PCF**   | Percentage Closer Filtering for shadow edge smoothing.                                                            | Constants and shadow filtering implementations      |
| **TRS**   | Decomposition of Transform into Translation, Rotation, Scale managed by `Object3D`.                                | `Object3D`, `Renderer`                           |
| **BVH**   | Bounding Volume Hierarchy to accelerate spatial queries and raycasting, using primitives like `Box3` and `Sphere`. | `Box3`, `Sphere`, `Raycaster`                    |
| **MRT**   | Multiple Render Targets allow simultaneous outputs in one draw call from fragment shaders.                        | `Renderer` framebuffer management                 |
| **GPGPU** | General Purpose GPU computing via compute shaders, especially on WebGPU backend.                                  | `ComputeNode`, `WebGPUBackend`                    |
| **Instancing** | Rendering multiple mesh instances efficiently via `InstancedMesh`.                                             | `InstancedMesh`                                   |
| **Batching** | Combining geometries for efficient draw calls via `BatchedMesh`.                                                | `BatchedMesh`                                    |
| **Uniforms** | Global shader inputs constant per draw, managed by `NodeUniform`.                                               | `NodeUniform`                                    |
| **Attributes** | Per-vertex data like positions and normals, via `BufferAttribute`.                                            | `BufferAttribute`                                 |
| **Raycasting** | Intersection testing using rays against geometry, implemented in `Raycaster`.                                 | `Raycaster`                                       |
| **XR**     | Extended Reality support for VR/AR devices via `XRManager`.                                                    | `XRManager`                                       |

---

Sources:  
[src/nodes/core/NodeBuilder.js:90-278](), [src/renderers/webgpu/nodes/WGSLNodeBuilder.js:1-185](), [src/renderers/common/Renderer.js:35-38](), [src/materials/nodes/NodeMaterial.js:1-300](),  
[src/renderers/webgl-fallback/WebGLBackend.js:1-25](), [src/renderers/webgpu/utils/WebGPUTextureUtils.js:1-120](), [build/three.core.js:40-150](), [src/core/RenderTarget.js:1-30]()