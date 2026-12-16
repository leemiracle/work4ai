<!-- source: DeepWiki mcp.deepwiki.com · repo BabylonJS/Babylon.js · page 16 Developer Tools and Testing · fetched 2026-11-12 -->

# Developer Tools and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .azure-pipelines/templates/checkout-with-tag-override.yml
- .github/instructions/visual-tests-reference.md
- packages/dev/core/src/Rendering/edgesRenderer.pure.ts
- packages/dev/core/test/unit/Rendering/objectRenderer.shouldRender.test.ts
- packages/dev/inspector-v2/package.json
- packages/dev/inspector-v2/src/index.ts
- packages/dev/inspector-v2/src/inspector.tsx
- packages/dev/inspector-v2/src/legacy/debugLayer.ts
- packages/dev/inspector-v2/src/legacy/inspector.tsx
- packages/dev/inspector-v2/src/legacy/legacy.ts
- packages/dev/inspector-v2/src/services/panes/scene/defaultSectionsMetadata.ts
- packages/dev/inspector-v2/test/app/index.tsx
- packages/dev/sharedUiComponents/src/fluent/hooks/eventHooks.ts
- packages/dev/sharedUiComponents/src/fluent/hooks/keyboardHooks.ts
- packages/public/@babylonjs/inspector-v2/rollup.config.lib.mjs
- packages/public/umd/babylonjs-inspector-v2/test.html
- packages/tools/testTools/src/utils.ts
- packages/tools/testTools/src/visualizationUtils.ts
- packages/tools/testTools/src/window.d.ts
- packages/tools/tests/performanceSummaryReporter.ts
- packages/tools/tests/test/performance/README.md
- packages/tools/tests/test/performance/playgrounds.test.ts
- packages/tools/tests/test/performance/scene.test.ts
- packages/tools/tests/test/performance/visualization.test.ts
- packages/tools/tests/test/playwright/performance.test.ts
- packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts
- packages/tools/tests/test/visualization/ReferenceImages/FrameGraph-OIT.png
- packages/tools/tests/test/visualization/ReferenceImages/FrameGraph-nrge-OIT-Geometry-renderer-.png
- packages/tools/tests/test/visualization/ReferenceImages/FrameGraph-nrge-OIT.png

</details>



Babylon.js provides a comprehensive suite of developer tools and a robust testing infrastructure designed to facilitate development, runtime debugging, content authoring, and automated quality assurance. This ecosystem centers around two pillars:

- **Visual Editors and Debugging Tools:** Rich, browser-based visual editors enable live scene inspection, property editing, shader and particle graph authoring, and project authoring features.
- **Testing Infrastructure:** A multilayered testing system ensures engine correctness, performance, rendering fidelity, and resource stability across diverse platforms and browser engines.

This parent page summarizes the ecosystem at a high level and links to child pages for detailed technical references.

---

## Visual Editor Tools Overview

Babylon.js offers a set of visual editors that run alongside your 3D scenes in the browser, enabling interactive inspection and authoring at runtime. These tools are tightly integrated yet modular, sharing UI components and service architecture.

### Available Editors

| Editor Name                  | Purpose                                         | Code Entry Points or Logic                                                       |
|-----------------------------|------------------------------------------------|---------------------------------------------------------------------------------|
| **Inspector (v1 & v2)**      | Scene graph debugging, property grid editing   | Inspector v2 modular services: `ShowInspector` in `packages/dev/inspector-v2/src/inspector.tsx:1-83` [packages/dev/inspector-v2/src/inspector.tsx:1-83]() |
| **Node Editor (NME)**        | Visual shader graph authoring                   | `NodeMaterial.Edit()` in `nodeEditor` package                                   |
| **GUI Editor**               | 2D GUI layout design and inspection             | `EditAdvancedDynamicTexture()` in `guiEditor` package                           |
| **Node Geometry Editor (NGE)** | Procedural geometry graph editing             | `NodeGeometry.Edit()` callable in `nodeGeometry.ts`                             |
| **Node Render Graph Editor (NRGE)** | Render pipeline graph authoring          | Editable via `NodeRenderGraph.Edit()`                                           |
| **Node Particle Editor (NPE)** | Visual particle system design                   | `NodeParticleSystem.Edit()`, integrated with particle system structure         |

These editors are provided as separate packages but share common UI components and architectural paradigms, enabling maintainability and extensibility [packages/dev/inspector-v2/src/inspector.tsx:1-83]().

Sources:
- `packages/dev/inspector-v2/src/inspector.tsx:1-83`

### Inspector Architecture and Scene Exploration

The Inspector forms the core debugging interface for Babylon.js scenes. It has transitioned from a monolithic architecture (`inspector-legacy`) to a modern modular tool framework (`inspector-v2`), harnessing services and reactive UI patterns.

- The `DebugLayer` exposes methods to attach or detach the Inspector (e.g., via `DebugLayer.Show()`), integrating with scene lifecycle [packages/dev/inspector-v2/src/index.ts:24-41]().
- The Scene Explorer Pane displays a hierarchical tree consisting of Nodes, Materials, Textures, Particle Systems, and more, supporting drag-and-drop re-parenting and context commands [packages/dev/inspector-v2/src/inspector.tsx:19-60]().
- The Properties Service dynamically manages property editors by composing various sections through service registrations, allowing deep customization and modular extension [packages/dev/inspector-v2/src/inspector.tsx:20-42]().
- Other services manage gizmos, selection, highlighting, asset management, and more, following a dependency injection pattern using a central Service Container [packages/dev/inspector-v2/src/inspector.tsx:1-18]().

### Modular Inspector v2 Architecture Diagram

```mermaid
graph TD
    subgraph "Inspector_v2_Core"
        A["MakeWatcherServiceDefinitions"] --> B["ServiceContainer"]
        B --> C["ShellService"]
        B --> D["SelectionService"]
        B --> E["PropertiesService"]
        B --> F["GizmoServiceDefinition"]
        B --> G["HighlightServiceDefinition"]
        B --> H["OverrideCaptureServiceDefinition"]
    end

    subgraph "UI_Panes"
        C --> I["SceneExplorerServiceDefinition"]
        E --> J["PropertiesService"]
        I --> K["EntityTreeView"]
        J --> L["PropertyGrid"]
        J --> M["AccordionSection"]
    end

    subgraph "Engine_Interface"
        N["Scene"]
        O["AbstractMesh"]
        P["Material"]
        Q["ParticleSystem"]
    end

    I -- "Uses" --> D
    D -- "Tracks Selection" --> N
    J -- "Edits Properties of" --> O
    J -- "Edits Properties of" --> P
    J -- "Edits Properties of" --> Q
    M -- "Provides UI Sections" --> L
```

Sources:
- `packages/dev/inspector-v2/src/inspector.tsx:1-74`
- `packages/dev/inspector-v2/src/index.ts:1-41`

For details, see [Visual Editors](#16.1).

---

## Playground and Sandbox

Interactive experimentation and rapid iteration are supported by the **Playground** and **Sandbox** tools:

- **Playground:** A web-based interactive code editor integrates the Monaco editor for writing and testing scenes live. It supports snippet saving/loading and transpilation. This tool is essential for prototyping and bug reproduction.
- **Sandbox:** A model viewer that supports loading and inspecting 3D assets in a standalone environment, useful for asset validation and exploration.
- The dev host supports serving these tools with live reload and backend capabilities.

Sources:
- `packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:66-93`

See [Playground and Sandbox](#16.2) for details.

---

## Testing Infrastructure Overview

Babylon.js employs a robust multi-tiered testing strategy that validates functional correctness, rendering fidelity, and performance across environments to maintain code quality.

### Testing Types and Tools

| Test Category           | Tool(s)                      | Scope / Description                                |
|------------------------|------------------------------|--------------------------------------------------|
| Unit Tests             | Vitest / Jest                | Validate engine modules with logic-only tests [packages/dev/inspector-v2/package.json:11-11](). |
| Visual Regression      | Playwright                   | Capture and compare rendered outputs pixel-perfectly across browsers [packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:95-107](). |
| Performance Monitoring | Playwright Benchmarks        | Measure frame rates and GPU timings for regressions [packages/tools/testTools/src/utils.ts:74-139](). |
| Memory Leak Tests      | Custom Test Suites            | Verify proper resource cleanup and no leaks occur [packages/tools/testTools/src/utils.ts:142-157](). |
| Snippet Testing        | Snippet Loader Integration   | Validate playground code snippets by transpiling and running them in-browser [packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:66-93](). |

Testing is configured via Playwright and TypeScript test runners to integrate with CI/CD pipelines, ensuring consistent cross-platform validation [packages/dev/inspector-v2/package.json:11-11]().

Sources:
- `packages/dev/inspector-v2/package.json:11-11`
- `packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:95-107`
- `packages/tools/testTools/src/utils.ts:74-157`

### Testing Execution Flow Diagram

```mermaid
graph LR
    subgraph "Test_Entity_Space"
        A["evaluateInitEngine"]
        B["evaluateCreateScene"]
        C["evaluateRenderScene"]
    end

    subgraph "Codebase_Entities"
        D["packages/tools/testTools/src/utils.ts"]
        E["packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts"]
        F["packages/tools/testTools/src/visualizationUtils.ts"]
    end

    D -- "Initializes NullEngine/Engine" --> A
    D -- "Creates Scene instance" --> B
    D -- "Measures wallTime & gpuTimePerFrame" --> C
    E -- "Preloads playground snippets" --> F
```

Sources:
- `packages/tools/testTools/src/utils.ts:21-139`
- `packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:66-93`
- `packages/tools/testTools/src/visualizationUtils.ts:63-162`

For details, see [Testing Infrastructure](#16.3).

---

## Smart Asset Manager and Project Authoring

Inspector v2 integrates advanced content authoring and asset lifecycle management capabilities to streamline project workflows:

- **SmartAssetManager:** Manages scene assets — models, textures, animations — with a lifecycle that supports loading, unloading, and hot reloading on asset changes.
- **OverrideManager:** Provides non-destructive property overrides on assets to customize imported content without affecting source files, enabling flexible content iteration.
- **Project Authoring Pane:** A dedicated pane in Inspector v2 (`BabylonProjectAuthoringServiceDefinition`) aggregates these capabilities into a coherent UI, providing scene-level project management features [packages/dev/inspector-v2/src/inspector.tsx:18-18]().

Sources:
- `packages/dev/inspector-v2/src/inspector.tsx:18-18`

See [Smart Asset Manager and Project Authoring](#16.4) for details.

---

## Debugging and Diagnostic Utilities

To assist developers further, Babylon.js provides debugging plugins and utilities integrated with the Inspector:

- **Debug Layer Hooks:** Extend engine internals with hooks for real-time inspection [packages/dev/inspector-v2/src/index.ts:38-41]().
- **Mesh Debugging Plugin Material:** Visualize mesh abstractions and overlays.
- **Skeleton, Physics, and Light Frustum Viewers:** Specialized debug viewers improve scene understanding.
- **Screenshot and Dump Tools:** Capture runtime state snapshots for bug analysis.
- **Scene Optimizer:** Automated heuristics to improve performance and memory usage.
- **Performance Viewer:** Monitors frame timing and CPU/GPU load metrics via services like `MiniStatsServiceDefinition` [packages/dev/inspector-v2/src/inspector.tsx:16-16]().

Sources:
- `packages/dev/inspector-v2/src/inspector.tsx:16-19`
- `packages/dev/inspector-v2/src/index.ts:38-41`

For details, see [Debugging and Diagnostic Utilities](#16.5).

---

## Summary Table: Developer Tools and Testing Packages

| Package / Tool                 | Description                                          | Location / Reference                           |
|-------------------------------|------------------------------------------------------|-----------------------------------------------|
| `inspector-v2`                | Modern modular Inspector and scene debugger         | `packages/dev/inspector-v2/`                   |
| `shared-ui-components`        | Shared React UI components for all editors           | `packages/dev/sharedUiComponents/`             |
| `nodeEditor`                  | Node Material Shader Graph visual editor             | `packages/tools/nodeEditor/`                    |
| `guiEditor`                   | 2D GUI Editor for AdvancedDynamicTexture             | `packages/tools/guiEditor/`                     |
| `nodeGeometryEditor`          | Node Geometry procedural mesh editor                  | `packages/tools/nodeGeometryEditor/`           |
| `nodeRenderGraphEditor`       | FrameGraph render pipeline visual editor             | `packages/tools/nodeRenderGraphEditor/`        |
| `nodeParticleEditor`          | Node Particle System visual authoring tool           | `packages/tools/nodeParticleEditor/`           |
| `playground`                  | Interactive code playground with Monaco integration  | `packages/tools/playground/`                    |
| `sandbox`                    | 3D model viewer and experimentation sandbox          | `packages/tools/sandbox/`                        |

Sources:
- `packages/dev/inspector-v2/package.json:20-51`

---

# Additional Diagrams Bridging Conceptual Names to Code Entities

### 1. Visual Editors and Their Core Code Entities

```mermaid
graph LR
    "Inspector_V2" --> "packages/dev/inspector-v2/src/inspector.tsx"
    "Shared_UI_Primitives" --> "packages/dev/inspector-v2/src/index.ts"
    "Node_Editor" --> "packages/dev/inspector-v2/package.json"
    "GUI_Editor" --> "packages/dev/inspector-v2/package.json"
    "Node_Geometry_Editor" --> "packages/dev/inspector-v2/package.json"
    "Node_Render_Graph_Editor" --> "packages/dev/inspector-v2/package.json"
    "Node_Particle_Editor" --> "packages/dev/inspector-v2/package.json"
```

Sources:
- `packages/dev/inspector-v2/src/inspector.tsx:1-83`
- `packages/dev/inspector-v2/src/index.ts:1-41`
- `packages/dev/inspector-v2/package.json:20-51`

### 2. Testing Infrastructure Mapped to Code Packages

```mermaid
graph LR
    "PlaywrightVisTests" --> "packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts"
    "TestToolsUtils" --> "packages/tools/testTools/src/utils.ts"
    "VisualizationUtils" --> "packages/tools/testTools/src/visualizationUtils.ts"
    "PerformanceTests" --> "packages/tools/tests/test/performance/performance.test.ts"
    "InspectorPackageJson" --> "packages/dev/inspector-v2/package.json"
```

Sources:
- `packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:95-107`
- `packages/tools/testTools/src/utils.ts:21-139`
- `packages/tools/testTools/src/visualizationUtils.ts:63-162`
- `packages/tools/tests/test/performance/performance.test.ts:55-168`
- `packages/dev/inspector-v2/package.json:1-51`

---

For in-depth technical details, please explore the following child pages:
- [Visual Editors](#16.1)
- [Playground and Sandbox](#16.2)
- [Testing Infrastructure](#16.3)
- [Smart Asset Manager and Project Authoring](#16.4)
- [Debugging and Diagnostic Utilities](#16.5)

---

**Sources:**  
- `packages/dev/inspector-v2/src/inspector.tsx:1-83`  
- `packages/dev/inspector-v2/src/index.ts:1-41`  
- `packages/dev/inspector-v2/package.json:1-51`  
- `packages/tools/tests/test/playwright/visualizationPlaywright.utils.ts:66-107`  
- `packages/tools/testTools/src/utils.ts:21-157`  
- `packages/tools/testTools/src/visualizationUtils.ts:63-162`  
- `packages/tools/tests/test/performance/performance.test.ts:55-168`

---

