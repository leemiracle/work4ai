# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/markitdown/README.md](packages/markitdown/README.md)
- [packages/markitdown/src/markitdown/__about__.py](packages/markitdown/src/markitdown/__about__.py)

</details>



MarkItDown is a lightweight Python utility for converting various document formats to Markdown, specifically optimized for ingestion by Large Language Models (LLMs) and text analysis pipelines. The system prioritizes preserving document structure (headings, lists, tables, links) in Markdown format while maintaining token efficiency for LLM processing.

The conversion engine supports over 20 file formats including office documents (DOCX, XLSX, PPTX), PDFs, web content (HTML, RSS, YouTube), media files (images, audio, video), and specialized formats (MSG, ZIP, EPUB). The architecture employs a modular converter registry with priority-based selection, optional external service integrations (Azure Document Intelligence, Azure Content Understanding, LLM captioning), and a plugin system for third-party extensions.

For architectural details, see [Architecture](#1.1). For installation and setup instructions, see [Installation and Setup](#1.2). For CLI usage, see [Command Line Interface](#1.3).

**Sources:** [README.md:1-25](), [packages/markitdown/src/markitdown/__about__.py:4-4]()

---

## System Purpose and Design Philosophy

MarkItDown converts documents to Markdown because mainstream LLMs natively "speak" Markdown, having been trained on vast amounts of Markdown-formatted text [README.md:29-34](). The format is token-efficient and preserves structural semantics (headings, lists, tables) while remaining close to plain text. Unlike high-fidelity conversion tools designed for human consumption, MarkItDown prioritizes programmatic text analysis over visual presentation [README.md:10-10]().

The system distinguishes itself from alternatives like `textract` by focusing on structure preservation rather than raw text extraction [README.md:10-10](). Output maintains hierarchical organization, table layouts, and link relationships, making it suitable for downstream semantic analysis, retrieval-augmented generation (RAG) pipelines, and document understanding workflows.

**Sources:** [README.md:10-10](), [README.md:27-34]()

---

## Monorepo Structure

The repository is organized as a monorepo containing the core library and several specialized extension packages:

| Package | Purpose |
|---------|---------|
| `markitdown` | Core library and CLI tool. |
| `markitdown-mcp` | [Model Context Protocol](https://modelcontextprotocol.io/) server for AI assistants. |
| `markitdown-ocr` | Plugin adding OCR support via LLM Vision to PDF/Office converters. |
| `markitdown-sample-plugin` | Reference implementation for third-party plugin development. |

**Sources:** [README.md:114-165](), [packages/markitdown/README.md:1-6]()

---

## Three-Tier Architecture

The system implements a three-tier architecture separating user interfaces, core orchestration, and format-specific conversion logic.

### Architecture Overview Diagram

```mermaid
graph TB
    subgraph UserInterfaces["User Interface Layer"]
        CLI["markitdown CLI<br/>(packages/markitdown/src/markitdown/__main__.py)"]
        API["MarkItDown class<br/>(packages/markitdown/src/markitdown/_markitdown.py)"]
        MCP["markitdown-mcp server<br/>(packages/markitdown-mcp)"]
    end
    
    subgraph CoreLayer["Core Orchestration Layer"]
        MDCore["MarkItDown instance<br/>convert() methods"]
        Registry["Converter Registry<br/>_converters list"]
        StreamInfo["StreamInfo dataclass<br/>file metadata"]
        MagikaDetection["magika library<br/>ML file detection"]
    end
    
    subgraph ConverterLayer["Converter Ecosystem"]
        DocConverter["DocumentConverter<br/>abstract base class"]
        PdfConv["PdfConverter"]
        DocxConv["DocxConverter"]
        XlsxConv["XlsxConverter"]
        PptxConv["PptxConverter"]
        HtmlConv["HtmlConverter"]
        ImgConv["ImageConverter"]
        AudioConv["AudioConverter"]
        CUConv["ContentUnderstandingConverter"]
        OtherConv["12+ other converters"]
    end
    
    CLI --> MDCore
    API --> MDCore
    MCP --> MDCore
    
    MDCore --> Registry
    MDCore --> StreamInfo
    MDCore --> MagikaDetection
    
    Registry --> DocConverter
    DocConverter --> PdfConv
    DocConverter --> DocxConv
    DocConverter --> XlsxConv
    DocConverter --> PptxConv
    DocConverter --> HtmlConv
    DocConverter --> ImgConv
    DocConverter --> AudioConv
    DocConverter --> CUConv
    DocConverter --> OtherConv
```

**Figure 1: Three-Tier Architecture showing separation between interfaces, orchestration, and conversion logic**

**Sources:** [README.md:73-89](), [README.md:146-156](), [packages/markitdown/README.md:35-43]()

### User Interface Layer

The system provides three entry points for different use cases:

| Interface | Entry Point | Use Case |
|-----------|-------------|----------|
| **CLI** | `markitdown` command | Command-line batch processing, shell pipelines [README.md:73-89](). |
| **Python API** | `MarkItDown` class instantiation | Programmatic integration, custom workflows [packages/markitdown/README.md:35-43](). |
| **MCP Server** | `markitdown-mcp` package | AI assistant integration (Claude Desktop, etc.) [README.md:164-164](). |

All interfaces converge on the `MarkItDown` class, which serves as the central orchestrator for conversion operations.

**Sources:** [README.md:73-89](), [packages/markitdown/README.md:35-43]()

### Core Orchestration Layer

The `MarkItDown` class implements the conversion orchestration logic:

```mermaid
graph LR
    Input["Input<br/>(path/URI/stream)"] --> Convert["convert() method"]
    ConvertStream["convert_stream()"] --> ConvertLocal["convert_local()"]
    ConvertURI["convert_uri()"] --> ConvertLocal
    
    Convert --> ConvertStream
    Convert --> ConvertURI
    
    ConvertLocal --> BuildStreamInfo["Build StreamInfo<br/>(magika, MIME, extension)"]
    BuildStreamInfo --> SelectConverter["Iterate _converters<br/>by priority"]
    SelectConverter --> AcceptsCheck["converter.accepts()<br/>returns bool"]
    AcceptsCheck -->|True| Execute["converter.convert()<br/>returns result"]
    AcceptsCheck -->|False| SelectConverter
    Execute --> Normalize["Normalize markdown<br/>(whitespace, line endings)"]
    Normalize --> Result["DocumentConverterResult"]
```

**Figure 2: Conversion orchestration flow through MarkItDown class methods**

Key orchestration components:

- **`convert()`**: Entry point accepting paths, URIs, or streams.
- **`convert_stream()`**: Processes binary file-like objects.
- **`convert_local()`**: Core logic for converter selection and execution.
- **`StreamInfo`**: Metadata container used to route files to the correct converter.

**Sources:** [README.md:146-156](), [packages/markitdown/README.md:35-43]()

---

## Format Coverage and Dependencies

The converter ecosystem supports multiple format categories, many of which require optional dependencies:

| Category | File Types | Feature Group |
|----------|------------|---------------|
| **Office Documents** | `.docx`, `.pptx`, `.xlsx`, `.xls` | `[docx]`, `[pptx]`, `[xlsx]`, `[xls]` |
| **PDF Documents** | `.pdf` | `[pdf]` |
| **Cloud Services** | Azure Document Intelligence, Azure Content Understanding | `[az-doc-intel]`, `[az-content-understanding]` |
| **Media Files** | Images (`.jpg`, `.png`), Audio (`.wav`, `.mp3`), YouTube | `[audio-transcription]`, `[youtube-transcription]` |
| **Messaging** | `.msg` (Outlook) | `[outlook]` |

**Sources:** [README.md:12-25](), [README.md:100-112]()

---

## External Service Integration

MarkItDown integrates with optional external services for enhanced conversion capabilities:

```mermaid
graph TB
    subgraph MarkItDownConfig["MarkItDown Configuration"]
        MDInstance["MarkItDown instance"]
        LLMParams["llm_client<br/>llm_model"]
        AzureParams["docintel_endpoint<br/>cu_endpoint"]
    end
    
    subgraph ExternalServices["External Services"]
        LLMService["LLM API<br/>(OpenAI, etc.)"]
        AzureDocIntel["Azure Document<br/>Intelligence API"]
        AzureCU["Azure Content<br/>Understanding API"]
    end
    
    subgraph ConverterUsage["Converter Usage"]
        ImgConv["ImageConverter<br/>Captioning"]
        OCRConv["markitdown-ocr<br/>OCR via LLM Vision"]
        AzureConv["DocumentIntelligence<br/>Converter"]
        CUConv["ContentUnderstanding<br/>Converter"]
    end
    
    MDInstance --> LLMParams
    MDInstance --> AzureParams
    
    LLMParams -.->|"passed to"| ImgConv
    LLMParams -.->|"passed to"| OCRConv
    AzureParams -.->|"passed to"| AzureConv
    AzureParams -.->|"passed to"| CUConv
    
    ImgConv -.->|"API call"| LLMService
    OCRConv -.->|"API call"| LLMService
    AzureConv -.->|"API call"| AzureDocIntel
    CUConv -.->|"API call"| AzureCU
```

**Figure 3: External service integration architecture**

### Integration Modes

| Service | Configuration Parameters | Use Case |
|---------|-------------------------|----------|
| **LLM API** | `llm_client`, `llm_model` | Image captioning and OCR for images/PDFs [README.md:146-153](). |
| **Azure Content Understanding** | `cu_endpoint`, `cu_analyzer_id` | Multi-modal support (video, audio) and structured YAML front matter [README.md:162-175](). |
| **Azure Document Intelligence** | `docintel_endpoint` | High-quality document layout analysis. |

**Sources:** [README.md:130-175]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)
- [packages/markitdown/src/markitdown/converters/__init__.py](packages/markitdown/src/markitdown/converters/__init__.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of MarkItDown, including its core components, conversion pipeline, and extensibility mechanisms. The architecture is designed around a plugin-based converter registry that routes various document formats through specialized converters to produce Markdown output.

For information about installing and configuring MarkItDown, see [Installation and Setup](#1.2). For details on using the command-line interface, see [Command Line Interface](#1.3). For implementation details of specific converters, see sections under [Conversion System](#3).

## System Overview

MarkItDown implements a three-tier architecture: user interfaces (CLI, Python API, MCP server), a core orchestration layer, and an extensible converter ecosystem. The core orchestrator maintains a priority-based registry of document converters, routes conversion requests through automatic file type detection, and provides graceful fallback when converters fail.

### Three-Tier Architecture

```mermaid
graph TB
    subgraph Tier1["Tier 1: User Interfaces"]
        CLI["markitdown CLI<br/>packages/markitdown/src/markitdown/__main__.py"]
        PythonAPI["MarkItDown class<br/>packages/markitdown/src/markitdown/_markitdown.py:94-784"]
        MCPServer["MCP Server<br/>packages/markitdown-mcp/"]
    end
    
    subgraph Tier2["Tier 2: Core Orchestration"]
        Registry["Converter Registry<br/>self._converters: List[ConverterRegistration]<br/>_markitdown.py:131"]
        StreamInfo["StreamInfo Metadata<br/>_stream_info.py:6-33"]
        FileDetection["File Type Detection<br/>self._magika: magika.Magika<br/>_markitdown.py:121"]
    end
    
    subgraph Tier3["Tier 3: Converter Ecosystem"]
        BuiltInConverters["Built-in Converters<br/>enable_builtins()<br/>_markitdown.py:141-230"]
        PluginConverters["Plugin Converters<br/>enable_plugins()<br/>_markitdown.py:232-250"]
        ExternalServices["External Services<br/>Azure, LLM, ExifTool"]
    end
    
    CLI --> PythonAPI
    MCPServer --> PythonAPI
    
    PythonAPI --> Registry
    PythonAPI --> StreamInfo
    PythonAPI --> FileDetection
    
    Registry --> BuiltInConverters
    Registry --> PluginConverters
    
    BuiltInConverters --> ExternalServices
    PluginConverters --> ExternalServices
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:94-784](), [packages/markitdown/src/markitdown/_stream_info.py:6-33](), [packages/markitdown/src/markitdown/__main__.py](), [packages/markitdown-mcp/]()

### Core Component Interaction

```mermaid
graph TB
    subgraph Input["Input Processing"]
        ConvertMethod["convert()<br/>_markitdown.py:252-300"]
        ConvertLocal["convert_local()<br/>_markitdown.py:302-337"]
        ConvertStream["convert_stream()<br/>_markitdown.py:339-384"]
        ConvertURI["convert_uri()<br/>_markitdown.py:405-464"]
        ConvertResponse["convert_response()<br/>_markitdown.py:466-536"]
    end
    
    subgraph Detection["Metadata & Detection"]
        GetStreamInfoGuesses["_get_stream_info_guesses()<br/>_markitdown.py:673-772"]
        MagikaIdentify["self._magika.identify_stream()<br/>_markitdown.py:701"]
        CharsetDetect["charset_normalizer.from_bytes()<br/>_markitdown.py:709"]
        StreamInfoObj["StreamInfo dataclass<br/>_stream_info.py:6-33"]
    end
    
    subgraph Conversion["Conversion Engine"]
        ConvertCore["_convert()<br/>_markitdown.py:538-631"]
        SortConverters["sorted(self._converters, key=lambda x: x.priority)<br/>_markitdown.py:549"]
        AcceptsCheck["converter.accepts(file_stream, stream_info)<br/>_markitdown.py:594"]
        ConvertCall["converter.convert(file_stream, stream_info)<br/>_markitdown.py:606"]
    end
    
    subgraph Registry["Converter Registry"]
        ConvertersList["self._converters<br/>List[ConverterRegistration]<br/>_markitdown.py:131"]
        RegisterConverter["register_converter()<br/>_markitdown.py:641-671"]
        ConverterReg["ConverterRegistration<br/>dataclass<br/>_markitdown.py:86-91"]
    end
    
    ConvertMethod --> ConvertLocal
    ConvertMethod --> ConvertStream
    ConvertMethod --> ConvertURI
    ConvertMethod --> ConvertResponse
    
    ConvertLocal --> GetStreamInfoGuesses
    ConvertStream --> GetStreamInfoGuesses
    ConvertURI --> GetStreamInfoGuesses
    ConvertResponse --> GetStreamInfoGuesses
    
    GetStreamInfoGuesses --> MagikaIdentify
    GetStreamInfoGuesses --> CharsetDetect
    GetStreamInfoGuesses --> StreamInfoObj
    
    GetStreamInfoGuesses --> ConvertCore
    ConvertCore --> SortConverters
    SortConverters --> ConvertersList
    ConvertCore --> AcceptsCheck
    AcceptsCheck --> ConvertCall
    
    RegisterConverter --> ConverterReg
    ConverterReg --> ConvertersList
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:252-631](), [packages/markitdown/src/markitdown/_markitdown.py:673-772](), [packages/markitdown/src/markitdown/_stream_info.py:6-33]()

## Core Components

### MarkItDown Class

The `MarkItDown` class in [packages/markitdown/src/markitdown/_markitdown.py:94-784]() serves as the primary orchestrator and entry point for all conversions. It manages converter registration, plugin loading, and routes all conversion requests through the appropriate pipeline.

**Instance Variables:**

| Variable | Type | Location | Purpose |
|----------|------|----------|---------|
| `_converters` | `List[ConverterRegistration]` | line 131 | Priority-ordered list of registered converters |
| `_magika` | `magika.Magika` | line 121 | ML-based file type detection engine |
| `_requests_session` | `requests.Session` | lines 108-119 | HTTP client for URL fetching with markdown preference |
| `_builtins_enabled` | `bool` | line 105 | Whether built-in converters are registered |
| `_plugins_enabled` | `bool` | line 106 | Whether plugin converters are loaded |
| `_llm_client` | `Any` | line 124 | Optional LLM client for image captioning |
| `_llm_model` | `str \| None` | line 125 | LLM model name |
| `_llm_prompt` | `str \| None` | line 126 | Custom prompt for LLM image captioning |
| `_exiftool_path` | `str \| None` | line 127 | Path to ExifTool binary |
| `_style_map` | `str \| None` | line 128 | Custom style mapping for DOCX conversion |

**Public Methods:**

| Method | Lines | Purpose |
|--------|-------|---------|
| `__init__()` | 98-140 | Initialize instance, optionally enable builtins/plugins |
| `enable_builtins()` | 141-230 | Register all built-in converters |
| `enable_plugins()` | 232-250 | Discover and register plugin converters |
| `convert()` | 252-300 | Universal entry point that routes to specialized methods |
| `convert_local()` | 302-337 | Convert local file paths |
| `convert_stream()` | 339-384 | Convert binary streams |
| `convert_uri()` | 405-464 | Convert URIs (file://, data://, http://, https://) |
| `convert_response()` | 466-536 | Convert `requests.Response` objects |
| `register_converter()` | 641-671 | Register a converter with priority |

**Private Methods:**

| Method | Lines | Purpose |
|--------|-------|---------|
| `_convert()` | 538-631 | Core conversion loop with converter selection |
| `_get_stream_info_guesses()` | 673-772 | Generate StreamInfo guesses using magika |
| `_normalize_charset()` | 774-783 | Normalize charset strings to canonical form |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:94-784]()

### Converter Registry

The converter registry uses a priority-based system to determine the order in which converters are attempted. Converters are stored in a list and sorted by priority before each conversion attempt.

**Converter Registry Flow**

```mermaid
graph TB
    subgraph Constants["Priority Constants<br/>_markitdown.py:55-60"]
        PrioSpecific["PRIORITY_SPECIFIC_FILE_FORMAT<br/>= 0.0"]
        PrioGeneric["PRIORITY_GENERIC_FILE_FORMAT<br/>= 10.0"]
    end
    
    subgraph Registration["register_converter()<br/>_markitdown.py:641-671"]
        CallRegister["register_converter(converter, priority=X)"]
        CreateReg["ConverterRegistration(converter, priority)<br/>_markitdown.py:86-91"]
        InsertZero["self._converters.insert(0, registration)<br/>line 669"]
    end
    
    subgraph Conversion["_convert()<br/>_markitdown.py:538-631"]
        SortConverters["sorted_registrations = sorted(self._converters,<br/>key=lambda x: x.priority)<br/>line 549"]
        IterGuesses["for stream_info in stream_info_guesses<br/>line 554"]
        IterConverters["for converter_registration in sorted_registrations<br/>line 555"]
        GetConverter["converter = converter_registration.converter<br/>line 556"]
        CallAccepts["converter.accepts(file_stream, stream_info, **kwargs)<br/>line 594"]
        AcceptsTrue{"accepts == True?<br/>line 604"}
        CallConvert["converter.convert(file_stream, stream_info, **kwargs)<br/>line 606"]
    end
    
    CallRegister --> CreateReg
    CreateReg --> InsertZero
    
    InsertZero --> SortConverters
    SortConverters --> IterGuesses
    IterGuesses --> IterConverters
    IterConverters --> GetConverter
    GetConverter --> CallAccepts
    CallAccepts --> AcceptsTrue
    AcceptsTrue -->|Yes| CallConvert
    AcceptsTrue -->|No| IterConverters
```

**Priority System:**
- Lower priority values are tried first (0.0 is highest priority)
- Specific format converters use `PRIORITY_SPECIFIC_FILE_FORMAT = 0.0` (line 55)
- Generic/catch-all converters use `PRIORITY_GENERIC_FILE_FORMAT = 10.0` (line 58)
- New converters are inserted at position 0 (line 669), making them higher priority than earlier registrations with the same priority value
- Stable sort preserves registration order for converters with equal priority (line 549)

**ConverterRegistration Dataclass:**

```python
# _markitdown.py:86-91
@dataclass(kw_only=True, frozen=True)
class ConverterRegistration:
    """A registration of a converter with its priority and other metadata."""
    converter: DocumentConverter
    priority: float
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:55-60](), [packages/markitdown/src/markitdown/_markitdown.py:86-91](), [packages/markitdown/src/markitdown/_markitdown.py:641-671](), [packages/markitdown/src/markitdown/_markitdown.py:538-631]()

### StreamInfo

`StreamInfo` is a frozen dataclass defined in `_stream_info.py` that encapsulates metadata about the input stream being converted. It allows converters to make informed decisions about whether they can handle a particular file.

**Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `mimetype` | `Optional[str]` | MIME type (e.g., "application/pdf") |
| `charset` | `Optional[str]` | Character encoding (e.g., "utf-8") |
| `extension` | `Optional[str]` | File extension including dot (e.g., ".pdf") |
| `filename` | `Optional[str]` | Original filename |
| `local_path` | `Optional[str]` | Local filesystem path if available |
| `url` | `Optional[str]` | Source URL if fetched from web |

**Key Method:**
- `copy_and_update(*args, **kwargs)` [packages/markitdown/src/markitdown/_stream_info.py:20-32]() - Creates a new `StreamInfo` instance with updated fields while preserving immutability.

The dataclass is frozen (immutable), requiring the use of `copy_and_update()` to create modified versions. This method is used extensively throughout the conversion pipeline to progressively enrich metadata as more information becomes available.

**Sources:** [packages/markitdown/src/markitdown/_stream_info.py:6-33]()

## Conversion Pipeline

The conversion pipeline processes input through multiple stages: source routing, metadata extraction, converter selection, and execution.

### Pipeline Flow

```mermaid
graph TB
    Input["Input Source<br/>str, Path, BinaryIO, Response"]
    
    subgraph Router["Source Router<br/>convert() _markitdown.py:252-300"]
        RouteStr{"isinstance(source, str)?"}
        RouteURI{"Starts with http/https/file/data?"}
        RoutePath{"isinstance(source, Path)?"}
        RouteResponse{"isinstance(source, Response)?"}
        RouteStream{"hasattr(source, 'read')?"}
    end
    
    subgraph Processors["Input Processors<br/>_markitdown.py:302-536"]
        ConvertLocal["convert_local()<br/>lines 302-337<br/>Open file, get StreamInfo"]
        ConvertURI["convert_uri()<br/>lines 405-464<br/>Parse URI, fetch content"]
        ConvertResponse["convert_response()<br/>lines 466-536<br/>Extract headers, buffer content"]
        ConvertStream["convert_stream()<br/>lines 339-384<br/>Make seekable if needed"]
    end
    
    subgraph Metadata["Metadata Extraction<br/>_get_stream_info_guesses()<br/>_markitdown.py:673-772"]
        BaseGuess["Build base_guess from source info"]
        EnhanceGuess["Enhance with mimetype/extension mapping<br/>mimetypes.guess_type() line 686<br/>mimetypes.guess_all_extensions() line 694"]
        CallMagika["self._magika.identify_stream()<br/>line 701"]
        CharsetGuess["charset_normalizer.from_bytes()<br/>line 709"]
        BuildGuesses["Build list of StreamInfo guesses"]
    end
    
    subgraph Selection["Converter Selection<br/>_convert() _markitdown.py:538-631"]
        SortConverters["sorted_registrations = sorted(self._converters,<br/>key=lambda x: x.priority) line 549"]
        IterGuesses["for stream_info in stream_info_guesses<br/>line 554"]
        IterConverters["for converter_registration in sorted_registrations<br/>line 555"]
        CallAccepts["converter.accepts(file_stream, stream_info)<br/>line 594"]
        MatchFound{"accepts == True?<br/>line 604"}
    end
    
    subgraph Execution["Execution & Result"]
        CallConvert["converter.convert(file_stream, stream_info)<br/>line 606"]
        Normalize["Normalize output:<br/>res.text_content = '\\n'.join([line.rstrip()...])<br/>lines 618-621"]
        ReturnResult["return DocumentConverterResult<br/>line 622"]
        NextConverter["Try next converter"]
        AllFailed{"All converters tried?"}
        RaiseException["Raise UnsupportedFormatException<br/>or FileConversionException<br/>lines 625-631"]
    end
    
    Input --> RouteStr
    RouteStr -->|Yes| RouteURI
    RouteURI -->|Yes| ConvertURI
    RouteURI -->|No| ConvertLocal
    RouteStr -->|No| RoutePath
    RoutePath -->|Yes| ConvertLocal
    RoutePath -->|No| RouteResponse
    RouteResponse -->|Yes| ConvertResponse
    RouteResponse -->|No| RouteStream
    RouteStream -->|Yes| ConvertStream
    
    ConvertLocal --> BaseGuess
    ConvertURI --> BaseGuess
    ConvertResponse --> BaseGuess
    ConvertStream --> BaseGuess
    
    BaseGuess --> EnhanceGuess
    EnhanceGuess --> CallMagika
    CallMagika --> CharsetGuess
    CharsetGuess --> BuildGuesses
    
    BuildGuesses --> SortConverters
    SortConverters --> IterGuesses
    IterGuesses --> IterConverters
    IterConverters --> CallAccepts
    CallAccepts --> MatchFound
    MatchFound -->|Yes| CallConvert
    MatchFound -->|No| NextConverter
    NextConverter --> AllFailed
    AllFailed -->|No| IterConverters
    AllFailed -->|Yes| RaiseException
    
    CallConvert --> Normalize
    Normalize --> ReturnResult
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:252-300](), [packages/markitdown/src/markitdown/_markitdown.py:302-536](), [packages/markitdown/src/markitdown/_markitdown.py:538-631](), [packages/markitdown/src/markitdown/_markitdown.py:673-772]()

### File Type Detection Strategy

MarkItDown uses a multi-source approach in `_get_stream_info_guesses()` [packages/markitdown/src/markitdown/_markitdown.py:673-772]() to determine file types, creating multiple `StreamInfo` guesses that are tried in sequence:

**Detection Flow:**

```mermaid
graph TB
    BaseGuess["base_guess: StreamInfo<br/>from filename, URL, headers"]
    
    EnhanceExt["If mimetype missing and extension present:<br/>mimetypes.guess_type()<br/>_markitdown.py:686-691"]
    EnhanceMime["If extension missing and mimetype present:<br/>mimetypes.guess_all_extensions()<br/>_markitdown.py:694-697"]
    EnhancedGuess["enhanced_guess: StreamInfo<br/>enhanced_guess.copy_and_update()"]
    
    CallMagika["self._magika.identify_stream(file_stream)<br/>_markitdown.py:701"]
    MagikaResult["result.prediction.output<br/>label, mime_type, extensions, is_text"]
    
    IsText{"result.prediction.output.is_text?<br/>line 705"}
    CharsetGuess["charset_normalizer.from_bytes(stream_page).best()<br/>line 709"]
    NormalizeCharset["self._normalize_charset(charset_result.encoding)<br/>line 712"]
    
    CheckCompat{"Compatible with base_guess?<br/>lines 720-738"}
    CompatGuess["Add single merged guess<br/>lines 742-752"]
    BothGuesses["Add enhanced_guess +<br/>magika guess separately<br/>lines 755-765"]
    FailedGuess["Add enhanced_guess only<br/>line 768"]
    
    BaseGuess --> EnhanceExt
    BaseGuess --> EnhanceMime
    EnhanceExt --> EnhancedGuess
    EnhanceMime --> EnhancedGuess
    
    EnhancedGuess --> CallMagika
    CallMagika --> MagikaResult
    MagikaResult --> IsText
    IsText -->|Yes| CharsetGuess
    CharsetGuess --> NormalizeCharset
    IsText -->|No| CheckCompat
    NormalizeCharset --> CheckCompat
    
    CheckCompat -->|Compatible| CompatGuess
    CheckCompat -->|Incompatible| BothGuesses
    MagikaResult -->|Status not ok or unknown| FailedGuess
```

**Compatibility Checks** [packages/markitdown/src/markitdown/_markitdown.py:720-738]():
- Mimetype must match if both are present (lines 722-725)
- Extension must match if both are present (lines 727-732)
- Charset must match if both are present, normalized via `_normalize_charset()` (lines 734-738)

**Final Guess List:**
The method returns a `List[StreamInfo]` with 0-2 guesses. The `_convert()` method [packages/markitdown/src/markitdown/_markitdown.py:554]() also appends an empty `StreamInfo()` as a final fallback to allow any converter to attempt conversion.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:673-772](), [packages/markitdown/src/markitdown/_markitdown.py:554]()

## DocumentConverter Interface

All converters implement the `DocumentConverter` abstract base class defined in `_base_converter.py`, which defines two critical methods:

**DocumentConverter Base Class (lines 42-105):**

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info, **kwargs) bool
        +convert(file_stream, stream_info, **kwargs) DocumentConverterResult
    }
    
    class DocumentConverterResult {
        +markdown: str
        +title: Optional~str~
        +text_content: str
        +__str__() str
    }
    
    class PlainTextConverter {
        converters/_plain_text_converter.py
    }
    
    class HtmlConverter {
        converters/_html_converter.py
    }
    
    class DocxConverter {
        converters/_docx_converter.py
    }
    
    class PdfConverter {
        converters/_pdf_converter.py
    }
    
    class ImageConverter {
        converters/_image_converter.py
    }
    
    DocumentConverter <|-- PlainTextConverter
    DocumentConverter <|-- HtmlConverter
    DocumentConverter <|-- DocxConverter
    DocumentConverter <|-- PdfConverter
    DocumentConverter <|-- ImageConverter
    DocumentConverter ..> DocumentConverterResult : returns
```

**Method Signatures:**

```python
# _base_converter.py:45-82
def accepts(
    self,
    file_stream: BinaryIO,
    stream_info: StreamInfo,
    **kwargs: Any,
) -> bool:
    """Return quick determination if converter can handle document"""
    raise NotImplementedError()

# _base_converter.py:84-105  
def convert(
    self,
    file_stream: BinaryIO,
    stream_info: StreamInfo,
    **kwargs: Any,
) -> DocumentConverterResult:
    """Convert document to Markdown"""
    raise NotImplementedError()
```

**Contract Requirements:**
- `accepts()` must not modify stream position (verified by assertion at [packages/markitdown/src/markitdown/_markitdown.py:592]())
- `convert()` can read from stream but caller resets position ([packages/markitdown/src/markitdown/_markitdown.py:606-607]())
- Both methods receive seekable streams (made seekable at [packages/markitdown/src/markitdown/_markitdown.py:363-371]())
- Stream position is verified between converter iterations ([packages/markitdown/src/markitdown/_markitdown.py:551-553]())

**DocumentConverterResult Properties (lines 5-40):**
- `markdown` - The converted Markdown text
- `title` - Optional document title
- `text_content` - Deprecated alias for `markdown`
- `__str__()` - Returns the markdown content

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:1-106](), [packages/markitdown/src/markitdown/_markitdown.py:551-553](), [packages/markitdown/src/markitdown/_markitdown.py:586-608]()

## Built-in Converter Registration

The `enable_builtins()` method [packages/markitdown/src/markitdown/_markitdown.py:141-230]() registers all built-in converters in a specific order. Registration happens in reverse priority order (most generic first, most specific last) because new registrations are inserted at position 0.

**Registration Order:**

| Line | Converter Class | Module | Priority | Formats |
|------|----------------|---------|----------|---------|
| 182-184 | `PlainTextConverter` | `_plain_text_converter.py` | 10.0 | text/*, application/json, application/xml |
| 185-187 | `ZipConverter` | `_zip_converter.py` | 10.0 | .zip archives |
| 188-190 | `HtmlConverter` | `_html_converter.py` | 10.0 | text/html |
| 191 | `RssConverter` | `_rss_converter.py` | 0.0 | RSS/Atom feeds |
| 192 | `WikipediaConverter` | `_wikipedia_converter.py` | 0.0 | Wikipedia URLs |
| 193 | `YouTubeConverter` | `_youtube_converter.py` | 0.0 | YouTube URLs |
| 194 | `BingSerpConverter` | `_bing_serp_converter.py` | 0.0 | Bing search results |
| 195 | `DocxConverter` | `_docx_converter.py` | 0.0 | .docx files |
| 196 | `XlsxConverter` | `_xlsx_converter.py` | 0.0 | .xlsx files |
| 197 | `XlsConverter` | `_xls_converter.py` | 0.0 | .xls files |
| 198 | `PptxConverter` | `_pptx_converter.py` | 0.0 | .pptx files |
| 199 | `AudioConverter` | `_audio_converter.py` | 0.0 | .wav, .mp3, .m4a |
| 200 | `ImageConverter` | `_image_converter.py` | 0.0 | Images with EXIF/OCR |
| 201 | `IpynbConverter` | `_ipynb_converter.py` | 0.0 | Jupyter notebooks |
| 202 | `PdfConverter` | `_pdf_converter.py` | 0.0 | PDF files |
| 203 | `OutlookMsgConverter` | `_outlook_msg_converter.py` | 0.0 | Outlook .msg files |
| 204 | `EpubConverter` | `_epub_converter.py` | 0.0 | EPUB ebooks |
| 205 | `CsvConverter` | `_csv_converter.py` | 0.0 | CSV files |

**Special Case - Azure Document Intelligence and Content Understanding** [packages/markitdown/src/markitdown/_markitdown.py:207-229]():

If `docintel_endpoint` or `cu_endpoint` kwarg is provided during `__init__()`, the corresponding converters are registered after all other converters (highest effective priority due to insertion at position 0).

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:141-230](), [packages/markitdown/src/markitdown/converters/__init__.py:1-54]()

## Plugin System

MarkItDown supports third-party plugins through Python's entry point mechanism. Plugins are discovered at runtime and can register custom converters with arbitrary priorities.

### Plugin Loading Architecture

```mermaid
graph TB
    subgraph Cache["Plugin Module Cache<br/>_markitdown.py:63-83"]
        GlobalCache["_plugins: Union[None, List[Any]]<br/>Global variable, line 63"]
        LoadPlugins["_load_plugins()<br/>lines 66-83"]
        CheckCache{"_plugins is not None?<br/>line 71"}
        InitCache["_plugins = []<br/>line 75"]
    end
    
    subgraph Discovery["Entry Point Discovery"]
        GetEntryPoints["entry_points(group='markitdown.plugin')<br/>line 76"]
        ForEachEP["for entry_point in entry_points<br/>line 76"]
        TryLoad["entry_point.load()<br/>line 78"]
        CatchError["except Exception: warn()<br/>lines 79-81"]
        AppendPlugin["_plugins.append(plugin)<br/>line 78"]
    end
    
    subgraph Registration["enable_plugins()<br/>_markitdown.py:232-250"]
        EnablePlugins["enable_plugins(**kwargs)"]
        CheckEnabled{"self._plugins_enabled?<br/>line 238"}
        CallLoadPlugins["plugins = _load_plugins()<br/>line 240"]
        ForEachPlugin["for plugin in plugins<br/>line 242"]
        CallRegister["plugin.register_converters(self, **kwargs)<br/>line 244"]
        SetFlag["self._plugins_enabled = True<br/>line 248"]
    end
    
    subgraph Interface["Plugin Module Interface<br/>markitdown-sample-plugin/_plugin.py"]
        PluginRegister["def register_converters(markitdown, **kwargs)<br/>line 34"]
        CreateConverter["converter = RtfConverter(**kwargs)<br/>line 43"]
        RegisterConv["markitdown.register_converter(converter, priority=0.0)<br/>line 45"]
    end
    
    EnablePlugins --> CheckEnabled
    CheckEnabled -->|False| CallLoadPlugins
    CheckEnabled -->|True| WarnAlready["warn() and return<br/>line 250"]
    
    CallLoadPlugins --> LoadPlugins
    LoadPlugins --> CheckCache
    CheckCache -->|Yes| ReturnCached["return _plugins<br/>line 71"]
    CheckCache -->|No| InitCache
    InitCache --> GetEntryPoints
    GetEntryPoints --> ForEachEP
    ForEachEP --> TryLoad
    TryLoad --> CatchError
    CatchError --> AppendPlugin
    
    CallLoadPlugins --> ForEachPlugin
    ForEachPlugin --> CallRegister
    CallRegister --> PluginRegister
    PluginRegister --> CreateConverter
    CreateConverter --> RegisterConv
    ForEachPlugin --> SetFlag
```

**Plugin Entry Point Configuration:**

Plugins declare themselves in `pyproject.toml`:
```toml
[project.entry-points."markitdown.plugin"]
my_plugin = "my_package.plugin_module"
```

**Plugin Module Interface:**

Each plugin module must expose a `register_converters()` function:
```python
def register_converters(markitdown: MarkItDown, **kwargs):
    """Called once during enable_plugins()"""
    converter = MyCustomConverter(**kwargs)
    markitdown.register_converter(converter, priority=0.0)
```

**Plugin Lifecycle:**
1. Plugins are **disabled by default** - `enable_plugins=False` in `__init__()` [packages/markitdown/src/markitdown/_markitdown.py:102]()
2. Loaded lazily when `enable_plugins()` is called [packages/markitdown/src/markitdown/_markitdown.py:232-250]()
3. Cached globally in `_plugins` variable to avoid repeated imports (line 63)
4. Failed plugin loads emit `warn()` but don't crash (lines 79-81, 245-247)
5. Re-enabling plugins emits warning (line 250)

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:63-83](), [packages/markitdown/src/markitdown/_markitdown.py:232-250](), [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:1-59]()

## External Integrations

MarkItDown integrates with several external services and tools to enhance conversion capabilities.

### Integration Architecture

```mermaid
graph TB
    subgraph "Optional Integrations"
        ExifTool["ExifTool Binary<br/>Metadata extraction"]
        FFmpeg["FFmpeg Binary<br/>Docker only"]
        AzureDocIntel["Azure Document Intelligence API"]
        AzureCU["Azure Content Understanding API"]
        LLMServices["LLM Services<br/>OpenAI API compatible"]
    end
    
    subgraph "Configuration Sources"
        EnvVars["Environment Variables"]
        InitKwargs["MarkItDown.__init__() kwargs"]
        ConverterKwargs["Converter-specific kwargs"]
    end
    
    subgraph "Usage Points"
        ImageConverter["ImageConverter<br/>EXIF metadata"]
        AudioConverter["AudioConverter<br/>EXIF metadata"]
        DocIntelConv["DocumentIntelligenceConverter"]
        CUConv["ContentUnderstandingConverter"]
        ImageCaptioning["Image captioning<br/>(ImageConverter, PptxConverter)"]
        AudioTranscription["Audio transcription<br/>(AudioConverter, YouTubeConverter)"]
    end
    
    EnvVars -->|EXIFTOOL_PATH| ExifTool
    EnvVars -->|AZURE_API_KEY| AzureDocIntel
    InitKwargs -->|exiftool_path| ExifTool
    InitKwargs -->|docintel_endpoint| AzureDocIntel
    InitKwargs -->|cu_endpoint| AzureCU
    InitKwargs -->|llm_client, llm_model| LLMServices
    
    ExifTool --> ImageConverter
    ExifTool --> AudioConverter
    AzureDocIntel --> DocIntelConv
    AzureCU --> CUConv
    LLMServices --> ImageCaptioning
    LLMServices --> AudioTranscription
    FFmpeg --> AudioConverter
```

### ExifTool Integration

ExifTool is used to extract metadata from images and audio files. The path resolution in `enable_builtins()` follows this priority:

**Path Resolution** [packages/markitdown/src/markitdown/_markitdown.py:155-178]():

1. `exiftool_path` kwarg in `__init__()` (line 152)
2. `EXIFTOOL_PATH` environment variable (line 156)
3. Well-known system paths via `shutil.which("exiftool")` (line 160)

**Checked System Paths (lines 163-177):**
- Unix: `/usr/bin`, `/usr/local/bin`, `/opt`, `/opt/bin`, `/opt/local/bin`, `/opt/homebrew/bin`
- Windows: `C:\Windows\System32`, `C:\Program Files`, `C:\Program Files (x86)`

Used by:
- `ImageConverter` - Extract EXIF data from images
- `AudioConverter` - Extract metadata from audio files

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:155-178]()

### Azure Document Intelligence and Content Understanding

When endpoints are provided, MarkItDown registers these high-priority converters for advanced document analysis.

**Configuration** [packages/markitdown/src/markitdown/_markitdown.py:207-229]():
- `docintel_endpoint` - Azure Document Intelligence endpoint
- `cu_endpoint` - Azure Content Understanding endpoint
- `cu_analyzer_id` - Specific analyzer ID for Content Understanding

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:207-229]()

### LLM Integration

LLM services enhance conversion through image captioning.

**Supported Features:**
- **Image Captioning**: Generate natural language descriptions of images

**Configuration (stored in MarkItDown instance** [packages/markitdown/src/markitdown/_markitdown.py:124-126](), [packages/markitdown/src/markitdown/_markitdown.py:149-151]**):**
- `llm_client` - OpenAI-compatible client instance
- `llm_model` - Model name (e.g., "gpt-4o")
- `llm_prompt` - Optional custom prompt

**Used By:**
- `ImageConverter` - Caption standalone images
- `PptxConverter` - Caption images embedded in PowerPoint slides

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:124-126](), [packages/markitdown/src/markitdown/_markitdown.py:149-151]()

## Error Handling and Recovery

The conversion pipeline implements multiple layers of error handling:

### Converter Failure Tracking

```mermaid
graph TB
    subgraph Loop["Conversion Loop<br/>_convert() _markitdown.py:538-631"]
        TryConverter["try: converter.convert(file_stream, stream_info)<br/>line 606"]
        Success{"Conversion succeeded?"}
        RecordFailure["Record FailedConversionAttempt<br/>lines 608-612"]
        NextConv["Try next converter"]
    end
    
    subgraph Recording["Failure Recording"]
        FailedAttempt["FailedConversionAttempt<br/>converter + exc_info<br/>_exceptions.py:30-39"]
        FailedList["failed_attempts: List[FailedConversionAttempt]<br/>line 544"]
    end
    
    subgraph Handling["Final Error Handling<br/>lines 625-631"]
        AllConvertersTried{"Any converter succeeded?"}
        HaveFailures{"len(failed_attempts) > 0?<br/>line 625"}
        FileConvException["raise FileConversionException(attempts=failed_attempts)<br/>line 626"]
        UnsupportedException["raise UnsupportedFormatException<br/>lines 629-631"]
    end
    
    TryConverter --> Success
    Success -->|No| RecordFailure
    Success -->|Yes| ReturnResult["return DocumentConverterResult<br/>line 622"]
    RecordFailure --> FailedAttempt
    FailedAttempt --> FailedList
    FailedList --> NextConv
    NextConv --> AllConvertersTried
    
    AllConvertersTried -->|No| HaveFailures
    HaveFailures -->|Yes| FileConvException
    HaveFailures -->|No| UnsupportedException
```

**Exception Types:**
- `FileConversionException` - At least one converter attempted but all failed with exceptions
- `UnsupportedFormatException` - No converter attempted conversion (file type not supported)
- `MissingDependencyException` - Converter requires optional dependencies not installed

**Stream Position Guarantees:**
The pipeline enforces strict stream position invariants through assertions:
- `accepts()` must not change stream position [packages/markitdown/src/markitdown/_markitdown.py:599-601]()
- Stream position is restored after each `convert()` attempt [packages/markitdown/src/markitdown/_markitdown.py:614]()
- Position is verified between converter iterations [packages/markitdown/src/markitdown/_markitdown.py:558-560]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:538-631](), [packages/markitdown/src/markitdown/_exceptions.py]()

## Configuration Propagation

Configuration parameters flow from the `MarkItDown` instance to individual converters through a kwargs mechanism:

**Parameter Flow** [packages/markitdown/src/markitdown/_markitdown.py:558-574]():

1. Global parameters stored in `MarkItDown` instance:
   - `_llm_client`, `_llm_model`, `_llm_prompt`
   - `_exiftool_path`
   - `_style_map`

2. Parameters merged into converter kwargs before `accepts()` and `convert()` calls

3. Special parameter `_parent_converters` added for nested processing (e.g., `ZipConverter`)

4. Legacy parameters (`file_extension`, `url`) derived from `StreamInfo` for backwards compatibility

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:555-582]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [packages/markitdown/pyproject.toml](packages/markitdown/pyproject.toml)
- [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py](packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py)
- [packages/markitdown/tests/test_files/MEDRPT-2024-PAT-3847_medical_report_scan.pdf](packages/markitdown/tests/test_files/MEDRPT-2024-PAT-3847_medical_report_scan.pdf)
- [packages/markitdown/tests/test_files/RECEIPT-2024-TXN-98765_retail_purchase.pdf](packages/markitdown/tests/test_files/RECEIPT-2024-TXN-98765_retail_purchase.pdf)
- [packages/markitdown/tests/test_files/REPAIR-2022-INV-001_multipage.pdf](packages/markitdown/tests/test_files/REPAIR-2022-INV-001_multipage.pdf)
- [packages/markitdown/tests/test_files/SPARSE-2024-INV-1234_borderless_table.pdf](packages/markitdown/tests/test_files/SPARSE-2024-INV-1234_borderless_table.pdf)

</details>



This document covers the installation procedures, dependency management, and environment configuration for MarkItDown. It explains how to install the core package, manage optional dependencies through feature groups, and configure external service integrations and devcontainers.

## Prerequisites

MarkItDown requires **Python 3.10 or higher**. The use of a virtual environment is strongly recommended to avoid dependency conflicts.

### Supported Python Versions

| Python Version | Support Status |
|----------------|----------------|
| 3.10           | ✓ Supported    |
| 3.11           | ✓ Supported    |
| 3.12           | ✓ Supported    |
| 3.13           | ✓ Supported    |
| < 3.10         | ✗ Not Supported |

**Sources:** [packages/markitdown/pyproject.toml:10-22]()

### Virtual Environment Setup

Standard methods for creating isolated Python environments:

**Standard venv:**
```bash
python -m venv .venv
source .venv/bin/activate
```

**Using uv:**
```bash
uv venv --python=3.13 .venv
source .venv/bin/activate
# Use 'uv pip install' to install packages
```

**Using Anaconda:**
```bash
conda create -n markitdown python=3.13
conda activate markitdown
```

## Installation Methods

### Basic Installation with All Dependencies

The simplest installation includes all optional dependencies via the `[all]` feature group:

```bash
pip install 'markitdown[all]'
```

**Sources:** [packages/markitdown/pyproject.toml:35-52]()

### Installing from Source

For development or to use the monorepo structure:

```bash
git clone https://github.com/microsoft/markitdown.git
cd markitdown
pip install -e 'packages/markitdown[all]'
```

## Dependency Management and Feature Groups

### Feature Group Architecture

MarkItDown uses a **feature group** (extras) system in `pyproject.toml` to organize optional dependencies. This allows users to install only the dependencies needed for specific file formats or services.

**Core Dependencies (Always Installed):**
* `beautifulsoup4`, `requests`, `markdownify`, `magika~=0.6.1`, `charset-normalizer`, `defusedxml`.

**Sources:** [packages/markitdown/pyproject.toml:26-33]()

### Dependency Mapping to Code Entities

The following diagram bridges the relationship between installation feature groups, their underlying Python libraries, and the internal `DocumentConverter` classes that utilize them.

**Code Entity Association Map**
```mermaid
graph TD
    subgraph "Installation Feature Groups (pyproject.toml)"
        all["[all]"]
        pdf_f["[pdf]"]
        docx_f["[docx]"]
        pptx_f["[pptx]"]
        xlsx_f["[xlsx]"]
        out_f["[outlook]"]
        audio_f["[audio-transcription]"]
        cu_f["[az-content-understanding]"]
    end

    subgraph "External Libraries"
        pdfminer["pdfminer.six"]
        pdfplumber["pdfplumber"]
        mammoth["mammoth"]
        pptx_lib["python-pptx"]
        pandas["pandas"]
        olefile["olefile"]
        pydub["pydub"]
        azcu["azure-ai-contentunderstanding"]
    end

    subgraph "Code Entities (src/markitdown/converters/)"
        PdfConverter["PdfConverter"]
        DocxConverter["DocxConverter"]
        PptxConverter["PptxConverter"]
        XlsxConverter["XlsxConverter"]
        OutlookMsgConverter["OutlookMsgConverter"]
        AudioConverter["AudioConverter"]
        CUConverter["ContentUnderstandingConverter"]
    end

    pdf_f --> pdfminer & pdfplumber
    docx_f --> mammoth
    pptx_f --> pptx_lib
    xlsx_f --> pandas
    out_f --> olefile
    audio_f --> pydub
    cu_f --> azcu

    pdfminer & pdfplumber -.->|"Required by"| PdfConverter
    mammoth -.->|"Required by"| DocxConverter
    pptx_lib -.->|"Required by"| PptxConverter
    pandas -.->|"Required by"| XlsxConverter
    olefile -.->|"Required by"| OutlookMsgConverter
    pydub -.->|"Required by"| AudioConverter
    azcu -.->|"Required by"| CUConverter
```

**Sources:** [packages/markitdown/pyproject.toml:35-64](), [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:10-13]()

### Missing Dependency Handling

When a converter is invoked but its required dependencies are missing, the system raises a `MissingDependencyException`.

**Data Flow: Dependency Validation**
```mermaid
sequenceDiagram
    participant U as User/CLI
    participant M as MarkItDown Class
    participant C as OutlookMsgConverter
    
    U->>M: convert("file.msg")
    M->>C: convert(file_stream, stream_info)
    Note over C: Check _dependency_exc_info
    alt olefile not installed
        C-->>M: raise MissingDependencyException
        M-->>U: Error: pip install 'markitdown[outlook]'
    else olefile installed
        C->>C: Parse OLE structure via olefile.OleFileIO
        C-->>M: DocumentConverterResult
    end
```

**Sources:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:73-92](), [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:10-15]()

## Environment Configuration

### External Binaries

For media processing and metadata extraction, MarkItDown relies on external system tools. In the `Dockerfile`, these are configured via environment variables:

* `EXIFTOOL_PATH`: Path to the ExifTool binary. Defaults to `/usr/bin/exiftool`. [Dockerfile:4]()
* `FFMPEG_PATH`: Path to the FFmpeg binary. Defaults to `/usr/bin/ffmpeg`. [Dockerfile:5]()

The `Dockerfile` ensures these are installed via `apt-get` for containerized environments. [Dockerfile:8-10]()

### Azure Service Authentication

For Azure integrations, MarkItDown supports authentication via environment variables:

* **Azure Document Intelligence**: Uses `AZURE_API_KEY` or `DefaultAzureCredential`.
* **Azure Content Understanding**: Uses `azure-identity` for managed identity or credential-based access.

**Sources:** [packages/markitdown/pyproject.toml:61-63]()

## Development Setup

### Devcontainer and Docker

The repository includes a `.devcontainer` setup for VS Code, which leverages the root `Dockerfile`.

* **Base Image:** `python:3.13-slim-bullseye`. [Dockerfile:1]()
* **System Deps:** Installs `ffmpeg` and `exiftool`. [Dockerfile:8-10]()
* **Context:** The devcontainer context is set to the root directory (`..`) to allow access to the entire monorepo, including `packages/`. [devcontainer.json:7]()
* **Hatch Integration:** The devcontainer includes the `hatch` feature for automated environment management. [devcontainer.json:18]()

**Sources:** [Dockerfile:1-25](), [.devcontainer/devcontainer.json:1-32]()

### Hatch Environments

MarkItDown uses `hatch` to manage development workflows:

* **Default Environment**: Includes the `[all]` feature group. [packages/markitdown/pyproject.toml:76-77]()
* **Test Environment**: Adds `openai` for testing LLM-dependent features. [packages/markitdown/pyproject.toml:79-83]()
* **Type Checking**: Uses `mypy` with a dedicated script `hatch run types:check`. [packages/markitdown/pyproject.toml:85-93]()

**Sources:** [packages/markitdown/pyproject.toml:76-93]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/markitdown/README.md](packages/markitdown/README.md)
- [packages/markitdown/src/markitdown/__main__.py](packages/markitdown/src/markitdown/__main__.py)

</details>



The CLI provides terminal-based access to MarkItDown's document conversion capabilities. Implemented in [packages/markitdown/src/markitdown/__main__.py](), the CLI can be invoked via `markitdown` (after installation) or `python -m markitdown`. It supports file input, stdin processing, stdout/file output, and integration with Azure Document Intelligence, Azure Content Understanding, and third-party plugins.

The CLI delegates conversion to the core `MarkItDown` class (see page 2.1) and supports plugin registration (see page 4.1).

## Architecture and Entry Point

The CLI entry point is the `main()` function in [packages/markitdown/src/markitdown/__main__.py:14](), which orchestrates argument parsing, validation, conversion, and output handling.

**CLI Execution Flow with Code Entities**

```mermaid
graph TB
    subgraph "Entry Point"
        main["main()"]
        parser["argparse.ArgumentParser"]
        args["args = parser.parse_args()"]
    end
    
    subgraph "Validation"
        ext_hint["extension_hint processing"]
        mime_hint["mime_type_hint processing"]
        charset_hint["charset_hint processing"]
        stream_info_create["StreamInfo() creation"]
        cloud_check["Cloud Integration validation"]
    end
    
    subgraph "MarkItDown Initialization"
        md_basic["MarkItDown(enable_plugins)"]
        md_docintel["MarkItDown(docintel_endpoint)"]
        md_cu["MarkItDown(cu_endpoint, cu_analyzer_id)"]
    end
    
    subgraph "Conversion"
        convert_file["markitdown.convert(filename)"]
        convert_stream["markitdown.convert_stream(sys.stdin.buffer)"]
        result["DocumentConverterResult"]
    end
    
    subgraph "Output"
        handle_output["_handle_output(args, result)"]
        file_write["open(output, 'w').write()"]
        stdout_print["print(result.markdown)"]
    end
    
    subgraph "Error Handling"
        exit_error["_exit_with_error(message)"]
    end
    
    main --> parser
    parser --> args
    args --> ext_hint
    args --> mime_hint
    args --> charset_hint
    ext_hint --> stream_info_create
    mime_hint --> stream_info_create
    charset_hint --> stream_info_create
    args --> cloud_check
    
    cloud_check -->|"args.use_docintel=True"| md_docintel
    cloud_check -->|"args.use_cu=True"| md_cu
    cloud_check -->|"Default"| md_basic
    
    md_basic -->|"args.filename provided"| convert_file
    md_basic -->|"no filename"| convert_stream
    md_docintel --> convert_file
    md_cu --> convert_file
    
    convert_file --> result
    convert_stream --> result
    result --> handle_output
    
    handle_output -->|"args.output"| file_write
    handle_output -->|"no output arg"| stdout_print
    
    mime_hint -.->|"invalid"| exit_error
    charset_hint -.->|"invalid"| exit_error
    cloud_check -.->|"missing endpoint/filename"| exit_error
```

**Sources:** [packages/markitdown/src/markitdown/__main__.py:14-239](), [packages/markitdown/src/markitdown/__main__.py:241-263]()

## Command Syntax and Usage Patterns

The CLI accepts an optional filename argument. When omitted, it reads from `sys.stdin.buffer` [packages/markitdown/src/markitdown/__main__.py:231]().

```bash
markitdown [FILENAME] [OPTIONS]
```

**Usage Patterns**

| Pattern | Description | Implementation |
|---------|-------------|----------------|
| File Input | `markitdown document.pdf` | Calls `markitdown.convert(args.filename)` [packages/markitdown/src/markitdown/__main__.py:237]() |
| Stdin Input | `cat document.pdf \| markitdown` | Calls `markitdown.convert_stream(sys.stdin.buffer)` [packages/markitdown/src/markitdown/__main__.py:231]() |
| Redirection | `markitdown < document.pdf` | Same as stdin input |
| File Output | `markitdown doc.pdf -o output.md` | Writes via `_handle_output()` to file [packages/markitdown/src/markitdown/__main__.py:246]() |
| Stdout Output | `markitdown doc.pdf > output.md` | Default output to stdout [packages/markitdown/src/markitdown/__main__.py:251]() |

**Sources:** [packages/markitdown/src/markitdown/__main__.py:19-46](), [packages/markitdown/src/markitdown/__main__.py:230-239]()

## Command-Line Options

Options are defined in [packages/markitdown/src/markitdown/__main__.py:49-142]() using `argparse.ArgumentParser`.

**Core and Hint Options**

| Option | Short | Action / Purpose |
|--------|-------|------------------|
| `--version` | `-v` | Display version from `__about__.py` [packages/markitdown/src/markitdown/__main__.py:53]() |
| `--output` | `-o` | Specify output file path [packages/markitdown/src/markitdown/__main__.py:59]() |
| `--extension` | `-x` | Format hint (e.g., `.pdf`) [packages/markitdown/src/markitdown/__main__.py:65]() |
| `--mime-type` | `-m` | MIME hint (e.g., `application/pdf`) [packages/markitdown/src/markitdown/__main__.py:71]() |
| `--charset` | `-c` | Charset hint (e.g., `UTF-8`) [packages/markitdown/src/markitdown/__main__.py:77]() |
| `--keep-data-uris` | | Prevent truncation of base64 data URIs [packages/markitdown/src/markitdown/__main__.py:136]() |

**Cloud Integration Flags**

MarkItDown supports two mutually exclusive cloud services for high-fidelity conversion:

| Option | Purpose | Requirements |
|--------|---------|--------------|
| `--use-docintel` | Use Azure Document Intelligence [packages/markitdown/src/markitdown/__main__.py:84]() | `--endpoint` [packages/markitdown/src/markitdown/__main__.py:98]() |
| `--use-cu` | Use Azure Content Understanding [packages/markitdown/src/markitdown/__main__.py:90]() | `--cu-endpoint` [packages/markitdown/src/markitdown/__main__.py:105]() |

**Content Understanding Specifics**

| Option | Purpose | Code Reference |
|--------|---------|----------------|
| `--cu-analyzer` | Specify a custom CU analyzer ID | [packages/markitdown/src/markitdown/__main__.py:111]() |
| `--cu-file-types` | Comma-separated list of extensions to route to CU | [packages/markitdown/src/markitdown/__main__.py:117]() |

**Sources:** [packages/markitdown/src/markitdown/__main__.py:49-142](), [packages/markitdown/src/markitdown/__main__.py:214-229]()

## Input Processing and StreamInfo Creation

**Format Hint Validation Logic**

| Hint Type | Processing | Code Reference |
|-----------|------------|----------------|
| Extension | Strip, lowercase, prepend `.` if missing | [packages/markitdown/src/markitdown/__main__.py:145-152]() |
| MIME Type | Strip, validate single `/` separator | [packages/markitdown/src/markitdown/__main__.py:155-163]() |
| Charset | Strip, validate via `codecs.lookup()` | [packages/markitdown/src/markitdown/__main__.py:165-175]() |

Hints are aggregated into a `StreamInfo` object passed to conversion methods [packages/markitdown/src/markitdown/__main__.py:182-184]().

**Sources:** [packages/markitdown/src/markitdown/__main__.py:145-184]()

## Plugin System Integration

The CLI integrates with the plugin system via the `--list-plugins` and `--use-plugins` flags.

**Plugin Discovery Flow**

```mermaid
graph TB
    subgraph "Plugin Discovery"
        list_flag["args.list_plugins"]
        entry_points_call["entry_points(group='markitdown.plugin')"]
        display["print(entry_point.name)"]
    end
    
    subgraph "Initialization"
        use_flag["args.use_plugins"]
        md_init["MarkItDown(enable_plugins=args.use_plugins)"]
    end
    
    list_flag -->|"True"| entry_points_call
    entry_points_call --> display
    display --> exit["sys.exit(0)"]
    
    use_flag --> md_init
```

**Sources:** [packages/markitdown/src/markitdown/__main__.py:124-133](), [packages/markitdown/src/markitdown/__main__.py:186-201]()

## Azure Service Modes

The CLI enforces validation for cloud-based conversion modes.

### Document Intelligence
Enabled via `--use-docintel` (`-d`). Requires `--endpoint` (`-e`) and a local filename.
- **Validation:** If endpoint is missing, it calls `_exit_with_error` [packages/markitdown/src/markitdown/__main__.py:204-207]().
- **Initialization:** `MarkItDown(docintel_endpoint=args.endpoint)` [packages/markitdown/src/markitdown/__main__.py:211]().

### Content Understanding
Enabled via `--use-cu`. Requires `--cu-endpoint` and a local filename.
- **Validation:** Checks for `cu_endpoint` and `filename` [packages/markitdown/src/markitdown/__main__.py:215-220]().
- **Config:** Passes `cu_analyzer_id` and `cu_file_types` (split by comma) to the `MarkItDown` constructor [packages/markitdown/src/markitdown/__main__.py:222-229]().

**Sources:** [packages/markitdown/src/markitdown/__main__.py:203-229]()

## Output Handling and Error Management

The `_handle_output()` function manages writing results to the appropriate sink [packages/markitdown/src/markitdown/__main__.py:244-255]().

**Output Strategy**

| Sink | Logic |
|------|-------|
| **File** | Opened with `utf-8` encoding; writes `result.markdown` [packages/markitdown/src/markitdown/__main__.py:246-247](). |
| **Stdout** | Encodes using `sys.stdout.encoding` with `errors='replace'` to prevent terminal crashes on unprintable characters [packages/markitdown/src/markitdown/__main__.py:251-253](). |

**Error Handling**
The `_exit_with_error(message)` helper prints the message and terminates with exit code 1 [packages/markitdown/src/markitdown/__main__.py:258-260](). This is used for invalid MIME types, charsets, and missing cloud credentials.

**Sources:** [packages/markitdown/src/markitdown/__main__.py:244-260]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/__init__.py](packages/markitdown/src/markitdown/__init__.py)
- [packages/markitdown/src/markitdown/_exceptions.py](packages/markitdown/src/markitdown/_exceptions.py)
- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)

</details>



## Purpose and Scope

This document provides an overview of the core components that comprise the MarkItDown system. These components form the foundational layer responsible for orchestrating document conversion, managing converter registration, handling file type detection, and processing various input sources.

The core components covered include:
- The `MarkItDown` orchestrator class [packages/markitdown/src/markitdown/_markitdown.py:94-96]()
- `StreamInfo` metadata handling [packages/markitdown/src/markitdown/_stream_info.py:6-19]()
- Converter registry and priority system [packages/markitdown/src/markitdown/_markitdown.py:54-60]()
- Exception hierarchy [packages/markitdown/src/markitdown/_exceptions.py:11-77]()
- URI handling utilities [packages/markitdown/src/markitdown/_uri_utils.py:1-38]()
- Plugin loading system [packages/markitdown/src/markitdown/_markitdown.py:66-83]()

For details on specific converters and their implementations, see [Conversion System](#3). For deployment and integration patterns, see [Integration and Deployment](#5).

## Core Component Architecture

The MarkItDown system is organized around several key components that work together to convert documents to Markdown. The following diagram shows the primary components and their relationships:

**System Architecture Overview**
```mermaid
graph TB
    subgraph "markitdown/_markitdown.py"
        MarkItDown["MarkItDown class<br/>lines 94-784"]
        ConverterRegistration["ConverterRegistration<br/>dataclass lines 86-92"]
        PluginLoader["_load_plugins()<br/>lines 66-83"]
    end
    
    subgraph "markitdown/_stream_info.py"
        StreamInfo["StreamInfo<br/>dataclass"]
    end
    
    subgraph "markitdown/_base_converter.py"
        DocumentConverter["DocumentConverter<br/>abstract base class"]
        DocumentConverterResult["DocumentConverterResult<br/>dataclass"]
    end
    
    subgraph "markitdown/_exceptions.py"
        Exceptions["Exception Hierarchy<br/>MarkItDownException<br/>FileConversionException<br/>UnsupportedFormatException"]
    end
    
    subgraph "markitdown/_uri_utils.py"
        UriUtils["URI Utilities<br/>parse_data_uri()<br/>file_uri_to_path()"]
    end
    
    subgraph "External Dependencies"
        Magika["magika<br/>ML-based file detection"]
        CharsetNormalizer["charset_normalizer<br/>encoding detection"]
    end
    
    MarkItDown -->|"manages list of"| ConverterRegistration
    MarkItDown -->|"uses"| StreamInfo
    MarkItDown -->|"raises"| Exceptions
    MarkItDown -->|"uses"| UriUtils
    MarkItDown -->|"loads via"| PluginLoader
    MarkItDown -->|"identifies files with"| Magika
    MarkItDown -->|"detects encoding with"| CharsetNormalizer
    
    ConverterRegistration -->|"wraps"| DocumentConverter
    DocumentConverter -->|"produces"| DocumentConverterResult
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:1-784](), [packages/markitdown/src/markitdown/_base_converter.py:1-45](), [packages/markitdown/src/markitdown/_stream_info.py:1-33]()

## The MarkItDown Orchestrator

The `MarkItDown` class serves as the main orchestrator for the conversion system. It manages the converter registry, handles various input sources (local files, streams, URIs), and coordinates file type detection [packages/markitdown/src/markitdown/_markitdown.py:94-140]().

### Initialization and Configuration

The `MarkItDown` class is initialized with optional parameters for enabling built-in converters and plugins:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_builtins` | `Union[None, bool]` | `None` (treated as `True`) | Enable built-in converters [packages/markitdown/src/markitdown/_markitdown.py:133-136]() |
| `enable_plugins` | `Union[None, bool]` | `None` (treated as `False`) | Enable plugin converters [packages/markitdown/src/markitdown/_markitdown.py:138-139]() |
| Additional kwargs | Various | - | Configuration for LLM client, Azure services, exiftool path, etc. [packages/markitdown/src/markitdown/_markitdown.py:149-153]() |

When built-ins are enabled via `enable_builtins()` [packages/markitdown/src/markitdown/_markitdown.py:141-230](), the orchestrator:
1. Initializes service integrations like `llm_client` and `exiftool_path` [packages/markitdown/src/markitdown/_markitdown.py:149-178]().
2. Registers all built-in converters (e.g., `PdfConverter`, `DocxConverter`) with appropriate priorities [packages/markitdown/src/markitdown/_markitdown.py:182-226]().

### Conversion Entry Points

The `MarkItDown` class provides multiple entry points for conversion, all routing through the internal `_convert()` method:

**Conversion Entry Point Routing**
```mermaid
graph LR
    convert["convert()<br/>lines 252-300"]
    convert_local["convert_local()<br/>lines 302-337"]
    convert_stream["convert_stream()<br/>lines 339-384"]
    convert_uri["convert_uri()<br/>lines 405-464"]
    convert_response["convert_response()<br/>lines 466-536"]
    _convert["_convert()<br/>lines 538-631"]
    
    convert -->|"str path"| convert_local
    convert -->|"Path"| convert_local
    convert -->|"URI string"| convert_uri
    convert -->|"requests.Response"| convert_response
    convert -->|"BinaryIO"| convert_stream
    
    convert_local --> _convert
    convert_stream --> _convert
    convert_uri --> convert_response
    convert_uri --> convert_local
    convert_uri --> convert_stream
    convert_response --> _convert
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:252-536]()

For detailed information on the `MarkItDown` class methods and usage patterns, see [MarkItDown Class](#2.1).

## Stream Information and File Detection

The `StreamInfo` dataclass serves as a metadata container for file streams [packages/markitdown/src/markitdown/_stream_info.py:6-18](). It stores:

- `mimetype`: MIME type of the content [packages/markitdown/src/markitdown/_stream_info.py:11]()
- `charset`: Character encoding [packages/markitdown/src/markitdown/_stream_info.py:13]()
- `extension`: File extension (with leading dot) [packages/markitdown/src/markitdown/_stream_info.py:12]()
- `filename`: Full filename [packages/markitdown/src/markitdown/_stream_info.py:14]()
- `local_path`: Path to local file [packages/markitdown/src/markitdown/_stream_info.py:17]()
- `url`: URL or URI of the source [packages/markitdown/src/markitdown/_stream_info.py:18]()

### File Type Detection Pipeline

File type detection uses a multi-layered approach combining multiple sources of information:

**File Detection Pipeline**
```mermaid
flowchart TD
    Input["Input Source<br/>Path/Stream/URI"]
    
    BaseGuess["Base StreamInfo<br/>from source metadata"]
    
    Input --> BaseGuess
    
    subgraph "Enhancement Phase"
        ExtToMime["Extension to MIME<br/>mimetypes.guess_type()<br/>lines 686-690"]
        MimeToExt["MIME to Extension<br/>mimetypes.guess_all_extensions()<br/>lines 693-696"]
    end
    
    BaseGuess --> ExtToMime
    BaseGuess --> MimeToExt
    
    subgraph "Content Analysis"
        Magika["magika.identify_stream()<br/>ML-based detection<br/>line 701"]
        CharsetDet["charset_normalizer<br/>encoding detection<br/>lines 706-712"]
    end
    
    ExtToMime --> Magika
    MimeToExt --> Magika
    Magika --> CharsetDet
    
    Compat{"Compatible with<br/>base guess?<br/>lines 719-738"}
    
    CharsetDet --> Compat
    
    Compat -->|"Yes"| SingleGuess["Single merged<br/>StreamInfo"]
    Compat -->|"No"| MultiGuess["Multiple StreamInfo<br/>guesses"]
    
    SingleGuess --> Output["List of StreamInfo<br/>guesses"]
    MultiGuess --> Output
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:673-772]()

The `_get_stream_info_guesses()` method [packages/markitdown/src/markitdown/_markitdown.py:673-772]() coordinates this detection process, producing a prioritized list of `StreamInfo` guesses.

For more details on stream handling, see [Stream Handling and File Detection](#2.2).

## Converter Registry and Priority System

The converter registry manages the selection and ordering of document converters. Each converter is wrapped in a `ConverterRegistration` dataclass [packages/markitdown/src/markitdown/_markitdown.py:86-92]().

### Priority Constants

Two priority constants define the ordering [packages/markitdown/src/markitdown/_markitdown.py:54-60]():

| Constant | Value | Purpose |
|----------|-------|---------|
| `PRIORITY_SPECIFIC_FILE_FORMAT` | 0.0 | Specific format converters (DOCX, PDF, etc.) |
| `PRIORITY_GENERIC_FILE_FORMAT` | 10.0 | Generic/catch-all converters (PlainText, HTML, ZIP) |

Lower priority values are tried first, so specific converters take precedence over generic ones [packages/markitdown/src/markitdown/_markitdown.py:549]().

### Registration and Selection Process

**Converter Selection Logic**
```mermaid
flowchart TD
    Register["register_converter()<br/>lines 641-671"]
    
    Register --> Insert["Insert at position 0<br/>with priority<br/>_converters list"]
    
    Convert["_convert() called"]
    
    Convert --> Sort["Sort _converters<br/>by priority<br/>stable sort line 549"]
    
    subgraph "Iteration"
        ForGuess["For each StreamInfo guess<br/>line 554"]
        ForConv["For each converter<br/>in sorted order line 555"]
        
        Accepts{"converter.accepts()<br/>line 594"}
        
        TryConvert["converter.convert()<br/>line 606"]
        
        Success{"Success?"}
        
        ForGuess --> ForConv
        ForConv --> Accepts
        Accepts -->|"True"| TryConvert
        Accepts -->|"False"| ForConv
        TryConvert --> Success
        Success -->|"Yes"| Return["Return result"]
        Success -->|"No"| Record["Record failed attempt<br/>lines 608-612"]
        Record --> ForConv
    end
    
    ForConv -->|"No more converters"| ForGuess
    ForGuess -->|"No more guesses"| RaiseException["Raise exception<br/>lines 625-631"]
```
Sources: [packages/markitdown/src/markitdown/_markitdown.py:538-631]()

For details on the plugin system, see [Plugin System](#4).

## Exception Handling

The exception hierarchy provides structured error reporting for conversion failures. The core exceptions defined in `_exceptions.py` include:

- `MarkItDownException`: Base exception class [packages/markitdown/src/markitdown/_exceptions.py:11-16]().
- `MissingDependencyException`: Thrown when an optional dependency is missing for a converter [packages/markitdown/src/markitdown/_exceptions.py:19-31]().
- `UnsupportedFormatException`: Thrown when no suitable converter was found [packages/markitdown/src/markitdown/_exceptions.py:34-39]().
- `FileConversionException`: Thrown when a converter fails during the conversion process [packages/markitdown/src/markitdown/_exceptions.py:52-77]().

The `_convert()` method tracks failed conversion attempts using `FailedConversionAttempt` and raises the appropriate aggregated exception [packages/markitdown/src/markitdown/_markitdown.py:625-631]().

For complete exception documentation, see [Exception Handling](#2.3).

## URI Handling

The URI handling utilities in `_uri_utils.py` support multiple URI schemes:

| Scheme | Handler | Description |
|--------|---------|-------------|
| `file:` | `file_uri_to_path()` | Convert file URIs to local paths [packages/markitdown/src/markitdown/_uri_utils.py:1-13]() |
| `data:` | `parse_data_uri()` | Parse data URIs into mimetype and bytes [packages/markitdown/src/markitdown/_uri_utils.py:16-38]() |
| `http:` / `https:` | `requests` library | Fetch remote content [packages/markitdown/src/markitdown/_markitdown.py:452-460]() |

The `convert_uri()` method [packages/markitdown/src/markitdown/_markitdown.py:405-464]() serves as the entry point for all URI processing.

For detailed URI handling documentation, see [URI Handling](#2.4).

## Plugin Loading System

The plugin system enables third-party extensions to register custom converters. Plugins are discovered using Python's `entry_points` mechanism under the group `markitdown.plugin` [packages/markitdown/src/markitdown/_markitdown.py:76]().

The `_load_plugins()` function [packages/markitdown/src/markitdown/_markitdown.py:66-83]() performs lazy loading of these entry points. Once loaded, the `enable_plugins()` method calls the `register_converters()` function on each discovered plugin [packages/markitdown/src/markitdown/_markitdown.py:240-247]().

For a complete example and detailed plugin documentation, see [Plugin System](#4).

## Normalization and Post-Processing

After successful conversion, the `_convert()` method normalizes the output Markdown [packages/markitdown/src/markitdown/_markitdown.py:617-622]():

1. **Line ending normalization**: Removes trailing whitespace from each line.
2. **Excessive blank line reduction**: Replaces 3+ consecutive newlines with exactly 2 newlines.

This ensures consistent Markdown formatting regardless of the source document's line endings or spacing.

Sources: [packages/markitdown/src/markitdown/_markitdown.py:617-622]()

---

# Page: MarkItDown Class

# MarkItDown Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/markitdown/README.md](packages/markitdown/README.md)
- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)

</details>



The `MarkItDown` class is the main orchestrator and entry point for converting documents to Markdown. It manages a registry of `DocumentConverter` instances, handles file type detection using the `magika` library, and dispatches conversion requests based on input types (local files, streams, URIs, or HTTP responses).

Related pages: [DocumentConverter Interface](#3.1), [Stream Handling and File Detection](#2.2), [Plugin Architecture and Registration](#4.1).

## Class Overview

The `MarkItDown` class, defined in `packages/markitdown/src/markitdown/_markitdown.py`, maintains a prioritized list of converters in `self._converters` [packages/markitdown/src/markitdown/_markitdown.py:131](). It provides a unified API for document ingestion and utilizes `magika` for deep file inspection [packages/markitdown/src/markitdown/_markitdown.py:121]().

**MarkItDown Class Structure**

```mermaid
classDiagram
    class MarkItDown {
        -List~ConverterRegistration~ _converters
        -requests.Session _requests_session
        -magika.Magika _magika
        -bool _builtins_enabled
        -bool _plugins_enabled
        -Any _llm_client
        -str _llm_model
        -str _llm_prompt
        -str _exiftool_path
        -str _style_map
        +__init__(enable_builtins, enable_plugins, **kwargs)
        +convert(source, stream_info, **kwargs) DocumentConverterResult
        +convert_local(path, stream_info, **kwargs) DocumentConverterResult
        +convert_stream(stream, stream_info, **kwargs) DocumentConverterResult
        +convert_url(url, stream_info, **kwargs) DocumentConverterResult
        +convert_uri(uri, stream_info, **kwargs) DocumentConverterResult
        +convert_response(response, stream_info, **kwargs) DocumentConverterResult
        +enable_builtins(**kwargs) None
        +enable_plugins(**kwargs) None
        +register_converter(converter, priority) None
        -_convert(file_stream, stream_info_guesses, **kwargs) DocumentConverterResult
        -_get_stream_info_guesses(file_stream, base_guess) List~StreamInfo~
    }
    
    class ConverterRegistration {
        +DocumentConverter converter
        +float priority
    }
    
    class DocumentConverter {
        <<interface>>
        +accepts(stream, stream_info, **kwargs) bool
        +convert(stream, stream_info, **kwargs) DocumentConverterResult
    }
    
    MarkItDown "1" *-- "many" ConverterRegistration : manages
    ConverterRegistration "1" o-- "1" DocumentConverter : wraps
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:85-139](), [packages/markitdown/src/markitdown/_markitdown.py:121]()

## Initialization and Configuration

The constructor [packages/markitdown/src/markitdown/_markitdown.py:98-140]() configures the environment, including HTTP sessions with specific `Accept` headers for Markdown preference [packages/markitdown/src/markitdown/_markitdown.py:113-117]().

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_builtins` | `bool \| None` | `None` (True) | Automatically registers core converters (PDF, DOCX, etc.) [packages/markitdown/src/markitdown/_markitdown.py:133-136]() |
| `enable_plugins` | `bool \| None` | `None` (False) | Discovers and registers third-party converters via entry points [packages/markitdown/src/markitdown/_markitdown.py:138-139]() |

### Keyword Arguments (`**kwargs`)

These are passed to `enable_builtins()` and subsequently to individual converters:

| Argument | Description |
|-----------|-------------|
| `llm_client` | Client for AI-powered captioning (e.g., OpenAI) [packages/markitdown/src/markitdown/_markitdown.py:149]() |
| `llm_model` | Model identifier for captioning [packages/markitdown/src/markitdown/_markitdown.py:150]() |
| `docintel_endpoint` | Azure Document Intelligence endpoint [packages/markitdown/src/markitdown/_markitdown.py:218]() |
| `cu_endpoint` | Azure Content Understanding endpoint [packages/markitdown/src/markitdown/_markitdown.py:221]() |
| `exiftool_path` | Explicit path to `exiftool` binary [packages/markitdown/src/markitdown/_markitdown.py:152]() |
| `requests_session` | Custom `requests.Session` for network calls [packages/markitdown/src/markitdown/_markitdown.py:108]() |

**Built-in Registration Flow**

```mermaid
flowchart TD
    Start["enable_builtins()"] --> ResolvePaths["Resolve exiftool_path (Env or Search)"]
    ResolvePaths --> RegGeneric["Register Generic (Priority 10.0):<br/>PlainText, Zip, Html"]
    RegGeneric --> RegSpecific["Register Specific (Priority 0.0):<br/>Rss, Wikipedia, YouTube, BingSerp,<br/>Docx, Xlsx, Xls, Pptx, Audio, Image,<br/>Ipynb, Pdf, OutlookMsg, Epub, Csv"]
    RegSpecific --> CheckDocIntel{"docintel_endpoint?"}
    CheckDocIntel -- Yes --> RegDocIntel["Register DocumentIntelligenceConverter"]
    CheckDocIntel -- No --> CheckCU{"cu_endpoint?"}
    RegDocIntel --> CheckCU
    CheckCU -- Yes --> RegCU["Register ContentUnderstandingConverter"]
    CheckCU -- No --> Done["Built-ins Enabled"]
    RegCU --> Done
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:141-224](), [packages/markitdown/src/markitdown/_markitdown.py:155-178]()

## Converter Registration System

MarkItDown uses a priority-based registry where lower numerical values indicate higher priority [packages/markitdown/src/markitdown/_markitdown.py:54-60]().

### Priority Levels
- `PRIORITY_SPECIFIC_FILE_FORMAT = 0.0`: Used for specialized formats (e.g., `.docx`, `.pdf`) [packages/markitdown/src/markitdown/_markitdown.py:55-57]().
- `PRIORITY_GENERIC_FILE_FORMAT = 10.0`: Used for catch-all text or container formats [packages/markitdown/src/markitdown/_markitdown.py:58-60]().

When `register_converter()` is called, the new registration is inserted at the **front** of the list [packages/markitdown/src/markitdown/_markitdown.py:662-663](). Because the sorting algorithm used in `_convert()` is stable, if two converters have the same priority, the one registered **last** is attempted first [packages/markitdown/src/markitdown/_markitdown.py:542]().

Sources: [packages/markitdown/src/markitdown/_markitdown.py:54-60](), [packages/markitdown/src/markitdown/_markitdown.py:662-663](), [packages/markitdown/src/markitdown/_markitdown.py:542]()

## Conversion Pipeline

The `convert()` method is a polymorphic entry point that inspects the `source` type and dispatches to specialized methods [packages/markitdown/src/markitdown/_markitdown.py:245-294]().

### Conversion Methods

| Method | Source Type | Logic |
|--------|-------------|-------|
| `convert_local` | `Path \| str` | Opens file in `rb` mode and generates `StreamInfo` from path [packages/markitdown/src/markitdown/_markitdown.py:295-331](). |
| `convert_uri` | `str` | Handles `file://`, `data://`, and `http(s)://` schemes [packages/markitdown/src/markitdown/_markitdown.py:398-458](). |
| `convert_stream` | `BinaryIO` | Ensures stream is seekable (buffering if necessary) [packages/markitdown/src/markitdown/_markitdown.py:332-377](). |
| `convert_response`| `requests.Response` | Extracts metadata from headers and streams content into a buffer [packages/markitdown/src/markitdown/_markitdown.py:459-529](). |

**Internal Conversion Logic (`_convert`)**

The `_convert()` method implements the core search algorithm [packages/markitdown/src/markitdown/_markitdown.py:531-624]():

```mermaid
flowchart TD
    Input["_convert(file_stream, stream_info_guesses)"] --> Sort["Sort _converters by priority"]
    Sort --> OuterLoop["For each StreamInfo guess"]
    OuterLoop --> InnerLoop["For each registered Converter"]
    InnerLoop --> Accepts{"converter.accepts()?"}
    Accepts -- Yes --> Convert["converter.convert()"]
    Convert -- Success --> Normalize["Normalize Markdown whitespace"]
    Normalize --> Return["Return DocumentConverterResult"]
    Convert -- Fail --> SaveError["Record FailedConversionAttempt"]
    SaveError --> ResetStream["file_stream.seek(original_pos)"]
    ResetStream --> InnerLoop
    Accepts -- No --> InnerLoop
    InnerLoop -- Exhausted --> OuterLoop
    OuterLoop -- Exhausted --> FinalError{"Any attempts?"}
    FinalError -- Yes --> RaiseConvExc["Raise FileConversionException"]
    FinalError -- No --> RaiseUnsupp["Raise UnsupportedFormatException"]
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:531-624](), [packages/markitdown/src/markitdown/_markitdown.py:245-294]()

## Stream Processing and Detection

MarkItDown does not rely solely on file extensions. It uses a "guessing" mechanism to identify the best converter [packages/markitdown/src/markitdown/_markitdown.py:666]().

### _get_stream_info_guesses
This method generates a prioritized list of `StreamInfo` objects [packages/markitdown/src/markitdown/_markitdown.py:666-765]():
1. **Initial Guess**: Based on provided metadata (extension/mimetype) [packages/markitdown/src/markitdown/_markitdown.py:675-692]().
2. **Magika Inspection**: Reads the stream to identify the true file type [packages/markitdown/src/markitdown/_markitdown.py:694]().
3. **Charset Detection**: For text files, uses `charset_normalizer` on the first 4KB [packages/markitdown/src/markitdown/_markitdown.py:700-705]().

If Magika's detection contradicts the provided extension, MarkItDown includes both possibilities in the guess list, allowing converters for both types to be attempted [packages/markitdown/src/markitdown/_markitdown.py:747-758]().

Sources: [packages/markitdown/src/markitdown/_markitdown.py:666-765](), [packages/markitdown/src/markitdown/_markitdown.py:121]()

## Plugin Discovery

Plugins are discovered using the `markitdown.plugin` entry point group [packages/markitdown/src/markitdown/_markitdown.py:76]().

**Plugin Loading Sequence**

```mermaid
sequenceDiagram
    participant App
    participant MID as MarkItDown Instance
    participant Loader as _load_plugins()
    participant EntryPoint as importlib.metadata
    participant Plugin as Plugin Module

    App->>MID: enable_plugins(**kwargs)
    MID->>Loader: _load_plugins()
    Loader->>EntryPoint: entry_points(group="markitdown.plugin")
    EntryPoint-->>Loader: List of EntryPoints
    loop For each EntryPoint
        Loader->>Plugin: load()
        Plugin-->>Loader: Plugin Object
    end
    Loader-->>MID: List of Plugins
    loop For each Plugin
        MID->>Plugin: register_converters(MID, **kwargs)
        Plugin->>MID: register_converter(CustomConverter, priority)
    end
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:66-83](), [packages/markitdown/src/markitdown/_markitdown.py:225-243]()

---

# Page: Stream Handling and File Detection

# Stream Handling and File Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)
- [packages/markitdown/src/markitdown/_uri_utils.py](packages/markitdown/src/markitdown/_uri_utils.py)
- [packages/markitdown/tests/test_files/rlink.docx](packages/markitdown/tests/test_files/rlink.docx)
- [packages/markitdown/tests/test_module_misc.py](packages/markitdown/tests/test_module_misc.py)
- [packages/markitdown/tests/test_module_vectors.py](packages/markitdown/tests/test_module_vectors.py)

</details>



## Purpose and Scope

This document explains how MarkItDown handles binary streams and detects file types to select appropriate converters. The system normalizes diverse input sources (local files, URIs, HTTP responses, raw streams) into a unified binary stream format, then performs multi-strategy file type detection to maximize conversion success through progressive fallback.

For information about the converter selection and execution process, see [DocumentConverter Interface](3.1). For details on the MarkItDown class initialization and converter registration, see [MarkItDown Class](2.1).

Sources: [packages/markitdown/src/markitdown/_markitdown.py:94-777]()

---

## StreamInfo Class

The `StreamInfo` class is an immutable dataclass that stores metadata about a file stream. All fields are optional and populated based on the input source and detection methods.

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `mimetype` | `Optional[str]` | MIME type (e.g., `"text/html"`, `"application/pdf"`) |
| `extension` | `Optional[str]` | File extension including the dot (e.g., `".txt"`, `".docx"`) |
| `charset` | `Optional[str]` | Character encoding (e.g., `"utf-8"`, `"iso-8859-1"`) |
| `filename` | `Optional[str]` | Filename extracted from path, URL, or Content-Disposition header |
| `local_path` | `Optional[str]` | Full local filesystem path if read from disk |
| `url` | `Optional[str]` | URL if fetched from HTTP/HTTPS |

### Immutability and Updates

`StreamInfo` instances are frozen dataclasses [packages/markitdown/src/markitdown/_stream_info.py:5-6](). To create a modified version, use the `copy_and_update` method:

[packages/markitdown/src/markitdown/_stream_info.py:20-32]()

```python
base_info = StreamInfo(extension=".txt")
enhanced_info = base_info.copy_and_update(mimetype="text/plain", charset="utf-8")
```

The method accepts both `StreamInfo` instances (as positional arguments) and keyword arguments. Non-None values from arguments override the current values [packages/markitdown/src/markitdown/_stream_info.py:25-30]().

Sources: [packages/markitdown/src/markitdown/_stream_info.py:1-33]()

---

## Stream Processing Architecture

The following diagram shows how different input types flow through the processing pipeline:

### Natural Language to Code Entity Space: Input Flow
```mermaid
graph TB
    subgraph InputTypes["Input Types"]
        LocalPath["str or Path"]
        URI["http:/https:/file:/data: URI"]
        Response["requests.Response"]
        BinaryStream["BinaryIO"]
    end
    
    subgraph NormalizationMethods["MarkItDown Methods"]
        ConvertLocal["convert_local()"]
        ConvertURI["convert_uri()"]
        ConvertResponse["convert_response()"]
        ConvertStream["convert_stream()"]
    end
    
    subgraph StreamPrep["Stream Preparation"]
        OpenFile["open(path, 'rb')"]
        FetchHTTP["_requests_session.get()"]
        ParseDataURI["_uri_utils.parse_data_uri()"]
        ExtractResponse["response.iter_content()"]
        CheckSeekable["stream.seekable()"]
        BufferStream["io.BytesIO()"]
    end
    
    subgraph UnifiedProc["Unified Processing"]
        BinaryIO["BinaryIO seekable stream"]
        GetGuesses["_get_stream_info_guesses()"]
        InternalConvert["_convert()"]
    end
    
    LocalPath --> ConvertLocal
    URI --> ConvertURI
    Response --> ConvertResponse
    BinaryStream --> ConvertStream
    
    ConvertLocal --> OpenFile
    ConvertURI --> FetchHTTP
    ConvertURI --> ParseDataURI
    ConvertResponse --> ExtractResponse
    ConvertStream --> CheckSeekable
    
    OpenFile --> BinaryIO
    FetchHTTP --> BinaryIO
    ParseDataURI --> BinaryIO
    ExtractResponse --> BinaryIO
    CheckSeekable -->|"True"| BinaryIO
    CheckSeekable -->|"False"| BufferStream
    BufferStream --> BinaryIO
    
    BinaryIO --> GetGuesses
    GetGuesses --> InternalConvert
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:302-337](), [packages/markitdown/src/markitdown/_markitdown.py:339-384](), [packages/markitdown/src/markitdown/_markitdown.py:405-464](), [packages/markitdown/src/markitdown/_markitdown.py:475-514]()

### Seekability Handling

All converters require seekable streams to test file formats without consuming the stream. Non-seekable streams are automatically buffered into memory:

[packages/markitdown/src/markitdown/_markitdown.py:369-378]()

The buffering process reads the entire stream in 4KB chunks and creates a `io.BytesIO` object, ensuring all subsequent operations can freely seek within the stream [packages/markitdown/src/markitdown/_markitdown.py:378-382]().

Sources: [packages/markitdown/src/markitdown/_markitdown.py:369-384]()

---

## File Type Detection System

MarkItDown uses a multi-strategy detection system that combines metadata, content analysis, and inference to produce multiple "guesses" about a stream's file type. These guesses are tried sequentially during conversion.

### Detection Flow

```mermaid
sequenceDiagram
    participant Caller
    participant GetGuesses as "_get_stream_info_guesses()"
    participant Mimetypes as "mimetypes library"
    participant Magika as "self._magika"
    participant CharsetNorm as "charset_normalizer"
    participant Stream as "file_stream"
    
    Caller->>GetGuesses: base_guess, file_stream
    
    Note over GetGuesses: Step 1: Enhance base guess
    alt base_guess has extension but no mimetype
        GetGuesses->>Mimetypes: mimetypes.guess_type()
        Mimetypes-->>GetGuesses: mimetype
    end
    
    alt base_guess has mimetype but no extension
        GetGuesses->>Mimetypes: mimetypes.guess_all_extensions()
        Mimetypes-->>GetGuesses: extension list
    end
    
    Note over GetGuesses: Step 2: Magika content analysis
    GetGuesses->>Stream: tell() save position
    GetGuesses->>Magika: identify_stream(file_stream)
    Magika->>Stream: read content
    Magika-->>GetGuesses: prediction with output.label, mime_type, extensions
    
    alt prediction.output.is_text == True
        GetGuesses->>Stream: seek(position), read(4096)
        GetGuesses->>CharsetNorm: from_bytes(sample).best()
        CharsetNorm-->>GetGuesses: charset encoding
        GetGuesses->>GetGuesses: _normalize_charset()
    end
    
    GetGuesses->>Stream: seek(original position)
    
    Note over GetGuesses: Step 3: Compatibility check
    alt Magika prediction compatible with base_guess
        GetGuesses-->>Caller: List with single merged StreamInfo
    else Magika prediction incompatible
        GetGuesses-->>Caller: List with enhanced_guess and magika_guess
    end
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:673-772]()

### Detection Strategies

The `_get_stream_info_guesses` method employs three complementary strategies:

#### 1. Metadata Enhancement

Uses the Python `mimetypes` library to cross-reference between extensions and MIME types:

[packages/markitdown/src/markitdown/_markitdown.py:684-696]()

This fills gaps when only one piece of information is available.

#### 2. Magika Content Analysis

Magika performs deep content inspection to identify file types by analyzing the binary structure:

[packages/markitdown/src/markitdown/_markitdown.py:699-717]()

The prediction includes:
- `output.label` - Human-readable type label
- `output.mime_type` - Detected MIME type
- `output.extensions` - List of possible extensions
- `output.is_text` - Boolean indicating if content is text
- `status` - Detection status (`"ok"` for successful detection)

#### 3. Charset Detection

For text files, `charset_normalizer` analyzes a 4KB sample to determine the character encoding:

[packages/markitdown/src/markitdown/_markitdown.py:704-712]()

The detected charset is normalized using Python's `codecs.lookup` to ensure canonical encoding names:

[packages/markitdown/src/markitdown/_markitdown.py:774-783]()

Sources: [packages/markitdown/src/markitdown/_markitdown.py:673-783]()

### Compatibility and Fallback System

When Magika produces a prediction, the system checks if it's compatible with the base guess:

[packages/markitdown/src/markitdown/_markitdown.py:719-738]()

**Compatible Scenario**: If Magika's prediction matches the base guess metadata (or the base guess has no conflicting values), a single merged guess is returned [packages/markitdown/src/markitdown/_markitdown.py:741-751]().

**Incompatible Scenario**: If there are conflicts (e.g., base says `.docx` but Magika detects `application/zip`), both guesses are returned in order:

[packages/markitdown/src/markitdown/_markitdown.py:753-765]()

This fallback mechanism ensures that metadata hints are tried first, but content-based detection serves as a backup.

Sources: [packages/markitdown/src/markitdown/_markitdown.py:719-768]()

---

## Input Source Handlers

### Local File Handler

The `convert_local` method processes files from the filesystem:

[packages/markitdown/src/markitdown/_markitdown.py:302-337]()

The base guess is constructed from filesystem metadata:

[packages/markitdown/src/markitdown/_markitdown.py:314-319]()

This includes:
- `local_path` - Full filesystem path
- `extension` - Extracted via `os.path.splitext(path)[1]` (e.g., `"/path/file.pdf"` → `".pdf"`)
- `filename` - Extracted via `os.path.basename(path)`

Sources: [packages/markitdown/src/markitdown/_markitdown.py:302-337]()

### HTTP Response Handler

The `convert_response` method extracts maximum metadata from HTTP responses:

[packages/markitdown/src/markitdown/_markitdown.py:475-514]()

**Metadata Sources**:

1. **Content-Type Header** - Parsed for MIME type and charset [packages/markitdown/src/markitdown/_markitdown.py:480-492]().
2. **Content-Disposition Header** - Parsed for filename [packages/markitdown/src/markitdown/_markitdown.py:494-500]().
3. **URL Path** - Fallback for filename/extension if headers don't provide it [packages/markitdown/src/markitdown/_markitdown.py:504-510]().

The response body is buffered into memory in 512-byte chunks:

[packages/markitdown/src/markitdown/_markitdown.py:526-530]()

Sources: [packages/markitdown/src/markitdown/_markitdown.py:466-536]()

### URI Handler

The `convert_uri` method handles URI schemes:

[packages/markitdown/src/markitdown/_markitdown.py:405-464]()

#### file: URI

Converts `file://` URIs to local paths using `file_uri_to_path` [packages/markitdown/src/markitdown/_uri_utils.py:8-16]() and delegates to `convert_local`:

[packages/markitdown/src/markitdown/_markitdown.py:419-431]()

#### data: URI

Parses inline data URIs (RFC 2397) using `parse_data_uri` [packages/markitdown/src/markitdown/_uri_utils.py:19-52]():

[packages/markitdown/src/markitdown/_markitdown.py:433-449]()

The utility extracts the MIME type, attributes (including charset), and decoded binary data. This data is wrapped in a `BytesIO` stream.

#### http: and https: URIs

Fetches content using the `requests` library:

[packages/markitdown/src/markitdown/_markitdown.py:451-460]()

Sources: [packages/markitdown/src/markitdown/_markitdown.py:405-464](), [packages/markitdown/src/markitdown/_uri_utils.py:1-53]()

---

## Stream Position Management

Throughout the detection and conversion process, stream position is managed to ensure each converter receives the stream at the same position:

[packages/markitdown/src/markitdown/_markitdown.py:551-560]()

**Invariants**:
1. The `accepts()` method must not change the stream position.
2. After each conversion attempt (successful or not), the stream is reset to the initial position [packages/markitdown/src/markitdown/_markitdown.py:615-616]().
3. All detection operations (Magika, charset normalization) reset the stream position afterward [packages/markitdown/src/markitdown/_markitdown.py:767]().

Sources: [packages/markitdown/src/markitdown/_markitdown.py:538-623](), [packages/markitdown/src/markitdown/_markitdown.py:673-772]()

---

## Integration with Converter Selection

The stream handling and file detection system produces a prioritized list of `StreamInfo` guesses that feed into the converter selection process:

### Code Entity Space: Selection Pipeline
```mermaid
graph TB
    subgraph StreamHandling["Stream Handling"]
        Input["Input source"]
        Normalize["Normalize to BinaryIO"]
        BuildBase["Build base_guess StreamInfo"]
        GetGuesses["_get_stream_info_guesses(file_stream, base_guess)"]
    end
    
    subgraph GuessesOutput["stream_info_guesses: List[StreamInfo]"]
        Guess1["Compatible merge"]
        Guess2["Enhanced base"]
        Guess3["Magika detection"]
        EmptyGuess["StreamInfo() fallback"]
    end
    
    subgraph ConverterSelection["_convert() Method"]
        SortedRegs["sorted(self._converters, key=priority)"]
        LoopGuesses["for stream_info in guesses + [StreamInfo()]"]
        LoopConverters["for registration in sorted_registrations"]
        Accepts["registration.converter.accepts(file_stream, stream_info)"]
        ConvertCall["registration.converter.convert(file_stream, stream_info)"]
    end
    
    Input --> Normalize
    Normalize --> BuildBase
    BuildBase --> GetGuesses
    
    GetGuesses --> Guess1
    GetGuesses --> Guess2
    GetGuesses --> Guess3
    
    Guess1 --> LoopGuesses
    Guess2 --> LoopGuesses
    Guess3 --> LoopGuesses
    EmptyGuess --> LoopGuesses
    
    LoopGuesses --> SortedRegs
    SortedRegs --> LoopConverters
    LoopConverters --> Accepts
    Accepts -->|"True"| ConvertCall
    Accepts -->|"False"| LoopConverters
```

The guesses are tried in order, and an empty `StreamInfo()` is always appended as a final fallback:

[packages/markitdown/src/markitdown/_markitdown.py:554]()

Sources: [packages/markitdown/src/markitdown/_markitdown.py:538-631]()

---

## Summary Table

| Component | Purpose | Key Code Entities |
|-----------|---------|-------------------|
| `StreamInfo` | Metadata container for streams | `mimetype`, `extension`, `charset`, `filename`, `local_path`, `url` |
| `convert_local()` | Handle filesystem paths | Opens file in binary mode, extracts path metadata |
| `convert_uri()` | Handle URI schemes | Dispatches to `file_uri_to_path()`, `parse_data_uri()`, or HTTP fetch |
| `convert_response()` | Handle HTTP responses | Extracts headers (Content-Type, Content-Disposition), buffers body |
| `convert_stream()` | Handle raw binary streams | Checks seekability, buffers if needed |
| `_get_stream_info_guesses()` | Multi-strategy file detection | Combines `mimetypes`, `magika.identify_stream()`, `charset_normalizer` |
| `_magika` | Content-based file identification | Deep content analysis, returns label/mimetype/extensions |
| `charset_normalizer` | Text encoding detection | Analyzes 4KB samples, normalized via `codecs.lookup()` |

Sources: [packages/markitdown/src/markitdown/_markitdown.py:1-777](), [packages/markitdown/src/markitdown/_stream_info.py:1-33]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/__init__.py](packages/markitdown/src/markitdown/__init__.py)
- [packages/markitdown/src/markitdown/_exceptions.py](packages/markitdown/src/markitdown/_exceptions.py)

</details>



This document describes the exception hierarchy and error handling mechanisms in MarkItDown. It covers the custom exception classes, how errors are tracked during conversion attempts, and the diagnostic information provided to users when conversions fail.

## Exception Hierarchy

MarkItDown defines a custom exception hierarchy rooted in `MarkItDownException`, with specialized exceptions for different failure modes:

**Exception Hierarchy Diagram**
```mermaid
graph TB
    Exception["Exception<br/>(Python built-in)"]
    MarkItDownException["MarkItDownException<br/>Base class for all<br/>MarkItDown exceptions"]
    MissingDependencyException["MissingDependencyException<br/>Optional dependency<br/>not installed"]
    UnsupportedFormatException["UnsupportedFormatException<br/>No converter found<br/>for file type"]
    FileConversionException["FileConversionException<br/>Converter failed<br/>during conversion"]
    
    Exception --> MarkItDownException
    MarkItDownException --> MissingDependencyException
    MarkItDownException --> UnsupportedFormatException
    MarkItDownException --> FileConversionException
```

Sources: [packages/markitdown/src/markitdown/_exceptions.py:11-56]()

### Exception Class Details

| Exception Class | Purpose | When Raised | Recoverable |
|----------------|---------|-------------|-------------|
| `MarkItDownException` | Base exception for all MarkItDown errors [packages/markitdown/src/markitdown/_exceptions.py:11-16]() | Never raised directly | N/A |
| `MissingDependencyException` | Signals that an optional dependency is not installed [packages/markitdown/src/markitdown/_exceptions.py:19-31]() | When a converter needs a package from an optional dependency group | Yes - next converter tried |
| `UnsupportedFormatException` | No converter accepted the file [packages/markitdown/src/markitdown/_exceptions.py:34-39]() | When all converters reject the file via `accepts()` | No |
| `FileConversionException` | Conversion attempt(s) failed [packages/markitdown/src/markitdown/_exceptions.py:52-56]() | When converter(s) accepted but `convert()` threw exceptions | No |

Sources: [packages/markitdown/src/markitdown/_exceptions.py:11-77]()

## Conversion Error Handling Flow

The conversion pipeline in the `MarkItDown` orchestrator implements an error tracking system that distinguishes between unsupported formats and actual conversion failures.

**Conversion Logic and Error States**
```mermaid
flowchart TD
    Start["MarkItDown._convert()<br/>file_stream, stream_info_guesses"] --> InitAttempts["failed_attempts = []"]
    InitAttempts --> SortConverters["Sort converters<br/>by priority"]
    SortConverters --> LoopStart["For each StreamInfo guess"]
    
    LoopStart --> ConverterLoop["For each converter<br/>in sorted order"]
    
    ConverterLoop --> CallAccepts["converter.accepts()<br/>file_stream, stream_info"]
    
    CallAccepts --> AcceptsCheck{Returns True?}
    AcceptsCheck -->|No| NextConverter["Try next converter"]
    AcceptsCheck -->|Yes| TryConvert["Try converter.convert()"]
    
    TryConvert --> ConvertResult{Success?}
    
    ConvertResult -->|Exception| CatchException["Catch exception<br/>sys.exc_info()"]
    CatchException --> TrackAttempt["failed_attempts.append(<br/>FailedConversionAttempt)"]
    TrackAttempt --> SeekReset1["file_stream.seek(cur_pos)"]
    SeekReset1 --> NextConverter
    
    ConvertResult -->|Success| Normalize["Normalize whitespace<br/>and newlines"]
    Normalize --> Return["Return<br/>DocumentConverterResult"]
    
    NextConverter --> MoreConverters{More converters?}
    MoreConverters -->|Yes| ConverterLoop
    MoreConverters -->|No| MoreGuesses{More guesses?}
    
    MoreGuesses -->|Yes| LoopStart
    MoreGuesses -->|No| CheckAttempts{failed_attempts<br/>not empty?}
    
    CheckAttempts -->|Yes| RaiseFileConversion["Raise<br/>FileConversionException<br/>with attempts list"]
    CheckAttempts -->|No| RaiseUnsupported["Raise<br/>UnsupportedFormatException"]
```

Sources: [packages/markitdown/src/markitdown/_markitdown.py:531-624]()

### FailedConversionAttempt Tracking

The `FailedConversionAttempt` class captures details about each failed conversion attempt during the loop.

**Error Data Structures**
```mermaid
classDiagram
    class FailedConversionAttempt {
        +converter: Any
        +exc_info: Optional[tuple]
        +__init__(converter, exc_info)
    }
    
    class FileConversionException {
        +attempts: Optional[List[FailedConversionAttempt]]
        +__init__(message, attempts)
    }
    
    FileConversionException --> FailedConversionAttempt : contains list of
```

The `FailedConversionAttempt` object stores:
- **`converter`**: Reference to the `DocumentConverter` instance that failed [packages/markitdown/src/markitdown/_exceptions.py:48-48]().
- **`exc_info`**: The exception information tuple from `sys.exc_info()`, containing `(type, value, traceback)` [packages/markitdown/src/markitdown/_exceptions.py:49-49]().

When a converter's `convert()` method raises an exception, the exception is caught and wrapped in a `FailedConversionAttempt` object, which is added to the `failed_attempts` list in `MarkItDown._convert()` [packages/markitdown/src/markitdown/_markitdown.py:600-605]().

Sources: [packages/markitdown/src/markitdown/_exceptions.py:42-50](), [packages/markitdown/src/markitdown/_markitdown.py:536-605]()

## Exception Types and Usage

### MissingDependencyException

Raised when a converter recognizes a file type but the required optional dependencies are not installed. This is a recoverable error—the conversion pipeline catches it and tries the next converter.

**Template Message:**
MarkItDown provides a standardized message template `MISSING_DEPENDENCY_MESSAGE` to guide users on how to install the necessary feature groups [packages/markitdown/src/markitdown/_exceptions.py:3-8]().

**Key characteristics:**
- Always provides installation instructions (e.g., `pip install markitdown[pdf]`).
- Includes the feature group name (e.g., `pdf`, `docx`, `xlsx`).
- Does not halt conversion—the next available converter in the registry is attempted.

Sources: [packages/markitdown/src/markitdown/_exceptions.py:3-32]()

### UnsupportedFormatException

Raised when no converter accepts the file, indicating the file format is not supported by any registered converter.

**When raised:**
- All converters' `accepts()` methods returned `False` or raised `NotImplementedError`.
- The `failed_attempts` list is empty [packages/markitdown/src/markitdown/_markitdown.py:621-624]().

This exception indicates that MarkItDown does not have any converter capable of handling the file format, rather than a conversion failure of a supported format.

Sources: [packages/markitdown/src/markitdown/_exceptions.py:34-39](), [packages/markitdown/src/markitdown/_markitdown.py:621-624]()

### FileConversionException

Raised when at least one converter accepted the file (via `accepts()`) but all conversion attempts (via `convert()`) failed. This exception aggregates information about all failed attempts.

**Message generation:**
When `message` is `None`, the exception automatically generates a detailed message listing all failed attempts [packages/markitdown/src/markitdown/_exceptions.py:65-75]():

```text
File conversion failed after {N} attempts:
 - {ConverterName1} threw {ExceptionType} with message: {message}
 - {ConverterName2} threw {ExceptionType} with message: {message}
```

This diagnostic output helps developers identify if a failure was due to a specific library error (e.g., `pdfplumber` failing on a specific PDF) or a general system issue.

Sources: [packages/markitdown/src/markitdown/_exceptions.py:52-77](), [packages/markitdown/src/markitdown/_markitdown.py:617-619]()

## Error Context and Stream Position Management

The conversion pipeline maintains strict invariants around file stream positioning to ensure that if one converter fails, the next converter receives the stream in its original state.

**Stream Management Sequence**
```mermaid
sequenceDiagram
    participant Pipeline as "MarkItDown._convert()"
    participant Converter as "DocumentConverter"
    participant Stream as "file_stream"
    
    Pipeline->>Stream: cur_pos = tell()
    Note over Pipeline: Save initial position
    
    Pipeline->>Converter: accepts(file_stream)
    Converter->>Stream: read(), seek(), etc.
    Converter-->>Pipeline: True/False
    
    Pipeline->>Stream: assert tell() == cur_pos
    Note over Pipeline: Verify position unchanged
    
    alt Converter accepts
        Pipeline->>Converter: convert(file_stream)
        Converter->>Stream: read(), seek(), etc.
        
        alt Success
            Converter-->>Pipeline: DocumentConverterResult
            Pipeline->>Stream: No explicit seek needed
        else Exception
            Note over Pipeline: Exception caught
            Pipeline->>Stream: seek(cur_pos)
            Note over Pipeline: Reset to initial position
        end
    end
```

**Assertions in code:**
- After `accepts()`: `assert cur_pos == file_stream.tell()` [packages/markitdown/src/markitdown/_markitdown.py:591-594]().
- Between converter iterations: `assert cur_pos == file_stream.tell()` [packages/markitdown/src/markitdown/_markitdown.py:551-553]().

If a converter fails, the stream position is explicitly reset via `file_stream.seek(cur_pos)` in the `finally` block [packages/markitdown/src/markitdown/_markitdown.py:606-607]().

Sources: [packages/markitdown/src/markitdown/_markitdown.py:544-607]()

## Exception Propagation and API Surface

All custom exceptions are exported in the public API for downstream handling.

### Public API Exports

The following exception types are available when importing from the root `markitdown` package:

```python
from markitdown import (
    MarkItDownException,
    MissingDependencyException,
    UnsupportedFormatException,
    FileConversionException,
    FailedConversionAttempt,
)
```

Sources: [packages/markitdown/src/markitdown/__init__.py:13-19](), [packages/markitdown/src/markitdown/__init__.py:21-34]()

## Exception Handling in CLI

The CLI uses the exception system to provide user-friendly error messages. The CLI relies on the exception hierarchy to distinguish between different error types and provide appropriate exit codes and stderr feedback.

Sources: [packages/markitdown/src/markitdown/_exceptions.py:11-77](), [packages/markitdown/src/markitdown/_markitdown.py:617-624]()

---

# Page: URI Handling

# URI Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_uri_utils.py](packages/markitdown/src/markitdown/_uri_utils.py)
- [packages/markitdown/tests/test_files/rlink.docx](packages/markitdown/tests/test_files/rlink.docx)
- [packages/markitdown/tests/test_module_misc.py](packages/markitdown/tests/test_module_misc.py)
- [packages/markitdown/tests/test_module_vectors.py](packages/markitdown/tests/test_module_vectors.py)

</details>



## Purpose and Scope

This document explains how MarkItDown processes Uniform Resource Identifiers (URIs) as input sources for document conversion. The system supports four URI schemes: `file://` for local files, `data:` for inline data, and `http://`/`https://` for web resources. URI handling is a key component of the conversion pipeline, enabling flexible input from various sources.

For information about how streams are processed after URI resolution, see [Stream Handling and File Detection](#2.2). For details on the overall conversion workflow, see [MarkItDown Class](#2.1).

---

## Supported URI Schemes

MarkItDown supports the following URI schemes, detected by prefix matching in the `convert()` method:

| Scheme | Description | Example | Handler Method |
|--------|-------------|---------|----------------|
| `file://` | Local file system paths | `file:///path/to/doc.pdf` | `convert_uri()` → `convert_local()` |
| `data:` | Inline data with MIME type | `data:text/plain;base64,SGVsbG8=` | `convert_uri()` → `convert_stream()` |
| `http://` | Web resources via HTTP | `http://example.com/doc.pdf` | `convert_uri()` → `convert_response()` |
| `https://` | Web resources via HTTPS | `https://example.com/doc.pdf` | `convert_uri()` → `convert_response()` |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:268-281]()

---

## URI Detection and Routing

### URI Detection Flow

```mermaid
flowchart TD
    Input["MarkItDown.convert(source: str)"]
    Input --> CheckScheme{"URI scheme?"}
    
    CheckScheme -->|"file:"| FileURI["MarkItDown.convert_uri()"]
    CheckScheme -->|"data:"| DataURI["MarkItDown.convert_uri()"]
    CheckScheme -->|"http(s):"| HttpURI["MarkItDown.convert_uri()"]
    CheckScheme -->|"No scheme"| LocalPath["MarkItDown.convert_local()"]
    
    FileURI --> ParseFile["file_uri_to_path()"]
    ParseFile --> ExtractPath["Extract netloc and path"]
    ExtractPath --> ValidateNetloc{"netloc empty or<br/>localhost?"}
    ValidateNetloc -->|"Yes"| LocalConvert["MarkItDown.convert_local(path)"]
    ValidateNetloc -->|"No"| Error1["ValueError:<br/>Unsupported netloc"]
    
    DataURI --> ParseData["parse_data_uri()"]
    ParseData --> ExtractData["Extract mimetype,<br/>attributes, bytes"]
    ExtractData --> DataStream["Convert bytes<br/>to BytesIO"]
    DataStream --> StreamConvert["MarkItDown.convert_stream()"]
    
    HttpURI --> HttpRequest["requests.Session.get()"]
    HttpRequest --> CheckStatus{"Status OK?"}
    CheckStatus -->|"Yes"| ResponseConvert["MarkItDown.convert_response()"]
    CheckStatus -->|"No"| Error2["HTTPError"]
    
    LocalPath --> LocalConvert
    LocalConvert --> Result["DocumentConverterResult"]
    StreamConvert --> Result
    ResponseConvert --> Result
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:252-300](), [packages/markitdown/src/markitdown/_markitdown.py:405-464]()

### convert_uri() Implementation

The `convert_uri()` method [packages/markitdown/src/markitdown/_markitdown.py:405-464]() serves as the central dispatcher for all URI types:

```mermaid
graph TB
    subgraph "MarkItDown.convert_uri Method"
        Entry["convert_uri(uri: str)"]
        Strip["uri.strip()"]
        
        Entry --> Strip
        Strip --> Route{"URI scheme<br/>detection"}
        
        Route -->|"file:"| FileHandler["File URI Handler"]
        Route -->|"data:"| DataHandler["Data URI Handler"]
        Route -->|"http:/https:"| HttpHandler["HTTP/HTTPS Handler"]
        Route -->|"Other"| UnsupportedError["ValueError:<br/>Unsupported URI scheme"]
        
        FileHandler --> FileUtil["file_uri_to_path(uri)"]
        FileUtil --> NetlocCheck{"Check netloc"}
        NetlocCheck -->|"Valid"| ConvertLocal["MarkItDown.convert_local(path)"]
        NetlocCheck -->|"Invalid"| NetlocError["ValueError:<br/>Non-localhost netloc"]
        
        DataHandler --> DataUtil["parse_data_uri(uri)"]
        DataUtil --> BuildStreamInfo["Build StreamInfo<br/>with mimetype, charset"]
        BuildStreamInfo --> ConvertStream["MarkItDown.convert_stream(BytesIO)"]
        
        HttpHandler --> RequestsGet["requests.Session.get(uri)"]
        RequestsGet --> RaiseStatus["response.raise_for_status()"]
        RaiseStatus --> ConvertResponse["MarkItDown.convert_response(response)"]
        
        ConvertLocal --> Result["DocumentConverterResult"]
        ConvertStream --> Result
        ConvertResponse --> Result
    end
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:405-464]()

---

## URI Parsing Utilities

### file_uri_to_path Function

The `file_uri_to_path()` utility [packages/markitdown/src/markitdown/_uri_utils.py:8-16]() converts `file://` URIs to local file system paths:

**Function Signature:**
```python
def file_uri_to_path(file_uri: str) -> Tuple[str | None, str]
```

**Return Values:**
- `netloc`: Network location (hostname) or `None` if empty [packages/markitdown/src/markitdown/_uri_utils.py:14]()
- `path`: Absolute file system path [packages/markitdown/src/markitdown/_uri_utils.py:15]()

**Processing Steps:**
1. Parse URI using `urlparse()` from `urllib.parse` [packages/markitdown/src/markitdown/_uri_utils.py:10]()
2. Validate that scheme is `"file"` [packages/markitdown/src/markitdown/_uri_utils.py:11-12]()
3. Extract netloc (network location/hostname) [packages/markitdown/src/markitdown/_uri_utils.py:14]()
4. Convert URL path to file system path using `url2pathname()` [packages/markitdown/src/markitdown/_uri_utils.py:15]()
5. Convert to absolute path using `os.path.abspath()` [packages/markitdown/src/markitdown/_uri_utils.py:15]()

**Sources:** [packages/markitdown/src/markitdown/_uri_utils.py:8-16]()

### parse_data_uri Function

The `parse_data_uri()` utility [packages/markitdown/src/markitdown/_uri_utils.py:19-52]() parses `data:` URIs according to RFC 2397:

**Function Signature:**
```python
def parse_data_uri(uri: str) -> Tuple[str | None, Dict[str, str], bytes]
```

**Return Values:**
- `mime_type`: MIME type (e.g., `"text/plain"`) or `None` [packages/markitdown/src/markitdown/_uri_utils.py:36-39]()
- `attributes`: Dictionary of key-value parameters (e.g., `{"charset": "utf-8"}`) [packages/markitdown/src/markitdown/_uri_utils.py:41-48]()
- `content`: Decoded binary content [packages/markitdown/src/markitdown/_uri_utils.py:50]()

**Data URI Format:**
```
data:[<mimetype>][;<attribute>=<value>]*[;base64],<data>
```

```mermaid
flowchart LR
    Input["data: URI string"]
    Input --> Validate{"Starts with<br/>'data:'?"}
    Validate -->|"No"| Error["ValueError:<br/>Not a data URI"]
    Validate -->|"Yes"| Split["Split on first ','"]
    Split --> CheckComma{"Comma found?"}
    CheckComma -->|"No"| Error2["ValueError:<br/>Missing separator"]
    CheckComma -->|"Yes"| ParseHeader["Parse header<br/>(after 'data:')"]
    
    ParseHeader --> SplitParts["Split on ';'"]
    SplitParts --> CheckBase64{"Last part<br/>'base64'?"}
    CheckBase64 -->|"Yes"| RemoveBase64["Remove 'base64'<br/>Set is_base64=True"]
    CheckBase64 -->|"No"| SetFlag["Set is_base64=False"]
    RemoveBase64 --> ExtractMime
    SetFlag --> ExtractMime
    
    ExtractMime["Extract MIME type<br/>(first non-empty part)"]
    ExtractMime --> ParseAttrs["Parse remaining parts<br/>as key=value pairs"]
    ParseAttrs --> DecodeData{"is_base64?"}
    DecodeData -->|"Yes"| Base64["base64.b64decode(data)"]
    DecodeData -->|"No"| URLDecode["unquote_to_bytes(data)"]
    Base64 --> Return["Return (mime_type,<br/>attributes, content)"]
    URLDecode --> Return
```

**Sources:** [packages/markitdown/src/markitdown/_uri_utils.py:19-52]()

---

## Integration with Conversion Pipeline

### File URI Processing

File URIs are processed by extracting the local path and delegating to `convert_local()`:

```mermaid
sequenceDiagram
    participant Client
    participant convert_uri
    participant file_uri_to_path
    participant convert_local
    participant StreamInfo
    
    Client->>convert_uri: "file:///path/to/doc.pdf"
    convert_uri->>file_uri_to_path: Parse URI
    file_uri_to_path-->>convert_uri: (netloc, path)
    
    alt netloc is not None and not "localhost"
        convert_uri-->>Client: ValueError: Non-localhost netloc
    else netloc is None or "localhost"
        convert_uri->>convert_local: path, stream_info, **kwargs
        convert_local->>StreamInfo: Build base_guess
        convert_local-->>Client: DocumentConverterResult
    end
```

**Key Implementation Details:**
- Netloc validation ensures only local files are accessed [packages/markitdown/src/markitdown/_markitdown.py:421-424]()
- `stream_info`, `file_extension`, and `url` parameters are forwarded to `convert_local()` [packages/markitdown/src/markitdown/_markitdown.py:425-431]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:418-431]()

### Data URI Processing

Data URIs are parsed and converted as in-memory streams:

```mermaid
graph TD
    DataURI["data:text/plain;charset=utf-8;base64,SGVsbG8="]
    DataURI --> parse_data_uri["parse_data_uri(uri)"]
    
    parse_data_uri --> Result["(mime_type='text/plain',<br/>attributes={'charset': 'utf-8'},<br/>content=b'Hello')"]
    
    Result --> BuildStreamInfo["Build StreamInfo:<br/>mimetype, charset"]
    BuildStreamInfo --> UpdateStreamInfo{"stream_info<br/>parameter provided?"}
    UpdateStreamInfo -->|"Yes"| Merge["base_guess.copy_and_update(stream_info)"]
    UpdateStreamInfo -->|"No"| UseBase["Use base_guess"]
    Merge --> ConvertStream
    UseBase --> ConvertStream
    
    ConvertStream["MarkItDown.convert_stream(<br/>io.BytesIO(content),<br/>stream_info=base_guess)"]
    ConvertStream --> Pipeline["Standard stream<br/>conversion pipeline"]
```

**Key Implementation Details:**
- MIME type and charset are extracted into `StreamInfo` [packages/markitdown/src/markitdown/_markitdown.py:436-439]()
- Content is wrapped in `io.BytesIO` for stream processing [packages/markitdown/src/markitdown/_markitdown.py:444]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:433-449]()

### HTTP/HTTPS URI Processing

Web resources are fetched using the `requests` library:

```mermaid
sequenceDiagram
    participant convert_uri
    participant requests_session
    participant convert_response
    participant Response
    
    convert_uri->>requests_session: get(uri, stream=True)
    requests_session-->>Response: Create Response object
    Response->>Response: raise_for_status()
    
    alt HTTP error status
        Response-->>convert_uri: HTTPError exception
        convert_uri-->>Client: Exception propagated
    else Status OK
        convert_uri->>convert_response: response, stream_info, **kwargs
        convert_response->>Response: Parse headers:<br/>content-type,<br/>content-disposition
        convert_response->>Response: iter_content(512 bytes)
        Response-->>convert_response: Stream chunks
        convert_response->>convert_response: Build StreamInfo from headers
        convert_response-->>convert_uri: DocumentConverterResult
    end
```

**Key Implementation Details:**
- Uses `self._requests_session` configured with Markdown-preferring Accept header [packages/markitdown/src/markitdown/_markitdown.py:109-116]()
- Streaming is enabled (`stream=True`) for efficient large file handling [packages/markitdown/src/markitdown/_markitdown.py:452]()
- HTTP status is validated immediately [packages/markitdown/src/markitdown/_markitdown.py:453]()
- Response is delegated to `convert_response()` for header parsing and conversion [packages/markitdown/src/markitdown/_markitdown.py:454-460]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:451-460]()

---

## StreamInfo Metadata Propagation

All URI types build a `StreamInfo` object to carry metadata through the conversion pipeline:

| URI Type | StreamInfo Fields Populated |
|----------|----------------------------|
| **File URI** | `local_path`, `extension`, `filename` from extracted path [packages/markitdown/src/markitdown/_markitdown.py:315-323]() |
| **Data URI** | `mimetype`, `charset` from URI header [packages/markitdown/src/markitdown/_markitdown.py:436-439]() |
| **HTTP/HTTPS URI** | `mimetype`, `charset`, `filename`, `extension`, `url` from response headers [packages/markitdown/src/markitdown/_markitdown.py:508-524]() |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:315-323](), [packages/markitdown/src/markitdown/_markitdown.py:436-441](), [packages/markitdown/src/markitdown/_markitdown.py:508-524]()

---

## Deprecated Parameters

The URI handling methods support several deprecated parameters for backward compatibility:

| Parameter | Replacement | Deprecated In |
|-----------|-------------|---------------|
| `file_extension` | `StreamInfo(extension=...)` | All URI methods |
| `url` | `StreamInfo(url=...)` | File and Data URI methods |
| `mock_url` | `StreamInfo(url=...)` | HTTP/HTTPS URI methods |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:307-309](), [packages/markitdown/src/markitdown/_markitdown.py:410-413]()

---

## Test Coverage

The URI handling system is comprehensively tested in `packages/markitdown/tests/test_module_vectors.py` and `packages/markitdown/tests/test_module_misc.py`.

### Key Test Implementations

| Test Function | Purpose | Source Line |
|---------------|---------|-------------|
| `test_data_uris` | Unit tests for `parse_data_uri` utility | [packages/markitdown/tests/test_module_misc.py:182-200]() |
| `test_convert_file_uri` | Validates `file://` URI conversion using `Path.as_uri()` | [packages/markitdown/tests/test_module_vectors.py:127-138]() |
| `test_convert_data_uri` | Validates `data:` URI with base64-encoded content | [packages/markitdown/tests/test_module_vectors.py:142-159]() |
| `test_convert_http_uri` | Validates `http://`/`https://` URI fetching (skipped in CI) | [packages/markitdown/tests/test_module_vectors.py:110-123]() |
| `test_convert_keep_data_uris` | Validates data URI preservation in output | [packages/markitdown/tests/test_module_vectors.py:163-178]() |

**Sources:** [packages/markitdown/tests/test_module_vectors.py:105-200](), [packages/markitdown/tests/test_module_misc.py:182-200]()

---

## Error Handling

### URI Validation Errors

- **Unsupported Scheme**: Raised when the URI scheme is not `file`, `data`, `http`, or `https` [packages/markitdown/src/markitdown/_markitdown.py:461-464]().
- **Non-localhost File URI**: Raised when a `file://` URI contains a network location other than empty or `localhost` [packages/markitdown/src/markitdown/_markitdown.py:421-424]().
- **Malformed Data URI**: Raised by `parse_data_uri` if the prefix is missing or if there is no comma separator [packages/markitdown/src/markitdown/_uri_utils.py:20-25]().

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:461-464](), [packages/markitdown/src/markitdown/_markitdown.py:421-424](), [packages/markitdown/src/markitdown/_uri_utils.py:20-25]()

---

# Page: Conversion System

# Conversion System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)
- [packages/markitdown/src/markitdown/converters/__init__.py](packages/markitdown/src/markitdown/converters/__init__.py)

</details>



## Purpose and Scope

The Conversion System is the core mechanism by which MarkItDown transforms various document formats into Markdown. This page provides an overview of the converter architecture, the converter registry, the priority system, and the conversion process flow.

For details on specific converter implementations, see the following child pages:
- [DocumentConverter Interface](#3.1) — The abstract base class and method contracts in `_base_converter.py`.
- [Office Document Converters](#3.2) — Handling DOCX, XLSX, XLS, and PPTX.
- [PDF Converter](#3.3) — PDF extraction with table and form support via `pdfplumber`.
- [Web Content Converters](#3.4) — HTML, RSS, Wikipedia, YouTube, and Bing SERP.
- [Media Converters](#3.5) — Image and Audio processing with metadata and transcription.
- [Specialized Converters](#3.6) — Outlook MSG, ZIP, CSV, IPYNB, and Plain Text.
- [Azure Document Intelligence Integration](#3.7) — Advanced OCR-based conversion via `DocumentIntelligenceConverter`.
- [Azure Content Understanding Integration](#3.8) — Multi-modal conversion via `ContentUnderstandingConverter`.
- [LLM Integration for Image Captioning](#3.9) — Using AI to describe visual content in `_llm_caption.py`.
- [External Tool Integration](#3.10) — Integration with `exiftool`, `ffmpeg`, and `pydub`.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:22-43](), [packages/markitdown/src/markitdown/converters/__init__.py:1-54]()

## Converter Architecture Overview

The conversion system is built around the `DocumentConverter` abstract base class, which defines a standardized interface. Each converter is responsible for handling specific file formats or content types.

### DocumentConverter Interface

The `DocumentConverter` class defines two primary methods that form the contract for all conversion logic:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `accepts(file_stream, stream_info, **kwargs)` | Determines if the converter can handle the document based on metadata. | `bool` |
| `convert(file_stream, stream_info, **kwargs)` | Performs the actual transformation into Markdown. | `DocumentConverterResult` |

For a deep dive into the interface and the `StreamInfo` metadata object, see [DocumentConverter Interface](#3.1).

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:44-106]()

### DocumentConverterResult

The `DocumentConverterResult` class encapsulates the output of a conversion operation.

**Code Entity Space: DocumentConverterResult**
```mermaid
classDiagram
    class DocumentConverterResult {
        +str markdown
        +Optional[str] title
        +str text_content
        +__init__(markdown, title=None)
    }
    note for DocumentConverterResult "Defined in _base_converter.py\ntext_content is an alias for markdown"
```

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:5-40]()

## Converter Registry and Priority System

The `MarkItDown` class maintains a registry of converters using the `ConverterRegistration` dataclass. This registry is used to orchestrate which converters are tried and in what order.

### Priority Values and Registration

The priority system ensures that specialized converters are tried before generic ones. **Lower priority values are tried first.**

- `PRIORITY_SPECIFIC_FILE_FORMAT` = 0.0: Used for formats like `.docx`, `.pdf`, `.xlsx`. [packages/markitdown/src/markitdown/_markitdown.py:55-57]()
- `PRIORITY_GENERIC_FILE_FORMAT` = 10.0: Used for catch-all converters like `PlainTextConverter`. [packages/markitdown/src/markitdown/_markitdown.py:58-60]()

**System Mapping: Registry Logic**
```mermaid
graph TD
    subgraph "Code Entities"
        MD["MarkItDown Class"]
        CR["ConverterRegistration Dataclass"]
        DC["DocumentConverter Subclasses"]
    end

    subgraph "Priority Constants"
        P0["PRIORITY_SPECIFIC_FILE_FORMAT (0.0)"]
        P10["PRIORITY_GENERIC_FILE_FORMAT (10.0)"]
    end

    MD -- "stores list of" --> CR
    CR -- "wraps" --> DC
    CR -- "assigns" --> P0
    CR -- "assigns" --> P10

    MD -- "calls register_converter()" --> CR
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:53-60](), [packages/markitdown/src/markitdown/_markitdown.py:85-91]()

### Built-in Converter Registration

The `enable_builtins()` method registers all standard converters. Later registrations are tried first if they share the same priority.

| Converter Class | Priority | Key Formats |
|-----------------|----------|-------------|
| `PlainTextConverter` | 10.0 | `.txt`, `text/*` |
| `ZipConverter` | 10.0 | `.zip` |
| `HtmlConverter` | 10.0 | `.html`, `.htm` |
| `DocxConverter` | 0.0 | `.docx` |
| `PdfConverter` | 0.0 | `.pdf` |
| `CsvConverter` | 0.0 | `.csv` |
| `ContentUnderstandingConverter` | 0.0 | Multi-modal (Images, Video, Audio) |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:141-209]()

## Conversion Process Flow

The core conversion logic resides in the `_convert()` method of the `MarkItDown` class. It uses a double-nested loop to match the best possible converter to the document.

### The Conversion Loop

1. **Sorting**: Converters are sorted by priority (lower first). [packages/markitdown/src/markitdown/_markitdown.py:537-539]()
2. **Outer Loop**: Iterates through `stream_info_guesses` (generated by Magika and other sniffers). [packages/markitdown/src/markitdown/_markitdown.py:544]()
3. **Inner Loop**: Iterates through all registered converters. [packages/markitdown/src/markitdown/_markitdown.py:546]()
4. **Validation**: Calls `converter.accepts()`. If true, calls `converter.convert()`. [packages/markitdown/src/markitdown/_markitdown.py:552-555]()
5. **Cleanup**: Resets the `file_stream` position after every attempt using `file_stream.seek(cur_pos)`. [packages/markitdown/src/markitdown/_markitdown.py:560]()

**Conversion Attempt Flow**
```mermaid
flowchart TD
    A["_convert(file_stream, guesses)"] --> B["Sort _converters by priority"]
    B --> C["Loop through StreamInfo guesses"]
    C --> D["Loop through sorted converters"]
    D --> E{"converter.accepts()?"}
    E -- "Yes" --> F["converter.convert()"]
    E -- "No" --> G["Next Converter"]
    F -- "Success" --> H["Normalize & Return Result"]
    F -- "Failure" --> I["Track FailedConversionAttempt"]
    I --> J["file_stream.seek(original_pos)"]
    J --> G
    G --> D
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:531-624]()

## Exception Handling

The system uses a specific hierarchy to report conversion failures:

- `UnsupportedFormatException`: Raised if no converter claims to accept the file after all guesses are exhausted. [packages/markitdown/src/markitdown/_markitdown.py:613-615]()
- `FileConversionException`: Raised if converters accepted the file but failed during the `convert()` phase. It aggregates `FailedConversionAttempt` objects which contain the original traceback. [packages/markitdown/src/markitdown/_markitdown.py:617-624]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:46-51](), [packages/markitdown/src/markitdown/_markitdown.py:613-624]()

---

# Page: DocumentConverter Interface

# DocumentConverter Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_base_converter.py](packages/markitdown/src/markitdown/_base_converter.py)
- [packages/markitdown/src/markitdown/converters/__init__.py](packages/markitdown/src/markitdown/converters/__init__.py)
- [packages/markitdown/src/markitdown/converters/_audio_converter.py](packages/markitdown/src/markitdown/converters/_audio_converter.py)
- [packages/markitdown/src/markitdown/converters/_exiftool.py](packages/markitdown/src/markitdown/converters/_exiftool.py)
- [packages/markitdown/src/markitdown/converters/_llm_caption.py](packages/markitdown/src/markitdown/converters/_llm_caption.py)

</details>



## Purpose and Scope

This document describes the `DocumentConverter` interface, which serves as the foundation for all format-specific converters in MarkItDown. It covers the abstract base class `DocumentConverter`, the result object `DocumentConverterResult`, and the priority-based registration system that controls converter selection order. 

For information about specific converter implementations for office documents, web content, and media files, see [Office Document Converters](#3.2), [PDF Converter](#3.3), and [Web Content Converters](#3.4). For details on the overall conversion pipeline and how converters are discovered and invoked, see [Architecture](#1.1).

---

## Interface Overview

The converter interface consists of three primary components:

| Component | Purpose | Location |
|-----------|---------|----------|
| `DocumentConverter` | Abstract base class defining the converter contract | [packages/markitdown/src/markitdown/_base_converter.py:42-106]() |
| `DocumentConverterResult` | Container for conversion output (markdown + title) | [packages/markitdown/src/markitdown/_base_converter.py:5-40]() |
| `ConverterRegistration` | Wrapper associating a converter with its priority | [packages/markitdown/src/markitdown/_markitdown.py:85-91]() |

All built-in and plugin converters inherit from `DocumentConverter` and implement its two required methods: `accepts()` for format detection and `convert()` for transformation.

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:5-106](), [packages/markitdown/src/markitdown/_markitdown.py:85-91]()

---

## DocumentConverter Abstract Class

### Class Structure

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info, **kwargs) bool
        +convert(file_stream, stream_info, **kwargs) DocumentConverterResult
    }
    
    class DocumentConverterResult {
        +markdown: str
        +title: Optional[str]
        +text_content: str
        +__str__() str
    }
    
    class StreamInfo {
        +mimetype: Optional[str]
        +extension: Optional[str]
        +charset: Optional[str]
        +filename: Optional[str]
        +url: Optional[str]
        +local_path: Optional[str]
    }
    
    class ConverterRegistration {
        +converter: DocumentConverter
        +priority: float
    }
    
    DocumentConverter --> DocumentConverterResult : "returns"
    DocumentConverter --> StreamInfo : "uses"
    ConverterRegistration --> DocumentConverter : "wraps"
```

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:5-106](), [packages/markitdown/src/markitdown/_markitdown.py:85-91](), [packages/markitdown/src/markitdown/_stream_info.py]()

---

### accepts() Method

The `accepts()` method performs fast format detection to determine if a converter can handle a given file stream.

**Method Signature:**
```python
def accepts(
    self,
    file_stream: BinaryIO,
    stream_info: StreamInfo,
    **kwargs: Any,
) -> bool
```

**Parameters:**
- `file_stream`: Binary stream supporting `seek()`, `tell()`, and `read()` [packages/markitdown/src/markitdown/_base_converter.py:73]()
- `stream_info`: Metadata container with `mimetype`, `extension`, `charset`, `filename`, `url`, and `local_path` [packages/markitdown/src/markitdown/_base_converter.py:74]()
- `**kwargs`: Additional options (e.g., `exiftool_path`, `llm_client`) [packages/markitdown/src/markitdown/_base_converter.py:75]()

**Return Value:** `True` if the converter can process the file, `False` otherwise [packages/markitdown/src/markitdown/_base_converter.py:78]()

**Implementation Requirements:**

1. **Primary detection** should use `stream_info.mimetype` or `stream_info.extension` for quick decisions [packages/markitdown/src/markitdown/_base_converter.py:53]()
2. **URL-based detection** may use `stream_info.url` for special-case converters (e.g., Wikipedia, YouTube) [packages/markitdown/src/markitdown/_base_converter.py:54-55]()
3. **Stream inspection** is permitted in rare cases (e.g., `OutlookMsgConverter`) but MUST restore stream position:
   ```python
   cur_pos = file_stream.tell() # Save the current position
   data = file_stream.read(100) # ... peek at the first 100 bytes, etc.
   file_stream.seek(cur_pos)    # Reset the position to the original position
   ```
   [packages/markitdown/src/markitdown/_base_converter.py:62-70]()

**Example Implementation:**
```python
# From AudioConverter
def accepts(self, file_stream, stream_info, **kwargs):
    mimetype = (stream_info.mimetype or "").lower()
    extension = (stream_info.extension or "").lower()

    if extension in ACCEPTED_FILE_EXTENSIONS:
        return True

    for prefix in ACCEPTED_MIME_TYPE_PREFIXES:
        if mimetype.startswith(prefix):
            return True

    return False
```
[packages/markitdown/src/markitdown/converters/_audio_converter.py:28-44]()

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:45-82](), [packages/markitdown/src/markitdown/converters/_audio_converter.py:28-44]()

---

### convert() Method

The `convert()` method performs the actual transformation from the source format to markdown.

**Method Signature:**
```python
def convert(
    self,
    file_stream: BinaryIO,
    stream_info: StreamInfo,
    **kwargs: Any,
) -> DocumentConverterResult
```

**Parameters:**
- `file_stream`: Binary stream at original position (same as passed to `accepts()`) [packages/markitdown/src/markitdown/_base_converter.py:94]()
- `stream_info`: Same metadata object from `accepts()` [packages/markitdown/src/markitdown/_base_converter.py:95]()
- `**kwargs`: Configuration options passed from `MarkItDown` instance [packages/markitdown/src/markitdown/_base_converter.py:96]()

**Return Value:** `DocumentConverterResult` containing markdown text and optional title [packages/markitdown/src/markitdown/_base_converter.py:99]()

**Common kwargs:**
| Key | Type | Description | Source |
|-----|------|-------------|--------|
| `llm_client` | Any | LLM client for image captioning | [packages/markitdown/src/markitdown/_markitdown.py:558-559]() |
| `llm_model` | str | Model name (e.g., "gpt-4o") | [packages/markitdown/src/markitdown/_markitdown.py:561-562]() |
| `llm_prompt` | str | Custom prompt for LLM operations | [packages/markitdown/src/markitdown/_markitdown.py:564-565]() |
| `exiftool_path` | str | Path to ExifTool binary | [packages/markitdown/src/markitdown/_markitdown.py:570-571]() |
| `style_map` | str | Custom style map for DOCX | [packages/markitdown/src/markitdown/_markitdown.py:567-568]() |
| `_parent_converters` | List | Converter registry for nested files | [packages/markitdown/src/markitdown/_markitdown.py:574]() |

**Exception Handling:**

The method should raise specific exceptions for error conditions:
- `MissingDependencyException`: Required library not installed (e.g., `pdfplumber` for PDFs) [packages/markitdown/src/markitdown/_base_converter.py:103]()
- `FileConversionException`: Format recognized but conversion failed [packages/markitdown/src/markitdown/_base_converter.py:102]()

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:84-106](), [packages/markitdown/src/markitdown/_markitdown.py:555-574]()

---

## DocumentConverterResult Class

This container holds the conversion output.

**Attributes:**
```python
class DocumentConverterResult:
    def __init__(self, markdown: str, *, title: Optional[str] = None):
        self.markdown = markdown
        self.title = title
```
[packages/markitdown/src/markitdown/_base_converter.py:8-25]()

**Properties:**
- `text_content`: Soft-deprecated alias for `markdown` (maintained for backward compatibility) [packages/markitdown/src/markitdown/_base_converter.py:27-30]()
- `__str__()`: Returns `markdown` content directly [packages/markitdown/src/markitdown/_base_converter.py:37-39]()

**Usage Example:**
```python
result = DocumentConverterResult(
    markdown="# Document Title\n\nContent here...",
    title="Document Title"
)
print(result)  # Prints markdown content
```

**Post-processing:** After a converter returns a result, the `MarkItDown` class normalizes whitespace:
1. Strips trailing whitespace from each line: [packages/markitdown/src/markitdown/_markitdown.py:611-613]()
2. Collapses 3+ consecutive newlines to double newlines: [packages/markitdown/src/markitdown/_markitdown.py:614]()

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:5-40](), [packages/markitdown/src/markitdown/_markitdown.py:610-615]()

---

## Priority System

### Priority Constants

Two standard priority levels control converter order:

```python
PRIORITY_SPECIFIC_FILE_FORMAT = 0.0   # Specific converters (DOCX, PDF, etc.)
PRIORITY_GENERIC_FILE_FORMAT = 10.0   # Generic converters (PlainText, HTML, ZIP)
```
[packages/markitdown/src/markitdown/_markitdown.py:53-59]()

**Lower priority values are tried first**, giving precedence to format-specific converters over generic catch-alls.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:53-59]()

---

### ConverterRegistration

```mermaid
graph LR
    subgraph "ConverterRegistration_Dataclass"
        CR["ConverterRegistration"]
        Conv["converter: DocumentConverter"]
        Prio["priority: float"]
    end
    
    CR --> Conv
    CR --> Prio
    
    subgraph "Registration_Process"
        RC["register_converter()"]
        List["self._converters: List"]
    end
    
    RC --> CR
    CR --> List
    
    subgraph "Pre-Conversion_Sort"
        Sort["sorted() by priority"]
        List --> Sort
        Sort --> Exec["Converter Execution"]
    end
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:85-91](), [packages/markitdown/src/markitdown/_markitdown.py:634-664]()

---

### Registration Method

The `register_converter()` method adds converters to the registry:

```python
def register_converter(
    self,
    converter: DocumentConverter,
    *,
    priority: float = PRIORITY_SPECIFIC_FILE_FORMAT,
) -> None
```
[packages/markitdown/src/markitdown/_markitdown.py:634-640]()

**Registration Behavior:**

1. **Insertion Order**: New converters are inserted at the **beginning** of the list [packages/markitdown/src/markitdown/_markitdown.py:662-664]()
2. **Stable Sort**: Before each conversion, converters are sorted by priority using a stable sort [packages/markitdown/src/markitdown/_markitdown.py:542]()
3. **Same-Priority Ordering**: Converters with identical priorities maintain registration order (most recent first)

**Built-in Registration Order:**

The built-ins are registered in this sequence [packages/markitdown/src/markitdown/_markitdown.py:174-219]():
1. Generic converters (priority=10.0): `PlainTextConverter`, `ZipConverter`, `HtmlConverter`
2. Specific converters (priority=0.0): RSS, Wikipedia, YouTube, BingSERP, DOCX, XLSX, XLS, PPTX, Audio, Image, Jupyter, PDF, MSG, EPUB, CSV
3. Azure Document Intelligence (priority=0.0, if configured): Registered last, so tried first among priority=0.0

**Plugin Integration:**

Plugins can register converters at any priority:
- Priority < 0: Try before all built-ins
- Priority = 0: Try alongside specific format converters
- Priority = 0-10: Try after specific converters but before generic converters
- Priority > 10: Try after generic converters (rarely useful)

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:634-664](), [packages/markitdown/src/markitdown/_markitdown.py:174-219]()

---

## Converter Selection Flow

```mermaid
sequenceDiagram
    participant Client
    participant MarkItDown
    participant StreamAnalysis as "Stream Analysis"
    participant Registry as "Converter Registry"
    participant Converter as "DocumentConverter"
    
    Client->>MarkItDown: convert(source)
    MarkItDown->>StreamAnalysis: _get_stream_info_guesses()
    StreamAnalysis-->>MarkItDown: List[StreamInfo]
    
    MarkItDown->>MarkItDown: sorted(converters, key=priority)
    
    loop For each StreamInfo guess
        loop For each sorted converter
            MarkItDown->>Converter: accepts(stream, info)
            
            alt accepts returns True
                Converter-->>MarkItDown: True
                MarkItDown->>Converter: convert(stream, info)
                
                alt Conversion succeeds
                    Converter-->>MarkItDown: DocumentConverterResult
                    MarkItDown->>MarkItDown: Normalize whitespace
                    MarkItDown-->>Client: Result
                else Conversion fails
                    Converter-->>MarkItDown: Exception
                    MarkItDown->>MarkItDown: Track FailedConversionAttempt
                end
            else accepts returns False
                Converter-->>MarkItDown: False
            end
        end
    end
    
    alt Any conversions attempted
        MarkItDown-->>Client: FileConversionException
    else No converters accepted
        MarkItDown-->>Client: UnsupportedFormatException
    end
```

**Execution Details:**

1. **Pre-Sort**: Converters are sorted by priority before each `_convert()` call [packages/markitdown/src/markitdown/_markitdown.py:542]()
2. **Stream Position**: File stream position is saved and restored after each attempt [packages/markitdown/src/markitdown/_markitdown.py:545](), [packages/markitdown/src/markitdown/_markitdown.py:607]()
3. **Double Loop**: Outer loop iterates `stream_info_guesses`, inner loop iterates sorted converters [packages/markitdown/src/markitdown/_markitdown.py:547-548]()
4. **Early Exit**: First successful conversion returns immediately [packages/markitdown/src/markitdown/_markitdown.py:609-615]()
5. **Error Tracking**: Failed attempts are collected with full exception details [packages/markitdown/src/markitdown/_markitdown.py:537](), [packages/markitdown/src/markitdown/_markitdown.py:601-605]()
6. **Final Fallback**: If no converters accept, `UnsupportedFormatException` is raised [packages/markitdown/src/markitdown/_markitdown.py:622-624]()

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:531-624]()

---

## Stream Position Contract

All converter methods MUST maintain stream position invariance:

```python
# REQUIRED pattern in accepts() and convert()
cur_pos = file_stream.tell()
try:
    # ... read from stream ...
finally:
    file_stream.seek(cur_pos)
```
[packages/markitdown/src/markitdown/_base_converter.py:68-70]()

**Verification:**

The framework includes assertions to catch violations:
- After `accepts()`: [packages/markitdown/src/markitdown/_markitdown.py:592-594]()
- Between converter attempts: [packages/markitdown/src/markitdown/_markitdown.py:551-553]()

**Rationale:**

Multiple converters may need to inspect the same stream data. Restoring position ensures each converter sees the stream from the beginning, enabling:
- Reliable format detection in `accepts()`
- Consistent conversion behavior in `convert()`
- Proper fallback when one converter fails

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:64-70](), [packages/markitdown/src/markitdown/_markitdown.py:551-553](), [packages/markitdown/src/markitdown/_markitdown.py:592-594]()

---

## Integration with External Services

Converters may leverage external services passed via kwargs:

### ExifTool Integration

Used by `ImageConverter` and `AudioConverter` for metadata extraction. The `exiftool_metadata` function runs the binary and parses JSON output.

```python
from ._exiftool import exiftool_metadata

metadata = exiftool_metadata(
    file_stream,
    exiftool_path=kwargs.get("exiftool_path")
)
```
[packages/markitdown/src/markitdown/converters/_exiftool.py:11-52](), [packages/markitdown/src/markitdown/converters/_audio_converter.py:55-57]()

---

### LLM Integration

Used by `ImageConverter` and `PptxConverter` for AI-powered image captioning via the `llm_caption` utility.

```python
from ._llm_caption import llm_caption

caption = llm_caption(
    file_stream,
    stream_info,
    client=kwargs.get("llm_client"),
    model=kwargs.get("llm_model"),
    prompt=kwargs.get("llm_prompt")
)
```
[packages/markitdown/src/markitdown/converters/_llm_caption.py:7-50]()

---

## Summary

The `DocumentConverter` interface provides a clean abstraction for format-specific conversion logic. Key design principles include:

1. **Two-phase detection**: Fast `accepts()` check before expensive `convert()` operation.
2. **Priority-based selection**: Specific converters tried before generic fallbacks.
3. **Stream position safety**: Strict invariance ensures reliable multi-converter attempts.
4. **Optional enhancements**: External services (ExifTool, LLM) passed via kwargs.
5. **Structured results**: `DocumentConverterResult` provides consistent output format.

**Sources:** [packages/markitdown/src/markitdown/_base_converter.py:1-106](), [packages/markitdown/src/markitdown/_markitdown.py:85-91](), [packages/markitdown/src/markitdown/_markitdown.py:531-664]()

---

# Page: Office Document Converters

# Office Document Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converters/_docx_converter.py](packages/markitdown/src/markitdown/converters/_docx_converter.py)
- [packages/markitdown/src/markitdown/converters/_pptx_converter.py](packages/markitdown/src/markitdown/converters/_pptx_converter.py)
- [packages/markitdown/src/markitdown/converters/_xlsx_converter.py](packages/markitdown/src/markitdown/converters/_xlsx_converter.py)
- [packages/markitdown/tests/test_files/test.pptx](packages/markitdown/tests/test_files/test.pptx)

</details>



## Purpose and Scope

This document provides an overview of the converters that handle Microsoft Office document formats within MarkItDown. These converters transform DOCX, XLSX, XLS, and PPTX files into Markdown while preserving document structure, tables, images, and other content elements.

For detailed information about specific converters, see:
- DOCX converter implementation: [DOCX Converter](#3.2.1)
- PPTX converter implementation: [PPTX Converter](#3.2.2)
- Base converter interface: [DocumentConverter Interface](#3.1)
- PDF conversion: [PDF Converter](#3.3)

This page focuses on the common patterns, architecture, and shared functionality across Office document converters.

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:31-34](), [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:36-39](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:34-37]()

## Office Converter Architecture

The Office document conversion system consists of specialized converter classes, each implementing the `DocumentConverter` interface [packages/markitdown/src/markitdown/_base_converter.py:11-13]() with format-specific parsing logic.

### Converter Class Hierarchy

The following diagram maps the Natural Language Space of "Office Conversion" to the specific Code Entities responsible for the task.

**Diagram: Office Converter Component Mapping**
```mermaid
graph TB
    subgraph "Code Entity Space: Abstract Interface"
        Base["DocumentConverter<br/>(_base_converter.py)"]
    end

    subgraph "Code Entity Space: Concrete Converters"
        DocxConv["DocxConverter<br/>(_docx_converter.py)"]
        XlsxConv["XlsxConverter<br/>(_xlsx_converter.py)"]
        XlsConv["XlsConverter<br/>(_xlsx_converter.py)"]
        PptxConv["PptxConverter<br/>(_pptx_converter.py)"]
    end
    
    Base --> DocxConv
    Base --> XlsxConv
    Base --> XlsConv
    Base --> PptxConv
    
    subgraph "External Dependencies (Library Space)"
        Mammoth["mammoth"]
        Pandas["pandas + openpyxl"]
        Xlrd["xlrd"]
        PythonPptx["python-pptx"]
    end
    
    subgraph "Shared Code Entities"
        HtmlConv["HtmlConverter<br/>(_html_converter.py)"]
        LlmCap["llm_caption()<br/>(_llm_caption.py)"]
    end
    
    DocxConv --> Mammoth
    DocxConv --> HtmlConv
    XlsxConv --> Pandas
    XlsConv --> Xlrd
    PptxConv --> PythonPptx
    PptxConv --> HtmlConv
    PptxConv --> LlmCap
```

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:31-31](), [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:36-36,98-98](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:34-34]()

## Supported File Formats

The Office converters accept files based on MIME type and file extension matching via the `accepts()` method [packages/markitdown/src/markitdown/converters/_pptx_converter.py:43-59]().

| Converter Class | File Extensions | MIME Type Prefixes | Primary Parsing Library |
|----------------|-----------------|-------------------|-----------------|
| `DocxConverter` | `.docx` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | `mammoth` |
| `XlsxConverter` | `.xlsx` | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` | `pandas`, `openpyxl` |
| `XlsConverter` | `.xls` | `application/vnd.ms-excel`, `application/excel` | `xlrd` |
| `PptxConverter` | `.pptx` | `application/vnd.openxmlformats-officedocument.presentationml` | `python-pptx` |

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:24-28](), [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:24-33](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:27-31]()

## Optional Dependency Installation

Office converters require format-specific dependencies. When a converter's dependencies are missing (detected via `ImportError`), the class stores the exception info [packages/markitdown/src/markitdown/converters/_docx_converter.py:15-21]() and raises a `MissingDependencyException` during the `convert()` call [packages/markitdown/src/markitdown/converters/_docx_converter.py:65-76]().

```python
# Installation via feature groups
pip install 'markitdown[docx]'
pip install 'markitdown[xlsx]'
pip install 'markitdown[xls]'
pip install 'markitdown[pptx]'
```

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:13-21,65-76](), [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:10-22,70-81,132-143]()

## Common Conversion Features

Office converters share patterns for extracting document elements, often leveraging `HtmlConverter` for intermediate processing.

### Content Extraction Capabilities

| Feature | DOCX | XLSX/XLS | PPTX | Implementation Details |
|---------|------|----------|------|----------------------|
| **Headings** | ✓ | ✓ | ✓ | Sheet names, slide numbers, or styles |
| **Tables** | ✓ | ✓ | ✓ | Converted to Markdown via HTML intermediate |
| **Images** | ✓ | — | ✓ | Extracted from shapes or document parts |
| **Charts** | — | — | ✓ | Extracted as Markdown tables [packages/markitdown/src/markitdown/converters/_pptx_converter.py:159-160]() |
| **Multiple Sheets**| — | ✓ | — | Each sheet becomes a H2 section [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:85-86]() |

### HTML-to-Markdown Pipeline

**Diagram: Conversion Data Flow**
```mermaid
graph LR
    subgraph "Input Processing"
        Docx["DocxConverter<br/>(mammoth.convert_to_html)"]
        Xlsx["XlsxConverter<br/>(df.to_html)"]
        Pptx["PptxConverter<br/>(_convert_table_to_markdown)"]
    end
    
    subgraph "Core Logic"
        HtmlConv["HtmlConverter.convert_string()"]
    end
    
    subgraph "Output"
        MD["Markdown Content"]
    end
    
    Docx --> HtmlConv
    Xlsx --> HtmlConv
    Pptx --> HtmlConv
    HtmlConv --> MD
```

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:80-83](), [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:87-93](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:41,156]()

## Image Handling and LLM Integration

`PptxConverter` (and in some configurations `DocxConverter`) supports advanced image handling including base64 encoding and LLM-based captioning.

### Image Processing Flow in PptxConverter

The `get_shape_content` inner function in `PptxConverter` [packages/markitdown/src/markitdown/converters/_pptx_converter.py:92-180]() manages image extraction and description.

- **LLM Captioning**: If `llm_client` and `llm_model` are provided in `kwargs`, the converter calls `llm_caption()` [packages/markitdown/src/markitdown/converters/_pptx_converter.py:120-126]().
- **Alt Text**: The converter attempts to extract existing descriptions from the OpenXML structure (`shape._element._nvXxPr.cNvPr.attrib.get("descr")`) [packages/markitdown/src/markitdown/converters/_pptx_converter.py:133]().
- **Data URIs**: If `keep_data_uris` is `True`, images are embedded as base64 strings [packages/markitdown/src/markitdown/converters/_pptx_converter.py:144-148]().

**Sources:** [packages/markitdown/src/markitdown/converters/_pptx_converter.py:95-153](), [packages/markitdown/src/markitdown/converters/_llm_caption.py:1-40]()

## Exception Handling

Converters use a standardized pattern to report missing optional dependencies, ensuring the user knows exactly which `pip install` command is required.

```python
# Standard check in convert() methods
if _dependency_exc_info is not None:
    raise MissingDependencyException(
        MISSING_DEPENDENCY_MESSAGE.format(
            converter=type(self).__name__,
            extension=".docx",
            feature="docx",
        )
    ) from _dependency_exc_info[1].with_traceback(_dependency_exc_info[2])
```

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:65-76](), [packages/markitdown/src/markitdown/converters/_xlsx_converter.py:70-81](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:68-79]()

---

# Page: DOCX Converter

# DOCX Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py](packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py)
- [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py](packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py)
- [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py](packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py)
- [packages/markitdown/src/markitdown/converters/_docx_converter.py](packages/markitdown/src/markitdown/converters/_docx_converter.py)

</details>



## Purpose and Scope

The `DocxConverter` handles the conversion of Microsoft Word DOCX files to Markdown format. This converter preserves document structure including headings, tables, and formatting. A key feature of this implementation is its specialized handling of mathematical equations, converting Office Math Markup Language (OMML) into LaTeX during a pre-processing phase.

It is part of the Office Document Converters subsystem and leverages the `mammoth` library for initial DOCX-to-HTML conversion, followed by an HTML-to-Markdown transformation via `HtmlConverter`.

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:31-34](), [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:118-131]()

## Class Architecture

The `DocxConverter` class inherits from `HtmlConverter`, utilizing its string conversion capabilities. It maintains an internal instance of `HtmlConverter` to process the intermediate HTML generated from the DOCX source.

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
    }
    
    class HtmlConverter {
        +convert_string(html_string) DocumentConverterResult
    }
    
    class DocxConverter {
        -HtmlConverter _html_converter
        +__init__()
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
    }
    
    DocumentConverter <|-- HtmlConverter
    HtmlConverter <|-- DocxConverter
    DocxConverter --> HtmlConverter : "delegates to _html_converter"
```

**Diagram: DocxConverter Class Hierarchy**

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:31-38]()

## File Acceptance Criteria

The `accepts()` method validates DOCX files based on specific MIME types and the `.docx` extension.

| Criteria Type | Values |
|--------------|--------|
| MIME Type Prefix | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` |
| File Extension | `.docx` |

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:24-28](), [packages/markitdown/src/markitdown/converters/_docx_converter.py:40-56]()

## Conversion Pipeline

The conversion process is a multi-stage pipeline that ensures complex elements like math are preserved before the final Markdown generation.

```mermaid
flowchart TD
    Input["DOCX BinaryIO"] --> PreProcess["pre_process_docx()"]
    subgraph "Pre-processing (Math Extraction)"
        PreProcess --> Unzip["Unzip DOCX in-memory"]
        Unzip --> XML["Extract document.xml, footnotes.xml, endnotes.xml"]
        XML --> OMML["_pre_process_math()"]
        OMML --> LaTeX["_convert_omath_to_latex()"]
        LaTeX --> Rezip["Re-zip into temporary DOCX stream"]
    end
    Rezip --> Mammoth["mammoth.convert_to_html()"]
    Mammoth --> HTML["HTML String"]
    HTML --> HtmlConv["_html_converter.convert_string()"]
    HtmlConv --> Result["Markdown Output"]
```

**Diagram: DOCX Technical Conversion Pipeline**

### 1. Pre-processing and Math Conversion
The `pre_process_docx` function [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:118-156]() unzips the DOCX file (which is a ZIP archive of XMLs) and targets `word/document.xml`, `word/footnotes.xml`, and `word/endnotes.xml`.

Within these files, `_pre_process_math` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:99-115]() uses BeautifulSoup to find:
- `<m:oMathPara>`: Converted to block LaTeX (`$$...$$`) via `_replace_equations` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:84-91]().
- `<m:oMath>`: Converted to inline LaTeX (`$...$`) via `_replace_equations` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:92-94]().

The actual transformation from OMML to LaTeX is handled by `_convert_omath_to_latex` [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:33-49](), which uses `oMath2Latex` [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:170-180]().

### 2. HTML Generation
The modified DOCX stream is passed to `mammoth.convert_to_html` [packages/markitdown/src/markitdown/converters/_docx_converter.py:81](). Users can provide a custom `style_map` via `kwargs` to control how Word styles are mapped to HTML tags [packages/markitdown/src/markitdown/converters/_docx_converter.py:78-81]().

### 3. Markdown Finalization
The resulting HTML is converted to Markdown using the internal `HtmlConverter` instance's `convert_string` method [packages/markitdown/src/markitdown/converters/_docx_converter.py:80-83]().

**Sources:** [packages/markitdown/src/markitdown/converter_utils/docx/pre_process.py:33-115](), [packages/markitdown/src/markitdown/converters/_docx_converter.py:78-83]()

## OMML Math Conversion Utilities

The mathematical conversion logic is adapted from the `dwml` project [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:5-7]().

### Key Components:
- **`omml.py`**: Contains the `oMath2Latex` class which iterates through OMML elements and uses `Tag2Method` [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:75-85]() to call specific handlers like `do_f` for fractions [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:248-255]() or `do_d` for delimiters [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:219-232]().
- **`latex_dict.py`**: A large mapping of Unicode characters and OMML structures to LaTeX equivalents. It includes definitions for Greek letters [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:83-115](), fractions [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:241-247](), and accents [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:16-63]().

**Sources:** [packages/markitdown/src/markitdown/converter_utils/docx/math/omml.py:1-272](), [packages/markitdown/src/markitdown/converter_utils/docx/math/latex_dict.py:1-272]()

## Dependency Management

The converter requires `mammoth`. It uses a lazy-loading pattern to prevent import errors if the dependency is missing, only raising an exception when a DOCX conversion is actually attempted.

```mermaid
flowchart TD
    Import["Module Import"] --> Try["Try 'import mammoth'"]
    Try -- "ImportError" --> StoreExc["Store sys.exc_info() in _dependency_exc_info"]
    Try -- "Success" --> Ready["Converter Ready"]
    
    ConvertCall["DocxConverter.convert() called"] --> CheckExc{"_dependency_exc_info is not None?"}
    CheckExc -- "True" --> Raise["Raise MissingDependencyException"]
    CheckExc -- "False" --> Proceed["Proceed with pre_process_docx and mammoth"]
```

**Diagram: DOCX Dependency Resolution**

**Sources:** [packages/markitdown/src/markitdown/converters/_docx_converter.py:15-21](), [packages/markitdown/src/markitdown/converters/_docx_converter.py:64-76]()

---

# Page: PPTX Converter

# PPTX Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converters/_pptx_converter.py](packages/markitdown/src/markitdown/converters/_pptx_converter.py)
- [packages/markitdown/tests/test_files/test.pptx](packages/markitdown/tests/test_files/test.pptx)

</details>



## Purpose and Scope

This document describes the `PptxConverter` class, which converts Microsoft PowerPoint (PPTX) files to Markdown format. The converter processes slides sequentially, extracting text content, tables, charts, images with optional LLM-based captions, and speaker notes. The converter preserves document structure by converting slide titles to Markdown headers, tables to Markdown table syntax, and charts to tabular representations.

For information about the parent Office Document Converters overview, see [Office Document Converters](). For details on LLM integration for image captioning used by this converter, see [LLM Integration for Image Captioning](). For the base converter interface, see [DocumentConverter Interface]().

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:34-41]()

---

## Dependencies and File Acceptance

The `PptxConverter` requires the `python-pptx` library as an optional dependency. Users must install it via the `[pptx]` feature group.

The converter accepts files based on extension and MIME type matching:

| Criterion | Accepted Values |
|-----------|----------------|
| File Extension | `.pptx` |
| MIME Type Prefix | `application/vnd.openxmlformats-officedocument.presentationml` |

If the `python-pptx` dependency is missing, the converter raises a `MissingDependencyException` with installation instructions when attempting conversion.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:17-32](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:43-59](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:68-79]()

---

## Conversion Pipeline

```mermaid
flowchart TD
    Start["convert(file_stream, stream_info)"] --> CheckDeps{"python-pptx<br/>available?"}
    CheckDeps -->|No| RaiseDep["Raise MissingDependencyException"]
    CheckDeps -->|Yes| LoadPres["pptx.Presentation(file_stream)"]
    
    LoadPres --> InitVars["Initialize:<br/>md_content = ''<br/>slide_num = 0"]
    
    InitVars --> LoopSlides{"For each slide<br/>in presentation.slides"}
    
    LoopSlides --> IncrSlide["slide_num += 1"]
    IncrSlide --> AddComment["Add comment:<br/>'Slide number: {slide_num}'"]
    
    AddComment --> GetTitle["Get slide.shapes.title"]
    
    GetTitle --> SortShapes["Sort shapes by<br/>(top, left) position"]
    
    SortShapes --> LoopShapes{"For each shape<br/>in sorted_shapes"}
    
    LoopShapes --> CheckType["get_shape_content(shape)"]
    
    CheckType --> IsPicture{"_is_picture(shape)?"}
    IsPicture -->|Yes| ProcessImage["Process image:<br/>- LLM caption (if configured)<br/>- Alt text from element<br/>- Base64 or placeholder"]
    
    IsPicture -->|No| IsTable{"_is_table(shape)?"}
    IsTable -->|Yes| ProcessTable["_convert_table_to_markdown()"]
    
    IsTable -->|No| HasChart{"shape.has_chart?"}
    HasChart -->|Yes| ProcessChart["_convert_chart_to_markdown()"]
    
    HasChart -->|No| HasText{"shape.has_text_frame?"}
    HasText -->|Yes| CheckTitle{"shape == title?"}
    CheckTitle -->|Yes| AddHeader["Add: '# ' + shape.text"]
    CheckTitle -->|No| AddText["Add: shape.text"]
    
    HasText -->|No| IsGroup{"shape.shape_type<br/>== GROUP?"}
    IsGroup -->|Yes| RecurseGroup["Recursively process<br/>sorted subshapes"]
    
    IsGroup -->|No| NextShape
    
    ProcessImage --> NextShape["Next shape"]
    ProcessTable --> NextShape
    ProcessChart --> NextShape
    AddHeader --> NextShape
    AddText --> NextShape
    RecurseGroup --> NextShape
    
    NextShape --> LoopShapes
    
    LoopShapes -->|Done| CheckNotes{"slide.has_notes_slide?"}
    CheckNotes -->|Yes| AddNotes["Add notes section:<br/>'### Notes:'<br/>+ notes_text_frame.text"]
    CheckNotes -->|No| NextSlide
    AddNotes --> NextSlide["Next slide"]
    
    NextSlide --> LoopSlides
    
    LoopSlides -->|Done| Return["Return DocumentConverterResult<br/>(markdown=md_content.strip())"]
    
    RaiseDep --> End["End"]
    Return --> End
```

**Conversion Pipeline Flow**

The diagram above illustrates the complete conversion process implemented in the `convert()` method. The process iterates through slides sequentially, sorting shapes by position (top-to-bottom, left-to-right) to preserve reading order, and dispatches each shape to specialized processing based on its type.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:61-200]()

---

## Shape Type Handling

### Pictures and Images

```mermaid
graph TB
    CheckPic["_is_picture(shape)"] --> CheckType{"shape.shape_type"}
    CheckType -->|"MSO_SHAPE_TYPE.PICTURE"| ReturnTrue1["Return True"]
    CheckType -->|"MSO_SHAPE_TYPE.PLACEHOLDER"| HasImage{"hasattr(shape, 'image')?"}
    HasImage -->|Yes| ReturnTrue2["Return True"]
    HasImage -->|No| ReturnFalse["Return False"]
    CheckType -->|Other| ReturnFalse
    
    subgraph "Image Processing (if _is_picture returns True)"
        GetBlob["shape.image.blob"] --> PrepareStream["Create io.BytesIO(blob)"]
        PrepareStream --> CheckLLM{"llm_client and<br/>llm_model<br/>provided?"}
        
        CheckLLM -->|Yes| CreateStreamInfo["StreamInfo(<br/>mimetype=shape.image.content_type,<br/>extension=from filename,<br/>filename=shape.image.filename)"]
        CreateStreamInfo --> CallCaption["llm_caption(<br/>image_stream,<br/>stream_info,<br/>client, model, prompt)"]
        CallCaption --> GetLLMDesc["llm_description"]
        
        CheckLLM -->|No| SkipLLM["llm_description = ''"]
        
        GetLLMDesc --> GetAlt["Get alt_text from<br/>shape._element._nvXxPr.cNvPr.attrib"]
        SkipLLM --> GetAlt
        
        GetAlt --> CombineAlt["Combine llm_description<br/>and alt_text"]
        CombineAlt --> CleanAlt["Clean: remove [\\r\\n\\[\\]]<br/>normalize whitespace"]
        
        CleanAlt --> CheckDataURI{"keep_data_uris<br/>option?"}
        CheckDataURI -->|True| Base64["base64.b64encode(blob)<br/>Output: data URI format"]
        CheckDataURI -->|False| Placeholder["Generate filename<br/>from shape.name<br/>Output: placeholder link"]
    end
```

**Image Handling Architecture**

The converter identifies pictures through two criteria: direct picture shapes (`MSO_SHAPE_TYPE.PICTURE`) or placeholder shapes containing images. Image processing includes optional LLM-based captioning via `llm_caption()`, alt text extraction from embedded metadata, and output formatting as either base64 data URIs or placeholder links.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:92-152](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:202-208](), [packages/markitdown/src/markitdown/converters/_llm_caption.py:7-50]()

### Tables

The converter transforms PowerPoint tables to Markdown tables using an HTML intermediary:

```mermaid
graph LR
    TableShape["shape.table"] --> BuildHTML["Build HTML table<br/>(first row as &lt;th&gt;)"]
    BuildHTML --> HTMLString["&lt;html&gt;&lt;body&gt;&lt;table&gt;...&lt;/table&gt;&lt;/body&gt;&lt;/html&gt;"]
    HTMLString --> HtmlConverter["HtmlConverter.convert_string()"]
    HtmlConverter --> MDTable["Markdown table output"]
```

**Table Conversion Process**

The `_convert_table_to_markdown()` method constructs an HTML table string, marking the first row as headers (`<th>` tags) and subsequent rows as data cells (`<td>` tags). The HTML string is then passed to `HtmlConverter.convert_string()` to produce Markdown table syntax.

| Implementation Detail | Code Location |
|----------------------|---------------|
| HTML table construction | [packages/markitdown/src/markitdown/converters/_pptx_converter.py:215-228]() |
| HTML-to-Markdown conversion | [packages/markitdown/src/markitdown/converters/_pptx_converter.py:230-233]() |
| HtmlConverter initialization | [packages/markitdown/src/markitdown/converters/_pptx_converter.py:39-41]() |

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:155-156](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:210-213](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:215-233]()

### Charts

Charts are converted to Markdown tables representing their data. The `_convert_chart_to_markdown()` method extracts:
- Chart title from `chart.chart_title.text_frame.text` (if `chart.has_title`)
- Category names from `chart.plots[0].categories`
- Series names and values from `chart.series`

Unsupported chart types (detected via `ValueError` with message "unsupported plot type") or exceptions during processing result in the placeholder text `[unsupported chart]`.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:159-160](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:235-264]()

### Text Frames

Text frames are processed based on their role:

| Shape Type | Markdown Output | Code Logic |
|-----------|----------------|------------|
| Title shape | `# {text}` | `shape == title` → prepend `"# "` |
| Other text frames | Plain text | Direct `shape.text` output |

Text content is stripped of leading whitespace for titles to ensure proper Markdown header formatting.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:163-167]()

### Group Shapes

Group shapes (`MSO_SHAPE_TYPE.GROUP`) contain nested shapes that require recursive processing. The nested `get_shape_content()` function handles group shapes by recursively processing their subshapes in position-sorted order, ensuring consistent visual-to-textual mapping.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:170-179]()

---

## Shape Sorting and Position Ordering

All shapes on each slide are sorted by position to preserve reading order. The sort key uses `(top, left)` coordinates, treating shapes without position attributes as appearing first (`float("-inf")`). This produces top-to-bottom, left-to-right traversal order.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:181-187]()

---

## Notes Slide Processing

If a slide contains speaker notes (`slide.has_notes_slide`), the converter appends a notes section. The notes text is extracted from `slide.notes_slide.notes_text_frame.text` and appended after all shape content processing completes.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:193-198]()

---

## Configuration Options

The `PptxConverter` accepts keyword arguments passed through the `**kwargs` parameter:

| Option | Type | Purpose | Default | Used In |
|--------|------|---------|---------|---------|
| `llm_client` | LLM client object | Client for image captioning | `None` | Image processing |
| `llm_model` | str | Model identifier for captioning | `None` | Image processing |
| `llm_prompt` | str | Custom prompt for captioning | `None` | Image processing |
| `keep_data_uris` | bool | Embed images as base64 data URIs | `False` | Image output format |

These options are forwarded from the `MarkItDown` class initialization parameters and enable optional LLM-based image description generation.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:102-126](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:144-152]()

---

## Class Structure and Dependencies

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info, **kwargs) bool
        +convert(file_stream, stream_info, **kwargs) DocumentConverterResult
    }
    
    class PptxConverter {
        -_html_converter: HtmlConverter
        +__init__()
        +accepts(file_stream, stream_info, **kwargs) bool
        +convert(file_stream, stream_info, **kwargs) DocumentConverterResult
        -_is_picture(shape) bool
        -_is_table(shape) bool
        -_convert_table_to_markdown(table, **kwargs) str
        -_convert_chart_to_markdown(chart) str
    }
    
    class HtmlConverter {
        +convert_string(html_string, **kwargs) DocumentConverterResult
    }
    
    class StreamInfo {
        +mimetype: str | None
        +extension: str | None
        +filename: str | None
    }
    
    class DocumentConverterResult {
        +markdown: str
        +text_content: str
    }
    
    DocumentConverter <|-- PptxConverter
    PptxConverter --> HtmlConverter: uses for table conversion
    PptxConverter ..> StreamInfo: accepts
    PptxConverter ..> DocumentConverterResult: returns
    PptxConverter ..> "python-pptx": depends on
    PptxConverter ..> llm_caption: calls for image descriptions
```

**PptxConverter Class Architecture**

The `PptxConverter` extends the abstract `DocumentConverter` interface, implementing file acceptance logic and conversion logic. It maintains an `HtmlConverter` instance for table conversion and depends on the external `python-pptx` library. The converter integrates with the LLM captioning system through the `llm_caption` function.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:1-16](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:34-41](), [packages/markitdown/src/markitdown/_base_converter.py:42-106]()

---

## Output Format

The converter produces a single Markdown string where each slide is preceded by an HTML comment indicating its number. Slide titles become level-1 Markdown headers. The output is stripped of leading/trailing whitespace before being wrapped in a `DocumentConverterResult` object.

**Sources**: [packages/markitdown/src/markitdown/converters/_pptx_converter.py:88](), [packages/markitdown/src/markitdown/converters/_pptx_converter.py:200]()

---

# Page: PDF Converter

# PDF Converter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [packages/markitdown/src/markitdown/converters/_pdf_converter.py](packages/markitdown/src/markitdown/converters/_pdf_converter.py)
- [packages/markitdown/tests/test_files/MEDRPT-2024-PAT-3847_medical_report_scan.pdf](packages/markitdown/tests/test_files/MEDRPT-2024-PAT-3847_medical_report_scan.pdf)
- [packages/markitdown/tests/test_files/RECEIPT-2024-TXN-98765_retail_purchase.pdf](packages/markitdown/tests/test_files/RECEIPT-2024-TXN-98765_retail_purchase.pdf)
- [packages/markitdown/tests/test_files/REPAIR-2022-INV-001_multipage.pdf](packages/markitdown/tests/test_files/REPAIR-2022-INV-001_multipage.pdf)
- [packages/markitdown/tests/test_files/SPARSE-2024-INV-1234_borderless_table.pdf](packages/markitdown/tests/test_files/SPARSE-2024-INV-1234_borderless_table.pdf)
- [packages/markitdown/tests/test_files/masterformat_partial_numbering.pdf](packages/markitdown/tests/test_files/masterformat_partial_numbering.pdf)
- [packages/markitdown/tests/test_pdf_masterformat.py](packages/markitdown/tests/test_pdf_masterformat.py)
- [packages/markitdown/tests/test_pdf_memory.py](packages/markitdown/tests/test_pdf_memory.py)
- [packages/markitdown/tests/test_pdf_tables.py](packages/markitdown/tests/test_pdf_tables.py)

</details>



## Purpose and Scope

The `PdfConverter` class converts PDF documents to Markdown format using a dual-strategy approach. It intelligently detects form-style PDFs with borderless tables and extracts them into structured markdown tables, while handling plain text documents with proper text spacing. The converter includes specialized support for MasterFormat-style partial numbering, adaptive column detection algorithms, and memory optimization via explicit page closing.

For Azure-based PDF extraction, see [Azure Document Intelligence Integration](#3.7). For general converter architecture, see [DocumentConverter Interface](#3.1).

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:495-587]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "PdfConverter Class"
        PdfConv["PdfConverter<br/>packages/markitdown/src/markitdown/converters/_pdf_converter.py"]
        AcceptsMethod["accepts()<br/>line 502-518"]
        ConvertMethod["convert()<br/>line 520-587"]
    end
    
    subgraph "Dependencies"
        PdfPlumber["pdfplumber<br/>Page-based extraction"]
        PdfMiner["pdfminer.high_level<br/>Text extraction fallback"]
    end
    
    subgraph "Helper Functions"
        ExtractForm["_extract_form_content_from_words()<br/>line 120-395"]
        ExtractTables["_extract_tables_from_words()<br/>line 398-493"]
        ToMarkdown["_to_markdown_table()<br/>line 78-117"]
        MergePart["_merge_partial_numbering_lines()<br/>line 14-57"]
    end
    
    subgraph "Detection Patterns"
        MimeTypes["ACCEPTED_MIME_TYPE_PREFIXES<br/>line 70-73"]
        Extensions["ACCEPTED_FILE_EXTENSIONS<br/>line 75"]
        PartialNum["PARTIAL_NUMBERING_PATTERN<br/>line 11"]
    end
    
    AcceptsMethod --> MimeTypes
    AcceptsMethod --> Extensions
    
    ConvertMethod --> PdfPlumber
    ConvertMethod --> PdfMiner
    ConvertMethod --> ExtractForm
    ConvertMethod --> MergePart
    
    ExtractForm --> ToMarkdown
    ExtractTables --> ToMarkdown
    
    ExtractForm --> PartialNum
    MergePart --> PartialNum
    
    style PdfConv fill:#e1f5ff
    style ConvertMethod fill:#fff4e1
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:1-588]()

---

## Conversion Strategy and Decision Flow

The `PdfConverter` uses a page-level classification system to determine the optimal extraction strategy for each document, while ensuring memory efficiency.

```mermaid
flowchart TD
    Start["convert() invoked<br/>line 520"] --> ReadBytes["Read PDF bytes<br/>into BytesIO<br/>line 542"]
    
    ReadBytes --> OpenPdf["Open with pdfplumber<br/>line 549"]
    
    OpenPdf --> InitCounters["Initialize counters:<br/>form_pages = 0<br/>plain_pages = 0<br/>line 545-547"]
    
    InitCounters --> LoopPages["For each page in PDF"]
    
    LoopPages --> TryForm["Call _extract_form_content_from_words(page)<br/>line 552"]
    
    TryForm --> CheckNone{"Returns None?<br/>line 555"}
    
    CheckNone -->|Yes| PlainPage["plain_pages += 1<br/>Extract with page.extract_text()<br/>line 556-560"]
    CheckNone -->|No| FormPage["form_pages += 1<br/>Add form content to chunks<br/>line 562-564"]
    
    PlainPage --> ClosePage["page.close()<br/>line 565"]
    FormPage --> ClosePage
    
    ClosePage --> LoopPages
    
    LoopPages --> CompareRatio{"plain_pages > form_pages?<br/>line 567"}
    
    CompareRatio -->|Yes| UsePdfMiner["Use pdfminer for entire document<br/>Better text spacing<br/>line 568-569"]
    CompareRatio -->|No| UseChunks["Build markdown from chunks<br/>line 572"]
    
    UsePdfMiner --> PostProcess["Post-process with<br/>_merge_partial_numbering_lines()<br/>line 585"]
    UseChunks --> PostProcess
    
    PostProcess --> Return["Return DocumentConverterResult<br/>line 587"]
    
    style CheckNone fill:#fff4e1
    style CompareRatio fill:#fff4e1
    style ClosePage fill:#f0f0f0
```

### Memory Optimization
To prevent O(n) memory growth with page count, the converter explicitly calls `page.close()` after processing each page in the `pdfplumber` loop. This frees cached word and layout data immediately rather than waiting for the document-level context manager to exit.

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:544-587](), [packages/markitdown/tests/test_pdf_memory.py:86-115]()

---

## Form Detection Algorithm

The `_extract_form_content_from_words()` function implements a sophisticated form detection algorithm that analyzes word positions to identify borderless tables and form-style layouts.

### Word Grouping and Row Analysis

```mermaid
graph TB
    Start["_extract_form_content_from_words(page)<br/>line 120"] --> ExtractWords["Extract words with position data<br/>x_tolerance=3, y_tolerance=3<br/>line 132"]
    
    ExtractWords --> GroupY["Group words by Y position<br/>y_tolerance = 5<br/>line 137-143"]
    
    GroupY --> SortY["Sort rows by Y position<br/>line 146"]
    
    SortY --> AnalyzeRows["For each row, analyze:<br/>- X positions (columns)<br/>- Line width<br/>- Combined text<br/>line 150-189"]
    
    AnalyzeRows --> ClassifyRow["Classify row type:<br/>- is_paragraph (width > 55% page, len > 60)<br/>- has_partial_numbering (.1, .2 pattern)<br/>- num_columns (distinct x groups)<br/>line 169-189"]
    
    ClassifyRow --> CheckTable{"Enough table-like rows?<br/>3+ columns, not paragraphs<br/>line 194-199"}
    
    CheckTable -->|No| ReturnNone["Return None<br/>(not form-style)<br/>line 199"]
    CheckTable -->|Yes| ComputeColumns["Compute global column structure"]
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:120-199]()

### Adaptive Column Detection

The converter uses statistical analysis of horizontal gaps to determine optimal column boundaries, allowing it to handle various layouts without hardcoded thresholds.

| Step | Algorithm | Code Location |
|------|-----------|---------------|
| **Gap Collection** | Calculate gaps between consecutive x-positions (> 5px) | [line 205-209]() |
| **Tolerance Calculation** | Use 70th percentile of gaps as clustering threshold | [line 213-216]() |
| **Clamping** | Clamp tolerance to [25, 50] range | [line 219]() |
| **Column Clustering** | Group x-positions within adaptive tolerance | [line 225-228]() |

```python
# Implementation detail from line 213-219
if gaps and len(gaps) >= 3:
    sorted_gaps = sorted(gaps)
    percentile_70_idx = int(len(sorted_gaps) * 0.70)
    adaptive_tolerance = sorted_gaps[percentile_70_idx]
    adaptive_tolerance = max(25, min(50, adaptive_tolerance))
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:202-229]()

### Form Validation Heuristics

The algorithm applies multiple validation checks to avoid misinterpreting text layouts (like multi-column prose) as tables:

```mermaid
graph LR
    GlobalCols["Global Column<br/>Boundaries"] --> CheckWidth{"avg_col_width < 30px?<br/>line 237"}
    
    CheckWidth -->|Yes| RejectDense["Reject: Likely dense text<br/>line 238"]
    CheckWidth -->|No| CheckDensity{"columns_per_inch > 10?<br/>line 245"}
    
    CheckDensity -->|Yes| RejectHigh["Reject: Too high density<br/>line 246"]
    CheckDensity -->|No| CheckMax{"num_cols > adaptive_max?<br/>line 253"}
    
    CheckMax -->|Yes| RejectMany["Reject: Too many columns<br/>line 254"]
    CheckMax -->|No| Accept["Accept as form-style<br/>Proceed to table extraction"]
    
    style RejectDense fill:#ffebee
    style RejectHigh fill:#ffebee
    style RejectMany fill:#ffebee
    style Accept fill:#e8f5e9
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:230-257]()

---

## Table Extraction and Markdown Generation

### Row Classification

Once global columns are established, each row is classified as a table row or plain text:

```mermaid
flowchart TD
    Row["For each row_info"] --> IsPara{"is_paragraph?<br/>line 262"}
    
    IsPara -->|Yes| NotTable["is_table_row = False<br/>line 263"]
    IsPara -->|No| HasPartial{"has_partial_numbering?<br/>line 267"}
    
    HasPartial -->|Yes| NotTableList["is_table_row = False<br/>(list item, not table)<br/>line 268"]
    HasPartial -->|No| CountAlign["Count aligned columns:<br/>Check word x0 against global columns<br/>tolerance = 40px<br/>line 272-278"]
    
    CountAlign --> CheckAlign{"aligned_columns >= 2?<br/>line 281"}
    
    CheckAlign -->|Yes| IsTable["is_table_row = True<br/>line 281"]
    CheckAlign -->|No| IsNotTable["is_table_row = False"]
    
    style IsTable fill:#e8f5e9
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:260-281]()

### Table Region Detection and Formatting

The converter groups consecutive table rows into regions and formats them as markdown tables:

| Phase | Implementation | Code Location |
|-------|----------------|---------------|
| **Find Regions** | Identify consecutive table rows | [line 284-294]() |
| **Validate Coverage** | Require 20%+ rows to be table rows | [line 297-299]() |
| **Extract Cells** | Map words to columns using boundary ranges | [line 306-321]() |
| **Calculate Widths** | Determine column widths for alignment | [line 344-349]() |
| **Format Header** | Generate pipe-separated header with padding | [line 352-360]() |
| **Format Separator** | Generate dash separator row | [line 363-367]() |
| **Format Data** | Generate pipe-separated data rows | [line 370-379]() |

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:284-394]()

### Markdown Table Utility

The `_to_markdown_table()` function provides reusable table formatting:

```python
def _to_markdown_table(table: list[list[str]], include_separator: bool = True) -> str
```

**Features:**
- Normalizes `None` values to empty strings ([line 90]())
- Filters empty rows ([line 93]())
- Calculates column widths for alignment ([line 99]())
- Generates header separator row if requested ([line 108-112]())
- Left-justifies cell content for consistent formatting ([line 104]())

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:78-117]()

---

## MasterFormat Partial Numbering Support

MasterFormat is a construction specification format that uses partial numbering (e.g., `.1`, `.2`, `.10`) for list items. The converter ensures these aren't misinterpreted as table content.

### Pattern Recognition

```python
# Line 11
PARTIAL_NUMBERING_PATTERN = re.compile(r"^\.\d+$")
```

This pattern matches:
- `.1`, `.2`, `.99` ✓
- But not: `1.`, `1.2`, `.1.2`, `.a` ✗

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:11](), [packages/markitdown/tests/test_pdf_masterformat.py:17-32]()

### Detection During Extraction

During form content extraction, rows with partial numbering are marked as list items:

```mermaid
flowchart LR
    Row["Row words"] --> FirstWord["Get first word text<br/>line 175"]
    
    FirstWord --> Match{"Matches<br/>PARTIAL_NUMBERING_PATTERN?<br/>line 176"}
    
    Match -->|Yes| SetFlag["has_partial_numbering = True<br/>line 177"]
    Match -->|No| NoFlag["has_partial_numbering = False"]
    
    SetFlag --> NotTable["Later: is_table_row = False<br/>line 267-268"]
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:173-177](), [packages/markitdown/src/markitdown/converters/_pdf_converter.py:267-269]()

### Post-Processing Merge

The `_merge_partial_numbering_lines()` function handles cases where PDF extractors split partial numbering onto separate lines:

```mermaid
flowchart TD
    Start["_merge_partial_numbering_lines(text)<br/>line 14"] --> Split["Split text into lines<br/>line 29"]
    
    Split --> Loop["For each line"]
    
    Loop --> CheckPattern{"Line matches<br/>PARTIAL_NUMBERING_PATTERN?<br/>line 38"}
    
    CheckPattern -->|No| Append["Append line as-is<br/>line 54"]
    CheckPattern -->|Yes| FindNext["Find next non-empty line<br/>line 40-42"]
    
    FindNext --> HasNext{"Next line exists?<br/>line 44"}
    
    HasNext -->|Yes| Merge["Merge: 'numbering next_line'<br/>Skip to j+1<br/>line 46-48"]
    HasNext -->|No| KeepSplit["Keep line as-is<br/>line 51"]
    
    Merge --> Loop
    KeepSplit --> Loop
    Append --> Loop
    
    Loop --> Join["Join result lines<br/>line 57"]
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:14-57](), [packages/markitdown/tests/test_pdf_masterformat.py:115-146]()

---

## Dependencies and Configuration

### Required Dependencies

The `PdfConverter` requires libraries from the `[pdf]` feature group:

| Library | Purpose | Import Location |
|---------|---------|-----------------|
| `pdfplumber` | Page-based extraction with word positions | [line 65]() |
| `pdfminer` | Text extraction with proper spacing | [line 63-64]() |

**Dependency Check:**

```python
# Lines 61-67
_dependency_exc_info = None
try:
    import pdfminer
    import pdfminer.high_level
    import pdfplumber
except ImportError:
    _dependency_exc_info = sys.exc_info()
```

If dependencies are missing, `MissingDependencyException` is raised with installation instructions ([line 527-535]()).

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:60-67]()

### File Type Detection

```mermaid
graph LR
    StreamInfo["StreamInfo object"] --> CheckExt{"extension in<br/>ACCEPTED_FILE_EXTENSIONS?<br/>line 511"}
    
    CheckExt -->|Yes| Accept["Return True"]
    CheckExt -->|No| CheckMime{"mimetype starts with<br/>ACCEPTED_MIME_TYPE_PREFIXES?<br/>line 514-516"}
    
    CheckMime -->|Yes| Accept
    CheckMime -->|No| Reject["Return False<br/>line 518"]
    
    style Accept fill:#e8f5e9
    style Reject fill:#ffebee
```

**Accepted Patterns:**
- **Extensions:** `.pdf` ([line 75]())
- **MIME Types:** `application/pdf`, `application/x-pdf` ([line 70-73]())

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:70-75](), [packages/markitdown/src/markitdown/converters/_pdf_converter.py:502-518]()

---

## Error Handling and Fallbacks

The converter implements a robust fallback chain to maximize extraction success:

```mermaid
flowchart TD
    Start["Start conversion<br/>line 520"] --> TryMain["Try: pdfplumber page-by-page<br/>with form detection<br/>line 544-573"]
    
    TryMain --> MainSuccess{"Success?"}
    
    MainSuccess -->|Yes| CheckEmpty{"Result empty?<br/>line 580"}
    MainSuccess -->|No| Catch1["Except: any exception<br/>line 574"]
    
    Catch1 --> Fallback1["Fallback 1: Use pdfminer<br/>on entire document<br/>line 576-577"]
    
    CheckEmpty -->|Yes| Fallback2["Fallback 2: Use pdfminer<br/>line 581-582"]
    CheckEmpty -->|No| PostProcess["Post-process text<br/>line 585"]
    
    Fallback1 --> PostProcess
    Fallback2 --> PostProcess
    
    PostProcess --> Return["Return DocumentConverterResult<br/>line 587"]
    
    style Catch1 fill:#fff4e1
    style Fallback1 fill:#fff4e1
    style Fallback2 fill:#fff4e1
```

**Fallback Scenarios:**

1. **Exception during pdfplumber processing** → Use pdfminer ([line 574-577]())
2. **Empty result after processing** → Re-extract with pdfminer ([line 580-582]())
3. **Form detection returns None for all pages** → Plain text extraction via pdfminer is used for the whole document ([line 567-569]())

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:544-587]()

---

## Test Coverage and Examples

### Document Types Tested

| Document Type | Test File | Expected Behavior |
|---------------|-----------|-------------------|
| **Borderless Tables** | `SPARSE-2024-INV-1234_borderless_table.pdf` | Pipe-separated tables with headers |
| **Multipage Invoice** | `REPAIR-2022-INV-001_multipage.pdf` | Form-style extraction across pages |
| **Receipt** | `RECEIPT-2024-TXN-98765_retail_purchase.pdf` | Plain text, no tables |
| **MasterFormat** | `masterformat_partial_numbering.pdf` | Partial numbering merged with text |
| **Memory Stress** | N/A (Mocked) | `page.close()` called for all pages |

**Sources:** [packages/markitdown/tests/test_pdf_tables.py:97-218](), [packages/markitdown/tests/test_pdf_masterformat.py:14-172](), [packages/markitdown/tests/test_pdf_memory.py:83-108]()

---

## Code Entity Reference

### Main Classes and Functions

```mermaid
classDiagram
    class PdfConverter {
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
    }
    
    class HelperFunctions {
        +_extract_form_content_from_words(page) str|None
        +_extract_tables_from_words(page) list
        +_to_markdown_table(table, include_separator) str
        +_merge_partial_numbering_lines(text) str
    }
    
    class Constants {
        +PARTIAL_NUMBERING_PATTERN regex
        +ACCEPTED_MIME_TYPE_PREFIXES list
        +ACCEPTED_FILE_EXTENSIONS list
    }
    
    PdfConverter ..> HelperFunctions : uses
    PdfConverter ..> Constants : uses
    HelperFunctions ..> Constants : uses
```

**Sources:** [packages/markitdown/src/markitdown/converters/_pdf_converter.py:1-588]()

---

# Page: Web Content Converters

# Web Content Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converters/_bing_serp_converter.py](packages/markitdown/src/markitdown/converters/_bing_serp_converter.py)
- [packages/markitdown/src/markitdown/converters/_epub_converter.py](packages/markitdown/src/markitdown/converters/_epub_converter.py)
- [packages/markitdown/src/markitdown/converters/_html_converter.py](packages/markitdown/src/markitdown/converters/_html_converter.py)
- [packages/markitdown/src/markitdown/converters/_markdownify.py](packages/markitdown/src/markitdown/converters/_markdownify.py)
- [packages/markitdown/src/markitdown/converters/_rss_converter.py](packages/markitdown/src/markitdown/converters/_rss_converter.py)
- [packages/markitdown/src/markitdown/converters/_transcribe_audio.py](packages/markitdown/src/markitdown/converters/_transcribe_audio.py)
- [packages/markitdown/src/markitdown/converters/_wikipedia_converter.py](packages/markitdown/src/markitdown/converters/_wikipedia_converter.py)
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py](packages/markitdown/src/markitdown/converters/_youtube_converter.py)

</details>



This document covers the converters that process web-based content formats in MarkItDown. These converters handle HTML pages, RSS/Atom feeds, EPUB books, Wikipedia articles, YouTube videos, and Bing search results, transforming them into Markdown. All web content converters leverage BeautifulSoup for HTML parsing and a customized version of the `markdownify` library for HTML-to-Markdown conversion.

For PDF documents, see [PDF Converter](#3.3). For media files (images, audio), see [Media Converters](#3.5). For the base converter interface, see [DocumentConverter Interface](#3.1).

## Overview

MarkItDown includes several specialized web content converters:

| Converter | File Path | Accepted Formats | Dependencies |
|-----------|-----------|------------------|--------------|
| `HtmlConverter` | `converters/_html_converter.py` | `.html`, `.htm`, `text/html`, `application/xhtml` | BeautifulSoup |
| `RssConverter` | `converters/_rss_converter.py` | `.rss`, `.atom`, `.xml` (if RSS/Atom), RSS/Atom MIME types | defusedxml, BeautifulSoup |
| `YouTubeConverter` | `converters/_youtube_converter.py` | YouTube URLs (`https://www.youtube.com/watch?`) | BeautifulSoup, youtube-transcript-api (optional) |
| `EpubConverter` | `converters/_epub_converter.py` | `.epub`, `application/epub+zip` | zipfile, defusedxml, HtmlConverter |
| `WikipediaConverter` | `converters/_wikipedia_converter.py` | Wikipedia URLs (`*.wikipedia.org/`) | BeautifulSoup |
| `BingSerpConverter` | `converters/_bing_serp_converter.py` | Bing Search URLs (`bing.com/search?q=`) | BeautifulSoup |

All converters extend the `DocumentConverter` base class and produce `DocumentConverterResult` objects containing Markdown output.

**Sources:** 
- [packages/markitdown/src/markitdown/converters/_html_converter.py:21-22]()
- [packages/markitdown/src/markitdown/converters/_rss_converter.py:29-30]()
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py:37-38]()
- [packages/markitdown/src/markitdown/converters/_epub_converter.py:26-29]()
- [packages/markitdown/src/markitdown/converters/_wikipedia_converter.py:20-21]()
- [packages/markitdown/src/markitdown/converters/_bing_serp_converter.py:23-27]()

## Converter Selection and Priority

The following diagram illustrates the selection logic within the `accepts()` methods of various web converters.

Title: Web Converter Acceptance Logic
```mermaid
flowchart TD
    Input["Web Content Input<br/>(URL, HTML, RSS, EPUB)"]
    
    Input --> StreamInfo["StreamInfo<br/>with mimetype, extension, url"]
    
    StreamInfo --> YT_Check{"YouTubeConverter.accepts()"}
    YT_Check -->|"URL starts with<br/>youtube.com/watch?"| YT["YouTubeConverter"]
    YT_Check -->|No| Wiki_Check
    
    Wiki_Check{"WikipediaConverter.accepts()"}
    Wiki_Check -->|"URL matches<br/>wikipedia.org"| Wiki["WikipediaConverter"]
    Wiki_Check -->|No| Bing_Check
    
    Bing_Check{"BingSerpConverter.accepts()"}
    Bing_Check -->|"URL matches<br/>bing.com/search"| Bing["BingSerpConverter"]
    Bing_Check -->|No| RSS_Check
    
    RSS_Check{"RssConverter.accepts()"}
    RSS_Check -->|".rss, .atom<br/>or RSS/Atom mimetype"| RSS["RssConverter"]
    RSS_Check -->|".xml mimetype<br/>check content"| RSS_Parse["_check_xml()<br/>parse and inspect"]
    RSS_Parse -->|"Contains feed/rss tags"| RSS
    RSS_Parse -->|"Not RSS/Atom"| EPUB_Check
    RSS_Check -->|No| EPUB_Check
    
    EPUB_Check{"EpubConverter.accepts()"}
    EPUB_Check -->|".epub or<br/>epub mimetype"| EPUB["EpubConverter"]
    EPUB_Check -->|No| HTML_Check
    
    HTML_Check{"HtmlConverter.accepts()"}
    HTML_Check -->|".html, .htm or<br/>text/html mimetype"| HTML["HtmlConverter"]
    HTML_Check -->|No| NotAccepted["No converter accepts"]
    
    YT --> Convert["convert() method"]
    Wiki --> Convert
    Bing --> Convert
    RSS --> Convert
    EPUB --> Convert
    HTML --> Convert
```

**Sources:**
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py:40-68]()
- [packages/markitdown/src/markitdown/converters/_wikipedia_converter.py:23-49]()
- [packages/markitdown/src/markitdown/converters/_bing_serp_converter.py:29-55]()
- [packages/markitdown/src/markitdown/converters/_rss_converter.py:36-61]()
- [packages/markitdown/src/markitdown/converters/_epub_converter.py:35-51]()
- [packages/markitdown/src/markitdown/converters/_html_converter.py:23-40]()

## HTML Converter

### HtmlConverter Class

The `HtmlConverter` class ([packages/markitdown/src/markitdown/converters/_html_converter.py:21-91]()) is the foundational web content converter. It accepts HTML content identified by MIME type or file extension and converts it to Markdown using BeautifulSoup and `_CustomMarkdownify`.

**Acceptance Criteria** ([_html_converter.py:23-40]()):
- File extensions: `.html`, `.htm`
- MIME types: `text/html`, `application/xhtml`

**Conversion Process** ([_html_converter.py:42-91]()):

The converter parses the HTML stream using BeautifulSoup with the charset from `StreamInfo` (defaulting to UTF-8) ([_html_converter.py:53-54]()). It removes `<script>` and `<style>` tags ([_html_converter.py:57-58]()) and extracts the `<body>` element if present ([_html_converter.py:61]()). The final conversion is handled by `_CustomMarkdownify`. 

If a `RecursionError` occurs (common in deeply nested HTML), the converter falls back to iterative plain-text extraction via `BeautifulSoup.get_text()` unless the `strict` parameter is set to `True` ([_html_converter.py:68-81]()).

**Convenience Method:**

`HtmlConverter.convert_string()` ([_html_converter.py:93-110]()) provides a convenience method for converting HTML strings directly, which is used internally by other converters like `EpubConverter` ([_epub_converter.py:108-115]()).

**Sources:**
- [packages/markitdown/src/markitdown/converters/_html_converter.py:21-110]()

## RSS and Atom Feed Converter

### RssConverter Class

The `RssConverter` class ([packages/markitdown/src/markitdown/converters/_rss_converter.py:29-192]()) handles RSS 2.0 and Atom feed formats. It parses XML feed structures and converts them to hierarchical Markdown documents.

**Acceptance Criteria:**

The converter uses a two-tier strategy:
1. **Precise Indicators** ([_rss_converter.py:10-17]()): `.rss`, `.atom` extensions or specific RSS/Atom MIME types.
2. **Candidate Indicators with Content Inspection** ([_rss_converter.py:19-26]()): `.xml` files or generic XML MIME types. For these, `_check_xml()` ([_rss_converter.py:63-72]()) parses the XML to find `<rss>` or `<feed>` tags.

### Feed Type Detection and Parsing

The `_feed_type()` method ([_rss_converter.py:74-82]()) distinguishes between RSS and Atom. RSS feeds are parsed via `_parse_rss_type()` ([_rss_converter.py:133-168]()) which extracts `<channel>` metadata and `<item>` entries. Atom feeds are parsed via `_parse_atom_type()` ([_rss_converter.py:101-131]()) which extracts `<feed>` metadata and `<entry>` elements.

HTML-styled content within feed items is converted to Markdown using `_CustomMarkdownify` via the `_parse_content()` helper ([_rss_converter.py:170-177]()).

**Sources:**
- [packages/markitdown/src/markitdown/converters/_rss_converter.py:29-192]()

## YouTube Converter

### YouTubeConverter Class

The `YouTubeConverter` class ([packages/markitdown/src/markitdown/converters/_youtube_converter.py:37-239]()) extracts video title, description, and transcript from YouTube watch pages.

**Acceptance Criteria** ([_youtube_converter.py:40-68]()):
It accepts URLs starting with `https://www.youtube.com/watch?`.

**Metadata and Transcript Extraction:**
- **Metadata**: Reads `<meta>` tags ([_youtube_converter.py:80-96]()) and searches `ytInitialData` in scripts ([_youtube_converter.py:99-116]()) for the description.
- **Transcript**: If `youtube_transcript_api` is installed, it fetches the transcript using the video ID ([_youtube_converter.py:147-189]()). It supports retry logic ([_youtube_converter.py:164-170]()) and automatic translation ([_youtube_converter.py:182-187]()).

**Sources:**
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py:37-239]()

## Specialized Web Converters

### WikipediaConverter

The `WikipediaConverter` ([packages/markitdown/src/markitdown/converters/_wikipedia_converter.py:20-88]()) provides cleaner output for Wikipedia pages by isolating the main document content.
- **Acceptance**: Matches URLs like `https://en.wikipedia.org/wiki/...` ([_wikipedia_converter.py:37-39]()).
- **Extraction**: It specifically targets the `div` with ID `mw-content-text` ([_wikipedia_converter.py:66]()) and the page title from `span.mw-page-title-main` ([_wikipedia_converter.py:67]()).

### BingSerpConverter

The `BingSerpConverter` ([packages/markitdown/src/markitdown/converters/_bing_serp_converter.py:23-121]()) extracts organic search results from Bing Search Engine Results Pages (SERPs).
- **Acceptance**: Matches URLs starting with `https://www.bing.com/search?q=` ([_bing_serp_converter.py:43-45]()).
- **Processing**: It targets elements with class `b_algo` ([_bing_serp_converter.py:83]()).
- **URL Rewriting**: It decodes redirect URLs found in the `u` parameter of links, which are base64-encoded ([_bing_serp_converter.py:88-106]()).

**Sources:**
- [packages/markitdown/src/markitdown/converters/_wikipedia_converter.py:20-88]()
- [packages/markitdown/src/markitdown/converters/_bing_serp_converter.py:23-121]()

## EPUB Converter

### EpubConverter Class

The `EpubConverter` class ([packages/markitdown/src/markitdown/converters/_epub_converter.py:26-147]()) processes EPUB files by extracting their internal HTML structure.

**Conversion Process** ([_epub_converter.py:53-131]()):
1. **Metadata**: Parses `content.opf` ([_epub_converter.py:69]()) to extract Dublin Core metadata (title, authors, etc.) using `minidom`.
2. **Spine**: Identifies the reading order of files from the `<spine>` element and its `<itemref>` children ([_epub_converter.py:87-88]()).
3. **Sequential Conversion**: Iterates through the spine files and uses an internal `HtmlConverter` instance to convert each XHTML/HTML file to Markdown ([_epub_converter.py:102-116]()).

**Sources:**
- [packages/markitdown/src/markitdown/converters/_epub_converter.py:26-147]()

## Custom Markdownify Integration

### _CustomMarkdownify Class

The `_CustomMarkdownify` class ([packages/markitdown/src/markitdown/converters/_markdownify.py:8-127]()) extends `markdownify.MarkdownConverter` to enforce specific formatting rules for MarkItDown.

**Key Customizations:**
- **Heading Style**: Forced to ATX style (`#`, `##`) by default ([_markdownify.py:19]()).
- **Link Safety**: Filters out non-HTTP/HTTPS/File schemes and removes JavaScript hyperlinks ([_markdownify.py:46-66]()).
- **Image Handling**: Truncates large `data:` URIs in `<img>` tags to prevent Markdown bloat ([_markdownify.py:107-108]()).
- **Input Elements**: Converts `<input type="checkbox">` to `[ ]` or `[x]` ([_markdownify.py:112-123]()).

**Sources:**
- [packages/markitdown/src/markitdown/converters/_markdownify.py:8-127]()

## Integration with Core System

Title: Mapping Web Concepts to Code Entities
```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        WebPage["Web Page Content"]
        SearchRes["Search Results"]
        VideoMeta["Video Transcripts"]
        Feed["RSS/Atom Feed"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MD["MarkItDown Class"]
        HC["HtmlConverter"]
        WC["WikipediaConverter"]
        BC["BingSerpConverter"]
        YC["YouTubeConverter"]
        RC["RssConverter"]
        CMD["_CustomMarkdownify"]
    end

    WebPage --> MD
    MD -- "selects" --> HC
    MD -- "selects" --> WC
    MD -- "selects" --> BC
    MD -- "selects" --> YC
    MD -- "selects" --> RC

    HC -- "uses" --> CMD
    WC -- "uses" --> CMD
    BC -- "uses" --> CMD
    RC -- "uses" --> CMD
    YC -- "delegates to" --> HC
    
    CMD -- "produces" --> Markdown["DocumentConverterResult"]
```

**Sources:**
- [packages/markitdown/src/markitdown/converters/_html_converter.py:21-47]()
- [packages/markitdown/src/markitdown/converters/_wikipedia_converter.py:20-56]()
- [packages/markitdown/src/markitdown/converters/_bing_serp_converter.py:23-62]()
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py:37-75]()
- [packages/markitdown/src/markitdown/converters/_rss_converter.py:29-89]()

---

# Page: Media Converters

# Media Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_base_converter.py](packages/markitdown/src/markitdown/_base_converter.py)
- [packages/markitdown/src/markitdown/converters/_audio_converter.py](packages/markitdown/src/markitdown/converters/_audio_converter.py)
- [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py](packages/markitdown/src/markitdown/converters/_doc_intel_converter.py)
- [packages/markitdown/src/markitdown/converters/_exiftool.py](packages/markitdown/src/markitdown/converters/_exiftool.py)
- [packages/markitdown/src/markitdown/converters/_image_converter.py](packages/markitdown/src/markitdown/converters/_image_converter.py)
- [packages/markitdown/src/markitdown/converters/_llm_caption.py](packages/markitdown/src/markitdown/converters/_llm_caption.py)
- [packages/markitdown/src/markitdown/converters/_plain_text_converter.py](packages/markitdown/src/markitdown/converters/_plain_text_converter.py)
- [packages/markitdown/src/markitdown/converters/_transcribe_audio.py](packages/markitdown/src/markitdown/converters/_transcribe_audio.py)
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py](packages/markitdown/src/markitdown/converters/_youtube_converter.py)
- [packages/markitdown/tests/test_docintel_html.py](packages/markitdown/tests/test_docintel_html.py)

</details>



This page documents MarkItDown's media converters for processing image and audio files. The `ImageConverter` handles JPEG and PNG images by extracting metadata and generating descriptions, while the `AudioConverter` provides speech-to-text functionality for common audio formats.

For web-based media including YouTube videos, see [Web Content Converters](#3.4). For detailed information on LLM integration for image captioning, see [LLM Integration for Image Captioning](#3.9). For configuration of external tools like exiftool and SpeechRecognition, see [External Tool Integration](#3.10).

**Sources:** [packages/markitdown/src/markitdown/converters/_image_converter.py:16-19](), [packages/markitdown/src/markitdown/converters/_audio_converter.py:23-26]()

## ImageConverter Overview

The `ImageConverter` class processes image files by extracting metadata and generating textual descriptions. It accepts JPEG and PNG formats and produces markdown output containing metadata fields and optional AI-generated descriptions via the `llm_caption()` utility.

**Accepted Formats:**
| MIME Types | File Extensions | Processing Capabilities |
|------------|-----------------|------------------------|
| `image/jpeg` | `.jpg`, `.jpeg` | Metadata extraction, LLM description |
| `image/png` | `.png` | Metadata extraction, LLM description |

The converter operates in two stages: metadata extraction using `exiftool` (if available) and description generation using an LLM client (if configured).

**Sources:** [packages/markitdown/src/markitdown/converters/_image_converter.py:8-37]()

## ImageConverter Processing Pipeline

```mermaid
flowchart TD
    Input["Input Image<br/>(JPEG/PNG)"] --> Accepts["ImageConverter.accepts()<br/>Check MIME type<br/>and extension"]
    
    Accepts -->|"Yes"| Convert["ImageConverter.convert()"]
    Accepts -->|"No"| Reject["Reject"]
    
    Convert --> ExifCheck{"exiftool_path<br/>configured?"}
    
    ExifCheck -->|"Yes"| ExifTool["exiftool_metadata()<br/>Extract metadata"]
    ExifCheck -->|"No"| LLMCheck
    
    ExifTool --> MetadataFields["Extract fields:<br/>ImageSize, Title,<br/>Caption, Description,<br/>Keywords, Artist,<br/>DateTimeOriginal, etc."]
    
    MetadataFields --> LLMCheck{"llm_client and<br/>llm_model<br/>configured?"}
    
    LLMCheck -->|"Yes"| LLMCaption["llm_caption()<br/>Generate description"]
    LLMCheck -->|"No"| BuildMarkdown
    
    LLMCaption --> AddDescription["Add Description<br/>section to markdown"]
    
    AddDescription --> BuildMarkdown["Build final<br/>markdown content"]
    ExifCheck -->|"No"| BuildMarkdown
    
    BuildMarkdown --> Result["DocumentConverterResult"]
```

**Diagram:** `ImageConverter` processing flow showing metadata extraction and LLM captioning stages.

**Sources:** [packages/markitdown/src/markitdown/converters/_image_converter.py:39-85](), [packages/markitdown/src/markitdown/converters/_llm_caption.py:7-51]()

## AudioConverter and Transcription

The `AudioConverter` class handles audio and video files containing speech. It combines metadata extraction with automated transcription.

**Accepted Formats:**
| MIME Types | File Extensions | Processing Capabilities |
|------------|-----------------|------------------------|
| `audio/x-wav` | `.wav` | Metadata, Transcription |
| `audio/mpeg` | `.mp3` | Metadata, Transcription |
| `video/mp4` | `.mp4`, `.m4a` | Metadata, Transcription |

### Audio Transcription Utility

The `transcribe_audio()` function in `_transcribe_audio.py` provides the core speech-to-text logic using the `SpeechRecognition` library. It supports direct processing of `wav`, `aiff`, and `flac` files, while `mp3` and `mp4` are transcoded to `wav` using `pydub` before recognition [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:34-43]().

```mermaid
flowchart TD
    Input["Audio file_stream<br/>+ audio_format"] --> DepCheck{"Dependencies<br/>installed?"}
    
    DepCheck -->|"No"| MissingDep["Raise<br/>MissingDependencyException"]
    DepCheck -->|"Yes"| FormatCheck{"audio_format<br/>type?"}
    
    FormatCheck -->|"wav, aiff, flac"| DirectUse["Use file_stream<br/>directly"]
    FormatCheck -->|"mp3, mp4"| Convert["pydub.AudioSegment<br/>.from_file()"]
    FormatCheck -->|"Other"| ValueError["Raise ValueError"]
    
    Convert --> Export["Export to WAV<br/>format in BytesIO"]
    Export --> AudioSource
    DirectUse --> AudioSource["audio_source"]
    
    AudioSource --> Recognizer["sr.Recognizer()"]
    Recognizer --> AudioFile["sr.AudioFile(source)"]
    AudioFile --> Record["recognizer.record(source)"]
    Record --> Recognize["recognizer.recognize_google(audio)"]
    
    Recognize --> Return["Return transcript"]
```

**Diagram:** `transcribe_audio()` utility logic flow.

**Sources:** [packages/markitdown/src/markitdown/converters/_audio_converter.py:23-101](), [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:23-50]()

## Metadata Extraction (ExifTool)

The `exiftool_metadata()` function in `_exiftool.py` is used by both `ImageConverter` and `AudioConverter` to extract embedded tags. It invokes the `exiftool` binary via `subprocess.run` and parses the JSON output.

**Security & Versioning:**
The utility checks the version of `exiftool` and raises a `RuntimeError` if it is older than `12.24`, protecting against `CVE-2021-22204` [packages/markitdown/src/markitdown/converters/_exiftool.py:21-34]().

**Implementation Details:**
- The file stream position is saved and restored using `tell()` and `seek()` to ensure non-destructive reading [packages/markitdown/src/markitdown/converters/_exiftool.py:39-52]().
- Metadata is requested in JSON format using the `-json` flag [packages/markitdown/src/markitdown/converters/_exiftool.py:42]().

**Sources:** [packages/markitdown/src/markitdown/converters/_exiftool.py:11-53]()

## LLM Integration for Images

The `llm_caption()` utility function enables multi-modal description generation.

1. **Base64 Encoding:** The image stream is converted to a base64 string and wrapped in a data URI [packages/markitdown/src/markitdown/converters/_llm_caption.py:20-30]().
2. **OpenAI Compatibility:** It constructs a message payload following the OpenAI chat completion schema, including an `image_url` block [packages/markitdown/src/markitdown/converters/_llm_caption.py:33-46]().
3. **Execution:** It calls `client.chat.completions.create()` using the provided `llm_client` and `llm_model` [packages/markitdown/src/markitdown/converters/_llm_caption.py:49]().

**Sources:** [packages/markitdown/src/markitdown/converters/_llm_caption.py:7-51]()

## Media Converter Code Entities

```mermaid
graph TB
    subgraph "Converters"
        IC["ImageConverter<br/>_image_converter.py"]
        AC["AudioConverter<br/>_audio_converter.py"]
    end
    
    subgraph "Utilities"
        EXIF["exiftool_metadata()<br/>_exiftool.py"]
        LLM["llm_caption()<br/>_llm_caption.py"]
        TRANS["transcribe_audio()<br/>_transcribe_audio.py"]
    end
    
    IC --> EXIF
    IC --> LLM
    AC --> EXIF
    AC --> TRANS
    
    TRANS -.-> SR["speech_recognition"]
    TRANS -.-> PD["pydub"]
    EXIF -.-> ET["exiftool (binary)"]
```

**Diagram:** Association between converter classes and their supporting utility functions and external dependencies.

**Sources:** [packages/markitdown/src/markitdown/converters/_image_converter.py:4-6](), [packages/markitdown/src/markitdown/converters/_audio_converter.py:3-5](), [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:16-17]()

## Dependency Management

Media converters use a deferred dependency model. If optional libraries (like `pydub` or `speech_recognition`) are missing, the module captures the error and only raises it when the specific functionality is invoked.

- **Audio:** `_dependency_exc_info` stores the `sys.exc_info()` if imports fail [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:8-20]().
- **Exceptions:** A `MissingDependencyException` is raised during `transcribe_audio()` if the required packages are not found [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:25-32]().

**Sources:** [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:8-32]()

---

# Page: Specialized Converters

# Specialized Converters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [packages/markitdown/src/markitdown/converters/_csv_converter.py](packages/markitdown/src/markitdown/converters/_csv_converter.py)
- [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py](packages/markitdown/src/markitdown/converters/_doc_intel_converter.py)
- [packages/markitdown/src/markitdown/converters/_image_converter.py](packages/markitdown/src/markitdown/converters/_image_converter.py)
- [packages/markitdown/src/markitdown/converters/_ipynb_converter.py](packages/markitdown/src/markitdown/converters/_ipynb_converter.py)
- [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py](packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py)
- [packages/markitdown/src/markitdown/converters/_plain_text_converter.py](packages/markitdown/src/markitdown/converters/_plain_text_converter.py)
- [packages/markitdown/src/markitdown/converters/_zip_converter.py](packages/markitdown/src/markitdown/converters/_zip_converter.py)
- [packages/markitdown/tests/_test_vectors.py](packages/markitdown/tests/_test_vectors.py)
- [packages/markitdown/tests/test_docintel_html.py](packages/markitdown/tests/test_docintel_html.py)

</details>



## Purpose and Scope

This page documents the specialized converters in MarkItDown that handle file formats outside the major document categories. These converters process email messages (Outlook MSG), compressed archives (ZIP), tabular data (CSV), Jupyter Notebooks (IPYNB), and plain text files. Each converter implements the `DocumentConverter` interface and participates in the converter registry's priority-based selection system.

For converters handling office documents (DOCX, XLSX, PPTX), see [Office Document Converters](). For PDF processing, see [PDF Converter](). For web content (HTML, RSS, EPUB), see [Web Content Converters](). For image and audio processing, see [Media Converters]().

**Sources:** [packages/markitdown/src/markitdown/converters/__init__.py:1-49]()

---

## Specialized Converter Overview

The specialized converters handle five distinct file format categories:

| Converter | File Types | Primary Library | MIME Types | Purpose |
|-----------|-----------|-----------------|------------|---------|
| `OutlookMsgConverter` | `.msg` | `olefile` | `application/vnd.ms-outlook` | Extract email metadata and body content |
| `ZipConverter` | `.zip` | `zipfile` (built-in) | `application/zip` | Recursively convert archive contents |
| `CsvConverter` | `.csv` | `csv` (built-in) | `text/csv`, `application/csv` | Convert tabular data to Markdown tables |
| `IpynbConverter` | `.ipynb` | `json` (built-in) | `application/json` | Extract cells from Jupyter Notebooks |
| `PlainTextConverter` | `.txt`, `.json`, etc. | `charset_normalizer` | `text/*` | Handle text files with charset detection |

The following diagram maps the specialized converters to their accepted input formats and conversion strategies:

**Figure 1: Specialized Converter Architecture**
```mermaid
graph TB
    subgraph Input["Input File Types"]
        MSG["Outlook MSG Files<br/>.msg extension<br/>vnd.ms-outlook MIME"]
        ZIP["ZIP Archives<br/>.zip extension<br/>application/zip"]
        CSV["CSV Tables<br/>.csv extension<br/>text/csv"]
        IPYNB["Jupyter Notebooks<br/>.ipynb extension"]
        TXT["Plain Text<br/>.txt, .json, .md<br/>text/* MIME"]
    end
    
    subgraph Converters["Specialized Converters"]
        OutlookConv["OutlookMsgConverter<br/>_outlook_msg_converter.py"]
        ZipConv["ZipConverter<br/>_zip_converter.py"]
        CsvConv["CsvConverter<br/>_csv_converter.py"]
        IpynbConv["IpynbConverter<br/>_ipynb_converter.py"]
        PlainConv["PlainTextConverter<br/>_plain_text_converter.py"]
    end
    
    subgraph Processing["Processing Strategies"]
        OLE["OLE File Parsing<br/>olefile.OleFileIO"]
        Archive["Recursive Conversion<br/>zipfile + MarkItDown"]
        Table["Markdown Table<br/>csv.reader"]
        Notebook["Cell Extraction<br/>json.loads"]
        Charset["Charset Detection<br/>charset_normalizer"]
    end
    
    subgraph Output["Markdown Output"]
        Email["Email Metadata<br/>+ Body Content"]
        Combined["Combined Archive<br/>Contents"]
        MDTable["Markdown Tables"]
        NBOut["Code/Markdown Cells"]
        Text["Decoded Text"]
    end
    
    MSG --> OutlookConv
    ZIP --> ZipConv
    CSV --> CsvConv
    IPYNB --> IpynbConv
    TXT --> PlainConv
    
    OutlookConv --> OLE
    ZipConv --> Archive
    CsvConv --> Table
    IpynbConv --> Notebook
    PlainConv --> Charset
    
    OLE --> Email
    Archive --> Combined
    Table --> MDTable
    Notebook --> NBOut
    Charset --> Text
```

**Sources:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:24-30](), [packages/markitdown/src/markitdown/converters/_zip_converter.py:22-59](), [packages/markitdown/src/markitdown/converters/_csv_converter.py:15-18](), [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:15-16](), [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:33-34]()

---

## OutlookMsgConverter

### Overview

The `OutlookMsgConverter` converts Outlook `.msg` email files to Markdown by extracting metadata (From, To, Subject) and body content. It uses the `olefile` package to parse the Microsoft OLE file structure underlying `.msg` files.

**Class Definition:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:24-30]()

### File Type Detection

The converter implements multi-layered detection to identify Outlook MSG files:

**Figure 2: Outlook MSG Detection Logic**
```mermaid
flowchart TD
    Start["OutlookMsgConverter.accepts()"] --> Ext["Check Extension"]
    Ext --> ExtMatch{".msg extension?"}
    ExtMatch -->|Yes| Accept["Return True"]
    ExtMatch -->|No| MIME["Check MIME Type"]
    
    MIME --> MIMEMatch{"vnd.ms-outlook<br/>prefix?"}
    MIMEMatch -->|Yes| Accept
    MIMEMatch -->|No| OLE["Check OLE File"]
    
    OLE --> OLEValid{"olefile.isOleFile<br/>returns True?"}
    OLEValid -->|No| Reject["Return False"]
    OLEValid -->|Yes| Outlook["Check Outlook Streams"]
    
    Outlook --> HasStreams{"Has __properties_version1.0<br/>and __recip_version1.0?"}
    HasStreams -->|Yes| Accept
    HasStreams -->|No| Reject
```

**Implementation:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:32-71]()

The acceptance logic checks in order:
1. **File extension:** `.msg` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:42-43]()
2. **MIME type:** Starts with `application/vnd.ms-outlook` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:45-47]()
3. **OLE file structure:** Validates using `olefile.isOleFile()` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:52-53]()
4. **Outlook-specific streams:** Verifies presence of `__properties_version1.0` and `__recip_version1.0` streams [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:59-65]()

### Email Metadata Extraction

The converter extracts metadata from specific OLE streams within the MSG file:

| Header Field | OLE Stream Path | Encoding |
|--------------|----------------|----------|
| From | `__substg1.0_0C1F001F` | UTF-16-LE (fallback UTF-8) |
| To | `__substg1.0_0E04001F` | UTF-16-LE (fallback UTF-8) |
| Subject | `__substg1.0_0037001F` | UTF-16-LE (fallback UTF-8) |
| Body | `__substg1.0_1000001F` | UTF-16-LE (fallback UTF-8) |

**Extraction Helper:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:127-149]()

The `_get_stream_data()` helper method handles:
- Stream existence validation via `msg.exists(stream_path)` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:135]()
- UTF-16-LE decoding (primary) [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:138-139]()
- UTF-8 fallback and error recovery with `errors="ignore"` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:141-146]()

**Test Vectors:** [packages/markitdown/tests/_test_vectors.py:75-89]()

---

## ZipConverter

### Overview

The `ZipConverter` recursively processes ZIP archives by extracting and converting each contained file using the appropriate converter from the registry. It requires an instance of `MarkItDown` to perform the inner conversions.

**Class Definition:** [packages/markitdown/src/markitdown/converters/_zip_converter.py:22-59]()

### Recursive Conversion Strategy

The ZIP converter operates as a meta-converter that delegates to other converters:

```mermaid
flowchart TD
    ZipInput["ZipConverter.convert()"] --> Extract["zipfile.ZipFile<br/>context manager"]
    Extract --> Iterate["For each name<br/>in zipObj.namelist()"]
    
    Iterate --> FileInfo["Create StreamInfo<br/>with name and extension"]
    FileInfo --> Registry["_markitdown.convert_stream()"]
    Registry --> More{More files?}
    More -->|Yes| Iterate
    More -->|No| Combine["Combine all<br/>Markdown sections"]
    
    Combine --> Result["DocumentConverterResult"]
```

**Implementation Details:**
- **Delegation:** It calls `self._markitdown.convert_stream()` for each file found in the archive [packages/markitdown/src/markitdown/converters/_zip_converter.py:104-107]().
- **Error Handling:** It explicitly catches and ignores `UnsupportedFormatException` and `FileConversionException` during iteration to continue processing other files [packages/markitdown/src/markitdown/converters/_zip_converter.py:111-114]().
- **Formatting:** Contained files are prefixed with their relative path in a `## File: {name}` header [packages/markitdown/src/markitdown/converters/_zip_converter.py:109]().

**Sources:** [packages/markitdown/src/markitdown/converters/_zip_converter.py:87-117](), [packages/markitdown/tests/_test_vectors.py:195-218]()

---

## CsvConverter

### Overview

The `CsvConverter` transforms CSV files into Markdown tables. It uses the standard library `csv` module rather than heavy dependencies like pandas to maintain a lightweight core.

**Class Definition:** [packages/markitdown/src/markitdown/converters/_csv_converter.py:15-18]()

### Encoding and Parsing

The converter uses `charset_normalizer` to handle unknown encodings [packages/markitdown/src/markitdown/converters/_csv_converter.py:45-48]() and `csv.reader` for parsing [packages/markitdown/src/markitdown/converters/_csv_converter.py:51-52]().

**Normalization Logic:**
- **Header:** Uses the first row as the table header [packages/markitdown/src/markitdown/converters/_csv_converter.py:61]().
- **Separator:** Generates a separator row `| --- | --- |` based on column count [packages/markitdown/src/markitdown/converters/_csv_converter.py:64]().
- **Row Alignment:** Pads short rows with empty strings [packages/markitdown/src/markitdown/converters/_csv_converter.py:69-70]() and truncates long rows [packages/markitdown/src/markitdown/converters/_csv_converter.py:72]() to match the header length.

**Sources:** [packages/markitdown/src/markitdown/converters/_csv_converter.py:38-78]()

---

## IpynbConverter

### Overview

The `IpynbConverter` converts Jupyter Notebooks (`.ipynb`) to Markdown by extracting and formatting code, markdown, and raw cells.

**Class Definition:** [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:15-16]()

### Cell Extraction Logic

The converter parses the notebook JSON and iterates through the `cells` list [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:63]():

| Cell Type | Markdown Representation |
|-----------|-------------------------|
| `markdown` | Raw text [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:68]() |
| `code` | Wrapped in ` ```python ` blocks [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:79]() |
| `raw` | Wrapped in generic ` ``` ` blocks [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:81]() |

**Title Extraction:**
1. It attempts to find the first `# ` heading in a markdown cell [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:71-75]().
2. It falls back to the notebook metadata `title` field if available [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:86]().

**Sources:** [packages/markitdown/src/markitdown/converters/_ipynb_converter.py:57-91]()

---

## PlainTextConverter

### Overview

The `PlainTextConverter` serves as a generic fallback for text-based files. It performs charset detection and returns the decoded content as-is.

**Class Definition:** [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:33-34]()

**Behavior:**
- **Acceptance:** Accepts `text/*` MIME types [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:18](), specific extensions like `.txt`, `.md`, `.json` [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:23-30](), or any stream where a `charset` has already been detected [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:47-48]().
- **Decoding:** Uses `charset_normalizer.from_bytes` to handle various encodings [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:69]().
- **JSON Handling:** JSON content is passed through without structural changes, as seen in test vectors [packages/markitdown/tests/_test_vectors.py:155-165]().

**Sources:** [packages/markitdown/src/markitdown/converters/_plain_text_converter.py:1-71]()

---

## Dependency Management

Specialized converters often require optional dependencies. MarkItDown handles this by catching `ImportError` at the module level and raising a descriptive `MissingDependencyException` only when the converter is actually invoked.

**Example (OutlookMsgConverter):**
- **Import Check:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:7-15]()
- **Runtime Error:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:80-91]()

**Docker Support:**
The `Dockerfile` ensures all specialized dependencies (like `olefile` via the `[all]` extra) are pre-installed in the container environment [Dockerfile:23-25]().

**Sources:** [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:7-91](), [Dockerfile:23-25]()

---

# Page: Azure Document Intelligence Integration

# Azure Document Intelligence Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py](packages/markitdown/src/markitdown/converters/_doc_intel_converter.py)
- [packages/markitdown/src/markitdown/converters/_image_converter.py](packages/markitdown/src/markitdown/converters/_image_converter.py)
- [packages/markitdown/src/markitdown/converters/_plain_text_converter.py](packages/markitdown/src/markitdown/converters/_plain_text_converter.py)
- [packages/markitdown/tests/test_docintel_html.py](packages/markitdown/tests/test_docintel_html.py)

</details>



This page documents the integration with Microsoft Azure Document Intelligence service for document conversion. Azure Document Intelligence provides cloud-based OCR and document analysis capabilities that can extract structured content from complex documents including scanned PDFs, images, and Office files.

For information about other external integrations, see [External Tool Integration](#3.10). For LLM-based image processing, see [LLM Integration for Image Captioning](#3.9).

## Overview

The Azure Document Intelligence integration enables MarkItDown to leverage Microsoft's cloud-based document analysis service for high-quality conversion of documents to Markdown. This integration is implemented through the `DocumentIntelligenceConverter` class [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:130]() and is an optional feature that requires the `[az-doc-intel]` dependency group.

The converter uses the `prebuilt-layout` model from Azure Document Intelligence [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:245](), which extracts text, tables, structure, and formatting information directly to Markdown format. This is particularly valuable for:

- Documents with complex layouts (multi-column, nested tables)
- Scanned documents requiring OCR
- Documents with mathematical formulas
- Documents where font styling is important

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:1-255]()

## Architecture

### System Integration

```mermaid
graph TB
    subgraph "MarkItDown Core"
        Registry["Converter Registry"]
        CoreAPI["MarkItDown class"]
    end
    
    subgraph "Document Intelligence Converter"
        DIConverter["DocumentIntelligenceConverter"]
        FileTypes["DocumentIntelligenceFileType enum"]
        AcceptsMethod["accepts() method"]
        ConvertMethod["convert() method"]
        AnalysisHelper["_analysis_features() helper"]
    end
    
    subgraph "Azure SDK"
        DIClient["DocumentIntelligenceClient"]
        AnalyzeRequest["AnalyzeDocumentRequest"]
        AnalyzeResult["AnalyzeResult"]
        AnalysisFeature["DocumentAnalysisFeature"]
    end
    
    subgraph "Azure Service"
        PrebuiltLayout["prebuilt-layout model"]
        OCREngine["OCR Engine"]
        LayoutAnalysis["Layout Analysis"]
    end
    
    subgraph "Authentication"
        KeyCred["AzureKeyCredential"]
        TokenCred["DefaultAzureCredential"]
    end
    
    CoreAPI -->|"initialize with endpoint"| DIConverter
    Registry -->|"priority 0.0"| DIConverter
    DIConverter --> FileTypes
    DIConverter --> AcceptsMethod
    DIConverter --> ConvertMethod
    ConvertMethod --> AnalysisHelper
    
    DIConverter -->|"uses"| DIClient
    DIClient -->|"sends"| AnalyzeRequest
    AnalyzeRequest -->|"to"| PrebuiltLayout
    PrebuiltLayout --> OCREngine
    PrebuiltLayout --> LayoutAnalysis
    PrebuiltLayout -->|"returns"| AnalyzeResult
    
    DIClient -->|"authenticated by"| KeyCred
    DIClient -->|"or"| TokenCred
```

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:130-188]()

### DocumentIntelligenceConverter Class Structure

```mermaid
classDiagram
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
    }
    
    class DocumentIntelligenceConverter {
        -_file_types: List~DocumentIntelligenceFileType~
        -endpoint: str
        -api_version: str
        -doc_intel_client: DocumentIntelligenceClient
        +__init__(endpoint, api_version, credential, file_types)
        +accepts(file_stream, stream_info) bool
        +convert(file_stream, stream_info) DocumentConverterResult
        -_analysis_features(stream_info) List~str~
    }
    
    class DocumentIntelligenceFileType {
        <<enumeration>>
        DOCX
        PPTX
        XLSX
        HTML
        PDF
        JPEG
        PNG
        BMP
        TIFF
    }
    
    class DocumentIntelligenceClient {
        +begin_analyze_document()
    }
    
    DocumentConverter <|-- DocumentIntelligenceConverter
    DocumentIntelligenceConverter --> DocumentIntelligenceFileType
    DocumentIntelligenceConverter --> DocumentIntelligenceClient
```

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:55-69](), [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:130-188]()

## Configuration and Initialization

### Initialization Parameters

The `DocumentIntelligenceConverter` class is initialized with the following parameters [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:133-149]():

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `endpoint` | `str` | Yes | - | Azure Document Intelligence service endpoint URL |
| `api_version` | `str` | No | `"2024-07-31-preview"` | API version to use |
| `credential` | `AzureKeyCredential \| TokenCredential \| None` | No | Auto-detected | Authentication credential |
| `file_types` | `List[DocumentIntelligenceFileType]` | No | All supported | List of file types to accept |

### Authentication Methods

The converter supports three authentication methods, checked in order:

1. **Explicit Credential**: Passed directly to the constructor [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:138]().
2. **API Key from Environment**: Uses `AZURE_API_KEY` environment variable with `AzureKeyCredential` [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:176-179]().
3. **Default Azure Credential**: Falls back to `DefaultAzureCredential()` for Azure managed identity or Azure CLI authentication [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:177]().

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:133-187]()

### Authentication Flow Diagram

```mermaid
flowchart TD
    Init["DocumentIntelligenceConverter.__init__()"]
    CheckCred{"credential<br/>parameter<br/>provided?"}
    UseCred["Use provided<br/>credential"]
    CheckEnv{"AZURE_API_KEY<br/>environment<br/>variable set?"}
    UseKey["credential = AzureKeyCredential(<br/>os.environ['AZURE_API_KEY'])"]
    UseDefault["credential = DefaultAzureCredential()"]
    CreateClient["DocumentIntelligenceClient(<br/>endpoint, api_version, credential)"]
    
    Init --> CheckCred
    CheckCred -->|"Yes"| UseCred
    CheckCred -->|"No"| CheckEnv
    CheckEnv -->|"Yes"| UseKey
    CheckEnv -->|"No"| UseDefault
    UseCred --> CreateClient
    UseKey --> CreateClient
    UseDefault --> CreateClient
```

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:175-187]()

## Supported File Types

The `DocumentIntelligenceFileType` enum defines the supported document formats [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:55-69]():

### File Type Categories

```mermaid
graph LR
    subgraph "OCR-Enabled Formats"
        PDF["PDF<br/>.pdf"]
        JPEG["JPEG<br/>.jpg, .jpeg"]
        PNG["PNG<br/>.png"]
        BMP["BMP<br/>.bmp"]
        TIFF["TIFF<br/>.tiff"]
    end
    
    subgraph "Office Formats (No OCR)"
        DOCX["DOCX<br/>.docx"]
        PPTX["PPTX<br/>.pptx"]
        XLSX["XLSX<br/>.xlsx"]
        HTML["HTML<br/>.html"]
    end
    
    AnalysisFeatures["DocumentAnalysisFeature:<br/>FORMULAS<br/>OCR_HIGH_RESOLUTION<br/>STYLE_FONT"]
    
    PDF --> AnalysisFeatures
    JPEG --> AnalysisFeatures
    PNG --> AnalysisFeatures
    BMP --> AnalysisFeatures
    TIFF --> AnalysisFeatures
```

### MIME Type and Extension Mapping

| File Type | MIME Type(s) | Extension(s) |
|-----------|-------------|--------------|
| `DOCX` | `application/vnd.openxmlformats-officedocument.wordprocessingml.document` | `.docx` |
| `PPTX` | `application/vnd.openxmlformats-officedocument.presentationml` | `.pptx` |
| `XLSX` | `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet` | `.xlsx` |
| `HTML` | `text/html`, `application/xhtml+xml` | `.html` |
| `PDF` | `application/pdf`, `application/x-pdf` | `.pdf` |
| `JPEG` | `image/jpeg` | `.jpg`, `.jpeg` |
| `PNG` | `image/png` | `.png` |
| `BMP` | `image/bmp` | `.bmp` |
| `TIFF` | `image/tiff` | `.tiff` |

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:55-128]()

## Conversion Process

### Conversion Flow

```mermaid
sequenceDiagram
    participant Core as "MarkItDown"
    participant Converter as "DocumentIntelligenceConverter"
    participant Helper as "_analysis_features()"
    participant Client as "DocumentIntelligenceClient"
    participant Azure as "Azure Service<br/>(prebuilt-layout)"
    
    Core->>Converter: "convert(file_stream, stream_info)"
    Converter->>Helper: "_analysis_features(stream_info)"
    
    alt "OCR-Enabled Format (PDF, Images)"
        Helper-->>Converter: "[FORMULAS, OCR_HIGH_RESOLUTION, STYLE_FONT]"
    else "Office Format (DOCX, XLSX, PPTX, HTML)"
        Helper-->>Converter: "[]"
    end
    
    Converter->>Client: "begin_analyze_document(<br/>model_id='prebuilt-layout',<br/>body=AnalyzeDocumentRequest,<br/>features=analysis_features,<br/>output_content_format='markdown')"
    
    Client->>Azure: "Analyze document"
    Azure-->>Client: "AnalyzeResult"
    Client-->>Converter: "poller.result()"
    
    Converter->>Converter: "Remove HTML comments<br/>from markdown content"
    Converter-->>Core: "DocumentConverterResult(markdown)"
```

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:237-254]()

### File Acceptance Logic

The `accepts()` method determines whether the converter can handle a given file [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:189-205]():

```mermaid
flowchart TD
    Start["accepts(file_stream, stream_info)"]
    GetInfo["Extract mimetype and extension<br/>from stream_info"]
    CheckExt{"Extension in<br/>configured<br/>file_types?"}
    CheckMime{"MIME type matches<br/>any prefix for<br/>configured file_types?"}
    ReturnTrue["return True"]
    ReturnFalse["return False"]
    
    Start --> GetInfo
    GetInfo --> CheckExt
    CheckExt -->|"Yes"| ReturnTrue
    CheckExt -->|"No"| CheckMime
    CheckMime -->|"Yes"| ReturnTrue
    CheckMime -->|"No"| ReturnFalse
```

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:189-205]()

## Analysis Features

### Feature Selection Logic

The converter dynamically selects analysis features based on the document type via the `_analysis_features` helper [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:207-235]():

| Document Type | Analysis Features | Reason |
|---------------|-------------------|--------|
| Office formats (DOCX, PPTX, XLSX, HTML) | None (`[]`) | These formats already contain structured data; OCR not needed |
| OCR-enabled formats (PDF, images) | `FORMULAS`, `OCR_HIGH_RESOLUTION`, `STYLE_FONT` | Requires OCR and advanced analysis |

### DocumentAnalysisFeature Enumeration

The following features are used for OCR-enabled documents:

- **`FORMULAS`**: Extracts mathematical formulas from the document [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:218]().
- **`OCR_HIGH_RESOLUTION`**: Uses high-resolution OCR for better accuracy [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:219]().
- **`STYLE_FONT`**: Preserves font styling information (bold, italic, etc.) [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:220]().

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:207-235]()

## Dependency Management

### Import and Error Handling

The converter uses deferred error reporting for missing dependencies [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:13-25]():

```mermaid
flowchart TD
    Import["Import azure.ai.documentintelligence"]
    Success{"Import<br/>successful?"}
    StoreExc["Store sys.exc_info()<br/>in _dependency_exc_info"]
    DefineStubs["Define stub classes<br/>for type hints"]
    NormalOp["Normal operation"]
    
    Init["DocumentIntelligenceConverter.__init__()"]
    CheckDep{"_dependency_exc_info<br/>is not None?"}
    RaiseErr["Raise MissingDependencyException<br/>with preserved traceback"]
    Continue["Continue initialization"]
    
    Import --> Success
    Success -->|"Yes"| NormalOp
    Success -->|"No"| StoreExc
    StoreExc --> DefineStubs
    DefineStubs --> Init
    NormalOp --> Init
    
    Init --> CheckDep
    CheckDep -->|"Yes"| RaiseErr
    CheckDep -->|"No"| Continue
```

This pattern ensures:
1. The module can be imported even without Azure dependencies [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:23-47]().
2. Type hints work correctly in development environments [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:28-47]().
3. Clear error messages are shown when attempting to use the converter without dependencies [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:166-173]().
4. The original exception traceback is preserved for debugging [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:169-173]().

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:11-48](), [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:166-173]()

## Integration with MarkItDown

### Registration and Priority

The `DocumentIntelligenceConverter` is registered with the converter registry when the `MarkItDown` class is initialized with Azure Document Intelligence configuration.

Key characteristics:
- Registered at **priority 0.0** (SPECIFIC_FILE_FORMAT) [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:130]().
- Typically registered last, giving it highest precedence.
- Only registered if `docintel_endpoint` is provided.
- Can be configured to handle specific file types via `docintel_file_types` [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:139-148]().

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:130-188]()

### Content Format

The converter uses a content format constant due to an SDK limitation [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:50-52]():

```python
# Temporary workaround for SDK bug
CONTENT_FORMAT = "markdown"
```

This constant is used in the `begin_analyze_document` call to specify that output should be in Markdown format [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:248]().

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:50-52](), [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:248]()

### Post-Processing

The converter performs post-processing on the Azure Document Intelligence output:

1. **HTML Comment Removal**: Strips HTML comments (`<!-- -->`) from the generated Markdown using regex pattern `r"<!--.*?-->"` with `re.DOTALL` flag [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:253]().
2. **Return Result**: Wraps cleaned markdown in `DocumentConverterResult` [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:254]().

**Sources:** [packages/markitdown/src/markitdown/converters/_doc_intel_converter.py:253-254]()

## Testing

The test suite includes tests for file type acceptance logic in `test_docintel_html.py`:

```mermaid
graph TD
    TestSuite["test_docintel_html.py"]
    Helper["_make_converter() helper"]
    
    TestExtension["test_docintel_accepts_html_extension()"]
    TestMimetype["test_docintel_accepts_html_mimetype()"]
    
    TestSuite --> Helper
    Helper --> TestExtension
    Helper --> TestMimetype
    
    TestExtension -->|"Verifies"| ExtLogic["Extension-based<br/>acceptance"]
    TestMimetype -->|"Verifies"| MimeLogic["MIME type-based<br/>acceptance<br/>(text/html, application/xhtml+xml)"]
```

The tests use a mock converter created with `__new__()` to bypass authentication requirements during testing [packages/markitdown/tests/test_docintel_html.py:9-12]().

**Sources:** [packages/markitdown/tests/test_docintel_html.py:1-27]()

---

# Page: Azure Content Understanding Integration

# Azure Content Understanding Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/markitdown/README.md](packages/markitdown/README.md)
- [packages/markitdown/src/markitdown/converters/_cu_converter.py](packages/markitdown/src/markitdown/converters/_cu_converter.py)
- [packages/markitdown/tests/test_cu_converter.py](packages/markitdown/tests/test_cu_converter.py)

</details>



The `ContentUnderstandingConverter` provides high-quality, multi-modal extraction by leveraging [Azure Content Understanding (CU)](https://learn.microsoft.com/azure/ai-services/content-understanding/). Unlike standard converters, the CU integration supports structured field extraction (serialized as YAML front matter), high-fidelity document layout analysis, and advanced multi-modal support for video, audio, images, and documents.

## Configuration and Initialization

The `ContentUnderstandingConverter` is initialized via the main `MarkItDown` orchestrator when a `cu_endpoint` is provided [packages/markitdown/src/markitdown/_markitdown.py:108-113](). It requires the `az-content-understanding` extra [packages/markitdown/src/markitdown/converters/_cu_converter.py:8-9]().

### Key Parameters
- `cu_endpoint`: The service endpoint for the Azure Content Understanding resource [packages/markitdown/src/markitdown/converters/_cu_converter.py:252-253]().
- `cu_analyzer_id`: The ID of the analyzer to use (defaults to `_builtin/prebuilt-read` for general document extraction) [packages/markitdown/src/markitdown/converters/_cu_converter.py:254-255]().
- `cu_file_types`: An optional list of `ContentUnderstandingFileType` to restrict which formats this converter handles [packages/markitdown/src/markitdown/converters/_cu_converter.py:260-261]().

### Authentication
The converter supports two authentication modes:
1. **API Key**: Passed via the `AZURE_API_KEY` environment variable or the `api_key` parameter [packages/markitdown/src/markitdown/converters/_cu_converter.py:276-278]().
2. **Managed Identity**: Uses `DefaultAzureCredential` if no key is provided [packages/markitdown/src/markitdown/converters/_cu_converter.py:280-281]().

Sources: [packages/markitdown/src/markitdown/converters/_cu_converter.py:246-285](), [packages/markitdown/src/markitdown/_markitdown.py:108-113]()

## Supported File Types and Modalities

The integration uses the `ContentUnderstandingFileType` enum to categorize supported formats into four modalities: **Document**, **Image**, **Video**, and **Audio** [packages/markitdown/src/markitdown/converters/_cu_converter.py:55-98]().

| Modality | Supported Formats (Examples) |
| :--- | :--- |
| **Document** | PDF, DOCX, PPTX, XLSX, HTML, TXT, MD, RTF, XML [packages/markitdown/src/markitdown/converters/_cu_converter.py:197-208]() |
| **Image** | JPEG, PNG, BMP, TIFF, HEIF [packages/markitdown/src/markitdown/converters/_cu_converter.py:209-216]() |
| **Video** | MP4, MOV, AVI, MKV, WEBM, WMV [packages/markitdown/src/markitdown/converters/_cu_converter.py:217-227]() |
| **Audio** | WAV, MP3, M4A, FLAC, OGG, AAC [packages/markitdown/src/markitdown/converters/_cu_converter.py:228-237]() |

Sources: [packages/markitdown/src/markitdown/converters/_cu_converter.py:55-237]()

## Smart Modality Routing

The converter implements "smart routing" to determine how to process a file based on its detected type and the configured analyzer.

### Modality Resolution Logic
1. **Analyzer Overrides**: If the user provides a specific `cu_analyzer_id`, the system attempts to resolve the modality by calling `_resolve_analyzer_modality`, which fetches analyzer metadata from the Azure service [packages/markitdown/src/markitdown/converters/_cu_converter.py:461-482]().
2. **File-Based Inference**: If no specific modality is forced by the analyzer, `_get_modality` determines the category based on the file extension or MIME type [packages/markitdown/src/markitdown/converters/_cu_converter.py:441-459]().

### Content Understanding Data Flow
The following diagram illustrates how a file stream is routed through the CU system.

**CU Routing and Processing Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        A["File Stream (e.g. .mp4)"]
        B["Analyzer ID (e.g. custom-video-analyzer)"]
    end

    subgraph "Code Entity Space (ContentUnderstandingConverter)"
        C["_detect_file_type()"]
        D["_get_modality()"]
        E["_resolve_analyzer_modality()"]
        F["ContentUnderstandingClient.begin_analyze()"]
        G["to_llm_input()"]
    end

    A --> C
    C --> D
    B --> E
    D --> F
    E --> F
    F --> G
    G --> H["Markdown + YAML Front Matter"]
```
Sources: [packages/markitdown/src/markitdown/converters/_cu_converter.py:348-482]()

## Conversion Process and Output

The `convert()` method orchestrates the interaction with the Azure SDK [packages/markitdown/src/markitdown/converters/_cu_converter.py:307-346]().

### 1. Analysis
The converter calls `client.begin_analyze()` with the appropriate `analyzer_id` and the file stream [packages/markitdown/src/markitdown/converters/_cu_converter.py:330-336]().

### 2. Result Formatting (`to_llm_input`)
The raw analysis result is processed using the CU SDK's `to_llm_input()` helper [packages/markitdown/src/markitdown/converters/_cu_converter.py:340-341](). This helper:
- Converts document structure (headings, tables) into Markdown.
- Serializes extracted fields (e.g., invoice dates, amounts) into **YAML front matter**.
- Includes transcriptions for audio/video.

### 3. Final Result
The output is wrapped in a `DocumentConverterResult`. If fields were extracted, they appear at the top of the `text_content` within `---` delimiters [packages/markitdown/src/markitdown/converters/_cu_converter.py:344-346]().

Sources: [packages/markitdown/src/markitdown/converters/_cu_converter.py:307-346]()

## Testing Patterns

The integration is verified in `tests/test_cu_converter.py` using extensive mocking to avoid live cloud dependencies during unit tests [packages/markitdown/tests/test_cu_converter.py:1-5]().

### Test Categories
- **Accepts Logic**: Validates that `accepts()` correctly identifies supported extensions and MIME types [packages/markitdown/tests/test_cu_converter.py:52-159]().
- **Filtering**: Ensures `cu_file_types` properly restricts the converter's scope [packages/markitdown/tests/test_cu_converter.py:165-192]().
- **Modality Detection**: Verifies that `_get_modality` correctly maps types like `video/x-m4v` to the `video` modality [packages/markitdown/tests/test_cu_converter.py:198-245]().
- **Conversion Workflow**: Uses `unittest.mock` to simulate the `ContentUnderstandingClient` and verify that `begin_analyze` and `to_llm_input` are called with the correct parameters [packages/markitdown/tests/test_cu_converter.py:305-350]().

**Test Entity Association**
```mermaid
graph LR
    subgraph "Test Space"
        T1["TestAcceptsExtension"]
        T2["TestDetectFileType"]
        T3["TestConvert"]
    end

    subgraph "Code Space"
        C1["ContentUnderstandingConverter.accepts"]
        C2["_detect_file_type"]
        C3["ContentUnderstandingConverter.convert"]
    end

    T1 -- "Parametrized ext" --> C1
    T2 -- "MIME/Ext mapping" --> C2
    T3 -- "Mocks SDK" --> C3
```
Sources: [packages/markitdown/tests/test_cu_converter.py:52-350]()

---

# Page: LLM Integration for Image Captioning

# LLM Integration for Image Captioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_base_converter.py](packages/markitdown/src/markitdown/_base_converter.py)
- [packages/markitdown/src/markitdown/_uri_utils.py](packages/markitdown/src/markitdown/_uri_utils.py)
- [packages/markitdown/src/markitdown/converters/_audio_converter.py](packages/markitdown/src/markitdown/converters/_audio_converter.py)
- [packages/markitdown/src/markitdown/converters/_exiftool.py](packages/markitdown/src/markitdown/converters/_exiftool.py)
- [packages/markitdown/src/markitdown/converters/_llm_caption.py](packages/markitdown/src/markitdown/converters/_llm_caption.py)
- [packages/markitdown/tests/test_files/rlink.docx](packages/markitdown/tests/test_files/rlink.docx)
- [packages/markitdown/tests/test_module_misc.py](packages/markitdown/tests/test_module_misc.py)
- [packages/markitdown/tests/test_module_vectors.py](packages/markitdown/tests/test_module_vectors.py)

</details>



## Purpose and Scope

This document describes the LLM (Large Language Model) integration system for generating image captions and descriptions in MarkItDown. The system enables multimodal LLMs to analyze images and produce descriptive text that is embedded in the Markdown output. This functionality is optional and activated by providing LLM client configuration to the `MarkItDown` class.

The core logic is encapsulated in the `llm_caption()` utility function in `_llm_caption.py`, which handles image encoding and OpenAI-compatible API communication.

## Configuration and Initialization

The LLM integration is configured at the `MarkItDown` class level and propagated to converters that support image captioning via `kwargs`. Three parameters control the behavior:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `llm_client` | OpenAI-compatible client | Yes | `None` | Client object with chat completions API |
| `llm_model` | `str` | Yes | `None` | Model identifier (e.g., "gpt-4o") |
| `llm_prompt` | `str` | No | "Write a detailed caption for this image." | Custom prompt for image description |

**Configuration Example:**

```python
from markitdown import MarkItDown
from openai import OpenAI

client = OpenAI()
md = MarkItDown(llm_client=client, llm_model="gpt-4o", llm_prompt="Describe this image in detail.")
result = md.convert("example.jpg")
```

### Parameter Propagation Flow

The following diagram illustrates how LLM configuration parameters flow from the orchestrator to the specific converter implementations.

```mermaid
graph TB
    Init["MarkItDown.__init__()<br/>llm_client, llm_model, llm_prompt"]
    Store["Store in self._llm_client<br/>self._llm_model<br/>self._llm_prompt"]
    Convert["MarkItDown.convert()"]
    Kwargs["Inject into **kwargs:<br/>llm_client=self._llm_client<br/>llm_model=self._llm_model<br/>llm_prompt=self._llm_prompt"]
    Registry["Converter Registry Loop"]
    ImageConv["ImageConverter.convert()"]
    PptxConv["PptxConverter.convert()"]
    
    Init --> Store
    Convert --> Kwargs
    Kwargs --> Registry
    Registry --> ImageConv
    Registry --> PptxConv
    
    ImageConv --> Extract["kwargs.get('llm_client')<br/>kwargs.get('llm_model')<br/>kwargs.get('llm_prompt')"]
    PptxConv --> Extract
```

**Sources:** [packages/markitdown/src/markitdown/converters/_llm_caption.py:7-9](), [packages/markitdown/src/markitdown/_base_converter.py:84-89]()

## Implementation Architecture

The system uses a shared utility function `llm_caption()` located in `_llm_caption.py` to standardize how images are sent to multimodal models.

### Shared Utility: llm_caption()

The `llm_caption()` function in `_llm_caption.py` performs the following steps:
1. **Prompt Handling**: Defaults to `"Write a detailed caption for this image."` if the `prompt` argument is `None` or empty `[packages/markitdown/src/markitdown/converters/_llm_caption.py:10-11]()`.
2. **MIME Type Resolution**: Uses `stream_info.mimetype`. If missing, it attempts to guess based on the file extension using `mimetypes.guess_type()` `[packages/markitdown/src/markitdown/converters/_llm_caption.py:14-19]()`.
3. **Base64 Encoding**: Reads the `file_stream` and encodes it. It uses `file_stream.tell()` and `file_stream.seek()` to ensure the stream position is preserved for other operations `[packages/markitdown/src/markitdown/converters/_llm_caption.py:21-27]()`.
4. **Data URI Construction**: Formats the image as a `data:` URI with the appropriate content type and base64 payload `[packages/markitdown/src/markitdown/converters/_llm_caption.py:30]()`.
5. **API Call**: Constructs a message payload for the OpenAI Chat Completions API and returns the content of the first choice `[packages/markitdown/src/markitdown/converters/_llm_caption.py:33-50]()`.

### ImageConverter and PptxConverter Integration

The `ImageConverter` and `PptxConverter` utilize this utility to enhance their Markdown output:
- **ImageConverter**: Appends the LLM-generated description to the metadata extracted via `exiftool`.
- **PptxConverter**: Processes `Picture` shapes within slides, calling `llm_caption()` for each image found in the presentation.

### Code Entity Mapping

This diagram maps the natural language concepts of "Orchestration" and "Conversion" to specific code entities and external dependencies.

```mermaid
graph TD
    subgraph "Logic Layer"
        MD_Class["MarkItDown Class"]
        LLM_Util["llm_caption() function"]
    end

    subgraph "Converter Layer"
        IC["ImageConverter"]
        PC["PptxConverter"]
    end

    subgraph "API / External"
        OAI["OpenAI-Compatible API"]
        Exif["exiftool_metadata()"]
    end

    MD_Class -- "Passes llm_client" --> IC
    MD_Class -- "Passes llm_client" --> PC
    IC -- "Uses" --> LLM_Util
    PC -- "Uses" --> LLM_Util
    LLM_Util -- "HTTP POST /chat/completions" --> OAI
    IC -- "Calls" --> Exif
```

**Sources:** [packages/markitdown/src/markitdown/converters/_llm_caption.py:7-50](), [packages/markitdown/src/markitdown/converters/_exiftool.py:11-15](), [packages/markitdown/src/markitdown/_base_converter.py:42-106]()

## Data Flow and Encoding

The converters follow a strict sequence to transform binary image data into a format suitable for multimodal LLM ingestion via data URIs.

### Data URI Construction Sequence

```mermaid
sequenceDiagram
    participant Conv as Image/Pptx Converter
    participant Stream as file_stream (BinaryIO)
    participant B64 as base64
    participant MIME as mimetypes
    participant API as LLM Client

    Note over Conv, API: Process initiated in convert()
    Conv->>Stream: tell() current position
    Conv->>Stream: read() binary data
    Conv->>B64: b64encode(data)
    B64-->>Conv: base64 string
    Conv->>Stream: seek(pos) restore position
    Conv->>MIME: guess_type(extension)
    MIME-->>Conv: content_type
    Note right of Conv: Build data URI: data:{type};base64,{string}
    Conv->>API: chat.completions.create(messages=[...])
    API-->>Conv: response.choices[0].message.content
```

**Sources:** [packages/markitdown/src/markitdown/converters/_llm_caption.py:21-50](), [packages/markitdown/src/markitdown/converters/_exiftool.py:39-52]()

## Error Handling and Fallbacks

The LLM integration is designed to be "best-effort" and non-blocking.

### Silent Failures
If base64 encoding fails or the API call raises an exception, the `llm_caption()` function is designed to handle failures gracefully.
- **llm_caption**: Returns `None` if an exception occurs during image reading or encoding `[packages/markitdown/src/markitdown/converters/_llm_caption.py:24-25]()`.

### Stream Safety
Because images might need to be processed by multiple tools (e.g., `exiftool` followed by `llm_caption`), the code explicitly manages stream positions using `tell()` and `seek()` to prevent subsequent tools from reading from the end of the file.
- **Exiftool**: The `exiftool_metadata` function saves the current position and restores it in a `finally` block `[packages/markitdown/src/markitdown/converters/_exiftool.py:39-52]()`.
- **LLM Caption**: Similarly, `llm_caption` saves and restores the stream position to ensure it remains valid for other operations `[packages/markitdown/src/markitdown/converters/_llm_caption.py:21-27]()`.

**Sources:** [packages/markitdown/src/markitdown/converters/_llm_caption.py:21-27](), [packages/markitdown/src/markitdown/converters/_exiftool.py:39-52]()

---

# Page: External Tool Integration

# External Tool Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_base_converter.py](packages/markitdown/src/markitdown/_base_converter.py)
- [packages/markitdown/src/markitdown/converters/_audio_converter.py](packages/markitdown/src/markitdown/converters/_audio_converter.py)
- [packages/markitdown/src/markitdown/converters/_exiftool.py](packages/markitdown/src/markitdown/converters/_exiftool.py)
- [packages/markitdown/src/markitdown/converters/_llm_caption.py](packages/markitdown/src/markitdown/converters/_llm_caption.py)
- [packages/markitdown/src/markitdown/converters/_transcribe_audio.py](packages/markitdown/src/markitdown/converters/_transcribe_audio.py)
- [packages/markitdown/src/markitdown/converters/_youtube_converter.py](packages/markitdown/src/markitdown/converters/_youtube_converter.py)

</details>



This document covers MarkItDown's integration with external command-line tools and third-party libraries that enhance document conversion capabilities. These integrations are optional and require separate installation of system tools or Python packages via feature groups.

For LLM-based image captioning, see [LLM Integration for Image Captioning](). For Azure Document Intelligence integration, see [Azure Document Intelligence Integration]().

---

## Overview

MarkItDown integrates with three categories of external tools to extend its conversion capabilities beyond what can be achieved with standard Python libraries:

1.  **ExifTool**: Command-line metadata extraction for images and audio files via `_exiftool.py`.
2.  **SpeechRecognition + pydub**: Audio transcription for WAV, MP3, and M4A files via `_transcribe_audio.py`.
3.  **youtube-transcript-api**: Transcript fetching for YouTube videos via `_youtube_converter.py`.

Each integration is optional and requires explicit installation of dependencies or system tools.

---

## External Tool Integration Architecture

The following diagram illustrates how the `MarkItDown` orchestrator interacts with specific converters and their external dependencies.

**System Integration Map**

```mermaid
graph TB
    subgraph "MarkItDown Core"
        MarkItDown["MarkItDown Class"]
        Config["Configuration Parameters:<br/>- exiftool_path"]
    end
    
    subgraph "Converter Layer"
        ImageConverter["ImageConverter"]
        AudioConverter["AudioConverter"]
        YouTubeConverter["YouTubeConverter"]
    end
    
    subgraph "External Logic"
        ExifToolMod["_exiftool.py<br/>exiftool_metadata()"]
        TranscribeMod["_transcribe_audio.py<br/>transcribe_audio()"]
    end

    subgraph "External Tools"
        ExifToolBin["exiftool CLI<br/>(system binary)"]
        SpeechRec["SpeechRecognition<br/>Python library"]
        PyDub["pydub<br/>Python library"]
        YTAPI["youtube-transcript-api<br/>Python library"]
    end
    
    MarkItDown -->|"passes exiftool_path"| ImageConverter
    MarkItDown -->|"passes exiftool_path"| AudioConverter
    
    ImageConverter -->|"calls"| ExifToolMod
    AudioConverter -->|"calls"| ExifToolMod
    AudioConverter -->|"calls"| TranscribeMod
    
    ExifToolMod -->|"subprocess.run"| ExifToolBin
    TranscribeMod -->|"imports"| SpeechRec
    TranscribeMod -->|"imports"| PyDub
    YouTubeConverter -->|"imports"| YTAPI
```

**Sources:** [packages/markitdown/src/markitdown/converters/_audio_converter.py:3-4](), [packages/markitdown/src/markitdown/converters/_exiftool.py:11-15](), [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:23](), [packages/markitdown/src/markitdown/converters/_youtube_converter.py:11-23]()

---

## ExifTool Integration

ExifTool is a command-line application for reading and writing metadata. MarkItDown uses the `exiftool_metadata()` function in `_exiftool.py` to extract rich metadata from images and audio files.

### Purpose and Capabilities

ExifTool integration provides:
*   **Image metadata**: Author, Title, Description, ImageSize, DateTimeOriginal, etc.
*   **Audio metadata**: Title, Artist, Album, SampleRate, bitrate, and codec information [packages/markitdown/src/markitdown/converters/_audio_converter.py:59-76]().
*   **Security**: The implementation verifies the ExifTool version and raises a `RuntimeError` if it is older than 12.24 to prevent exploitation of CVE-2021-22204 [packages/markitdown/src/markitdown/converters/_exiftool.py:21-34]().

### Configuration and Execution

The `exiftool_metadata()` function handles the lifecycle of the external process:
1.  **Version Check**: Runs `exiftool -ver` via `subprocess.run` [packages/markitdown/src/markitdown/converters/_exiftool.py:22-27]().
2.  **Metadata Extraction**: Runs `exiftool -json -` and pipes the `file_stream` content to stdin [packages/markitdown/src/markitdown/converters/_exiftool.py:41-46]().
3.  **State Management**: Uses `file_stream.tell()` and `file_stream.seek()` to ensure the stream position is restored after reading [packages/markitdown/src/markitdown/converters/_exiftool.py:39-52]().

### ExifTool Metadata Flow

```mermaid
flowchart TD
    Start["exiftool_metadata(file_stream, exiftool_path)"]
    CheckPath{"exiftool_path<br/>is None?"}
    VerifyVer["subprocess.run([path, '-ver'])"]
    VerCheck{"Version >= 12.24?"}
    RunExif["subprocess.run([path, '-json', '-'], input=file_stream.read())"]
    Restore["file_stream.seek(original_pos)"]
    Return["Return JSON metadata object"]
    Error["Raise RuntimeError"]

    Start --> CheckPath
    CheckPath -->|"Yes"| Return
    CheckPath -->|"No"| VerifyVer
    VerifyVer --> VerCheck
    VerCheck -->|"No"| Error
    VerCheck -->|"Yes"| RunExif
    RunExif --> Restore
    Restore --> Return
```

**Sources:** [packages/markitdown/src/markitdown/converters/_exiftool.py:11-53]()

---

## Audio Transcription with SpeechRecognition

MarkItDown supports speech-to-text transcription via the `transcribe_audio()` function in `_transcribe_audio.py`.

### Implementation Details

*   **Dependency Handling**: The module uses a `try...except ImportError` block to capture dependency issues. If `speech_recognition` or `pydub` are missing, a `MissingDependencyException` is raised only when transcription is attempted [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:9-32]().
*   **Format Conversion**:
    *   WAV, AIFF, and FLAC are passed directly to the recognizer [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:34-35]().
    *   MP3 and MP4 files are loaded via `pydub.AudioSegment` and exported to a `io.BytesIO` WAV buffer [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:36-41]().
*   **Recognition**: Uses `sr.Recognizer().recognize_google(audio)` to perform the transcription [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:45-48]().

### Audio Transcription Pipeline

```mermaid
flowchart LR
    Input["Audio Stream<br/>(BinaryIO)"]
    FormatCheck{"audio_format?"}
    
    subgraph "Processing Logic"
        PydubLoad["pydub.AudioSegment.from_file()"]
        ExportWav["Export to io.BytesIO(format='wav')"]
    end
    
    subgraph "Recognition Service"
        SR["speech_recognition.AudioFile"]
        Google["recognizer.recognize_google()"]
    end
    
    Input --> FormatCheck
    FormatCheck -->|"wav/aiff/flac"| SR
    FormatCheck -->|"mp3/mp4"| PydubLoad
    PydubLoad --> ExportWav
    ExportWav --> SR
    SR --> Google
    Google --> Output["Transcript String"]
```

**Sources:** [packages/markitdown/src/markitdown/converters/_transcribe_audio.py:23-49]()

---

## YouTube Transcript Fetching

The `YouTubeConverter` specializes in extracting content from YouTube URLs. It fetches metadata from the HTML page and transcripts via `youtube-transcript-api`.

### Key Features
*   **Metadata Extraction**: Uses `BeautifulSoup` to parse meta tags (title, og:title, keywords, duration) and searches `ytInitialData` scripts for the video description [packages/markitdown/src/markitdown/converters/_youtube_converter.py:80-113]().
*   **Transcript Logic**:
    *   Detects video ID from the URL query parameters [packages/markitdown/src/markitdown/converters/_youtube_converter.py:150-153]().
    *   Uses `YouTubeTranscriptApi().list(video_id)` to find available languages [packages/markitdown/src/markitdown/converters/_youtube_converter.py:154-158]().
    *   Implements a retry mechanism via `_retry_operation` (3 retries, 2s delay) [packages/markitdown/src/markitdown/converters/_youtube_converter.py:164-170]().
    *   Supports automatic translation if the requested language is unavailable [packages/markitdown/src/markitdown/converters/_youtube_converter.py:182-187]().

**Sources:** [packages/markitdown/src/markitdown/converters/_youtube_converter.py:37-196]()

---

## Error Handling and Missing Dependencies

MarkItDown handles missing external tools gracefully:

1.  **ExifTool**: If `exiftool_path` is not provided or the binary is not found, `exiftool_metadata` returns an empty dictionary, and the converter proceeds without metadata [packages/markitdown/src/markitdown/converters/_exiftool.py:17-18]().
2.  **Audio Transcription**: If the `[audio-transcription]` extra is not installed, `AudioConverter` catches the `MissingDependencyException` and simply skips the transcription portion of the output [packages/markitdown/src/markitdown/converters/_audio_converter.py:92-98]().
3.  **YouTube**: The `IS_YOUTUBE_TRANSCRIPT_CAPABLE` flag is set to `False` if the library is missing, preventing the transcript logic from executing [packages/markitdown/src/markitdown/converters/_youtube_converter.py:21-23]().

**Sources:** [packages/markitdown/src/markitdown/converters/_audio_converter.py:97-98](), [packages/markitdown/src/markitdown/converters/_exiftool.py:17-18](), [packages/markitdown/src/markitdown/converters/_youtube_converter.py:21-23]()

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py](packages/markitdown-ocr/src/markitdown_ocr/_plugin.py)
- [packages/markitdown-sample-plugin/README.md](packages/markitdown-sample-plugin/README.md)
- [packages/markitdown-sample-plugin/pyproject.toml](packages/markitdown-sample-plugin/pyproject.toml)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py)

</details>



This page documents the plugin architecture that allows third-party developers to extend MarkItDown's conversion capabilities by registering custom converters. The plugin system uses Python's entry point mechanism for discovery and provides a defined interface contract for registration and lifecycle management.

For details on specific implementations and the interface, see the following child pages:
*   **[Plugin Architecture and Registration](#4.1)** — Detailed look at `__plugin_interface_version__`, the `register_converters` function, and discovery via `importlib.metadata`.
*   **[Sample RTF Converter Plugin](#4.2)** — A walkthrough of the reference implementation for third-party authors using `striprtf`.
*   **[MarkItDown OCR Plugin](#4.3)** — Documentation for the `markitdown-ocr` package, which adds OCR capabilities to PDF, DOCX, and other formats using LLM vision services.

## Architecture Overview

The plugin system operates on a discovery-registration model where plugins are discovered at runtime through Python entry points and registered into the converter registry during `MarkItDown` initialization.

### Plugin Discovery and Registration Flow

The following diagram bridges the **Natural Language Space** of plugin initialization to the **Code Entity Space** of the `MarkItDown` class and its internal loading mechanisms.

**Title: MarkItDown Plugin Loading Sequence**
```mermaid
graph TB
    subgraph "MarkItDown_Initialization [MarkItDown.__init__]"
        Init["MarkItDown.__init__()"]
        EnableCheck{"enable_plugins<br/>parameter?"}
        EnablePlugins["self.enable_plugins()<br/>method"]
    end
    
    subgraph "Plugin_Discovery [_load_plugins]"
        LoadPlugins["_load_plugins()"]
        EntryPoints["entry_points(<br/>group='markitdown.plugin')"]
        LoadFunc["entry_point.load()"]
        PluginList["_plugins: List[Any]"]
    end
    
    subgraph "Plugin_Registration [register_converters]"
        RegisterLoop["For each plugin"]
        RegisterConverters["plugin.register_converters(<br/>markitdown, **kwargs)"]
        PluginRegister["markitdown.register_converter(<br/>converter, priority)"]
        ConverterList["self._converters: List[<br/>ConverterRegistration]"]
    end
    
    Init --> EnableCheck
    EnableCheck -->|True| EnablePlugins
    EnablePlugins --> LoadPlugins
    LoadPlugins --> EntryPoints
    EntryPoints --> LoadFunc
    LoadFunc --> PluginList
    PluginList --> RegisterLoop
    RegisterLoop --> RegisterConverters
    RegisterConverters --> PluginRegister
    PluginRegister --> ConverterList
```
**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:65-82](), [packages/markitdown/src/markitdown/_markitdown.py:225-243]()

## Entry Point Mechanism

Plugins are discovered using Python's entry point system. MarkItDown searches for entry points in the `markitdown.plugin` group.

### Entry Point Configuration
Plugins must declare an entry point in their `pyproject.toml`. For example, the sample plugin defines:
```toml
[project.entry-points."markitdown.plugin"]
sample_plugin = "markitdown_sample_plugin"
```
**Sources:** [packages/markitdown-sample-plugin/pyproject.toml:39-41]()

### Discovery Process
The `_load_plugins()` function handles discovery. It uses a global `_plugins` variable to cache results, ensuring discovery only occurs once per process. If a plugin fails to load, it is skipped with a warning to ensure the core system remains functional.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:62-82]()

## Plugin Interface Contract

Plugins must implement a specific interface to be recognized. This includes an interface version and a registration hook.

| Component | Type | Purpose |
|-----------|------|---------|
| `__plugin_interface_version__` | `int` | Declares plugin API version (currently `1`) |
| `register_converters` | `function` | Hook to call `markitdown.register_converter()` |

**Title: Plugin Interface to Code Entity Mapping**
```mermaid
classDiagram
    class PluginModule {
        +int __plugin_interface_version__
        +register_converters(markitdown, **kwargs)
    }
    class MarkItDown {
        +register_converter(converter, priority)
        -List _converters
    }
    class DocumentConverter {
        <<abstract>>
        +accepts(file_stream, stream_info)
        +convert(file_stream, stream_info)
    }
    PluginModule ..> MarkItDown : calls register_converter
    PluginModule ..> DocumentConverter : instantiates
```
**Sources:** [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-31](), [packages/markitdown/src/markitdown/_markitdown.py:634-640](), [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:16-19]()

## Enabling and Disabling Plugins

Plugins are disabled by default for security and performance. They must be explicitly enabled during `MarkItDown` instantiation or via the CLI.

### Initialization and Runtime
Plugins can be enabled via the constructor or the `enable_plugins()` method:
```python
# Enabled at init
md = MarkItDown(enable_plugins=True)

# Enabled later
md.enable_plugins()
```
**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:97-138](), [packages/markitdown/src/markitdown/_markitdown.py:225-243]()

### Command-Line Interface
The CLI supports plugins via specific flags:
*   `--use-plugins`: Enables plugin-based conversion.
*   `--list-plugins`: Enumerates all discovered plugins.

**Sources:** [packages/markitdown-sample-plugin/README.md:83-94]()

## Priority System Integration

Plugins use the same priority system as built-in converters. Lower values are tried first. This allows plugins to either complement or replace built-in logic.

| Priority Level | Value | Use Case |
|----------------|-------|----------|
| **Override** | `-1.0` | Replacing built-ins (e.g., `markitdown-ocr` uses `-1.0` to preempt standard converters) |
| **Specific** | `0.0` | Standard format converters (Default) |
| **Generic** | `10.0` | Catch-all converters (e.g., `PlainTextConverter`) |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:54-59](), [packages/markitdown/src/markitdown/_markitdown.py:634-664](), [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:49-56]()

## Configuration and Dependencies

Plugins receive the same `**kwargs` passed to the `MarkItDown` constructor (e.g., `llm_client`, `llm_model`). This allows plugins to share global resources or service clients. For instance, the OCR plugin extracts `llm_client` and `llm_model` from these arguments to initialize its `LLMVisionOCRService`.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:140-152](), [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:35-47]()

---

# Page: Plugin Architecture and Registration

# Plugin Architecture and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-sample-plugin/README.md](packages/markitdown-sample-plugin/README.md)
- [packages/markitdown-sample-plugin/pyproject.toml](packages/markitdown-sample-plugin/pyproject.toml)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py)
- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)

</details>



## Purpose and Scope

This document explains the plugin architecture in MarkItDown, which allows third-party packages to extend the system by registering custom `DocumentConverter` implementations without modifying core code. The plugin system uses Python's entry points mechanism for discovery and a standardized interface for registration.

For implementation details of the `DocumentConverter` interface that plugins must implement, see [DocumentConverter Interface](). For a complete walkthrough of the sample RTF converter plugin, see [Sample RTF Converter Plugin]().

## Plugin Interface Contract

Plugins must implement two required components that MarkItDown uses to discover and initialize converters.

### Version Declaration

Every plugin package must export a module-level variable declaring its interface version:

```python
__plugin_interface_version__ = 1
```

This variable enables future interface evolution while maintaining backward compatibility. The current and only supported version is `1`. MarkItDown validates this version during plugin loading and will skip plugins with unsupported versions.

[packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-15]()

### Registration Function

Plugins must implement and export a `register_converters()` function with the following signature:

```python
def register_converters(markitdown: MarkItDown, **kwargs) -> None:
    """
    Called during construction of MarkItDown instances to register converters provided by plugins.
    """
```

This function receives a `MarkItDown` instance and must call `markitdown.register_converter()` to attach any converters the plugin provides. The `**kwargs` parameter allows for future extensibility without breaking existing plugins.

[packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:25-31]()

**Sources:**
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-31]()
- [packages/markitdown-sample-plugin/README.md:50-62]()

## Entry Points Configuration

Plugins use Python's entry points mechanism to advertise themselves to MarkItDown. This approach allows automatic discovery without requiring users to manually import or configure plugins.

### pyproject.toml Configuration

Plugins declare themselves in their `pyproject.toml` file using the `markitdown.plugin` entry point group:

```toml
[project.entry-points."markitdown.plugin"]
sample_plugin = "markitdown_sample_plugin"
```

The entry point format is:

| Component | Description | Example |
|-----------|-------------|---------|
| Group name | `"markitdown.plugin"` (required literal) | `"markitdown.plugin"` |
| Entry point key | Arbitrary identifier for the plugin | `sample_plugin` |
| Module path | Fully qualified Python module path | `"markitdown_sample_plugin"` |

The module path must point to a package or module that exports both `__plugin_interface_version__` and `register_converters()`.

[packages/markitdown-sample-plugin/pyproject.toml:39-41]()

### Multiple Entry Points

A single package can register multiple entry points if it provides logically distinct sets of converters. Each entry point should reference a module with its own `register_converters()` implementation.

**Sources:**
- [packages/markitdown-sample-plugin/pyproject.toml:39-41]()
- [packages/markitdown-sample-plugin/README.md:65-72]()

## Plugin Discovery and Loading

The following diagram illustrates how MarkItDown discovers and loads plugins during initialization:

**Plugin Discovery Sequence**
```mermaid
sequenceDiagram
    participant User
    participant MarkItDown as "MarkItDown.__init__"
    participant Discovery as "_load_plugins()"
    participant EntryPoints as "importlib.metadata.entry_points"
    participant PluginModule as "Plugin Module"
    participant Registry as "self._converters"

    User->>MarkItDown: "MarkItDown(enable_plugins=True)"
    
    alt enable_plugins is True
        MarkItDown->>Discovery: "Call _load_plugins()"
        Discovery->>EntryPoints: "entry_points(group='markitdown.plugin')"
        EntryPoints-->>Discovery: "List of EntryPoint objects"
        
        loop For each EntryPoint
            Discovery->>PluginModule: "EntryPoint.load()"
            PluginModule-->>Discovery: "Module object"
            Discovery->>Discovery: "Append to global _plugins list"
        end
        
        MarkItDown->>MarkItDown: "Iterate loaded _plugins"
        loop For each plugin in _plugins
            MarkItDown->>PluginModule: "Call register_converters(self, **kwargs)"
            PluginModule->>MarkItDown: "self.register_converter(ConverterInstance)"
            MarkItDown->>Registry: "append(ConverterRegistration)"
        end
    end
    
    MarkItDown-->>User: "Initialized MarkItDown instance"
```

**Sources:**
- [packages/markitdown/src/markitdown/_markitdown.py:65-82]()
- [packages/markitdown/src/markitdown/_markitdown.py:137-138]()
- [packages/markitdown-sample-plugin/README.md:98-103]()

### Loading Process

Plugin loading is a two-stage process. First, the `_load_plugins()` utility function discovers and imports modules. Second, the `MarkItDown` instance invokes the registration logic.

1.  **Discovery (`_load_plugins`)**: MarkItDown uses `importlib.metadata.entry_points(group="markitdown.plugin")` to find all registered plugins. It performs a lazy load, storing them in a global `_plugins` list to avoid redundant imports. [packages/markitdown/src/markitdown/_markitdown.py:65-82]()
2.  **Module Import**: Each entry point is loaded via `entry_point.load()`. Errors during loading are caught and issued as warnings. [packages/markitdown/src/markitdown/_markitdown.py:75-80]()
3.  **Registration**: When a `MarkItDown` instance is created with `enable_plugins=True`, it iterates through the loaded plugins and calls their `register_converters` function. [packages/markitdown/src/markitdown/_markitdown.py:137-138]()

### Enabling Plugins

Plugins are disabled by default and must be explicitly enabled via the `enable_plugins` flag in the constructor or CLI. [packages/markitdown/src/markitdown/_markitdown.py:106]()

**CLI Usage:**
```bash
markitdown --use-plugins path-to-file.rtf
```

**Python API Usage:**
```python
from markitdown import MarkItDown

md = MarkItDown(enable_plugins=True)
result = md.convert("path-to-file.rtf")
```

[packages/markitdown-sample-plugin/README.md:89-103]()

**Sources:**
- [packages/markitdown/src/markitdown/_markitdown.py:65-82]()
- [packages/markitdown/src/markitdown/_markitdown.py:106]()
- [packages/markitdown/src/markitdown/_markitdown.py:137-138]()
- [packages/markitdown-sample-plugin/README.md:89-103]()

## Converter Registration Flow

The following diagram maps the plugin registration flow to specific code entities:

**Entity Mapping: Registration Flow**
```mermaid
flowchart TD
    Init["MarkItDown.__init__"]
    Discovery["_load_plugins()"]
    EP["entry_points(group='markitdown.plugin')"]
    Load["EntryPoint.load()"]
    RegCall["plugin.register_converters(self, **kwargs)"]
    RegMethod["MarkItDown.register_converter()"]
    Registry["self._converters: List[ConverterRegistration]"]
    
    Init -->|if enable_plugins| Discovery
    Discovery --> EP
    EP --> Load
    Load --> RegCall
    RegCall --> RegMethod
    RegMethod --> Registry
```

### Registration Method

Plugins register converters by calling the `MarkItDown.register_converter()` method. This method wraps the converter in a `ConverterRegistration` dataclass along with its priority.

```python
@dataclass(kw_only=True, frozen=True)
class ConverterRegistration:
    converter: DocumentConverter
    priority: float
```

[packages/markitdown/src/markitdown/_markitdown.py:85-91]()

The `register_converter()` method adds the converter to the internal `_converters` list. During conversion, MarkItDown sorts this list by priority (lower values first) to find the best match for a file. [packages/markitdown/src/markitdown/_markitdown.py:131]()

**Sources:**
- [packages/markitdown/src/markitdown/_markitdown.py:85-91]()
- [packages/markitdown/src/markitdown/_markitdown.py:131]()
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:25-31]()

## Version Compatibility

### Current Interface Version

The plugin interface is at version `1`, which is the initial and only version currently supported. This version defines:

- The `__plugin_interface_version__` variable requirement
- The `register_converters(markitdown, **kwargs)` function signature
- The use of `markitdown.plugin` entry point group

[packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-15]()

### Future Versioning

The versioning system allows MarkItDown to evolve the plugin interface. While the core `_load_plugins` logic currently appends any loaded entry point to the global list, the `MarkItDown` instance is responsible for ensuring compatibility during the registration call.

**Sources:**
- [packages/markitdown/src/markitdown/_markitdown.py:65-82]()
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-15]()

## Plugin Dependencies

### Required Dependencies

All plugins must declare a dependency on a compatible version of the `markitdown` package to ensure the base classes are available:

```toml
[project]
dependencies = [
  "markitdown>=0.1.0a1",
  # Additional dependencies...
]
```

[packages/markitdown-sample-plugin/pyproject.toml:26-29]()

### Additional Dependencies

Plugins often require external libraries for specific formats. For the RTF sample plugin, the `striprtf` library is required. These are resolved by the package manager (e.g., pip) during plugin installation. [packages/markitdown-sample-plugin/pyproject.toml:28]()

**Sources:**
- [packages/markitdown-sample-plugin/pyproject.toml:26-29]()

## Plugin Discovery Commands

### Listing Installed Plugins

MarkItDown provides a CLI command to list all discovered plugins. This allows users to verify that their environment is correctly configured before attempting a conversion.

```bash
markitdown --list-plugins
```

[packages/markitdown-sample-plugin/README.md:84-87]()

**Sources:**
- [packages/markitdown-sample-plugin/README.md:84-87]()

## Implementation Requirements

### Converter Implementation

Plugins must provide classes that inherit from `DocumentConverter` and implement `accepts()` and `convert()`:

```python
from markitdown import DocumentConverter, DocumentConverterResult, StreamInfo

class RtfConverter(DocumentConverter):
    def accepts(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> bool:
        # Return True if this converter can handle the file
        ...
    
    def convert(self, file_stream: BinaryIO, stream_info: StreamInfo, **kwargs: Any) -> DocumentConverterResult:
        # Perform the actual conversion
        ...
```

[packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:34-71]()

### Priority Configuration

Converters should specify a priority. Built-in constants like `PRIORITY_SPECIFIC_FILE_FORMAT` (0.0) and `PRIORITY_GENERIC_FILE_FORMAT` (10.0) are used to determine selection order. [packages/markitdown/src/markitdown/_markitdown.py:54-60]()

**Sources:**
- [packages/markitdown/src/markitdown/_markitdown.py:54-60]()
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:34-71]()

## Plugin Module Structure

The standard layout for a MarkItDown plugin involves a package structure that separates metadata from implementation.

| File | Purpose | Required Content |
|------|---------|------------------|
| `pyproject.toml` | Build and entry point config | `[project.entry-points."markitdown.plugin"]` |
| `_plugin.py` | Registration logic | `__plugin_interface_version__`, `register_converters()` |
| `__about__.py` | Versioning | `__version__` |

[packages/markitdown-sample-plugin/pyproject.toml:40-41]()
[packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py:4]()
[packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-14]()

**Sources:**
- [packages/markitdown-sample-plugin/pyproject.toml:40-41]()
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py:4]()
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-14]()

---

# Page: Sample RTF Converter Plugin

# Sample RTF Converter Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-sample-plugin/README.md](packages/markitdown-sample-plugin/README.md)
- [packages/markitdown-sample-plugin/pyproject.toml](packages/markitdown-sample-plugin/pyproject.toml)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py)
- [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py](packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py)

</details>



## Purpose and Scope

This document describes the `markitdown-sample-plugin` package, a reference implementation demonstrating how to create plugins for MarkItDown. The plugin extends MarkItDown with RTF (Rich Text Format) conversion capabilities using the `striprtf` library. This sample serves as a template for third-party developers building custom converters for additional file formats.

For information about the broader plugin architecture and interface requirements, see [Plugin Architecture and Registration](4.1).

**Sources**: [packages/markitdown-sample-plugin/README.md:1-112]()

---

## Plugin Architecture Overview

The sample plugin demonstrates the complete plugin lifecycle, from package structure to runtime registration. The plugin system uses Python's entry point mechanism for discovery and requires specific interface conformance for compatibility.

### Package to Code Mapping
The following diagram bridges the physical package structure to the logical code entities required by the MarkItDown plugin system.

"Package_Structure [Filesystem]"
```mermaid
graph TB
    subgraph "Package_Structure [Filesystem]"
        PyProject["pyproject.toml"]
        PluginModule["_plugin.py"]
        About["__about__.py"]
    end
    
    subgraph "Code_Entity_Space [Python Symbols]"
        InterfaceVersion["__plugin_interface_version__"]
        RegisterFunc["register_converters()"]
        RtfConverterClass["class RtfConverter"]
        EntryPoint["markitdown.plugin entry-point"]
    end
    
    PyProject -- "defines" --> EntryPoint
    PluginModule -- "exports" --> InterfaceVersion
    PluginModule -- "exports" --> RegisterFunc
    PluginModule -- "defines" --> RtfConverterClass
    
    EntryPoint -- "points to" --> PluginModule
    RegisterFunc -- "instantiates" --> RtfConverterClass
```

**Sources**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:1-72](), [packages/markitdown-sample-plugin/pyproject.toml:1-71]()

---

## Interface Requirements

The plugin exposes two required interface elements at the module level. These declarations enable MarkItDown to verify compatibility and invoke the plugin during initialization.

### Plugin Interface Version

The `__plugin_interface_version__` constant declares compatibility with the plugin API:

```python
__plugin_interface_version__ = 1
```

**Location**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-15]()

MarkItDown validates this value before loading the plugin. Currently, version `1` is the only supported interface version.

### Registration Function

The `register_converters()` function serves as the plugin's entry point. MarkItDown invokes this function during instance construction when plugins are enabled:

```python
def register_converters(markitdown: MarkItDown, **kwargs):
    """
    Called during construction of MarkItDown instances to register converters provided by plugins.
    """
    # Simply create and attach an RtfConverter instance
    markitdown.register_converter(RtfConverter())
```

**Location**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:25-31]()

The function receives the `MarkItDown` instance being constructed and must call `markitdown.register_converter()` to attach converters.

**Sources**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:13-31](), [packages/markitdown-sample-plugin/README.md:47-62]()

---

## RtfConverter Implementation

The `RtfConverter` class implements the `DocumentConverter` interface, providing RTF-to-Markdown conversion using the `striprtf` library.

### Class Structure

"RtfConverter Inheritance and Logic"
```mermaid
graph TB
    subgraph "Inheritance"
        Base["DocumentConverter (markitdown)"]
        Impl["RtfConverter (sample-plugin)"]
        Base <|-- Impl
    end
    
    subgraph "Methods"
        Accepts["accepts(file_stream, stream_info)"]
        Convert["convert(file_stream, stream_info)"]
    end
    
    subgraph "Logic"
        MimeCheck["Check ACCEPTED_MIME_TYPE_PREFIXES"]
        ExtCheck["Check ACCEPTED_FILE_EXTENSIONS"]
        StripRtf["striprtf.rtf_to_text()"]
    end
    
    Impl --> Accepts
    Impl --> Convert
    
    Accepts --> MimeCheck
    Accepts --> ExtCheck
    Convert --> StripRtf
```

**Sources**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:34-72]()

### File Type Detection

The `accepts()` method determines whether the converter can handle a given file stream. It checks both MIME type and file extension:

| Check Type | Accepted Values | Source |
|------------|----------------|--------|
| **MIME Type Prefixes** | `text/rtf`, `application/rtf` | [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:17-20]() |
| **File Extensions** | `.rtf` | [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:22]() |

**Implementation**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:39-55]()

The method first checks the file extension from `stream_info.extension`, then falls back to MIME type prefix matching from `stream_info.mimetype`. Both values are normalized to lowercase for case-insensitive comparison.

**Sources**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:17-55]()

### Conversion Process

The `convert()` method performs the actual RTF-to-Markdown transformation:

"Conversion Logic Flow"
```mermaid
flowchart LR
    Input["file_stream: BinaryIO"]
    Info["stream_info: StreamInfo"]
    
    Decode["stream_data = file_stream.read().decode(encoding)"]
    Encoding["encoding = stream_info.charset or locale.getpreferredencoding()"]
    
    StripRtf["markdown = rtf_to_text(stream_data)"]
    
    Result["DocumentConverterResult(markdown=...)"]
    
    Input --> Decode
    Info --> Encoding
    Encoding --> Decode
    Decode --> StripRtf
    StripRtf --> Result
```

**Location**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:57-71]()

The converter:
1. Extracts the character encoding from `stream_info.charset`, defaulting to `locale.getpreferredencoding()` [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:64]().
2. Decodes the binary stream to a string using the determined encoding [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:65]().
3. Passes the decoded RTF content to `rtf_to_text()` from the `striprtf` library [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:70]().
4. Returns a `DocumentConverterResult` with `title=None` and the converted text [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:68-71]().

**Sources**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:57-72]()

---

## Entry Point Configuration

The plugin registers itself with MarkItDown through the Python entry point system configured in `pyproject.toml`:

```toml
[project.entry-points."markitdown.plugin"]
sample_plugin = "markitdown_sample_plugin"
```

**Location**: [packages/markitdown-sample-plugin/pyproject.toml:39-41]()

| Configuration Element | Value | Purpose |
|----------------------|-------|---------|
| **Entry Point Group** | `markitdown.plugin` | Standard group name for MarkItDown plugin discovery [packages/markitdown-sample-plugin/pyproject.toml:40]() |
| **Plugin Key** | `sample_plugin` | Arbitrary identifier for the plugin [packages/markitdown-sample-plugin/pyproject.toml:41]() |
| **Module Path** | `markitdown_sample_plugin` | Fully-qualified module name containing plugin symbols [packages/markitdown-sample-plugin/pyproject.toml:41]() |

**Sources**: [packages/markitdown-sample-plugin/pyproject.toml:39-41](), [packages/markitdown-sample-plugin/README.md:65-72]()

---

## Package Dependencies

The plugin declares its runtime requirements in `pyproject.toml`:

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `markitdown` | `>=0.1.0a1` | Provides base classes and registration logic [packages/markitdown-sample-plugin/pyproject.toml:27]() |
| `striprtf` | (None) | Performs RTF-to-plain-text conversion [packages/markitdown-sample-plugin/pyproject.toml:28]() |

**Sources**: [packages/markitdown-sample-plugin/pyproject.toml:26-29]()

---

## Installation and Usage

### Installation Process

Install the plugin package using pip from the plugin directory:

```bash
pip install -e .
```

**Sources**: [packages/markitdown-sample-plugin/README.md:75-81]()

### Verification

Verify plugin installation using the CLI's plugin listing command:

```bash
markitdown --list-plugins
```

**Sources**: [packages/markitdown-sample-plugin/README.md:83-87]()

### Python API Usage

Enable plugins programmatically by passing `enable_plugins=True` to the `MarkItDown` constructor:

```python
from markitdown import MarkItDown

md = MarkItDown(enable_plugins=True) 
result = md.convert("path-to-file.rtf")
print(result.text_content)
```

**Sources**: [packages/markitdown-sample-plugin/README.md:95-103]()

---

## Plugin Lifecycle Diagram

The following sequence diagram illustrates the interaction between the core `MarkItDown` library and the `markitdown-sample-plugin` package.

"Plugin Lifecycle and Method Invocations"
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant MID as "MarkItDown Instance"
    participant Discovery as "importlib.metadata (Discovery)"
    participant Plugin as "markitdown_sample_plugin._plugin"
    participant Converter as "RtfConverter Instance"
    
    App->>MID: MarkItDown(enable_plugins=True)
    MID->>Discovery: entry_points(group='markitdown.plugin')
    Discovery-->>MID: [sample_plugin]
    MID->>Plugin: Check __plugin_interface_version__
    MID->>Plugin: register_converters(self)
    Plugin->>Converter: RtfConverter()
    Plugin->>MID: register_converter(Converter)
    
    App->>MID: convert("doc.rtf")
    MID->>Converter: accepts(file_stream, stream_info)
    Converter-->>MID: True
    MID->>Converter: convert(file_stream, stream_info)
    Converter->>Plugin: rtf_to_text(data)
    Converter-->>MID: DocumentConverterResult
    MID-->>App: Conversion Result
```

**Sources**: [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:1-72](), [packages/markitdown-sample-plugin/pyproject.toml:39-41](), [packages/markitdown-sample-plugin/README.md:95-103]()

---

## File Structure Summary

| File | Role |
|------|------|
| `pyproject.toml` | Package metadata and entry point declaration [packages/markitdown-sample-plugin/pyproject.toml:1-71]() |
| `README.md` | Implementation guide and usage instructions [packages/markitdown-sample-plugin/README.md:1-112]() |
| `src/markitdown_sample_plugin/__about__.py` | Package versioning [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/__about__.py:1-5]() |
| `src/markitdown_sample_plugin/_plugin.py` | Main implementation logic [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:1-72]() |

**Sources**: [packages/markitdown-sample-plugin/pyproject.toml:1-71](), [packages/markitdown-sample-plugin/src/markitdown_sample_plugin/_plugin.py:1-72]()

---

# Page: MarkItDown OCR Plugin

# MarkItDown OCR Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py](packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py)
- [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py](packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py)
- [packages/markitdown-ocr/src/markitdown_ocr/_pdf_converter_with_ocr.py](packages/markitdown-ocr/src/markitdown_ocr/_pdf_converter_with_ocr.py)
- [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py](packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py)
- [packages/markitdown-ocr/src/markitdown_ocr/_xlsx_converter_with_ocr.py](packages/markitdown-ocr/src/markitdown_ocr/_xlsx_converter_with_ocr.py)
- [packages/markitdown-ocr/tests/test_docx_converter.py](packages/markitdown-ocr/tests/test_docx_converter.py)
- [packages/markitdown-ocr/tests/test_pdf_converter.py](packages/markitdown-ocr/tests/test_pdf_converter.py)
- [packages/markitdown-ocr/tests/test_pptx_converter.py](packages/markitdown-ocr/tests/test_pptx_converter.py)

</details>



The `markitdown-ocr` plugin is an LLM Vision-based extension for MarkItDown that enables text extraction from images embedded within various document formats. It supports PDF, DOCX, PPTX, and XLSX files, providing a seamless transition from visual content to structured Markdown without requiring local machine learning libraries or binary dependencies [packages/markitdown-ocr/README.md:1-5]().

## Overview and Registration

The plugin integrates with the `MarkItDown` core through the standard plugin interface. It uses a priority-based registration strategy to override built-in converters with OCR-enhanced versions [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:20-26]().

### Registration Strategy
When `enable_plugins=True` is passed to the `MarkItDown` constructor, the system discovers this package via the `markitdown.plugin` entry point [packages/markitdown-ocr/README.md:88-90](). The `register_converters` function is called, which:
1.  **Initializes Service**: Creates an `LLMVisionOCRService` using the provided `llm_client` and `llm_model` [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:35-47]().
2.  **Sets Priority**: Registers four enhanced converters with a priority of `-1.0`. Since built-in converters use priority `0.0`, the OCR versions are selected first by the registry [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:49-68]().

### OCR Block Format
All text extracted via OCR is wrapped in a specific inline block format to distinguish it from native document text:
```text
*[Image OCR]
<extracted text>
[End OCR]*
```
[packages/markitdown-ocr/README.md:131-137]().

### Plugin Architecture Data Flow
The following diagram illustrates how the OCR plugin intercepts conversion requests and interacts with the LLM Vision service.

**OCR Plugin Interaction Diagram**
```mermaid
graph TD
    subgraph "MarkItDown Core"
        MID["MarkItDown Class"]
        Registry["Converter Registry"]
    end

    subgraph "markitdown-ocr Plugin"
        RegFunc["register_converters()"]
        OCRService["LLMVisionOCRService"]
        PDFConv["PdfConverterWithOCR"]
        DocxConv["DocxConverterWithOCR"]
        PptxConv["PptxConverterWithOCR"]
        XlsxConv["XlsxConverterWithOCR"]
    end

    subgraph "External API"
        LLM["OpenAI-Compatible API"]
    end

    MID -- "calls" --> RegFunc
    RegFunc -- "instantiates" --> OCRService
    RegFunc -- "registers (Priority -1.0)" --> PDFConv
    RegFunc -- "registers (Priority -1.0)" --> DocxConv
    RegFunc -- "registers (Priority -1.0)" --> PptxConv
    RegFunc -- "registers (Priority -1.0)" --> XlsxConv

    PDFConv -- "extract_text()" --> OCRService
    DocxConv -- "extract_text()" --> OCRService
    PptxConv -- "extract_text()" --> OCRService
    XlsxConv -- "extract_text()" --> OCRService
    OCRService -- "chat.completions.create()" --> LLM
    LLM -- "Markdown Content" --> OCRService
    OCRService -- "OCRResult" --> PDFConv
    OCRService -- "OCRResult" --> DocxConv
    OCRService -- "OCRResult" --> PptxConv
    OCRService -- "OCRResult" --> XlsxConv
```
Sources: [packages/markitdown-ocr/src/markitdown_ocr/_plugin.py:19-68](), [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:23-46](), [packages/markitdown-ocr/README.md:86-102]()

## Key Components

### LLMVisionOCRService
The `LLMVisionOCRService` acts as the abstraction layer for the LLM. It handles the conversion of image streams into base64 data URIs and manages the prompt engineering required for text extraction [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:23-46]().

*   **Prompting**: Uses a default prompt that instructs the LLM to return *only* the extracted text while maintaining layout and order [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:42-46]().
*   **Data Handling**: Converts `BinaryIO` streams into `data:image/...;base64` URIs for the `chat.completions.create` call [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:81-83]().
*   **Error Handling**: If the LLM client is missing or the API call fails, it returns an `OCRResult` with an error message, allowing the converter to skip OCR and continue with standard text extraction [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:56-61](), [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:107-108]().

Sources: [packages/markitdown-ocr/src/markitdown_ocr/_ocr_service.py:13-111]()

## OCR-Enhanced Converters

### PdfConverterWithOCR
This converter manages the complex task of interleaving native PDF text with OCR results from embedded images.

*   **Image Extraction**: It attempts multiple methods to find images: `page.images`, `page.objects`, or rendering specific page XObjects [packages/markitdown-ocr/src/markitdown_ocr/_pdf_converter_with_ocr.py:37-58]().
*   **Reading Order**: It extracts text characters (`page.chars`) and groups them into lines. It then sorts both text lines and images by their vertical (`y`) position to maintain the document's logical flow [packages/markitdown-ocr/src/markitdown_ocr/_pdf_converter_with_ocr.py:197-210]().
*   **Scanned PDF Fallback**: If a page contains no extractable text, the converter renders the entire page at 300 DPI and sends it to the OCR service as a single image [packages/markitdown-ocr/README.md:108-109]().
*   **Malformed PDF Recovery**: If `pdfplumber` fails to open a file (e.g., truncated EOF), the converter retries using PyMuPDF page rendering [packages/markitdown-ocr/README.md:109-110]().

Sources: [packages/markitdown-ocr/src/markitdown_ocr/_pdf_converter_with_ocr.py:129-210](), [packages/markitdown-ocr/README.md:105-110]()

### DocxConverterWithOCR
The DOCX converter uses a multi-stage pipeline to ensure OCR text is not escaped by the Markdown conversion process.

1.  **Image Extraction**: Extracts images via document part relationships (`doc.part.rels`) [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py:135-150]().
2.  **Placeholder Injection**: Replaces `<img>` tags in the intermediate HTML with unique tokens (e.g., `MARKITDOWNOCRBLOCK0`) [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py:97-101]().
3.  **Conversion**: Runs the standard DOCX-to-HTML-to-Markdown pipeline [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py:103-107]().
4.  **Final Swap**: Replaces the tokens with the formatted OCR blocks. This prevents the Markdown converter from escaping the asterisks or brackets in the OCR markers [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py:111-114]().

Sources: [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py:33-116]()

### PptxConverterWithOCR
Enhances the built-in PowerPoint converter by adding an OCR fallback to the existing LLM captioning feature.

*   **Dual Strategy**: It first attempts to get a description via `llm_caption`. If that fails or is unavailable, it falls back to the `LLMVisionOCRService` [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py:95-132]().
*   **Shape Support**: Processes picture shapes, placeholders with images, and images nested inside group shapes [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py:119-120]().
*   **Reading Order**: Shapes are processed in top-to-left reading order per slide [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py:167-173]().

Sources: [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py:27-186]()

### XlsxConverterWithOCR
Extracts images from Excel worksheets and preserves their spatial context relative to the data tables.

*   **Cell Anchoring**: Uses `openpyxl` anchor coordinates to determine the image's cell position (e.g., "B5") [packages/markitdown-ocr/src/markitdown_ocr/_xlsx_converter_with_ocr.py:183-194]().
*   **Layout**: Images are listed in a dedicated "Images in this sheet" section following the Markdown table for that worksheet, rather than being interleaved into rows [packages/markitdown-ocr/src/markitdown_ocr/_xlsx_converter_with_ocr.py:141-145]().

Sources: [packages/markitdown-ocr/src/markitdown_ocr/_xlsx_converter_with_ocr.py:27-147]()

## Implementation Mapping

The following diagram maps high-level features to the specific classes and methods that implement them.

**Feature-to-Code Mapping**
```mermaid
graph LR
    subgraph "Feature Space"
        ScannedPDF["Scanned PDF Detection"]
        DocxFlow["DOCX Structure Preservation"]
        ExcelContext["Excel Cell Positioning"]
        PptxImageHandling["PPTX Image Handling"]
        Fallback["LLM Caption Fallback"]
    end

    subgraph "Code Entity Space"
        PDF_OCR["PdfConverterWithOCR._ocr_full_pages"]
        DOCX_Inject["DocxConverterWithOCR._inject_placeholders"]
        XLSX_Anchor["XlsxConverterWithOCR._column_number_to_letter"]
        PPTX_GetShapeContent["PptxConverterWithOCR.get_shape_content"]
        PPTX_IsPicture["PptxConverterWithOCR._is_picture"]
    end

    ScannedPDF --> PDF_OCR
    DocxFlow --> DOCX_Inject
    ExcelContext --> XLSX_Anchor
    PptxImageHandling --> PPTX_GetShapeContent
    PptxImageHandling --> PPTX_IsPicture
    Fallback --> PPTX_GetShapeContent
```
Sources: [packages/markitdown-ocr/src/markitdown_ocr/_pdf_converter_with_ocr.py:210](), [packages/markitdown-ocr/src/markitdown_ocr/_docx_converter_with_ocr.py:160](), [packages/markitdown-ocr/src/markitdown_ocr/_xlsx_converter_with_ocr.py:207](), [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py:87](), [packages/markitdown-ocr/src/markitdown_ocr/_pptx_converter_with_ocr.py:189]()

## Test Suite

The plugin includes a comprehensive test suite located in `packages/markitdown-ocr/tests/`.

*   **Mocking**: Tests use a `MockOCRService` to simulate LLM responses without making actual API calls [packages/markitdown-ocr/tests/test_pdf_converter.py:36-42]().
*   **Layout Verification**: Tests for `PdfConverterWithOCR` verify that text and images are correctly interleaved in the output based on different PDF layouts (image at start, middle, or end) [packages/markitdown-ocr/tests/test_pdf_converter.py:66-109](). Similar tests exist for DOCX [packages/markitdown-ocr/tests/test_docx_converter.py:60-145]() and PPTX [packages/markitdown-ocr/tests/test_pptx_converter.py:66-119]().
*   **Fallback Testing**: Specific tests ensure that scanned PDFs (no text) and malformed PDFs correctly trigger the full-page rendering and OCR fallback paths [packages/markitdown-ocr/tests/test_pdf_converter.py:151-190]().
*   **Placeholder Logic**: `DocxConverterWithOCR` includes internal unit tests for its `_inject_placeholders` method to ensure correct handling of image replacement and OCR text ordering [packages/markitdown-ocr/tests/test_docx_converter.py:170-208]().

Sources: [packages/markitdown-ocr/tests/test_pdf_converter.py:1-210](), [packages/markitdown-ocr/tests/test_docx_converter.py:1-210](), [packages/markitdown-ocr/tests/test_pptx_converter.py:1-149]()

---

# Page: Integration and Deployment

# Integration and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [packages/markitdown-mcp/README.md](packages/markitdown-mcp/README.md)
- [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py](packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py)

</details>



## Purpose and Scope

This section provides an overview of the deployment options and integration patterns available for MarkItDown. It covers the primary interfaces for using MarkItDown: the Python API, the Command-Line Interface (CLI), the Model Context Protocol (MCP) server, and Docker containerization. Each interface is designed for different use cases and provides access to the same underlying conversion engine with varying levels of configuration control.

For detailed documentation on specific deployment options, see:
- [MCP Server for AI Assistants](#5.1) — Documenting the `markitdown-mcp` package and its transport modes.
- [Docker Deployment](#5.2) — Explaining the root `Dockerfile` and containerized execution.
- [Python API Usage](#5.3) — Providing comprehensive examples of programmatic integration.

## Deployment Options Overview

MarkItDown provides four distinct deployment interfaces, each optimized for different integration scenarios. All interfaces ultimately invoke the same `MarkItDown` core engine, ensuring consistent conversion behavior regardless of the entry point.

### Deployment Interface Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI Entry Point<br/>markitdown command"]
        API["Python API<br/>MarkItDown class"]
        MCP["MCP Server<br/>markitdown-mcp package"]
        Docker["Docker Container<br/>Dockerfile"]
    end
    
    subgraph "Configuration Layer"
        CLIArgs["CLI Arguments<br/>--use-plugins<br/>--docintel-endpoint"]
        APIConfig["Constructor Parameters<br/>enable_plugins<br/>llm_client, llm_model"]
        MCPConfig["MCP Tool Parameters<br/>convert_to_markdown(uri)"]
        DockerEnv["Docker Environment<br/>EXIFTOOL_PATH<br/>FFMPEG_PATH"]
    end
    
    subgraph "Core Engine"
        CoreEngine["MarkItDown Core<br/>MarkItDown class"]
        Registry["Converter Registry<br/>Priority-based selection"]
    end
    
    subgraph "Output Layer"
        CLIOut["STDOUT or file"]
        APIOut["DocumentConverterResult<br/>Python object"]
        MCPOut["JSON response<br/>MCP protocol"]
        DockerOut["STDOUT<br/>Container output"]
    end
    
    CLI --> CLIArgs
    API --> APIConfig
    MCP --> MCPConfig
    Docker --> DockerEnv
    
    CLIArgs --> CoreEngine
    APIConfig --> CoreEngine
    MCPConfig --> CoreEngine
    DockerEnv --> CLI
    
    CoreEngine --> Registry
    
    Registry --> CLIOut
    Registry --> APIOut
    Registry --> MCPOut
    Registry --> DockerOut
```

**Sources**: [packages/markitdown-mcp/README.md:11-13](), [Dockerfile:1-33](), [packages/markitdown/src/markitdown/_markitdown.py:70-138]()

### Interface Comparison

| Interface | Use Case | Configuration Method | Input Sources | Output Format | Plugin Support |
|-----------|----------|---------------------|---------------|---------------|----------------|
| **CLI** | Shell scripts, manual workflows | Command-line flags | File paths, STDIN, URIs | STDOUT or file | `--use-plugins` flag |
| **Python API** | Application integration | Constructor parameters | File paths, streams, URIs, `requests.Response` | `DocumentConverterResult` object | `enable_plugins` parameter |
| **MCP Server** | AI assistant integration (Claude, etc.) | Tool parameters via JSON-RPC | URIs (`http`, `https`, `file`, `data`) | Markdown string | `MARKITDOWN_ENABLE_PLUGINS` env var |
| **Docker** | Isolated environments, CI/CD | Env vars, volume mounts | STDIN, mounted files | STDOUT | Build-time configuration |

**Sources**: [packages/markitdown-mcp/README.md:11-13](), [packages/markitdown-mcp/README.md:25-36](), [Dockerfile:4-5]()

## Entry Point Mapping

The following diagram maps user-facing interfaces to their corresponding code implementations:

```mermaid
graph LR
    subgraph "User Commands"
        Cmd1["markitdown file.pdf"]
        Cmd2["from markitdown import MarkItDown"]
        Cmd3["markitdown-mcp --http"]
        Cmd4["docker run markitdown-mcp"]
    end
    
    subgraph "Entry Point Files"
        MainPy["markitdown package<br/>__main__.py"]
        InitPy["markitdown package<br/>__init__.py"]
        MCPMain["markitdown_mcp package"]
        Dockerfile["Dockerfile<br/>ENTRYPOINT"]
    end
    
    subgraph "Core Entities"
        MarkItDownCls["MarkItDown class<br/>_markitdown.py"]
        ConvertURI["convert_uri()<br/>_markitdown.py:175-189"]
        MCPTool["convert_to_markdown tool"]
    end
    
    Cmd1 --> MainPy
    Cmd2 --> InitPy
    Cmd3 --> MCPMain
    Cmd4 --> Dockerfile
    
    MainPy --> MarkItDownCls
    InitPy --> MarkItDownCls
    MCPMain --> MCPTool
    MCPTool --> MarkItDownCls
    Dockerfile --> MainPy
    
    MarkItDownCls --> ConvertURI
```

**Sources**: [packages/markitdown-mcp/README.md:11-13](), [Dockerfile:33](), [packages/markitdown/src/markitdown/_markitdown.py:70-138]()

## MCP Server for AI Assistants

The `markitdown-mcp` package provides a [Model Context Protocol](https://modelcontextprotocol.io/) server. This allows LLM-based agents (like Claude Desktop) to use MarkItDown as a tool.

- **Transports**: Supports STDIO (default), Streamable HTTP, and SSE [packages/markitdown-mcp/README.md:11-13]().
- **Tooling**: Exposes `convert_to_markdown(uri)` which handles `http:`, `https:`, `file:`, and `data:` URIs [packages/markitdown-mcp/README.md:13-14]().
- **Claude Integration**: Can be integrated into Claude Desktop by editing `claude_desktop_config.json` to point to the `markitdown-mcp` executable or a Docker container [packages/markitdown-mcp/README.md:57-79]().
- **Security**: By default, the HTTP/SSE server binds to `127.0.0.1`. Binding to other interfaces is discouraged due to the lack of built-in authentication [packages/markitdown-mcp/README.md:132-135]().

For details, see [MCP Server for AI Assistants](#5.1).

## Docker Deployment

The root `Dockerfile` provides a standardized environment for running MarkItDown, ensuring all system dependencies are available.

- **System Dependencies**: Pre-installs `ffmpeg` and `exiftool` which are required for media metadata extraction and processing [Dockerfile:8-10]().
- **Environment Variables**: Sets `EXIFTOOL_PATH` and `FFMPEG_PATH` so the core engine can locate these binaries regardless of the system PATH [Dockerfile:4-5]().
- **Volume Mounting**: To access local files from within the container, users must mount local directories (e.g., `-v /local/path:/workdir`) [packages/markitdown-mcp/README.md:49-55]().
- **Devcontainer**: A `.devcontainer/devcontainer.json` configuration is included to provide a consistent development environment using the project's Dockerfile and the `hatch` build tool [.devcontainer/devcontainer.json:3-19]().

For details, see [Docker Deployment](#5.2).

## Python API Usage

The Python API is the primary way to integrate MarkItDown into custom Python applications and workflows.

- **Initialization**: The `MarkItDown` class is the central orchestrator, initialized with optional LLM clients or Azure service endpoints [packages/markitdown/src/markitdown/_markitdown.py:70-138]().
- **Conversion Methods**: Provides specific methods for different input types, including `convert_local` for file paths, `convert_uri` for network resources, and `convert_stream` for raw binary data [packages/markitdown/src/markitdown/_markitdown.py:140-412]().
- **Results**: Methods return a `DocumentConverterResult` object, which encapsulates the generated `markdown` and associated metadata like the document `title` [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:122-125]().

For details, see [Python API Usage](#5.3).

---

# Page: MCP Server for AI Assistants

# MCP Server for AI Assistants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-mcp/Dockerfile](packages/markitdown-mcp/Dockerfile)
- [packages/markitdown-mcp/README.md](packages/markitdown-mcp/README.md)
- [packages/markitdown-mcp/pyproject.toml](packages/markitdown-mcp/pyproject.toml)
- [packages/markitdown-mcp/src/markitdown_mcp/__main__.py](packages/markitdown-mcp/src/markitdown_mcp/__main__.py)

</details>



This document describes the Model Context Protocol (MCP) server implementation provided by the `markitdown-mcp` package. The MCP server enables AI assistants like Claude Desktop to access MarkItDown's document conversion capabilities through a standardized protocol interface.

## Overview

The `markitdown-mcp` package provides a lightweight server implementation that exposes MarkItDown's conversion functionality as a tool. MCP (Model Context Protocol) is a standardized protocol for connecting AI assistants to external tools and data repositories.

**Key Features:**
- **Single Tool Interface**: Exposes `convert_to_markdown(uri)` supporting `http:`, `https:`, `file:`, and `data:` URIs [packages/markitdown-mcp/README.md:13]().
- **Flexible Transports**: Supports STDIO (default), Streamable HTTP, and SSE [packages/markitdown-mcp/README.md:11]().
- **Containerized Execution**: Ready-to-use Dockerfile for isolated environments [packages/markitdown-mcp/Dockerfile:1-29]().
- **Assistant Integration**: Direct compatibility with Claude Desktop and MCP Inspector [packages/markitdown-mcp/README.md:57-79]().

**Sources:** [packages/markitdown-mcp/README.md:1-13](), [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:11-17]()

## System Architecture

The MCP server is built using the `FastMCP` framework and the `Starlette` ASGI toolkit for web-based transports. It acts as a wrapper around the core `MarkItDown` class.

### MCP Server Component Architecture

```mermaid
graph TB
    subgraph "MCP_Clients"
        Claude["Claude Desktop"]
        Inspector["MCP Inspector"]
    end
    
    subgraph "markitdown-mcp_Package"
        direction TB
        Main["markitdown_mcp.__main__:main"]
        FastMCP_Inst["FastMCP('markitdown')"]
        ToolFunc["convert_to_markdown(uri)"]
        StarletteApp["create_starlette_app()"]
    end
    
    subgraph "markitdown_Core"
        MID["MarkItDown Class"]
        ConvURI["convert_uri(uri)"]
    end

    Claude -- "STDIO" --> Main
    Inspector -- "HTTP/SSE" --> StarletteApp
    Main --> FastMCP_Inst
    FastMCP_Inst --> ToolFunc
    ToolFunc --> MID
    MID --> ConvURI
```

**Key Code Entities:**

| Entity | Type | Location | Description |
| :--- | :--- | :--- | :--- |
| `mcp` | `FastMCP` | [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:17]() | The primary MCP server instance. |
| `convert_to_markdown` | `tool` | [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:20-23]() | The async tool exposed to the AI assistant. |
| `create_starlette_app` | `function` | [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:34-78]() | Factory for the web server (SSE/HTTP). |
| `StreamableHTTPSessionManager` | `class` | [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:12]() | Manages stateful/stateless HTTP sessions. |
| `SseServerTransport` | `class` | [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:7]() | Handles Server-Sent Events transport. |

**Sources:** [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:1-85]()

## Transport Implementations

The server supports three distinct transport layers selected via command-line arguments in `main()` [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:82-105]().

### 1. STDIO Transport (Default)
This is the standard mode for local integrations like Claude Desktop. It uses standard input and output for communication.
- **Execution**: Triggered by `mcp.run()` [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:136]().
- **Usage**: Simply run `markitdown-mcp` without flags [packages/markitdown-mcp/README.md:29]().

### 2. Streamable HTTP & SSE Transport
Enabled via the `--http` flag [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:90-93](). It uses `uvicorn` to host a `Starlette` application [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:130-134]().

**Route Mapping:**
- `/sse`: Handled by `handle_sse` using `SseServerTransport` [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:73]().
- `/mcp`: Handled by `handle_streamable_http` using `StreamableHTTPSessionManager` [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:74]().
- `/messages/`: Endpoint for SSE POST messages [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:75]().

**Sources:** [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:34-136](), [packages/markitdown-mcp/README.md:32-36]()

## The `convert_to_markdown` Tool

The core functionality is encapsulated in a single tool that bridges the MCP protocol to the MarkItDown conversion engine.

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "MCP Client (Claude)"
    participant Tool as "convert_to_markdown(uri)"
    participant Env as "check_plugins_enabled()"
    participant Core as "MarkItDown.convert_uri(uri)"
    
    Client->>Tool: Invoke with URI
    Tool->>Env: Check MARKITDOWN_ENABLE_PLUGINS
    Env-->>Tool: Boolean result
    Tool->>Core: Initialize & Convert
    Core-->>Tool: DocumentConverterResult
    Tool-->>Client: Markdown String
```

### Implementation Details
The tool initializes a new `MarkItDown` instance for every request, passing the result of `check_plugins_enabled()` to the `enable_plugins` parameter [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:20-23](). 

The `check_plugins_enabled()` function parses the `MARKITDOWN_ENABLE_PLUGINS` environment variable, accepting values like `true`, `1`, or `yes` [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:26-31]().

**Sources:** [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:20-31]()

## Deployment and Integration

### Docker Usage
The provided `Dockerfile` is based on `python:3.13-slim-bullseye` and includes critical system dependencies:
- `ffmpeg`: For audio transcription [packages/markitdown-mcp/Dockerfile:11]().
- `exiftool`: For metadata extraction [packages/markitdown-mcp/Dockerfile:12]().

The image defaults to enabling plugins via `ENV MARKITDOWN_ENABLE_PLUGINS=True` [packages/markitdown-mcp/Dockerfile:6]().

**Sources:** [packages/markitdown-mcp/Dockerfile:1-29]()

### Claude Desktop Integration
To integrate with Claude Desktop, modify `claude_desktop_config.json`. Using Docker is recommended for environment consistency:

```json
{
  "mcpServers": {
    "markitdown": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "markitdown-mcp:latest"]
    }
  }
}
```
*Note: To access local files, use `-v /path/to/data:/workdir` in the `args` array [packages/markitdown-mcp/README.md:81-99]().*

### Security Warnings
The server does not support authentication and runs with the privileges of the host user [packages/markitdown-mcp/README.md:134](). 
- **Localhost Binding**: By default, HTTP/SSE binds to `127.0.0.1` [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:116]().
- **Non-Localhost Warning**: If a user specifies a non-localhost address via `--host`, the server prints a prominent security warning to `stderr` regarding unauthenticated access to local files and network resources [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:117-128]().

**Sources:** [packages/markitdown-mcp/src/markitdown_mcp/__main__.py:115-128](), [packages/markitdown-mcp/README.md:132-134]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [packages/markitdown-mcp/Dockerfile](packages/markitdown-mcp/Dockerfile)
- [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py](packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py)

</details>



## Purpose and Scope

This document covers the Docker containerization of MarkItDown, including the `Dockerfile` structure, system dependencies, build process, and runtime configuration. It explains how to build Docker images, run conversions in containers, mount volumes for local file access, and configure system tools like `exiftool` and `ffmpeg`.

The repository provides two primary Docker configurations:
1.  **Root Dockerfile**: A general-purpose image for the `markitdown` CLI and plugins [Dockerfile:1-34]().
2.  **MCP Dockerfile**: A specialized image for the Model Context Protocol server [packages/markitdown-mcp/Dockerfile:1-29]().

---

## Docker Image Architecture

The MarkItDown Docker image provides a self-contained environment with all system-level dependencies pre-installed. The image is built on a minimal Python base and includes external tools required for media processing and metadata extraction.

### Architecture Overview

```mermaid
graph TB
    subgraph "Base Layer"
        BaseImage["python:3.13-slim-bullseye"]
    end
    
    subgraph "System Dependencies Layer"
        SystemPackages["System Packages"]
        FFmpeg["ffmpeg<br/>/usr/bin/ffmpeg"]
        ExifTool["exiftool<br/>/usr/bin/exiftool"]
        OptionalGit["git<br/>(conditional)"]
        
        SystemPackages --> FFmpeg
        SystemPackages --> ExifTool
        SystemPackages --> OptionalGit
    end
    
    subgraph "Python Packages Layer"
        MarkItDown["markitdown[all]<br/>/app/packages/markitdown"]
        SamplePlugin["markitdown-sample-plugin<br/>/app/packages/markitdown-sample-plugin"]
    end
    
    subgraph "Environment Configuration"
        EnvVars["Environment Variables"]
        ExifToolPath["EXIFTOOL_PATH=/usr/bin/exiftool"]
        FFmpegPath["FFMPEG_PATH=/usr/bin/ffmpeg"]
        DebianFrontend["DEBIAN_FRONTEND=noninteractive"]
        
        EnvVars --> ExifToolPath
        EnvVars --> FFmpegPath
        EnvVars --> DebianFrontend
    end
    
    subgraph "Runtime Configuration"
        Workdir["WORKDIR /app"]
        User["USER nobody:nogroup"]
        Entrypoint["ENTRYPOINT markitdown"]
    end
    
    BaseImage --> SystemPackages
    SystemPackages --> MarkItDown
    SystemPackages --> SamplePlugin
    EnvVars -.->|"configures"| MarkItDown
    Workdir --> Entrypoint
    User --> Entrypoint
```

**Sources:** [Dockerfile:1-34]()

### Image Layers

The Docker image is constructed in the following layers:

| Layer | Purpose | Components |
|-------|---------|------------|
| **Base** | Minimal Python runtime | `python:3.13-slim-bullseye` [Dockerfile:1]() |
| **System Dependencies** | External tools for media/metadata | `ffmpeg`, `exiftool`, optional `git` [Dockerfile:8-16]() |
| **Python Packages** | MarkItDown and plugins | `markitdown[all]`, `markitdown-sample-plugin` [Dockerfile:23-25]() |
| **Configuration** | Environment variables and permissions | `EXIFTOOL_PATH`, `FFMPEG_PATH`, user settings [Dockerfile:3-5, 27-31]() |
| **Runtime** | Working directory and entry point | `/app`, `markitdown` CLI [Dockerfile:21, 33]() |

**Sources:** [Dockerfile:1-34]()

---

## Building the Docker Image

### Basic Build

Build the image using the `Dockerfile` in the repository root:

```bash
docker build -t markitdown:latest .
```

The build process:
1. Pulls `python:3.13-slim-bullseye` base image [Dockerfile:1]().
2. Installs `ffmpeg` and `exiftool` via `apt-get` [Dockerfile:8-10]().
3. Copies the repository contents to `/app` [Dockerfile:21-22]().
4. Installs `markitdown[all]` and `markitdown-sample-plugin` packages [Dockerfile:23-25]().
5. Configures the container to run as `nobody:nogroup` [Dockerfile:27-31]().
6. Sets `markitdown` CLI as the entry point [Dockerfile:33]().

### Build Arguments

The `Dockerfile` supports build-time arguments for customization:

| Argument | Default | Purpose |
|----------|---------|---------|
| `INSTALL_GIT` | `false` | Install `git` for development use cases [Dockerfile:12]() |
| `USERID` | `nobody` | User ID for running the container [Dockerfile:28]() |
| `GROUPID` | `nogroup` | Group ID for running the container [Dockerfile:29]() |

**Sources:** [Dockerfile:12-31]()

### .dockerignore Configuration

The build context is filtered by `.dockerignore` to include only the `packages/` directory, reducing build time and image size:

```
*
!packages/
```

This ensures that only the source code for the various packages is sent to the Docker daemon, excluding local virtual environments or temporary files.

**Sources:** [.dockerignore:1-3]()

---

## Devcontainer Configuration

The repository includes a `.devcontainer` configuration for Visual Studio Code, which leverages the root `Dockerfile` but enables additional development features.

### Configuration Details
- **Context**: Sets the run context to the repository root [devcontainer.json:7]().
- **Dockerfile**: Points to the root `Dockerfile` [devcontainer.json:9]().
- **Arguments**: Sets `INSTALL_GIT` to `true` to ensure development tools are available [devcontainer.json:11]().
- **Features**: Installs the `hatch` feature for package management [devcontainer.json:18]().
- **User**: Connects as `root` for development flexibility [devcontainer.json:31]().

**Sources:** [.devcontainer/devcontainer.json:1-33]()

---

## Running Conversions in Docker

### Standard Input/Output

The default entry point accepts file content via standard input and outputs Markdown to standard output:

```bash
docker run --rm -i markitdown:latest < ~/your-file.pdf > output.md
```

This pattern uses `-i` to enable interactive mode for `stdin` and pipes the output back to the host.

### Command Syntax Diagram

```mermaid
graph LR
    subgraph "Host System"
        InputFile["Input File<br/>~/your-file.pdf"]
        OutputFile["Output File<br/>output.md"]
    end
    
    subgraph "Docker Container"
        Entrypoint["ENTRYPOINT<br/>markitdown"]
        CLI["markitdown CLI"]
    end
    
    subgraph "Processing Flow"
        Stdin["stdin"]
        Stdout["stdout"]
    end
    
    InputFile -->|"< redirect"| Stdin
    Stdin --> Entrypoint
    Entrypoint --> CLI
    CLI --> Stdout
    Stdout -->|"> redirect"| OutputFile
```

**Sources:** [Dockerfile:33-34]()

---

## Volume Mounting for Local Files

When working with local files, mount directories into the container using Docker volumes. This is essential for processing files by path rather than via `stdin`.

### Basic Volume Mount

Mount a local directory to `/workdir` in the container:

```bash
docker run --rm -v $(pwd):/workdir markitdown:latest /workdir/file.pdf
```

### Volume Mount Architecture

```mermaid
graph TB
    subgraph "Host Filesystem"
        HostDir["/home/user/data"]
        HostFile1["example.pdf"]
        HostFile2["document.docx"]
        
        HostDir --> HostFile1
        HostDir --> HostFile2
    end
    
    subgraph "Docker Container"
        ContainerMount["/workdir<br/>(mounted volume)"]
        ContainerFile1["/workdir/example.pdf"]
        ContainerFile2["/workdir/document.docx"]
        
        ContainerMount --> ContainerFile1
        ContainerMount --> ContainerFile2
        
        MarkItDownCLI["markitdown CLI"]
        
        ContainerFile1 -.->|"reads"| MarkItDownCLI
        ContainerFile2 -.->|"reads"| MarkItDownCLI
    end
    
    HostDir -->|"-v volume mount"| ContainerMount
```

---

## System Dependencies

The Docker image includes system-level dependencies required for media processing and metadata extraction.

### Installed System Packages

| Package | Binary Path | Used By |
|---------|-------------|---------|
| `ffmpeg` | `/usr/bin/ffmpeg` | Audio conversion and transcription [Dockerfile:9]() |
| `exiftool` | `/usr/bin/exiftool` | Metadata extraction for images/audio [Dockerfile:10]() |

### Environment Variables for Tools

The image pre-configures environment variables so the Python code can locate these binaries:
- `EXIFTOOL_PATH`: Set to `/usr/bin/exiftool` [Dockerfile:4]().
- `FFMPEG_PATH`: Set to `/usr/bin/ffmpeg` [Dockerfile:5]().

These variables are critical for converters that rely on external tools. For example, `OutlookMsgConverter` uses `olefile` to extract data [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:24-30](), and other converters use `exiftool` or `ffmpeg` to process media metadata and content.

**Sources:** [Dockerfile:3-10](), [packages/markitdown/src/markitdown/converters/_outlook_msg_converter.py:24-30]()

---

## MCP Server Docker Deployment

The `markitdown-mcp` package includes its own `Dockerfile` optimized for running as a Model Context Protocol server.

### MCP Dockerfile Specifics
- **Base Image**: `python:3.13-slim-bullseye` [packages/markitdown-mcp/Dockerfile:1]().
- **Plugins**: Sets `MARKITDOWN_ENABLE_PLUGINS=True` by default [packages/markitdown-mcp/Dockerfile:6]().
- **Working Directory**: Uses `/workdir` for file operations [packages/markitdown-mcp/Dockerfile:20]().
- **Entrypoint**: Runs `markitdown-mcp` [packages/markitdown-mcp/Dockerfile:28]().

**Sources:** [packages/markitdown-mcp/Dockerfile:1-29]()

---

# Page: Python API Usage

# Python API Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/markitdown/README.md](packages/markitdown/README.md)
- [packages/markitdown/src/markitdown/_markitdown.py](packages/markitdown/src/markitdown/_markitdown.py)
- [packages/markitdown/src/markitdown/_stream_info.py](packages/markitdown/src/markitdown/_stream_info.py)
- [packages/markitdown/src/markitdown/_uri_utils.py](packages/markitdown/src/markitdown/_uri_utils.py)
- [packages/markitdown/tests/test_files/rlink.docx](packages/markitdown/tests/test_files/rlink.docx)
- [packages/markitdown/tests/test_module_misc.py](packages/markitdown/tests/test_module_misc.py)
- [packages/markitdown/tests/test_module_vectors.py](packages/markitdown/tests/test_module_vectors.py)

</details>



This page documents how to use MarkItDown programmatically as a Python library within your applications. For command-line usage, see [Command Line Interface](#1.3). For deployment as an MCP server, see [MCP Server for AI Assistants](#5.1).

## Purpose and Scope

The Python API provides programmatic access to MarkItDown's document conversion capabilities. This enables integration into data pipelines, web applications, batch processing systems, and LLM-based workflows. The API supports synchronous conversion of various document types to Markdown, with extensive configuration options for external integrations and custom converters.

**Sources:** [README.md:149-156](), [packages/markitdown/src/markitdown/_markitdown.py:94-777]()

---

## Core API Components

The `MarkItDown` class is the primary entry point. Initialization registers built-in converters by default, with optional plugin support. The `convert()` method dispatches to specialized handlers based on input type, all returning `DocumentConverterResult` objects.

Title: MarkItDown Python API Structure
```mermaid
graph TB
    subgraph "User_Code"
        UserApp["Python Application"]
    end
    
    subgraph "MarkItDown_Class"
        Init["MarkItDown.__init__()<br/>[packages/markitdown/src/markitdown/_markitdown.py:98-140]"]
        EnableBuiltins["MarkItDown.enable_builtins()<br/>[packages/markitdown/src/markitdown/_markitdown.py:141-223]"]
        EnablePlugins["MarkItDown.enable_plugins()<br/>[packages/markitdown/src/markitdown/_markitdown.py:225-243]"]
        Convert["MarkItDown.convert()<br/>[packages/markitdown/src/markitdown/_markitdown.py:245-293]"]
        RegisterConv["MarkItDown.register_converter()<br/>[packages/markitdown/src/markitdown/_markitdown.py:634-664]"]
    end
    
    subgraph "Conversion_Methods"
        ConvertLocal["MarkItDown.convert_local()<br/>[packages/markitdown/src/markitdown/_markitdown.py:295-330]"]
        ConvertStream["MarkItDown.convert_stream()<br/>[packages/markitdown/src/markitdown/_markitdown.py:332-377]"]
        ConvertUri["MarkItDown.convert_uri()<br/>[packages/markitdown/src/markitdown/_markitdown.py:398-457]"]
        ConvertResponse["MarkItDown.convert_response()<br/>[packages/markitdown/src/markitdown/_markitdown.py:459-529]"]
    end
    
    subgraph "Result_Entity"
        Result["DocumentConverterResult<br/>text_content, title"]
    end
    
    UserApp -->|"MarkItDown(**kwargs)"| Init
    Init -->|"Default: True"| EnableBuiltins
    Init -->|"Optional"| EnablePlugins
    
    UserApp -->|"convert(source)"| Convert
    Convert -->|"str path"| ConvertLocal
    Convert -->|"BinaryIO"| ConvertStream
    Convert -->|"str URI"| ConvertUri
    Convert -->|"requests.Response"| ConvertResponse
    
    ConvertLocal --> Result
    ConvertStream --> Result
    ConvertUri --> Result
    ConvertResponse --> Result
    
    UserApp -->|"Optional"| RegisterConv
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:94-293](), [packages/markitdown/src/markitdown/_base_converter.py:45-63]()

---

## Basic Usage Patterns

### Minimal Example

```python
from markitdown import MarkItDown

md = MarkItDown()
result = md.convert("document.pdf")
print(result.text_content)
```

The simplest usage: instantiate `MarkItDown` with defaults and call `convert()` with a file path. The method returns a `DocumentConverterResult` object with `text_content` (or the `markdown` property) containing the Markdown output.

**Sources:** [packages/markitdown/README.md:37-43](), [packages/markitdown/src/markitdown/_markitdown.py:245-293]()

### Converting Multiple Input Types

```python
from markitdown import MarkItDown
from pathlib import Path
import io

md = MarkItDown()

# File path as string
result = md.convert("document.docx")

# File path as Path object
result = md.convert(Path("document.docx"))

# URL
result = md.convert("https://example.com/document.pdf")

# Binary stream (Note: Must be binary mode)
with open("document.xlsx", "rb") as f:
    result = md.convert(f)

# In-memory binary stream
data = b"<html><body>Test</body></html>"
result = md.convert(io.BytesIO(data))

# requests.Response object
import requests
response = requests.get("https://example.com/file.pdf")
result = md.convert(response)
```

The `convert()` method automatically dispatches to the appropriate handler based on input type: `convert_local()` for paths, `convert_stream()` for binary streams, `convert_uri()` for URLs, and `convert_response()` for HTTP responses.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:245-293](), [packages/markitdown/tests/test_module_vectors.py:57-124]()

---

## Initialization and Configuration

Title: MarkItDown Configuration and Internal State
```mermaid
graph LR
    subgraph "MarkItDown_Initialization"
        Constructor["MarkItDown.__init__(**kwargs)"]
        
        subgraph "Configuration_Parameters"
            EnableB["enable_builtins: bool"]
            EnableP["enable_plugins: bool"]
            LLMClient["llm_client: Any"]
            LLMModel["llm_model: str"]
            LLMPrompt["llm_prompt: str"]
            ExifPath["exiftool_path: str"]
            StyleMap["style_map: str"]
            DocIntelEP["docintel_endpoint: str"]
            CUEndpoint["cu_endpoint: str"]
            ReqSession["requests_session"]
        end
        
        subgraph "Internal_State"
            Converters["_converters: List[ConverterRegistration]"]
            Magika["_magika: Magika"]
            Session["_requests_session: Session"]
        end
    end
    
    Constructor --> EnableB
    Constructor --> EnableP
    Constructor --> LLMClient
    Constructor --> LLMModel
    Constructor --> LLMPrompt
    Constructor --> ExifPath
    Constructor --> StyleMap
    Constructor --> DocIntelEP
    Constructor --> CUEndpoint
    Constructor --> ReqSession
    
    EnableB -->|"registers via enable_builtins()"| Converters
    DocIntelEP -->|"registers DocumentIntelligenceConverter"| Converters
    CUEndpoint -->|"registers ContentUnderstandingConverter"| Converters
    Constructor -->|"creates [packages/markitdown/src/markitdown/_markitdown.py:121]"| Magika
    ReqSession -->|"or creates default [packages/markitdown/src/markitdown/_markitdown.py:110]"| Session
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:98-132](), [packages/markitdown/src/markitdown/_markitdown.py:141-223]()

### Configuration Options Reference

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `enable_builtins` | `bool \| None` | Enable built-in converters | `True` |
| `enable_plugins` | `bool \| None` | Enable third-party plugins | `False` |
| `llm_client` | `Any` | OpenAI-compatible client for image captioning/OCR | `None` |
| `llm_model` | `str` | Model name for LLM captions (e.g., "gpt-4o") | `None` |
| `llm_prompt` | `str` | Custom prompt for image captioning | `None` |
| `exiftool_path` | `str` | Path to ExifTool binary | Auto-detected |
| `style_map` | `str` | Mammoth style mapping for DOCX conversion | `None` |
| `docintel_endpoint` | `str` | Azure Document Intelligence endpoint URL | `None` |
| `cu_endpoint` | `str` | Azure Content Understanding endpoint URL | `None` |
| `requests_session` | `requests.Session` | Custom HTTP session | New `Session()` |

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:98-132](), [packages/markitdown/src/markitdown/_markitdown.py:141-223]()

### Disabling Built-in Converters

```python
# Start with no converters
md = MarkItDown(enable_builtins=False)

# Manually enable later
md.enable_builtins(llm_client=client, llm_model="gpt-4o")

# Or register only specific converters manually
from markitdown.converters import PdfConverter, DocxConverter
md.register_converter(PdfConverter())
md.register_converter(DocxConverter())
```

Set `enable_builtins=False` to start with an empty converter registry. This is useful for performance-critical applications that only need specific converters or for testing custom converters in isolation.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:101-136](), [packages/markitdown/src/markitdown/_markitdown.py:141-223]()

---

## External Service Integration

### LLM Integration for Image Descriptions and OCR

```python
from markitdown import MarkItDown
from openai import OpenAI

client = OpenAI()
md = MarkItDown(
    enable_plugins=True, # Required if using markitdown-ocr plugin
    llm_client=client,
    llm_model="gpt-4o",
    llm_prompt="Describe this image in detail."
)

# Image files get LLM-generated descriptions
# If markitdown-ocr is installed, PDF/Office images are also processed
result = md.convert("document_with_images.pdf")
```

When `llm_client` and `llm_model` are configured, image-aware converters generate AI-powered descriptions. If the `markitdown-ocr` plugin is enabled, it uses these same credentials to perform OCR on embedded images in documents.

**Sources:** [README.md:145-160](), [packages/markitdown/src/markitdown/_markitdown.py:149-151]()

### Azure Content Understanding and Document Intelligence

```python
from markitdown import MarkItDown

md = MarkItDown(
    cu_endpoint="https://your-resource.cognitiveservices.azure.com/",
    cu_analyzer_id="my-custom-analyzer",
    # Or for Document Intelligence:
    # docintel_endpoint="https://your-resource.cognitiveservices.azure.com/",
)

# Cloud-based conversion with high fidelity
result = md.convert("complex_report.pdf")
```

Azure Content Understanding (CU) and Document Intelligence provide superior conversion quality. When `cu_endpoint` or `docintel_endpoint` are provided, the respective cloud converters are registered.

**Sources:** [README.md:162-175](), [packages/markitdown/src/markitdown/_markitdown.py:210-221]()

---

## Working with StreamInfo

Title: StreamInfo Detection and Override Flow
```mermaid
graph TB
    subgraph "StreamInfo_Flow"
        Source["Input Source"]
        BaseGuess["Base StreamInfo<br/>from source metadata"]
        UserInfo["Optional StreamInfo<br/>from user"]
        Merge["copy_and_update()<br/>[packages/markitdown/src/markitdown/_stream_info.py:20]"]
        MagikaGuess["_get_stream_info_guesses()<br/>[packages/markitdown/src/markitdown/_markitdown.py:666]"]
        GuessChain["StreamInfo Guesses[]"]
        Converters["Converter Selection"]
    end
    
    Source -->|"extract metadata"| BaseGuess
    UserInfo --> Merge
    BaseGuess --> Merge
    Merge --> MagikaGuess
    MagikaGuess --> GuessChain
    GuessChain -->|"iterate"| Converters
    
    subgraph "StreamInfo_Attributes"
        Mimetype["mimetype: str"]
        Extension["extension: str"]
        Charset["charset: str"]
        Filename["filename: str"]
        LocalPath["local_path: str"]
        URL["url: str"]
    end
```

`StreamInfo` carries type hints through the conversion pipeline. Users can provide explicit hints to override auto-detection.

**Sources:** [packages/markitdown/src/markitdown/_stream_info.py:6-32](), [packages/markitdown/src/markitdown/_markitdown.py:666-777]()

### Providing Type Hints

```python
from markitdown import MarkItDown, StreamInfo
import io

md = MarkItDown()

# Override file type detection for extensionless files
result = md.convert(
    "document_without_extension",
    stream_info=StreamInfo(extension=".docx")
)

# Provide MIME type for stream
data = b"..." 
result = md.convert(
    io.BytesIO(data),
    stream_info=StreamInfo(mimetype="application/pdf")
)
```

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:245-293](), [packages/markitdown/tests/test_module_vectors.py:72-80]()

---

## Input Method Details

### convert_local() - File Paths
`convert_local()` opens files in binary mode and extracts metadata like path and extension. It handles `pathlib.Path` objects as well as strings.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:295-330]()

### convert_stream() - Binary Streams
`convert_stream()` accepts any binary file-like object. Non-seekable streams are automatically buffered into `BytesIO` for processing to support converters that require random access.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:332-377]()

### convert_uri() - URIs
Handles `http/https`, `file`, and `data` URI schemes. For `http`, it uses the internal `requests.Session`. For `file`, it converts the URI to a local path using `file_uri_to_path`.

**Sources:** [packages/markitdown/src/markitdown/_markitdown.py:398-457](), [packages/markitdown/src/markitdown/_uri_utils.py:8-16]()

---

## Error Handling

Title: Exception Hierarchy in Conversion
```mermaid
graph TB
    Convert["MarkItDown.convert() call"]
    
    subgraph "Exception_Types"
        Unsupported["UnsupportedFormatException<br/>No converter accepted file"]
        Failed["FileConversionException<br/>Converter(s) threw exceptions"]
        TypeError["TypeError<br/>Invalid source type"]
    end
    
    subgraph "Failed_Details"
        Attempts["attempts: List[FailedConversionAttempt]"]
    end
    
    Convert -->|"no accepts=True"| Unsupported
    Convert -->|"converter raised exception"| Failed
    Convert -->|"wrong source type"| TypeError
    
    Failed --> Attempts
```

**Sources:** [packages/markitdown/src/markitdown/_exceptions.py:5-41](), [packages/markitdown/src/markitdown/_markitdown.py:617-624]()

### Exception Handling Examples

```python
from markitdown import (
    MarkItDown,
    UnsupportedFormatException,
    FileConversionException
)

md = MarkItDown()

try:
    result = md.convert("corrupted.docx")
except FileConversionException as e:
    # Access detailed failure info
    for attempt in e.attempts:
        print(f"Converter {attempt.converter} failed: {attempt.exc_info[1]}")
except UnsupportedFormatException:
    print("No converter found for this format")
```

**Sources:** [packages/markitdown/src/markitdown/_exceptions.py:19-41](), [packages/markitdown/src/markitdown/_markitdown.py:617-624]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [packages/markitdown/pyproject.toml](packages/markitdown/pyproject.toml)

</details>



This document provides guidance for developers who want to contribute to MarkItDown, modify its code, or extend its functionality. It covers development environment setup, project structure, build system configuration, and the development workflow.

For detailed information about:
- Testing infrastructure and test organization, see [Testing Framework](#6.1)
- Continuous integration and code quality tools, see [CI/CD and Quality Assurance](#6.2)
- Package configuration and dependency management, see [Project Configuration](#6.3)

---

## Development Environment Setup

### Prerequisites

MarkItDown requires Python 3.10 or higher. The project uses `hatch` as its build backend and environment management tool, as configured in [packages/markitdown/pyproject.toml:1-3]().

**Sources**: [packages/markitdown/pyproject.toml:10-10]()

### Installation for Development

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/microsoft/markitdown.git
cd markitdown

# Install in development mode with all optional dependencies
cd packages/markitdown
pip install -e ".[all]"
```

The `[all]` extra installs all optional dependency groups, enabling development and testing of all converters. The optional dependency groups defined in [packages/markitdown/pyproject.toml:35-63]() are:

| Group | Dependencies | Purpose |
|-------|-------------|---------|
| `all` | All dependencies | Full feature set |
| `pptx` | `python-pptx` | PowerPoint files |
| `docx` | `mammoth`, `lxml` | Word documents |
| `xlsx` | `pandas`, `openpyxl` | Excel (modern) |
| `xls` | `pandas`, `xlrd` | Excel (legacy) |
| `pdf` | `pdfminer.six`, `pdfplumber` | PDF files |
| `outlook` | `olefile` | Outlook MSG files |
| `audio-transcription` | `pydub`, `SpeechRecognition` | Audio files |
| `youtube-transcription` | `youtube-transcript-api` | YouTube videos |
| `az-doc-intel` | `azure-ai-documentintelligence`, `azure-identity` | Azure Document Intelligence |
| `az-content-understanding` | `azure-ai-contentunderstanding`, `azure-identity` | Azure Content Understanding |

**Sources**: [packages/markitdown/pyproject.toml:35-63]()

### Using Hatch Environments

The project defines hatch environments for different development tasks:

```bash
# Run tests in the default environment (includes all features)
hatch test

# Type checking environment
hatch env run types:check
```

The `hatch-test` environment includes `openai` as an extra dependency for testing LLM integration features [packages/markitdown/pyproject.toml:79-83]().

**Sources**: [packages/markitdown/pyproject.toml:76-93]()

---

## Project Structure

The MarkItDown repository is organized as a monorepo with multiple packages:

### Repository Layout

```mermaid
graph TB
    Root["markitdown/"]
    
    Root --> Packages["packages/"]
    Root --> Tests["tests/"]
    Root --> CI[".github/"]
    Root --> Docker["Dockerfile"]
    Root --> PreCommit[".pre-commit-config.yaml"]
    
    Packages --> MarkItDown["markitdown/"]
    Packages --> MCP["markitdown-mcp/"]
    Packages --> SamplePlugin["markitdown-sample-plugin/"]
    Packages --> OCRPlugin["markitdown-ocr/"]
    
    MarkItDown --> Src["src/markitdown/"]
    MarkItDown --> PyProject["pyproject.toml"]
    
    Src --> MainModule["__main__.py"]
    Src --> CoreModule["_markitdown.py"]
    Src --> StreamInfo["_stream_info.py"]
    Src --> ConvertersDir["converters/"]
    
    ConvertersDir --> BaseConverter["_base_converter.py"]
    ConvertersDir --> DocxConverter["_docx_converter.py"]
    ConvertersDir --> PdfConverter["_pdf_converter.py"]
    ConvertersDir --> OtherConverters["...(15+ converters)"]
```

**Key directories and files**:

| Path | Purpose |
|------|---------|
| `packages/markitdown/src/markitdown/` | Core library code |
| `packages/markitdown/src/markitdown/__main__.py` | CLI entry point |
| `packages/markitdown/src/markitdown/_markitdown.py` | Main `MarkItDown` class |
| `packages/markitdown/src/markitdown/_stream_info.py` | File type detection |
| `packages/markitdown/src/markitdown/converters/` | Converter implementations |
| `packages/markitdown/pyproject.toml` | Package configuration |
| `packages/markitdown-mcp/` | MCP server implementation |
| `packages/markitdown-sample-plugin/` | Example plugin |
| `packages/markitdown-ocr/` | OCR extension plugin |
| `tests/` | Test suite with test vectors |

**Sources**: Project structure observation; [packages/markitdown/pyproject.toml:71-74]()

---

## Build System Configuration

MarkItDown uses `hatch` as its build backend, configured in `pyproject.toml`.

### Build Configuration Diagram

```mermaid
graph TB
    PyProject["pyproject.toml"]
    
    PyProject --> BuildSystem["[build-system]<br/>hatchling"]
    PyProject --> Project["[project]<br/>Metadata"]
    PyProject --> Scripts["[project.scripts]<br/>markitdown CLI"]
    PyProject --> OptionalDeps["[project.optional-dependencies]<br/>Feature groups"]
    PyProject --> HatchEnvs["[tool.hatch.envs]<br/>Development environments"]
    PyProject --> Coverage["[tool.coverage]<br/>Test coverage"]
    
    Project --> Version["dynamic = ['version']"]
    Version --> VersionPath["[tool.hatch.version]<br/>path = 'src/markitdown/__about__.py'"]
    
    Scripts --> MainEntry["markitdown = 'markitdown.__main__:main'"]
    
    HatchEnvs --> DefaultEnv["default<br/>features = ['all']"]
    HatchEnvs --> TestEnv["hatch-test<br/>features = ['all']<br/>+ openai"]
    HatchEnvs --> TypesEnv["types<br/>mypy checking"]
    
    Coverage --> CoverageRun["[tool.coverage.run]<br/>source_pkgs"]
    Coverage --> CoveragePaths["[tool.coverage.paths]<br/>Path mappings"]
    Coverage --> CoverageReport["[tool.coverage.report]<br/>Exclusions"]
```

**Sources**: [packages/markitdown/pyproject.toml:1-115]()

### Key Configuration Sections

#### Project Metadata

The `[project]` section defines core package information:

- **Name**: `markitdown` [packages/markitdown/pyproject.toml:6-6]()
- **Python requirement**: `>=3.10` [packages/markitdown/pyproject.toml:10-10]()
- **Core dependencies**: `beautifulsoup4`, `requests`, `markdownify`, `magika`, `charset-normalizer`, `defusedxml` [packages/markitdown/pyproject.toml:26-33]()

**Sources**: [packages/markitdown/pyproject.toml:5-33]()

#### Version Management

Version is dynamically read from `src/markitdown/__about__.py`:

```toml
[tool.hatch.version]
path = "src/markitdown/__about__.py"
```

This file contains a single `__version__` variable that hatch extracts during build.

**Sources**: [packages/markitdown/pyproject.toml:70-71]()

#### Entry Points

The CLI command is registered via `[project.scripts]`:

```toml
[project.scripts]
markitdown = "markitdown.__main__:main"
```

This creates the `markitdown` command that invokes the `main()` function in `__main__.py`.

**Sources**: [packages/markitdown/pyproject.toml:73-74]()

#### Test Coverage Configuration

Coverage tracking is configured with path mappings for distributed testing:

- **Source packages**: `markitdown`, `tests` [packages/markitdown/pyproject.toml:95-96]()
- **Branch coverage**: Enabled [packages/markitdown/pyproject.toml:97-97]()
- **Exclusions**: `__about__.py`, conditional type checking blocks [packages/markitdown/pyproject.toml:99-112]()

**Sources**: [packages/markitdown/pyproject.toml:95-112]()

---

## Development Workflow

### Typical Development Cycle

```mermaid
flowchart TD
    Clone["git clone repository"]
    
    Clone --> Install["pip install -e '.[all]'<br/>Install with all features"]
    
    Install --> Branch["git checkout -b feature-branch"]
    
    Branch --> Develop["Edit code in<br/>src/markitdown/"]
    
    Develop --> TestLocal["hatch test<br/>Run test suite"]
    
    TestLocal --> TypeCheck["hatch env run types:check<br/>Type validation"]
    
    TypeCheck --> PreCommit["pre-commit run --all-files<br/>Code quality checks"]
    
    PreCommit --> Commit["git commit"]
    
    Commit --> Push["git push origin feature-branch"]
    
    Push --> PR["Create pull request"]
    
    PR --> CI["GitHub Actions CI<br/>Automated testing"]
    
    CI --> Review["Code review"]
    
    Review --> Merge["Merge to main"]
    
    TestLocal -.Failures.-> Develop
    TypeCheck -.Errors.-> Develop
    PreCommit -.Issues.-> Develop
    CI -.Failures.-> Develop
```

**Sources**: Project workflow observation; [.github/workflows/tests.yml:1-19](); [.github/workflows/pre-commit.yml:1-21]()

### Running Tests Locally

The test suite uses pytest and is configured to run with all optional dependencies:

```bash
# Run all tests
hatch test

# Run specific test file
hatch test tests/test_markitdown.py

# Run with coverage report
hatch test --cover
```

The `hatch-test` environment automatically includes all features plus `openai` for LLM testing [packages/markitdown/pyproject.toml:79-83]().

For detailed test organization and test vectors, see [Testing Framework](#6.1).

**Sources**: [packages/markitdown/pyproject.toml:79-83]()

### Type Checking

The project includes mypy type checking configuration:

```bash
# Run type checker
hatch env run types:check
```

This runs mypy with options to install types and ignore missing imports [packages/markitdown/pyproject.toml:92-93]().

**Sources**: [packages/markitdown/pyproject.toml:85-93]()

---

## Code Organization Patterns

### Adding a New Converter

When adding a new file format converter:

1. Create converter file in `src/markitdown/converters/`
2. Inherit from `DocumentConverter` base class
3. Implement `accepts(self, stream_info: StreamInfo) -> bool` method
4. Implement `convert(self, stream: BinaryIO, stream_info: StreamInfo) -> DocumentConverterResult` method
5. Register converter in `_markitdown.py` with appropriate priority
6. Add optional dependencies to `pyproject.toml` if needed
7. Create test vectors in `tests/test_vectors/`

See existing converters in `packages/markitdown/src/markitdown/converters/` for patterns.

**Sources**: Converter implementation pattern observation

### Dependency Management

When adding new optional dependencies:

1. Add dependency to appropriate optional group in `[project.optional-dependencies]` [packages/markitdown/pyproject.toml:35-63]()
2. Import the dependency inside converter methods, not at module level
3. Handle `ImportError` and raise `MissingDependencyException` with installation instructions
4. Update `[all]` group if dependency should be included in full installation

**Sources**: [packages/markitdown/pyproject.toml:35-63]()

---

## Build and Distribution

### Building the Package

```bash
# Build source distribution and wheel
hatch build

# Build specific target
hatch build --target sdist
hatch build --target wheel
```

The build configuration specifies that only `src/markitdown` should be included in source distributions [packages/markitdown/pyproject.toml:114-115]().

**Sources**: [packages/markitdown/pyproject.toml:114-115]()

### Package Metadata

Package classifiers indicate:
- Development status: Beta [packages/markitdown/pyproject.toml:17-17]()
- Python versions: 3.10, 3.11, 3.12, 3.13 [packages/markitdown/pyproject.toml:19-22]()
- Implementation: CPython and PyPy [packages/markitdown/pyproject.toml:23-24]()

**Sources**: [packages/markitdown/pyproject.toml:16-25]()

---

## Quality Assurance Tools

MarkItDown uses several tools to ensure code quality:

- **Pre-commit Hooks**: Configured in `.pre-commit-config.yaml` to run `black` for code formatting [.pre-commit-config.yaml:1-6]().
- **GitHub Actions**: Automated workflows for running tests on pull requests [.github/workflows/tests.yml:1-19]() and verifying pre-commit standards [.github/workflows/pre-commit.yml:1-21]().

For more details, see [CI/CD and Quality Assurance](#6.2).

**Sources**: [.pre-commit-config.yaml:1-6](), [.github/workflows/tests.yml:1-19](), [.github/workflows/pre-commit.yml:1-21]()

---

## Additional Resources

- **Project URLs**:
  - Documentation: https://github.com/microsoft/markitdown#readme [packages/markitdown/pyproject.toml:66-66]()
  - Issues: https://github.com/microsoft/markitdown/issues [packages/markitdown/pyproject.toml:67-67]()
  - Source: https://github.com/microsoft/markitdown [packages/markitdown/pyproject.toml:68-68]()

- **License**: MIT [packages/markitdown/pyproject.toml:11-11]()
- **Author**: Adam Fourney <adamfo@microsoft.com> [packages/markitdown/pyproject.toml:13-15]()

**Sources**: [packages/markitdown/pyproject.toml:65-68](), [packages/markitdown/pyproject.toml:11-15]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown/src/markitdown/_uri_utils.py](packages/markitdown/src/markitdown/_uri_utils.py)
- [packages/markitdown/src/markitdown/converters/_csv_converter.py](packages/markitdown/src/markitdown/converters/_csv_converter.py)
- [packages/markitdown/src/markitdown/converters/_cu_converter.py](packages/markitdown/src/markitdown/converters/_cu_converter.py)
- [packages/markitdown/src/markitdown/converters/_pdf_converter.py](packages/markitdown/src/markitdown/converters/_pdf_converter.py)
- [packages/markitdown/tests/_test_vectors.py](packages/markitdown/tests/_test_vectors.py)
- [packages/markitdown/tests/test_cli_misc.py](packages/markitdown/tests/test_cli_misc.py)
- [packages/markitdown/tests/test_cli_vectors.py](packages/markitdown/tests/test_cli_vectors.py)
- [packages/markitdown/tests/test_cu_converter.py](packages/markitdown/tests/test_cu_converter.py)
- [packages/markitdown/tests/test_files/rlink.docx](packages/markitdown/tests/test_files/rlink.docx)
- [packages/markitdown/tests/test_module_misc.py](packages/markitdown/tests/test_module_misc.py)
- [packages/markitdown/tests/test_module_vectors.py](packages/markitdown/tests/test_module_vectors.py)
- [packages/markitdown/tests/test_pdf_memory.py](packages/markitdown/tests/test_pdf_memory.py)
- [packages/markitdown/tests/test_pdf_tables.py](packages/markitdown/tests/test_pdf_tables.py)

</details>



## Purpose and Scope

This document describes the testing framework for MarkItDown, including the test suite organization, test vector system, parameterized testing patterns, and test file structure. The framework uses `pytest` with custom test vectors to validate document conversion across multiple input formats, access patterns, and specialized extraction scenarios (such as PDF tables, MasterFormat numbering, and Azure Content Understanding integration).

For information about CI/CD workflows and quality assurance processes, see [CI/CD and Quality Assurance](). For general project configuration including test environments, see [Project Configuration]().

---

## Test Suite Architecture

The MarkItDown test suite is organized into modules with distinct responsibilities, ranging from generic format validation to format-specific performance and edge-case testing.

### Test Module Organization

```mermaid
graph TB
    subgraph "Test Modules"
        TMV["test_module_vectors.py<br/>Parameterized Format Tests"]
        TMM["test_module_misc.py<br/>Functional & Integration Tests"]
        TCLI["test_cli_vectors.py<br/>CLI Command Validation"]
        TCU["test_cu_converter.py<br/>Azure Content Understanding Tests"]
        TPDF["PDF Special Tests<br/>test_pdf_tables.py<br/>test_pdf_memory.py<br/>test_pdf_masterformat.py"]
    end
    
    subgraph "Test Data"
        TV["_test_vectors.py<br/>GENERAL_TEST_VECTORS<br/>DATA_URI_TEST_VECTORS"]
        TF["test_files/<br/>Sample Documents"]
    end
    
    subgraph "Test Categories"
        FMT["Format Conversion Tests"]
        URI["URI Handling Tests"]
        INT["Integration Tests<br/>LLM, ExifTool, Speech"]
        MEM["Memory & Performance<br/>PDF Page Closing"]
        TAB["Table Extraction<br/>Adaptive Clustering"]
        AZCU["Azure CU Routing<br/>Modality Detection"]
    end
    
    TMV --> TV
    TMV --> TF
    TMV --> FMT
    
    TMM --> TF
    TMM --> INT
    
    TCLI --> TV
    TCLI --> TF
    
    TCU --> AZCU
    
    TPDF --> TF
    TPDF --> TAB
    TPDF --> MEM
    
    TV --> TF
```

**Sources:** [packages/markitdown/tests/test_module_vectors.py:1-235](), [packages/markitdown/tests/test_module_misc.py:1-505](), [packages/markitdown/tests/test_pdf_tables.py:1-104](), [packages/markitdown/tests/test_pdf_memory.py:1-109](), [packages/markitdown/tests/test_cu_converter.py:1-25]()

---

## FileTestVector Dataclass

The test framework uses a `FileTestVector` dataclass to define test cases systematically. Each vector specifies a test file, expected content assertions, and metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `filename` | `str` | Name of file in `test_files/` directory |
| `mimetype` | `str` | Expected MIME type for content detection |
| `charset` | `str` | Expected character encoding |
| `url` | `str` (optional) | Mock URL for testing URL context |
| `must_include` | `List[str]` | Strings that must appear in conversion result |
| `must_not_include` | `List[str]` | Strings that must not appear in result |

**Sources:** [packages/markitdown/tests/_test_vectors.py:5-13]()

---

## Parameterized Testing Pattern

### Test Execution Flow

```mermaid
graph TD
    TV["Test Vector<br/>FileTestVector"]
    PT["@pytest.mark.parametrize"]
    
    subgraph "Test Functions"
        TGS["test_guess_stream_info()"]
        TCL["test_convert_local()"]
        TCSH["test_convert_stream_with_hints()"]
        TCSW["test_convert_stream_without_hints()"]
        TCHU["test_convert_http_uri()"]
        TCFU["test_convert_file_uri()"]
        TCDU["test_convert_data_uri()"]
        TCSTDOUT["test_output_to_stdout() (CLI)"]
    end
    
    subgraph "Assertions"
        A1["Verify MIME type/Charset"]
        A4["Check must_include strings"]
        A5["Check must_not_include strings"]
    end
    
    TV --> PT
    PT --> TGS
    PT --> TCL
    PT --> TCSH
    PT --> TCSW
    PT --> TCHU
    PT --> TCFU
    PT --> TCDU
    PT --> TCSTDOUT
    
    TGS --> A1
    TCL --> A4
    TCL --> A5
    TCSTDOUT --> A4
```

### Parameterized Test Examples

Each test function is decorated with `@pytest.mark.parametrize("test_vector", GENERAL_TEST_VECTORS)` to run against all vectors:

*   **Stream info detection**: `test_guess_stream_info` validates `MarkItDown._get_stream_info_guesses` logic [packages/markitdown/tests/test_module_vectors.py:27-55]().
*   **CLI Validation**: `test_output_to_stdout` uses `subprocess.run` to verify that the `markitdown` command-line tool produces expected output for each vector [packages/markitdown/tests/test_cli_vectors.py:43-63]().

**Sources:** [packages/markitdown/tests/test_module_vectors.py:27-160](), [packages/markitdown/tests/test_cli_vectors.py:43-150]()

---

## Specialized PDF Testing

PDF conversion requires specific validation for memory management and complex layout extraction.

### Memory Optimization Tests
The `test_pdf_memory.py` suite ensures that `PdfConverter` does not leak memory during large document processing. It verifies that `page.close()` is called on every page to free `pdfplumber` cached data [packages/markitdown/tests/test_pdf_memory.py:86-114](). It also verifies fallback behavior to `pdfminer` for plain-text documents [packages/markitdown/tests/test_pdf_memory.py:116-149]().

### Table Extraction Tests
The `test_pdf_tables.py` suite validates the adaptive column clustering and form-style content detection. It uses sample files like `SPARSE-2024-INV-1234_borderless_table.pdf` to ensure borderless tables are correctly converted to Markdown pipe tables [packages/markitdown/tests/test_pdf_tables.py:105-165]().

### MasterFormat Numbering
Tests in `test_pdf_masterformat.py` (and logic in `_pdf_converter.py`) verify that partial numbering (e.g., `.1`, `.2`) is correctly merged with subsequent text lines instead of being treated as isolated table cells via `_merge_partial_numbering_lines` [packages/markitdown/src/markitdown/converters/_pdf_converter.py:14-57]().

**Sources:** [packages/markitdown/tests/test_pdf_memory.py:86-114](), [packages/markitdown/tests/test_pdf_tables.py:105-165](), [packages/markitdown/src/markitdown/converters/_pdf_converter.py:14-57]()

---

## Azure Content Understanding (CU) Tests

The `test_cu_converter.py` module focuses on the routing and detection logic of the `ContentUnderstandingConverter`.

*   **Routing Logic**: Validates `accepts()` for a wide range of supported extensions and MIME types [packages/markitdown/tests/test_cu_converter.py:52-158]().
*   **Modality Resolution**: Tests `_resolve_analyzer_modality` and `_get_modality` to ensure files are routed to the correct CU analyzer (document, image, audio, or video) [packages/markitdown/tests/test_cu_converter.py:198-224]().
*   **Restricted Types**: Verifies that the `cu_file_types` parameter correctly filters which formats the converter accepts [packages/markitdown/tests/test_cu_converter.py:165-192]().

**Sources:** [packages/markitdown/tests/test_cu_converter.py:52-224](), [packages/markitdown/src/markitdown/converters/_cu_converter.py:55-195]()

---

## Integration and External Tool Tests

### ExifTool and LLM Integration
`test_module_misc.py` contains tests that require external binaries or API keys. These are skipped unless the environment is configured.

```python
# Skip exiftool tests if not installed
skip_exiftool = shutil.which("exiftool") is None
# Skip llm tests without a key
skip_llm = False if os.environ.get("OPENAI_API_KEY") else True
```
[packages/markitdown/tests/test_module_misc.py:28-35]()

### URI Utility Tests
The `_uri_utils.py` helpers for `file://` and `data:` URIs are tested in `test_module_misc.py` to ensure robust parsing of base64 content and local path resolution [packages/markitdown/tests/test_module_misc.py:182-253](). This includes `file_uri_to_path` and `parse_data_uri` [packages/markitdown/src/markitdown/_uri_utils.py:8-53]().

**Sources:** [packages/markitdown/tests/test_module_misc.py:28-35](), [packages/markitdown/tests/test_module_misc.py:182-253](), [packages/markitdown/src/markitdown/_uri_utils.py:8-53]()

---

## Test File Organization

Test files are stored in `packages/markitdown/tests/test_files/`.

| File Type | Example Filename | Tested Feature |
|-----------|------------------|----------------|
| **Word** | `test.docx` | Style mapping, images [packages/markitdown/tests/_test_vectors.py:17-33]() |
| **Excel** | `test.xlsx`, `test.xls` | Tabular data extraction [packages/markitdown/tests/_test_vectors.py:35-57]() |
| **PDF** | `test.pdf`, `*_borderless_table.pdf` | Table detection, text flow [packages/markitdown/tests/_test_vectors.py:91-99]() |
| **CSV** | `test_mskanji.csv` | Charset normalization (CP932) [packages/markitdown/tests/_test_vectors.py:142-154]() |
| **Email** | `test_outlook_msg.msg` | Header and body parsing [packages/markitdown/tests/_test_vectors.py:76-89]() |
| **Archive** | `test_files.zip` | Recursive conversion [packages/markitdown/tests/_test_vectors.py:196-206]() |

**Sources:** [packages/markitdown/tests/_test_vectors.py:15-210](), [packages/markitdown/tests/test_files/]()

---

## Test Execution Control

### Conditional Skipping
The suite uses `pytest.mark.skipif` to avoid failures in CI environments (like GitHub Actions) for tests that query external URLs or require specific local tools [packages/markitdown/tests/test_module_vectors.py:105-109]().

### Direct Execution
Test modules often include a `main` block to allow running tests as standard Python scripts without the `pytest` runner [packages/markitdown/tests/test_module_vectors.py:202-234]().

**Sources:** [packages/markitdown/tests/test_module_vectors.py:105-109](), [packages/markitdown/tests/test_module_vectors.py:202-234]()

---

# Page: CI/CD and Quality Assurance

# CI/CD and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)

</details>



## Purpose and Scope

This document details the Continuous Integration (CI) and Quality Assurance (QA) infrastructure for the MarkItDown repository. It covers the automated workflows for testing and linting, dependency management via Dependabot, local development hooks, and the environment orchestration provided by Hatch. These systems ensure that contributions across the monorepo maintain high code quality and functional parity across supported Python versions (3.10, 3.11, and 3.12).

## GitHub Actions Workflows

MarkItDown employs GitHub Actions to automate validation for every pull request. The primary workflows focus on functional testing and code style enforcement.

### Automated Testing (`tests.yml`)

The `tests.yml` workflow executes the test suite across multiple Python environments to ensure compatibility. It targets the latest Ubuntu runner and sets up a matrix of Python versions.

**Workflow Logic: tests.yml**
```mermaid
graph TD
    PR["pull_request"] --> OS["runs-on: ubuntu-latest"]
    OS --> Checkout["actions/checkout@v5"]
    Checkout --> SetupPython["actions/setup-python@v5"]
    
    subgraph "Python Matrix"
        V10["3.10"]
        V11["3.11"]
        V12["3.12"]
    end
    
    SetupPython --> V10 & V11 & V12
    
    subgraph "Execution Logic"
        InstallHatch["pipx install hatch"]
        RunTests["cd packages/markitdown; hatch test"]
    end
    
    V10 & V11 & V12 --> InstallHatch
    InstallHatch --> RunTests
```

The workflow navigates to the core package directory `packages/markitdown` and invokes `hatch test`, which abstracts the creation of virtual environments and execution of the test suite [.github/workflows/tests.yml:15-18]().

Sources: [.github/workflows/tests.yml:1-19]()

### Linting and Style (`pre-commit.yml`)

The `pre-commit.yml` workflow ensures that all code adheres to the project's formatting standards before it is reviewed. It mirrors the local pre-commit hooks to prevent "lint-only" commit failures in CI.

- **Trigger**: Runs on all `pull_request` events [.github/workflows/pre-commit.yml:2]().
- **Process**: Installs the `pre-commit` framework, installs the necessary hooks, and executes them against all files in the repository [.github/workflows/pre-commit.yml:14-20]().

Sources: [.github/workflows/pre-commit.yml:1-21]()

## Quality Control Tools

### Pre-commit Hooks

The repository uses `.pre-commit-config.yaml` to manage client-side hooks. This ensures that code is sanitized before it ever reaches the remote repository.

| Tool | ID | Purpose | Configuration |
| :--- | :--- | :--- | :--- |
| **Black** | `black` | Uncompromising Python code formatter | `rev: 23.7.0` [.pre-commit-config.yaml:2-6]() |

Sources: [.pre-commit-config.yaml:1-6]()

### Dependency Management (Dependabot)

Dependabot is configured to monitor the repository for outdated dependencies. Currently, it is specifically scoped to monitor `github-actions` ecosystems to ensure the CI pipeline uses secure and up-to-date versions of community actions. It performs checks on a weekly interval [.github/dependabot.yml:1-7]().

Sources: [.github/dependabot.yml:1-7]()

## Development Environment Orchestration

### Hatch Integration

MarkItDown uses **Hatch** as its build backend and environment manager. Hatch simplifies QA by providing standardized commands that abstract complex environment configurations:

1.  **Testing**: The CI uses `hatch test` to trigger the testing lifecycle [.github/workflows/tests.yml:18](). This typically involves creating a temporary environment, installing dependencies, and running `pytest`.
2.  **Environment Isolation**: By running tests within Hatch, the project ensures that the specific dependencies defined in the package's `pyproject.toml` are respected, avoiding "it works on my machine" issues.

### Quality Assurance Data Flow

The following diagram illustrates how a developer's change moves from local development through the QA layers into the codebase, associating system actions with specific configuration files.

**QA Pipeline: Code to Merge**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PC as ".pre-commit-config.yaml"
    participant GHA_PC as "pre-commit.yml (CI)"
    participant GHA_T as "tests.yml (CI)"
    participant Hatch as "Hatch (packages/markitdown)"

    Dev->>PC: git commit
    Note over PC: Runs black formatter
    PC-->>Dev: Commit Accepted
    
    Dev->>GHA_PC: git push (Pull Request)
    GHA_PC->>GHA_PC: pre-commit run --all-files
    
    Dev->>GHA_T: git push (Pull Request)
    GHA_T->>Hatch: hatch test
    Note over Hatch: Matrix: 3.10, 3.11, 3.12
    Hatch-->>GHA_T: Exit Code 0
    
    GHA_T-->>Dev: Check Passed (Green Check)
```

Sources: [.github/workflows/tests.yml:11-18](), [.github/workflows/pre-commit.yml:19-20](), [.pre-commit-config.yaml:1-6]()

## Summary Table of QA Components

| Component | Implementation File | Responsibility |
| :--- | :--- | :--- |
| **Test Runner** | `.github/workflows/tests.yml` | Multi-version Python testing (3.10-3.12) via Hatch. |
| **Linting CI** | `.github/workflows/pre-commit.yml` | Remote validation of code style on PRs. |
| **Formatter** | `.pre-commit-config.yaml` | Local enforcement of `black` formatting. |
| **Dependency Updates** | `.github/dependabot.yml` | Automated updates for GitHub Action versions. |
| **Package Environment** | `packages/markitdown/` | Target directory for functional test execution. |

Sources: [.github/workflows/tests.yml:1-19](), [.github/workflows/pre-commit.yml:1-21](), [.pre-commit-config.yaml:1-6](), [.github/dependabot.yml:1-7]()

---

# Page: Project Configuration

# Project Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/markitdown-mcp/pyproject.toml](packages/markitdown-mcp/pyproject.toml)
- [packages/markitdown-ocr/pyproject.toml](packages/markitdown-ocr/pyproject.toml)
- [packages/markitdown/pyproject.toml](packages/markitdown/pyproject.toml)
- [packages/markitdown/src/markitdown/__about__.py](packages/markitdown/src/markitdown/__about__.py)

</details>



This document describes the project configuration defined in [packages/markitdown/pyproject.toml](). It covers the build system, dependency management, optional feature groups (extras), development environments using Hatch, and the monorepo structure. For information about CI/CD workflows and automated quality checks, see [6.2 CI/CD and Quality Assurance](). For information about running tests, see [6.1 Testing Framework]().

## Build System

MarkItDown uses a PEP 517-compliant build system configured via `[build-system]` in `pyproject.toml`.

**Build System Configuration**

```mermaid
graph TB
    pyproject["pyproject.toml"]
    buildsystem["[build-system]<br/>line 1-3"]
    hatchling["requires = ['hatchling']<br/>build-backend = 'hatchling.build'"]
    versionpath["[tool.hatch.version]<br/>path = 'src/markitdown/__about__.py'<br/>line 70-71"]
    aboutpy["__about__.py<br/>__version__ = '0.1.6b2'"]
    sdist["[tool.hatch.build.targets.sdist]<br/>only-include = ['src/markitdown']<br/>line 114-115"]
    
    pyproject --> buildsystem
    buildsystem --> hatchling
    pyproject --> versionpath
    versionpath -->|"reads from"| aboutpy
    pyproject --> sdist
```

The build system is defined at [packages/markitdown/pyproject.toml:1-3]():

| Configuration Key | Value | Purpose |
|------------------|-------|---------|
| `requires` | `["hatchling"]` | Build backend dependency |
| `build-backend` | `"hatchling.build"` | Backend module path |

**Version Management**

Version is dynamically sourced from [packages/markitdown/src/markitdown/__about__.py:4]() which defines `__version__ = "0.1.6b2"`. The `[tool.hatch.version]` section at [packages/markitdown/pyproject.toml:70-71]() specifies:

```toml
[tool.hatch.version]
path = "src/markitdown/__about__.py"
```

This configuration tells `hatchling` to extract the version from the `__version__` variable in `__about__.py`, enabling single-source versioning.

**Source Distribution Configuration**

The `[tool.hatch.build.targets.sdist]` section at [packages/markitdown/pyproject.toml:114-115]() restricts source distributions to include only the core package:

```toml
[tool.hatch.build.targets.sdist]
only-include = ["src/markitdown"]
```

Sources: [packages/markitdown/pyproject.toml:1-3](), [packages/markitdown/pyproject.toml:70-71](), [packages/markitdown/pyproject.toml:114-115](), [packages/markitdown/src/markitdown/__about__.py:4]()

## Project Metadata

**[project] Section Configuration**

The `[project]` section is defined at [packages/markitdown/pyproject.toml:5-33]():

| Configuration Key | Value | Line | Notes |
|------------------|-------|------|-------|
| `name` | `"markitdown"` | [6]() | PyPI package name |
| `dynamic` | `["version"]` | [7]() | Version from `__about__.py` |
| `description` | `"Utility tool for converting..."` | [8]() | One-line summary |
| `readme` | `"README.md"` | [9]() | Long description source |
| `requires-python` | `">=3.10"` | [10]() | Minimum Python version |
| `license` | `"MIT"` | [11]() | License identifier |
| `authors` | `[{"name": "Adam Fourney", ...}]` | [13-15]() | Package maintainer |

**Classifiers**

Classifiers at [packages/markitdown/pyproject.toml:16-25]() declare development status, supported Python versions (3.10 through 3.13), and implementation compatibility (CPython and PyPy).

**Project URLs**

The `[project.urls]` section at [packages/markitdown/pyproject.toml:65-68]() defines links for documentation, issue tracking, and source code.

Sources: [packages/markitdown/pyproject.toml:5-33](), [packages/markitdown/pyproject.toml:65-68]()

## Dependency Structure

**dependencies Array Configuration**

```mermaid
graph TB
    dependencies["dependencies = [...]<br/>line 26-33"]
    
    subgraph "Core Dependencies"
        beautifulsoup4["beautifulsoup4"]
        requests["requests"]
        markdownify["markdownify"]
        magika["magika~=0.6.1"]
        charset["charset-normalizer"]
        defusedxml["defusedxml"]
    end
    
    subgraph "Internal Logic"
        htmlconv["HtmlConverter"]
        rssconv["RssConverter"]
        streaminfo["StreamInfo"]
        urihandler["_uri_utils.py"]
        filedetect["_get_stream_info_guesses"]
        xmlparse["_base_converter.py"]
    end
    
    dependencies --> beautifulsoup4
    dependencies --> requests
    dependencies --> markdownify
    dependencies --> magika
    dependencies --> charset
    dependencies --> defusedxml
    
    beautifulsoup4 --> htmlconv
    beautifulsoup4 --> rssconv
    requests --> urihandler
    magika --> filedetect
    charset --> streaminfo
    defusedxml --> xmlparse
```

The `dependencies` array at [packages/markitdown/pyproject.toml:26-33]() lists required packages:

| Package Name | Version Constraint | Purpose |
|--------------|-------------------|---------|
| `beautifulsoup4` | (latest) | HTML/XML parsing in converters |
| `requests` | (latest) | HTTP client for URI downloads |
| `markdownify` | (latest) | HTML-to-Markdown conversion |
| `magika` | `~=0.6.1` | ML-based file type detection |
| `charset-normalizer` | (latest) | Character encoding detection |
| `defusedxml` | (latest) | Secure XML parsing |

Sources: [packages/markitdown/pyproject.toml:26-33]()

## Optional Dependency Groups (Extras)

MarkItDown uses optional dependency groups to allow users to install only the features they need.

**Optional Dependency Mapping**

The optional dependencies are defined at [packages/markitdown/pyproject.toml:35-63]():

| Feature Group | Dependencies | Converter Support |
|---------------|--------------|------------------|
| `all` | All optional dependencies listed below | All converters |
| `pptx` | `python-pptx` | PowerPoint files |
| `docx` | `mammoth~=1.11.0`, `lxml` | Word documents |
| `xlsx` | `pandas`, `openpyxl` | Excel files (.xlsx) |
| `xls` | `pandas`, `xlrd` | Legacy Excel files (.xls) |
| `pdf` | `pdfminer.six`, `pdfplumber` | PDF documents |
| `outlook` | `olefile` | Outlook MSG files |
| `audio-transcription` | `pydub`, `SpeechRecognition` | Audio transcription |
| `youtube-transcription` | `youtube-transcript-api` | YouTube video transcripts |
| `az-doc-intel` | `azure-ai-documentintelligence`, `azure-identity` | Azure Document Intelligence |
| `az-content-understanding` | `azure-ai-contentunderstanding>=1.2.0b1`, `azure-identity` | Azure Content Understanding |

The `az-content-understanding` group requires version `>=1.2.0b1` specifically for the `to_llm_input()` helper used by `ContentUnderstandingConverter` [packages/markitdown/pyproject.toml:62-63]().

Sources: [packages/markitdown/pyproject.toml:35-63]()

## Development Environments with Hatch

Hatch manages virtual environments for development, testing, and type checking.

### [tool.hatch.envs.default]
Defined at [packages/markitdown/pyproject.toml:76-77](), this environment includes all optional features by default, suitable for `hatch shell` usage.

### [tool.hatch.envs.hatch-test]
Defined at [packages/markitdown/pyproject.toml:79-83](), it includes the `all` feature set and `openai` for testing LLM-based image captioning.

### [tool.hatch.envs.types]
Defined at [packages/markitdown/pyproject.toml:85-93](), it provides the `check` script (run via `hatch run types:check`) to perform static analysis using `mypy`.

Sources: [packages/markitdown/pyproject.toml:76-93]()

## Monorepo Layout

The repository follows a monorepo structure with individual packages located under the `packages/` directory.

```mermaid
graph TD
    root["/"]
    packages["packages/"]
    
    mid["markitdown/"]
    midmcp["markitdown-mcp/"]
    midocr["markitdown-ocr/"]
    
    root --> packages
    packages --> mid
    packages --> midmcp
    packages --> midocr
    
    subgraph "Core Package (markitdown)"
        mid_toml["pyproject.toml"]
        mid_src["src/markitdown/"]
        mid_about["__about__.py"]
    end
    
    subgraph "MCP Server (markitdown-mcp)"
        mcp_toml["pyproject.toml"]
        mcp_dep["Depends on: markitdown[all]"]
    end
    
    subgraph "OCR Plugin (markitdown-ocr)"
        ocr_toml["pyproject.toml"]
        ocr_ep["Entry Point: markitdown.plugin"]
    end
    
    mid --> mid_toml
    mid --> mid_src
    mid_src --> mid_about
    
    midmcp --> mcp_toml
    mcp_toml -.-> mcp_dep
    
    midocr --> ocr_toml
    ocr_toml -.-> ocr_ep
```

### Package Relationships
- **markitdown**: The core library [packages/markitdown/pyproject.toml:6]().
- **markitdown-mcp**: An MCP server implementation that depends on `markitdown[all]>=0.1.1` [packages/markitdown-mcp/pyproject.toml:28]().
- **markitdown-ocr**: A plugin that provides OCR-enhanced converters, discovering itself via the `markitdown.plugin` entry point [packages/markitdown-ocr/pyproject.toml:56-57]().

Sources: [packages/markitdown/pyproject.toml:1-116](), [packages/markitdown-mcp/pyproject.toml:1-70](), [packages/markitdown-ocr/pyproject.toml:1-58]()

---

# Page: Glossary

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