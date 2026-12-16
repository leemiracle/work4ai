<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 3 Typed Renderers · fetched 2026-11-19 -->

# Typed Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [archify/renderers/architecture/labels.mjs](archify/renderers/architecture/labels.mjs)
- [archify/renderers/architecture/render-architecture.mjs](archify/renderers/architecture/render-architecture.mjs)
- [archify/renderers/dataflow/render-dataflow.mjs](archify/renderers/dataflow/render-dataflow.mjs)
- [archify/renderers/lifecycle/README.md](archify/renderers/lifecycle/README.md)
- [archify/renderers/lifecycle/render-lifecycle.mjs](archify/renderers/lifecycle/render-lifecycle.mjs)
- [archify/renderers/shared/geometry.mjs](archify/renderers/shared/geometry.mjs)
- [archify/renderers/shared/route-quality.mjs](archify/renderers/shared/route-quality.mjs)
- [archify/renderers/workflow/render-workflow.mjs](archify/renderers/workflow/render-workflow.mjs)
- [archify/scripts/check-render-output.mjs](archify/scripts/check-render-output.mjs)
- [test/lifecycle-layout.test.mjs](test/lifecycle-layout.test.mjs)

</details>



Archify provides ten specialized diagram renderers, each optimized for a specific technical domain. While the visual output and layout logic differ between types, they all share a unified **Validate-Layout-Render** lifecycle and common geometry infrastructure.

## Shared Lifecycle

Every typed renderer follows a consistent pipeline to transform a JSON Intermediate Representation (IR) into a standalone HTML/SVG artifact. This process is orchestrated by the CLI entry point and shared utility modules.

### 1. Validation
The pipeline begins by validating the input JSON. Validation occurs in two layers:
*   **Structural Validation**: Performed against schemas (e.g., `common.schema.json`) to ensure the JSON matches the schema definition.
*   **Logical/Layout Validation**: The renderer checks for domain-specific errors (e.g., node overlaps, label collisions) using hand-written rules in the `validate[Type]()` functions [archify/renderers/lifecycle/render-lifecycle.mjs:63-64](). Violations are reported via `throwDiagnosticProblems` [archify/renderers/shared/diagnostics.mjs:7-7](). The `layout-rules.test.mjs` file contains tests specifically for these hand-written layout rules [test/lifecycle-layout.test.mjs:1-4]().

### 2. Layout
Archify uses a "Constrained LLM-Placement" model. The renderer performs the mechanical math to convert high-level coordinates into SVG points:
*   **Coordinate Resolution**: Mapping `col`, `row`, or `lane` to pixel centers using internal `layout` constants [archify/renderers/architecture/render-architecture.mjs:63-79](), [archify/renderers/lifecycle/render-lifecycle.mjs:25-41]().
*   **Boundary Sizing**: Calculating bounding boxes for regions or stages based on the members they wrap [archify/renderers/architecture/render-architecture.mjs:110-139]().
*   **Text Fitting**: Estimating label widths (CJK-aware) to ensure they fit within node boundaries using `textUnits` [archify/renderers/shared/utils.mjs:3-3]() and `minimumNodeTextWidth` [archify/renderers/shared/text-fit.mjs:7-7]().

### 3. Rendering
The final stage injects computed SVG elements into the `assets/template.html` shell. This stage applies the "Two-Rect Pattern" for components and ensures correct Z-order (e.g., connections are often rendered before boxes to ensure proper layering) [archify/renderers/architecture/render-architecture.mjs:5-5](), [archify/renderers/shared/cli.mjs:4-4]().

Sources: [archify/renderers/lifecycle/render-lifecycle.mjs:63-64](), [archify/renderers/shared/diagnostics.mjs:7-7](), [test/lifecycle-layout.test.mjs:1-4](), [archify/renderers/architecture/render-architecture.mjs:63-79](), [archify/renderers/lifecycle/render-lifecycle.mjs:25-41](), [archify/renderers/architecture/render-architecture.mjs:110-139](), [archify/renderers/shared/utils.mjs:3-3](), [archify/renderers/shared/text-fit.mjs:7-7](), [archify/renderers/architecture/render-architecture.mjs:5-5](), [archify/renderers/shared/cli.mjs:4-4]()

---

## The Ten Renderer Types

### Architecture Renderer
Used for system components, cloud infrastructure, and security boundaries. It supports free-coordinate `pos` mode and a structured `grid` mode [archify/renderers/architecture/render-architecture.mjs:61-61](). It features the "30/50 rule" for automatic boundary padding [archify/renderers/architecture/render-architecture.mjs:68-71](). For details, see [Architecture Renderer](#3.1).
*   **Key File**: `renderers/architecture/render-architecture.mjs`

### Workflow Renderer
Optimized for process flows and approval chains. The v2 compiler treats every `col` as a logical rank in `0..5` and supports "exception lanes" for failure paths. For details, see [Workflow Renderer](#3.2).
*   **Key File**: `renderers/workflow/render-workflow.mjs`

### Sequence Renderer
Designed for API call chains. It manages participant lifelines and message Y-spacing. It uses segment bands to group interactions. For details, see [Sequence Renderer](#3.3).
*   **Key File**: `renderers/sequence/render-sequence.mjs`

### Data Flow Renderer
Focuses on data pipelines and PII isolation. It organizes components into 2–5 vertical stages with fixed column centers [archify/renderers/dataflow/render-dataflow.mjs:16-17](). For details, see [Data Flow Renderer](#3.4).
*   **Key File**: `renderers/dataflow/render-dataflow.mjs`

### Lifecycle Renderer
Specialized for state machines. It utilizes a band layout with a main path, arcs for loops and skips, and rows for other states based on their distance from the main path [archify/renderers/lifecycle/render-lifecycle.mjs:13-16](). For details, see [Lifecycle Renderer](#3.5).
*   **Key File**: `renderers/lifecycle/render-lifecycle.mjs`

### ERD and Class Renderers
These renderers are for Entity-Relationship Diagrams and Class Diagrams, respectively. They share a common legend contract. For details, see [ERD and Class Renderers](#3.6).
*   **Key Files**: `renderers/erd/render-erd.mjs`, `renderers/class/render-class.mjs`

### Tree, Timeline and Waterfall Renderers
These are newer renderers for hierarchical structures, events on a time axis, and request latency spans. For details, see [Tree, Timeline and Waterfall Renderers](#3.7).
*   **Key Files**: `renderers/tree/render-tree.mjs`, `renderers/timeline/render-timeline.mjs`, `renderers/waterfall/render-waterfall.mjs`

Sources: [archify/renderers/architecture/render-architecture.mjs:61-61](), [archify/renderers/architecture/render-architecture.mjs:68-71](), [archify/renderers/dataflow/render-dataflow.mjs:16-17](), [archify/renderers/lifecycle/render-lifecycle.mjs:13-16]()

---

## System Mapping: IR to Code

The following diagram illustrates how JSON IR fields are processed by specific code entities and geometry helpers.

**JSON IR to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / JSON Space"
        IR["JSON IR File"]
        L_COORD["pos / grid / mainPath / stages"]
        L_WRAP["wraps: ['id1', 'id2']"]
        L_TYPE["type: 'database'"]
        L_LABEL["label: 'My Label'"]
        L_SUBLABEL["sublabel: 'Details'"]
        L_TAG["tag: 'v1.0'"]
    end

    subgraph "Code Entity Space"
        RENDER["render-*.mjs"]
        GEOM["shared/geometry.mjs"]
        TEXT_FIT["shared/text-fit.mjs"]
        UTIL["shared/utils.mjs"]
        BRAND_MARKS["shared/brand-marks.mjs"]
        
        IR -->|parsed by| RENDER
        L_COORD -->|resolved by| RENDER
        L_WRAP -->|measured by| GEOM
        L_TYPE -->|mapped to class by| UTIL
        RENDER -->|validates fit with| TEXT_FIT
        L_LABEL -->|used by| TEXT_FIT
        L_SUBLABEL -->|used by| TEXT_FIT
        L_TAG -->|used by| TEXT_FIT
        L_LABEL -->|checked by| BRAND_MARKS
        L_SUBLABEL -->|checked by| BRAND_MARKS
        L_TAG -->|checked by| BRAND_MARKS
    end
```
Sources: [archify/renderers/shared/geometry.mjs:10-12](), [archify/renderers/shared/text-fit.mjs:7-7](), [archify/renderers/shared/utils.mjs:3-3](), [archify/renderers/architecture/render-architecture.mjs:44-49](), [archify/renderers/lifecycle/render-lifecycle.mjs:25-26](), [archify/renderers/shared/brand-marks.mjs:8-8]()

---

## Renderer Dispatch Logic

The CLI dispatches to the correct renderer based on the `diagram_type` found in the JSON IR. Each renderer uses `loadDiagramWithBrandMarks` to initialize its specific environment.

**CLI Dispatch Logic**
```mermaid
graph LR
    subgraph "CLI Entry (bin/archify.mjs)"
        START["CLI Start"]
        LOAD["loadDiagramWithBrandMarks()"]
        DISPATCH{"Renderer Dispatch"}
    end

    subgraph "Typed Renderers"
        R_ARCH["render-architecture.mjs"]
        R_WORK["render-workflow.mjs"]
        R_SEQ["render-sequence.mjs"]
        R_DATA["render-dataflow.mjs"]
        R_LIFE["render-lifecycle.mjs"]
        R_ERD["render-erd.mjs"]
        R_CLASS["render-class.mjs"]
        R_TREE["render-tree.mjs"]
        R_TIME["render-timeline.mjs"]
        R_WATER["render-waterfall.mjs"]
    end

    START --> LOAD
    LOAD --> DISPATCH
    DISPATCH -->|"diagramType: 'architecture'"| R_ARCH
    DISPATCH -->|"diagramType: 'workflow'"| R_WORK
    DISPATCH -->|"diagramType: 'sequence'"| R_SEQ
    DISPATCH -->|"diagramType: 'dataflow'"| R_DATA
    DISPATCH -->|"diagramType: 'lifecycle'"| R_LIFE
    DISPATCH -->|"diagramType: 'erd'"| R_ERD
    DISPATCH -->|"diagramType: 'class'"| R_CLASS
    DISPATCH -->|"diagramType: 'tree'"| R_TREE
    DISPATCH -->|"diagramType: 'timeline'"| R_TIME
    DISPATCH -->|"diagramType: 'waterfall'"| R_WATER
```
Sources: [archify/renderers/workflow/render-workflow.mjs:8-12](), [archify/renderers/lifecycle/render-lifecycle.mjs:19-23](), [archify/renderers/architecture/render-architecture.mjs:54-59](), [archify/renderers/dataflow/render-dataflow.mjs:8-12]()

---

