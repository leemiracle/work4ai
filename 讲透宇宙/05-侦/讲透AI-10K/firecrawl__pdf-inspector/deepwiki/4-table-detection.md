<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 4 Table Detection · fetched 2026-11-19 -->

# Table Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/tables/format.rs](src/tables/format.rs)
- [src/tables/grid.rs](src/tables/grid.rs)
- [src/tables/mod.rs](src/tables/mod.rs)
- [src/types.rs](src/types.rs)

</details>



The table detection system in `pdf-inspector` is a multi-strategy pipeline designed to identify tabular structures by combining geometric evidence (rectangles and lines), semantic metadata (Tagged PDF structure), and layout heuristics (alignment and gaps). 

The pipeline operates on a per-page basis, attempting to reconcile physical page markings with extracted `TextItem` objects [src/types.rs:98-145](). It is orchestrated primarily within the `markdown` coordination layer, which evaluates which detection strategy yields the highest fidelity for a given page region.

## Detection Pipeline Overview

The system does not rely on a single algorithm. Instead, it executes multiple strategies in a hierarchical fallback sequence or in parallel to find the best fit for the page layout.

### High-Level Flow
1.  **Structure Tree Detection**: If the PDF is "Tagged," it first attempts to use internal `/Table` tags via `detect_tables_from_struct_tree` [src/tables/mod.rs:24]().
2.  **Geometric Detection**:
    *   **Rectangle-Based**: Identifies tables by clustering background fill rectangles or border boxes using `detect_tables_from_rects` [src/tables/mod.rs:23]().
    *   **Line-Based**: Identifies tables by analyzing vector line segments (path painting operators) via `detect_tables_from_lines` [src/tables/mod.rs:18]().
3.  **Heuristic Detection**: Falls back to analyzing text alignment, horizontal gaps, and font consistency via `detect_tables` [src/tables/mod.rs:14]() to infer tables without visible borders.
4.  **Specialized Handlers**: Includes logic for "calendar-style" layouts via `try_build_rect_guided_table` [src/tables/mod.rs:37-186]() and financial data tokenization in `financial.rs` [src/tables/mod.rs:9]().

### Data Flow Diagram: Code Entity Space
The following diagram illustrates how the different detection modules interact and which code entities are responsible for the transformation from raw items to a `Table` structure.

```mermaid
graph TD
    subgraph "InputSpace"
        TI["TextItem (types.rs)"]
        GR["PdfRect (types.rs)"]
        GL["PdfLine (types.rs)"]
        ST["Structure Tree (structure_tree.rs)"]
    end

    subgraph "DetectionLogic"
        DS["detect_tables_from_struct_tree (detect_struct.rs)"]
        DR["detect_tables_from_rects (detect_rects.rs)"]
        DL["detect_tables_from_lines (detect_lines.rs)"]
        DH["detect_tables (detect_heuristic.rs)"]
        RGT["try_build_rect_guided_table (tables/mod.rs)"]
    end

    subgraph "Assembly"
        GRID["find_column_boundaries (grid.rs)"]
        T["Table Struct (tables/mod.rs)"]
    end

    TI --> DS & DR & DL & DH & RGT
    ST --> DS
    GR --> DR & RGT
    GL --> DL
    
    DS & DR & DL & DH --> GRID
    GRID --> T
    RGT --> T
```
**Sources:** [src/tables/mod.rs:1-37](), [src/tables/mod.rs:5-12](), [src/types.rs:78-145](), [src/tables/grid.rs:7-10]()

---

## Strategy 1: Rectangle-Based Detection
This strategy targets tables that use background shading (row stripes) or explicit cell borders drawn as closed rectangles. It uses a `UnionFind` clustering algorithm to group adjacent or overlapping rectangles into a single table region.

*   **Key Function**: `detect_tables_from_rects` [src/tables/mod.rs:23]()
*   **Mechanism**: It filters out noise and validates clusters based on "content density"—ensuring the rectangles actually contain text. It also supports `RectHintRegion` for guided detection [src/tables/mod.rs:23]().
*   **Special Case**: `try_build_rect_guided_table` [src/tables/mod.rs:37-40]() handles "Calendar" layouts where text items might be merged (e.g., "10 11 12") across cell boundaries. It derives column boundaries from rect X positions [src/tables/mod.rs:45-57]() and interpolates missing boundaries for gaps [src/tables/mod.rs:66-88]().

For details, see [Rectangle-Based Table Detection](#4.1).

**Sources:** [src/tables/mod.rs:22-23](), [src/tables/mod.rs:37-88](), [src/tables/mod.rs:131-153]()

---

## Strategy 2: Line-Based Detection
When a table is defined by individual horizontal and vertical vector lines (common in legacy PDF generators), this module reconstructs the grid.

*   **Key Function**: `detect_tables_from_lines` [src/tables/mod.rs:18]()
*   **Mechanism**: It performs "line snapping" to account for floating-point inaccuracies. It uses `detect_vector_grid_tables_from_lines` [src/tables/mod.rs:20]() to identify explicit grids formed by intersecting segments. It also detects dense line charts to avoid misidentifying them as tables via `detect_dense_line_chart_regions` [src/tables/mod.rs:19-21]().

For details, see [Line-Based Table Detection](#4.2).

**Sources:** [src/tables/mod.rs:18-21]()

---

## Strategy 3: Heuristic & Structure Tree Detection
This layer handles both perfectly tagged documents and completely "borderless" tables.

*   **Structure Tree**: Uses the `StructTreeRoot` to find `Table`, `TR`, and `TD` elements via `detect_tables_from_struct_tree` [src/tables/mod.rs:24](). This is the highest precision method when available.
*   **Heuristics**: Uses gap-histogram analysis and font consistency via `detect_tables` [src/tables/mod.rs:14](). It includes checks like `is_table_of_contents` [src/tables/mod.rs:16]() to avoid misclassifying TOCs as standard tables.
*   **Grid Computation**: `find_column_boundaries` [src/tables/grid.rs:7-10]() uses a bimodal gap-histogram to distinguish within-column jitter from between-column spacing [src/tables/grid.rs:34-68]().
*   **Financial Splitting**: Logic in `financial.rs` [src/tables/mod.rs:9]() can split a single `TextItem` containing multiple numbers into separate cells if they align with detected column boundaries.

For details, see [Heuristic and Structure-Tree Table Detection](#4.3).

**Sources:** [src/tables/mod.rs:5-17](), [src/tables/mod.rs:24](), [src/tables/grid.rs:7-68]()

---

## Formatting and Output
Once a table is detected and its grid is populated, it is formatted for AI consumption.

*   **Markdown Conversion**: `table_to_markdown` [src/tables/format.rs:5-60]() converts the `Table` struct into a compact Markdown representation.
*   **TOC Handling**: `format_toc_as_list` [src/tables/format.rs:83-149]() treats Table of Contents specially, emitting them as flat lists to maintain alignment between titles and page numbers [src/tables/format.rs:10-18]().
*   **Cell Cleanup**: `clean_table_cells` [src/tables/format.rs:21]() merges continuation rows and extracts footnotes before rendering.
*   **Validation**: `is_complete_data_table` [src/tables/format.rs:68-75]() ensures a detected table has a header and sufficient body rows/columns before it is considered valid for downstream tasks like OCR routing.

### System Integration Diagram
This diagram shows how the `Table` struct is integrated into the final document generation.

```mermaid
graph LR
    subgraph "DetectionLayer"
        DR["detect_rects.rs"]
        DL["detect_lines.rs"]
        DH["detect_heuristic.rs"]
        DS["detect_struct.rs"]
    end

    subgraph "DataStructure"
        T["Table (tables/mod.rs)"]
    end

    subgraph "OutputLayer"
        MD["table_to_markdown (format.rs)"]
        SC["cells_to_markdown (structured.rs)"]
    end

    DR & DL & DH & DS --> T
    T --> SC
    SC --> MD
    MD --> OUT["Final Markdown String"]
```
**Sources:** [src/tables/mod.rs:28-29](), [src/tables/format.rs:5-60](), [src/tables/structured.rs:29]()

**Sources:**
- `src/tables/mod.rs`: [1-208]()
- `src/tables/format.rs`: [1-149]()
- `src/tables/grid.rs`: [1-159]()
- `src/types.rs`: [78-145]()

---

