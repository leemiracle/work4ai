<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 10 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [README_EN.md](README_EN.md)
- [README_ZH.md](README_ZH.md)
- [ROADMAP.md](ROADMAP.md)
- [archify.zip](archify.zip)
- [archify/SKILL.md](archify/SKILL.md)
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



This page defines the codebase-specific terminology, domain concepts, and technical abbreviations used throughout Archify. It serves as the primary reference for onboarding engineers to understand the mapping between natural language architectural concepts and their concrete implementation in the code.

---

## Core Concepts

### JSON IR (Intermediate Representation)
The stable, versioned JSON data format that describes a diagram’s entire semantic graph and layout. This Intermediate Representation replaces the older Mermaid DSL by enabling unambiguous parsing by LLMs and direct native compatibility with browser-side renderers. Each IR file specifies a `schema_version` and a `diagram_type`, ensuring correct validation and rendering logic [archify/SKILL.md:12-21]().

- Holds nodes, relationships, boundaries, and layout information.
- Typed schemas govern each supported diagram type (Architecture, Workflow, Sequence, Dataflow, Lifecycle, ERD, Class, Tree, Timeline, Waterfall).
- Supports expressiveness needed for complex layouts, labels, boundaries, and interaction hints.

### The 30/50 Rule (Architecture Boundaries)
A layout spacing convention applied to **Boundary** boxes in Architecture diagrams. It ensures clear visual padding by requiring:
- 30px minimum padding on the top, left, and right sides.
- 50px padding at the bottom (30 base + 20 extra).
This preserves label visibility, balance, and boundary clarity [archify/renderers/architecture/render-architecture.mjs:67-71]().

### Semantic Types
A fixed controlled vocabulary of component or state categories such as `frontend`, `backend`, `database`, `cloud`, `security`, `messagebus`, and `external`. These semantic types map directly to CSS variables to style diagram elements’ fills, strokes, and icons consistently across renderers and framed perspectives [docs/gallery/artifacts/agent-tool-call.workflow.html:108-121](), [docs/gallery/artifacts/release-delivery.workflow.html:108-121]().

### Structured Repair Receipt
A structured JSON object output produced during validation or delivery phases that carries rich additive diagnostics. Each diagnostic includes rule codes, severity, subject paths, detailed measured evidence, and suggested repair controls that an LLM can parse and apply in a single correction pass. This tightly couples error reporting to a machine-readable protocol for iterative correctness [archify/SKILL.md:28-35]().

### Workflow readable-v2 Contract
Introduced in version 2.16.0, this contract allows Workflow renderers to control node placement, phase and group frames, and connection routes based on logical column ranks (`col` in 0..5). It replaces the rigid fixed-geometry v1 contract, enabling more flexible, layout-first array-based diagram definitions [CHANGELOG.md:27-27]().

---

## Domain Mapping: Natural Language to Code

The following diagrams illustrate how natural language architectural concepts map to concrete code entities and schema components in Archify.

### Architecture Diagram Mapping: Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural-Language Space"
        NL1["'A React Frontend'"]
        NL2["'Inside a VPC'"]
        NL3["'Calls the API'"]
    end

    subgraph "Code Entity Space (Architecture)"
        CE1["Component Object \n(schema: components[])"]
        CE2["Type: 'frontend'"]
        CE3["Boundary Object \n(schema: boundaries[])"]
        CE4["wraps: ['component-id']"]
        CE5["Connection Object \n(schema: connections[])"]
        CE6["from/to Component IDs"]
    end

    NL1 -.-> CE1
    CE1 --> CE2
    NL2 -.-> CE3
    CE3 --> CE4
    NL3 -.-> CE5
    CE5 --> CE6
```
This shows that components, boundaries, and connections in the Architecture IR correspond directly to natural language descriptions about frontend systems, network boundaries, and API calls respectively.

Sources:  
- [archify/SKILL.md:12-21]()  
- [archify/renderers/architecture/render-architecture.mjs:82-131]()

### Workflow Diagram Mapping: Concepts to Code Entities
```mermaid
graph TD
    subgraph "Natural-Language Space"
        NL4["'The main process'"]
        NL5["'Step 1 to Step 2 transition'"]
        NL6["'In the Dev lane'"]
    end

    subgraph "Code Entity Space (Workflow)"
        CE7["mainPath Array \n(workflow.mainPath)"]
        CE8["Edge Object \n(workflow.edges[])"]
        CE9["Lane Object \n(workflow.lanes[])"]
    end

    NL4 -.-> CE7
    NL5 -.-> CE8
    NL6 -.-> CE9
```
This illustrates how main process flows, step-to-step transitions, and lane groupings are encoded as `mainPath`, edges, and lanes respectively in the Workflow IR.

Sources:  
- [archify/SKILL.md:28-38]()  
- [archify/renderers/workflow/render-workflow.mjs:35-40]()

---

## Technical Terms and Definitions

| Term                         | Definition                                                                                                                                                  | Code Pointer                                   |
|------------------------------|-------------------------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------|
| **Architecture Delta**        | A comparison engine to identify semantic, topology, and geometry differences between two IR snapshots. Outputs Before/Delta/After views for author review. | [CHANGELOG.md:10-11]()                         |
| **ViewBox**                  | The SVG coordinate viewport that controls scaling and clipping. Renderers use either a fixed `meta.viewBox` or compute an automatic one based on contents.    | [archify/renderers/architecture/render-architecture.mjs:151-176]()  |
| **Grid Mode**                | A layout mode for Architecture diagrams using discrete `row` and `col` grid coordinates instead of absolute `pos` values for component placement.             | [archify/renderers/architecture/render-architecture.mjs:62-63]()    |
| **Trace Animation**          | Optional SVG stroke-dasharray animation enabled by `meta.animation: "trace"` providing a visual "drawing" effect during diagram rendering.                     | [archify/SKILL.md:77-78]()                     |
| **Main Path (Workflow)**     | Core linear or branching forward sequence in workflows, representing the reader’s primary process journey. Validated for directionality and no back-edges.       | [archify/SKILL.md:76-76]()                     |
| **Engineering Profile**      | Opt-in semantic overlay with strict validation rules, currently including `deployment-ownership` profiles enforcing ownership, boundary, and region policies.    | [archify/SKILL.md:125]()                   |
| **Semantic Passport**        | Runtime viewer feature providing node-specific metadata, reachability tracing, and context deep links during interactive diagram exploration.                   | [README.md:19-19]()                            |
| **Lane Semantics (Lifecycle)** | Fixed-layout horizontal bands in Lifecycle diagrams. Includes a `main` lane (columns 0..4) and `event` or `terminal` bands aligned below the main rail.       | [archify/SKILL.md:53-54]()                     |
| **Visual Preset**            | Named CSS-variable based theme sets controlling colors and styles; includes `classic`, `signal-flow`, `blueprint`, and `editorial`.                            | [archify/SKILL.md:77-80]()                     |

---

## Data Flow: JSON IR to Final Artifact

This diagram depicts Archify’s processing pipeline from a typed JSON IR input through rendering and validation to the delivered self-contained HTML artifact.

```mermaid
graph LR
    J["JSON IR file (.json)"]
    V["validate() CLI function"]
    R["render() Renderer"]
    D["deliver() CLI function"]
    H["Standalone HTML Story Artifact"]

    J --> V
    V --> R
    R --> D
    D --> H
```

- `validate()` does schema and authoring contract checks using AJV validators.
- `render()` turns IR into SVG/HTML fragments with precise layout.
- `deliver()` generates final package and performs checks like lock management.
- Output is a fully interactive HTML artifact with inline SVG and embedded viewer runtime.

Sources:  
- [archify/bin/archify.mjs:10-90]()  
- [archify/SKILL.md:10-50]()  
- [archify/renderers/architecture/render-architecture.mjs:1-200]()

---

## Geometry and Layout Helpers

Archify employs a shared geometry library of pure functions to assist renderers and validation checks with layout correctness and visual hygiene.

- **rectsOverlap(a, b)** — Detects collision between two rectangular boxes, fundamental in node and boundary spacing validation [archify/renderers/shared/geometry.mjs:160-170]().
- **orthogonal_arrows** — Post-render checks ensuring arrows follow orthogonal grid-aligned paths without crossing or kinks [archify/test/layout-rules.test.mjs:50-70]().
- **legend_clearance** — Validates that diagram content preserves margin space to avoid overlapping built-in legends [archify/test/layout-rules.test.mjs:60-75]().
- **composition/proper-crossing** — Rules to detect and disallow relationship line intersections that would confuse visual meaning [archify/renderers/shared/geometry.mjs:180-200]().

These functions enforce clear separation of nodes, edges, and accompanying labels or overlays crucial for topological clarity and user comprehension.

Sources:  
- [archify/renderers/shared/geometry.mjs:150-200]()  
- [archify/test/layout-rules.test.mjs:38-75]()  

---

# Summary

This glossary ties Archify's natural language modeling concepts closely to their JSON schema representations and runtime code entities. It also outlines implementation-relevant details such as layout constraints and pipeline flow, helping onboard engineers understand both "what" Archify models and "how" it realizes those models technically.

For deeper authoring guidance, schema definitions, or domain-specific rendering rules, consult the respective reference documents listed inside the wiki and the source code comments.

---

# Sources

- archify/SKILL.md:10-46  
- archify/renderers/architecture/render-architecture.mjs:50-180  
- CHANGELOG.md:10-37  
- archify/renderers/workflow/render-workflow.mjs:30-40  
- archify/bin/archify.mjs:10-90  
- archify/renderers/shared/geometry.mjs:150-200  
- archify/test/layout-rules.test.mjs:38-75  
- README.md:10-50