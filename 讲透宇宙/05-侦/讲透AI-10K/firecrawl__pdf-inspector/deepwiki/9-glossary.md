<!-- source: DeepWiki mcp.deepwiki.com · repo firecrawl/pdf-inspector · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/adobe_korea1.rs](src/adobe_korea1.rs)
- [src/bin/detect_pdf.rs](src/bin/detect_pdf.rs)
- [src/bin/pdf2md.rs](src/bin/pdf2md.rs)
- [src/detector.rs](src/detector.rs)
- [src/extractor/content_stream.rs](src/extractor/content_stream.rs)
- [src/extractor/fonts.rs](src/extractor/fonts.rs)
- [src/extractor/xobjects.rs](src/extractor/xobjects.rs)
- [src/glyph_names.rs](src/glyph_names.rs)
- [src/lib.rs](src/lib.rs)
- [src/markdown/mod.rs](src/markdown/mod.rs)
- [src/tables/detect_rects.rs](src/tables/detect_rects.rs)
- [src/tounicode.rs](src/tounicode.rs)
- [tests/integration_tests.rs](tests/integration_tests.rs)

</details>



This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the `pdf-inspector` project.

## Core Concepts

### PDF Classification Types
The system categorizes PDFs into four primary types during the detection phase to determine if fast text extraction is possible or if OCR is required.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **TextBased** | PDF has extractable text via `Tj` or `TJ` operators. | [src/detector.rs:15-16]() |
| **Scanned** | PDF appears to be a scan (images only, no text operators). | [src/detector.rs:17-18]() |
| **ImageBased** | PDF contains mostly images with minimal/insignificant text. | [src/detector.rs:19-20]() |
| **Mixed** | A document containing both text-heavy and image-heavy pages. | [src/detector.rs:21-22]() |

**Sources:** [src/detector.rs:12-23]()

### Graphics State & Operators
PDFs are composed of a stream of operators that manipulate a graphics state.

*   **Content Stream**: A series of 8-bit bytes representing objects and operators that describe the appearance of a page [src/extractor/content_stream.rs:1-4]().
*   **Tj / TJ**: The primary PDF operators for showing text strings. `Tj` takes a single string, while `TJ` takes an array of strings and numerical offsets (used for kerning) [src/detector.rs:4-5]().
*   **CTM (Current Transformation Matrix)**: A 3x3 matrix that maps user space coordinates to device space [src/extractor/content_stream.rs:90-95]().
*   **Text Matrix (Tm)**: A matrix that specifies the relationship between text space and user space [src/extractor/content_stream.rs:1-4]().
*   **Safety Cap**: The content stream parser limits operations to 1,000,000 per page to prevent pathological execution times [src/extractor/xobjects.rs:28-28]().

**Sources:** [src/detector.rs:1-5](), [src/extractor/content_stream.rs:1-5](), [src/extractor/xobjects.rs:28-28](), [src/extractor/content_stream.rs:90-95]()

---

## Technical Jargon & Abbreviations

### CID (Character Identifier)
In PDF, a CID is a numeric index used to look up a glyph in a CIDFont. Unlike "simple" fonts where a byte maps directly to a character, CID fonts (Type 0) require a **CMap** to translate the byte sequence (often 2 bytes) into a Unicode value [src/tounicode.rs:1-4]().

### CMap (Character Map)
A file or stream that defines the mapping from character codes to CIDs or Unicode codepoints.
*   **ToUnicode CMap**: A special CMap used specifically to map CIDs back to Unicode for text extraction [src/tounicode.rs:18-20]().
*   **Identity-H / Identity-V**: Common CMaps where the character code is used directly as the CID [src/tounicode.rs:28-29]().
*   **CMapDecisionCache**: A mechanism that samples text extraction results to decide whether a primary or remapped CMap produces better quality text [src/extractor/fonts.rs:17-27]().

### XObject (External Object)
A graphics object defined outside the page's primary content stream.
*   **Form XObject**: A reusable content block (like a header or logo) that can contain its own text operators. The engine uses a `FormWalkBudget` to prevent infinite recursion [src/extractor/xobjects.rs:32-38]().
*   **Image XObject**: A raster image (often checked during detection to identify scanned pages) [src/extractor/xobjects.rs:90-90]().

**Sources:** [src/tounicode.rs:1-30](), [src/extractor/xobjects.rs:32-90](), [src/extractor/fonts.rs:17-27]()

---

## Pipeline Data Flow

The following diagrams illustrate the transition from raw PDF data to structured entities in the code.

### Natural Language to Code Entity Space: Detection
"What kind of PDF is this?"

Title: "PDF Detection Logic Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Is it a scan?"]
        B["Is there text?"]
        C["Does it need OCR?"]
    end

    subgraph "Code Entity Space"
        D["detect_pdf_type"]
        E["ScanStrategy"]
        F["PdfTypeResult"]
        G["detect_from_document"]
        H["estimate_page_count_from_bytes"]
    end

    A --> D
    B --> D
    D --> G
    G --> E
    E --> F
    F -->|"PdfType::Scanned"| C
    A --> H
```

**Sources:** [src/detector.rs:12-67](), [src/detector.rs:93-95](), [src/detector.rs:131-132](), [src/detector.rs:184-188]()

### Natural Language to Code Entity Space: Extraction
"Turn this page into Markdown."

Title: "Extraction and Markdown Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        H["Page Content"]
        I["Lines of Text"]
        J["Tables"]
    end

    subgraph "Code Entity Space"
        K["extract_page_text_items"]
        L["TextItem"]
        M["PdfLine"]
        N["Table"]
        O["to_markdown_from_lines"]
        P["postprocess"]
    end

    H --> K
    K --> L
    L -->|"group_into_lines"| M
    L -->|"detect_rects"| N
    M --> O
    N --> O
    O --> P
    P -->|"Markdown String"| Q["Final Output"]
```

**Sources:** [src/extractor/content_stream.rs:145-153](), [src/lib.rs:55-58](), [src/markdown/mod.rs:11-16](), [src/lib.rs:61-61](), [tests/integration_tests.rs:4-6]()

---

## Domain Concepts

### Reading Order & Layout Analysis
PDFs do not store text in reading order; they store text items at absolute coordinates.
*   **Split Side-by-Side**: Logic to detect two distinct vertical columns by finding significant X-position gaps [src/markdown/mod.rs:174-176]().
*   **Chart Region Detection**: Logic to identify and mask non-textual regions like charts or complex graphics to avoid corrupting text extraction [src/markdown/mod.rs:134-159]().
*   **Line Grouping**: The process of aggregating individual `TextItem` objects into lines based on Y-coordinate proximity [tests/integration_tests.rs:4-6]().

### Table Detection Strategies
The engine uses three primary methods to identify tables:
1.  **Rectangle-Based**: Uses `UnionFind` to cluster vector-drawing rectangles (`PdfRect`) that likely represent cell borders [src/tables/detect_rects.rs:15-19](). It includes a `MAX_CLUSTER_RECTS` cap to avoid pathological performance on vector-heavy pages [src/tables/detect_rects.rs:168-168]().
2.  **Line-Based**: Uses explicit horizontal and vertical vector lines (`PdfLine`) [src/lib.rs:61-61]().
3.  **Heuristic**: Uses text alignment and white-space gaps when no vector borders are present.

**Sources:** [src/tables/detect_rects.rs:15-168](), [src/markdown/mod.rs:134-176](), [src/lib.rs:61-61]()

### Coordinate Systems
*   **PDF Space**: Origin `(0,0)` is typically the bottom-left of the page. Y increases upwards [src/tables/detect_rects.rs:64-67]().
*   **Normalized Space**: The `extractor` normalizes coordinates to account for page rotation and media boxes, ensuring `TextItem` coordinates are consistent [src/extractor/content_stream.rs:1-5]().

**Sources:** [src/tables/detect_rects.rs:64-79](), [src/extractor/content_stream.rs:1-5]()