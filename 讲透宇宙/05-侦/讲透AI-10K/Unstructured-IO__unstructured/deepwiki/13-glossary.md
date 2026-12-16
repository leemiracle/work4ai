<!-- source: DeepWiki mcp.deepwiki.com · repo Unstructured-IO/unstructured · page 13 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [test_unstructured/chunking/test_base.py](test_unstructured/chunking/test_base.py)
- [test_unstructured/chunking/test_basic.py](test_unstructured/chunking/test_basic.py)
- [test_unstructured/chunking/test_table_isolation.py](test_unstructured/chunking/test_table_isolation.py)
- [test_unstructured/chunking/test_title.py](test_unstructured/chunking/test_title.py)
- [test_unstructured/cleaners/test_core.py](test_unstructured/cleaners/test_core.py)
- [test_unstructured/cleaners/test_extract.py](test_unstructured/cleaners/test_extract.py)
- [test_unstructured/common/test_html_table.py](test_unstructured/common/test_html_table.py)
- [test_unstructured/documents/test_elements.py](test_unstructured/documents/test_elements.py)
- [test_unstructured/documents/test_ontology_to_unstructured_parsing.py](test_unstructured/documents/test_ontology_to_unstructured_parsing.py)
- [test_unstructured/documents/unstructured_json_output/example.json](test_unstructured/documents/unstructured_json_output/example.json)
- [test_unstructured/documents/unstructured_json_output/example_full_doc.json](test_unstructured/documents/unstructured_json_output/example_full_doc.json)
- [test_unstructured/documents/unstructured_json_output/example_with_alternative_text.json](test_unstructured/documents/unstructured_json_output/example_with_alternative_text.json)
- [test_unstructured/documents/unstructured_json_output/example_with_inline_fields.json](test_unstructured/documents/unstructured_json_output/example_with_inline_fields.json)
- [test_unstructured/file_utils/test_filetype.py](test_unstructured/file_utils/test_filetype.py)
- [test_unstructured/nlp/test_tokenize.py](test_unstructured/nlp/test_tokenize.py)
- [test_unstructured/partition/html/test_html_to_ontology_parsing.py](test_unstructured/partition/html/test_html_to_ontology_parsing.py)
- [test_unstructured/partition/html/test_html_to_unstructured_and_back_parsing.py](test_unstructured/partition/html/test_html_to_unstructured_and_back_parsing.py)
- [test_unstructured/partition/html/test_partition_v2.py](test_unstructured/partition/html/test_partition_v2.py)
- [test_unstructured/partition/html/test_unstructured_elements_to_ontology_parsing.py](test_unstructured/partition/html/test_unstructured_elements_to_ontology_parsing.py)
- [test_unstructured/partition/pdf_image/test_image.py](test_unstructured/partition/pdf_image/test_image.py)
- [test_unstructured/partition/pdf_image/test_merge_elements.py](test_unstructured/partition/pdf_image/test_merge_elements.py)
- [test_unstructured/partition/pdf_image/test_pdf.py](test_unstructured/partition/pdf_image/test_pdf.py)
- [test_unstructured/partition/pdf_image/test_pdfminer_processing.py](test_unstructured/partition/pdf_image/test_pdfminer_processing.py)
- [test_unstructured/partition/test_auto.py](test_unstructured/partition/test_auto.py)
- [test_unstructured/partition/test_text_type.py](test_unstructured/partition/test_text_type.py)
- [unstructured/__version__.py](unstructured/__version__.py)
- [unstructured/chunking/base.py](unstructured/chunking/base.py)
- [unstructured/chunking/basic.py](unstructured/chunking/basic.py)
- [unstructured/chunking/dispatch.py](unstructured/chunking/dispatch.py)
- [unstructured/chunking/title.py](unstructured/chunking/title.py)
- [unstructured/cleaners/core.py](unstructured/cleaners/core.py)
- [unstructured/cleaners/extract.py](unstructured/cleaners/extract.py)
- [unstructured/common/html_table.py](unstructured/common/html_table.py)
- [unstructured/documents/elements.py](unstructured/documents/elements.py)
- [unstructured/documents/ontology.py](unstructured/documents/ontology.py)
- [unstructured/file_utils/filetype.py](unstructured/file_utils/filetype.py)
- [unstructured/nlp/patterns.py](unstructured/nlp/patterns.py)
- [unstructured/nlp/tokenize.py](unstructured/nlp/tokenize.py)
- [unstructured/partition/auto.py](unstructured/partition/auto.py)
- [unstructured/partition/html/transformations.py](unstructured/partition/html/transformations.py)
- [unstructured/partition/image.py](unstructured/partition/image.py)
- [unstructured/partition/pdf.py](unstructured/partition/pdf.py)
- [unstructured/partition/pdf_image/pdfminer_processing.py](unstructured/partition/pdf_image/pdfminer_processing.py)
- [unstructured/partition/pdf_image/pdfminer_utils.py](unstructured/partition/pdf_image/pdfminer_utils.py)
- [unstructured/partition/text_type.py](unstructured/partition/text_type.py)
- [unstructured/partition/utils/config.py](unstructured/partition/utils/config.py)

</details>



This page provides definitions for codebase-specific terminology, domain concepts, and architectural jargon used throughout the `unstructured` repository. It serves as a technical reference for onboarding engineers to understand the mapping between document processing concepts and their implementation in code.

## Core Domain Concepts

### Partitioning
The process of breaking a raw document (PDF, HTML, DOCX, etc.) into a standardized list of `Element` objects. This is the primary entry point for the library.

*   **`partition()`**: The universal entry point that detects file types and routes to specific partitioners [unstructured/partition/auto.py:30-57]().
*   **Partitioner**: A format-specific function (e.g., `partition_pdf`, `partition_docx`) that implements the extraction logic for a specific `FileType` [unstructured/partition/auto.py:27]().

### Elements
The fundamental data unit in the library. Every document is transformed into a sequence of elements like `Title`, `NarrativeText`, or `Table`.

*   **`Element`**: The base class for all extracted units [unstructured/documents/elements.py:284]().
*   **`Text`**: A subclass for elements containing string content [unstructured/documents/elements.py:353]().
*   **`Table`**: A specialized element that may include structured `text_as_html` metadata [unstructured/documents/elements.py:461]().

### Strategies
Specific algorithms used during partitioning, primarily for PDF and Image files, to balance speed and accuracy.

*   **`hi_res`**: Uses layout detection models (like YOLOX) and OCR to identify document structure [unstructured/partition/pdf.py:161-162]().
*   **`fast`**: Extracts text directly from the document's underlying metadata/stream (e.g., using `pdfminer`) without computer vision [unstructured/partition/pdf.py:164-165]().
*   **`ocr_only`**: Ignores embedded text and runs optical character recognition on the entire page [unstructured/partition/pdf.py:163-164]().
*   **`auto`**: The default strategy that attempts `fast` and falls back to `hi_res` if text extraction fails or the document is "complex" [unstructured/partition/pdf.py:165-166]().

**Sources:** [unstructured/partition/auto.py:30-143](), [unstructured/partition/pdf.py:127-152](), [unstructured/documents/elements.py:284-461]()

---

## Technical Jargon & Abbreviations

### Layout Detection & OCR
The "Hi-Res" pipeline involves several specialized components for computer vision tasks.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Inferred Layout** | Layout elements identified by a computer vision model (e.g., YOLOX). | [unstructured/partition/pdf.py:85]() |
| **Extracted Layout** | Layout elements identified by parsing the PDF source (e.g., PDFMiner). | [unstructured/partition/pdf.py:62-67]() |
| **OCR Agent** | A wrapper for OCR engines like Tesseract or PaddleOCR. | [unstructured/partition/pdf.py:72-76]() |
| **AcroForm** | Fillable PDF form fields recovered during partitioning. | [unstructured/partition/pdf.py:39-40]() |
| **DPI** | Dots Per Inch; used to control the resolution of images rendered from PDFs for OCR. | [unstructured/partition/pdf.py:110-111]() |

### Chunking
The process of grouping `Elements` into larger "chunks" for LLM consumption, often respecting semantic boundaries like titles.

*   **Pre-chunk**: An intermediate grouping of elements before they are split or combined based on character/token limits [unstructured/chunking/base.py:128-133]().
*   **Hard Max**: The strict limit (`max_characters`) that a chunk cannot exceed [unstructured/chunking/base.py:90-92]().
*   **Soft Max**: The target limit (`new_after_n_chars`) where the chunker attempts to break the chunk if a semantic boundary is found [unstructured/chunking/base.py:97-103]().
*   **Overlap**: Context-preserving mechanism where the "tail" of one chunk is prefixed to the next [unstructured/chunking/base.py:117-120]().

**Sources:** [unstructured/partition/pdf.py:39-111](), [unstructured/chunking/base.py:85-145](), [unstructured/chunking/title.py:23-39]()

---

## System Architecture Diagrams

### From Natural Language Space to Code Entity Space: Partitioning Flow
This diagram maps the conceptual "Document Processing" to the specific classes and functions that handle the data.

```mermaid
graph TD
    subgraph "Natural Language Space (Conceptual)"
        DOC["User Document (PDF/Image/Docx)"]
        TYPE["Document Format Identification"]
        EXTRACT["Content Extraction"]
        STRAT["Processing Strategy (Fast vs Hi-Res)"]
    end

    subgraph "Code Entity Space (Implementation)"
        P_AUTO["partition() in unstructured/partition/auto.py"]
        DET_FT["detect_filetype() in unstructured/file_utils/filetype.py"]
        FT_ENUM["FileType Enum in unstructured/file_utils/model.py"]
        P_PDF["partition_pdf() in unstructured/partition/pdf.py"]
        D_STRAT["determine_pdf_or_image_strategy() in unstructured/partition/strategies.py"]
    end

    DOC --> P_AUTO
    TYPE --> DET_FT
    DET_FT --> FT_ENUM
    P_AUTO --> P_PDF
    STRAT --> D_STRAT
    P_PDF --> D_STRAT
```
**Sources:** [unstructured/partition/auto.py:30-57](), [unstructured/file_utils/filetype.py:67-113](), [unstructured/partition/pdf.py:127-152]()

### Data Model Mapping: Elements and Metadata
This diagram shows how document components are represented as structured code objects.

```mermaid
graph LR
    subgraph "Physical Document Structure"
        PARA["Paragraph"]
        HEAD["Header"]
        TAB["Data Table"]
        LOC["Spatial Position (x,y)"]
    end

    subgraph "Code Entities (unstructured/documents/elements.py)"
        NT["NarrativeText Class"]
        TIT["Title Class"]
        TBL["Table Class"]
        EM["ElementMetadata Class"]
        CM["CoordinatesMetadata Class"]
    end

    PARA --> NT
    HEAD --> TIT
    TAB --> TBL
    LOC --> CM
    NT --> EM
    TIT --> EM
    TBL --> EM
    EM --> CM
```
**Sources:** [unstructured/documents/elements.py:150-200](), [unstructured/documents/elements.py:353-461](), [unstructured/documents/elements.py:56-87]()

---

## Codebase-Specific Implementation Details

### Metadata and Provenance
*   **`enrichment_origins`**: A serialized field mapping attribute names (e.g., `text`, `embeddings`) to a list of models/providers that authored them [unstructured/documents/elements.py:171-175]().
*   **`ConsolidationStrategy`**: Defines how metadata fields are merged during chunking, such as `DICT_LIST_UNIQUE` for provenance records [unstructured/documents/elements.py:228-232]().
*   **`is_continuation`**: A boolean flag indicating a chunk is a continuation of text from a previous chunk that was split mid-element [unstructured/documents/elements.py:188]().

### File Type Detection Logic
The `_FileTypeDetector` uses a prioritized sequence of strategies:
1.  **Asserted Content-Type**: Using the `content_type` argument provided by the user [unstructured/file_utils/filetype.py:80-82]().
2.  **MIME Guessing**: Guessing via `libmagic` or the `filetype` package [unstructured/file_utils/filetype.py:13-15]().
3.  **Extension Mapping**: Mapping the file extension to a `FileType` member [unstructured/file_utils/filetype.py:15]().
4.  **Differentiators**: Specialized logic for ambiguous types like `application/x-ole-storage` (DOC, PPT, XLS, MSG) or ZIP-based formats [unstructured/file_utils/filetype.py:23-27]().

### Table Processing
*   **`text_as_html`**: A metadata field containing the structured HTML representation of a `Table` element [unstructured/partition/pdf.py:170-172]().
*   **`isolate_table`**: A chunking option that ensures `Table` elements are staged alone in pre-chunks to prevent merging with surrounding text [unstructured/chunking/base.py:128-133]().

**Sources:** [unstructured/file_utils/filetype.py:1-27](), [unstructured/documents/elements.py:150-232](), [unstructured/chunking/base.py:85-145]()