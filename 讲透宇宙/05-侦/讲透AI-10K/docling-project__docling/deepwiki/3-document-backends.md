<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 3 Document Backends · fetched 2026-11-19 -->

# Document Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/abstract_backend.py](docling/backend/abstract_backend.py)
- [docling/backend/docling_parse_backend.py](docling/backend/docling_parse_backend.py)
- [docling/backend/docling_parse_v2_backend.py](docling/backend/docling_parse_v2_backend.py)
- [docling/backend/docling_parse_v4_backend.py](docling/backend/docling_parse_v4_backend.py)
- [docling/backend/pypdfium2_backend.py](docling/backend/pypdfium2_backend.py)
- [docling/utils/locks.py](docling/utils/locks.py)
- [tests/test_backend_docling_parse.py](tests/test_backend_docling_parse.py)
- [tests/test_backend_pdfium.py](tests/test_backend_pdfium.py)
- [tests/test_backend_pdfium_rotation.py](tests/test_backend_pdfium_rotation.py)

</details>



## Purpose and Scope

Document backends are responsible for parsing and extracting raw content from various input document formats. Each backend implements format-specific logic to read files and produce structured data that can be processed by Docling's pipelines. Backends operate at the lowest level of the conversion stack, providing a uniform interface for different document formats.

This page covers the backend architecture, backend types, and their implementations. For information about how backends are used within processing pipelines, see [Processing Pipelines](#5). For configuration options passed to backends, see [Configuration and Pipeline Options](#2.3).

**Sources:** [docling/backend/abstract_backend.py:1-87](), [docling/backend/docling_parse_backend.py:1-45]()

## Backend Architecture

Docling backends follow a three-tier class hierarchy:

```mermaid
classDiagram
    class "AbstractDocumentBackend" {
        <<abstract>>
        +file: PurePath
        +path_or_stream: Union[BytesIO, Path]
        +document_hash: str
        +input_format: InputFormat
        +options: BaseBackendOptions
        +__init__(in_doc, path_or_stream, options)*
        +is_valid() bool*
        +supports_pagination() bool*
        +supported_formats() set[InputFormat]*
        +unload()
    }

    class "PaginatedDocumentBackend" {
        <<abstract>>
        +page_count() int*
    }

    class "DeclarativeDocumentBackend" {
        <<abstract>>
        +convert() DoclingDocument*
    }

    AbstractDocumentBackend <|-- PaginatedDocumentBackend
    AbstractDocumentBackend <|-- DeclarativeDocumentBackend
```
**Sources:** [docling/backend/abstract_backend.py:4-89]()

### AbstractDocumentBackend

The base class for all document backends [docling/backend/abstract_backend.py:22](). It defines the minimal interface every backend must implement:

- `is_valid()`: Validates document load success [docling/backend/abstract_backend.py:36]().  
- `supports_pagination()`: Indicates if format supports page-level operations [docling/backend/abstract_backend.py:40]().  
- `supported_formats()`: Returns the set of supported document input formats [docling/backend/abstract_backend.py:51]().  
- `unload()`: Frees resources like closing streams [docling/backend/abstract_backend.py:45]().

All backends are constructed with:

- `in_doc`: The `InputDocument` metadata wrapper [docling/backend/abstract_backend.py:26]().  
- `path_or_stream`: The input file path or byte stream [docling/backend/abstract_backend.py:27]().  
- `options`: Format-specific backend options (default to `BaseBackendOptions`) [docling/backend/abstract_backend.py:28]().

**Sources:** [docling/backend/abstract_backend.py:22-55]()

### PaginatedDocumentBackend

Extends `AbstractDocumentBackend` for multi-page documents like PDFs or TIFFs, requiring explicit page count awareness and page-by-page processing [docling/backend/abstract_backend.py:57](). These backends implement `page_count()` and enable incremental page processing pipelines.

**Sources:** [docling/backend/abstract_backend.py:57-67]()

### DeclarativeDocumentBackend

Extends `AbstractDocumentBackend` for backends that convert documents directly to `DoclingDocument` in one step without multi-stage recognition pipelines [docling/backend/abstract_backend.py:69](). Typical for office, web, and other declarative formats.

**Sources:** [docling/backend/abstract_backend.py:69-89]()

## PDF Backend Architecture

PDF backends implement a document-level and page-level backend interface, allowing efficient, flexible page-wise processing important for threaded and large-scale pipelines.

### Bridge: Natural Language Space to Code Entity Space for PDF Backends

```mermaid
graph TB
    subgraph "Document Level Backends"
        DoclingParseDocumentBackend["ThreadedDoclingParseDocumentBackend"]
        PyPdfiumDocumentBackend["PyPdfiumDocumentBackend"]
        PdfDocumentBackend["PdfDocumentBackend"]
    end

    subgraph "Page Level Backends"
        ThreadedDoclingParsePageBackend["ThreadedDoclingParsePageBackend"]
        PyPdfiumPageBackend["PyPdfiumPageBackend"]
        PdfPageBackend["PdfPageBackend"]
    end

    subgraph "External Libraries"
        DoclingThreadedPdfParser["DoclingThreadedPdfParser"]
        PdfiumPdfDocument["PdfDocument"]
        PdfiumPdfPage["PdfPage"]
    end

    PdfDocumentBackend --> DoclingParseDocumentBackend
    PdfDocumentBackend --> PyPdfiumDocumentBackend

    PdfPageBackend --> ThreadedDoclingParsePageBackend
    PdfPageBackend --> PyPdfiumPageBackend

    DoclingParseDocumentBackend --> ThreadedDoclingParsePageBackend
    DoclingParseDocumentBackend --> DoclingThreadedPdfParser
    ThreadedDoclingParsePageBackend --> DoclingThreadedPdfParser

    PyPdfiumDocumentBackend --> PyPdfiumPageBackend
    PyPdfiumDocumentBackend --> PdfiumPdfDocument
    PyPdfiumPageBackend --> PdfiumPdfPage
```
**Sources:** [docling/backend/docling_parse_backend.py:20-177](), [docling/backend/pdf_backend.py:10-115](), [docling/backend/pypdfium2_backend.py:10-162]()

### PdfPageBackend Interface

The `PdfPageBackend` abstract interface enumerates required operations for page-level manipulation:

| Method | Purpose |
|---|---|
| `is_valid()` | Check if page is loaded without errors |
| `get_text_in_rect(bbox)` | Extract text within a bounding box |
| `get_text_cells()` | Retrieve all text cells on the page |
| `get_segmented_page()` | Structured segmented page representation |
| `get_visible_text_cells()` | Text cells that paint ink (exclude invisible text rendering) |
| `get_bitmap_rects(scale)` | Bounding boxes for embedded bitmap images |
| `get_shape_lines(horizontal, vertical)` | Bounding boxes for visible stroked shapes |
| `get_connected_shape_bounding_boxes()` | Bounding boxes merging visible shapes connected by overlaps |
| `get_page_image(scale, cropbox)` | Render page image with optional scale and crop |
| `get_size()` | Page dimensions in 72-DPI points |
| `unload()` | Release page resources |

**Sources:** [docling/backend/pdf_backend.py:21-110]()

### ThreadedDoclingParseDocumentBackend

The default and most feature-rich PDF backend:

- Uses `docling_parse`'s threaded parser for multi-threaded page decoding.
- Provides detailed content including characters, words, lines, shapes, and bitmaps.
- Normalizes coordinates to top-left origin to align with Docling's geometry.
- Extracts PDF outlines/bookmarks.
- Supports on-demand page loading for flexible memory usage.

For details, see [PDF Processing Backends](#3.1).

**Sources:** [docling/backend/docling_parse_backend.py:120-201](), [tests/test_backend_docling_parse.py:15-138]()

### PyPdfiumDocumentBackend

Alternative PDF backend wrapping `pypdfium2`:

- Uses PDFium APIs for fast text extraction and rendering.
- Provides `PdfDocumentBackend` and `PdfPageBackend` implementations for paginated processing.
- Applies heuristics to merge fragmented text cells improving output structure.
- Supports shape detection and bitmap extraction.
- Ensures thread safety with explicit locking on PDFium calls.

For details, see [PDF Processing Backends](#3.1).

**Sources:** [docling/backend/pypdfium2_backend.py:10-201](), [tests/test_backend_pdfium.py:10-125]()

### Deprecated PDF Backends

Legacy wrappers around the threaded backend emit deprecation warnings:

- `DoclingParseV2DocumentBackend` [docling/backend/docling_parse_v2_backend.py:16]()
- `DoclingParseV4DocumentBackend` [docling/backend/docling_parse_v4_backend.py:16]()

Users should migrate to `ThreadedDoclingParseDocumentBackend`.

**Sources:** [docling/backend/docling_parse_v2_backend.py:10-31](), [docling/backend/docling_parse_v4_backend.py:10-31]()

## Declarative Backends

Declarative backends directly convert input documents to a `DoclingDocument` without needing staged OCR or layout pipelines. Common use cases include Office, Web, Image, and other structured formats.

### Office Document Backends

Handle Microsoft Office formats (`.docx`, `.xlsx`, `.pptx`), covering table detection, list numbering, chart extraction, and OMML-to-LaTeX equation conversion.

For details, see [Office Document Backends](#3.2).

**Sources:** [docling/backend/abstract_backend.py:69-89]()

### Web and Markup Backends

Support HTML, MHTML, Markdown, and AsciiDoc with BeautifulSoup parsing, optional Playwright rendering, and marko AST traversal.

For details, see [Web and Markup Backends](#3.3).

**Sources:** [docling/backend/abstract_backend.py:69-89]()

### Image and Other Backends

Cover raster images, LaTeX, CSV, XML formats (USPTO, JATS, XBRL), email, EPUB, audio/video, BoxNote, WebVTT, METS/GBS, AFP/EBCDIC, iWork, and OpenDocument backends.

For details, see [Image and Other Backends](#3.4).

**Sources:** [docling/backend/abstract_backend.py:69-89]()

## Backend Selection and Routing

In Docling, the `DocumentConverter` routes input documents to backends based on detected input formats using configured mappings of format to backend class.

```mermaid
graph TD
    A["InputDocument"] --> B{"Detect InputFormat"};
    B -- "PDF" --> C["PdfFormatOptions"];
    B -- "DOCX" --> D["WordFormatOptions"];
    B -- "HTML" --> E["HTMLFormatOptions"];
    B -- "IMAGE" --> F["ImageFormatOptions"];

    C --> G["ThreadedDoclingParseDocumentBackend"];
    D --> H["MsWordDocumentBackend"];
    E --> I["HTMLDocumentBackend"];
    F --> J["ImageDocumentBackend"];

    G --> K["PaginatedDocumentBackend"];
    H --> L["DeclarativeDocumentBackend"];
    I --> L;
    J --> K;
```
**Sources:** [docling/backend/abstract_backend.py:50-87](), [docling/backend/pdf_backend.py:117-147]()

---

For details on each backend family, see the child pages:
- [PDF Processing Backends](#3.1)
- [Office Document Backends](#3.2)
- [Web and Markup Backends](#3.3)
- [Image and Other Backends](#3.4)

---

