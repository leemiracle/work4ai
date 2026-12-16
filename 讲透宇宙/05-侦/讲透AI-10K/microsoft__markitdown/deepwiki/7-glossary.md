<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/markitdown/README.md](packages/markitdown/README.md)
- [packages/markitdown/pyproject.toml](packages/markitdown/pyproject.toml)
- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)
- [packages/markitdown/src/markitdown/converters/_cu_converter.py](packages/markitdown/src/markitdown/converters/_cu_converter.py)
- [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py](packages/markitdown/src/markitdown/converters/_doc_intel_converter.py)
- [packages/markitdown/src/markitdown/converters/_image_converter.py](packages/markitdown/src/markitdown/converters/_image_converter.py)
- [packages/markitdown/src/markitdown/converters/_plain_text_converter.py](packages/markitdown/src/markitdown/converters/_plain_text_converter.py)
- [packages/markitdown/tests/test_cu_converter.py](packages/markitdown/tests/test_cu_converter.py)
- [packages/markitdown/tests/test_docintel_html.py](packages/markitdown/tests/test_docintel_html.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the MarkItDown repository. It is intended to assist onboarding engineers in navigating the architecture, converter system, and integration patterns.

## Architecture Terms

### MarkItDown Class
The central orchestrator and entry point for the library. It manages the lifecycle of `DocumentConverter` registrations, handles plugin loading, and provides the high-level `convert` API.
*   **Implementation:** `MarkItDown` class in [packages/markitdown/src/markitdown/_markitdown.py:94-103]().
*   **Key Role:** Dispatches files to the appropriate converter based on MIME type and priority.

### Converter Registry
A collection of `ConverterRegistration` objects stored within the `MarkItDown` instance. Converters are tried in order of their priority.
*   **Implementation:** `self._converters` list in [packages/markitdown/src/markitdown/_markitdown.py:131-131]().
*   **Registration:** Managed via `register_converter()` in [packages/markitdown/src/markitdown/_markitdown.py:207-220]().

### Priority System
A floating-point value assigned to each converter that determines the order of execution. Lower values are tried first.
*   **Constants:** `PRIORITY_SPECIFIC_FILE_FORMAT = 0.0` and `PRIORITY_GENERIC_FILE_FORMAT = 10.0` [packages/markitdown/src/markitdown/_markitdown.py:54-60]().
*   **Usage:** Plugins like `markitdown-ocr` typically use a priority of `-1.0` to override built-in converters [README.md:130-132]().

### StreamInfo
A frozen dataclass that carries metadata about a file stream, such as its extension, MIME type, charset, and original URL. This allows converters to make decisions without re-reading the stream.
*   **Implementation:** Defined in `_stream_info.py` [packages/markitdown/src/markitdown/_stream_info.py:5-18]() and used throughout the conversion pipeline [packages/markitdown/src/markitdown/_markitdown.py:19-19]().

## Converter System Vocabulary

### DocumentConverter
The abstract base class that every conversion module must implement. It defines the contract for checking compatibility and performing the actual conversion.
*   **Interface:** Requires `accepts(self, file_stream, stream_info)` and `convert(self, file_stream, stream_info)` [packages/markitdown/src/markitdown/_base_converter.py:44-67]().

### LLM Captioning
The process of using a Large Language Model (e.g., GPT-4o) to generate text descriptions for images or complex slide layouts.
*   **Implementation:** Handled by the `_get_llm_description` method in `ImageConverter` [packages/markitdown/src/markitdown/converters/_image_converter.py:87-138]().
*   **Configuration:** Controlled by `llm_client` and `llm_model` parameters in the `MarkItDown` constructor [packages/markitdown/src/markitdown/_markitdown.py:149-151]().

### Azure Content Understanding (CU)
A cloud-based integration that provides high-quality multi-modal extraction (documents, images, audio, video) and structured field output.
*   **Implementation:** `ContentUnderstandingConverter` in [packages/markitdown/src/markitdown/converters/_cu_converter.py:1-9]() (referenced in [packages/markitdown/src/markitdown/_markitdown.py:41-41]()).
*   **Modality Routing:** Uses `_resolve_analyzer_modality` and `_get_modality` to route different file types to the correct CU analyzer modality [packages/markitdown/tests/test_cu_converter.py:16-17]().

### Azure Document Intelligence
A service for extracting text and structure from documents using specialized OCR and layout analysis.
*   **Implementation:** `DocumentIntelligenceConverter` [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:130-149]().
*   **Features:** Supports markdown output format natively via `CONTENT_FORMAT = "markdown"` [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:50-52]().

## System Data Flow and Entities

The following diagram illustrates how a file request moves from the API through the selection logic to a specific code entity.

**File Processing Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserRequest["'Convert this PDF'"]
    end

    subgraph "Code Entity Space"
        MID["MarkItDown.convert()"]
        SI["StreamInfo (mimetype='application/pdf')"]
        Registry["self._converters (List[ConverterRegistration])"]
        PDFConv["PdfConverter.convert()"]
        Magika["magika.Magika()"]
    end

    UserRequest --> MID
    MID -- "File Detection" --> Magika
    MID --> SI
    SI --> Registry
    Registry -- "Priority Search" --> PDFConv
    PDFConv -- "Extraction" --> Result["DocumentConverterResult"]
```
*Sources: [packages/markitdown/src/markitdown/_markitdown.py:121-121](), [packages/markitdown/src/markitdown/_markitdown.py:255-280](), [packages/markitdown/src/markitdown/converters/_pdf_converter.py:1-10]()*

## Plugin and Integration Terms

### MCP (Model Context Protocol)
A protocol that allows AI assistants (like Claude Desktop) to use MarkItDown as a tool.
*   **Implementation:** Found in the `markitdown-mcp` package [README.md:1-5]().

### Entry Points
The mechanism used by Python's `importlib.metadata` to discover plugins at runtime. MarkItDown looks for the group `markitdown.plugin`.
*   **Discovery:** `_load_plugins()` function in [packages/markitdown/src/markitdown/_markitdown.py:66-83]().

**Plugin Registration and LLM Integration**
```mermaid
graph LR
    subgraph "External Integrations"
        OpenAI["OpenAI / AzureOpenAI Client"]
        Exif["exiftool (System Binary)"]
    end

    subgraph "MarkItDown Core"
        MID_Class["MarkItDown(enable_plugins=True)"]
        LoadPlugs["_load_plugins()"]
    end

    subgraph "Plugin System"
        EP["entry_points(group='markitdown.plugin')"]
        Reg["register_converter()"]
    end

    MID_Class --> LoadPlugs
    LoadPlugs -- "Metadata Lookup" --> EP
    EP -- "Load" --> Reg
    Reg --> MID_Class
    MID_Class -- "Image Conversion" --> OpenAI
    MID_Class -- "Metadata Extraction" --> Exif
```
*Sources: [packages/markitdown/src/markitdown/_markitdown.py:66-83](), [packages/markitdown/src/markitdown/_markitdown.py:155-178](), [packages/markitdown/src/markitdown/converters/_image_converter.py:69-85]()*

## External Integrations

| Term | Description | Code Pointer |
| :--- | :--- | :--- |
| **ExifTool** | External binary used for extracting metadata from media files (Images/Audio). | [packages/markitdown/src/markitdown/_markitdown.py:155-178]() |
| **Magika** | Google's AI-powered file type identification library used for MIME detection. | [packages/markitdown/src/markitdown/_markitdown.py:121-121]() |
| **Mammoth** | Library used to convert `.docx` files to HTML before Markdown conversion. | [packages/markitdown/pyproject.toml:38-38]() |
| **pdfplumber** | Library for PDF extraction, often used for table and form analysis. | [packages/markitdown/pyproject.toml:44-44]() |
| **to_llm_input** | Helper from the Azure CU SDK used to serialize analysis results into YAML front matter. | [packages/markitdown/src/markitdown/converters/_cu_converter.py:23-23]() |

*Sources: [packages/markitdown/src/markitdown/_markitdown.py:121-178](), [packages/markitdown/pyproject.toml:38-44](), [packages/markitdown/src/markitdown/converters/_cu_converter.py:23-23]()*