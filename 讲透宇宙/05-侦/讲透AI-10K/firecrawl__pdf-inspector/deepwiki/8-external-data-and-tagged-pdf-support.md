<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 8 External Data and Tagged PDF Support · fetched 2026-11-19 -->

# External Data and Tagged PDF Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/adobe_korea1.rs](src/adobe_korea1.rs)
- [src/extractor/fonts.rs](src/extractor/fonts.rs)
- [src/glyph_names.rs](src/glyph_names.rs)
- [src/structure_tree.rs](src/structure_tree.rs)
- [src/tounicode.rs](src/tounicode.rs)

</details>



This section provides an overview of how `pdf-inspector` handles data external to the primary PDF content stream, including Adobe-licensed character maps (CMaps) for CJK languages and the semantic structure tree used in Tagged PDFs.

## Overview

While most PDF extraction relies on parsing content streams and internal font dictionaries, high-fidelity extraction—especially for CJK (Chinese, Japanese, Korean) documents and semantically complex layouts—requires additional data sources:

1.  **External Font Data**: Binary CMap files provided by Adobe are used to decode Character IDs (CIDs) when a PDF font lacks an internal `ToUnicode` map or uses standard predefined encodings.
2.  **Tagged PDF Structure**: The `/StructTreeRoot` provides a logical hierarchy (headings, tables, lists) that `pdf-inspector` uses to override geometric heuristics.

### System Integration

The following diagram illustrates how external assets and structure tree parsing integrate into the core extraction pipeline.

**Data Integration Pipeline**
```mermaid
graph TD
    subgraph "External_Assets"
        ["external/bcmaps/"] -- "169 Binary CMaps" --> ["BUILTIN_CMAPS"]
        ["adobe_korea1.rs"] -- "CID-to-Unicode" --> ["lookup_korea1()"]
    end

    subgraph "Code_Entity_Space"
        ["lopdf::Document"] -- "Catalog" --> ["StructTree::from_doc()"]
        ["StructTree::from_doc()"] -- "Parses" --> ["StructElement"]
        ["StructElement"] -- "MCID Mapping" --> ["mcid_to_roles()"]
        
        ["BUILTIN_CMAPS"] -- "Decodes" --> ["ToUnicodeCMap"]
        ["lookup_korea1()"] -- "Binary Search" --> ["ADOBE_KOREA1_CID_TO_UNICODE"]
        
        ["mcid_to_roles()"] -- "Enriches" --> ["TextItem"]
    end

    subgraph "Output_Logic"
        ["TextItem"] -- "Semantic Role" --> ["detect_struct.rs"]
        ["detect_struct.rs"] -- "Builds" --> ["Table"]
    end
```
**Sources:** [src/structure_tree.rs:1-10](), [src/adobe_korea1.rs:1-12](), [src/tounicode.rs:14-16]()

The font engine also employs a scoring mechanism to choose between different character mapping strategies when a font provides conflicting or sparse information.

**Font Decoding Decision Space**
```mermaid
graph TD
    subgraph "src/extractor/fonts.rs"
        ["CMapDecisionCache"] -- "Tracks" --> ["CMapDecision"]
        ["CMapDecision"] -- "Stores" --> ["primary_sample"]
        ["CMapDecision"] -- "Stores" --> ["remapped_sample"]
        ["CMapDecisionCache::consider()"] -- "Calls" --> ["score_text()"]
        ["score_text()"] -- "Result" --> ["CMapChoice"]
    end

    subgraph "src/tounicode.rs"
        ["build_cmap_entry_from_stream()"] -- "Orchestrates" --> ["ToUnicodeCMap::parse()"]
        ["build_cmap_entry_from_stream()"] -- "Fallback" --> ["build_fallback_cmap_for_type0()"]
        ["build_cmap_entry_from_stream()"] -- "Fallback" --> ["build_fallback_cmap_for_simple()"]
    end
```
**Sources:** [src/extractor/fonts.rs:17-64](), [src/tounicode.rs:32-95]()

---

## Child Pages

### [CJK CMaps and External Font Data](#8.1)
This page details the handling of CJK encodings using the 169 Adobe-licensed binary CMap files stored in `external/bcmaps/`. In WASM environments, these are embedded via `BUILTIN_CMAPS` [src/tounicode.rs:14-16](). It covers the loading of families such as `Adobe-Japan1`, `Adobe-CNS1`, `Adobe-GB1`, and `Adobe-Korea1`. It also explains the supplemental mapping provided in `src/adobe_korea1.rs` [src/adobe_korea1.rs:16-20](), which contains 17,056 entries for the `UniKS-UCS2` column. This is used by the font engine to resolve CID-keyed fonts when standard `ToUnicode` maps are missing or broken.

### [Tagged PDF and Structure Tree](#8.2)
This page covers the `src/structure_tree.rs` subsystem. It explains the parsing of the `/StructTreeRoot` from the document catalog and the construction of the `StructElement` tree [src/structure_tree.rs:3-7](). It details how `StructRole` enums (e.g., `H1-H6`, `P`, `Table`, `TR`, `TH`, `TD`, `Code`, `Figure`) are defined [src/structure_tree.rs:18-76]() and mapped to content via `MCID` (Marked Content ID). Finally, it describes how the system uses this semantic data to identify non-heading content [src/structure_tree.rs:96-123]() and build complex structures directly from the semantic hierarchy.

---

## Key Components

| Component | File | Responsibility |
| :--- | :--- | :--- |
| `StructTree` | [src/structure_tree.rs:1-7]() | Entry point for parsing the logical structure of Tagged PDFs. |
| `StructRole` | [src/structure_tree.rs:18-76]() | Defines standard PDF semantic types (ISO 32000-1) and provides `is_non_heading_content` checks. |
| `lookup_korea1` | [src/adobe_korea1.rs:7-12]() | Performs binary search on `ADOBE_KOREA1_CID_TO_UNICODE` for CID decoding. |
| `ToUnicodeCMap` | [src/tounicode.rs:18-30]() | Core structure for holding CID-to-Unicode mappings, byte lengths, and passthrough settings. |
| `CMapDecisionCache` | [src/extractor/fonts.rs:17-27]() | Heuristic cache that decides between primary and remapped CMaps based on text scoring. |
| `glyph_to_char` | [src/glyph_names.rs:9-10]() | Maps Adobe Glyph List names (e.g., "A", "AEacute") to Unicode characters. |

**Sources:** [src/structure_tree.rs:18-76](), [src/adobe_korea1.rs:7-12](), [src/tounicode.rs:18-30](), [src/extractor/fonts.rs:17-27](), [src/glyph_names.rs:1-10]()

---

