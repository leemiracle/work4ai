<!-- source: DeepWiki mcp.deepwiki.com · repo docling-project/docling · page 5 Processing Pipelines · fetched 2026-11-19 -->

# Processing Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docling/backend/pdf_backend.py](docling/backend/pdf_backend.py)
- [docling/datamodel/chart_extraction_options.py](docling/datamodel/chart_extraction_options.py)
- [docling/document_extractor.py](docling/document_extractor.py)
- [docling/models/base_model.py](docling/models/base_model.py)
- [docling/models/stages/chart_extraction/granite_vision.py](docling/models/stages/chart_extraction/granite_vision.py)
- [docling/pipeline/base_pipeline.py](docling/pipeline/base_pipeline.py)
- [docling/pipeline/standard_pdf_pipeline.py](docling/pipeline/standard_pdf_pipeline.py)
- [docling/utils/pipeline_cache.py](docling/utils/pipeline_cache.py)
- [docs/examples/chart_extraction.py](docs/examples/chart_extraction.py)
- [docs/examples/data/chart_document.pdf](docs/examples/data/chart_document.pdf)
- [docs/examples/dpk-ingest-chunk-tokenize.ipynb](docs/examples/dpk-ingest-chunk-tokenize.ipynb)
- [docs/examples/extraction.ipynb](docs/examples/extraction.ipynb)
- [tests/test_chart_extraction_tabledata.py](tests/test_chart_extraction_tabledata.py)
- [tests/test_options.py](tests/test_options.py)
- [tests/test_pipeline_cache.py](tests/test_pipeline_cache.py)

</details>



This page documents the pipeline architecture in Docling, which orchestrates the conversion of various input documents into the unified `DoclingDocument` representation. Pipelines coordinate backend document parsing, model-based structured extraction, and enrichment stages, delivering a flexible and extensible framework for diverse document types and workflows.

For detailed pipeline implementations, refer to the child pages:
- [Standard PDF Pipeline](#5.1) — Details multi-stage processing including preprocessing, OCR, layout detection, table structure, assembly, and enrichment, plus the legacy pipeline variant.
- [Threaded Pipeline Architecture](#5.2) — Explains the threading model with `ThreadedPipelineStage`, `ThreadedQueue`, backpressure, and timeout handling for concurrent page processing.
- [VLM Pipeline](#5.3) — Documents the `VlmPipeline` for vision-language model-based document conversion including prompt construction and response parsing, plus the experimental `ThreadedLayoutVlmPipeline`.
- [Simple and Native PDF Pipelines](#5.4) — Explains `SimplePipeline` for declarative backends that directly produce `DoclingDocument`, and the model-free `NativePdfPipeline` for direct PDF parsing without ML models.
- [ASR and Video Pipelines](#5.5) — Documents `AsrPipeline` and `VideoPipeline` for audio and video transcription using Whisper models, including transcriber abstractions and frame sampling.
- [Post-Processing and Enrichment](#5.6) — Details reading order, heading hierarchy, list marker processing, layout postprocessing with R-tree spatial indexing, and the enrichment phase.
- [Extraction Pipeline](#5.7) — Documents `ExtractionVlmPipeline` and `DocumentExtractor` for structured data extraction from documents using NuExtract and VLM models, including `ExtractionResult` and template types.

---

## Pipeline Architecture Overview

The core of Docling’s processing system is a hierarchy of pipeline classes that manage document conversion through sequential phases from raw input to a fully enriched document. Each pipeline subclass provides specific behavior while sharing a common lifecycle and error handling approach.

### Diagram: Pipeline Class Hierarchy
```mermaid
graph TB
    BasePipeline["BasePipeline<br/>(docling.pipeline.base_pipeline)"]
    ConvertPipeline["ConvertPipeline<br/>(docling.pipeline.base_pipeline)"]
    PaginatedPipeline["PaginatedPipeline<br/>(docling.pipeline.base_pipeline)"]
    StandardPdfPipeline["StandardPdfPipeline<br/>(docling.pipeline.standard_pdf_pipeline)"]
    ThreadedStandardPdfPipeline["ThreadedStandardPdfPipeline<br/>(docling.pipeline.threaded_standard_pdf_pipeline)"]

    BasePipeline --> ConvertPipeline
    ConvertPipeline --> PaginatedPipeline
    PaginatedPipeline --> StandardPdfPipeline
    StandardPdfPipeline --> ThreadedStandardPdfPipeline

    classDef abstract fill:#f9f9f9,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5
    class BasePipeline,ConvertPipeline,PaginatedPipeline abstract
```
Sources: [docling/pipeline/base_pipeline.py:62-113](), [docling/pipeline/standard_pdf_pipeline.py:4-17]()

- **BasePipeline** (abstract) defines core lifecycle methods like `execute()`, `_build_document()`, `_assemble_document()`, and `_enrich_document()` [docling/pipeline/base_pipeline.py:62-105]().
- **ConvertPipeline** extends `BasePipeline` to support common enrichment models such as picture classifiers [docling/pipeline/base_pipeline.py:62-67]().
- **PaginatedPipeline** specializes in handling documents with explicit pages (PDF, images) [docling/pipeline/base_pipeline.py:16-18]().
- **StandardPdfPipeline** implements a production-ready, thread-safe pipeline optimized for multi-stage processing of PDFs [docling/pipeline/standard_pdf_pipeline.py:4-17]().

Sources: [docling/pipeline/base_pipeline.py:62-113](), [docling/pipeline/standard_pdf_pipeline.py:4-17]()

---

## Pipeline Components and Flow

Docling pipelines orchestrate three broad categories of components that transform document data stepwise:

### Diagram: Pipeline Component Flow
```mermaid
graph LR
    Backend["DocumentBackend<br/>(docling.backend.abstract_backend)"]
    BuildStages["Build Stages<br/>(e.g., OCR, Layout, Table Structure Models)"]
    EnrichmentModels["Enrichment Models<br/>(e.g., Picture Classifier, Chart Extraction)"]
    OutputDoc["DoclingDocument Output"]

    Backend --> BuildStages
    BuildStages --> EnrichmentModels
    EnrichmentModels --> OutputDoc

    Backend -.-> |"Raw parsed data"| BuildStages
    BuildStages -.-> |"Structured elements"| EnrichmentModels
    EnrichmentModels -.-> |"Metadata annotations"| OutputDoc
```
Sources: [docling/pipeline/base_pipeline.py:50-101](), [docling/models/base_model.py:149-196]()

| Component | Role | Example Code Entities / Notes |
|---|---|---|
| **Document Backend** | Parses raw input files into an initial structured form | `ThreadedDoclingParseDocumentBackend` and `PyPdfiumDocumentBackend` [tests/test_options.py:11-15]() |
| **Build Stages** | Run ML/heuristic extraction steps: OCR, layout, tables | `PagePreprocessingModel`, `ReadingOrderModel`, `TableFormerMode` [tests/test_options.py:31](), OCR models like `EasyOcrModel` [tests/test_options.py:39-41]() |
| **Enrichment Models** | Add metadata annotations (e.g., picture type, chart data) | `DocumentPictureClassifier` [docling/pipeline/base_pipeline.py:37-39](), Chart extraction models based on Granite Vision [docling/models/stages/chart_extraction/granite_vision.py:65-115]() |

Sources: [docling/pipeline/base_pipeline.py:50-101](), [docling/models/base_model.py:149-196](), [docling/models/stages/chart_extraction/granite_vision.py:65-115]()

---

## Pipeline Lifecycle

All pipeline classes implement processing logic primarily through the `BasePipeline.execute` method, which manages the end-to-end lifecycle:

### Diagram: Pipeline Execution Lifecycle Sequence
```mermaid
sequenceDiagram
    participant DC as DocumentConverter
    participant P as BasePipeline
    participant B as DocumentBackend
    participant M as Build & Enrichment Models

    DC->>P: execute(InputDocument)
    activate P

    P->>B: load and parse document
    B-->>P: parsed raw content

    P->>M: run build stages (OCR, layout, tables)
    M-->>P: structural extraction results

    P->>P: _assemble_document()
    P-->>P: finalized DoclingDocument

    P->>M: run enrichment models
    M-->>P: enriched metadata annotations

    P->>P: determine status, cleanup resources
    P-->>DC: ConversionResult
    deactivate P
```
Sources: [docling/pipeline/base_pipeline.py:81-126]()

- `_build_document` implements main structural extraction logic [docling/pipeline/base_pipeline.py:166-168]().
- `_assemble_document` combines parsed parts into a cohesive document [docling/pipeline/base_pipeline.py:170-171]().
- `_enrich_document` applies enrichment models to add classifications and descriptions [docling/pipeline/base_pipeline.py:173-195]().
- Status is set based on error presence; exceptions during execution set failure status [docling/pipeline/base_pipeline.py:105-121]().

Sources: [docling/pipeline/base_pipeline.py:81-126]()

---

## Enrichment Phase

After structural extraction and assembly, enrichment models further annotate the `DoclingDocument`. These models typically operate on batches of relevant document elements in a streaming fashion for performance.

For detailed information on specific enrichments, see [Post-Processing and Enrichment](#5.6).

Sources: [docling/pipeline/base_pipeline.py:150-195](), [docling/models/base_model.py:149-196]()

---

## Pipeline Caching and Reuse

Because pipelines instantiate and configure heavyweight models, Docling supports caching pipelines keyed by a hash of their concrete options. This avoids redundant model loading and enables safe reuse within a process.

- `create_pipeline_options_hash(pipeline_options)` produces a stable hash string [docling/utils/pipeline_cache.py:43-62]().
- Instance caches are maintained keyed by `(pipeline_class, options_hash)` [docling/document_extractor.py:123-125]().

Sources: [docling/utils/pipeline_cache.py:43-62](), [docling/document_extractor.py:123-125]()

---

## See Also

- [Standard PDF Pipeline](#5.1)
- [Threaded Pipeline Architecture](#5.2)
- [VLM Pipeline](#5.3)
- [Simple and Native PDF Pipelines](#5.4)
- [ASR and Video Pipelines](#5.5)
- [Post-Processing and Enrichment](#5.6)
- [Extraction Pipeline](#5.7)

Sources: [docling/pipeline/base_pipeline.py:1-48]()

---

