<!-- source: DeepWiki mcp.deepwiki.com · repo mrdoob/three.js · page 7 Developer Tools · fetched 2026-11-12 -->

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

