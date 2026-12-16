<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf2zh/__init__.py](pdf2zh/__init__.py)

</details>



PDFMathTranslate is a scientific document translation system that preserves document layouts, mathematical formulas, figures, tables, and annotations during translation. The system processes PDF documents through an AI-powered pipeline that detects layout structures, classifies content types, translates text while preserving non-translatable elements, and reconstructs documents with multilingual fonts.

This page provides a high-level introduction to the system architecture, core capabilities, and main entry points. For detailed information about specific subsystems, see:
- System architecture layers: [System Architecture](#1.1)
- Feature details: [Key Features](#1.2)
- Installation procedures: [Installation](#2.1)
- Command-line usage: [Command-Line Interface](#3.1)
- Translation service configuration: [Translation Services](#4)
- PDF processing internals: [PDF Processing Pipeline](#5)

## Core Capabilities

PDFMathTranslate provides the following primary functions:

| Capability | Description | Key Components |
|------------|-------------|----------------|
| **Layout Preservation** | Maintains original document structure including columns, spacing, and positioning | `PDFConverterEx`, `PDFPageInterpreterEx` |
| **Formula Recognition** | Detects and preserves mathematical formulas using font pattern matching | Font exception handling in `TranslateConverter` |
| **Multi-format Output** | Generates both monolingual (translated only) and bilingual (side-by-side) PDFs | PDF merging via `PyMuPDF` |
| **Intelligent Caching** | SQLite-based translation cache reduces redundant API calls | `TranslationCache` class |
| **Multi-service Support** | Integrates 20+ translation services from free to commercial to local LLMs | `BaseTranslator` subclasses |
| **Batch Processing** | Multi-threaded translation execution for performance | Thread pool in translation engine |
| **Multiple Interfaces** | CLI, Web GUI, Docker, HTTP API, Python API, MCP Server, Zotero | Various entry points in codebase |

The system processes documents in five stages: ingestion, analysis (layout detection + content parsing), classification (text/formula/figure/table), translation (with caching), and reconstruction (font injection + layout preservation).

**Sources**: [README.md:53-58](), [pdf2zh/__init__.py:5-7]()

## System Architecture Overview

The following diagram shows the major architectural layers and their relationships to concrete code entities:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["CLI: pdf2zh command<br/>[pdf2zh/__main__.py]"]
        GUI["Web GUI: Gradio<br/>[pdf2zh/gui.py]"]
        PythonAPI["Python API<br/>translate()<br/>translate_stream()<br/>[pdf2zh/high_level.py]"]
        HTTPAPI["HTTP API: Flask<br/>[pdf2zh/api.py]"]
        MCPServer["MCP Server<br/>[pdf2zh/mcp.py]"]
    end
    
    subgraph "Core Translation Engine [pdf2zh/high_level.py]"
        TranslateFunc["translate() function<br/>translate_stream() function"]
    end
    
    subgraph "PDF Processing [pdf2zh/converter.py]"
        PDFConverterEx["PDFConverterEx class<br/>TranslateConverter class"]
        PDFPageInterpreterEx["PDFPageInterpreterEx class<br/>[pdf2zh/interpreter.py]"]
    end
    
    subgraph "Translation Layer [pdf2zh/translator.py]"
        BaseTranslator["BaseTranslator<br/>abstract base class"]
        GoogleTranslator["GoogleTranslator"]
        DeepLTranslator["DeepLTranslator"]
        OpenAITranslator["OpenAITranslator"]
        OllamaTranslator["OllamaTranslator"]
        OtherTranslators["20+ other implementations"]
    end
    
    subgraph "PDF Libraries"
        PyMuPDF["PyMuPDF (fitz)<br/>Document manipulation"]
        Pdfminer["Pdfminer.six<br/>Content parsing"]
    end
    
    subgraph "AI Models"
        ONNX["ONNX Runtime<br/>DocLayout-YOLO model<br/>[pdf2zh/model.py]"]
    end
    
    subgraph "Storage"
        Cache["TranslationCache<br/>SQLite database<br/>[pdf2zh/cache.py]"]
    end
    
    CLI --> TranslateFunc
    GUI --> TranslateFunc
    PythonAPI --> TranslateFunc
    HTTPAPI --> TranslateFunc
    MCPServer --> TranslateFunc
    
    TranslateFunc --> PDFConverterEx
    PDFConverterEx --> PDFPageInterpreterEx
    PDFConverterEx --> BaseTranslator
    PDFConverterEx --> PyMuPDF
    PDFConverterEx --> Pdfminer
    PDFConverterEx --> ONNX
    
    BaseTranslator --> GoogleTranslator
    BaseTranslator --> DeepLTranslator
    BaseTranslator --> OpenAITranslator
    BaseTranslator --> OllamaTranslator
    BaseTranslator --> OtherTranslators
    BaseTranslator --> Cache
```

**Architectural Layers**:

1. **Entry Points**: Five distinct interfaces provide access to the translation engine. The CLI [pdf2zh/__main__.py]() invokes high-level functions, the GUI [pdf2zh/gui.py]() wraps them in Gradio components, the HTTP API [pdf2zh/api.py]() exposes them via Flask endpoints, and the MCP Server [pdf2zh/mcp.py]() implements the Model Context Protocol.

2. **Core Translation Engine**: The `translate()` and `translate_stream()` functions in [pdf2zh/high_level.py:109-312]() orchestrate the entire pipeline, accepting input parameters and delegating to specialized converters.

3. **PDF Processing**: The `PDFConverterEx` and `TranslateConverter` classes in [pdf2zh/converter.py:26-269]() handle document conversion, working with `PDFPageInterpreterEx` in [pdf2zh/interpreter.py]() to process page content streams.

4. **Translation Layer**: The `BaseTranslator` abstract class in [pdf2zh/translator.py:24-72]() defines the interface, with concrete implementations for different services (Google, DeepL, OpenAI, Ollama, etc.) in the same file.

5. **External Libraries**: PyMuPDF handles document-level operations, Pdfminer.six parses content streams, and ONNX Runtime executes the DocLayout-YOLO layout detection model via the `OnnxModel` class [pdf2zh/model.py]().

6. **Storage**: The `TranslationCache` class in [pdf2zh/cache.py]() implements SQLite-backed caching to avoid redundant translation API calls.

**Sources**: [README.md:51-58](), [pdf2zh/__init__.py:5-15](), [pdf2zh/high_level.py:109-312](), [pdf2zh/converter.py:26-269](), [pdf2zh/translator.py:24-823]()

## Entry Points and Code Flow

The following diagram maps user-facing interfaces to their implementation entry points:

```mermaid
graph LR
    subgraph "User Actions"
        CLICommand["Terminal:<br/>$ pdf2zh document.pdf"]
        GUIAction["Browser:<br/>http://localhost:7860"]
        PythonCode["Python script:<br/>from pdf2zh import translate"]
        HTTPRequest["HTTP POST:<br/>/translate endpoint"]
        MCPClient["MCP Client:<br/>Claude Desktop"]
    end
    
    subgraph "Entry Point Functions"
        MainFunc["__main__.py<br/>main() function"]
        GUIFunc["gui.py<br/>launch_gui() function"]
        HighLevelFunc["high_level.py<br/>translate()<br/>translate_stream()"]
        APIFunc["api.py<br/>Flask routes<br/>Celery tasks"]
        MCPFunc["mcp.py<br/>MCP handlers"]
    end
    
    subgraph "Core Processing"
        ConvertFunc["converter.py<br/>PDFConverterEx.convert()<br/>TranslateConverter.convert()"]
    end
    
    CLICommand --> MainFunc
    GUIAction --> GUIFunc
    PythonCode --> HighLevelFunc
    HTTPRequest --> APIFunc
    MCPClient --> MCPFunc
    
    MainFunc --> HighLevelFunc
    GUIFunc --> HighLevelFunc
    APIFunc --> HighLevelFunc
    MCPFunc --> HighLevelFunc
    
    HighLevelFunc --> ConvertFunc
```

**Entry Point Descriptions**:

| Interface | Entry Point | Primary Function | Location |
|-----------|-------------|------------------|----------|
| **Command Line** | `pdf2zh` command | `main()` function parses arguments, invokes `translate()` | [pdf2zh/__main__.py]() |
| **Web GUI** | Browser access | `launch_gui()` creates Gradio interface, binds to `translate()` | [pdf2zh/gui.py]() |
| **Python API** | Direct imports | `translate()` and `translate_stream()` exposed as public API | [pdf2zh/__init__.py:10-15](), [pdf2zh/high_level.py:109-312]() |
| **HTTP API** | REST endpoints | Flask routes create Celery tasks that call `translate()` | [pdf2zh/api.py]() |
| **MCP Server** | Protocol handlers | MCP tool handlers invoke `translate()` via protocol messages | [pdf2zh/mcp.py]() |

All entry points converge on the `translate()` or `translate_stream()` functions in [pdf2zh/high_level.py](), which instantiate converter objects and manage the document processing pipeline.

**Sources**: [README.md:92-204](), [pdf2zh/__init__.py:10-15](), [pdf2zh/high_level.py:109-312]()

## Key Design Principles

The codebase implements several architectural patterns:

### Strategy Pattern for Translation Services

The `BaseTranslator` abstract class [pdf2zh/translator.py:24-72]() defines a common interface implemented by 20+ concrete translator classes. This enables runtime selection of translation services through a service name parameter, with transparent caching applied to all implementations via the `TranslationCache` class.

### Interpreter Pattern for PDF Processing

The `PDFPageInterpreterEx` class [pdf2zh/interpreter.py]() extends Pdfminer's interpreter to intercept content stream operations, allowing the system to track text positioning, font usage, and layout structures before content extraction.

### Pipeline Architecture

Document processing follows a linear pipeline with well-defined stages:
1. **Load**: PyMuPDF opens the document.
2. **Analyze**: ONNX model detects layout [pdf2zh/model.py](), Pdfminer parses content.
3. **Classify**: Content categorized into text/formula/figure/table.
4. **Translate**: Multi-threaded execution with cache checking.
5. **Reconstruct**: Font injection and layout preservation via PyMuPDF.

Each stage operates on intermediate representations, enabling modular testing and alternative implementations (e.g., the experimental BabelDOC backend).

### Separation of Concerns

The codebase separates distinct responsibilities:
- **high_level.py**: User-facing API and orchestration.
- **converter.py**: PDF conversion logic and layout handling.
- **interpreter.py**: Low-level content stream processing.
- **translator.py**: Translation service abstractions.
- **cache.py**: Persistent storage management.
- **gui.py**: User interface concerns.

This separation enables independent evolution of each subsystem and supports multiple interfaces sharing the same core engine.

**Sources**: [pdf2zh/translator.py:24-823](), [pdf2zh/converter.py:26-269](), [pdf2zh/high_level.py:109-312]()

## Technology Stack Summary

PDFMathTranslate integrates multiple specialized libraries:

| Category | Libraries | Purpose in System |
|----------|-----------|-------------------|
| **PDF Manipulation** | PyMuPDF (fitz) | Document loading, rendering, final assembly |
| **PDF Parsing** | Pdfminer.six | Low-level content stream parsing, text extraction |
| **Machine Learning** | ONNX Runtime | Layout detection model inference (DocLayout-YOLO) |
| **Translation APIs** | OpenAI, DeepL, Azure, Ollama, etc. | Integration with 20+ translation services |
| **Web Framework** | Gradio, Flask, Celery | GUI and API server implementations |
| **Fonts** | Noto Fonts, Source Han Serif | Multilingual typography and font injection |
| **Storage** | Peewee ORM, SQLite | Translation cache persistence |

The system's architecture demonstrates a "best-of-breed" approach, leveraging each library's specialized capabilities rather than depending on a single monolithic framework.

**Sources**: [README.md:51-58](), [pdf2zh/high_level.py:35-312](), [pdf2zh/cache.py:1-20]()

## Version and Metadata

Current version: `1.9.11` (defined in [pdf2zh/__init__.py:5]())

The system supports experimental isolated environments for a v2.0 translation kernel via the `--mode precise` flag [README.md:65](). Version 2.0 development has transitioned to a new repository: [PDFMathTranslate/PDFMathTranslate-next](https://github.com/PDFMathTranslate/PDFMathTranslate-next) [README.md:74]().

**Sources**: [README.md:65-77](), [pdf2zh/__init__.py:5-6]()

---

