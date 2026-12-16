<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 5 Import & Export · fetched 2026-11-19 -->

# Import & Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/import-drawio.md](commands/import-drawio.md)
- [commands/import-excalidraw.md](commands/import-excalidraw.md)
- [commands/import-mermaid.md](commands/import-mermaid.md)
- [scripts/verify-drawio-import.py](scripts/verify-drawio-import.py)
- [skills/diagram-design/assets/template-motion.html](skills/diagram-design/assets/template-motion.html)
- [skills/diagram-design/references/export.md](skills/diagram-design/references/export.md)
- [skills/diagram-design/references/import-drawio.md](skills/diagram-design/references/import-drawio.md)
- [skills/diagram-design/references/output-spec.md](skills/diagram-design/references/output-spec.md)
- [skills/diagram-design/scripts/drawio_extract.py](skills/diagram-design/scripts/drawio_extract.py)

</details>





This page provides a high-level overview of the import and export pipelines within the `diagram-design` codebase. The system focuses on a "redraw not render" philosophy, meaning that imported diagrams are reinterpreted and redrawn according to the system's design principles, rather than simply being converted. This process relies on an Intermediate Representation (IR) to capture the semantic meaning of diagrams, and a fidelity ledger to track changes during import.

The import pipeline supports `draw.io`, `Mermaid`, and `Excalidraw` formats, extracting their core structural and semantic information into a standardized IR. This IR then informs the redrawing process, which applies the `diagram-design`'s visual language and layout rules. The export pipeline allows these redrawn diagrams to be saved as `SVG` or `PNG` files, suitable for various uses.

## Redraw Not Render Philosophy

The core principle behind `diagram-design`'s import functionality is "redraw not render" [skills/diagram-design/references/import-drawio.md:5-7](). This means that when a diagram is imported from an external format like `draw.io`, `Mermaid`, or `Excalidraw`, the system does not attempt to replicate the original diagram's visual appearance, layout, or styling. Instead, it extracts the semantic content—nodes, edges, relationships, and grouping—and then redraws a *new* diagram using `diagram-design`'s own design system and layout rules [skills/diagram-design/references/import-drawio.md:5-7](). This ensures consistency with the project's editorial quality and visual language, as defined in the [Design System](#2).

Sources:
- [skills/diagram-design/references/import-drawio.md:5-7]()

## Intermediate Representation (IR)

At the heart of the import process is the Intermediate Representation (IR). This is a standardized data model that captures the essential structural and semantic information of a diagram, regardless of its original source format. The `draw.io`, `Mermaid`, and `Excalidraw` extractors all produce this IR.

The IR for Mermaid diagrams, for example, includes `Node` and `Edge` dataclasses [skills/diagram-design/scripts/mermaid_extract.py:60-84](), along with a `Diagram` dataclass that aggregates these elements and provides analytical insights like `containers`, `max_depth`, `has_cycle`, and `orphans` [skills/diagram-design/scripts/mermaid_extract.py:87-102](). Similarly, the `draw.io` extractor flattens the `mxGraphModel` into absolute-positioned nodes and edges, reporting structural signals like `hubs`, `containers`, `depth`, `cycles`, and `leaf clusters` [skills/diagram-design/scripts/drawio_extract.py:4-10](). This common representation allows the system to process and redraw diagrams uniformly.

```mermaid
graph TD
    A[".drawio, .drawio.png, .drawio.svg"] --> B{drawio_extract.py};
    B --> C["draw.io IR (nodes, edges, hubs, containers, depth, cycles)"];
    D[".mmd, .mermaid, Markdown fenced blocks"] --> E{mermaid_extract.py};
    E --> F["Mermaid IR (nodes, edges, fragments, notes, analysis)"];
    X[".excalidraw, .excalidraw.json"] --> Y{excalidraw_extract.py};
    Y --> Z["Excalidraw IR (elements, bindings, groups)"];

    C --> G["Intermediate Representation (IR)"];
    F --> G;
    Z --> G;

    G --> H["Redraw Logic (applying design system)"];
    H --> I["Generated HTML"];
    I --> J["Export: SVG & PNG"];

    subgraph Import Pipeline
        A -- "Input Files" --> B;
        D -- "Input Files" --> E;
        X -- "Input Files" --> Y;
        B -- "Extract" --> C;
        E -- "Extract" --> F;
        Y -- "Extract" --> Z;
        C -- "Standardize" --> G;
        F -- "Standardize" --> G;
        Z -- "Standardize" --> G;
    end

    subgraph Redraw & Export Pipeline
        G -- "Process" --> H;
        H -- "Output" --> I;
        I -- "Convert" --> J;
    end
```
**Diagram: Import and Export Pipeline Overview**

Sources:
- [skills/diagram-design/scripts/mermaid_extract.py:60-84]()
- [skills/diagram-design/scripts/mermaid_extract.py:87-102]()
- [skills/diagram-design/scripts/drawio_extract.py:4-10]()

## The Four Dials

When importing a diagram, the system uses "four dials" to determine the characteristics of the output [skills/diagram-design/references/output-spec.md:5-10](). These dials are set *before* redrawing, as they influence the layout, type ramp, node count, and wording.

1.  **Format**: Specifies the output file type (`html`, `svg`, `png`, or `html+png`) [skills/diagram-design/references/output-spec.md:18-22]().
2.  **Size**: Determines the canvas `viewBox` and overall dimensions, with presets like `doc-inline`, `slide-16x9`, or `fit` [skills/diagram-design/references/output-spec.md:41-55]().
3.  **Detail level**: Controls the complexity of the diagram, ranging from `faithful` (reproducing every element) to `balanced` or `simplified` (compressing elements) [skills/diagram-design/references/output-spec.md:9-9]().
4.  **Audience**: Adjusts the technicality of the wording, with options like `engineer`, `mixed`, or `executive` [skills/diagram-design/references/output-spec.md:10-10]().

These dials allow for flexible output tailored to specific use cases, such as a blog post, a presentation deck, or a technical hand-off [skills/diagram-design/references/output-spec.md:28-36]().

Sources:
- [skills/diagram-design/references/output-spec.md:5-10]()
- [skills/diagram-design/references/output-spec.md:18-22]()
- [skills/diagram-design/references/output-spec.md:41-55]()
- [skills/diagram-design/references/output-spec.md:9-9]()
- [skills/diagram-design/references/output-spec.md:10-10]()
- [skills/diagram-design/references/output-spec.md:28-36]()

## Fidelity Ledger

During the import and redrawing process, especially when applying detail levels or simplifying complex diagrams, elements from the original source might be merged, collapsed, or dropped. The "fidelity ledger" is a mechanism to report these changes back to the user [commands/import-mermaid.md:51-51](). This ensures transparency about how the original diagram's content has been interpreted and transformed. For example, the `output-spec.md` details a "degrade ladder" for the `detail` level, where decorative cells, exact duplicates, leaf clusters, and low-impact elements are progressively removed to fit a budget [skills/diagram-design/references/output-spec.md:101-109](). Any such cuts are recorded in the fidelity ledger.

Sources:
- [commands/import-mermaid.md:51-51]()
- [skills/diagram-design/references/output-spec.md:101-109]()

## Import Pipeline

The import pipeline handles various source formats, extracting their content into the Intermediate Representation. A crucial aspect of this pipeline is the "trust boundary," which dictates that the system never executes or renders untrusted content from the source files [skills/diagram-design/references/import-mermaid.md:48-48]().

### Draw.io Import

The `draw.io` import process handles `.drawio`, `.drawio.png`, and `.drawio.svg` files. The `scripts/drawio_extract.py` script is responsible for decompressing and parsing these files, which often contain deflate+base64 payloads or embedded XML within PNG/SVG images [skills/diagram-design/scripts/drawio_extract.py:4-10](). The extractor outputs an IR that includes nodes, edges, and structural information like hubs and containers. The `commands/import-drawio.md` slash command provides the interface for users to initiate this import.

For details, see [Draw.io Import](#5.1).

Sources:
- [skills/diagram-design/scripts/drawio_extract.py:4-10]()
- [commands/import-drawio.md]()

### Mermaid Import

The `Mermaid` import process supports `.mmd`, `.mermaid`, and Markdown files containing fenced `mermaid` blocks. The `skills/diagram-design/scripts/mermaid_extract.py` script parses these sources, supporting grammars such as `flowchart`, `sequenceDiagram`, `stateDiagram-v2`, and `erDiagram` [skills/diagram-design/scripts/mermaid_extract.py:36-36](). It generates an IR that includes nodes, edges, fragments, and notes, while enforcing resource limits like `MAX_SOURCE_BYTES`, `MAX_NODES`, and `MAX_EDGES` to prevent adversarial inputs [skills/diagram-design/scripts/mermaid_extract.py:33-35](). The `commands/import-mermaid.md` slash command is used to trigger this import.

For details, see [Mermaid Import](#5.2).

Sources:
- [skills/diagram-design/scripts/mermaid_extract.py:36-36]()
- [skills/diagram-design/scripts/mermaid_extract.py:33-35]()
- [commands/import-mermaid.md]()

### Excalidraw Import

The `Excalidraw` import process handles `.excalidraw` and `.excalidraw.json` scene files. The `skills/diagram-design/scripts/excalidraw_extract.py` script parses the JSON structure, converting Excalidraw elements and bindings into the system's node-edge IR. It includes sanitization and verification steps to ensure data integrity and prevent issues from untrusted input [commands/import-excalidraw.md:47-48](). The `commands/import-excalidraw.md` slash command is the primary way to import Excalidraw scenes.

For details, see [Excalidraw Import](#5.3).

Sources:
- [commands/import-excalidraw.md:47-48]()
- [commands/import-excalidraw.md]()

## Export Pipeline

Once a diagram has been redrawn into HTML according to the `diagram-design`'s principles, it can be exported to `SVG` or `PNG` formats. The export process is initiated via the `commands/export-diagram.md` slash command and is detailed in `references/export.md`.

### SVG & PNG Export

The export pipeline converts the generated HTML diagram into either an `SVG` or `PNG` file. For `SVG` export, the system extracts the first `<svg>` node from the HTML, ensures it's standalone, and injects Google Fonts `@import` rules to maintain typography [skills/diagram-design/references/export.md:29-40](). It also namespaces `<defs>` IDs to prevent conflicts when multiple SVGs are embedded in a single document [skills/diagram-design/references/export.md:65-66](), and normalizes `rgba()` colors for compatibility with strict SVG 1.1 consumers like PowerPoint [skills/diagram-design/references/export.md:67-78](). For `PNG` export, Playwright's headless Chromium is used to render the original HTML and capture a screenshot of only the `<svg>` element's bounding box, ensuring a transparent background and crisp output via `device_scale_factor` [skills/diagram-design/references/export.md:50-54](). The export process also handles various size presets and edge cases.

For details, see [Export: SVG & PNG](#5.4).

Sources:
- [skills/diagram-design/references/export.md:29-40]()
- [skills/diagram-design/references/export.md:65-66]()
- [skills/diagram-design/references/export.md:67-78]()
- [skills/diagram-design/references/export.md:50-54]()
- [commands/export-diagram.md]()

---

