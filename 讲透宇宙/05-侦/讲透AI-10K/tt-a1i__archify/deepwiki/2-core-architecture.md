<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/bin/archify.mjs](archify/bin/archify.mjs)
- [archify/bin/finalize.mjs](archify/bin/finalize.mjs)
- [archify/bin/visual-check.mjs](archify/bin/visual-check.mjs)
- [archify/references/authoring-contract.md](archify/references/authoring-contract.md)
- [archify/references/authoring-defaults.md](archify/references/authoring-defaults.md)
- [archify/references/delivery-contract.md](archify/references/delivery-contract.md)
- [archify/references/repository-authoring.md](archify/references/repository-authoring.md)
- [archify/renderers/architecture/routing.mjs](archify/renderers/architecture/routing.mjs)
- [archify/renderers/shared/generated-validators.mjs](archify/renderers/shared/generated-validators.mjs)
- [archify/schemas/README.md](archify/schemas/README.md)
- [archify/schemas/architecture.schema.json](archify/schemas/architecture.schema.json)
- [archify/schemas/common.schema.json](archify/schemas/common.schema.json)
- [archify/schemas/dataflow.schema.json](archify/schemas/dataflow.schema.json)
- [archify/schemas/lifecycle.schema.json](archify/schemas/lifecycle.schema.json)
- [archify/schemas/sequence.schema.json](archify/schemas/sequence.schema.json)
- [archify/schemas/workflow.schema.json](archify/schemas/workflow.schema.json)
- [test/cli.test.mjs](test/cli.test.mjs)
- [test/sequence-width-review.test.mjs](test/sequence-width-review.test.mjs)

</details>



The Archify system core implements a deterministic **Validate-Layout-Render** pipeline. Rather than depending on heuristic graph-drawing engines like Dagre or Graphviz, Archify relies on precise coordinate placement, layout geometry modules, and typed JSON intermediate representations (IR). This page provides a high-level overview of the internal structure, pipelines, schemas, geometry engines, and delivery mechanisms, linking to detailed child pages for each subsystem.

### The Validate-Layout-Render Pipeline

Every diagram execution—whether invoked through the command-line interface or via LLM agent tooling—passes through four core stages:

1. **Load & Validate**: The input file is parsed and validated against schema definitions using Ajv validators [archify/bin/archify.mjs:151-158](). Invalid structures immediately produce a `Structured Repair Receipt` with actionable diagnostics.
2. **Geometry Calculation**: Typed renderers compute absolute coordinates, layout grids, or row-stage positions [archify/renderers/dataflow/render-dataflow.mjs:23](), [archify/renderers/architecture/render-architecture.mjs:62-62]().
3. **Logical Validation**: Renderers evaluate composition and layout constraints, such as overlapping boundaries or route collisions [archify/test/layout-rules.test.mjs:6-7](). Specialized checks are run via compilers like workflow compilation [archify/renderers/workflow/render-workflow.mjs:14-17]().
4. **Template Injection**: The resulting SVG DOM, metadata, and configuration blocks are injected into the HTML asset container via output writers [archify/renderers/workflow/render-workflow.mjs:33-34]().

**System Data Flow Pipeline**
```mermaid
graph TD
    "JSONInput"["JSON IR File"] --> "CLI"["bin/archify.mjs"]
    "CLI" --> "Validate"["Load & Validate Schema"]
    "Validate" --> "Geometry"["Geometry Calculation renderers/*"]
    "Geometry" --> "Logical"["Logical Validation & Checks"]
    "Logical" --> "Render"["Template Injection writeDiagram"]
    "Render" --> "HTML"["Standalone HTML Artifact"]
    "Validate" --> "Receipt"["Structured Diagnostic Receipt"]
    "Logical" --> "Receipt"
```
Sources: [archify/bin/archify.mjs:151-158](), [archify/renderers/workflow/render-workflow.mjs:14-34](), [archify/renderers/dataflow/render-dataflow.mjs:23](), [archify/renderers/architecture/render-architecture.mjs:62-62](), [archify/test/layout-rules.test.mjs:6-7]()

---

### Architecture to Code Entity Mapping

To bridge natural language subsystem concepts with concrete implementation entities across the codebase, the following diagram maps architectural boundaries directly to their defining module paths and functions.

**System to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        CLI["CLI Dispatcher"]
        WFCompiler["Workflow Compiler"]
        GridPlacer["Grid Placement Engine"]
        Router["Orthogonal Router"]
        AtomicDeliverer["Atomic Delivery Guard"]
    end

    subgraph "Code Entity Space"
        ArchifyBin["bin/archify.mjs"]
        WorkflowRender["renderers/workflow/render-workflow.mjs"]
        ArchRender["renderers/architecture/render-architecture.mjs"]
        RouterMod["renderers/architecture/routing.mjs"]
        AtomicMod["renderers/shared/atomic-output.mjs"]
    end

    CLI --> ArchifyBin
    WFCompiler --> WorkflowRender
    GridPlacer --> ArchRender
    Router --> RouterMod
    AtomicDeliverer --> AtomicMod
```
Sources: [archify/bin/archify.mjs:1-34](), [archify/renderers/workflow/render-workflow.mjs:5-17](), [archify/renderers/architecture/render-architecture.mjs:62-62](), [archify/renderers/architecture/routing.mjs:24-75](), [archify/renderers/shared/atomic-output.mjs:1-22]()

---

### 2.1. CLI and Entry Points

The primary entry point is `bin/archify.mjs`, which coordinates sub-commands such as `render`, `validate`, `inspect`, `check`, `deliver`, `finalize`, `preview`, `compare`, `doctor`, `demo`, `guide`, `brands`, `migrate`, and `visual-check` [archify/bin/archify.mjs:13-34](). It handles argument parsing, process dispatch, preview server initialization, and output writing through shared helpers.

For details, see [CLI and Entry Points](#2.1).
Sources: [archify/bin/archify.mjs:13-34]()

---

### 2.2. JSON Intermediate Representation (IR) and Schemas

Archify uses a strictly versioned JSON IR format. Ten distinct diagram-type schemas and a shared common definitions schema (`schemas/common.schema.json`) govern input validation [archify/schemas/README.md:1-21](). This layer handles schema version policies, Ajv-generated validation bindings, migrations, and degraded fallback modes.

For details, see [JSON Intermediate Representation (IR) and Schemas](#2.2).
Sources: [archify/schemas/README.md:1-21](), [archify/schemas/common.schema.json:1-181]()

---

### 2.3. Shared Geometry and Layout Engine

Located under `renderers/shared/`, modules like `geometry.mjs`, `route-quality.mjs`, `text-fit.mjs`, `legend.mjs`, and `utils.mjs` provide pure geometric helpers [archify/renderers/architecture/routing.mjs:5-24](). They handle automatic port spreading, orthogonal routing, collision detection, and layout-report serialization.

For details, see [Shared Geometry and Layout Engine](#2.3).
Sources: [archify/renderers/architecture/routing.mjs:5-24]()

---

### 2.4. HTML Template and Theme Engine

Generated SVGs are embedded into `assets/template.html`. This engine includes a CSS-variable theming system supporting presets (`classic`, `signal-flow`, `blueprint`, `editorial`), a FOUC guard, embedded font assets, SVG slot injection, and client-side runtime handlers.

For details, see [HTML Template and Theme Engine](#2.4).
Sources: [archify/schemas/common.schema.json:21-26](), [archify/schemas/README.md:48-51]()

---

### 2.5. Architecture Delta

Implemented in `architecture-delta.mjs`, the delta subsystem compares two JSON IR snapshots to compute a change report categorized into Before, Delta, and After states. It supports the CLI `compare` command and generates detailed inspection receipts [archify/bin/archify.mjs:18-18]().

For details, see [Architecture Delta](#2.5).
Sources: [archify/bin/archify.mjs:18-18]()

---

### 2.6. Engineering Profiles and Repository Evidence

Opt-in validation overlays allow diagrams to reference actual source repositories. This includes deployment-ownership profiles and the Repository Evidence system, which binds commit-pinned source beacons, SRC links, and git blob verifications.

For details, see [Engineering Profiles and Repository Evidence](#2.6).
Sources: [archify/schemas/common.schema.json:134-147]()

---

### 2.7. Diagnostics and Delivery Contract

Archify enforces structured diagnostics with error codes, evidence paths, and supported fixes. The delivery contract manages atomic writes, pending journals, concurrency locks (`.archify-delivery-lock.json`), output recovery, update checks, and visual-check evidence capture [archify/bin/archify.mjs:13-25](), [archify/bin/visual-check.mjs:34-54]().

For details, see [Diagnostics and Delivery Contract](#2.7).
Sources: [archify/bin/archify.mjs:13-25](), [archify/bin/visual-check.mjs:34-54]()

---

### 2.8. Localization and Internationalization

Localization is handled via locale packs under `archify/locales/*.json` and `renderers/shared/i18n.mjs`. Through `meta.locale` and `meta.translations`, the viewer supports multi-language rendering while maintaining language continuity across documentation and artifacts [archify/references/authoring-contract.md:62-104]().

For details, see [Localization and Internationalization](#2.8).
Sources: [archify/references/authoring-contract.md:62-104]()

---

