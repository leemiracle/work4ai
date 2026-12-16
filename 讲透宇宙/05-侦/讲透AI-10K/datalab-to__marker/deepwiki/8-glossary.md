<!-- source: DeepWiki mcp.deepwiki.com · repo datalab-to/marker · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [convert.py](convert.py)
- [convert_single.py](convert_single.py)
- [marker/builders/layout.py](marker/builders/layout.py)
- [marker/builders/line.py](marker/builders/line.py)
- [marker/builders/ocr.py](marker/builders/ocr.py)
- [marker/builders/structure.py](marker/builders/structure.py)
- [marker/config/parser.py](marker/config/parser.py)
- [marker/config/printer.py](marker/config/printer.py)
- [marker/converters/pdf.py](marker/converters/pdf.py)
- [marker/models.py](marker/models.py)
- [marker/processors/equation.py](marker/processors/equation.py)
- [marker/processors/llm/__init__.py](marker/processors/llm/__init__.py)
- [marker/processors/llm/llm_complex.py](marker/processors/llm/llm_complex.py)
- [marker/processors/llm/llm_form.py](marker/processors/llm/llm_form.py)
- [marker/processors/llm/llm_handwriting.py](marker/processors/llm/llm_handwriting.py)
- [marker/processors/llm/llm_image_description.py](marker/processors/llm/llm_image_description.py)
- [marker/processors/llm/llm_table.py](marker/processors/llm/llm_table.py)
- [marker/processors/llm/llm_table_merge.py](marker/processors/llm/llm_table_merge.py)
- [marker/processors/page_header.py](marker/processors/page_header.py)
- [marker/processors/table.py](marker/processors/table.py)
- [marker/processors/table_recon.py](marker/processors/table_recon.py)
- [marker/providers/__init__.py](marker/providers/__init__.py)
- [marker/providers/image.py](marker/providers/image.py)
- [marker/providers/pdf.py](marker/providers/pdf.py)
- [marker/renderers/chunk.py](marker/renderers/chunk.py)
- [marker/renderers/json.py](marker/renderers/json.py)
- [marker/renderers/markdown.py](marker/renderers/markdown.py)
- [marker/schema/__init__.py](marker/schema/__init__.py)
- [marker/schema/blocks/base.py](marker/schema/blocks/base.py)
- [marker/schema/blocks/equation.py](marker/schema/blocks/equation.py)
- [marker/schema/document.py](marker/schema/document.py)
- [marker/schema/groups/page.py](marker/schema/groups/page.py)
- [marker/schema/polygon.py](marker/schema/polygon.py)
- [marker/schema/registry.py](marker/schema/registry.py)
- [marker/schema/text/line.py](marker/schema/text/line.py)
- [marker/schema/text/span.py](marker/schema/text/span.py)
- [marker/services/__init__.py](marker/services/__init__.py)
- [marker/services/claude.py](marker/services/claude.py)
- [marker/services/gemini.py](marker/services/gemini.py)
- [marker/services/ollama.py](marker/services/ollama.py)
- [marker/services/openai.py](marker/services/openai.py)
- [marker/settings.py](marker/settings.py)
- [marker/utils/image.py](marker/utils/image.py)
- [pyproject.toml](pyproject.toml)
- [tests/renderers/test_chunk_renderer.py](tests/renderers/test_chunk_renderer.py)

</details>



This glossary defines technical terms, domain-specific jargon, and internal architectural concepts used within the Marker codebase. It serves as a reference for onboarding engineers to bridge the gap between document processing theory and the specific implementation in the code.

## Core Architectural Terms

### Provider
An abstraction layer responsible for the initial ingestion of raw document formats. It extracts basic text, coordinates, and images before any structural analysis occurs.
*   **Implementation**: `BaseProvider` [marker/providers/__init__.py:12-14]().
*   **Key Classes**: `PdfProvider` [marker/providers/pdf.py:29-31](), which uses `pdftext` and `pypdfium2` to extract raw characters and lines [marker/providers/pdf.py:209-215]().
*   **Data Flow**: Providers output `ProviderPageLines` [marker/providers/__init__.py:17-17](), which are consumed by `LineBuilder` to establish the initial text layer [marker/builders/line.py:148-149]().

### Builder
Components that progressively construct the `Document` object by adding structural layers. Unlike Processors, Builders typically interact with external ML models or raw Provider data to populate the initial `Document` structure.
*   **Implementation**: `BaseBuilder` [marker/builders/__init__.py:1-5]().
*   **Key Classes**: 
    *   `LayoutBuilder`: Performs layout detection using Surya models (`LayoutPredictor` or `FastLayoutPredictor`) [marker/builders/layout.py:76-83]().
    *   `LineBuilder`: Decides per page whether embedded text is valid or needs OCR, and merges provider lines into the document [marker/builders/line.py:18-23]().
    *   `OcrBuilder`: OCRs pages or individual blocks where embedded text is unusable, rebuilding structure from VLM results [marker/builders/ocr.py:28-36]().

### Processor
A modular component that modifies or enhances an existing `Document` object. Processors handle specific logic like table reconstruction, equation conversion, or structural cleanup.
*   **Implementation**: `BaseProcessor` [marker/processors/__init__.py:11-13]().
*   **Key Classes**: `TableProcessor` [marker/processors/table.py:22-33](), `EquationProcessor` [marker/processors/equation.py:18-23](), `CodeProcessor` [marker/converters/pdf.py:86-86]().

### Renderer
The final stage of the pipeline that transforms the internal `Document` representation into a user-facing format.
*   **Implementation**: `BaseRenderer` [marker/renderers/__init__.py:10-12]().
*   **Key Classes**: `MarkdownRenderer` [marker/renderers/markdown.py:44-44](), which utilizes the `Markdownify` engine [marker/renderers/markdown.py:58-73]() to convert HTML representations into clean Markdown.

---

## Technical Concepts & Jargon

### Artifact Dict
A central dictionary passed through the converter lifecycle. It stores and shares heavy dependencies like ML models (Surya) and service instances (LLM clients) across different processors and builders to avoid redundant loading.
*   **Usage**: Initialized and populated in `PdfConverter` [marker/converters/pdf.py:151-161]().

### Block / BlockType
The fundamental unit of the Marker data model. Every piece of content (Text, Table, Equation) is a `Block`. `BlockTypes` is an Enum defining these categories.
*   **Implementation**: `Block` [marker/schema/blocks/base.py:15-17](), `BlockTypes` [marker/schema/blocks/base.py:20-45]().

### Hybrid Mode / Use LLM
A configuration where Marker supplements its standard pipeline with Large Language Models (LLMs) to handle complex structural tasks like table merging, form extraction, or handwriting recognition.
*   **Trigger**: The `--use_llm` flag [README.md:53-53]().
*   **Logic**: Enabled via the `use_llm` attribute in `PdfConverter` [marker/converters/pdf.py:71-74]().

### PolygonBox
A geometry utility used to represent and manipulate coordinates. It supports rescaling between different coordinate spaces (e.g., rescaled from PDF points to high-res image pixels for OCR).
*   **Implementation**: `PolygonBox` [marker/schema/polygon.py:15-17]().
*   **Usage**: Rescaling for table OCR crops [marker/processors/table.py:137-138]() and layout block expansion [marker/builders/layout.py:182-182]().

### Surya
The suite of specialized ML models used by Marker for layout detection, text detection, and OCR.
*   **Integration**: Used via classes like `RecognitionPredictor` [marker/builders/ocr.py:70-71]() and `LayoutPredictor` [marker/builders/layout.py:82-83]().

---

## Natural Language to Code Entity Mapping

### Pipeline Construction Diagram
This diagram bridges the conceptual "Pipeline" to the specific code entities in `PdfConverter` that execute it.

```mermaid
graph TD
    subgraph "Input Processing"
        [DocumentPath] --> [provider_from_filepath]
        [provider_from_filepath] --> [PdfProvider]
    end

    subgraph "Document Construction (Builders)"
        [PdfProvider] --> [LayoutBuilder]
        [LayoutBuilder] --> [LineBuilder]
        [LineBuilder] --> [OcrBuilder]
        [OcrBuilder] --> [StructureBuilder]
    end

    subgraph "Enhancement (Processors)"
        [StructureBuilder] --> [TableProcessor]
        [TableProcessor] --> [EquationProcessor]
        [EquationProcessor] --> [LLMTableProcessor_Optional]
    end

    subgraph "Output Generation (Renderers)"
        [LLMTableProcessor_Optional] --> [MarkdownRenderer]
        [MarkdownRenderer] --> [Markdownify]
    end
```
**Sources**: [marker/converters/pdf.py:82-111](), [marker/converters/pdf.py:17-21](), [marker/renderers/markdown.py:58-73]()

### Data Model Hierarchy
Mapping the logical structure of a document to the Pydantic classes in the schema.

```mermaid
classDiagram
    class Document {
        +List~PageGroup~ pages
        +get_block(block_id)
    }
    class PageGroup {
        +int page_id
        +List~BlockId~ structure
        +add_full_block(block)
        +get_image(highres)
    }
    class Block {
        +BlockId id
        +PolygonBox polygon
        +BlockTypes block_type
        +str html
    }
    class Text {
        +str text
    }
    class PageGroup {
        +dict pdftext_page
    }

    Document "1" *-- "many" PageGroup : contains
    PageGroup "1" *-- "many" Block : references via structure
    Block <|-- Text
```
**Sources**: [marker/schema/document.py:15-20](), [marker/schema/groups/page.py:20-36](), [marker/schema/blocks/base.py:15-17]()

---

## Abbreviations

| Abbreviation | Meaning | Context |
| :--- | :--- | :--- |
| **OCR** | Optical Character Recognition | Triggered by `OcrBuilder` or `EquationProcessor` when text-layer data is insufficient [marker/builders/ocr.py:30-36](), [marker/processors/equation.py:41-46](). |
| **VLM** | Vision Language Model | Refers to the Surya recognition model used for full-page or block-level OCR [marker/builders/ocr.py:30-31](). |
| **MPS** | Metal Performance Shaders | Apple Silicon GPU acceleration support checked in settings [marker/settings.py:42-43](). |
| **Bbox** | Bounding Box | Rectangular coordinates `[x1, y1, x2, y2]` derived from `PolygonBox` [marker/schema/polygon.py:15-17](). |
| **TOC** | Table of Contents | Structural block type handled by `DocumentTOCProcessor` [marker/processors/document_toc.py:1-5](). |

**Sources**:
*   `PdfProvider` and `OcrBuilder`: [marker/providers/pdf.py](), [marker/builders/ocr.py]()
*   `LineBuilder`: [marker/builders/line.py]()
*   `TableProcessor`: [marker/processors/table.py]()
*   `MarkdownRenderer`: [marker/renderers/markdown.py]()
*   `Settings`: [marker/settings.py]()
*   `Document` and `PageGroup`: [marker/schema/document.py](), [marker/schema/groups/page.py]()
*   `PdfConverter`: [marker/converters/pdf.py]()