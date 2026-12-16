<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 5 Core Components · fetched 2026-11-19 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/models.py](marker/models.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/providers/__init__.py](marker/providers/__init__.py)
- [marker/providers/image.py](marker/providers/image.py)
- [marker/providers/pdf.py](marker/providers/pdf.py)
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/schema/text/line.py](marker/schema/text/line.py)
- [marker/schema/text/span.py](marker/schema/text/span.py)

</details>



This page provides an overview of the main architectural components that form Marker's document processing pipeline. These components work together to transform input documents (PDFs, images, PPTX, DOCX, XLSX, HTML, EPUB) into structured output formats (Markdown, JSON, HTML, chunks). [marker/converters/pdf.py:59-62]()

For detailed information about specific component types, see:
- **Converters and pipeline orchestration**: [Converters](#5.1) — Deep dive into `BaseConverter`, `PdfConverter`, and the orchestration of the full pipeline.
- **Providers and Input Handling**: [Providers and Input Handling](#5.2) — Documentation of `PdfProvider`, `ImageProvider`, and format-specific extraction.
- **Builders and Document Construction**: [Builders and Document Construction](#5.3) — How `LayoutBuilder`, `LineBuilder`, and `OcrBuilder` construct the `Document` object.
- **Processors and Content Enhancement**: [Processors and Content Enhancement](#5.4) — Reference for standard processors like `TableProcessor` and LLM-enhanced processors.
- **Renderers and Output Generation**: [Renderers and Output Generation](#5.5) — How `MarkdownRenderer` and `JSONRenderer` transform `Document` objects to final outputs.
- **Data Schema and Block Types**: [Data Schema and Block Types](#5.6) — Reference for the `Document` data model and `BlockTypes`.
- **Model Management**: [Model Management](#5.7) — Documentation of ML model loading and the `create_model_dict` system.

## Component Overview

Marker is organized into six primary component types that form a processing pipeline:

| Component Type | Location | Purpose | Key Classes |
|---------------|----------|---------|-------------|
| **Converters** | `marker/converters/` | Orchestrate the entire conversion pipeline | `BaseConverter`, `PdfConverter` [marker/converters/pdf.py:59]() |
| **Providers** | `marker/providers/` | Read and extract raw data from input files | `BaseProvider`, `PdfProvider`, `ImageProvider` [marker/providers/__init__.py:51]() |
| **Builders** | `marker/builders/` | Construct initial document structure from raw data | `LayoutBuilder`, `LineBuilder`, `OcrBuilder` [marker/converters/pdf.py:18-21]() |
| **Processors** | `marker/processors/` | Refine and enhance document blocks (includes LLM) | `TableProcessor`, `LLMTableProcessor`, `SectionHeaderProcessor` [marker/converters/pdf.py:82-111]() |
| **Renderers** | `marker/renderers/` | Transform document structure into output formats | `BaseRenderer`, `MarkdownRenderer` [marker/converters/pdf.py:45]() |
| **Schema** | `marker/schema/` | Define data structures for document representation | `Document`, `PageGroup`, `Block`, `BlockTypes` [marker/schema/document.py:3]() |

Additionally, there is a **Model Management** system at `marker/models.py` that handles loading and sharing ML models across components via a thin-client architecture. [marker/models.py:8-42]()

**Sources:** [marker/converters/pdf.py:59-111](), [marker/models.py:8-42](), [marker/providers/__init__.py:51]()

## Pipeline Architecture

The following diagram shows how components interact in the conversion pipeline, associating system names with code entities:

```mermaid
graph TB
    subgraph "Input Layer"
        InputFile["Input File (PDF/Image)"]
    end
    
    subgraph "marker/providers/"
        provider_from_filepath["provider_from_filepath()"]
        PdfProvider["PdfProvider (pdftext extraction)"]
        ImageProvider["ImageProvider"]
    end
    
    subgraph "marker/builders/"
        LayoutBuilder["LayoutBuilder (surya.layout)"]
        LineBuilder["LineBuilder"]
        OcrBuilder["OcrBuilder (surya.recognition)"]
    end
    
    subgraph "marker/schema/"
        Document["Document (Root)"]
        PageGroup["PageGroup (Page Container)"]
        Block["Block (Base Entity)"]
        BlockTypes["BlockTypes (Enum)"]
    end
    
    subgraph "marker/processors/"
        TableProcessor["TableProcessor"]
        LLMTableProcessor["LLMTableProcessor"]
        EquationProcessor["EquationProcessor"]
    end
    
    subgraph "marker/renderers/"
        MarkdownRenderer["MarkdownRenderer"]
    end
    
    subgraph "marker/converters/"
        PdfConverter["PdfConverter (Main Orchestrator)"]
    end
    
    subgraph "marker/models.py"
        create_model_dict["create_model_dict() -> artifact_dict"]
    end
    
    InputFile --> provider_from_filepath
    provider_from_filepath --> PdfProvider
    PdfProvider --> LayoutBuilder
    create_model_dict --> LayoutBuilder
    create_model_dict --> OcrBuilder
    
    LayoutBuilder --> PageGroup
    PageGroup --> Block
    
    PdfConverter --> LayoutBuilder
    PdfConverter --> TableProcessor
    PdfConverter --> MarkdownRenderer
    
    TableProcessor --> Document
    MarkdownRenderer --> Output["Final Output"]
```

**Pipeline Flow Description:**
1. **Input → Provider**: Files are opened by a provider selected via `provider_from_filepath`. [marker/converters/pdf.py:16]()
2. **Provider → Builder**: Raw data is processed by builders like `LayoutBuilder` which uses Surya models to detect regions. [marker/builders/layout.py:21]()
3. **Builder → Schema**: Builders construct the `Document` object, populating `PageGroup` with `Block` instances like `Text`, `Table`, or `Equation`. [marker/schema/groups/page.py:20]()
4. **Schema → Processor**: `PdfConverter` executes a sequence of `default_processors` (e.g., `TableProcessor`, `EquationProcessor`) to refine the content. [marker/converters/pdf.py:82-111]()
5. **Schema → Renderer**: Renderers transform the finalized document structure into output formats. [marker/converters/pdf.py:45]()

**Sources:** [marker/converters/pdf.py:16-111](), [marker/builders/layout.py:21-31](), [marker/schema/groups/page.py:20-33](), [marker/models.py:8-42]()

## Component Interaction Flow

The following diagram shows the data flow through the pipeline with specific focus on how `artifact_dict` (models) and `llm_service` are injected into the conversion lifecycle:

```mermaid
sequenceDiagram
    participant User
    participant PdfConverter
    participant artifact_dict
    participant LayoutBuilder
    participant Processor
    participant Renderer
    
    User->>PdfConverter: __init__(artifact_dict, llm_service)
    PdfConverter->>artifact_dict: Inject llm_service [marker/converters/pdf.py:160]
    User->>PdfConverter: __call__(filepath)
    PdfConverter->>LayoutBuilder: __call__(document, provider) [marker/builders/layout.py:95]
    Note over LayoutBuilder: Uses surya models from artifact_dict
    PdfConverter->>Processor: __call__(document) [marker/processors/llm/__init__.py:137]
    Note over Processor: Processors use llm_service for rewrites
    PdfConverter->>Renderer: __call__(document)
    Renderer-->>User: Rendered Output (MD/JSON/HTML)
```

**Sources:** [marker/converters/pdf.py:114-165](), [marker/builders/layout.py:95-109](), [marker/processors/llm/__init__.py:132-145](), [marker/models.py:8-42]()

## Component Responsibilities

### Converters (`marker/converters/`)
Converters orchestrate the entire pipeline and serve as the main API entry points. They manage the `artifact_dict` containing shared ML models and execute the conversion stages in sequence. `PdfConverter` defines a standard list of processors to handle everything from line merging to LLM-based table correction. [marker/converters/pdf.py:82-111]()

### Providers (`marker/providers/`)
Providers abstract input file handling. `PdfProvider` uses `pdftext` for high-speed text extraction [marker/providers/pdf.py:29-32](), while `ImageProvider` handles raw image files by treating them as single-page documents. [marker/providers/image.py:10-17]()

### Builders (`marker/builders/`)
Builders construct the document structure. `LayoutBuilder` performs layout detection using either 'balanced' (VLM) or 'fast' (rf-detr) modes [marker/builders/layout.py:26-31](). `OcrBuilder` handles text recognition for non-digital or garbled text. [marker/converters/pdf.py:20]()

### Processors (`marker/processors/`)
Processors refine document blocks. Marker includes a massive library of processors for:
- **Structural Cleanup**: `BlockRelabelProcessor`, `LineMergeProcessor`, `BlankPageProcessor`. [marker/converters/pdf.py:83-84, 109]()
- **Content Specifics**: `TableProcessor`, `EquationProcessor`, `CodeProcessor`, `FootnoteProcessor`. [marker/converters/pdf.py:86-96]()
- **LLM Enhancement**: `LLMTableProcessor`, `LLMFormProcessor`, `LLMMathBlockProcessor`. [marker/converters/pdf.py:97-105]()

### Renderers (`marker/renderers/`)
Renderers transform the `Document` object into final formats. The `MarkdownRenderer` is the default [marker/converters/pdf.py:148](), transforming the block hierarchy into a clean Markdown string.

### Schema (`marker/schema/`)
Defines the core data models:
- **Document**: The root container holding metadata and pages. [marker/schema/document.py:3]()
- **PageGroup**: Represents a single page and its contained blocks, managing image rendering and block assignment. [marker/schema/groups/page.py:20-33]()
- **Block**: The base class for all content elements, containing a `polygon`, `id`, and metadata. [marker/schema/blocks/base.py:83-102]()

### Models (`marker/models.py`)
The `create_model_dict` function initializes the Surya model suite. In Marker, models are managed via a thin-client architecture where worker processes hold no models directly, allowing multiple workers to share a single GPU efficiently. [marker/models.py:35-42]()

**Sources:** [marker/converters/pdf.py:82-111](), [marker/providers/pdf.py:29-32](), [marker/builders/layout.py:26-31](), [marker/schema/blocks/base.py:83-102](), [marker/models.py:8-42]()

---

