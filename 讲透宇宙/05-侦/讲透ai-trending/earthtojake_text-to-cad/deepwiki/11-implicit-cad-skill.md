<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 11 Implicit CAD Skill · fetched 2026-11-19 -->

# Implicit CAD Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/implicit-cad/SKILL.md](skills/implicit-cad/SKILL.md)
- [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs](skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs)
- [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js](skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js)

</details>



The **Implicit CAD Skill** provides a subsystem for generating and rendering geometry using Signed Distance Fields (SDFs) expressed in GLSL. Unlike traditional B-Rep (Boundary Representation) kernels that use explicit surfaces, Implicit CAD models geometry as a mathematical field, allowing for complex booleans, smooth blending, and infinite resolution rendering directly in the browser.

### Overview

The subsystem is centered around the `skills/implicit-cad` directory and the `packages/implicitjs` library. It enables a workflow where models are authored as ES modules (`.implicit.js` or `.implicit.mjs`) containing both the mathematical definition of the shape and the UI metadata required to manipulate it in the CAD Viewer.

#### System Architecture: From Code to Pixels

The following diagram illustrates how the Implicit CAD skill bridges the gap between natural language requests and the browser-native rendering pipeline.

**Implicit CAD Workflow Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Agent"] -- "Generates" --> B[".implicit.js File"]
    end

    subgraph "Code Entity Space"
        B -- "Exports" --> C["implicit.js/0.1.0 Object"]
        C --> D["GLSL sdf() & color()"]
        C --> E["params & animations"]
        
        subgraph "packages/implicitjs"
            F["Raymarcher Renderer"]
            G["implicit_* GLSL Helpers"]
        end

        subgraph "Viewer Runtime"
            H["CadViewer Component"]
            I["Live ES Module Loader"]
        end

        D --> F
        G --> F
        E --> I
        F --> H
    end
```
Sources: [skills/implicit-cad/SKILL.md:6-32](), [skills/implicit-cad/SKILL.md:39-72]()

---

### Implicit CAD File Format and Authoring

The `.implicit.js` format is a specialized ES module schema (version `0.1.0`) designed for interoperability between AI agents and the CAD Viewer. It encapsulates the geometry, its bounding volume, and interactive parameters.

*   **GLSL Fields**: The core geometry is defined using GLSL functions like `float sdf(vec3 p)` and `vec3 color(vec3 p, vec3 normal)` [skills/implicit-cad/SKILL.md:20-30]().
*   **Built-in Helpers**: The system provides a standard library of primitives such as `implicit_sphere`, `implicit_box_centered`, and smooth operations like `implicit_union_round` [skills/implicit-cad/SKILL.md:36-36]().
*   **Parameter Schema**: Authors can define `number`, `boolean`, `enum`, `color`, `string`, and `button` controls that appear as interactive widgets in the viewer [skills/implicit-cad/SKILL.md:34-34]().
*   **Animation**: Supports update functions that allow the geometry to react to time or parameter changes dynamically via `animations` [skills/implicit-cad/SKILL.md:52-60]().

For details on the schema and how to write these modules, see **[Implicit CAD File Format and Authoring](#11.1)**.

---

### implicitjs Package and Viewer Runtime

The `packages/implicitjs` package serves as the technical backbone for the skill, providing the runtime environment necessary to turn GLSL code into a visual 3D model.

*   **Raymarch Renderer**: A specialized fragment shader implementation that traverses the SDF to find surface intersections.
*   **Validation**: A schema validator ensures that `.implicit.js` files exported by agents conform to the expected interface before they are loaded.
*   **Snapshot CLI**: A tool for generating static PNG/GIF previews of implicit models for documentation and validation purposes using `scripts/snapshot` [skills/implicit-cad/SKILL.md:98-134]().
*   **Live Loading**: The CAD Viewer utilizes browser-native ES module imports to load these files, enabling immediate feedback during the authoring process.
*   **Artifact Generation**: The `implicit-artifact.mjs` script processes implicit modules into renderable packages [skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs:1-10]().

For details on the rendering engine and package internals, see **[implicitjs Package and Viewer Runtime](#11.2)**.

**Runtime Interaction Diagram**
```mermaid
sequenceDiagram
    participant V as "CAD Viewer"
    participant L as "ES Module Loader"
    participant R as "packages/implicitjs/Raymarcher"
    participant W as "meshWorkerEntry.js"

    V->>L: "Import .implicit.js"
    L->>V: "Return implicit.js/0.1.0 schema"
    V->>R: "Inject GLSL into Raymarcher"
    V->>W: "Spawn Worker for bounds/mesh"
    W->>W: "Compile GLSL to JS via FunctionEmitter"
    R-->>V: "Visual Feedback (Raymarched)"
    Note over V,W: "Parameter change updates Uniforms"
```
Sources: [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-10](), [skills/implicit-cad/SKILL.md:34-34]()

---

### Key Subsystems and Files

| Component | Role | Location |
| :--- | :--- | :--- |
| **Skill Logic** | Agent-facing rules and authoring workflow | `skills/implicit-cad/SKILL.md` |
| **Core Runtime** | SDF primitives and Raymarcher engine | `skills/implicit-cad/scripts/packages/cadjs/` |
| **Mesh Worker** | GLSL to JS transpiler for CPU-side calculations | `skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js` |
| **Artifact Pipeline** | CLI for exporting and snapshotted models | `skills/implicit-cad/scripts/packages/cadjs/bin/implicit-artifact.mjs` |

Sources: [skills/implicit-cad/SKILL.md:1-4](), [skills/implicit-cad/scripts/packages/cadjs/bin/meshWorkerEntry.js:1-10]()

---

