<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 3 Document Processing Pipeline · fetched 2026-11-19 -->

# Document Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/JsonName.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java)
- [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java](java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java)

</details>



This page provides a high-level overview of how `opendataloader-pdf` transforms raw PDF files into structured semantic data. The system utilizes a multi-stage pipeline that handles everything from low-level PDF drawing instructions to high-level document structure extraction.

## Pipeline Overview

The core logic resides in the `DocumentProcessor` class, which orchestrates the transition from raw bytes to structured `IObject` entities [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-158](). The pipeline supports three distinct execution paths based on the document type and user configuration:

1.  **Standard Mode**: Uses internal layout analysis and heuristic-based processors.
2.  **Tagged Mode**: Leverages existing PDF structure trees (PDF/UA) via `TaggedDocumentProcessor` for high-fidelity extraction [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:31-40]().
3.  **Hybrid Mode**: Routes complex pages to AI-powered backends for advanced vision-based analysis, configured via `HybridConfig` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:89-90]().

### End-to-End Flow Diagram

The following diagram illustrates the flow from a PDF file to final output formats, mapping system stages to their primary code implementations.

**System Data Flow**
```mermaid
graph TD
    subgraph "Ingestion & Setup"
        A["PDF File"] --> B["DocumentProcessor.processFile()"]
        B --> C["Config Initialization"]
    end

    subgraph "Processing Path Selection"
        C --> D{Mode?}
        D -- "useStructTree=true" --> E["TaggedDocumentProcessor"]
        D -- "hybrid=enabled" --> F["HybridDocumentProcessor"]
        D -- "default" --> G["Standard processDocument()"]
    end

    subgraph "Refinement Layer"
        E --> H["ContentSanitizer"]
        F --> H
        G --> H
        H --> I["XYCutPlusPlusSorter"]
    end

    subgraph "Output Generation"
        I --> J["MarkdownGenerator"]
        I --> K["JsonWriter"]
        I --> L["HtmlGenerator"]
        I --> M["PDFWriter"]
    end
    
    style B stroke-width:2px
    style E stroke-dasharray: 5 5
    style F stroke-dasharray: 5 5
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:141-158](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:65-93]()

---

## Semantic Extraction and Processors

The semantic layer is responsible for grouping raw characters and lines into logical entities such as headings, paragraphs, and lists. The system converts `verapdf` artifacts into a unified list of `IObject` entities.

*   **Tagged Processing**: When `useStructTree` is enabled, the `TaggedDocumentProcessor` traverses the PDF's internal `ITree` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:39-40]() and maps elements to semantic types like `HEADING`, `LIST`, and `TABLE` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:112-136]().
*   **Heuristic Processing**: In standard mode, specialized processors identify structures based on font size, weight, and spatial distribution.
*   **Artifact Filtering**: `HeaderFooterProcessor` identifies and optionally removes recurring page elements to ensure a clean logical flow [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:49]().

For details, see [Semantic Extraction and Processors](#3.1).

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:112-142](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:144-148]()

---

## Reading Order and Layout Analysis

PDFs do not inherently store text in reading order; they store drawing instructions at specific coordinates. This stage reconstructs the human-readable flow.

*   **XY-Cut++ Algorithm**: The `XYCutPlusPlusSorter` performs recursive spatial decomposition to handle complex multi-column layouts and nested regions [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:20]().
*   **Table Detection**: The pipeline supports multiple table extraction strategies, including `TABLE_METHOD_DEFAULT` (border-based) and `TABLE_METHOD_CLUSTER` for complex grid structures [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:94-98]().

For details, see [Reading Order and Layout Analysis](#3.2).

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/api/Config.java:36-38](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:20]()

---

## Output Formats and Generators

Once the document is semantically structured and sorted, it is passed to format-specific generators.

| Format | Generator Class | Primary Feature |
| :--- | :--- | :--- |
| **JSON** | `JsonWriter` | Full metadata including bounding boxes and `pdfua_tag` [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:127-131](). |
| **Markdown** | `MarkdownGenerator` | GFM-compliant tables and image embedding [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:22-23](). |
| **HTML** | `HtmlGenerator` | Clean semantic HTML5 output [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:25-26](). |
| **Annotated PDF** | `PDFWriter` | Generates a PDF with visual overlays of detected semantic structures [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/pdf/PDFWriter.java:62-88](). |

For details, see [Output Formats and Generators](#3.3).

Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:21-29](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/json/serializers/SerializerUtil.java:51-124]()

---

## Pipeline Component Mapping

This diagram bridges the conceptual processing stages with the specific Java classes and data structures used in the codebase.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Input Space"
        PDF["verapdf.pd.PDDocument"]
    end

    subgraph "Processing Space (Code Entities)"
        DP["DocumentProcessor"]
        TDP["TaggedDocumentProcessor"]
        XY["XYCutPlusPlusSorter"]
        CS["ContentSanitizer"]
    end

    subgraph "Entity Space"
        IO["List<IObject>"]
        SN["SemanticTextNode"]
    end

    PDF --> DP
    DP --> TDP
    TDP --> IO
    IO --> CS
    CS --> XY
    XY --> SN
```
Sources: [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/DocumentProcessor.java:76-104](), [java/opendataloader-pdf-core/src/main/java/org/opendataloader/pdf/processors/TaggedDocumentProcessor.java:27-31]()

---

