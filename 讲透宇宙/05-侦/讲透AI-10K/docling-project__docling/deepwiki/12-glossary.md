<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/html_backend.py](docling/backend/html_backend.py)
- [docling/backend/md_backend.py](docling/backend/md_backend.py)
- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/backend_options.py](docling/datamodel/backend_options.py)
- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/datamodel/pipeline_options.py](docling/datamodel/pipeline_options.py)
- [docling/datamodel/pipeline_options_vlm_model.py](docling/datamodel/pipeline_options_vlm_model.py)
- [docling/datamodel/stage_model_specs.py](docling/datamodel/stage_model_specs.py)
- [docling/datamodel/vlm_engine_options.py](docling/datamodel/vlm_engine_options.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/inference_engines/vlm/auto_inline_engine.py](docling/models/inference_engines/vlm/auto_inline_engine.py)
- [docling/models/inference_engines/vlm/transformers_engine.py](docling/models/inference_engines/vlm/transformers_engine.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/pipeline/vlm_pipeline.py](docling/pipeline/vlm_pipeline.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [docs/reference/cli.md](docs/reference/cli.md)
- [docs/usage/model_catalog.md](docs/usage/model_catalog.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [tests/data/md/groundtruth/inline_and_formatting.md.md](tests/data/md/groundtruth/inline_and_formatting.md.md)
- [tests/data/md/groundtruth/inline_and_formatting.md.yaml](tests/data/md/groundtruth/inline_and_formatting.md.yaml)
- [tests/data/md/sources/inline_and_formatting.md](tests/data/md/sources/inline_and_formatting.md)
- [tests/test_backend_html.py](tests/test_backend_html.py)
- [tests/test_backend_markdown.py](tests/test_backend_markdown.py)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_hf_model_download_security.py](tests/test_hf_model_download_security.py)
- [tests/test_input_doc.py](tests/test_input_doc.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_vlm_presets_and_runtime_options.py](tests/test_vlm_presets_and_runtime_options.py)

</details>



This glossary defines the core technical terms, domain concepts, and architectural components of the Docling codebase. It is intended for onboarding engineers to bridge the gap between high-level document processing concepts and their specific implementations in the code.

---

## Core System Entities

### DocumentConverter
The primary orchestrator of the Docling SDK. It manages the conversion lifecycle, including format detection, routing, backend selection, and execution of processing pipelines.

- **Implementation**: The `DocumentConverter` class is defined in [docling/document_converter.py:1-193]() and used notably in [docling/document_converter.py:300-360]().

- **Key Functionality**:
  - Accepts diverse input sources (file paths, streams, URLs).
  - Detects document format using MIME types, file extensions, and content heuristics.
  - Selects the appropriate backend and processing pipeline based on the input format.
  - Executes the pipeline to parse the document and produce a structured representation.
  - Returns a `ConversionResult` that includes the parsed `DoclingDocument` and metadata.

- **Customization**: Conversion pipelines and backends are configurable via `FormatOption` subclasses, e.g. `PdfFormatOption`, `WordFormatOption`, which specify the pipeline class and backend options [docling/document_converter.py:116-193]().

Sources: [docling/document_converter.py:1-193]()

### DoclingDocument
The canonical unified, hierarchical representation of all parsed documents in Docling. It encapsulates both content and structure in a format-agnostic manner suitable for AI/ML applications.

- **Implementation**: Defined primarily in `docling_core.types.doc` and re-exposed in [docling/datamodel/document.py:30-38]().

- **Data Model**:
  - Includes collections of content items such as `TextItem`, `TableItem`, `PictureItem`, and `SectionHeaderItem`, each extending from `DocItem`.
  - Differentiates between the _body_ of the document and _furniture_ (decorative elements like headers, footers).
  - Supports grouping via `groups`—containers for lists, chapters, or other logical units.
  - Stores layout information like bounding boxes, orientation, and provenance metadata for traceability.

- **Role**: Serves as the normalized, machine-readable output document for downstream processing workflows.

Sources: [docling/datamodel/document.py:30-38]()

### ConversionResult
Encapsulates the outcome of a document conversion attempt.

- **Implementation**: `ConversionResult` is a Pydantic model located in [docling/datamodel/document.py:270-300]().

- **Contents**:
  - The parsed `DoclingDocument` (if conversion successful).
  - A conversion `status` value from the `ConversionStatus` enum indicating the result (`SUCCESS`, `FAILURE`, `PARTIAL_SUCCESS`, etc.).
  - A list of error objects (`ErrorItem`) describing issues encountered.
  - Performance profiling and provenance information.

- **Status Enum**: See `ConversionStatus` enum defined in [docling/datamodel/base_models.py:88-94]().

Sources: [docling/datamodel/document.py:270-300](), [docling/datamodel/base_models.py:88-94]()

---

## Architectural Patterns

### Document Backend
Backends implement document source parsing and provide data to pipelines in a uniform way.

- **`AbstractDocumentBackend`**: The foundational interface for all backends specifying lifecycle and parsing methods [docling/backend/abstract_backend.py:30-70]().

- **`PaginatedDocumentBackend`**: Specialization for backends that handle page-based documents (notably PDFs) with explicit page iteration API [docling/datamodel/document.py:53-56]().

- **`DeclarativeDocumentBackend`**: Backend type focused on formats with structural semantics, producing structured representations without complex pipelines [docling/backend/html_backend.py:63-65]().

- **Key PDF Backends**:
  - `ThreadedDoclingParseDocumentBackend`: The default multi-threaded parser backend using the `docling-parse` library, optimized for high performance parsing of PDFs [docling/document_converter.py:36-38]().
  - `PyPdfiumDocumentBackend`: A backend leveraging `pypdfium2` for PDF rendering, text, and shape extraction [tests/test_input_doc.py:17-17]().

Sources: [docling/backend/abstract_backend.py:30-70](), [docling/datamodel/document.py:53-56](), [docling/backend/html_backend.py:63-65](), [docling/document_converter.py:36-38](), [tests/test_input_doc.py:17-17]()

### Processing Pipeline
Pipelines define sequences of stages transforming backend data into final `DoclingDocument` output.

- **`BasePipeline`**: Abstract base class for all pipelines, handles lifecycle, caching, and stage orchestration [docling/pipeline/base_pipeline.py:1-50]().

- **`StandardPdfPipeline`**: Complex multi-stage PDF processing pipeline including preprocessing, OCR, layout detection, table structure recognition, document assembly, and enrichment [docling/pipeline/standard_pdf_pipeline.py:84-158]().

- **`SimplePipeline`**: Pipeline for declarative backends that directly produce a `DoclingDocument` without ML models or multi-stage processing [docling/document_converter.py:124-124]().

- **`VlmPipeline`**: Pipeline employing Vision Language Models for enhanced document understanding, supporting multiple inference engines and response formats [docling/pipeline/vlm_pipeline.py:76-177]().

- **`AsrPipeline`**: Handles Automatic Speech Recognition for audio documents using Whisper models [docling/document_converter.py:121-121]().

- **`VideoPipeline`**: Processes video documents by extracting audio for transcription and optionally extracting key video frames [docling/document_converter.py:126-126]().

Sources: [docling/pipeline/base_pipeline.py:1-50](), [docling/pipeline/standard_pdf_pipeline.py:84-158](), [docling/document_converter.py:121-126](), [docling/pipeline/vlm_pipeline.py:76-177]()

---

## Data Flow: From Input to Output

This diagram illustrates the flow of data from the conceptual natural language domain entities to the concrete code entities involved in document conversion.

**Document Conversion Data Flow**
```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        InputDoc["Input Document\n(PDF, DOCX, HTML, Audio, Video)"]
        ConversionRes["Conversion Result\n(ConversionResult)"]
        StructuredDoc["DoclingDocument\n(Unified representation)"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        DocConv["DocumentConverter\n(class DocumentConverter)"]
        InputDocModel["InputDocument\n(class InputDocument)"]
        Backend["AbstractDocumentBackend\n(e.g. ThreadedDoclingParseDocumentBackend)"]
        Pipeline["BasePipeline & Subclasses\n(StandardPdfPipeline, SimplePipeline, VlmPipeline)"]
        OutputDoc["DoclingDocument\n(from docling_core.types.doc)"]
        ConvResult["ConversionResult\n(class ConversionResult)"]
    end

    InputDoc -- "Presented to" --> DocConv
    DocConv -- "Creates" --> InputDocModel
    InputDocModel -- "Instantiates" --> Backend
    Backend -- "Feeds data to" --> Pipeline
    Pipeline -- "Generates" --> OutputDoc
    OutputDoc -- "Wrapped into" --> ConvResult
    ConvResult -- "Returned as" --> ConversionRes
```
Sources: [docling/document_converter.py:1-193](), [docling/datamodel/document.py:130-204](), [docling/pipeline/standard_pdf_pipeline.py:84-158]()

---

## Domain Specific Terms

| Term                   | Definition                                                                                     | Code Pointer                                   |
| ---------------------- | ---------------------------------------------------------------------------------------------- | ----------------------------------------------|
| **OCR Options**         | Configuration objects controlling OCR engine usage with parameters for Tesseract, EasyOCR, RapidOCR, etc. | [docling/datamodel/pipeline_options.py:196-199]() |
| **Layout Model**        | Machine learning models for detecting document regions such as headers, footers, tables, etc.  | [docling/pipeline/standard_pdf_pipeline.py:64-67]() |
| **Furniture**           | Document parts not forming main body content, e.g., headers, footers, page numbers, footnotes; treated as decorative | [docling/datamodel/document.py:89-108]()       |
| **InputFormat**         | Enumerated constants defining supported document input formats like PDF, DOCX, AUDIO, VIDEO, JATS XML, etc.  | [docling/datamodel/base_models.py:97-137]()    |
| **Accelerator**         | Hardware acceleration configuration for machine learning pipelines (CPU, CUDA, MPS, XPU)       | [docling/datamodel/pipeline_options.py:33-33]() |
| **RunContext**          | Execution context object isolating mutable state during threaded pipeline processing           | [docling/pipeline/standard_pdf_pipeline.py:133-144]() |

Sources: [docling/datamodel/pipeline_options.py:33-199](), [docling/pipeline/standard_pdf_pipeline.py:64-144](), [docling/datamodel/document.py:89-108](), [docling/datamodel/base_models.py:97-137]()

---

## Technical Jargon & Abbreviations

* **ASR**  
  Automatic Speech Recognition; implemented via the `AsrPipeline` and Whisper models for converting audio to text.  
  Ref: [docling/document_converter.py:121-121]().

* **VLM (Vision Language Model)**  
  Models combining image and text modalities to understand documents; Docling supports inline (HuggingFace Transformers, MLX, vLLM) and API-based engines (OpenAI-compatible).  
  Ref: [docling/datamodel/pipeline_options_vlm_model.py:60-65](), [docling/pipeline/vlm_pipeline.py:89-99]().

* **JATS**  
  Journal Article Tag Suite, a standard XML format for scholarly articles. Parsed with `JatsDocumentBackend`.  
  Ref: [docling/document_converter.py:65-65]().

* **XBRL**  
  eXtensible Business Reporting Language; an XML format for financial reports parsed with `XBRLDocumentBackend`.  
  Ref: [docling/document_converter.py:67-67]().

* **USPTO**  
  The US Patent and Trademark Office XML format for patent documents, handled by `PatentUsptoDocumentBackend`.  
  Ref: [docling/document_converter.py:66-66]().

* **OTSL**  
  Optimized Table Structure Language, an internal format used by advanced table structure recognition models such as GraniteVision and TableFormer.  
  Ref: [docling/datamodel/pipeline_options.py:178-194]().

* **EBCDIC**  
  Extended Binary Coded Decimal Interchange Code, a mainframe fixed-width encoding format for data files; supported via `EbcdicDocumentBackend`.  
  Ref: [docling/document_converter.py:39-39]().

Sources: [docling/document_converter.py:39-121](), [docling/datamodel/pipeline_options_vlm_model.py:60-65](), [docling/pipeline/vlm_pipeline.py:89-99](), [docling/datamodel/pipeline_options.py:178-194]()

---

## Internal Components & Registry

Docling uses a plugin-based architecture employing factories to enable modular loading and extension of OCR, layout, and table structure components.

**Factory and Plugin Architecture**
```mermaid
graph LR
    subgraph RegistrySystem ["Registry System"]
        BaseF["BaseFactory"]
        OcrF["get_ocr_factory\n(docling.models.factories)"]
        LayoutF["get_layout_factory\n(docling.models.factories)"]
        TableF["get_table_structure_factory\n(docling.models.factories)"]
    end

    subgraph Plugins ["Plugins and Models"]
        TesseractP["Tesseract OCR Model"]
        EasyOcrP["EasyOCR Model"]
        RapidOcrP["RapidOCR Model"]
    end

    OcrF -- "Loads" --> TesseractP
    OcrF -- "Loads" --> EasyOcrP
    OcrF -- "Loads" --> RapidOcrP

    DocConv["DocumentConverter\n(class DocumentConverter)"] -- "Uses via factories" --> OcrF
    DocConv -- "Uses via factories" --> LayoutF
    DocConv -- "Uses via factories" --> TableF
```
Sources: [docling/document_converter.py:1-193](), [docling/pipeline/standard_pdf_pipeline.py:63-67]()

- The pipeline system leverages robust input routing via enums `InputFormat` and dictionaries mapping extensions and mime types [docling/datamodel/base_models.py:153-217]().
- KServe v2 integration provides remote gRPC/HTTP based inference serving capabilities for models such as OCR and object detection [docling/datamodel/pipeline_options.py:40-40]().
- The `ThreadedDoclingParseDocumentBackend` is an advanced, performant PDF parser backend implementing multi-threaded parsing using the `docling-parse` library [docling/document_converter.py:36-38]().

Sources: [docling/datamodel/base_models.py:153-217](), [docling/datamodel/pipeline_options.py:40-40](), [docling/document_converter.py:36-38]()

---

## Additional Notes

**Supported Formats Overview**

Docling supports an extensive variety of input and output formats unified by the `InputFormat` and `OutputFormat` enumerations. Input formats include:

- Office documents: DOCX, XLSX, PPTX, and legacy DOC, XLS, PPT
- Markup: Markdown, AsciiDoc, HTML, MHTML
- PDF and images: PDF, JPG, PNG, TIFF, GIF, WEBP
- Audio and video: WAV, MP3, MP4, MOV, and transcription outputs via ASR
- Specialized XML schemas: JATS, USPTO, XBRL, DocLang
- Others: EBCDIC, BoxNote, Email, AFP, EPUB, and iWork Documents

Output formats include Markdown, JSON, HTML, DocLang XML, plain text, doctags, chunks, WebVTT, and LaTeX.

Sources: [docling/datamodel/base_models.py:97-152]()

---

# Summary

This glossary page serves as a reference to understand the key terms, domain concepts, technical jargon, and architectural components of the Docling codebase. It clarifies how documents traverse from raw inputs through backend abstractions, pipeline stages, and finally into rich, structured representations (`DoclingDocument`) suitable for downstream AI and ML workflows.

New engineers can leverage the code pointers and diagrams to quickly map domain-level ideas to precise implementations, facilitating effective navigation and extension of the system.

**Sources**:  
- [docling/document_converter.py:1-193]()  
- [docling/datamodel/document.py:30-38]()  
- [docling/datamodel/base_models.py:88-217]()  
- [docling/backend/abstract_backend.py:30-70]()  
- [docling/pipeline/standard_pdf_pipeline.py:63-158]()  
- [docling/pipeline/vlm_pipeline.py:76-177]()