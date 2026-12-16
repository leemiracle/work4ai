<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/datamodel/base_models.py](docling/datamodel/base_models.py)
- [docling/datamodel/document.py](docling/datamodel/document.py)
- [docling/document_converter.py](docling/document_converter.py)
- [docs/concepts/architecture.md](docs/concepts/architecture.md)
- [docs/concepts/serialization.md](docs/concepts/serialization.md)
- [docs/integrations/apify.md](docs/integrations/apify.md)
- [docs/reference/docling_document.md](docs/reference/docling_document.md)
- [docs/usage/supported_formats.md](docs/usage/supported_formats.md)
- [docs/v2.md](docs/v2.md)
- [tests/test_e2e_ocr_conversion.py](tests/test_e2e_ocr_conversion.py)
- [tests/test_input_doc.py](tests/test_input_doc.py)
- [tests/test_verify_utils.py](tests/test_verify_utils.py)
- [tests/verify_utils.py](tests/verify_utils.py)

</details>



## Purpose and Scope

This page provides a high-level overview of Docling's architecture, covering the main components, their interactions, and the core design patterns that enable flexible document processing across a broad range of input formats including PDF, Office documents, HTML, Markdown, images, audio, and video.

Since this is a parent page, it focuses on architectural organization and high-level boundaries. For detailed subsystem coverage, please refer to the following child pages:

- [Document Conversion Flow](#2.1) — Detail the end-to-end flow from input documents through format detection, backend selection, pipeline processing, to `DoclingDocument` output.
- [DoclingDocument Data Model](#2.2) — Document the `DoclingDocument` schema including body/furniture layers, content items (text, tables, pictures), groups, and provenance tracking.
- [Configuration and Pipeline Options](#2.3) — Explain the hierarchical configuration system including `PipelineOptions`, `FormatOptions`, backend options, model presets, and global settings.
- [Format Detection and Routing](#2.4) — Describe how Docling detects input formats using MIME types, extensions, and content analysis, then routes to appropriate backends.
- [Plugin System](#2.5) — Explain the pluggy-based plugin architecture and factories for extending OCR, layout, table structure, and inference engine models.

Sources: [docling/document_converter.py:131-350](), [docling/datamodel/document.py:125-225]()

---

## High-Level Architecture

Docling adopts a modular, layered architecture that separates concerns between format-specific parsing (backends), orchestrated processing (pipelines with AI/ML models), and unified representation (`DoclingDocument`).

### Architecture Layers and Components

Title: Docling System Architecture and Code Entities

```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        CLI["docling.cli.main:app<br/>Typer CLI application"]
        SDK["DocumentConverter class<br/>convert() / convert_all()"]
    end
    
    subgraph CoreOrchestration["Core Orchestration Layer"]
        DC["DocumentConverter<br/>format_to_options: dict[InputFormat, FormatOption]<br/>initialized_pipelines: dict<br/>_get_pipeline()"]
        DCI["_DocumentConversionInput<br/>_guess_format() → InputFormat<br/>docs() → Iterator[InputDocument]"]
        INDOC["InputDocument<br/>file: PurePath<br/>document_hash: str<br/>_backend: AbstractDocumentBackend"]
    end
    
    subgraph BackendLayer["Backend Layer (docling/backend/)"]
        PDF_DLPV4["ThreadedDoclingParseDocumentBackend"]
        PDF_PYP["PyPdfiumDocumentBackend"]
        OFF_WORD["MsWordDocumentBackend<br/>python-docx"]
        OFF_EXCEL["MsExcelDocumentBackend<br/>openpyxl"]
        OFF_PPT["MsPowerpointDocumentBackend<br/>python-pptx"]
        WEB_HTML["HTMLDocumentBackend<br/>BeautifulSoup"]
        WEB_MD["MarkdownDocumentBackend<br/>marko"]
        IMG_BACK["ImageDocumentBackend<br/>Pillow"]
        AUD_BACK["NoOpBackend for ASR"]
        VIDEO_BACK["NoOpBackend for Video"]
        EMAIL_BACK["EmailDocumentBackend<br/>mailparser / oxmsg"]
        LATEX_BACK["LatexDocumentBackend<br/>pylatexenc"]
        JATS_BACK["JatsDocumentBackend<br/>BeautifulSoup"]
        USPTO_BACK["PatentUsptoDocumentBackend<br/>BeautifulSoup"]
        XBRL_BACK["XBRLDocumentBackend<br/>lxml"]
        ODT_BACK["OdtDocumentBackend<br/>odfpy"]
        ODS_BACK["OdsDocumentBackend<br/>odfpy"]
        ODP_BACK["OdpDocumentBackend<br/>odfpy"]
        IWORK_BACK["IWorkPagesDocumentBackend<br/>iwork-extractor"]
        EBCDIC_BACK["EbcdicDocumentBackend<br/>cobol-parser"]
        METS_GBS_BACK["MetsGbsDocumentBackend<br/>tarfile, zipfile"]
        BOXNOTE_BACK["BoxNoteDocumentBackend"]
        VTT_BACK["WebVTTDocumentBackend"]
        DCLX_BACK["DocLangArchiveBackend"]
        JSON_DOCLING_BACK["DoclingJSONBackend"]
    end
    
    subgraph PipelineLayer["Pipeline Layer (docling/pipeline/)"]
        PIPE_STD["StandardPdfPipeline<br/>ThreadedStandardPdfPipeline"]
        PIPE_VLM["VlmPipeline"]
        PIPE_SMP["SimplePipeline"]
        PIPE_ASR["AsrPipeline"]
        PIPE_VID["VideoPipeline"]
    end
    
    subgraph ModelLayer["Model Layer (docling/models/)"]
        MDL_LAYOUT["Layout detection models<br/>Heron/RT-DETR/Egret"]
        MDL_OCR["OCR models<br/>RapidOCR/EasyOCR/Tesseract"]
        MDL_TABLE["Table structure model<br/>TableFormer"]
        MDL_VLM["Vision-language models<br/>GraniteDocling/SmolDocling"]
        MDL_ASR["ASR models<br/>Whisper / MLX-Whisper"]
    end
    
    subgraph OutputLayer["Output Layer"]
        DLDOC["DoclingDocument<br/>docling_core.types.doc"]
        CRES["ConversionResult<br/>document: DoclingDocument<br/>status: ConversionStatus<br/>errors: list[ErrorItem]<br/>timings: dict[str, ProfilingItem]"]
    end
    
    CLI --> DC
    SDK --> DC
    
    DC --> DCI
    DCI --> INDOC
    
    INDOC --> PDF_DLPV4
    INDOC --> PDF_PYP
    INDOC --> OFF_WORD
    INDOC --> OFF_EXCEL
    INDOC --> OFF_PPT
    INDOC --> WEB_HTML
    INDOC --> WEB_MD
    INDOC --> IMG_BACK
    INDOC --> AUD_BACK
    INDOC --> VIDEO_BACK
    INDOC --> EMAIL_BACK
    INDOC --> LATEX_BACK
    INDOC --> JATS_BACK
    INDOC --> USPTO_BACK
    INDOC --> XBRL_BACK
    INDOC --> ODT_BACK
    INDOC --> ODS_BACK
    INDOC --> ODP_BACK
    INDOC --> IWORK_BACK
    INDOC --> EBCDIC_BACK
    INDOC --> METS_GBS_BACK
    INDOC --> BOXNOTE_BACK
    INDOC --> VTT_BACK
    INDOC --> DCLX_BACK
    INDOC --> JSON_DOCLING_BACK
    
    PDF_DLPV4 --> PIPE_STD
    PDF_PYP --> PIPE_STD
    IMG_BACK --> PIPE_STD
    PDF_DLPV4 --> PIPE_VLM
    
    OFF_WORD --> PIPE_SMP
    OFF_EXCEL --> PIPE_SMP
    OFF_PPT --> PIPE_SMP
    WEB_HTML --> PIPE_SMP
    WEB_MD --> PIPE_SMP
    EMAIL_BACK --> PIPE_SMP
    LATEX_BACK --> PIPE_SMP
    JATS_BACK --> PIPE_SMP
    USPTO_BACK --> PIPE_SMP
    XBRL_BACK --> PIPE_SMP
    ODT_BACK --> PIPE_SMP
    ODS_BACK --> PIPE_SMP
    ODP_BACK --> PIPE_SMP
    IWORK_BACK --> PIPE_SMP
    EBCDIC_BACK --> PIPE_SMP
    METS_GBS_BACK --> PIPE_SMP
    BOXNOTE_BACK --> PIPE_SMP
    VTT_BACK --> PIPE_SMP
    DCLX_BACK --> PIPE_SMP
    JSON_DOCLING_BACK --> PIPE_SMP
    
    AUD_BACK --> PIPE_ASR
    VIDEO_BACK --> PIPE_VID
    
    PIPE_STD --> MDL_LAYOUT
    PIPE_STD --> MDL_OCR
    PIPE_STD --> MDL_TABLE
    PIPE_VLM --> MDL_VLM
    PIPE_ASR --> MDL_ASR
    PIPE_VID --> MDL_ASR
    
    PIPE_STD --> DLDOC
    PIPE_VLM --> DLDOC
    PIPE_SMP --> DLDOC
    PIPE_ASR --> DLDOC
    PIPE_VID --> DLDOC
    
    DLDOC --> CRES
```

Sources: [docling/document_converter.py:131-350](), [docling/datamodel/document.py:125-225](), [docling/datamodel/document.py:417-434]()

---

## Key Components

### DocumentConverter

The `DocumentConverter` class is the primary orchestrator facilitating document conversion [docling/document_converter.py:135-150](). It accepts arbitrary inputs, detects formats, routes to backends, selects pipelines, and returns conversion results [docling/document_converter.py:21-67]().

Title: DocumentConverter Pipeline Resolution and Caching

```mermaid
graph TB
    subgraph PublicAPI["Public API Methods"]
        INIT["__init__()<br/>allowed_formats: list[InputFormat]<br/>format_options: dict[InputFormat, FormatOption]"]
        CONVERT["convert()<br/>source: Path | str | DocumentStream → ConversionResult"]
        CONVERTALL["convert_all()<br/>sources: Iterable → Iterator[ConversionResult]"]
        INITPIPE["initialize_pipeline()<br/>format: InputFormat"]
    end
    
    subgraph InternalState["Internal State"]
        FMTOPT["format_to_options<br/>dict[InputFormat, FormatOption]"]
        PIPECACHE["initialized_pipelines<br/>dict[tuple[Type[BasePipeline], str], BasePipeline]"]
        CACHELOCK["_PIPELINE_CACHE_LOCK<br/>threading.Lock()"]
    end
    
    subgraph InternalMethods["Internal Methods"]
        GETPIPE["_get_pipeline()<br/>doc_format: InputFormat → BasePipeline"]
        OPTHASH["_get_pipeline_options_hash()<br/>pipeline_options: PipelineOptions → str (MD5)"]
        CONVERTINT["_convert()<br/>conv_input: _DocumentConversionInput → Iterator[ConversionResult]"]
    end
    
    INIT --> FMTOPT
    CONVERT --> CONVERTALL
    CONVERTALL --> CONVERTINT
    INITPIPE --> GETPIPE
    CONVERTINT --> GETPIPE
    GETPIPE --> OPTHASH
    GETPIPE --> PIPECACHE
    GETPIPE --> CACHELOCK
```

Sources: [docling/document_converter.py:131-283]()

---

### Document Backends

Backends implement format-specific parsing, providing content extraction and metadata acquisition via `AbstractDocumentBackend`, `PaginatedDocumentBackend`, and `DeclarativeDocumentBackend` [docling/backend/abstract_backend.py:10-62]().

For further details, see format-specific routing and backend documentation in [Format Detection and Routing](#2.4).

Sources: [docling/datamodel/document.py:50-57](), [docling/backend/abstract_backend.py:10-62]()

---

### InputDocument and ConversionResult

The document processing lifecycle flows through `InputDocument` (which handles initialization, size limits, and backend instantiation) and `ConversionResult` (which wraps the resulting `DoclingDocument`, status, and profiling metrics) [docling/datamodel/document.py:125-210](), [docling/datamodel/document.py:417-434]().

Sources: [docling/datamodel/document.py:125-210](), [docling/datamodel/document.py:417-434]()

---

### Processing Pipelines

Pipelines coordinate the sequence of steps from backend parsing through model inference to assembling the final `DoclingDocument` [docling/pipeline/base_pipeline.py:49-146](). Subclasses include `SimplePipeline`, `StandardPdfPipeline`, `VlmPipeline`, `AsrPipeline`, and `VideoPipeline` [docling/document_converter.py:121-126]().

Sources: [docling/pipeline/base_pipeline.py:49-146](), [docling/document_converter.py:121-126]()

---

## Configuration System

Docling uses a hierarchical configuration system based on Pydantic models supporting type-safe options such as `PipelineOptions`, `PdfPipelineOptions`, and `AcceleratorOptions` [docling/datamodel/pipeline_options.py:122-488]().

For details, see [Configuration and Pipeline Options](#2.3).

Sources: [docling/datamodel/pipeline_options.py:122-488](), [docling/datamodel/base_models.py:43-55]()

---

## Thread Safety and Concurrency

Docling manages concurrent access via thread locks and executor pools [docling/document_converter.py:92](), [docling/utils/locks.py:6]().

| Lock | Purpose | Location |
| :--- | :------ | :------- |
| `_PIPELINE_CACHE_LOCK` | Protects pipeline cache during lazy initialization | [docling/document_converter.py:92]() |
| `pypdfium2_lock` | Ensures thread safety when accessing `pypdfium2` library | [docling/utils/locks.py:6](), [docling/utils/pdf_outline.py:111]() |

Sources: [docling/document_converter.py:92](), [docling/utils/locks.py:1-6](), [docling/utils/pdf_outline.py:105-120]()

---

## Summary

Docling's architecture provides a robust foundation for multi-format document conversion. For detailed deep-dives into each subsystem, consult the following child pages:

- [Document Conversion Flow](#2.1)
- [DoclingDocument Data Model](#2.2)
- [Configuration and Pipeline Options](#2.3)
- [Format Detection and Routing](#2.4)
- [Plugin System](#2.5)

Sources: [docling/document_converter.py:1-350]()

---

