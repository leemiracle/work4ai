<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 4 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/models.py](marker/models.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/settings.py](marker/settings.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a comprehensive overview of the Marker system architecture, design principles, and component relationships. It covers the high-level system structure, core processing pipeline, and how the various components interact to convert documents into structured formats.

For detailed information about specific components, see **Core Components (Section 5)**. For usage patterns and configuration, see **User Guide (Section 3)**. For extending the system with custom components, see **Development Guide (Section 7)**.

## System Purpose and Design Principles

Marker converts PDF, image, PPTX, DOCX, XLSX, HTML, and EPUB files into Markdown, JSON, HTML, or chunk formats through a pipeline architecture [README.md:23-32]().

**Core Design Principles:**
- **Modular Pipeline**: Sequential processing stages via `Provider → Builder → Processor → Renderer` [marker/converters/pdf.py:176-191]().
- **Provider-Based Input**: `provider_from_filepath()` registry maps file extensions to provider classes [marker/converters/pdf.py:16-17](), [marker/converters/pdf.py:177]().
- **ML Model Integration**: Surya models (layout, OCR, detection) are managed via `create_model_dict()`. Marker 2.0 uses a thin-client architecture where workers hold no heavy models, instead communicating with shared inference servers [marker/models.py:8-42]().
- **Optional LLM Enhancement**: `BaseLLMProcessor` subclasses enhance output accuracy (e.g., table merging, form extraction) when `use_llm=True` [marker/processors/llm/__init__.py:37-69]().
- **Configuration via Injection**: `PdfConverter` injects config and models into components during initialization [marker/converters/pdf.py:122-168]().

**Sources:** [marker/converters/pdf.py:1-200](), [README.md:23-32](), [marker/models.py:8-42](), [marker/processors/llm/__init__.py:37-69]()

## High-Level System Architecture

### Entry Points to Core Converter

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_SINGLE["marker_single<br/>convert_single_cli()"]
        CLI_BATCH["marker<br/>convert_cli()"]
        GUI["marker_gui<br/>streamlit_app_cli()"]
        SERVER["marker_server<br/>server_cli()"]
        PYTHON["Python API<br/>converter = PdfConverter()"]
    end
    
    subgraph "Converter Initialization"
        CONVERTER["PdfConverter.__init__()<br/>artifact_dict, processor_list<br/>renderer, llm_service"]
        SETTINGS["marker.settings.Settings<br/>TORCH_DEVICE_MODEL"]
        MODEL_DICT["create_model_dict()<br/>Returns: layout_model,<br/>recognition_model,<br/>fast_layout_model,<br/>ocr_error_model"]
    end
    
    subgraph "Main Conversion Flow"
        CALL["PdfConverter.__call__(filepath)"]
        BUILD_DOC["build_document(filepath)<br/>Returns: Document"]
        RENDERER["renderer(document)<br/>Returns: rendered output"]
    end
    
    CLI_SINGLE --> CONVERTER
    CLI_BATCH --> CONVERTER
    GUI --> CONVERTER
    SERVER --> CONVERTER
    
    SETTINGS --> CONVERTER
    MODEL_DICT --> CONVERTER
    PYTHON --> CONVERTER
    
    CONVERTER --> CALL
    CALL --> BUILD_DOC
    BUILD_DOC --> RENDERER
```

**Sources:** [marker/converters/pdf.py:114-170](), [marker/settings.py:10-52](), [marker/models.py:8-61](), [pyproject.toml:48-52]()

## Core Processing Pipeline

### PdfConverter.build_document() Pipeline

The `build_document()` method orchestrates the document construction pipeline, transitioning from raw bytes to a structured `Document` object [marker/converters/pdf.py:176-191]().

```mermaid
graph TB
    subgraph "Input Stage"
        FILEPATH["filepath: str"]
        PROVIDER_REG["provider_from_filepath(filepath)<br/>Returns: Provider class"]
        PROVIDER["provider = PdfProvider(filepath, config)"]
    end
    
    subgraph "Builder Initialization"
        LAYOUT_BUILDER["layout_builder = LayoutBuilder<br/>(layout_model, fast_layout_model, config)"]
        LINE_BUILDER["line_builder = LineBuilder<br/>(ocr_error_model, config)"]
        OCR_BUILDER["ocr_builder = OcrBuilder<br/>(recognition_model, config)"]
        STRUCT_BUILDER["structure_builder = StructureBuilder<br/>(config)"]
    end
    
    subgraph "Document Construction"
        DOC_INIT["1. DocumentBuilder(provider)<br/>Creates Document()"]
        LAYOUT_CALL["2. LayoutBuilder(document, provider)<br/>Adds layout blocks via surya"]
        LINE_CALL["3. LineBuilder(document, provider)<br/>Adds Line, Span blocks"]
        OCR_CALL["4. OcrBuilder(document, provider)<br/>OCRs lines/blocks if needed"]
    end
    
    subgraph "Processor Loop"
        PROC_LOOP["for processor in self.processor_list:<br/>    processor(document)"]
        TABLE_P["TableProcessor"]
        LLM_TABLE_P["LLMTableProcessor"]
        TEXT_P["TextProcessor"]
    end
    
    FILEPATH --> PROVIDER_REG
    PROVIDER_REG --> PROVIDER
    
    PROVIDER --> DOC_INIT
    LAYOUT_BUILDER --> LAYOUT_CALL
    LINE_BUILDER --> LINE_CALL
    OCR_BUILDER --> OCR_CALL
    
    DOC_INIT --> LAYOUT_CALL
    LAYOUT_CALL --> LINE_CALL
    LINE_CALL --> OCR_CALL
    OCR_CALL --> PROC_LOOP
```

**Sources:** [marker/converters/pdf.py:17-44](), [marker/converters/pdf.py:176-191](), [marker/builders/layout.py:21-95](), [marker/models.py:43-61]()

## Component Relationships and Dependencies

### Dependency Injection via artifact_dict

The `PdfConverter` uses `resolve_dependencies()` to inject models and services into builders and processors [marker/converters/pdf.py:151-160]().

```mermaid
graph TB
    subgraph "artifact_dict (Code Entity Space)"
        CREATE_MODELS["create_model_dict()<br/>marker/models.py:8"]
        LAYOUT_MODEL["'layout_model': LayoutPredictor"]
        RECOGNITION_MODEL["'recognition_model': RecognitionPredictor"]
        FAST_LAYOUT["'fast_layout_model': FastLayoutPredictor"]
        OCR_ERROR_MODEL["'ocr_error_model': OCRErrorPredictor"]
        LLM_SERVICE_KEY["'llm_service': BaseService"]
    end
    
    subgraph "Builder/Processor Consumers"
        LAYOUT_BUILDER["LayoutBuilder(layout_model, fast_layout_model, config)"]
        LINE_BUILDER["LineBuilder(ocr_error_model, config)"]
        OCR_BUILDER["OcrBuilder(recognition_model, config)"]
        LLM_TABLE_PROC["LLMTableProcessor(llm_service, config)"]
    end
    
    CREATE_MODELS --> LAYOUT_MODEL
    CREATE_MODELS --> RECOGNITION_MODEL
    CREATE_MODELS --> FAST_LAYOUT
    CREATE_MODELS --> OCR_ERROR_MODEL
    
    LAYOUT_MODEL --> LAYOUT_BUILDER
    FAST_LAYOUT --> LAYOUT_BUILDER
    OCR_ERROR_MODEL --> LINE_BUILDER
    RECOGNITION_MODEL --> OCR_BUILDER
    LLM_SERVICE_KEY --> LLM_TABLE_PROC
```

**Sources:** [marker/converters/pdf.py:151-166](), [marker/models.py:43-61](), [marker/builders/layout.py:76-85](), [marker/processors/llm/__init__.py:60-68]()

## Processing Stages and Block Types

### Document Construction Stages

| Stage | Component | Primary Action | Block Types Modified |
|-------|-----------|----------------|---------------------|
| **Document Init** | `DocumentBuilder` | Initializes `Document` and `PageGroup` objects | Creates: `Document`, `PageGroup` [marker/schema/groups/page.py:20-33]() |
| **Layout Detection** | `LayoutBuilder` | Performs layout detection via Surya (VLM or Fast) | Creates: `Text`, `Table`, `Picture`, `SectionHeader`, etc. [marker/builders/layout.py:109-129]() |
| **Line Detection** | `LineBuilder` | Detects text lines within blocks using `pdftext` or detection models | Creates: `Line` blocks |
| **OCR Processing** | `OcrBuilder` | Extracts text from images or garbled blocks | Creates: `Span` blocks |

**Sources:** [marker/builders/layout.py:21-166](), [marker/schema/groups/page.py:20-41](), [marker/schema/blocks/base.py:83-106]()

### Processor Stage Block Type Handling

Default processors defined in `PdfConverter` [marker/converters/pdf.py:82-111]():

| Processor | block_types Target | Primary Action |
|-----------|---------------------|----------------|
| `BlockRelabelProcessor` | All | Corrects initial layout labels |
| `TableProcessor` | `Table` | Extracts table cells and grid structure from text layer |
| `LLMTableProcessor` | `Table`, `TOC` | Corrects table HTML using LLM prompts [marker/processors/llm/__init__.py:82-106]() |
| `SectionHeaderProcessor` | `SectionHeader` | Assigns heading levels and hierarchy |
| `TextProcessor` | `Text` | Cleans and merges text blocks |

**Sources:** [marker/converters/pdf.py:82-111](), [marker/processors/llm/__init__.py:37-58]()

## LLM Integration Architecture

### LLM Processor Class Hierarchy

```mermaid
graph TB
    subgraph "Base LLM Abstractions"
        BASE_LLM["BaseLLMProcessor<br/>marker/processors/llm/__init__.py:37<br/>use_llm, max_concurrency"]
        
        SIMPLE_BASE["BaseLLMSimpleBlockProcessor<br/>:177<br/>rewrite_block()"]
        
        COMPLEX_BASE["BaseLLMComplexBlockProcessor<br/>:132<br/>rewrite_blocks()"]
    end
    
    subgraph "Simple Block Processors"
        FORM_PROC["LLMFormProcessor"]
        IMAGE_PROC["LLMImageDescriptionProcessor"]
        HANDWRITING_PROC["LLMHandwritingProcessor"]
    end
    
    subgraph "Complex Block Processors"
        TABLE_PROC["LLMTableProcessor"]
        TABLE_MERGE_PROC["LLMTableMergeProcessor"]
        MATH_PROC["LLMMathBlockProcessor"]
    end
    
    BASE_LLM --> SIMPLE_BASE
    BASE_LLM --> COMPLEX_BASE
    
    SIMPLE_BASE --> FORM_PROC
    SIMPLE_BASE --> IMAGE_PROC
    SIMPLE_BASE --> HANDWRITING_PROC
    
    COMPLEX_BASE --> TABLE_PROC
    COMPLEX_BASE --> TABLE_MERGE_PROC
    COMPLEX_BASE --> MATH_PROC
```

**Sources:** [marker/processors/llm/__init__.py:37-207](), [marker/converters/pdf.py:97-107]()

### LLM Execution Flow

The `BaseLLMComplexBlockProcessor` manages parallel execution across document blocks using a `ThreadPoolExecutor` [marker/processors/llm/__init__.py:163-171]():

1.  **Extraction**: `extract_image()` crops the block image from the high-resolution page using `expansion` parameters [marker/processors/llm/__init__.py:69-80]().
2.  **Normalization**: `normalize_block_json()` creates a representation for the LLM including normalized (0-1000) bounding boxes and HTML [marker/processors/llm/__init__.py:82-106]().
3.  **Inference**: `llm_service` (e.g., `GoogleGeminiService`) sends the image and prompt to the configured LLM provider [marker/processors/llm/__init__.py:60-68]().
4.  **Update**: `handle_rewrites()` updates the document blocks based on the LLM response by parsing `BlockId` strings [marker/processors/llm/__init__.py:110-130]().

**Sources:** [marker/processors/llm/__init__.py:69-130](), [marker/processors/llm/__init__.py:163-171](), [marker/converters/pdf.py:159-161]()

## Data Flow and Document Model

The `Document` object serves as the central data structure flowing through the pipeline [marker/schema/document.py:3]().

```mermaid
graph TD
    subgraph "Document Model (Code Entity Space)"
        DOC["marker.schema.document.Document<br/>pages: List[PageGroup]"]
        PAGE["marker.schema.groups.page.PageGroup<br/>children: List[Block]<br/>structure: List[BlockId]"]
        BLOCK["marker.schema.blocks.base.Block<br/>polygon: PolygonBox<br/>block_type: BlockTypes"]
        BLOCK_ID["marker.schema.blocks.base.BlockId<br/>page_id, block_id, block_type"]
    end
    
    subgraph "Coordinate Handling"
        POLY["marker.schema.polygon.PolygonBox<br/>bbox: Tuple[float, float, float, float]"]
    end
    
    DOC --> PAGE
    PAGE --> BLOCK
    BLOCK --> BLOCK_ID
    BLOCK --> POLY
```

**Sources:** [marker/schema/document.py:3](), [marker/schema/groups/page.py:20-33](), [marker/schema/blocks/base.py:41-81](), [marker/schema/blocks/base.py:83-106]()

---

