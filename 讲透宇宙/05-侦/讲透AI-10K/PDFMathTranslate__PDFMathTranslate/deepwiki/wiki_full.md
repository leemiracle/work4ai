# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf2zh/kernel/__init__.py](pdf2zh/kernel/__init__.py)
- [pdf2zh/kernel/protocol.py](pdf2zh/kernel/protocol.py)
- [pdf2zh/kernel/registry.py](pdf2zh/kernel/registry.py)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of PDFMathTranslate, including the organization of major components, how they interact, and the data flow through the translation pipeline. It focuses on the structural relationships between subsystems and maps conceptual components to concrete code entities.

A key architectural feature is the **Kernel System**, which allows hot-pluggable switching between translation backends (e.g., the standard "fast" mode and the isolated "precise" mode).

For detailed information about specific subsystems, refer to:
- User interfaces and interaction methods: [User Interfaces](#3)
- Translation service integration details: [Translation Services](#4)
- PDF processing algorithms: [PDF Processing Pipeline](#5)
- Development and code organization: [Development Guide](#8)

**Sources**: [README.md:51-61](), [pdf2zh/pdf2zh.py:175-180]()

---

## Layered Architecture

PDFMathTranslate is organized into five distinct architectural layers that separate concerns and enable modular development:

```mermaid
graph TB
    subgraph InterfaceLayer["Interface Layer"]
        CLI["CLI Entry Point<br/>pdf2zh.py:main()"]
        GUI["Web GUI<br/>pdf2zh.gui:launch()"]
        HTTPServer["HTTP API Server<br/>pdf2zh.api:create_app()"]
        MCPMode["MCP Server<br/>pdf2zh.mcp:run_mcp_server()"]
    end
    
    subgraph KernelLayer["Kernel & Orchestration Layer"]
        KernelRegistry["KernelRegistry<br/>pdf2zh.kernel.registry"]
        LegacyKernel["LegacyKernel (fast)<br/>pdf2zh.kernel.legacy"]
        PreciseKernel["PreciseKernel (precise)<br/>pdf2zh.kernel.precise"]
        TranslateRequest["TranslateRequest<br/>pdf2zh.kernel.protocol"]
    end
    
    subgraph EngineLayer["Processing Engine Layer"]
        TranslateConverter["TranslateConverter<br/>pdf2zh.converter:TranslateConverter"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>pdf2zh.pdfinterp:PDFPageInterpreterEx"]
        OnnxModel["OnnxModel<br/>pdf2zh.doclayout:OnnxModel"]
        TranslationCache["TranslationCache<br/>pdf2zh.cache:TranslationCache"]
    end
    
    subgraph ServiceLayer["Service Integration Layer"]
        BaseTranslator["BaseTranslator<br/>pdf2zh.translator:BaseTranslator"]
        GoogleTranslator["GoogleTranslator"]
        DeepLTranslator["DeepLTranslator"]
        OpenAITranslator["OpenAITranslator"]
        OtherTranslators["20+ Other Translators"]
    end
    
    subgraph LibraryLayer["External Library Layer"]
        PyMuPDF["PyMuPDF (fitz)"]
        Pdfminer["Pdfminer.six"]
        BabelDOC["BabelDOC Backend"]
    end
    
    CLI --> KernelRegistry
    GUI --> KernelRegistry
    HTTPServer --> KernelRegistry
    MCPMode --> KernelRegistry
    
    KernelRegistry --> LegacyKernel
    KernelRegistry --> PreciseKernel
    
    LegacyKernel --> TranslateConverter
    LegacyKernel --> PDFPageInterpreterEx
    
    TranslateConverter --> BaseTranslator
    TranslateConverter --> TranslationCache
    
    BaseTranslator --> GoogleTranslator
    BaseTranslator --> DeepLTranslator
    BaseTranslator --> OpenAITranslator
```

### Layer Responsibilities

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Interface Layer** | User interaction and request reception | CLI, GUI, HTTP API, MCP Server |
| **Kernel Layer** | Backend selection and orchestration | `KernelRegistry`, `LegacyKernel`, `PreciseKernel` |
| **Processing Engine Layer** | Core PDF processing and translation logic | `TranslateConverter`, `PDFPageInterpreterEx`, `OnnxModel`, Cache |
| **Service Integration Layer** | Translation service abstraction | `BaseTranslator` and concrete implementations |
| **External Library Layer** | Third-party dependencies | PyMuPDF, Pdfminer.six, BabelDOC |

**Sources**: [pdf2zh/pdf2zh.py:175-210](), [pdf2zh/kernel/registry.py:12-30](), [pdf2zh/kernel/protocol.py:12-31]()

---

## The Kernel System

The Kernel System provides a unified interface for different translation pipelines. It uses a registry pattern to manage available backends.

```mermaid
classDiagram
    class KernelProtocol {
        <<interface>>
        +name: str
        +version: str
        +translate(request: TranslateRequest)
        +is_available() bool
    }
    class KernelRegistry {
        -_kernels: dict
        -_active: KernelProtocol
        +register(kernel)
        +switch(name)
        +get(name) KernelProtocol
    }
    class LegacyKernel {
        +name: "fast"
        +translate()
    }
    class PreciseKernel {
        +name: "precise"
        +translate()
    }
    KernelProtocol <|.. LegacyKernel
    KernelProtocol <|.. PreciseKernel
    KernelRegistry o-- KernelProtocol
```

### Kernel Switching Logic
When a user executes a command, the system determines which kernel to use based on the `--mode` flag:
1. **Fast Mode (`LegacyKernel`)**: The default v1 pipeline using `pdfminer` and `PyMuPDF`.
2. **Precise Mode (`PreciseKernel`)**: The experimental v2 pipeline that often runs in an isolated environment (`pdf2zh_next`).

**Sources**: [pdf2zh/kernel/registry.py:12-52](), [pdf2zh/kernel/protocol.py:42-66](), [pdf2zh/kernel/__init__.py:1-12]()

---

## Core Processing Pipeline (Legacy/Fast)

The standard translation pipeline consists of stages orchestrated within the kernel:

```mermaid
flowchart TB
    Start["Input: PDF File"]
    
    subgraph Stage1["Stage 1: Initialization"]
        Request["TranslateRequest<br/>pdf2zh.kernel.protocol"]
        GetKernel["KernelRegistry.get(mode)"]
    end
    
    subgraph Stage2["Stage 2: PDF Parsing"]
        Layout["OnnxModel.predict()<br/>Layout Detection"]
        Parser["PDFParser / PDFDocument<br/>Pdfminer"]
    end
    
    subgraph Stage3["Stage 3: Translation"]
        Converter["TranslateConverter<br/>pdf2zh.converter"]
        Interpreter["PDFPageInterpreterEx<br/>pdf2zh.pdfinterp"]
        Cache["TranslationCache<br/>pdf2zh.cache"]
        Service["BaseTranslator subclass<br/>pdf2zh.translator"]
    end
    
    subgraph Stage4["Stage 4: Reconstruction"]
        Mono["Mono PDF Generation"]
        Dual["Dual PDF Generation"]
    end
    
    Start --> Request
    Request --> GetKernel
    GetKernel --> Layout
    Layout --> Parser
    Parser --> Converter
    Converter --> Interpreter
    Interpreter --> Cache
    Cache -->|Miss| Service
    Service --> Mono
    Mono --> Dual
```

**Sources**: [pdf2zh/pdf2zh.py:255-270](), [pdf2zh/kernel/protocol.py:12-38](), [pdf2zh/kernel/registry.py:23-30]()

---

## Component Mapping

### Core Engine Components

| Component | Class/Module | File Location | Primary Responsibilities |
|-----------|--------------|---------------|-------------------------|
| **CLI Entry** | `main()` | [pdf2zh/pdf2zh.py:255-270]() | Argument parsing and kernel dispatch |
| **Kernel Registry** | `KernelRegistry` | [pdf2zh/kernel/registry.py]() | Hot-pluggable kernel management |
| **Request Object** | `TranslateRequest` | [pdf2zh/kernel/protocol.py]() | Unified data structure for translation tasks |
| **PDF Converter** | `TranslateConverter` | [pdf2zh/converter.py]() | Content stream translation and coordinate logic |
| **Layout Detector** | `OnnxModel` | [pdf2zh/doclayout.py]() | YOLO-based layout detection |
| **Translation Cache** | `TranslationCache` | [pdf2zh/cache.py]() | SQLite persistent storage |
| **Service Base** | `BaseTranslator` | [pdf2zh/translator.py]() | Abstraction for 20+ translation services |

**Sources**: [pdf2zh/pdf2zh.py:21-211](), [pdf2zh/kernel/registry.py:12-16](), [pdf2zh/kernel/protocol.py:12-31]()

---

## Entry Points and Control Flow

PDFMathTranslate supports multiple interaction modes, all converging on the Kernel System:

```mermaid
graph LR
    subgraph UI["User Interfaces"]
        CLI["CLI<br/>pdf2zh.py"]
        GUI["GUI<br/>pdf2zh.gui"]
        API["HTTP API<br/>pdf2zh.api"]
        MCP["MCP Server<br/>pdf2zh.mcp"]
    end
    
    subgraph Core["Kernel Dispatch"]
        Registry["KernelRegistry.get(mode)"]
        Request["TranslateRequest"]
    end
    
    subgraph Backends["Kernels"]
        Fast["LegacyKernel<br/>(Fast Mode)"]
        Precise["PreciseKernel<br/>(Precise Mode)"]
    end
    
    CLI --> Request
    GUI --> Request
    API --> Request
    MCP --> Request
    
    Request --> Registry
    Registry --> Fast
    Registry --> Precise
```

### Configuration and Parameters
The system handles complex configuration through `argparse` in the CLI and environment variables for services. Key parameters like `--pages`, `--service`, and `--mode` are encapsulated into the `TranslateRequest` object before being passed to the active kernel.

**Sources**: [pdf2zh/pdf2zh.py:21-211](), [pdf2zh/kernel/protocol.py:12-31](), [pdf2zh/kernel/registry.py:32-42]()

---

## Summary

The PDFMathTranslate architecture is built for flexibility and extensibility. By decoupling the **Interface Layer** from the **Translation Kernels**, the system allows for rapid experimentation with new PDF processing techniques (like the "precise" mode) without breaking existing integrations. The **Service Integration Layer** further abstracts the complexities of various AI providers, allowing the core engine to remain agnostic of the specific translation backend used.

**Sources**: [pdf2zh/pdf2zh.py:175-187](), [pdf2zh/kernel/registry.py:1-60](), [pdf2zh/kernel/protocol.py:1-66]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)

</details>



This page documents the key technical features that enable PDFMathTranslate to translate scientific PDF documents while preserving their original layouts, formulas, and visual structures.

## Feature Overview

PDFMathTranslate provides several major feature categories that distinguish it from standard PDF translation tools:

| Feature | Purpose | Key Components |
|---------|---------|----------------|
| **Layout Preservation** | Maintains exact positioning and formatting | `Paragraph` class, coordinate tracking |
| **Formula Preservation** | Keeps mathematical notation intact | Font pattern matching, `vflag()` function |
| **Multi-Language Support** | Handles diverse writing systems | Noto fonts, language-specific line heights |
| **Translation Services** | Integrates 20+ translation APIs | `BaseTranslator` interface, service plugins |
| **Translation Caching** | Reduces API calls and latency | SQLite database, cache key generation |
| **Dual Output Modes** | Produces mono or bilingual PDFs | Document reconstruction logic |
| **Content Classification** | Distinguishes text/formulas/figures | DocLayout-YOLO ONNX model |
| **Fast vs Precise Modes** | Balance between speed and accuracy | `LegacyKernel` vs `PreciseKernel` |

**Sources:** [README.md:53-58](), [pdf2zh/converter.py:118-534]()

---

## 1. Layout-Preserving Translation

PDFMathTranslate maintains the exact spatial positioning of all text elements during translation. Each paragraph tracks six coordinate values and font sizing information through the `Paragraph` class.

### Coordinate System

```mermaid
graph LR
    subgraph "Paragraph Tracking"
        P["Paragraph Object"]
        P --> Y["y: initial vertical position"]
        P --> X["x: initial horizontal position"]
        P --> X0["x0: left boundary"]
        P --> X1["x1: right boundary"]
        P --> Y0["y0: top boundary"]
        P --> Y1["y1: bottom boundary"]
        P --> Size["size: font size"]
        P --> Brk["brk: line break flag"]
    end
    
    subgraph "Translation Phase"
        Track["Coordinate Tracking"]
        Track --> Preserve["Preserve Exact Positions"]
        Preserve --> Render["Render at Original Coordinates"]
    end
    
    P --> Track
```

The `Paragraph` class stores boundary coordinates that are continuously updated as new characters are processed:

```python
# pdf2zh/converter.py:118-128
class Paragraph:
    def __init__(self, y, x, x0, x1, y0, y1, size, brk):
        self.y: float = y      # Initial vertical coordinate
        self.x: float = x      # Initial horizontal coordinate
        self.x0: float = x0    # Left boundary
        self.x1: float = x1    # Right boundary
        self.y0: float = y0    # Top boundary
        self.y1: float = y1    # Bottom boundary
        self.size: float = size # Font size
        self.brk: bool = brk   # Line break marker
```

During document reconstruction, these coordinates are used to position translated text at the exact same locations as the original. The system updates paragraph boundaries dynamically as characters are added [pdf2zh/converter.py:308-312]().

**Sources:** [pdf2zh/converter.py:118-128](), [pdf2zh/converter.py:289-312](), [pdf2zh/converter.py:390-411]()

---

## 2. Mathematical Formula Preservation

The system identifies and preserves mathematical formulas through a multi-layered detection approach that combines font analysis, character set inspection, and layout classification.

### Formula Detection Logic

```mermaid
flowchart TD
    Char["Character Input"] --> LayoutCheck{"Layout Class in vcls?"}
    LayoutCheck -->|Yes| IsFormula["Mark as Formula"]
    LayoutCheck -->|No| FontCheck["vflag() Check"]
    
    FontCheck --> FontPattern{"Font Pattern Match?"}
    FontPattern -->|Yes| IsFormula
    FontPattern -->|No| CharSet{"Character Set Match?"}
    
    CharSet -->|Yes| IsFormula
    CharSet -->|No| Subscript{"Subscript Size?"}
    
    Subscript -->|Yes| IsFormula
    Subscript -->|No| Vertical{"Vertical Font?"}
    
    Vertical -->|Yes| IsFormula
    Vertical -->|No| IsText["Mark as Text"]
    
    IsFormula --> PreserveOriginal["Preserve with Original Font"]
    IsText --> TranslateContent["Translate Content"]
```

The `vflag()` function implements the formula detection logic [pdf2zh/converter.py:190-224]():

1. **Font Name Matching**: Detects LaTeX fonts like `CM`, `MS.M`, `XY`, `MT`, and mathematical symbol fonts [pdf2zh/converter.py:202-205]().
2. **Character Set Rules**: Identifies Unicode categories `Lm` (modifiers), `Mn` (marks), `Sk` (symbols), `Sm` (math symbols), and Greek letters (0x370-0x400) [pdf2zh/converter.py:213-222]().
3. **Custom Patterns**: Supports user-defined regex patterns via `--vfont` and `--vchar` options [pdf2zh/converter.py:200-212]().

Formula characters are stored in separate stacks (`vstk` for characters, `vlstk` for lines) and rendered at their original positions with original fonts. Formula groups are marked with `{vN}` placeholders in the translation text [pdf2zh/converter.py:274-280]().

**Sources:** [pdf2zh/converter.py:190-224](), [pdf2zh/converter.py:240-247](), [pdf2zh/converter.py:456-484]()

---

## 3. Multi-Language Support

PDFMathTranslate handles diverse writing systems through dynamic font selection and language-specific layout adjustments.

### Font Selection Strategy

The font selection logic prioritizes Latin fonts for efficiency, falling back to Noto fonts for all other scripts [pdf2zh/converter.py:424-435]():

```python
# Font selection for each character
fcur_ = None
if self.fontmap["tiro"].to_unichr(ord(ch)) == ch:
    fcur_ = "tiro"  # Default Latin font
if fcur_ is None:
    fcur_ = self.noto_name  # Default non-Latin font (noto)
```

The system includes a wide range of Noto fonts for languages such as Arabic, Hindi, Russian, Thai, and more [pdf2zh/high_level.py:38-58]().

### Language-Specific Line Height

Different writing systems require different vertical spacing. The system maintains a mapping of language codes to optimal line height ratios [pdf2zh/converter.py:376-380]():

| Language Family | Line Height Multiplier | Languages |
|----------------|----------------------|-----------|
| Chinese (CJK) | 1.4 | zh-cn, zh-tw, zh-hans, zh-hant |
| Japanese | 1.1 | ja |
| Korean | 1.2 | ko |
| English | 1.2 | en |
| Arabic | 1.0 | ar |
| Cyrillic | 0.8 | ru, uk |
| Tamil | 0.8 | ta |
| Default | 1.1 | All other languages |

**Sources:** [pdf2zh/high_level.py:38-58](), [pdf2zh/converter.py:376-380](), [pdf2zh/converter.py:424-435]()

---

## 4. Flexible Translation Service Integration

The system integrates 20+ translation services through a plugin architecture based on the `BaseTranslator` abstract interface.

### Service Selection Architecture

```mermaid
graph TB
    subgraph "Service Registration"
        Config["Service String<br/>e.g. 'ollama:gemma2'"] --> Parse["Parse Service:Model"]
        Parse --> ServiceName["service_name = 'ollama'"]
        Parse --> ServiceModel["service_model = 'gemma2'"]
    end
    
    subgraph "Translator Lookup"
        ServiceName --> Registry["KernelRegistry / TranslateConverter"]
        Registry --> Match{"Find Translator by Name"}
        Match --> Instantiate["Create Translator Instance"]
    end
    
    subgraph "Translator Instance"
        Instantiate --> Instance["self.translator =<br/>SelectedTranslator()"]
        Instance --> LangIn["lang_in"]
        Instance --> LangOut["lang_out"]
        Instance --> Model["service_model"]
        Instance --> Envs["envs (API keys)"]
    end
```

The service selection mechanism [pdf2zh/converter.py:156-167]() parses a colon-separated service string and instantiates the matching translator:

```python
# Service string format: "service_name:model_name"
param = service.split(":", 1)
service_name = param[0]
service_model = param[1] if len(param) > 1 else None

# Loop through all registered translators
for translator in [GoogleTranslator, BingTranslator, DeepLTranslator, ...]:
    if service_name == translator.name:
        self.translator = translator(lang_in, lang_out, service_model, 
                                     envs=envs, prompt=prompt, 
                                     ignore_cache=ignore_cache)
```

**Sources:** [pdf2zh/converter.py:156-167](), [README.md:161-228]()

---

## 5. Fast vs Precise Modes

PDFMathTranslate offers two primary execution kernels to balance processing speed and translation quality.

### Kernel Comparison

| Mode | Kernel Class | Description |
|------|--------------|-------------|
| **Fast (Default)** | `LegacyKernel` | Standard pipeline using `TranslateConverter` and `pdfminer.six`. Optimized for speed. |
| **Precise** | `PreciseKernel` | Uses an isolated environment (v2.0 architecture) for higher layout fidelity and improved OCR/Formula handling. |

The `PreciseKernel` (experimental support for v2.0) is invoked using the `--mode precise` flag [README.md:65]().

**Sources:** [README.md:65](), [README.md:70-77]()

---

## 6. Content Classification (DocLayout-YOLO)

The system uses AI-powered layout detection to classify document content into different categories for appropriate handling.

### Classification Pipeline

```mermaid
flowchart LR
    subgraph "Input Processing"
        Page["PDF Page"] --> Render["Render to Pixmap<br/>doc_zh[i].get_pixmap()"]
        Render --> Image["Page Image Array"]
    end
    
    subgraph "AI Detection"
        Image --> ONNX["OnnxModel.predict()"]
        ONNX --> Layout["Layout Boxes & Classes"]
    end
    
    subgraph "Content Mapping"
        Layout --> Map["box[y0:y1, x0:x1] = i + 2"]
        Map --> Preserve["Class 0: Formulas/Figures"]
    end
```

The classification process in `translate_patch` [pdf2zh/high_level.py:72-168]():

1. **Page Rendering**: Each page is converted to an image array via `get_pixmap()` [pdf2zh/high_level.py:130-133]().
2. **Layout Detection**: The `OnnxModel` (DocLayout-YOLO) analyzes the image [pdf2zh/high_level.py:134]().
3. **Classification Map**: Content is classified into `vcls` categories: `abandon`, `figure`, `table`, `isolate_formula`, `formula_caption` [pdf2zh/high_level.py:138]().
4. **Preservation**: Regions matching `vcls` are marked with `0` in the layout box, signaling the converter to preserve original content [pdf2zh/high_level.py:158]().

**Sources:** [pdf2zh/high_level.py:130-159](), [pdf2zh/high_level.py:138]()

---

## 7. Parallel Processing and Caching

The system implements SQLite-based caching and multi-threaded execution to optimize performance.

### Parallel Execution

The `TranslateConverter` uses a `ThreadPoolExecutor` to translate multiple text segments simultaneously [pdf2zh/converter.py:347-363]():

```python
with concurrent.futures.ThreadPoolExecutor(max_workers=self.thread) as executor:
    news = list(executor.map(worker, sstk))
```

### Caching

Each translator instance checks a local SQLite cache (`~/.cache/pdf2zh/cache.v1.db`) before making API calls. The `ignore_cache` flag can be used to bypass this [pdf2zh/converter.py:107]().

**Sources:** [pdf2zh/converter.py:347-363](), [pdf2zh/converter.py:107](), [pdf2zh/high_level.py:89]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document guides you through installing PDFMathTranslate and performing your first PDF translation. It provides an overview of installation methods, system requirements, and basic usage patterns. For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples, see [Quick Start Guide](#2.2).

For information about advanced configuration options, see [Advanced Configuration](#6). For details about different user interfaces, see [User Interfaces](#3).

## Prerequisites

PDFMathTranslate requires the following system specifications:

| Requirement | Specification |
|-------------|---------------|
| Python Version | 3.11 or 3.12 (for pip/uv installation) |
| Operating System | Windows, Linux, macOS, or Docker-compatible platform |
| Network Access | Required for translation services and model downloads |
| Disk Space | ~200 MB for Python installation, ~500 MB for Docker image |

**Sources:** [README.md:97](), [pyproject.toml:8]()

## Installation Methods Overview

PDFMathTranslate provides multiple installation channels to accommodate different user needs and technical environments:

```mermaid
graph TB
    User["User"]
    
    subgraph "Python-Based Installation"
        UV["uv tool install<br/>pdf2zh"]
        PIP["pip install<br/>pdf2zh"]
    end
    
    subgraph "Standalone Applications"
        WinExe["Windows Executable<br/>pdf2zh.exe"]
        Docker["Docker Image<br/>byaidu/pdf2zh"]
    end
    
    subgraph "Integration Tools"
        Zotero["Zotero Plugin<br/>zotero-pdf2zh"]
        Online["Online Services<br/>pdf2zh.com"]
    end
    
    subgraph "Entry Points"
        CLI["CLI: pdf2zh command<br/>pdf2zh.pdf2zh:main"]
        GUI["Web GUI: pdf2zh -i<br/>Gradio on :7860"]
    end
    
    User --> UV
    User --> PIP
    User --> WinExe
    User --> Docker
    User --> Zotero
    User --> Online
    
    UV --> CLI
    PIP --> CLI
    WinExe --> GUI
    Docker --> GUI
    
    CLI --> GUI
```

**Diagram: Installation methods and their relationship to entry points**

The following table summarizes each installation method:

| Method | Target User | Internet Required | Complexity | Documentation |
|--------|-------------|-------------------|------------|---------------|
| **uv tool** | Python developers | Yes (initial) | Low | [Installation](#2.1) |
| **pip** | Python users | Yes (initial) | Low | [Installation](#2.1) |
| **Windows .exe** | End users | Yes (first run) | Very Low | [Installation](#2.1) |
| **Docker** | DevOps/Cloud | Yes (initial) | Medium | [Docker Deployment](#3.3) |
| **Zotero Plugin** | Researchers | Yes | Medium | [Zotero Plugin](#3.7) |
| **Online Service** | Casual users | Yes (always) | None | N/A |

**Sources:** [README.md:92-204](), [pyproject.toml:78-80]()

## Quick Installation

The fastest way to get started on most systems:

**Using uv (recommended for Python users):**
```bash
pip install uv
uv tool install --python 3.12 pdf2zh
```

**Using pip:**
```bash
pip install pdf2zh
```

**Using Docker:**
```bash
docker pull byaidu/pdf2zh
docker run -d -p 7860:7860 byaidu/pdf2zh
```

**Windows Standalone:**
1. Download `pdf2zh-version-win64.zip` from the [releases page](https://github.com/Byaidu/PDFMathTranslate/releases)
2. Extract and double-click `pdf2zh.exe`

**Sources:** [README.md:94-192]()

## Network Configuration

Users in regions with restricted access to Hugging Face may need to configure an alternative endpoint before first use. The system requires downloading the DocLayout-YOLO ONNX model on initial execution.

**For bash/zsh:**
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

**For PowerShell:**
```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"
```

**Sources:** [README.md:224-240]()

## First Translation Workflow

The following diagram illustrates the typical workflow from installation to viewing translated output:

```mermaid
flowchart LR
    subgraph "Setup Phase"
        Install["Installation<br/>pip/uv/docker/exe"]
        ModelDownload["Automatic Model Download<br/>DocLayout-YOLO ONNX"]
    end
    
    subgraph "Translation Phase"
        Input["Input PDF<br/>local file or URL"]
        Command["Execute Command<br/>pdf2zh document.pdf"]
        Processing["Translation Processing<br/>See pipeline in #5"]
    end
    
    subgraph "Output Phase"
        MonoPDF["document-mono.pdf<br/>Translated only"]
        DualPDF["document-dual.pdf<br/>Bilingual side-by-side"]
        ViewOutput["View in PDF reader"]
    end
    
    Install --> ModelDownload
    ModelDownload --> Input
    Input --> Command
    Command --> Processing
    Processing --> MonoPDF
    Processing --> DualPDF
    MonoPDF --> ViewOutput
    DualPDF --> ViewOutput
```

**Diagram: End-to-end workflow from installation to viewing output**

**Sources:** [README.md:106-127]()

## Basic Command Structure

The `pdf2zh` command-line tool follows this pattern:

```bash
pdf2zh [OPTIONS] INPUT_FILE
```

**Minimal example (translates to Chinese using Google Translate):**
```bash
pdf2zh document.pdf
```

**Specifying target language:**
```bash
pdf2zh document.pdf -lo en  # Translate to English
```

**Using a different translation service:**
```bash
pdf2zh document.pdf -s deepl  # Use DeepL instead of Google
```

**Launching the web GUI:**
```bash
pdf2zh -i
```

The CLI entry point is defined as `pdf2zh.pdf2zh:main`.

**Sources:** [README.md:107-152](), [README.md:254-279](), [pyproject.toml:79]()

## Understanding Output Files

PDFMathTranslate generates two output files in the current working directory:

```mermaid
graph LR
    Input["input.pdf"]
    
    subgraph "Translation Process"
        Process["pdf2zh execution"]
    end
    
    subgraph "Output Files"
        Mono["input-mono.pdf<br/>Target language only<br/>Original layout preserved"]
        Dual["input-dual.pdf<br/>Bilingual document<br/>Source | Translation"]
    end
    
    Input --> Process
    Process --> Mono
    Process --> Dual
```

**Diagram: Output file generation**

| Output File | Description | Use Case |
|-------------|-------------|----------|
| `*-mono.pdf` | Contains only translated text in target language | Distribution to readers who only need the translation |
| `*-dual.pdf` | Side-by-side bilingual document with original and translation | Academic review, language learning, verification |

Both output formats preserve mathematical formulas, document layout, figures, and tables.

**Sources:** [README.md:53-57](), [README.md:106-126]()

## Interface Selection Guide

PDFMathTranslate provides multiple interfaces. Choose based on your use case:

| Interface | Command | Use Case | Port | Details |
|-----------|---------|----------|------|---------|
| **CLI** | `pdf2zh file.pdf` | Batch processing, automation, scripting | N/A | [Command-Line Interface](#3.1) |
| **Web GUI** | `pdf2zh -i` | Interactive use, parameter experimentation | 7860 | [Web GUI (Gradio)](#3.2) |
| **Docker** | `docker run -p 7860:7860 byaidu/pdf2zh` | Cloud deployment, isolation | 7860 | [Docker Deployment](#3.3) |
| **Python API** | `from pdf2zh import translate` | Programmatic integration | N/A | [Python API](#3.5) |

**Sources:** [README.md:144-155](), [README.md:187-198](), [README.md:254-279]()

## Translation Service Configuration

PDFMathTranslate defaults to Google Translate (no API key required). To use other services, configure environment variables before running:

**Example for OpenAI:**
```bash
export OPENAI_API_KEY="sk-..."
pdf2zh document.pdf -s openai
```

**Example for DeepL:**
```bash
export DEEPL_AUTH_KEY="..."
pdf2zh document.pdf -s deepl
```

For comprehensive service configuration, see [Translation Services](#4) and [Service Configuration](#4.1).

**Sources:** [README.md:161-228](), [pyproject.toml:22-23]()

## Verification of Successful Installation

To verify installation is successful, run:

```bash
pdf2zh --version
```

**Successful first run indicators:**
1. Model loading/download progress appears.
2. Translation progress bar shows processing pages.
3. Two output PDF files are created in the current directory.

**Sources:** [README.md:69](), [README.md:106-126](), [README.md:226-240]()

## Common First-Time Issues

| Issue | Symptom | Solution | Reference |
|-------|---------|----------|-----------|
| Model download failure | "Unable to download model" | Set `HF_ENDPOINT` environment variable | See Network Configuration above |
| Missing vc_redist.x64.exe | Windows exe fails to launch | Install [Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) | [README.md:169]() |
| Python version mismatch | Installation fails | Use Python 3.11-3.12 | [pyproject.toml:8]() |
| Port 7860 in use | GUI fails to start | Use `--serverport` flag | [README.md:273]() |

For additional troubleshooting, see [Troubleshooting](#10).

**Sources:** [README.md:167-171](), [README.md:224-240](), [pyproject.toml:8]()

## Next Steps

1. **Explore CLI options**: See [Command-Line Interface](#3.1) for all available flags.
2. **Try the web interface**: Launch with `pdf2zh -i` and explore the graphical interface.
3. **Configure advanced options**: See [Advanced Configuration](#6) for custom prompts and font management.
4. **Set up translation services**: Configure API keys in [Service Configuration](#4.1).

**Sources:** [README.md:244-281]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/exe-build.yml](.github/workflows/exe-build.yml)
- [Dockerfile](Dockerfile)
- [pdf2zh/converter_docx.py](pdf2zh/converter_docx.py)
- [pdf2zh/mcp_server.py](pdf2zh/mcp_server.py)
- [pyproject.toml](pyproject.toml)
- [script/_pystand_static.int](script/_pystand_static.int)

</details>



This document covers all installation methods for PDFMathTranslate, including system requirements, dependency setup, and post-installation verification. For configuration options after installation, see [Configuration File](#6.1). For immediate usage after installing, see [Quick Start Guide](#2.2).

## Installation Methods Overview

PDFMathTranslate provides five distinct installation paths optimized for different use cases and environments. The system can be deployed as a Python package, containerized application, or standalone Windows executable.

```mermaid
graph TB
    Start["Installation Decision"]
    
    PythonAvail{"Python 3.11-3.12<br/>available?"}
    WindowsUser{"Windows user<br/>wants zero-setup?"}
    DockerUser{"Prefer<br/>containerization?"}
    DevMode{"Development<br/>or production?"}
    FastInstall{"Want fastest<br/>package manager?"}
    
    MethodPip["pip install pdf2zh"]
    MethodUV["uv tool install pdf2zh"]
    MethodDocker["docker pull byaidu/pdf2zh"]
    MethodExe["Download pdf2zh-win64.zip"]
    MethodDev["git clone + uv sync"]
    
    Start --> WindowsUser
    WindowsUser -->|Yes| MethodExe
    WindowsUser -->|No| DockerUser
    
    DockerUser -->|Yes| MethodDocker
    DockerUser -->|No| PythonAvail
    
    PythonAvail -->|No| MethodDocker
    PythonAvail -->|Yes| DevMode
    
    DevMode -->|Development| MethodDev
    DevMode -->|Production| FastInstall
    
    FastInstall -->|Yes| MethodUV
    FastInstall -->|No| MethodPip
    
    MethodPip --> CLI["pdf2zh command<br/>available"]
    MethodUV --> CLI
    MethodDocker --> WebUI["localhost:7860<br/>web interface"]
    MethodExe --> GuiExe["pdf2zh.exe<br/>GUI + CLI"]
    MethodDev --> DevEnv["Development<br/>environment"]
```

**Sources:** [pyproject.toml:1-100](), [.github/workflows/exe-build.yml:1-171](), [Dockerfile:1-29]()

## System Requirements

### Python-Based Installation

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Python Version | 3.11 ≤ version < 3.13 | Python 3.13 is not currently supported |
| Operating System | Linux, macOS, Windows | Supports ARM64 and AMD64 architectures |
| RAM | 2GB minimum | 4GB+ recommended for large PDFs with layout analysis |
| Disk Space | 500MB | Additional space required for models and translation cache |
| Network | Internet connection | Required for initial model download and cloud translation APIs |

The Python version constraint `>=3.11,<3.13` is strictly enforced in the project metadata [pyproject.toml:8]().

### Docker Installation

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Docker | 20.10+ | Docker Desktop or Docker Engine |
| Architecture | linux/amd64, linux/arm64 | Multi-arch images available |
| RAM | 2GB minimum | Includes all system dependencies like LibreOffice |

### Windows Executable

| Component | Requirement | Notes |
|-----------|-------------|-------|
| Windows | 10 or 11 (64-bit) | Portable package, no installation required |
| Visual C++ Runtime | vc_redist.x64.exe | Required for runtime execution |
| Disk Space | 800MB+ | Bundles Python 3.12.9 and optional offline assets |

The Windows executable build environment targets Python 3.12.9 as specified in [.github/workflows/exe-build.yml:13]().

**Sources:** [pyproject.toml:8](), [.github/workflows/exe-build.yml:13](), [Dockerfile:1-29]()

## Installation Method 1: pip

The standard Python package installation method.

### Installation Steps

```bash
# Verify Python version
python --version  # Should show 3.11.x or 3.12.x

# Install package
pip install pdf2zh

# Verify installation
pdf2zh --version
```

### What Gets Installed

The `pip install pdf2zh` command installs the package and its core dependencies defined in [pyproject.toml:13-39]():

- **PDF Parsing & Manipulation:** `pymupdf<1.25.3`, `pdfminer-six==20250416`, `pikepdf` [pyproject.toml:16,32,34]()
- **Layout & AI Inference:** `onnx`, `onnxruntime`, `opencv-python-headless`, `numpy` [pyproject.toml:19,28-30]()
- **Translation Engine:** `openai>=1.0.0`, `deepl`, `ollama`, `xinference-client`, `azure-ai-translation-text<=1.0.1`, `tencentcloud-sdk-python-tmt` [pyproject.toml:20-24,31]()
- **UI Framework:** `gradio<5.36`, `gradio_pdf>=0.0.21` [pyproject.toml:26,33]()
- **Infrastructure:** `peewee>=3.17.8` (Database), `babeldoc>=0.1.22, <0.3.0` (Backend), `fontTools` (Font processing) [pyproject.toml:35-37]()

### Entry Point Registration

The installation registers the `pdf2zh` CLI tool through the script configuration in [pyproject.toml:79]().

**Sources:** [pyproject.toml:13-39,79]()

## Installation Method 2: uv tool

Using `uv` is the recommended method for end-users as it ensures an isolated environment and significantly faster installation.

### Installation Steps

```bash
# Install uv package manager
pip install uv

# Install pdf2zh as an isolated tool
uv tool install --python 3.12 pdf2zh

# Verify installation
pdf2zh --version
```

The CI/CD pipeline heavily utilizes `uv` for environment setup and dependency management [.github/workflows/exe-build.yml:35-39,82-87]().

**Sources:** [.github/workflows/exe-build.yml:35-39,82-87]()

## Installation Method 3: Docker

Ideal for users who want a "batteries-included" setup with system dependencies like LibreOffice pre-configured.

### Basic Usage

```bash
# Pull the image
docker pull ghcr.io/byaidu/pdfmathtranslate

# Run the web interface
docker run -d -p 7860:7860 ghcr.io/byaidu/pdfmathtranslate
```

### Dockerfile Implementation

The Docker image is based on `python3.12-bookworm-slim` [Dockerfile:1](). It installs critical system libraries for layout analysis and document conversion:
- `libgl1`, `libglib2.0-0` (for OpenCV) [Dockerfile:18]()
- `libreoffice-core`, `libreoffice-writer` (for doc/docx conversion) [Dockerfile:18]()

It also performs a `babeldoc --warmup` to pre-download necessary model assets into the image [Dockerfile:22,26]().

**Sources:** [Dockerfile:1-29]()

## Installation Method 4: Windows Standalone Executable

A portable, zero-setup option for Windows users that bundles a complete Python runtime.

### Package Structure and Data Flow

```mermaid
graph TD
    subgraph "Windows Portable Package"
        EXE["pdf2zh.exe (PyStand Launcher)"]
        Runtime["runtime/ (Python 3.12.9 Embed)"]
        Packages["site-packages/ (Dependencies)"]
        StaticInt["_pystand_static.int (Init Script)"]
        Assets["offline_assets_*.zip (Optional)"]
    end

    EXE --> StaticInt
    StaticInt -->|Restore Assets| Assets
    StaticInt -->|Import| Packages
    Packages -->|Execute| Main["pdf2zh.pdf2zh:main"]
```

### Initialization Logic

The `_pystand_static.int` script handles the startup sequence [script/_pystand_static.int:1-29]():
1. **Auto-GUI:** If no arguments are passed, it automatically appends `-i` to launch the Gradio interface [script/_pystand_static.int:8-10]().
2. **Offline Asset Restoration:** It scans for ZIP files starting with `offline_assets_` and calls `babeldoc.assets.assets.restore_offline_assets_package` to provision the local environment [script/_pystand_static.int:12-16]().
3. **Execution:** It invokes the primary entry point `pdf2zh.pdf2zh.main()` [script/_pystand_static.int:19]().

### Build Workflow

The executable is built using GitHub Actions [.github/workflows/exe-build.yml:1-171]():
- **Runtime:** Downloads the official Python 64-bit embeddable ZIP [.github/workflows/exe-build.yml:61-64]().
- **Launcher:** Uses `PyStand` to create a Windows executable that targets the local runtime [.github/workflows/exe-build.yml:66-76]().
- **Assets:** Generates offline assets using `babeldoc --generate-offline-assets` [.github/workflows/exe-build.yml:102]().

**Sources:** [script/_pystand_static.int:1-29](), [.github/workflows/exe-build.yml:1-171]()

## Optional Dependencies

PDFMathTranslate uses optional extras to keep the base installation lightweight [pyproject.toml:41-59]().

| Extra | Dependencies | Purpose |
|-------|--------------|---------|
| `backend` | `flask`, `celery`, `redis` | Enables the HTTP API and background task processing [pyproject.toml:42-46]() |
| `argostranslate` | `argostranslate` | Adds support for local offline translation [pyproject.toml:47-49]() |
| `mcp` | `mcp>=1.6.0` | Enables Model Context Protocol server for Claude Desktop integration [pyproject.toml:50-52]() |
| `cuda` | `onnxruntime-gpu` | Enables NVIDIA GPU acceleration for layout analysis [pyproject.toml:53-55]() |
| `dml` | `onnxruntime-directml` | Enables Windows GPU acceleration via DirectML [pyproject.toml:56-58]() |

### Specialized Setup: Precise Mode

The `precise` extra is a marker [pyproject.toml:59](). To use the precise layout engine, users should run:
```bash
pdf2zh-setup-precise
```
This script is mapped to `pdf2zh.kernel.precise:setup_precise_cli` [pyproject.toml:80]().

**Sources:** [pyproject.toml:41-59,80]()

## System Integration: MCP and Word Conversion

### MCP Server Installation

When installed with the `mcp` extra, the tool can run as an MCP server [pdf2zh/mcp_server.py:1-123](). It provides a `translate_pdf` tool that handles absolute paths and supports both standard STDIO and SSE (Server-Sent Events) transports [pdf2zh/mcp_server.py:20-110]().

### Word Document Support

To enable translation of `.doc` and `.docx` files, the system requires LibreOffice.
- **Linux:** `apt-get install libreoffice-core`
- **macOS:** `brew install --cask libreoffice`

The implementation in `pdf2zh/converter_docx.py` searches for `soffice` or `libreoffice` in the system PATH to perform headless conversion to PDF [pdf2zh/converter_docx.py:24-30]().

**Sources:** [pdf2zh/mcp_server.py:1-123](), [pdf2zh/converter_docx.py:1-51]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



This guide walks you through performing your first PDF translation using PDFMathTranslate. After completing the installation steps (see [2.1]()), you will learn how to translate a PDF document using both the command-line interface and the web GUI, and understand the output files generated.

For advanced options like service selection, multi-threading, and custom prompts, see [3.1](). For Python API usage in your own applications, see [3.5]().

## Your First Translation (CLI)

### Basic Command

The simplest way to translate a PDF is with a single command:

```bash
pdf2zh document.pdf
```

This command:
- Uses Google Translate as the default translation service [pdf2zh/pdf2zh.py:82-87]()
- Translates from English (`en`) to Simplified Chinese (`zh`) [pdf2zh/pdf2zh.py:68-80]()
- Processes all pages in the document [pdf2zh/pdf2zh.py:48-52]()
- Generates output files in the current working directory [pdf2zh/pdf2zh.py:106-110]()

**Sources:** [README.md:108-110](), [pdf2zh/pdf2zh.py:23-29](), [pdf2zh/pdf2zh.py:255-329]()

### Understanding CLI Arguments

```mermaid
graph LR
    Input["Input PDF<br/>'document.pdf'"]
    Command["pdf2zh command"]
    Parser["parse_args()<br/>pdf2zh.py:214-228"]
    Main["main()<br/>pdf2zh.py:255-329"]
    Translate["translate()<br/>high_level.py"]
    Output["Output Files<br/>'document-mono.pdf'<br/>'document-dual.pdf'"]
    
    Input --> Command
    Command --> Parser
    Parser --> Main
    Main --> Translate
    Translate --> Output
    
    Parser --> PageParse["Page Selection<br/>'--pages'/'-p'"]
    Parser --> LangIn["Source Language<br/>'--lang-in'/'-li'<br/>default: 'en'"]
    Parser --> LangOut["Target Language<br/>'--lang-out'/'-lo'<br/>default: 'zh'"]
    Parser --> Service["Translation Service<br/>'--service'/'-s'<br/>default: 'google'"]
    
    PageParse --> Main
    LangIn --> Main
    LangOut --> Main
    Service --> Main
```

**Sources:** [pdf2zh/pdf2zh.py:21-211](), [pdf2zh/pdf2zh.py:214-228]()

### Translation with Options

| Option | Purpose | Example |
|--------|---------|---------|
| `-p` / `--pages` | Translate specific pages | `pdf2zh document.pdf -p 1` (first page only) |
| `-li` / `--lang-in` | Source language code | `pdf2zh document.pdf -li en` |
| `-lo` / `--lang-out` | Target language code | `pdf2zh document.pdf -lo zh` |
| `-s` / `--service` | Translation service | `pdf2zh document.pdf -s deepl` |
| `-o` / `--output` | Output directory | `pdf2zh document.pdf -o ./translated` |
| `--mode` | Kernel version | `pdf2zh document.pdf --mode precise` (v2 kernel) |

**Page Selection Syntax:**
- Single page: `-p 1` (translates only page 1)
- Multiple pages: `-p 1,3,5` (translates pages 1, 3, and 5)
- Page range: `-p 1-5` (translates pages 1 through 5)
- Combined: `-p 1,3-5,8` (translates pages 1, 3, 4, 5, and 8)

**Sources:** [pdf2zh/pdf2zh.py:47-102](), [pdf2zh/pdf2zh.py:175-180](), [pdf2zh/pdf2zh.py:217-226]()

## GUI Translation

### Starting the Web Interface

Launch the Gradio-based web interface:

```bash
pdf2zh -i
```

The GUI will automatically open in your default browser at `http://localhost:7860/`. If the browser does not open automatically, navigate to this URL manually.

To enable public sharing (generates a temporary public URL):

```bash
pdf2zh -i --share
```

To specify a custom port:

```bash
pdf2zh -i --serverport 8080
```

**Sources:** [README.md:143-150](), [pdf2zh/pdf2zh.py:103-112](), [pdf2zh/pdf2zh.py:157-160]()

### GUI Translation Workflow

```mermaid
graph TB
    Start["User Opens GUI<br/>'localhost:7860'"]
    Upload["Upload PDF<br/>'file_input'"]
    Config["Configure Options<br/>'service', 'lang_from', 'lang_to'"]
    Translate["Click 'Translate'<br/>'translate_btn'"]
    Process["translate_file()<br/>gui.py:200-354"]
    
    Start --> Upload
    Upload --> Config
    Config --> Translate
    Translate --> Process
    
    Process --> Copy["Copy to output dir<br/>'pdf2zh_files/'"]
    Copy --> Execute["Execute Translation<br/>'translate(**param)'<br/>high_level.py"]
    Execute --> Progress["Progress Bar<br/>'progress_bar' callback<br/>gui.py:304-308"]
    Progress --> Complete["Translation Complete"]
    
    Complete --> OutputMono["Download Mono PDF<br/>'output_file_mono'<br/>'{filename}-mono.pdf'"]
    Complete --> OutputDual["Download Dual PDF<br/>'output_file_dual'<br/>'{filename}-dual.pdf'"]
```

**Sources:** [pdf2zh/gui.py:200-354](), [pdf2zh/gui.py:526-772]()

### Service Selection and Environment Variables

When you select a translation service in the GUI, the system dynamically displays required configuration fields based on the `BaseTranslator` definition.

```mermaid
graph TB
    ServiceSelect["Service Dropdown<br/>'service' component"]
    Handler["on_select_service()<br/>gui.py:619-646"]
    ServiceMap["service_map<br/>gui.py:54-78"]
    Translator["BaseTranslator subclass<br/>'translator.py'"]
    
    ServiceSelect --> Handler
    Handler --> ServiceMap
    ServiceMap --> Translator
    
    Translator --> EnvCheck["Check 'translator.envs'<br/>Required API keys/models"]
    EnvCheck --> ConfigMgr["ConfigManager.get_env_by_translatername()"]
    ConfigMgr --> Display["Display env fields<br/>'envs[0]', 'envs[1]'"]
```

**Example: OpenAI Service**
- When you select "OpenAI", the GUI displays:
  - `OPENAI_API_KEY` field (required)
  - `OPENAI_MODEL` field (optional, defaults to `gpt-4o-mini`)

**Sources:** [pdf2zh/gui.py:54-78](), [pdf2zh/gui.py:619-646](), [pdf2zh/gui.py:292-300]()

## Understanding Output Files

Every translation generates two PDF files:

### Mono-Language PDF (`document-mono.pdf`)

The mono-language PDF contains **only the translated text** in the target language. The original source language text is replaced entirely.

**Use cases:**
- Reading the document in the target language without distraction.
- Smaller file size compared to dual PDF.

**File naming:** `{original_filename}-mono.pdf` [pdf2zh/gui.py:272-275]()

### Dual-Language PDF (`document-dual.pdf`)

The dual-language PDF contains **both original and translated text**. Each text block shows:
- Original text in the source language.
- Translated text in the target language.

**Use cases:**
- Cross-referencing translation accuracy.
- Language learning and academic review.

**File naming:** `{original_filename}-dual.pdf` [pdf2zh/gui.py:342-354]()

**Sources:** [README.md:55](), [pdf2zh/gui.py:272-275](), [pdf2zh/gui.py:342-354]()

### Output File Locations

| Interface | Output Location | Notes |
|-----------|----------------|-------|
| CLI | Current working directory | Use `-o` flag to specify different directory [pdf2zh/pdf2zh.py:89-94]() |
| GUI | `pdf2zh_files/` subdirectory | Automatically created in working directory [pdf2zh/gui.py:256-276]() |

**Sources:** [pdf2zh/gui.py:256-276](), [pdf2zh/pdf2zh.py:89-94]()

## Quick Start Examples

### Example 1: First Page Translation

Translate only the first page to verify quality:

```bash
pdf2zh research_paper.pdf -p 1
```

### Example 2: Batch Directory Translation

Translate all PDFs and Word documents in a folder:

```bash
pdf2zh ./my_papers --dir
```

**Sources:** [pdf2zh/pdf2zh.py:163-166](), [pdf2zh/pdf2zh.py:231-252]()

### Example 3: Using Precise Mode (v2 Kernel)

Use the experimental precise mode for better layout handling:

```bash
pdf2zh document.pdf --mode precise
```

**Sources:** [README.md:65](), [pdf2zh/pdf2zh.py:175-180]()

## Translation Progress Tracking

```mermaid
sequenceDiagram
    participant User
    participant CLI as "CLI/GUI"
    participant Main as "main()<br/>pdf2zh.py"
    participant Translate as "translate()<br/>high_level.py"
    participant Progress as "Progress Callback"
    
    User->>CLI: Execute translation
    CLI->>Main: Parse arguments
    Main->>Translate: Call translate(**params)
    Translate->>Progress: Update status
    Progress->>User: Display "Translating... 45%"
    
    Translate->>Main: Translation complete
    Main->>User: Show output file paths
```

**Sources:** [pdf2zh/gui.py:304-308](), [pdf2zh/gui.py:254]()

## Troubleshooting First Translation

| Issue | Cause | Solution |
|-------|-------|----------|
| `No input` error | No file provided | Ensure PDF path is correct. |
| `Exceeds file size limit` | Demo resource limit | Use local installation via `pip install pdf2zh`. |
| `API Key missing` | Commercial service selected | Set env variable or enter key in GUI. |
| GUI won't start | Port 7860 in use | Use `--serverport [PORT]` to specify a new one. |
| Layout broken | Complex layout | Try `--mode precise` for experimental v2 kernel. |

**Sources:** [pdf2zh/gui.py:260-270](), [pdf2zh/pdf2zh.py:157-160](), [pdf2zh/pdf2zh.py:175-180]()

---

# Page: User Interfaces

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/gui.py](pdf2zh/gui.py)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



PDFMathTranslate provides seven distinct user interfaces to accommodate different use cases, from command-line automation to interactive web applications and AI assistant integrations. This page provides an overview of each interface and guidance on selecting the appropriate one for your needs.

For information about the core translation engine that all interfaces use, see [PDF Processing Pipeline](#5). For details on configuring translation services across all interfaces, see [Translation Services](#4).

---

## Interface Types

PDFMathTranslate exposes the following interfaces:

| Interface | Entry Point | Primary Use Case | Requires Installation |
|-----------|-------------|------------------|---------------------|
| **Command-Line Interface** | `pdf2zh [options] file.pdf` | Batch processing, automation, scripting | Yes (pip/uv) |
| **Web GUI (Gradio)** | `pdf2zh -i` | Interactive translation, visual preview | Yes (pip/uv) |
| **Docker Container** | `docker run -p 7860:7860 byaidu/pdf2zh` | Isolated deployment, cloud hosting | No (Docker only) |
| **HTTP API** | `pdf2zh --flask` + `pdf2zh --celery worker` | Integration with web services, async tasks | Yes (pip + backend extras) |
| **Python API** | `from pdf2zh import translate, translate_stream` | Programmatic integration in Python applications | Yes (pip/uv) |
| **MCP Server** | `pdf2zh --mcp [--sse]` | AI assistant integration (Claude, etc.) | Yes (pip/uv) |
| **Zotero Plugin** | External plugin installation | Academic reference management workflow | Plugin only |

**Sources**: [pdf2zh/pdf2zh.py:103-123](), [pdf2zh/pdf2zh.py:204-209](), [pdf2zh/gui.py:221-240]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph UserLayer["User Interaction Layer"]
        CLI["Command-Line Interface<br/>pdf2zh.py<br/>argparse parser"]
        GUI["Web GUI<br/>gui.py<br/>Gradio server"]
        Docker["Docker Container<br/>byaidu/pdf2zh image"]
        HTTPServer["HTTP API Server<br/>flask_app.py<br/>Flask routes"]
        HTTPWorker["Celery Worker<br/>celery_worker.py<br/>Task processor"]
        PythonAPI["Python API<br/>high_level.py<br/>translate()"]
        MCPStdio["MCP Server<br/>mcp_server.py<br/>STDIO mode"]
        MCPSse["MCP Server<br/>mcp_server.py<br/>SSE mode"]
        Zotero["Zotero Plugin<br/>External integration"]
    end
    
    subgraph CoreLayer["Core Translation Engine"]
        HighLevel["High-Level API<br/>pdf2zh.high_level<br/>translate()"]
        Converter["PDF Converter<br/>pdf2zh.converter<br/>TranslateConverter"]
        Cache["Translation Cache<br/>pdf2zh.cache<br/>SQLite database"]
    end
    
    subgraph BackendLayer["Backend Infrastructure"]
        Redis["Redis<br/>Message broker"]
        TaskQueue["Celery Task Queue<br/>Async job processing"]
    end
    
    CLI --> HighLevel
    GUI --> HighLevel
    Docker --> GUI
    PythonAPI --> HighLevel
    
    HTTPServer --> TaskQueue
    TaskQueue --> Redis
    HTTPWorker --> Redis
    HTTPWorker --> HighLevel
    
    MCPStdio --> HighLevel
    MCPSse --> HighLevel
    
    Zotero --> HighLevel
    
    HighLevel --> Converter
    HighLevel --> Cache
    
    style CLI fill:#f9f9f9
    style GUI fill:#f9f9f9
    style HTTPServer fill:#f9f9f9
    style PythonAPI fill:#f9f9f9
    style MCPStdio fill:#f9f9f9
    style HighLevel fill:#e8e8e8
```

**Diagram: User Interface Architecture** - All user-facing interfaces converge on the core translation engine through the high-level API functions. The HTTP API adds an asynchronous layer using Celery with Redis as the message broker.

**Sources**: [pdf2zh/pdf2zh.py:255-300](), [pdf2zh/gui.py:221-240](), [pdf2zh/high_level.py:10-50]()

---

## Entry Point Mapping

```mermaid
graph LR
    subgraph Commands["Command Entry Points"]
        cmd1["pdf2zh file.pdf"]
        cmd2["pdf2zh -i"]
        cmd3["pdf2zh --flask"]
        cmd4["pdf2zh --mcp"]
        cmd5["pdf2zh --mcp --sse"]
    end
    
    subgraph Modules["Python Modules"]
        main["pdf2zh.pdf2zh<br/>main() parser"]
        gui["pdf2zh.gui<br/>Gradio interface"]
        flask_app["pdf2zh.flask_app<br/>Flask server"]
        mcp["pdf2zh.mcp_server<br/>FastMCP server"]
        api["pdf2zh.high_level<br/>translate()"]
    end
    
    subgraph CoreFunctions["Core Logic"]
        translate_func["translate(<br/>  files, lang_in, lang_out,<br/>  service, thread<br/>)"]
        translate_stream_func["translate_stream(<br/>  stream, lang_in, lang_out,<br/>  service, thread<br/>)"]
    end
    
    cmd1 --> main
    cmd2 --> main
    cmd3 --> main
    cmd4 --> main
    cmd5 --> main
    
    main --> gui
    main --> flask_app
    main --> mcp
    main --> api
    
    gui --> api
    flask_app --> api
    mcp --> api
    
    api --> translate_func
    api --> translate_stream_func
    
    style cmd1 fill:#f9f9f9
    style cmd2 fill:#f9f9f9
    style translate_func fill:#e8e8e8
```

**Diagram: Command-Line Entry Points to Code Entities** - Shows how `pdf2zh.pdf2zh.main` [pdf2zh/pdf2zh.py:255-256]() routes execution to specialized modules like `pdf2zh.gui` [pdf2zh/gui.py:11-12]() or `pdf2zh.mcp_server` [pdf2zh/pdf2zh.py:204-209](), all eventually invoking the `translate` [pdf2zh/high_level.py:19-19]() function.

**Sources**: [pdf2zh/pdf2zh.py:21-211](), [pdf2zh/gui.py:74-99](), [pdf2zh/high_level.py:10-50]()

---

## Interface Comparison

### Execution Model

| Interface | Execution | Progress Tracking | Output Location | Concurrency |
|-----------|-----------|-------------------|-----------------|-------------|
| CLI | Synchronous | `tqdm` progress bar | Current directory or `-o` | Single task |
| GUI | Synchronous per-session | `gr.Progress()` | Browser download | Multiple concurrent users |
| Docker | Depends on mode | Depends on mode | Container or mounted volume | Multiple containers |
| HTTP API | Asynchronous (Celery) | Polling `/v1/translate/{id}` | Retrieved via API | Multiple concurrent tasks |
| Python API | Synchronous | None (direct call) | Return values | Caller controls threading |
| MCP Server | Async (FastMCP) | MCP Tool Context | Absolute paths | Single task per invocation |

**Sources**: [pdf2zh/pdf2zh.py:96-101](), [pdf2zh/gui.py:238-238](), [pdf2zh/pdf2zh.py:204-209]()

---

## Command-Line Interface (CLI)

The CLI is the primary interface for automation. It is defined in `pdf2zh.pdf2zh` using `argparse`.

**Basic usage:**
```bash
pdf2zh document.pdf                    # Translate to default (Chinese)
pdf2zh document.pdf -li en -lo ja      # English to Japanese
pdf2zh *.pdf --dir                     # Batch translate directory
```

**Key Flags:**
- `--pages` or `-p`: Page selection [pdf2zh/pdf2zh.py:47-52]()
- `--service` or `-s`: Translation service (e.g., `google`, `openai`) [pdf2zh/pdf2zh.py:81-87]()
- `--thread` or `-t`: Concurrent translation threads [pdf2zh/pdf2zh.py:96-101]()
- `--mode`: `fast` or `precise` [pdf2zh/pdf2zh.py:174-180]()

See [Command-Line Interface](#3.1) for a comprehensive flag reference.

**Sources**: [pdf2zh/pdf2zh.py:21-211]()

---

## Web GUI (Gradio)

The Gradio-based web interface provides interactive translation with visual PDF preview. It is implemented in `pdf2zh.gui`.

**Launching:**
```bash
pdf2zh -i                              # Start GUI
pdf2zh -i --share                      # Create public Gradio URL
```

**Key features:**
- `service_map`: Dynamically populated list of ~20 translators [pdf2zh/gui.py:74-99]()
- `lang_map`: Multi-language support [pdf2zh/gui.py:102-113]()
- `_LazyModel`: Defers loading layout models until needed for fast startup [pdf2zh/gui.py:55-70]()

See [Web GUI (Gradio)](#3.2) for detailed interface documentation.

**Sources**: [pdf2zh/gui.py:1-250]()

---

## Docker Deployment

Docker provides isolated deployments. By default, the entry point runs the command-line interface which can be toggled to GUI or API modes.

See [Docker Deployment](#3.3) for volume mounting and environment configuration.

---

## HTTP API

The HTTP API enables integration with web services and supports asynchronous task processing via Celery.

**Key Components:**
- Flask endpoints for task submission [pdf2zh/pdf2zh.py:113-117]()
- Celery worker for background processing [pdf2zh/pdf2zh.py:118-122]()

See [HTTP API](#3.4) for complete endpoint reference.

**Sources**: [pdf2zh/pdf2zh.py:113-122]()

---

## Python API

For programmatic integration, `pdf2zh.high_level` exposes the core functions.

**Core Functions:**
- `translate(...)`: Main entry point for file-based translation [pdf2zh/high_level.py:19-19]()
- `translate_stream(...)`: Used for in-memory processing, especially in MCP and API modes.

See [Python API](#3.5) for complete parameter reference and examples.

**Sources**: [pdf2zh/high_level.py:10-50]()

---

## MCP Server

The Model Context Protocol (MCP) server enables AI assistants like Claude Desktop to translate PDFs directly.

**Modes:**
- **STDIO mode** (`pdf2zh --mcp`): Standard input/output for desktop AI clients [pdf2zh/pdf2zh.py:204-206]()
- **SSE mode** (`pdf2zh --mcp --sse`): Server-sent events over HTTP [pdf2zh/pdf2zh.py:207-209]()

See [MCP Server](#3.6) for tool registration details and configuration.

**Sources**: [pdf2zh/pdf2zh.py:204-209]()

---

## Zotero Plugin

The external Zotero plugin integrates PDF translation into academic reference management. It relies on the local `pdf2zh` installation.

See [Zotero Plugin](#3.7) for installation and usage.

---

# Page: Command-Line Interface

# Command-Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)
- [test/test_cli.py](test/test_cli.py)

</details>



This page documents the command-line interface (CLI) provided by the `pdf2zh` command. The CLI is the primary interface for translating PDF and Word documents directly from the terminal, supporting single files, multiple files, online URLs, and batch directory processing.

For programmatic integration in Python code, see [Python API](#3.5). For web-based interaction, see [Web GUI (Gradio)](#3.2). For Docker-based deployment, see [Docker Deployment](#3.3).

## Entry Point and Command Structure

The CLI is implemented in [pdf2zh/pdf2zh.py:1-468]() and registered as the `pdf2zh` console entry point. The command follows this basic structure:

```bash
pdf2zh [files...] [options]
```

The command can accept multiple input sources:
- **Local files**: `pdf2zh document.pdf`
- **Word files**: `pdf2zh document.docx` (converted to PDF automatically via [pdf2zh/converter_docx.py:1-25]())
- **Online URLs**: `pdf2zh http://arxiv.org/paper.pdf`
- **Multiple files**: `pdf2zh doc1.pdf doc2.pdf doc3.pdf`
- **Directory batch**: `pdf2zh --dir /path/to/pdfs/`

**Basic Command Flow**

```mermaid
flowchart TD
    Entry["pdf2zh command"] --> ParseArgs["parse_args()"]
    ParseArgs --> CheckMode{"Mode Selection"}
    
    CheckMode -->|"-i flag"| GUI["Launch Gradio GUI<br/>setup_gui()"]
    CheckMode -->|"--flask flag"| Flask["Start Flask API<br/>flask_app.run()"]
    CheckMode -->|"--celery flag"| Celery["Start Celery Worker<br/>celery_app.start()"]
    CheckMode -->|"--mcp flag"| MCP["Launch MCP Server<br/>create_mcp_app()"]
    CheckMode -->|"--babeldoc flag"| BabelDOC["yadt_main()<br/>BabelDOC Pipeline"]
    CheckMode -->|"default"| Standard["translate()<br/>Standard Pipeline"]
    
    Standard --> Output["Generate PDFs<br/>*-mono.pdf<br/>*-dual.pdf"]
    BabelDOC --> Output
    
    style Entry fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Sources**: [pdf2zh/pdf2zh.py:255-330]()

## Argument Parser Configuration

The CLI uses Python's `argparse` module configured in the `create_parser()` function [pdf2zh/pdf2zh.py:21-211](). Arguments are organized into groups: core arguments and a "Parser" group for PDF-specific settings.

**Argument Parser Structure**

```mermaid
graph TB
    subgraph "create_parser()"
        Parser["ArgumentParser"]
        CoreGroup["Core Arguments"]
        ParseGroup["Parser Group"]
    end
    
    Parser --> CoreGroup
    Parser --> ParseGroup
    
    CoreGroup --> Files["files<br/>positional<br/>nargs='*'"]
    CoreGroup --> Version["--version, -v<br/>action='version'"]
    CoreGroup --> Debug["--debug, -d<br/>action='store_true'"]
    
    ParseGroup --> Pages["--pages, -p<br/>type=str"]
    ParseGroup --> LangIn["--lang-in, -li<br/>default='en'"]
    ParseGroup --> LangOut["--lang-out, -lo<br/>default='zh'"]
    ParseGroup --> Service["--service, -s<br/>default='google'"]
    ParseGroup --> Thread["--thread, -t<br/>default=4"]
    ParseGroup --> Output["--output, -o<br/>type=str"]
    ParseGroup --> VFont["--vfont, -f<br/>regex pattern"]
    ParseGroup --> VChar["--vchar, -c<br/>regex pattern"]
    ParseGroup --> Compatible["--compatible, -cp<br/>action='store_true'"]
    ParseGroup --> Backend["--backend<br/>choices=['auto','cpu','cuda','dml']"]
    ParseGroup --> Mode["--mode<br/>choices=['fast','precise']"]
    ParseGroup --> SkipSubset["--skip-subset-fonts<br/>action='store_true'"]
    ParseGroup --> IgnoreCache["--ignore-cache<br/>action='store_true'"]
    ParseGroup --> Share["--share<br/>action='store_true'"]
    ParseGroup --> Authorized["--authorized<br/>nargs='+'"]
    ParseGroup --> Prompt["--prompt<br/>type=str"]
    ParseGroup --> ONNX["--onnx<br/>type=str"]
    ParseGroup --> Port["--serverport<br/>type=int"]
    ParseGroup --> Dir["--dir<br/>action='store_true'"]
    ParseGroup --> Config["--config<br/>type=str"]
    ParseGroup --> BabelDoc["--babeldoc<br/>action='store_true'"]
    ParseGroup --> MCP["--mcp<br/>action='store_true'"]
    ParseGroup --> SSE["--sse<br/>action='store_true'"]
    
    style Parser fill:#f9f9f9
    style CoreGroup fill:#f9f9f9
    style ParseGroup fill:#f9f9f9
```

**Sources**: [pdf2zh/pdf2zh.py:21-211]()

## Core Arguments

### Files (Positional)

```bash
pdf2zh document.pdf
pdf2zh doc1.pdf doc2.docx
pdf2zh http://example.com/paper.pdf
```

Defined at [pdf2zh/pdf2zh.py:23-29]() as a positional argument with `nargs="*"`. If a Word file (`.doc`, `.docx`) is provided, it is converted to PDF using `convert_to_pdf` at [pdf2zh/pdf2zh.py:326]().

### Version Information

```bash
pdf2zh --version
pdf2zh -v
```

Displays version string `pdf2zh v{__version__}` and exits. Implemented at [pdf2zh/pdf2zh.py:30-35](). As verified in tests, this flag triggers an exit before loading heavy modules like `high_level` or `doclayout` [test/test_cli.py:22-33]().

### Debug Mode

```bash
pdf2zh document.pdf --debug
pdf2zh document.pdf -d
```

Enables debug-level logging. Sets `logging.INFO` for the main logger while allowing internal modules to use debug logging if configured [pdf2zh/pdf2zh.py:260-267]().

## Translation Configuration Options

| Option | Short | Type | Default | Description |
|--------|-------|------|---------|-------------|
| `--lang-in` | `-li` | string | `en` | Source language code |
| `--lang-out` | `-lo` | string | `zh` | Target language code |
| `--service` | `-s` | string | `google` | Translation service name |
| `--thread` | `-t` | integer | `4` | Translation thread count |
| `--mode` | N/A | string | `fast` | `fast` (v1) or `precise` (v2) |

**Precise Mode:** The `--mode precise` option enables the v2 kernel which requires the `pdf2zh_next` package [pdf2zh/pdf2zh.py:175-180]().

**Sources**: [pdf2zh/pdf2zh.py:68-101](), [pdf2zh/pdf2zh.py:175-180]()

## Page Selection

```bash
pdf2zh document.pdf --pages 1
pdf2zh document.pdf --pages 1-5
pdf2zh document.pdf --pages 1-3,5,7-10
pdf2zh document.pdf -p 1,3,5
```

The parsing logic at [pdf2zh/pdf2zh.py:214-228]() converts the string specification into a zero-indexed list:

**Page Parsing Logic**

```mermaid
flowchart LR
    Input["--pages '1-3,5'"]
    Split["Split by comma"]
    Process["For each segment"]
    Range{"Contains '-'?"}
    
    Input --> Split
    Split --> Process
    Process --> Range
    Range -->|Yes| Expand["range(int(start)-1, int(end))"]
    Range -->|No| Single["int(p)-1"]
    
    Expand --> List["parsed_args.pages<br/>[0,1,2,4]"]
    Single --> List
    
    style Input fill:#f9f9f9
    style List fill:#f9f9f9
```

**Sources**: [pdf2zh/pdf2zh.py:48-52](), [pdf2zh/pdf2zh.py:214-228]()

## Exception Handling Options

### Formula Font and Character Preservation

- **`--vfont` / `-f`**: Regex to match font names of formulas [pdf2zh/pdf2zh.py:54-59]().
- **`--vchar` / `-c`**: Regex to match characters of formulas [pdf2zh/pdf2zh.py:61-66]().

These are passed to the kernel to prevent the translation engine from modifying mathematical expressions identified by specific fonts or character sets.

**Sources**: [pdf2zh/pdf2zh.py:54-66](), [docs/ADVANCED.md:106-120]()

## PDF Processing and Backend

### ONNX Runtime Backend

```bash
pdf2zh document.pdf --backend cuda
```

The `--backend` flag allows selecting the ONNX Runtime execution provider: `auto`, `cpu`, `cuda`, or `dml` [pdf2zh/pdf2zh.py:149-154](). This controls hardware acceleration for the DocLayout-YOLO model.

### Compatibility and Fonts

- **`--compatible` / `-cp`**: Converts PDF to PDF/A format to improve parsing compatibility [pdf2zh/pdf2zh.py:136-140]().
- **`--skip-subset-fonts`**: Disables font subsetting. This increases file size but improves compatibility with some PDF readers [pdf2zh/pdf2zh.py:190-195]().
- **`--ignore-cache`**: Bypasses the SQLite translation cache to force fresh API calls [pdf2zh/pdf2zh.py:198-201]().

**Sources**: [pdf2zh/pdf2zh.py:136-201]()

## Batch Processing

### Directory Translation

```bash
pdf2zh --dir /path/to/pdfs/
```

When `--dir` is set, the system treats the first file argument as a root directory. The `find_all_files_in_directory()` function [pdf2zh/pdf2zh.py:231-252]() recursively searches for `.pdf`, `.doc`, and `.docx` files.

**Directory Processing Flow**

```mermaid
flowchart TB
    DirFlag["--dir flag"]
    Path["parsed_args.files[0]"]
    Walker["os.walk(Path)"]
    ExtCheck{"Extension matches?"}
    List["file_paths list"]
    
    DirFlag --> Path
    Path --> Walker
    Walker --> ExtCheck
    ExtCheck -->|".pdf, .doc, .docx"| List
    List --> Loop["For each file in list"]
    Loop --> Translate["translate()"]
    
    style DirFlag fill:#f9f9f9
    style List fill:#f9f9f9
```

**Sources**: [pdf2zh/pdf2zh.py:163-166](), [pdf2zh/pdf2zh.py:231-252](), [pdf2zh/pdf2zh.py:322-326]()

## Execution Modes Reference

| Flag | Mode | Function Called | Description |
|------|------|-----------------|-------------|
| `-i` / `--interactive` | Gradio GUI | `setup_gui()` | Launches web interface [pdf2zh/pdf2zh.py:274]() |
| `--flask` | HTTP API | `flask_app.run()` | Starts Flask server [pdf2zh/pdf2zh.py:285]() |
| `--celery` | Task Queue | `celery_app.start()` | Starts Celery worker [pdf2zh/pdf2zh.py:291]() |
| `--mcp` | MCP Server | `create_mcp_app()` | Starts MCP STDIO server [pdf2zh/pdf2zh.py:305]() |
| `--sse` | MCP (SSE) | `create_mcp_app()` | Starts MCP SSE server [pdf2zh/pdf2zh.py:305]() |
| `--babeldoc` | Experimental | `yadt_main()` | Uses BabelDOC pipeline [pdf2zh/pdf2zh.py:320]() |

**Sources**: [pdf2zh/pdf2zh.py:274-321]()

## Custom Prompting

```bash
pdf2zh document.pdf --prompt custom_prompt.txt
```

If a prompt file is provided, the CLI reads the file content at [pdf2zh/pdf2zh.py:297-303](). This prompt is passed to the translation engine, allowing users to override the default LLM instructions for services like OpenAI or Zhipu.

**Sources**: [pdf2zh/pdf2zh.py:130-133](), [pdf2zh/pdf2zh.py:297-303]()

---

# Page: Web GUI (Gradio)

# Web GUI (Gradio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_GUI.md](docs/README_GUI.md)
- [docs/images/after.png](docs/images/after.png)
- [docs/images/before.png](docs/images/before.png)
- [pdf2zh/gui.py](pdf2zh/gui.py)

</details>



The Web GUI provides an interactive browser-based interface for translating PDF documents using the Gradio framework. This interface exposes all major translation features through a visual workflow, eliminating the need for command-line interaction.

For programmatic usage without the GUI, see [Python API](#3.5). For automated deployments, see [Docker Deployment](#3.3) and [HTTP API](#3.4).

## Purpose and Scope

The Gradio-based web interface serves as the primary graphical front-end for PDFMathTranslate. It runs a local web server (default port 7860) that provides:
- File upload and URL-based PDF input.
- Visual translation service selection with dynamic configuration.
- Real-time progress tracking during translation.
- PDF preview capabilities for input and output documents.
- Access to all translation options through dropdown menus and text fields.
- Optional authentication and public sharing capabilities.

**Sources:** [pdf2zh/gui.py:1-892](), [docs/README_GUI.md:1-41]()

## Launching the GUI

The GUI can be launched through multiple methods:

### Command Line Launch
```bash
pdf2zh -i
```
This starts the Gradio server and automatically opens `http://localhost:7860` in the default browser.

### Custom Port
```bash
pdf2zh -i --serverport 8080
```

### Python API Launch
```python
from pdf2zh.gui import setup_gui

setup_gui(share=False, auth_file=["", ""], server_port=7860)
```

### With Public Sharing
```bash
pdf2zh -i --share
```
This generates a public Gradio share link for remote access.

### With Authorization
```bash
pdf2zh -i --authorized users.txt auth.html
```
The `users.txt` file contains comma-separated username/password pairs, one per line. The optional `auth.html` file provides custom authentication page content.

**Sources:** [pdf2zh/gui.py:804-886](), [docs/README_GUI.md:7]()

## Architecture Overview

The Gradio GUI is structured as a reactive web application with event-driven updates.

### System Interaction Diagram
This diagram bridges the visual UI components to the underlying code entities.

```mermaid
graph TB
    subgraph "Entry Point"
        setup_gui["setup_gui()<br/>pdf2zh/gui.py:804"]
    end
    
    subgraph "Gradio Application"
        demo["gr.Blocks demo<br/>pdf2zh/gui.py:526"]
        custom_css["Custom CSS Styling<br/>pdf2zh/gui.py:478"]
        custom_theme["Custom Blue Theme<br/>pdf2zh/gui.py:464"]
    end
    
    subgraph "UI Components"
        file_type["file_type Radio<br/>File/Link"]
        file_input["file_input File<br/>Upload Widget"]
        link_input["link_input Textbox<br/>URL Input"]
        service["service Dropdown<br/>Translation Service"]
        envs["envs List<br/>3 Textbox Widgets"]
        lang_from["lang_from Dropdown"]
        lang_to["lang_to Dropdown"]
        page_range["page_range Radio"]
        page_input["page_input Textbox"]
        translate_btn["translate_btn Button"]
        cancellation_btn["cancellation_btn Button"]
        preview["preview PDF Widget"]
        output_file_mono["output_file_mono File"]
        output_file_dual["output_file_dual File"]
    end
    
    subgraph "Event Handlers"
        on_select_service["on_select_service()<br/>pdf2zh/gui.py:619"]
        on_select_filetype["on_select_filetype()<br/>pdf2zh/gui.py:648"]
        on_select_page["on_select_page()<br/>pdf2zh/gui.py:654"]
        translate_file["translate_file()<br/>pdf2zh/gui.py:221"]
        stop_translate_file["stop_translate_file()<br/>pdf2zh/gui.py:204"]
    end
    
    subgraph "Translation Backends"
        translate_func["translate()<br/>pdf2zh/high_level.py"]
        babeldoc_translate_file["babeldoc_translate_file()<br/>pdf2zh/gui.py:357"]
    end
    
    subgraph "Mappings"
        service_map["service_map<br/>Dict[str, BaseTranslator]<br/>pdf2zh/gui.py:74"]
        lang_map["lang_map<br/>Dict[str, str]<br/>pdf2zh/gui.py:102"]
        page_map["page_map<br/>Dict[str, List[int]]<br/>pdf2zh/gui.py:116"]
    end
    
    subgraph "Configuration"
        ConfigManager["ConfigManager<br/>pdf2zh/config.py"]
        enabled_services["enabled_services<br/>Service Filter<br/>pdf2zh/gui.py:141"]
        hidden_gradio_details["hidden_gradio_details<br/>Hide API Keys<br/>pdf2zh/gui.py:158"]
    end
    
    setup_gui --> demo
    demo --> custom_css
    demo --> custom_theme
    demo --> file_type
    demo --> service
    
    file_type --> on_select_filetype
    on_select_filetype --> file_input
    on_select_filetype --> link_input
    
    service --> on_select_service
    on_select_service --> envs
    on_select_service --> service_map
    
    page_range --> on_select_page
    on_select_page --> page_input
    
    translate_btn --> translate_file
    cancellation_btn --> stop_translate_file
    
    translate_file --> translate_func
    translate_file --> babeldoc_translate_file
    translate_file --> output_file_mono
    translate_file --> output_file_dual
    translate_file --> preview
    
    service_map --> ConfigManager
    lang_map --> ConfigManager
    enabled_services --> ConfigManager
    hidden_gradio_details --> ConfigManager
```

**Sources:** [pdf2zh/gui.py:526-772](), [pdf2zh/gui.py:464-501](), [pdf2zh/gui.py:74-158]()

## UI Layout Structure

The interface uses a two-column layout defined in `gr.Blocks`:

| Component | Location | Purpose |
|-----------|----------|---------|
| **Left Column** | `gr.Column(scale=1)` | Input controls and configuration |
| File Type Selector | Radio buttons | Choose between file upload or URL |
| File Upload | `file_input` widget | Accept `.pdf` files |
| URL Input | `link_input` textbox | Download PDF from remote URL |
| Service Dropdown | `service` dropdown | Select translation service (e.g., Google, OpenAI) |
| Environment Variables | `envs[0-2]` textboxes | Service-specific configuration (API keys, models, endpoints) |
| Language Selectors | `lang_from`, `lang_to` | Source and target languages |
| Page Range | `page_range` radio + `page_input` | Select pages to translate |
| Advanced Options | Accordion panel | Threading, caching, font options, BabelDOC toggle |
| Translate Button | Primary button | Initiate translation via `translate_file` |
| Cancel Button | Secondary button | Stop active translation via `stop_translate_file` |
| **Right Column** | `gr.Column(scale=2)` | Preview and output |
| PDF Preview | `preview` PDF widget | Display uploaded or translated PDFs |
| Output Downloads | `output_file_mono`, `output_file_dual` | Download translated files |

**Sources:** [pdf2zh/gui.py:538-711]()

## Translation Workflow

The following diagram traces the execution flow when a user clicks the "Translate" button:

```mermaid
flowchart TD
    Start["User clicks Translate button"]
    
    translate_file_entry["translate_file() called<br/>pdf2zh/gui.py:221"]
    
    create_session["Generate session_id<br/>uuid.uuid4()<br/>Create cancellation_event"]
    
    check_demo{"flag_demo == True?"}
    verify_recaptcha["verify_recaptcha()<br/>pdf2zh/gui.py:162"]
    recaptcha_fail["Raise gr.Error<br/>'reCAPTCHA fail'"]
    
    check_input_type{"file_type?"}
    
    copy_file["shutil.copy()<br/>to output directory"]
    download_file["download_with_limit()<br/>pdf2zh/gui.py:172<br/>5MB limit if demo"]
    
    prepare_params["Build param dict:<br/>- files, pages, lang_in/out<br/>- service, thread, callback<br/>- cancellation_event<br/>- envs, prompt"]
    
    resolve_api_keys["Replace '***' with real keys<br/>from ConfigManager"]
    
    check_backend{"use_babeldoc?"}
    
    call_babeldoc["babeldoc_translate_file()<br/>pdf2zh/gui.py:357"]
    call_standard["translate()<br/>pdf2zh/high_level.py"]
    
    progress_callback["progress_bar() callback<br/>Updates gr.Progress<br/>pdf2zh/gui.py:304"]
    
    check_cancelled{"cancellation_event.is_set()?"}
    raise_cancelled["Raise CancelledError"]
    
    check_output{"Output files exist?"}
    raise_no_output["Raise gr.Error<br/>'No output'"]
    
    return_results["Return:<br/>- file_mono path<br/>- file_dual path<br/>- gr.update(visible=True)"]
    
    update_preview["Update preview widget<br/>Update download widgets"]
    
    Start --> translate_file_entry
    translate_file_entry --> create_session
    create_session --> check_demo
    
    check_demo -->|Yes| verify_recaptcha
    verify_recaptcha -->|Fail| recaptcha_fail
    verify_recaptcha -->|Pass| check_input_type
    check_demo -->|No| check_input_type
    
    check_input_type -->|File| copy_file
    check_input_type -->|Link| download_file
    
    copy_file --> prepare_params
    download_file --> prepare_params
    
    prepare_params --> resolve_api_keys
    resolve_api_keys --> check_backend
    
    check_backend -->|True| call_babeldoc
    check_backend -->|False| call_standard
    
    call_babeldoc --> progress_callback
    call_standard --> progress_callback
    
    progress_callback --> check_cancelled
    check_cancelled -->|Yes| raise_cancelled
    check_cancelled -->|No| check_output
    
    check_output -->|No| raise_no_output
    check_output -->|Yes| return_results
    
    return_results --> update_preview
```

### Cancellation Mechanism
The GUI implements translation cancellation through a global mapping `cancellation_event_map = {}` [pdf2zh/gui.py:522](). When translation starts, a `session_id` is generated and mapped to an `asyncio.Event` [pdf2zh/gui.py:247-249](). The `stop_translate_file()` function sets this event [pdf2zh/gui.py:218](), which is checked during the translation loop.

**Sources:** [pdf2zh/gui.py:221-354](), [pdf2zh/gui.py:357-460](), [pdf2zh/gui.py:204-219]()

## Service Selection and Dynamic Configuration

The GUI dynamically updates configuration fields based on the selected translation service:

```mermaid
graph LR
    service_dropdown["service Dropdown<br/>Selected: 'OpenAI'"]
    
    on_select_service["on_select_service()<br/>pdf2zh/gui.py:619"]
    
    service_map_lookup["service_map['OpenAI']<br/>-> OpenAITranslator class"]
    
    get_envs["translator.envs<br/>Dict of env var names<br/>and default values"]
    
    check_config{"For each env var:<br/>ConfigManager has value?"}
    
    load_from_config["ConfigManager.get_env_by_translatername()"]
    
    check_hidden{"hidden_gradio_details?<br/>and API_KEY?"}
    
    mask_key["Set value to '***'"]
    display_real["Display actual value"]
    
    update_textboxes["Update envs[0-2]<br/>with visible=True/False<br/>label, value"]
    
    service_dropdown --> on_select_service
    on_select_service --> service_map_lookup
    service_map_lookup --> get_envs
    get_envs --> check_config
    
    check_config -->|Yes| load_from_config
    check_config -->|No| display_real
    load_from_config --> check_hidden
    
    check_hidden -->|Yes| mask_key
    check_hidden -->|No| display_real
    
    mask_key --> update_textboxes
    display_real --> update_textboxes
```

### Service-Environment Mapping
Each translator class defines its required environment variables in the `envs` class attribute. When a service is selected:
1. The corresponding `BaseTranslator` subclass is retrieved from `service_map` [pdf2zh/gui.py:74-99]().
2. Its `envs` dictionary is iterated [pdf2zh/gui.py:624]().
3. For each variable, `ConfigManager` attempts to load a saved value.
4. If `HIDDEN_GRADIO_DETAILS` is true, API keys are masked as `"***"` [pdf2zh/gui.py:638-639]().
5. The three textbox widgets are updated with appropriate labels and values [pdf2zh/gui.py:640-644]().

During translation, `"***"` placeholders are replaced with real API keys from `ConfigManager` [pdf2zh/gui.py:295-300]().

**Sources:** [pdf2zh/gui.py:619-646](), [pdf2zh/gui.py:74-99](), [pdf2zh/gui.py:292-300]()

## File Input Methods

The GUI supports two input methods:

### File Upload Mode
- Uses Gradio's `File` component with `file_types=[".pdf"]` [pdf2zh/gui.py:546-552]().
- Accepts single PDF files.
- In demo mode (`flag_demo=True`), enforces a size limit via `max_file_size` [pdf2zh/gui.py:819]().

### URL Download Mode
- Uses a `Textbox` component for URL input [pdf2zh/gui.py:553-557]().
- Downloads remote PDFs via `download_with_limit()` [pdf2zh/gui.py:172-202]().
- Enforces size limit by streaming and checking chunk accumulation [pdf2zh/gui.py:197-199]().
- Extracts filename from `Content-Disposition` header or URL path [pdf2zh/gui.py:188-194]().

**Sources:** [pdf2zh/gui.py:541-557](), [pdf2zh/gui.py:172-202](), [pdf2zh/gui.py:259-270]()

## Advanced Options Panel

The accordion panel "Open for More Experimental Options!" [pdf2zh/gui.py:595]() contains:

| Option | Widget Type | Purpose |
|--------|-------------|---------|
| `threads` | Textbox | Number of parallel translation threads [pdf2zh/gui.py:597-599]() |
| `skip_subset_fonts` | Checkbox | Skip font subsetting (faster but larger output) [pdf2zh/gui.py:600-602]() |
| `ignore_cache` | Checkbox | Bypass translation cache [pdf2zh/gui.py:603-605]() |
| `vfont` | Textbox | Custom regex pattern for formula fonts [pdf2zh/gui.py:606-610]() |
| `prompt` | Textbox | Custom LLM prompt (visible only for specific services) [pdf2zh/gui.py:611-613]() |
| `use_babeldoc` | Checkbox | Use experimental BabelDOC backend [pdf2zh/gui.py:614-616]() |

**Sources:** [pdf2zh/gui.py:595-617]()

## Authorization and Security

### Authentication System
The GUI supports optional HTTP Basic Authentication via the `auth_file` parameter:
```python
setup_gui(auth_file=["users.txt", "auth.html"])
```
The `parse_user_passwd()` function [pdf2zh/gui.py:774-801]() reads `users.txt` (comma-separated pairs) and an optional `auth.html` for custom page content. These are passed to Gradio's `launch()` method [pdf2zh/gui.py:856-857]().

### Demo Mode Security
When `PDF2ZH_DEMO` is set [pdf2zh/gui.py:127](), the system:
1. Restricts services to "Google" only [pdf2zh/gui.py:129-131]().
2. Limits page ranges [pdf2zh/gui.py:132-135]().
3. Requires Google reCAPTCHA v2 verification [pdf2zh/gui.py:162-170]().
4. Enforces 5MB file size limits [pdf2zh/gui.py:819]().

**Sources:** [pdf2zh/gui.py:774-801](), [pdf2zh/gui.py:127-139](), [pdf2zh/gui.py:162-170]()

## BabelDOC Integration

When `use_babeldoc` is enabled, translation routes through `babeldoc_translate_file()` [pdf2zh/gui.py:357-460]().

### BabelDOC Execution Flow
1. **Model Loading**: Uses `BABELDOC_MODEL`, a `_LazyModel` instance that defers loading until first access [pdf2zh/gui.py:55-72]().
2. **Configuration**: Builds a `YadtConfig` object containing the input file, pages, and translator instance [pdf2zh/gui.py:406-423]().
3. **Async Execution**: Runs the translation as an asynchronous coroutine `yadt_translate_coro` [pdf2zh/gui.py:430-460]().
4. **Progress Handling**: Maps BabelDOC events (e.g., `finish`, `error`) to Gradio UI updates [pdf2zh/gui.py:438-458]().

**Sources:** [pdf2zh/gui.py:357-460](), [pdf2zh/gui.py:55-72]()

## Styling and Theming

### Custom Theme
The GUI uses a custom Gradio theme with a blue color palette defined in `custom_blue` [pdf2zh/gui.py:464-476]().
- Primary color: `#165DFF` (c500)
- Spacing: Medium (`md`)
- Border Radius: Large (`lg`)

### CSS Customizations
Key style overrides in `custom_css` [pdf2zh/gui.py:478-501]():
- Footer visibility is set to `hidden`.
- Dashed borders for file upload zones.
- Rounded progress bars.
- Responsive PDF canvas width.

**Sources:** [pdf2zh/gui.py:464-501](), [pdf2zh/gui.py:528-531]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [pdf2zh/converter_docx.py](pdf2zh/converter_docx.py)
- [pdf2zh/mcp_server.py](pdf2zh/mcp_server.py)
- [script/Dockerfile.Demo](script/Dockerfile.Demo)
- [script/setup.bat](script/setup.bat)

</details>



This document covers running PDFMathTranslate in Docker containers, including pulling pre-built images, container configuration, multi-architecture support, and deployment strategies using `docker-compose` and cloud platforms.

## Overview

PDFMathTranslate provides official Docker images that package the complete application stack with all dependencies pre-installed. The containerized deployment offers:

- **Zero-dependency installation**: All system libraries (OpenCV, LibreOffice) and Python packages are bundled.
- **Multi-architecture support**: Native images for `linux/amd64` and `linux/arm64`.
- **Consistent runtime environment**: Eliminates "works on my machine" issues by standardizing the OS (Debian Bookworm) and Python version (3.12).
- **Integrated conversion**: Includes `libreoffice-core` for handling Word documents via the `converter_docx.py` module [pdf2zh/converter_docx.py:1-50]().

The container runs the Gradio web interface by default on port 7860, accessible via browser at `http://localhost:7860/`.

**Sources**: [Dockerfile:1-29](), [pdf2zh/converter_docx.py:1-50](), [docker-compose.yml:1-49]()

## Docker Image Architecture

```mermaid
graph TB
    subgraph "Base Layer"
        BaseImage["ghcr.io/astral-sh/uv:python3.12-bookworm-slim<br/>Python 3.12 + UV package manager"]
    end
    
    subgraph "System Dependencies Layer"
        SysDeps["System Libraries<br/>libgl1 libglib2.0-0<br/>libxext6 libsm6 libxrender1<br/>libreoffice-core libreoffice-writer"]
    end
    
    subgraph "Python Dependencies Layer"
        PyDeps["Python Packages<br/>pyproject.toml dependencies<br/>babeldoc pymupdf pdfminer-six"]
        BabelWarmup["babeldoc --warmup<br/>Pre-downloads ONNX models"]
    end
    
    subgraph "Application Layer"
        AppCode["Application Code<br/>pdf2zh package<br/>All source files"]
        EntryPoint["CMD: pdf2zh -i<br/>Starts Gradio GUI on :7860"]
    end
    
    BaseImage --> SysDeps
    SysDeps --> PyDeps
    PyDeps --> BabelWarmup
    BabelWarmup --> AppCode
    AppCode --> EntryPoint
```

**Diagram: Docker Image Layer Structure** - The image is built in sequential layers. The base layer uses the official UV Python distribution [Dockerfile:1](), followed by system libraries required for OpenCV graphics and LibreOffice document conversion [Dockerfile:17-19](), then Python dependencies installed via `uv pip` [Dockerfile:22](), and finally the application code.

**Sources**: [Dockerfile:1-29](), [docker-compose.yml:9-31]()

## Quick Start

### Basic Container Launch

Pull and run the container with default settings:

```bash
docker pull byaidu/pdf2zh
docker run -d -p 7860:7860 byaidu/pdf2zh
```

The `-d` flag runs the container in detached mode. Access the web interface at `http://localhost:7860/`.

### Using Docker Compose

For a more robust setup including persistent volumes and environment configuration, use the provided `docker-compose.yml` [docker-compose.yml:1-49]():

```yaml
services:
  pdf2zh:
    build:
      context: .
      dockerfile_inline: |
        FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
        # ... (Build steps)
    ports:
      - "7860:7860"
    environment:
      - PYTHONUNBUFFERED=1
    command: ["pdf2zh", "-i"]
    stdin_open: true
    tty: true
```

**Sources**: [docker-compose.yml:4-49]()

## Container Configuration

### Environment Variables

Configure translation services and behavior using environment variables. These are passed to the container at runtime or defined in `docker-compose.yml`.

| Variable | Purpose | Example |
|----------|---------|---------|
| `PYTHONUNBUFFERED` | Ensures immediate logging output | `1` [Dockerfile:8]() |
| `OPENAI_API_KEY` | API key for OpenAI translator | `sk-...` |
| `HF_ENDPOINT` | Hugging Face mirror for model downloads | `https://hf-mirror.com` |

### Volume Mounting

Mount host directories to persist data or provide input files. This is critical for the `mcp_server.py` when it writes output files to the local filesystem [pdf2zh/mcp_server.py:54-59]().

```bash
docker run -d -p 7860:7860 \
  -v /host/output:/app/output \
  -v /host/cache:/.cache \
  byaidu/pdf2zh
```

**Sources**: [docker-compose.yml:45-46](), [pdf2zh/mcp_server.py:52-59]()

## Word Document Support in Docker

The Docker image includes `libreoffice-core` and `libreoffice-writer` [Dockerfile:18](). This allows the system to handle `.doc` and `.docx` files by first converting them to PDF via headless LibreOffice before translation.

### Data Flow: Word to Translated PDF

```mermaid
graph LR
    Input[".docx File"] --> Check["is_convertible()"]
    Check --> Conv["convert_to_pdf()"]
    subgraph "LibreOffice Process"
        Conv --> Exec["subprocess.run(['soffice', '--headless', ...])"]
    end
    Exec --> PDF["Temporary .pdf"]
    PDF --> Trans["translate_stream()"]
    Trans --> Output["-mono.pdf / -dual.pdf"]
```

**Diagram: Word Conversion Pipeline** - When a non-PDF file is submitted (e.g., via MCP `translate_pdf`), the system calls `is_convertible` [pdf2zh/converter_docx.py:14-15](). If true, it uses `shutil.which` to find `soffice` or `libreoffice` and executes a headless conversion [pdf2zh/converter_docx.py:24-40]().

**Sources**: [pdf2zh/converter_docx.py:18-50](), [pdf2zh/mcp_server.py:31-38]()

## MCP Server Deployment

The Docker image can be used to host a Model Context Protocol (MCP) server using either STDIO or SSE (Server-Sent Events) transports.

### Running as SSE Server

To run the MCP server with an HTTP interface (Starlette) inside Docker:

```bash
docker run -p 3001:3001 byaidu/pdf2zh python3 -m pdf2zh.mcp_server --sse --host 0.0.0.0 --port 3001
```

This executes the `create_starlette_app` function [pdf2zh/mcp_server.py:74-92](), exposing the `/sse` endpoint [pdf2zh/mcp_server.py:89]().

**Sources**: [pdf2zh/mcp_server.py:95-122]()

## Dockerfile Implementation Details

The `Dockerfile` utilizes `uv` for high-performance dependency resolution and `babeldoc` for model management.

### Dependency Management and Warmup
The build process ensures that heavy models are cached inside the image layer to avoid downloads at runtime:
1. **Initial Warmup**: `babeldoc --warmup` is called after installing base requirements [Dockerfile:22]().
2. **Version Pinning**: Specific versions of `babeldoc`, `pymupdf`, and `pdfminer-six` are enforced to ensure layout analysis consistency [Dockerfile:26]().
3. **Final Warmup**: A second warmup ensures the latest models for the pinned versions are present [Dockerfile:26]().

### Font Configuration
While commented out in the main `Dockerfile`, the system supports adding universal fonts to handle various language scripts [Dockerfile:11-15](). The `Dockerfile.Demo` shows an alternative configuration where a default `config.json` is injected to point to specific font paths [script/Dockerfile.Demo:29]().

**Sources**: [Dockerfile:11-26](), [script/Dockerfile.Demo:28-31]()

## Deployment for Demo Environments

For restricted environments like Hugging Face Spaces, `script/Dockerfile.Demo` provides a template that sets wide permissions (`chmod 777`) on configuration and cache directories to accommodate non-root users [script/Dockerfile.Demo:14-25]().

It also pre-configures the `config.json` [script/Dockerfile.Demo:29]():
- `USE_MODELSCOPE`: Disables ModelScope by default.
- `NOTO_FONT_PATH`: Points to the local source serif font.
- `translators`: Initialized as an empty list.

**Sources**: [script/Dockerfile.Demo:1-31]()

---

# Page: HTTP API

# HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/converter_docx.py](pdf2zh/converter_docx.py)
- [pdf2zh/mcp_server.py](pdf2zh/mcp_server.py)

</details>



The HTTP API provides a RESTful interface for submitting and managing PDF translation tasks asynchronously. This interface is implemented using Flask for the web server and Celery for distributed task processing, with Redis serving as the message broker and result backend.

For programmatic usage within Python applications, see [Python API](#3.5). For interactive web interface usage, see [Web GUI (Gradio)](#3.2).

---

## Architecture Overview

The HTTP API implements an asynchronous task queue architecture to handle long-running translation operations without blocking HTTP requests.

### System Components

```mermaid
graph TB
    subgraph "Client Space"
    Client["HTTP Client<br/>(curl / requests)"]
    end

    subgraph "Service Layer (Flask)"
    FlaskApp["flask_app<br/>Port 11008"]
    end

    subgraph "Message Broker"
    RedisBackend["Redis<br/>(Broker & Result Backend)"]
    end

    subgraph "Worker Layer (Celery)"
    CeleryWorker["celery_app worker"]
    HighLevel["pdf2zh.high_level.translate"]
    end

    subgraph "Storage"
    FileStorage["Temporary PDF Files"]
    end
    
    Client -->|"POST /v1/translate"| FlaskApp
    Client -->|"GET /v1/translate/{id}"| FlaskApp
    
    FlaskApp -->|"delay()"| RedisBackend
    RedisBackend -->|"consume"| CeleryWorker
    CeleryWorker -->|"calls"| HighLevel
    HighLevel -->|"writes"| FileStorage
    
    CeleryWorker -->|"update_state()"| RedisBackend
    RedisBackend -->|"AsyncResult.info"| FlaskApp
    FileStorage -->|"send_file()"| FlaskApp
```

**Sources**: [pdf2zh/pdf2zh.py:285-295](), [docs/APIS.md:43-92]()

### Component Responsibilities

| Component | Module/Function | Responsibility |
|-----------|----------------|----------------|
| **Flask Application** | `flask_app` | HTTP endpoint handlers, request validation, response formatting [docs/APIS.md:49-51]() |
| **Celery Worker** | `celery_app` | Task execution, translation processing, progress updates [docs/APIS.md:50-51]() |
| **Redis** | External service | Message queue, task state storage, result caching [docs/APIS.md:4-5]() |
| **Translation Engine** | `translate()` | Core PDF translation logic [pdf2zh/pdf2zh.py:285-295]() |

---

## Installation and Setup

The HTTP API requires additional backend dependencies not included in the base installation.

### Install Backend Dependencies

```bash
pip install pdf2zh[backend]
```
**Sources**: [docs/APIS.md:48-48]()

### Start Services

Two separate processes must be running:

1. **Start Flask Server**:
   ```bash
   pdf2zh --flask
   ```
   Starts the Flask application on port 11008. [docs/APIS.md:49-49]()

2. **Start Celery Worker**:
   ```bash
   pdf2zh --celery worker
   ```
   Starts a Celery worker to process tasks from the Redis queue. [docs/APIS.md:50-50]()

### Redis Requirement
Both Flask and Celery require a running Redis instance. By default, they connect to `redis://localhost:6379`. Redis must be installed and running before starting the backend services. [docs/APIS.md:4-5]()

---

## API Endpoints

All endpoints are prefixed with `/v1/translate`. The Flask server listens on port 11008 by default. [docs/APIS.md:58-58]()

### Task Submission

**Endpoint**: `POST /v1/translate`

**Content-Type**: `multipart/form-data`

**Request Parameters**:
- `file`: PDF file (binary upload)
- `data`: JSON string containing translation parameters

**JSON Parameters**:
```json
{
  "lang_in": "en",          
  "lang_out": "zh",         
  "service": "google",      
  "thread": 4,              
  "pages": null,            
  "vfont": "",              
  "vchar": "",              
  "prompt": null,           
  "compatible": false,      
  "ignore_cache": false     
}
```

**Response**:
```json
{"id": "d9894125-2f4e-45ea-9d93-1a9068d2045a"}
```

**Sources**: [docs/APIS.md:55-60]()

### Progress Checking

**Endpoint**: `GET /v1/translate/{task_id}`

**Response (In Progress)**:
```json
{
  "state": "PROGRESS",
  "info": {"n": 13, "total": 506}
}
```

**Response (Completed)**:
```json
{"state": "SUCCESS"}
```

**Sources**: [docs/APIS.md:62-74]()

### File Retrieval

- **Monolingual PDF**: `GET /v1/translate/{task_id}/mono` [docs/APIS.md:76-80]()
- **Bilingual PDF**: `GET /v1/translate/{task_id}/dual` [docs/APIS.md:82-86]()

### Task Deletion

**Endpoint**: `DELETE /v1/translate/{task_id}`
Interrupts the task if running and removes it from storage. [docs/APIS.md:88-91]()

---

## Task Lifecycle and Flow

### Request Flow Details

```mermaid
sequenceDiagram
    participant C as HTTP Client
    participant F as Flask (flask_app)
    participant R as Redis (Broker)
    participant W as Celery (celery_app)
    participant H as pdf2zh.high_level.translate
    
    C->>F: POST /v1/translate (file + params)
    F->>R: Enqueue task (delay)
    F-->>C: Return {id: task_uuid}
    
    Note over R,W: Async processing
    
    W->>R: Dequeue task
    W->>H: Execute translate()
    loop Progress Updates
        H->>W: update_state(PROGRESS)
        W->>R: Store {n, total}
    end
    H-->>W: Return (mono_path, dual_path)
    W->>R: Update state: SUCCESS
    
    C->>F: GET /v1/translate/{id}
    F->>R: Query AsyncResult
    R-->>F: State + Progress Info
    F-->>C: Return JSON status
```

**Sources**: [docs/APIS.md:43-92]()

---

## Translation Parameters

The HTTP API accepts the same parameters as the CLI and Python API.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lang_in` | string | `"en"` | Source language code [docs/APIS.md:21-21]() |
| `lang_out` | string | `"zh"` | Target language code [docs/APIS.md:22-22]() |
| `service` | string | `"google"` | Translation service (e.g., `google`, `bing`, `deepl`) [docs/ADVANCED.md:54-70]() |
| `thread` | integer | `4` | Number of parallel translation threads [docs/APIS.md:24-24]() |
| `pages` | string | `null` | Page range (e.g., "1-3,5") [docs/ADVANCED.md:31-31]() |

---

## MCP Server Integration

In addition to the Flask-based HTTP API, the codebase provides a Model Context Protocol (MCP) server that exposes translation capabilities via SSE (Server-Sent Events) or STDIO.

### MCP SSE Endpoint
The MCP server can be launched to listen for SSE connections, providing a structured way for LLM clients to call translation tools.

**Launch Command**:
```bash
python -m pdf2zh.mcp_server --sse --host 127.0.0.1 --port 3001
```

**Implementation Details**:
- **SSE Transport**: Uses `SseServerTransport` mounted at `/sse` [pdf2zh/mcp_server.py:75-92]().
- **Tool Registration**: Exposes `translate_pdf` as a tool for MCP clients [pdf2zh/mcp_server.py:21-71]().
- **Doc Conversion**: Automatically converts `.doc`/`.docx` to PDF using LibreOffice if needed before translation [pdf2zh/mcp_server.py:32-36](), [pdf2zh/converter_docx.py:18-50]().

**Sources**: [pdf2zh/mcp_server.py:74-92](), [pdf2zh/mcp_server.py:100-122](), [pdf2zh/converter_docx.py:18-50]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/__init__.py](pdf2zh/__init__.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)

</details>



This document describes the programmatic Python interface for PDFMathTranslate, specifically the `translate()` and `translate_stream()` functions exposed by the `pdf2zh` module. These functions enable integration of PDF translation capabilities into Python applications, scripts, and workflows.

For command-line usage, see [Command-Line Interface](#3.1). For HTTP-based integration, see [HTTP API](#3.4). For web interface usage, see [Web GUI (Gradio)](#3.2).

## Overview

The Python API provides two primary functions for PDF translation, exported from the `pdf2zh` module:

- **`translate()`** - Operates on file paths, handles disk I/O, and saves translated PDFs to specified output directories [pdf2zh/high_level.py:302-397]().
- **`translate_stream()`** - Operates on byte streams, suitable for in-memory processing, web applications, and microservices [pdf2zh/high_level.py:169-251]().

Both functions share similar parameters and internally use the same translation pipeline, differing only in their I/O handling mechanisms.

**Sources**: [pdf2zh/__init__.py:1-16](), [pdf2zh/high_level.py:1-15]()

## Module Import

```python
from pdf2zh import translate, translate_stream
```

The module exposes only these two functions as its public API via dynamic attribute access in `__init__.py`.

**Sources**: [pdf2zh/__init__.py:7-15]()

## Function Comparison

```mermaid
graph LR
    subgraph "translate() - File-Based"
        FileInput["File Paths<br/>List[str]"]
        FileCheck["check_files()"]
        FileDownload["Download Remote URLs"]
        FileRead["Read from Disk"]
        FileProcess["Internal Processing"]
        FileWrite["Write to Disk"]
        FileOutput["Output Paths<br/>List[Tuple[str,str]]"]
    end
    
    subgraph "translate_stream() - Stream-Based"
        StreamInput["Byte Stream<br/>bytes"]
        StreamProcess["Internal Processing"]
        StreamOutput["Byte Streams<br/>Tuple[bytes,bytes]"]
    end
    
    FileInput --> FileCheck
    FileCheck --> FileDownload
    FileDownload --> FileRead
    FileRead --> FileProcess
    FileProcess --> FileWrite
    FileWrite --> FileOutput
    
    StreamInput --> StreamProcess
    StreamProcess --> StreamOutput
    
    FileProcess -.->|"translate_patch()"| SharedPipeline["Shared Translation Pipeline"]
    StreamProcess -.->|"translate_patch()"| SharedPipeline
    
    SharedPipeline -.->|"TranslateConverter"| SharedPipeline
    SharedPipeline -.->|"PDFPageInterpreterEx"| SharedPipeline
    
    style FileInput fill:#e1f5ff
    style StreamInput fill:#e1f5ff
    style FileOutput fill:#ffe1e1
    style StreamOutput fill:#ffe1e1
```

**Sources**: [pdf2zh/high_level.py:61-70](), [pdf2zh/high_level.py:169-251](), [pdf2zh/high_level.py:302-397]()

## translate() Function

### Purpose

The `translate()` function is the high-level file-based interface for PDF translation. It handles:
- File path validation and existence checking via `check_files()` [pdf2zh/high_level.py:61-70]().
- Remote URL downloading (HTTP/HTTPS) [pdf2zh/high_level.py:341-348]().
- Optional PDF/A conversion for compatibility using `convert_to_pdf()` [pdf2zh/high_level.py:355-364]().
- Automatic output file naming and directory management.
- Batch processing of multiple files.

### Function Signature

```python
def translate(
    files: list[str],
    output: str = "",
    pages: Optional[list[int]] = None,
    lang_in: str = "",
    lang_out: str = "",
    service: str = "",
    thread: int = 0,
    vfont: str = "",
    vchar: str = "",
    callback: object = None,
    compatible: bool = False,
    cancellation_event: asyncio.Event = None,
    model: OnnxModel = None,
    envs: Dict = None,
    prompt: Template = None,
    skip_subset_fonts: bool = False,
    ignore_cache: bool = False,
    **kwarg: Any,
) -> List[Tuple[str, str]]
```

**Sources**: [pdf2zh/high_level.py:302-321]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `files` | `list[str]` | Required | List of PDF file paths or URLs (http/https) to translate |
| `output` | `str` | `""` | Output directory path; defaults to current directory |
| `pages` | `Optional[list[int]]` | `None` | Specific page indices to translate; `None` translates all pages |
| `lang_in` | `str` | `""` | Source language code; empty for auto-detection |
| `lang_out` | `str` | `""` | Target language code |
| `service` | `str` | `""` | Translation service identifier |
| `thread` | `int` | `0` | Number of translation threads; `0` for auto-selection |
| `vfont` | `str` | `""` | Regex pattern for fonts to preserve |
| `vchar` | `str` | `""` | Regex pattern for characters to preserve |
| `callback` | `object` | `None` | Progress callback function receiving `tqdm` progress object |
| `compatible` | `bool` | `False` | Convert input to PDF/A format for improved compatibility |
| `cancellation_event` | `asyncio.Event` | `None` | Asyncio event for task cancellation |
| `model` | `OnnxModel` | `None` | Pre-initialized DocLayout-YOLO ONNX model instance |
| `envs` | `Dict` | `None` | Environment variable overrides for translation service |
| `prompt` | `Template` | `None` | Custom prompt template for LLM-based services |
| `skip_subset_fonts` | `bool` | `False` | Disable font subsetting |
| `ignore_cache` | `bool` | `False` | Bypass translation cache and force re-translation |

**Sources**: [pdf2zh/high_level.py:302-321]()

### Return Value

Returns `List[Tuple[str, str]]` where each tuple contains:
- `[0]`: Absolute path to monolingual PDF (`{filename}-mono.pdf`)
- `[1]`: Absolute path to bilingual PDF (`{filename}-dual.pdf`)

**Sources**: [pdf2zh/high_level.py:395-397]()

## translate_stream() Function

### Purpose

The `translate_stream()` function provides stream-based PDF translation for in-memory processing. It performs font injection for the target language (e.g., Noto fonts for non-Latin scripts) and manages document reconstruction via `pymupdf` [pdf2zh/high_level.py:189-206]().

### Function Signature

```python
def translate_stream(
    stream: bytes,
    pages: Optional[list[int]] = None,
    lang_in: str = "",
    lang_out: str = "",
    service: str = "",
    thread: int = 0,
    vfont: str = "",
    vchar: str = "",
    callback: object = None,
    cancellation_event: asyncio.Event = None,
    model: OnnxModel = None,
    envs: Dict = None,
    prompt: Template = None,
    skip_subset_fonts: bool = False,
    ignore_cache: bool = False,
    **kwarg: Any,
) -> Tuple[bytes, bytes]
```

**Sources**: [pdf2zh/high_level.py:169-186]()

### Return Value

Returns `Tuple[bytes, bytes]`:
- `[0]`: Monolingual PDF as byte stream
- `[1]`: Bilingual PDF as byte stream

The output is generated by saving the internal `pymupdf.Document` with specific options: `clean=True`, `deflate=True`, `garbage=3`, and `ezref_pages=True` [pdf2zh/high_level.py:247-250]().

**Sources**: [pdf2zh/high_level.py:247-250]()

## Internal Processing Flow

The core logic resides in `translate_patch()`, which bridges the layout analysis and the translation engine.

```mermaid
graph TB
    subgraph "Input Handling"
        TStream["translate_stream()"]
        LoadDoc["Document(stream=stream)"]
        FontInj["download_remote_fonts()"]
    end
    
    subgraph "Layout & Translation Pipeline"
        TPatch["translate_patch()"]
        Layout["OnnxModel.predict()"]
        BoxGen["Layout Box Generation<br/>(vcls classification)"]
        Interp["PDFPageInterpreterEx.process_page()"]
        Conv["TranslateConverter"]
    end
    
    subgraph "Document Reconstruction"
        Update["doc_zh.update_stream()"]
        Merge["doc_en.insert_file(doc_zh)"]
        Subset["doc.subset_fonts()"]
    end
    
    TStream --> LoadDoc
    LoadDoc --> FontInj
    FontInj --> TPatch
    
    TPatch --> Layout
    Layout --> BoxGen
    BoxGen --> Interp
    Interp --> Conv
    
    Conv --> Update
    Update --> Merge
    Merge --> Subset
```

**Sources**: [pdf2zh/high_level.py:72-168](), [pdf2zh/high_level.py:169-251]()

### Layout Analysis Implementation
In `translate_patch()`, the system uses `OnnxModel` to predict layout boxes. It specifically classifies areas into `vcls` (abandon, figure, table, isolate_formula, formula_caption) to determine which regions should be excluded from text translation [pdf2zh/high_level.py:134-158]().

### Font Management
The API automatically handles font requirements for the target language. It checks if the language requires Noto fonts (e.g., Amharic, Arabic, Hindi, Russian) via `noto_list` and downloads them if necessary using `download_remote_fonts()` [pdf2zh/high_level.py:38-58](), [pdf2zh/high_level.py:191-193]().

## Usage Examples

### Basic Stream Translation
```python
from pdf2zh import translate_stream

with open("input.pdf", "rb") as f:
    input_bytes = f.read()

mono, dual = translate_stream(
    stream=input_bytes,
    lang_in="en",
    lang_out="zh",
    service="google"
)
```

### Batch File Translation with Custom Regex
```python
from pdf2zh import translate

translate(
    files=["paper1.pdf", "paper2.pdf"],
    lang_out="zh",
    vfont=r"(CM[^RT].*|MS.*)", # Preserve Math fonts
    thread=4,
    ignore_cache=True
)
```

**Sources**: [pdf2zh/high_level.py:72-108](), [pdf2zh/high_level.py:302-321]()

## Related Pages

- [Command-Line Interface](#3.1) - CLI usage patterns
- [HTTP API](#3.4) - REST API integration
- [Translation Services](#4) - Service configuration
- [Translation Cache](#6.3) - Cache internals
- [Performance Tuning](#6.5) - Optimization strategies

**Sources**: [pdf2zh/__init__.py:1-16](), [pdf2zh/high_level.py:1-426]()

---

# Page: MCP Server

# MCP Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)
- [pdf2zh/converter_docx.py](pdf2zh/converter_docx.py)
- [pdf2zh/mcp_server.py](pdf2zh/mcp_server.py)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



The MCP (Model Context Protocol) Server enables AI assistants like Claude to programmatically invoke PDFMathTranslate's translation capabilities as a tool. This server exposes the translation engine through the standardized Model Context Protocol, allowing LLM-powered applications to translate PDF documents directly from conversational interfaces.

For information about programmatic usage of the translation engine within Python scripts, see [Python API](#3.5). For REST-based integration, see [HTTP API](#3.4). For batch processing via command line, see [Command-Line Interface](#3.1).

---

## Overview and Purpose

The MCP Server transforms PDFMathTranslate into an LLM-accessible tool by implementing the [Model Context Protocol](https://modelcontextprotocol.io/) specification. When configured with an AI assistant such as Claude Desktop, users can request PDF translations using natural language commands, and the assistant will automatically invoke the appropriate translation workflow.

The server operates in one of two transport modes:
- **STDIO mode**: Standard input/output communication, suitable for local integrations like Claude Desktop.
- **SSE mode**: Server-Sent Events over HTTP, suitable for web-based or networked integrations.

The server also includes built-in support for converting Word documents (`.doc`, `.docx`) to PDF before translation if LibreOffice is available on the system.

**Sources**: [pdf2zh/mcp_server.py:1-123](), [pdf2zh/pdf2zh.py:204-209](), [pdf2zh/converter_docx.py:1-51]()

---

## Architecture

```mermaid
graph TB
    subgraph "AI Assistant Layer"
        Claude["Claude Desktop<br/>or Other MCP Client"]
    end
    
    subgraph "MCP Server Layer"
        MCPApp["FastMCP Application<br/>mcp = create_mcp_app()"]
        MCPCore["MCP Server Core<br/>mcp._mcp_server"]
        TransportLayer{"Transport Mode"}
    end
    
    subgraph "Transport Implementations"
        STDIO["STDIO Transport<br/>Standard In/Out"]
        SSE["SSE Transport<br/>SseServerTransport<br/>/messages/ endpoint"]
        Starlette["Starlette App<br/>create_starlette_app()"]
    end
    
    subgraph "Translation Engine"
        TranslateStream["translate_stream()<br/>Core Translation API"]
        ModelInstance["ModelInstance.value<br/>ONNX Model"]
        DocxConv["convert_to_pdf()<br/>LibreOffice Bridge"]
    end
    
    subgraph "File System"
        InputFile["Input PDF/DOCX<br/>Absolute Path"]
        OutputMono["Output Mono PDF<br/>{filename}-mono.pdf"]
        OutputDual["Output Dual PDF<br/>{filename}-dual.pdf"]
    end
    
    Claude -->|"MCP Protocol"| MCPApp
    MCPApp --> MCPCore
    MCPCore --> TransportLayer
    
    TransportLayer -->|"--mcp flag"| STDIO
    TransportLayer -->|"--mcp --sse flags"| SSE
    
    SSE --> Starlette
    Starlette -->|"Routes"| SSE
    
    MCPApp -->|"@mcp.tool() decorator"| DocxConv
    DocxConv --> TranslateStream
    TranslateStream --> ModelInstance
    
    MCPApp -->|"read"| InputFile
    TranslateStream -->|"write"| OutputMono
    TranslateStream -->|"write"| OutputDual
    
    STDIO -.->|"stdin/stdout"| Claude
    Starlette -.->|"HTTP SSE"| Claude
```

**Diagram**: MCP Server Architecture showing transport layer selection and integration with the translation engine.

The architecture consists of three main layers:

1. **MCP Server Layer**: The `FastMCP` application wraps the core `Server` object and handles tool registration [pdf2zh/mcp_server.py:17-18]().
2. **Transport Layer**: Provides two distinct transport implementations (STDIO and SSE) based on launch flags [pdf2zh/mcp_server.py:74-92]().
3. **Translation Engine**: Reuses the `translate_stream()` function and integrates `convert_to_pdf()` for document compatibility [pdf2zh/mcp_server.py:32-50]().

**Sources**: [pdf2zh/mcp_server.py:17-92](), [pdf2zh/pdf2zh.py:326-342](), [pdf2zh/converter_docx.py:18-50]()

---

## Tool Interface

The MCP Server exposes a single tool called `translate_pdf` that accepts parameters and returns translated PDF file paths.

```mermaid
graph LR
    subgraph "Tool Definition"
        ToolName["translate_pdf<br/>@mcp.tool() decorated"]
    end
    
    subgraph "Input Parameters"
        FileParam["file: str<br/>Absolute path to PDF/DOCX"]
        LangInParam["lang_in: str<br/>Source language code"]
        LangOutParam["lang_out: str<br/>Target language code"]
        CtxParam["ctx: Context<br/>MCP Context for logging"]
    end
    
    subgraph "Execution Flow"
        CheckConv["is_convertible()<br/>Check for .doc/.docx"]
        Convert["convert_to_pdf()<br/>LibreOffice conversion"]
        ReadFile["Read bytes<br/>open(file, 'rb')"]
        Translate["translate_stream()<br/>service='google'<br/>thread=4"]
        WriteOutputs["Write PDFs<br/>-mono.pdf, -dual.pdf"]
    end
    
    subgraph "Output"
        ReturnStr["Return status string<br/>with file paths"]
    end
    
    ToolName --> FileParam
    ToolName --> LangInParam
    ToolName --> LangOutParam
    
    FileParam --> CheckConv
    CheckConv -->|True| Convert
    Convert --> ReadFile
    CheckConv -->|False| ReadFile
    ReadFile --> Translate
    Translate --> WriteOutputs
    WriteOutputs --> ReturnStr
```

**Diagram**: Tool interface showing parameter flow and internal document conversion logic.

### Parameter Specifications

| Parameter | Type | Description | Example Values |
|-----------|------|-------------|----------------|
| `file` | `str` | Absolute path to input PDF or Word file [pdf2zh/mcp_server.py:25-26]() | `/path/to/paper.pdf` |
| `lang_in` | `str` | Source language code (e.g., `auto`, `en`) [pdf2zh/mcp_server.py:27-28]() | `en`, `auto` |
| `lang_out` | `str` | Target language code [pdf2zh/mcp_server.py:27]() | `zh`, `ja` |
| `ctx` | `Context` | MCP context object for logging [pdf2zh/mcp_server.py:22]() | N/A |

### Return Value

The tool returns a formatted string containing the absolute paths to the generated files:
```
------------
    translate complete
    mono pdf file: /absolute/path/to/file-mono.pdf
    dual pdf file: /absolute/path/to/file-dual.pdf
```
**Sources**: [pdf2zh/mcp_server.py:65-69]()

---

## Transport Modes

### STDIO Transport (Default)

STDIO transport uses standard input/output streams. This is the default mode and is designed for local process integration, particularly with Claude Desktop.

**Launch Command**:
```bash
pdf2zh --mcp
```

**Implementation**:
When `parsed_args.mcp` is set, the server defaults to `mcp.run()` which uses STDIO [pdf2zh/pdf2zh.py:341]().

### SSE Transport (Server-Sent Events)

SSE transport exposes the MCP server as an HTTP service using Server-Sent Events for real-time communication.

**Launch Command**:
```bash
pdf2zh --mcp --sse
```

**Implementation Architecture**:
The server uses `SseServerTransport` mounted on a Starlette application [pdf2zh/mcp_server.py:75-92]().
- **Endpoint**: `/sse` establishes the stream.
- **Endpoint**: `/messages/` handles POST requests for client-to-server messages.

**Sources**: [pdf2zh/mcp_server.py:74-92](), [pdf2zh/pdf2zh.py:332-340]()

---

## Integration with Claude Desktop

Claude Desktop supports MCP servers through its configuration file.

### Configuration Setup

The configuration file is located at:
- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%/Claude/claude_desktop_config.json`

**Example Configuration**:
```json
{
    "mcpServers": {
        "pdf2zh": {
            "command": "pdf2zh",
            "args": ["--mcp"]
        }
    }
}
```

### Word Document Support

If the MCP server receives a `.doc` or `.docx` file, it automatically invokes `convert_to_pdf` [pdf2zh/mcp_server.py:32-35](). This requires LibreOffice (`soffice` or `libreoffice`) to be installed and available in the system PATH [pdf2zh/converter_docx.py:24-30]().

---

## Implementation Details

### Tool Registration

The `translate_pdf` tool is registered using the `@mcp.tool()` decorator [pdf2zh/mcp_server.py:20](). It handles:
1. **Conversion**: Calls `is_convertible` and `convert_to_pdf` for Word files [pdf2zh/mcp_server.py:32-33]().
2. **Translation**: Calls `translate_stream` with fixed defaults: `service="google"`, `thread=4` [pdf2zh/mcp_server.py:43-50]().
3. **Logging**: Sends progress updates back to the client via `ctx.log` [pdf2zh/mcp_server.py:41, 51]().
4. **Cleanup**: Unlinks temporary PDF files generated from Word documents [pdf2zh/mcp_server.py:60-64]().

### CLI Dispatcher

The main entry point in `pdf2zh.py` checks for MCP flags:
- `parsed_args.mcp`: Triggers MCP server initialization [pdf2zh/pdf2zh.py:326]().
- `parsed_args.sse`: Switches from STDIO to SSE mode using `uvicorn` [pdf2zh/pdf2zh.py:332-340]().

**Sources**: [pdf2zh/pdf2zh.py:326-342](), [pdf2zh/mcp_server.py:17-71]()

---

## Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--mcp` | flag | Launch pdf2zh MCP server in STDIO mode [pdf2zh/pdf2zh.py:204]() |
| `--sse` | flag | Launch pdf2zh MCP server in SSE mode [pdf2zh/pdf2zh.py:208]() |

When running the `mcp_server.py` script directly, additional options are available:
- `--host`: Host to bind (default: `127.0.0.1`) [pdf2zh/mcp_server.py:109]()
- `--port`: Port to bind (default: `3001`) [pdf2zh/mcp_server.py:112]()

**Sources**: [pdf2zh/pdf2zh.py:204-209](), [pdf2zh/mcp_server.py:96-123]()

---

# Page: Zotero Plugin

# Zotero Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



The Zotero Plugin provides integration between PDFMathTranslate and the Zotero reference management system, enabling academic researchers to translate scientific PDFs directly within their research workflow. This page documents the plugin's architecture, integration points with the core PDFMathTranslate system, and how it leverages the translation engine.

> **Note**: The Zotero plugin is maintained as a separate project at [guaguastandup/zotero-pdf2zh](https://github.com/guaguastandup/zotero-pdf2zh). This documentation focuses on the integration architecture and how it connects to the PDFMathTranslate core system.

For information about other user interfaces, see [User Interfaces](#3). For Python API usage that the plugin leverages, see [Python API](#3.5).

**Sources**: [README.md:175-180]()

---

## Purpose and Scope

The Zotero Plugin extends PDFMathTranslate's capabilities into the academic reference management ecosystem. It allows researchers to:

- Translate PDF documents stored in their Zotero library.
- Maintain translated versions alongside original documents.
- Integrate translation into existing research workflows.
- Access PDFMathTranslate features without leaving the Zotero interface.

The plugin acts as a bridge between Zotero's document management capabilities and PDFMathTranslate's translation pipeline, invoking the core translation engine through the high-level API.

**Sources**: [README.md:175-180]()

---

## Integration Architecture

The Zotero plugin integrates with PDFMathTranslate by calling the high-level translation API, acting as an alternative user interface layer alongside CLI, GUI, and HTTP API.

### System Integration Diagram

```mermaid
graph TB
    subgraph "Zotero_Application"
        ZoteroUI["Zotero Desktop Interface"]
        ZoteroLibrary["Zotero Library / PDF Storage"]
        PluginUI["PDF2zh Plugin UI / Translation Controls"]
    end
    
    subgraph "Plugin_Bridge_Layer"
        PluginCore["Plugin Core Logic"]
        ConfigMgr_Plugin["Configuration Manager"]
        FileHandler["File Handler"]
    end
    
    subgraph "PDFMathTranslate_Core"
        HighLevelAPI["pdf2zh.high_level.translate()"]
        TranslationEngine["PDFConverterEx / TranslateConverter"]
        TranslationServices["BaseTranslator Subclasses"]
    end
    
    subgraph "Output_Management"
        ZoteroStorage["Attachment Storage"]
        Metadata["Attachment Metadata"]
    end
    
    ZoteroUI --> PluginUI
    PluginUI --> PluginCore
    ZoteroLibrary --> FileHandler
    
    PluginCore --> ConfigMgr_Plugin
    PluginCore --> FileHandler
    FileHandler --> HighLevelAPI
    ConfigMgr_Plugin --> HighLevelAPI
    
    HighLevelAPI --> TranslationEngine
    TranslationEngine --> TranslationServices
    
    HighLevelAPI --> FileHandler
    FileHandler --> ZoteroStorage
    FileHandler --> Metadata
    ZoteroStorage --> ZoteroLibrary
```

**Analysis**: This diagram illustrates the plugin's integration architecture. The plugin operates in three layers:

1.  **Zotero Application Layer**: Provides the user interface and document storage through Zotero's native components.
2.  **Plugin Bridge Layer**: Contains the plugin's core logic, managing configuration (translation service selection, API credentials) and file handling (extracting PDFs from Zotero, passing to translation engine, storing results).
3.  **PDFMathTranslate Core**: The plugin invokes the `translate()` function from `pdf2zh/high_level.py`, which orchestrates the full translation pipeline through `PDFConverterEx` and translator services.

The plugin does not reimplement translation logic; it delegates to the existing high-level API, ensuring consistency with other interfaces (CLI, GUI, Docker).

**Sources**: [pdf2zh/high_level.py:109-196]()

---

## Translation Workflow

The following diagram shows the end-to-end workflow when a user translates a PDF through the Zotero plugin.

### User Workflow Diagram

```mermaid
flowchart TD
    subgraph "User_Actions_in_Zotero"
        SelectPDF["User selects PDF in Zotero library"]
        OpenPlugin["Opens PDF2zh plugin context menu"]
        Configure["Configures Target Language & Service"]
        StartTranslation["Initiates translation"]
    end
    
    subgraph "Plugin_Processing"
        ExtractPath["Plugin extracts PDF file path"]
        ValidateConfig["Validates API keys and Service"]
        InvokeAPI["Calls pdf2zh.high_level.translate()"]
    end
    
    subgraph "Core_Translation_Pipeline"
        ParsePDF["Parse PDF / PDFConverterEx"]
        DetectLayout["Detect layout / DocLayout-YOLO"]
        TranslateContent["Translate text / BaseTranslator"]
        ReconstructPDF["Reconstruct PDF / PDFConverterEx"]
    end
    
    subgraph "Result_Handling"
        ReceiveOutput["Plugin receives translated PDF paths"]
        AttachFiles["Attaches outputs to Zotero"]
        UpdateMetadata["Updates attachment metadata"]
        NotifyUser["Notifies user complete"]
    end
    
    SelectPDF --> OpenPlugin
    OpenPlugin --> Configure
    Configure --> StartTranslation
    
    StartTranslation --> ExtractPath
    ExtractPath --> ValidateConfig
    ValidateConfig --> InvokeAPI
    
    InvokeAPI --> ParsePDF
    ParsePDF --> DetectLayout
    DetectLayout --> TranslateContent
    TranslateContent --> ReconstructPDF
    
    ReconstructPDF --> ReceiveOutput
    ReceiveOutput --> AttachFiles
    AttachFiles --> UpdateMetadata
    UpdateMetadata --> NotifyUser
```

**Analysis**: The workflow demonstrates the plugin's role as an orchestrator:

-   **User Actions**: Researchers select PDFs from their library and configure translation parameters through the plugin's interface within Zotero.
-   **Plugin Processing**: The plugin extracts the PDF file path from Zotero's storage and invokes the `translate()` function from `pdf2zh/high_level.py`.
-   **Core Translation Pipeline**: This phase is handled entirely by PDFMathTranslate's core engine, processing the PDF through parsing, layout detection, translation, and reconstruction.
-   **Result Handling**: The plugin receives the output file paths (monolingual and bilingual PDFs) and attaches them to the original Zotero item as child attachments.

**Sources**: [pdf2zh/high_level.py:109-196](), [README.md:175-180]()

---

## Installation and Setup

The Zotero plugin is distributed and installed separately from the core PDFMathTranslate package.

### Installation Methods

| Method | Description |
| :--- | :--- |
| **Zotero Add-ons** | Install through Zotero's add-on manager using the `.xpi` file. |
| **Manual Installation** | Download the `.xpi` from the [Zotero-pdf2zh release page](https://github.com/guaguastandup/zotero-pdf2zh/releases). |

### Prerequisites

1.  **Zotero Desktop Application**: Version 6.0 or higher.
2.  **PDFMathTranslate Core**: The plugin may require a local installation of `pdf2zh` via `pip` or `uv`.
3.  **Translation Service Configuration**: API keys for selected translation services (DeepL, OpenAI, etc.).

**Sources**: [README.md:175-180]()

---

## API Integration Points

The Zotero plugin interfaces with PDFMathTranslate through the high-level Python API, specifically the `translate()` function.

### Core API Function Call

```mermaid
sequenceDiagram
    participant Plugin as "Zotero Plugin"
    participant HighLevel as "pdf2zh.high_level"
    participant Converter as "TranslateConverter"
    participant Translator as "BaseTranslator"
    
    Plugin->>HighLevel: translate(file_path, lang_out, service, ...)
    
    HighLevel->>Converter: Create TranslateConverter instance
    
    Converter->>Converter: Load PDF document
    Converter->>Converter: Detect layout (DocLayout-YOLO)
    
    Converter->>Translator: translate_batch(text_blocks)
    Translator-->>Converter: Translated text
    
    Converter->>Converter: Reconstruct PDF
    
    HighLevel-->>Plugin: Return (mono_path, dual_path)
    
    Plugin->>Plugin: Attach files to Zotero
```

**Analysis**: The plugin acts as a client that:

1.  Collects user input and PDF file path from Zotero.
2.  Invokes `translate()` from `pdf2zh/high_level.py` with appropriate parameters.
3.  Receives output file paths for translated documents.
4.  Integrates results back into Zotero's library structure.

The `translate()` function signature the plugin uses:

```python
def translate(
    input_: Union[str, Path],
    lang_out: str = "zh",
    lang_in: str = None,
    service: str = "google",
    output: str = None,
    pages: str = None,
    thread: int = 4,
    # ... additional parameters
) -> Tuple[str, str]:
```

**Sources**: [pdf2zh/high_level.py:109-196]()

---

## Output Management

The plugin manages translated PDFs by attaching them to the original document in Zotero's library hierarchy.

### Attachment Structure

| File Type | Filename Pattern | Description |
| :--- | :--- | :--- |
| **Original PDF** | `example.pdf` | User's original document (parent item). |
| **Monolingual Translation** | `example-mono.pdf` | Fully translated PDF. |
| **Bilingual Translation** | `example-dual.pdf` | Side-by-side original and translation. |

**Sources**: [pdf2zh/high_level.py:271-293]()

---

## Performance Considerations

The plugin's performance is directly tied to the core PDFMathTranslate system's performance characteristics.

-   **Translation Service**: API latency varies by provider (e.g., DeepL vs. Google).
-   **Thread Count**: The plugin typically defaults to 4 threads for concurrent translation of text blocks.
-   **Cache Utilization**: The plugin leverages the shared SQLite cache at `~/.cache/pdf2zh/cache.v1.db`. If a paragraph has been translated before (via CLI or GUI), the plugin will retrieve it instantly.

**Sources**: [pdf2zh/high_level.py:109-312]()

---

# Page: Translation Services

# Translation Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This document describes the translation services layer in PDFMathTranslate, which provides a plugin architecture for integrating 20+ translation backends ranging from free web services to commercial APIs to local LLM deployments. For information about how to configure specific services, see [Service Configuration](#4.1). For details on custom prompt templates, see [Custom Prompts](#4.5).

The translation services layer abstracts all translation backends behind a common `BaseTranslator` interface, enabling runtime selection and transparent caching. This design allows users to choose services based on quality requirements, cost constraints, privacy needs, and network availability.

## Abstract Translator Interface

All translation services in PDFMathTranslate implement the `BaseTranslator` abstract base class, which defines the core translation contract. The class provides cache management, configuration handling, and language mapping capabilities that all concrete translators inherit.

### BaseTranslator Class Structure

```mermaid
classDiagram
    class BaseTranslator {
        +String name
        +Dict envs
        +Dict lang_map
        +Boolean CustomPrompt
        +String lang_in
        +String lang_out
        +String model
        +Boolean ignore_cache
        +TranslationCache cache
        +__init__(lang_in, lang_out, model, ignore_cache)
        +set_envs(envs)
        +translate(text, ignore_cache) String
        +do_translate(text) String*
        +prompt(text, prompt_template) List
        +add_cache_impact_parameters(k, v)
        +get_formular_placeholder(id) String
        +get_rich_text_left_placeholder(id) String
        +get_rich_text_right_placeholder(id) String
    }
    
    class TranslationCache {
        +String service_name
        +Dict params
        +get(text) String
        +set(text, translation)
        +add_params(k, v)
    }
    
    class ConfigManager {
        +get_translator_by_name(name) Dict
        +set_translator_by_name(name, envs)
    }
    
    BaseTranslator --> TranslationCache : "uses"
    BaseTranslator --> ConfigManager : "uses"
```

**Sources:** [pdf2zh/translator.py:39-165](), [pdf2zh/cache.py:1-125](), [pdf2zh/config.py:1-60]()

The `BaseTranslator` class defines several key methods:

- `translate(text, ignore_cache)`: Entry point for all translations. Checks cache before calling `do_translate()`. [pdf2zh/translator.py:89-102]()
- `do_translate(text)`: Abstract method that concrete translators must implement with their actual translation logic. [pdf2zh/translator.py:104-110]()
- `set_envs(envs)`: Merges environment variables from multiple sources (class defaults, `ConfigManager`, OS environment, explicit arguments). [pdf2zh/translator.py:62-79]()
- `prompt(text, prompt_template)`: Generates message arrays for LLM-based translators, with customizable templates. [pdf2zh/translator.py:112-149]()
- Placeholder methods: `get_formular_placeholder()`, `get_rich_text_left_placeholder()`, `get_rich_text_right_placeholder()` provide translation-safe markers for formulas and rich text. [pdf2zh/translator.py:154-165]()

Each translator instance maintains a `TranslationCache` object keyed by service name, language pair, model, and any additional parameters that affect translation quality (e.g., temperature, custom prompts). [pdf2zh/translator.py:53-60]()

**Sources:** [pdf2zh/translator.py:40-165]()

## Service Categories

PDFMathTranslate integrates 23 concrete translator implementations organized into five functional categories:

| Category | Service Name | Class | Authentication | Custom Prompt |
|----------|-------------|-------|----------------|---------------|
| **Free Services** | Google | `GoogleTranslator` | None | No |
| | Bing | `BingTranslator` | None | No |
| **Commercial Cloud APIs** | DeepL | `DeepLTranslator` | `DEEPL_AUTH_KEY` | No |
| | DeepLX | `DeepLXTranslator` | `DEEPLX_ACCESS_TOKEN` (optional) | No |
| | Azure Translator | `AzureTranslator` | `AZURE_API_KEY` | No |
| | Tencent | `TencentTranslator` | `TENCENTCLOUD_SECRET_ID/KEY` | No |
| **OpenAI-Compatible APIs** | OpenAI | `OpenAITranslator` | `OPENAI_API_KEY` | Yes |
| | Azure OpenAI | `AzureOpenAITranslator` | `AZURE_OPENAI_API_KEY` | Yes |
| | Gemini | `GeminiTranslator` | `GEMINI_API_KEY` | Yes |
| | Zhipu | `ZhipuTranslator` | `ZHIPU_API_KEY` | Yes |
| | ModelScope | `ModelScopeTranslator` | `MODELSCOPE_API_KEY` | Yes |
| | Silicon | `SiliconTranslator` | `SILICON_API_KEY` | Yes |
| | 302.AI | `X302AITranslator` | `X302AI_API_KEY` | Yes |
| | Grok | `GrokTranslator` | `GROK_API_KEY` | Yes |
| | Groq | `GroqTranslator` | `GROQ_API_KEY` | Yes |
| | Deepseek | `DeepseekTranslator` | `DEEPSEEK_API_KEY` | Yes |
| | Qwen-MT | `QwenMtTranslator` | `ALI_API_KEY` | Yes |
| | Generic OpenAI | `OpenAIlikedTranslator` | `OPENAILIKED_API_KEY` | Yes |
| **Local/Self-Hosted** | Ollama | `OllamaTranslator` | None (local) | Yes |
| | Xinference | `XinferenceTranslator` | None (local) | Yes |
| | Argos Translate | `ArgosTranslator` | None (offline) | No |
| **Specialized Platforms** | AnythingLLM | `AnythingLLMTranslator` | `AnythingLLM_APIKEY` | Yes |
| | Dify | `DifyTranslator` | `DIFY_API_KEY` | No |

**Sources:** [pdf2zh/translator.py:167-1078]()

### Free Services

Free services require no authentication but have limitations on text length and rate limits:

- **GoogleTranslator**: Uses Google Translate's public mobile endpoint with a 5000-character limit per request. Employs web scraping to extract translations from HTML responses. [pdf2zh/translator.py:167-194]()
- **BingTranslator**: Uses Bing Translator's public API with a 1000-character limit. Dynamically extracts session tokens (IG, IID, key, token) from the webpage before each translation. [pdf2zh/translator.py:197-236]()

**Sources:** [pdf2zh/translator.py:167-236]()

### Commercial Cloud APIs

Commercial services provide higher quality translations with dedicated APIs:

- **DeepLTranslator**: Uses the official DeepL Python SDK. Supports source and target language specification with high-quality neural machine translation. [pdf2zh/translator.py:239-266]()
- **DeepLXTranslator**: Connects to DeepLX API endpoints (free or self-hosted). Optional access token authentication. [pdf2zh/translator.py:539-573]()
- **AzureTranslator**: Uses Azure Cognitive Services Text Translation API with the official Python SDK. Configurable endpoint for global or China regions. [pdf2zh/translator.py:269-293]()
- **TencentTranslator**: Integrates with Tencent Cloud Machine Translation service. Supports credential-based authentication with automatic credential discovery. [pdf2zh/translator.py:718-749]()

**Sources:** [pdf2zh/translator.py:239-749]()

### OpenAI-Compatible APIs

Nine LLM-based services share a common OpenAI-compatible interface through inheritance from `OpenAITranslator`:

```mermaid
graph TB
    OpenAITranslator["OpenAITranslator<br/>(base implementation)"]
    
    AzureOpenAITranslator["AzureOpenAITranslator<br/>Azure endpoint + deployment"]
    GeminiTranslator["GeminiTranslator<br/>Gemini via OpenAI API"]
    ZhipuTranslator["ZhipuTranslator<br/>Zhipu BigModel API"]
    ModelScopeTranslator["ModelScopeTranslator<br/>ModelScope inference API"]
    SiliconTranslator["SiliconTranslator<br/>SiliconFlow API"]
    X302AITranslator["X302AITranslator<br/>302.AI platform"]
    GrokTranslator["GrokTranslator<br/>X.AI Grok models"]
    GroqTranslator["GroqTranslator<br/>Groq fast inference"]
    DeepseekTranslator["DeepseekTranslator<br/>Deepseek models"]
    QwenMtTranslator["QwenMtTranslator<br/>Alibaba Qwen-MT specialized"]
    OpenAIlikedTranslator["OpenAIlikedTranslator<br/>Generic OpenAI API compatible"]
    
    OpenAITranslator --> AzureOpenAITranslator
    OpenAITranslator --> GeminiTranslator
    OpenAITranslator --> ZhipuTranslator
    OpenAITranslator --> ModelScopeTranslator
    OpenAITranslator --> SiliconTranslator
    OpenAITranslator --> X302AITranslator
    OpenAITranslator --> GrokTranslator
    OpenAITranslator --> GroqTranslator
    OpenAITranslator --> DeepseekTranslator
    OpenAITranslator --> QwenMtTranslator
    OpenAITranslator --> OpenAIlikedTranslator
```

**Sources:** [pdf2zh/translator.py:399-1078]()

The `OpenAITranslator` base class provides:
- Temperature control (set to 0 by default to prevent random sampling from breaking formula markers) [pdf2zh/translator.py:421]()
- Chain-of-thought filtering using regex to remove `<think>` blocks [pdf2zh/translator.py:452-456]()
- Custom prompt template support via the `prompt()` method [pdf2zh/translator.py:112-149]()
- Rate limit retry logic using the `tenacity` library with exponential backoff [pdf2zh/translator.py:436-439]()
- Formula placeholder customization using `{{v0}}`, `{{v1}}` notation [pdf2zh/translator.py:458-465]()

**Sources:** [pdf2zh/translator.py:399-466]()

### Local/Self-Hosted Services

Three services enable offline or local deployment:

- **OllamaTranslator**: Connects to a local Ollama server (default `http://127.0.0.1:11434`). Dynamically adjusts `num_predict` token limit based on input length. [pdf2zh/translator.py:296-352]()
- **XinferenceTranslator**: Connects to Xinference model server. Supports semicolon-separated model fallback list for robustness. [pdf2zh/translator.py:355-396]()
- **ArgosTranslator**: Fully offline neural machine translation. Automatically downloads and installs language pair packages on first use. [pdf2zh/translator.py:834-883]()

**Sources:** [pdf2zh/translator.py:296-396](), [pdf2zh/translator.py:834-883]()

## Translation Flow with Caching

The translation process follows a consistent flow across all service implementations:

```mermaid
sequenceDiagram
    participant App as "CLI/GUI<br/>(pdf2zh.py)"
    participant Conv as "TranslateConverter<br/>(converter.py)"
    participant Trans as "BaseTranslator<br/>(translator.py)"
    participant Cache as "TranslationCache<br/>(cache.py)"
    participant Service as "Translation Service<br/>(API/Local)"
    
    App->>Conv: "translate(pdf, service, lang_out)"
    Conv->>Trans: "translate(text_block)"
    
    alt ignore_cache = False
        Trans->>Cache: "get(text)"
        alt Cache Hit
            Cache-->>Trans: "cached_translation"
            Trans-->>Conv: "cached_translation"
        else Cache Miss
            Trans->>Service: "do_translate(text)"
            Service-->>Trans: "translation"
            Trans->>Cache: "set(text, translation)"
            Trans-->>Conv: "translation"
        end
    else ignore_cache = True
        Trans->>Service: "do_translate(text)"
        Service-->>Trans: "translation"
        Trans->>Cache: "set(text, translation)"
        Trans-->>Conv: "translation"
    end
    
    Conv-->>App: "translated_pdf"
```

**Sources:** [pdf2zh/translator.py:89-102](), [pdf2zh/pdf2zh.py:255-300](), [pdf2zh/cache.py:75-103]()

The cache system generates cache keys from:
1. Service name (e.g., `"openai"`, `"deepl"`)
2. Language pair (`lang_in`, `lang_out`)
3. Model identifier
4. Additional quality-affecting parameters (temperature, custom prompts, etc.)

**Sources:** [pdf2zh/cache.py:18-39](), [pdf2zh/translator.py:53-60](), [pdf2zh/translator.py:81-88]()

## Configuration Management

Translator configuration follows a precedence system managed by `set_envs()`:

```mermaid
graph LR
    ClassDefaults["Class Defaults<br/>(translator.py:envs)"]
    ConfigFile["config.json<br/>(ConfigManager)"]
    EnvVars["Environment Variables<br/>(os.environ)"]
    ExplicitArgs["Explicit Arguments<br/>(function params)"]
    
    ClassDefaults -->|"Override"| ConfigFile
    ConfigFile -->|"Override"| EnvVars
    EnvVars -->|"Override"| ExplicitArgs
    
    ExplicitArgs -->|"Final Config"| TranslatorInstance["Translator Instance"]
```

**Sources:** [pdf2zh/translator.py:62-80](), [pdf2zh/config.py:1-60]()

## Language Mapping

Some services require language code transformations. The `lang_map` class attribute provides bidirectional mappings. For example, Google maps `zh` to `zh-CN` [pdf2zh/translator.py:168](), while Bing maps it to `zh-Hans` [pdf2zh/translator.py:199]().

Language mapping occurs in the `__init__()` method:
```python
lang_in = self.lang_map.get(lang_in.lower(), lang_in)
lang_out = self.lang_map.get(lang_out.lower(), lang_out)
```
[pdf2zh/translator.py:46-47]()

## Custom Prompt Support

Translators with `CustomPrompt = True` support user-defined prompt templates via Python's `string.Template` system. The `prompt()` method substitutes variables `${lang_in}`, `${lang_out}`, and `${text}`. [pdf2zh/translator.py:112-149]()

For details, see [Custom Prompts](#4.5).

## Formula and Rich Text Placeholders

To protect formulas and rich text from translation, PDFMathTranslate replaces them with placeholders before sending text to translators. [pdf2zh/translator.py:154-165]()

- `get_formular_placeholder(id)`: Combined placeholder (default: `<b{id}></b{id}>`)
- `get_rich_text_left_placeholder(id)`: Opening marker (default: `<b{id}>`)
- `get_rich_text_right_placeholder(id)`: Closing marker (default: `</b{id}>`)

`OpenAITranslator` overrides these to use `{{v0}}`, `{{v1}}` notation. [pdf2zh/translator.py:458-465]()

---

# Page: Service Configuration

# Service Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [docs/PROXY_CONFIGURATION.md](docs/PROXY_CONFIGURATION.md)
- [pdf2zh/config.py](pdf2zh/config.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This page explains how to configure translation services in PDFMathTranslate. Configuration involves setting API keys, selecting models, and specifying custom endpoints for the 20+ integrated translation services.

For information about specific translation services and their capabilities, see [Free Services](#4.2), [Commercial Cloud APIs](#4.3), and [Local LLM Services](#4.4). For customizing LLM translation prompts, see [Custom Prompts](#4.5).

---

## Configuration Architecture

PDFMathTranslate employs a three-tier configuration hierarchy where settings can be specified through environment variables, a persistent configuration file, or command-line arguments. The system prioritizes these sources in a specific order to provide flexibility while maintaining persistent defaults.

### Natural Language to Code Entity Mapping
The following diagram bridges user-facing configuration concepts to the underlying Python classes and functions.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEnv["User Environment Variables"]
        UserConfig["~/.config/.../config.json"]
        UserCLI["CLI Flags (--service, --config)"]
    end

    subgraph "Code Entity Space"
        CM["ConfigManager (pdf2zh/config.py)"]
        BT["BaseTranslator.set_envs (pdf2zh/translator.py)"]
        OS["os.environ (Python Built-in)"]
    end

    UserEnv --> OS
    UserConfig --> CM
    UserCLI --> BT
    
    OS -- "Priority 1" --> BT
    CM -- "Priority 2" --> BT
    BT -- "Initialize" --> TranslatorInstance["Specific Translator (e.g., OpenAITranslator)"]
```

**Sources:** [pdf2zh/translator.py:40-80](), [pdf2zh/config.py:8-28](), [docs/ADVANCED.md:208-248]()

---

## Environment Variables

Environment variables provide the highest priority configuration method, overriding values from the configuration file. Each translator service defines required and optional environment variables through its `envs` class attribute.

### Setting Environment Variables

**Linux/macOS (bash/zsh):**
```bash
export OPENAI_API_KEY="sk-..."
export OPENAI_MODEL="gpt-4o-mini"
pdf2zh document.pdf -s openai
```

**Windows (Command Prompt):**
```cmd
set OPENAI_API_KEY=sk-...
set OPENAI_MODEL=gpt-4o-mini
pdf2zh document.pdf -s openai
```

**Windows (PowerShell):**
```powershell
$env:OPENAI_API_KEY = "sk-..."
$env:OPENAI_MODEL = "gpt-4o-mini"
pdf2zh document.pdf -s openai
```

### Environment Variable Structure

Each translator class defines its required environment variables in the `envs` dictionary:

| Translator | Environment Variables | Default Values |
|------------|----------------------|----------------|
| `OpenAITranslator` | `OPENAI_BASE_URL`<br/>`OPENAI_API_KEY`<br/>`OPENAI_MODEL` | `https://api.openai.com/v1`<br/>`None`<br/>`gpt-4o-mini` |
| `DeepLTranslator` | `DEEPL_AUTH_KEY` | `None` |
| `OllamaTranslator` | `OLLAMA_HOST`<br/>`OLLAMA_MODEL` | `http://127.0.0.1:11434`<br/>`gemma2` |
| `AzureTranslator` | `AZURE_ENDPOINT`<br/>`AZURE_API_KEY` | `https://api.translator.azure.cn`<br/>`None` |
| `GeminiTranslator` | `GEMINI_API_KEY`<br/>`GEMINI_MODEL` | `None`<br/>`gemini-1.5-flash` |

The complete `envs` dictionary for OpenAI is defined at [pdf2zh/translator.py:402-406]().

**Sources:** [pdf2zh/translator.py:402-406](), [pdf2zh/translator.py:242-244](), [pdf2zh/translator.py:299-302](), [pdf2zh/translator.py:689-692](), [pdf2zh/translator.py:660-663]()

---

## Configuration File

The configuration file provides persistent storage for service credentials and settings. By default, it is located at `~/.config/PDFMathTranslate/config.json` and is managed by the `ConfigManager` singleton [pdf2zh/config.py:8-28]().

### Configuration Data Flow
This diagram illustrates how data moves from the JSON file into the translator instances via the `ConfigManager`.

```mermaid
sequenceDiagram
    participant JSON as "config.json"
    participant CM as "ConfigManager"
    participant BT as "BaseTranslator"
    
    CM->>JSON: "_load_config()"
    JSON-->>CM: "self._config_data"
    BT->>CM: "get_translator_by_name(self.name)"
    CM-->>BT: "translator['envs']"
    BT->>BT: "self.envs.update(config_envs)"
```

### Example Configuration File

```json
{
    "USE_MODELSCOPE": "0",
    "PDF2ZH_LANG_FROM": "English",
    "PDF2ZH_LANG_TO": "Simplified Chinese",
    "translators": [
        {
            "name": "openai",
            "envs": {
                "OPENAI_BASE_URL": "https://api.openai.com/v1",
                "OPENAI_API_KEY": "sk-...",
                "OPENAI_MODEL": "gpt-4o-mini"
            }
        },
        {
            "name": "grok",
            "envs": {
                "GROK_BASE_URL": "http://your-proxy:8000/v1",
                "GROK_API_KEY": "your-api-key",
                "GROK_MODEL": "grok-4",
                "GROK_STREAM": "false"
            }
        }
    ]
}
```

### Using Custom Configuration File

Specify a custom configuration file path using the `ConfigManager.custome_config` method [pdf2zh/config.py:80-92](), triggered by the `--config` CLI argument:

```bash
pdf2zh document.pdf --config /path/to/config.json
```

**Sources:** [pdf2zh/config.py:28-60](), [pdf2zh/config.py:80-92](), [docs/PROXY_CONFIGURATION.md:15-29]()

---

## Configuration Precedence and Loading

The `BaseTranslator.set_envs()` method implements the configuration loading hierarchy [pdf2zh/translator.py:63-80]().

### Implementation Detail

```python
def set_envs(self, envs):
    # 1. Detach from class defaults
    self.envs = copy(self.envs)
    
    # 2. Load from config.json via ConfigManager
    if ConfigManager.get_translator_by_name(self.name):
        self.envs = ConfigManager.get_translator_by_name(self.name)
    
    # 3. Override with environment variables (os.environ)
    needUpdate = False
    for key in self.envs:
        if key in os.environ:
            self.envs[key] = os.environ[key]
            needUpdate = True
    
    # 4. Persistence: Write back to config.json if env vars were found
    if needUpdate:
        ConfigManager.set_translator_by_name(self.name, self.envs)
```

**Sources:** [pdf2zh/translator.py:63-80](), [pdf2zh/config.py:128-153]()

---

## Service and Model Selection

### Selecting Services via Command Line

Use the `-s` or `--service` flag to specify which translation service to use. The syntax is `service:model`.

```bash
# Use service with default model
pdf2zh document.pdf -s openai

# Specify both service and model
pdf2zh document.pdf -s openai:gpt-4o
```

### Multiple Model Support (Xinference)

The `XinferenceTranslator` allows semicolon-separated model lists for fallback logic [pdf2zh/translator.py:371-396]():

```python
# In config.json or environment variables
XINFERENCE_MODEL = "primary-model;fallback-model"
```

The code iterates through these models until one succeeds [pdf2zh/translator.py:371-382]().

**Sources:** [pdf2zh/translator.py:371-396](), [docs/ADVANCED.md:82-102]()

---

## Custom Endpoints and Proxy Configuration

Many cloud-based translators support custom endpoints for self-hosted or alternative API providers like `302.AI` or `SiliconFlow`.

### OpenAI-Compatible Proxies

For custom proxies that don't support streaming, the `OPENAILIKED_STREAM` flag should be set to `"false"` in `config.json` [docs/PROXY_CONFIGURATION.md:49-61]().

```json
{
    "name": "openailiked",
    "envs": {
        "OPENAILIKED_BASE_URL": "http://your-proxy:8000/v1",
        "OPENAILIKED_API_KEY": "your-api-key",
        "OPENAILIKED_MODEL": "grok-4",
        "OPENAILIKED_STREAM": "false"
    }
}
```

### Proxy Troubleshooting

| Error | Cause | Solution |
|-------|-------|----------|
| `Model not found` | Proxy doesn't recognize model name | Check `/v1/models` endpoint [docs/PROXY_CONFIGURATION.md:83-87]() |
| `'str' object has no attribute 'choices'` | Proxy returns streaming format when non-streaming expected | Set `*_STREAM` to `"false"` [docs/PROXY_CONFIGURATION.md:91-100]() |
| `404 Not Found` | Incorrect base URL | Ensure URL ends with `/v1` [docs/PROXY_CONFIGURATION.md:102-111]() |

**Sources:** [docs/PROXY_CONFIGURATION.md:1-214](), [pdf2zh/translator.py:968-1003]()

---

## Summary Table: Service Configuration Keys

| Service | Name | Environment Variable Keys | Default Model |
|---------|------|---------------------------|---------------|
| OpenAI | `openai` | `OPENAI_API_KEY`, `OPENAI_BASE_URL` | `gpt-4o-mini` |
| DeepL | `deepl` | `DEEPL_AUTH_KEY` | N/A |
| Ollama | `ollama` | `OLLAMA_HOST`, `OLLAMA_MODEL` | `gemma2` |
| Grok | `grok` | `GROK_API_KEY`, `GROK_BASE_URL`, `GROK_STREAM` | `grok-2-1212` |
| Silicon | `silicon` | `SILICON_API_KEY`, `SILICON_MODEL` | `Qwen2.5-7B-Instruct` |
| Zhipu | `zhipu` | `ZHIPU_API_KEY`, `ZHIPU_MODEL` | `glm-4-flash` |
| Xinference | `xinference` | `XINFERENCE_HOST`, `XINFERENCE_MODEL` | `gemma-2-it` |

**Sources:** [docs/ADVANCED.md:54-75](), [pdf2zh/translator.py:402-406](), [pdf2zh/translator.py:1082-1085]()

---

# Page: Free Services

# Free Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This document describes the free translation services available in PDFMathTranslate that require no authentication or API keys. These services provide zero-setup translation capabilities suitable for casual use and testing.

For information about configuring translation services, see [Service Configuration](#4.1). For premium translation options requiring API keys, see [Commercial Cloud APIs](#4.3).

---

## Overview

PDFMathTranslate includes two free translation services that work out-of-the-box without any configuration:

- **Google Translator** (`google`) - Uses Google's public translation interface.
- **Bing Translator** (`bing`) - Uses Microsoft Bing's public translation interface.

Both services are implemented as subclasses of `BaseTranslator` [pdf2zh/translator.py:39-40]() and leverage web scraping techniques to access publicly available translation APIs. They are ideal for users who want to try the system without setting up API credentials, though they come with limitations compared to commercial services.

**Sources:** [pdf2zh/translator.py:167-236](), [docs/ADVANCED.md:56-57]()

---

## Service Architecture

The following diagram shows how free services integrate into the translation system architecture:

```mermaid
graph TB
    subgraph "Application Layer"
        CLI["CLI Interface<br/>pdf2zh command"]
        HighLevel["High-Level API<br/>translate()"]
    end
    
    subgraph "Translation Abstraction"
        BaseTranslator["BaseTranslator<br/>Abstract Base Class<br/>pdf2zh/translator.py:39"]
        Cache["TranslationCache<br/>SQLite Backend<br/>pdf2zh/cache.py"]
    end
    
    subgraph "Free Service Implementations"
        GoogleTranslator["GoogleTranslator<br/>pdf2zh/translator.py:166-194<br/>name='google'"]
        BingTranslator["BingTranslator<br/>pdf2zh/translator.py:196-236<br/>name='bing'"]
    end
    
    subgraph "External APIs"
        GoogleAPI["translate.google.com/m<br/>Public Translation API"]
        BingAPI["bing.com/translator<br/>Public Translation API"]
    end
    
    CLI --> HighLevel
    HighLevel --> BaseTranslator
    BaseTranslator --> Cache
    
    BaseTranslator --> GoogleTranslator
    BaseTranslator --> BingTranslator
    
    GoogleTranslator --> GoogleAPI
    BingTranslator --> BingAPI
    
    Cache -.->|"Cache Hit"| BaseTranslator
```

**Diagram: Free Service Integration Architecture**

The free services follow the standard `BaseTranslator` contract, enabling transparent caching and uniform interface usage. Unlike commercial services that require `envs` configuration, free services only need language parameters.

**Sources:** [pdf2zh/translator.py:40-165](), [pdf2zh/translator.py:167-236]()

---

## Translation Request Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Trans as "GoogleTranslator/<br/>BingTranslator"
    participant Cache as "TranslationCache"
    participant HTTP as "requests.Session"
    participant API as "Public API<br/>Endpoint"
    
    App->>Trans: translate(text)
    Trans->>Cache: get(text)
    
    alt Cache Hit
        Cache-->>Trans: cached_translation
        Trans-->>App: translation
    else Cache Miss
        Cache-->>Trans: None
        Trans->>Trans: do_translate(text)
        Trans->>HTTP: session.get/post()
        HTTP->>API: HTTP Request<br/>(params/data)
        API-->>HTTP: HTML/JSON Response
        HTTP-->>Trans: response
        Trans->>Trans: parse response<br/>(regex/json)
        Trans->>Cache: set(text, translation)
        Trans-->>App: translation
    end
```

**Diagram: Free Service Translation Flow**

Free services use `requests.Session` for connection pooling and cookie management. The response parsing differs between services: Google uses regex on HTML, while Bing parses JSON responses.

**Sources:** [pdf2zh/translator.py:90-103](), [pdf2zh/translator.py:179-194](), [pdf2zh/translator.py:221-236]()

---

## GoogleTranslator Implementation

### Class Definition and Initialization

The `GoogleTranslator` class provides translation via Google's mobile translation endpoint at `translate.google.com/m`.

```python
class GoogleTranslator(BaseTranslator):
    name = "google"
    lang_map = {"zh": "zh-CN"}
```

**Key Characteristics:**
- **Service Name:** `"google"` (used for CLI selection via `-s google`) [pdf2zh/translator.py:167]()
- **Language Mapping:** Converts `"zh"` to `"zh-CN"` for compatibility with Google's API [pdf2zh/translator.py:168]()
- **No Authentication:** No API keys or environment variables required [docs/ADVANCED.md:56]()
- **Session Management:** Maintains HTTP session for connection reuse [pdf2zh/translator.py:172]()

**Sources:** [pdf2zh/translator.py:167-177]()

### Translation Implementation

```python
def do_translate(self, text):
    text = text[:5000]  # google translate max length
    response = self.session.get(
        self.endpoint,
        params={"tl": self.lang_out, "sl": self.lang_in, "q": text},
        headers=self.headers,
    )
    re_result = re.findall(
        r'(?s)class="(?:t0|result-container)">(.*?)<', response.text
    )
```

**Translation Process:**

1. **Length Truncation:** Text is truncated to 5000 characters maximum [pdf2zh/translator.py:179]().
2. **HTTP GET Request:** Sends GET request to `https://translate.google.com/m` with query parameters `tl` (target language), `sl` (source language), and `q` (text) [pdf2zh/translator.py:180-184]().
3. **User-Agent Spoofing:** Uses legacy MSIE 6.0 user agent to avoid bot detection [pdf2zh/translator.py:175]().
4. **Response Parsing:** Extracts translation from HTML using regex pattern matching CSS classes `t0` or `result-container` [pdf2zh/translator.py:185-187]().
5. **HTML Decoding:** Unescapes HTML entities using `html.unescape()` [pdf2zh/translator.py:192]().
6. **Control Character Removal:** Strips control characters via `remove_control_characters()` [pdf2zh/translator.py:193-194]().

**Sources:** [pdf2zh/translator.py:179-194]()

### Limitations

| Limitation | Value | Impact |
|------------|-------|--------|
| Max Text Length | 5000 characters | Long paragraphs are truncated [pdf2zh/translator.py:179]() |
| Rate Limiting | Unspecified | May block after excessive requests |
| Error Handling | Returns `"IRREPARABLE TRANSLATION ERROR"` on 400 status | Partial translations may fail [pdf2zh/translator.py:189]() |
| Reliability | Depends on HTML structure | Breaks if Google changes their UI |

**Sources:** [pdf2zh/translator.py:179-194]()

---

## BingTranslator Implementation

### Class Definition and Initialization

The `BingTranslator` uses Microsoft Bing's translation service with dynamic session management.

```python
class BingTranslator(BaseTranslator):
    name = "bing"
    lang_map = {"zh": "zh-Hans"}
```

**Key Characteristics:**
- **Service Name:** `"bing"` (used for CLI selection via `-s bing`) [pdf2zh/translator.py:198]()
- **Language Mapping:** Converts `"zh"` to `"zh-Hans"` (Simplified Chinese) [pdf2zh/translator.py:199]()
- **Session-Based Authentication:** Extracts CSRF tokens dynamically [pdf2zh/translator.py:210-219]()
- **POST-Based API:** Uses POST requests unlike Google's GET [pdf2zh/translator.py:224]()

**Sources:** [pdf2zh/translator.py:197-208]()

### Session Initialization

```python
def find_sid(self):
    response = self.session.get(self.endpoint)
    response.raise_for_status()
    url = response.url[:-10]
    ig = re.findall(r"\"ig\":\"(.*?)\"", response.text)[0]
    iid = re.findall(r"data-iid=\"(.*?)\"", response.text)[-1]
    key, token = re.findall(
        r"params_AbusePreventionHelper\s=\s\[(.*?),\"(.*?)\",", response.text
    )[0]
    return url, ig, iid, key, token
```

**Token Extraction Process:**

The `find_sid()` method performs dynamic token extraction for each translation request:

1. **Initial GET Request:** Fetches `https://www.bing.com/translator` [pdf2zh/translator.py:211]().
2. **URL Extraction:** Derives API endpoint URL from redirect location [pdf2zh/translator.py:213]().
3. **IG Parameter:** Extracts instance GUID from JavaScript variable `"ig"` [pdf2zh/translator.py:214]().
4. **IID Parameter:** Extracts interface ID from HTML data attribute `data-iid` [pdf2zh/translator.py:215]().
5. **CSRF Tokens:** Parses abuse prevention tokens (`key` and `token`) from JavaScript initialization [pdf2zh/translator.py:216-218]().

**Sources:** [pdf2zh/translator.py:210-219]()

### Translation Implementation

```python
def do_translate(self, text):
    text = text[:1000]  # bing translate max length
    url, ig, iid, key, token = self.find_sid()
    response = self.session.post(
        f"{url}ttranslatev3?IG={ig}&IID={iid}",
        data={
            "fromLang": self.lang_in,
            "to": self.lang_out,
            "text": text,
            "token": token,
            "key": key,
        },
        headers=self.headers,
    )
    response.raise_for_status()
    return response.json()[0]["translations"][0]["text"]
```

**Translation Process:**

1. **Length Truncation:** Text limited to 1000 characters [pdf2zh/translator.py:222]().
2. **Session Token Acquisition:** Calls `find_sid()` to obtain fresh authentication tokens [pdf2zh/translator.py:223]().
3. **POST Request:** Submits form data to `ttranslatev3` endpoint with query parameters `IG` and `IID` [pdf2zh/translator.py:224-225]().
4. **Form Data:** Includes `fromLang`, `to`, `text`, and CSRF tokens [pdf2zh/translator.py:227-231]().
5. **JSON Parsing:** Directly extracts translation from structured JSON response [pdf2zh/translator.py:236]().

**Sources:** [pdf2zh/translator.py:221-236]()

### Limitations

| Limitation | Value | Impact |
|------------|-------|--------|
| Max Text Length | 1000 characters | More restrictive than Google [pdf2zh/translator.py:222]() |
| Token Overhead | Requires page fetch per translation | Slower than Google for batch operations [pdf2zh/translator.py:223]() |
| Rate Limiting | Unspecified | May trigger abuse prevention |
| User-Agent Requirement | Chrome 131 on Windows 10 | Requires modern user agent string [pdf2zh/translator.py:207-208]() |

**Sources:** [pdf2zh/translator.py:222](), [pdf2zh/translator.py:207-208]()

---

## Service Comparison

| Feature | GoogleTranslator | BingTranslator |
|---------|------------------|----------------|
| **Service Identifier** | `"google"` | `"bing"` |
| **Class Location** | [pdf2zh/translator.py:166-194]() | [pdf2zh/translator.py:196-236]() |
| **Max Text Length** | 5000 characters | 1000 characters |
| **HTTP Method** | GET | POST |
| **Authentication** | None | Dynamic CSRF tokens |
| **Response Format** | HTML (regex parsed) | JSON |
| **Language Code (Chinese)** | `zh-CN` | `zh-Hans` |
| **Session Overhead** | Low | High (token fetch per request) |
| **User-Agent** | MSIE 6.0 (legacy) | Chrome 131 (modern) |
| **Error Handling** | Returns error string on 400 | Raises HTTP exceptions |

**Sources:** [pdf2zh/translator.py:167-236]()

---

## Usage Examples

### Command-Line Interface

**Using Google Translator (default):**
```bash
pdf2zh document.pdf
# Equivalent to: pdf2zh document.pdf -s google
```

**Using Bing Translator:**
```bash
pdf2zh document.pdf -s bing
```

**Sources:** [docs/ADVANCED.md:24-31](), [docs/ADVANCED.md:56-57]()

### Python API

**Direct instantiation:**
```python
from pdf2zh.translator import GoogleTranslator, BingTranslator

# Google Translator
google = GoogleTranslator(lang_in="en", lang_out="zh", model=None)
translation = google.translate("Hello, world!")

# Bing Translator  
bing = BingTranslator(lang_in="en", lang_out="fr", model=None)
translation = bing.translate("Scientific document")
```

**Via high-level API:**
```python
from pdf2zh import translate

# Google is the default service
translate(
    files=["paper.pdf"],
    lang_in="en", 
    lang_out="zh",
    service="google"
)
```

**Sources:** [pdf2zh/translator.py:167-236](), [docs/APIS.md:17-30]()

---

## Configuration and Caching

### No Environment Variables Required

Unlike commercial services, free services require no `envs` configuration:

```python
# Free service (no configuration needed)  
class GoogleTranslator(BaseTranslator):
    name = "google"
    # Inherits empty envs = {}
```

**Sources:** [pdf2zh/translator.py:167-169](), [docs/ADVANCED.md:56-57]()

### Automatic Caching

All translations are automatically cached using `TranslationCache` [pdf2zh/cache.py]() with SQLite backend:

```python
def translate(self, text: str, ignore_cache: bool = False) -> str:
    if not (self.ignore_cache or ignore_cache):
        cache = self.cache.get(text)
        if cache is not None:
            return cache
    
    translation = self.do_translate(text)
    self.cache.set(text, translation)
    return translation
```

**Cache Key Components:**
- Service name (`"google"` or `"bing"`)
- Source language (`lang_in`)
- Target language (`lang_out`)
- Model (always `None` for free services)
- Text content

**Sources:** [pdf2zh/translator.py:90-103](), [pdf2zh/translator.py:53-60]()

---

## Error Handling

### GoogleTranslator Error Behavior

```python
if response.status_code == 400:
    result = "IRREPARABLE TRANSLATION ERROR"
else:
    response.raise_for_status()
    result = html.unescape(re_result[0])
```

- **400 Bad Request:** Returns error string instead of raising exception [pdf2zh/translator.py:189]().
- **Other HTTP Errors:** Propagates via `raise_for_status()` [pdf2zh/translator.py:191]().

**Sources:** [pdf2zh/translator.py:188-193]()

### BingTranslator Error Behavior

```python
response.raise_for_status()
return response.json()[0]["translations"][0]["text"]
```

- **All HTTP Errors:** Raised immediately via `raise_for_status()` [pdf2zh/translator.py:235]().
- **JSON Parsing Errors:** May raise `KeyError` or `IndexError` on malformed responses [pdf2zh/translator.py:236]().

**Sources:** [pdf2zh/translator.py:235-236]()

---

## Implementation Details

### HTTP Session Management

Both services use `requests.Session` for efficient connection pooling:

```python
def __init__(self, lang_in, lang_out, model, ignore_cache=False, **kwargs):
    super().__init__(lang_in, lang_out, model, ignore_cache)
    self.session = requests.Session()
```

**Sources:** [pdf2zh/translator.py:172](), [pdf2zh/translator.py:203]()

### Character Sanitization

Google translator applies control character removal to prevent PDF rendering issues:

```python
def remove_control_characters(s):
    return "".join(ch for ch in s if unicodedata.category(ch)[0] != "C")
```

**Sources:** [pdf2zh/translator.py:35-36](), [pdf2zh/translator.py:194]()

---

# Page: Commercial Cloud APIs

# Commercial Cloud APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This document covers the commercial cloud-based translation services integrated into PDFMathTranslate. These services require API keys or authentication credentials and typically offer premium translation quality compared to free services. For free services like Google and Bing, see [Free Services](#4.2). For local/self-hosted translation services, see [Local LLM Services](#4.4). For general service configuration principles, see [Service Configuration](#4.1).

## Overview

PDFMathTranslate integrates 14+ commercial cloud translation APIs, categorized into three types:

1. **Traditional Translation APIs**: DeepL, Azure Translator, Tencent TMT - specialized neural machine translation services.
2. **General LLM APIs**: OpenAI, Azure OpenAI, Gemini - large language model APIs with chat completion interfaces.
3. **Regional LLM Providers**: Zhipu, ModelScope, Silicon, Groq, Grok, DeepSeek, Qwen-MT, 302AI - OpenAI-compatible APIs optimized for specific regions or use cases.

All commercial translators inherit from `BaseTranslator` [pdf2zh/translator.py:39-40]() and implement the `do_translate()` method. They support SQLite-based translation caching via `TranslationCache` [pdf2zh/translator.py:53-60]() to minimize API costs.

**Sources**: [pdf2zh/translator.py:39-112](), [pdf2zh/translator.py:239-1078]()

## Service Implementation Architecture

The following diagram maps the logical translation services to their implementation classes and source locations.

```mermaid
graph TB
    BaseTranslator["BaseTranslator<br/>pdf2zh/translator.py:39"]
    Cache["TranslationCache<br/>pdf2zh/cache.py:7"]
    ConfigManager["ConfigManager<br/>pdf2zh/config.py:10"]
    
    subgraph "Traditional Translation APIs"
        DeepL["DeepLTranslator<br/>deepl SDK<br/>lines 239-259"]
        Azure["AzureTranslator<br/>Azure SDK<br/>lines 686-718"]
        Tencent["TencentTranslator<br/>Tencent SDK<br/>lines 720-749"]
    end
    
    subgraph "OpenAI-Compatible LLMs"
        OpenAI["OpenAITranslator<br/>openai SDK<br/>lines 399-466"]
        AzureOAI["AzureOpenAITranslator<br/>lines 468-515"]
        Gemini["GeminiTranslator<br/>lines 657-683"]
        Zhipu["ZhipuTranslator<br/>lines 554-596"]
        Silicon["SiliconTranslator<br/>lines 599-625"]
        ModelScope["ModelScopeTranslator<br/>lines 517-551"]
        X302AI["X302AITranslator<br/>lines 628-654"]
        Grok["GrokTranslator<br/>lines 886-912"]
        Groq["GroqTranslator<br/>lines 914-938"]
        DeepSeek["DeepseekTranslator<br/>lines 941-966"]
        QwenMT["QwenMtTranslator<br/>lines 1005-1078"]
    end
    
    BaseTranslator --> Cache
    BaseTranslator --> ConfigManager
    
    DeepL -.inherits.-> BaseTranslator
    Azure -.inherits.-> BaseTranslator
    Tencent -.inherits.-> BaseTranslator
    
    OpenAI -.inherits.-> BaseTranslator
    AzureOAI -.inherits.-> OpenAI
    Gemini -.inherits.-> OpenAI
    Zhipu -.inherits.-> OpenAI
    Silicon -.inherits.-> OpenAI
    ModelScope -.inherits.-> OpenAI
    X302AI -.inherits.-> OpenAI
    Grok -.inherits.-> OpenAI
    Groq -.inherits.-> OpenAI
    DeepSeek -.inherits.-> OpenAI
    QwenMT -.inherits.-> OpenAI
```

**Sources**: [pdf2zh/translator.py:39-154](), [pdf2zh/translator.py:239-1078](), [pdf2zh/cache.py:7](), [pdf2zh/config.py:10]()

## Traditional Translation APIs

### DeepL

DeepL provides high-quality neural machine translation with official Python SDK support.

**Configuration**:
| Environment Variable | Required | Default | Description |
|---------------------|----------|---------|-------------|
| `DEEPL_AUTH_KEY` | Yes | None | DeepL API authentication key |

**Implementation Details**:
- Uses official `deepl` SDK [pdf2zh/translator.py:10]().
- Language mapping: `zh` → `zh-Hans` [pdf2zh/translator.py:245]().
- The `do_translate` method calls `self.client.translate_text` [pdf2zh/translator.py:255-259]().

**Sources**: [pdf2zh/translator.py:239-259]()

### Azure Translator

Azure Cognitive Services Text Translation API provides enterprise-grade translation.

**Configuration**:
| Environment Variable | Required | Default | Description |
|---------------------|----------|---------|-------------|
| `AZURE_ENDPOINT` | Yes | https://api.translator.azure.cn | Azure endpoint URL |
| `AZURE_API_KEY` | Yes | None | Azure subscription key |

**Implementation Details**:
- Uses `azure.ai.translation.text.TextTranslationClient` [pdf2zh/translator.py:15-16]().
- Region configured as `chinaeast2` by default [pdf2zh/translator.py:704]().
- Implements `do_translate` by calling `self.client.translate` [pdf2zh/translator.py:712-718]().

**Sources**: [pdf2zh/translator.py:686-718]()

### Tencent TMT

Tencent Machine Translation API provides Chinese-optimized translation services.

**Configuration**:
| Environment Variable | Required | Default | Description |
|---------------------|----------|---------|-------------|
| `TENCENTCLOUD_SECRET_ID` | Yes | None | Tencent Cloud Secret ID |
| `TENCENTCLOUD_SECRET_KEY` | Yes | None | Tencent Cloud Secret Key |

**Implementation Details**:
- Uses `tencentcloud.tmt.v20180321.TmtClient` [pdf2zh/translator.py:22]().
- Falls back to `DefaultCredentialProvider` if environment variables are not set [pdf2zh/translator.py:734]().
- Region defaults to `ap-beijing` [pdf2zh/translator.py:740]().

**Sources**: [pdf2zh/translator.py:720-749]()

## OpenAI and OpenAI-Compatible LLMs

### OpenAI

The base implementation for OpenAI's GPT models, also serving as the parent class for all OpenAI-compatible APIs.

**Configuration**:
| Environment Variable | Required | Default | Description |
|---------------------|----------|---------|-------------|
| `OPENAI_BASE_URL` | No | https://api.openai.com/v1 | OpenAI API endpoint |
| `OPENAI_API_KEY` | Yes | None | OpenAI API key |
| `OPENAI_MODEL` | No | gpt-4o-mini | Model identifier |

**Implementation Details**:
- Temperature fixed at 0 to ensure deterministic output for formula placeholders [pdf2zh/translator.py:424]().
- Automatic removal of Chain-of-Thought (CoT) tags `` [pdf2zh/translator.py:432-435]().
- Formula placeholders are preserved using the `{v*}` notation defined in the default prompt [pdf2zh/translator.py:141]().

**Sources**: [pdf2zh/translator.py:399-466](), [pdf2zh/translator.py:113-150]()

### OpenAI Translation Data Flow

```mermaid
sequenceDiagram
    participant App as "TranslateConverter"
    participant Trans as "OpenAITranslator"
    participant Cache as "TranslationCache"
    participant Client as "openai.OpenAI"
    participant API as "OpenAI API"
    
    App->>Trans: translate(text)
    Trans->>Cache: get(text)
    alt Cache Hit
        Cache-->>Trans: cached_translation
        Trans-->>App: return cached
    else Cache Miss
        Trans->>Trans: do_translate(text)
        Trans->>Trans: prompt(text, template)
        Trans->>Client: chat.completions.create()
        Client->>API: POST /v1/chat/completions
        alt Rate Limit Error
            API-->>Client: 429 Rate Limit
            Client-->>Trans: RateLimitError
            Trans->>Trans: wait exponential backoff
            Trans->>Client: retry request
        else Success
            API-->>Client: 200 OK + completion
            Client-->>Trans: response.choices[0]
            Trans->>Trans: remove CoT tags
            Trans->>Cache: set(text, translation)
            Trans-->>App: return translation
        end
    end
```

**Sources**: [pdf2zh/translator.py:90-103](), [pdf2zh/translator.py:436-456](), [pdf2zh/cache.py:33-46]()

### Regional and High-Performance LLM Providers

PDFMathTranslate supports several providers using the `OpenAITranslator` interface:

| Service | Class Name | Base URL | Default Model |
|---------|------------|----------|---------------|
| **Zhipu** | `ZhipuTranslator` | https://open.bigmodel.cn/api/paas/v4 | `glm-4-flash` |
| **Silicon** | `SiliconTranslator` | https://api.siliconflow.cn/v1 | `Qwen/Qwen2.5-7B-Instruct` |
| **DeepSeek** | `DeepseekTranslator` | https://api.deepseek.com/v1 | `deepseek-chat` |
| **Groq** | `GroqTranslator` | https://api.groq.com/openai/v1 | `llama-3-3-70b-versatile` |
| **Grok** | `GrokTranslator` | https://api.x.ai/v1 | `grok-2-1212` |

**Sources**: [pdf2zh/translator.py:554-625](), [pdf2zh/translator.py:886-966]()

#### Qwen-MT (Aliyun DashScope)

A specialized translation model that includes domain-specific context in the request.

**Configuration**:
- `ALI_API_KEY`: DashScope API key.
- `ALI_MODEL`: Default `qwen-mt-turbo`.
- `ALI_DOMAINS`: Extra context for the translation engine [pdf2zh/translator.py:1016]().

**Implementation**:
It uses the `extra_body` parameter in the OpenAI client to pass `translation_options` such as source/target languages and domain information [pdf2zh/translator.py:1067-1076]().

**Sources**: [pdf2zh/translator.py:1005-1078]()

## Caching and Performance

All commercial translators leverage `TranslationCache` to avoid redundant API calls and reduce costs.

**Cache Key Components**:
The cache key is generated based on the service name, source/target languages, and the model [pdf2zh/translator.py:53-60](). Additional parameters like `temperature` or `prompt` are added to the cache impact parameters to ensure cache validity when settings change [pdf2zh/translator.py:81-88]().

**Retry Mechanism**:
OpenAI-based services use `tenacity` for robust error handling:
```python
@retry(
    retry=retry_if_exception_type(openai.RateLimitError),
    stop=stop_after_attempt(100),
    wait=wait_exponential(multiplier=1, min=1, max=15),
)
```
[pdf2zh/translator.py:436-440]()

**Sources**: [pdf2zh/translator.py:436-444](), [pdf2zh/cache.py:7-20]()

## Quality and Cost Comparison

| Service | Strengths | Pricing Tier | Implementation |
|---------|-----------|--------------|----------------|
| **DeepL** | Best for European languages | Paid/Free Tier | SDK |
| **GPT-4o** | Excellent layout & formula preservation | High | OpenAI API |
| **Gemini Flash** | Very fast, low cost | Low | OpenAI-Compatible |
| **DeepSeek** | High performance/cost ratio | Low | OpenAI-Compatible |
| **Azure** | Enterprise reliability | Variable | SDK |

**Sources**: [docs/ADVANCED.md:54-82](), [pdf2zh/translator.py]()

---

# Page: Local LLM Services

# Local LLM Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This page documents the local translation service integrations in PDFMathTranslate: Ollama, Xinference, and Argos Translate. These services enable PDF translation without sending data to external APIs, providing privacy, cost savings, and offline capabilities.

For cloud-based translation services, see [Commercial Cloud APIs](4.3). For information on customizing translation prompts for LLM-based services, see [Custom Prompts](4.5). For service selection and configuration basics, see [Service Configuration](4.1).

---

## Overview

Local LLM services run on the user's own hardware (or private infrastructure) rather than sending translation requests to third-party cloud APIs. PDFMathTranslate supports three distinct approaches to local translation:

| Service | Type | Key Benefit | API Key Required |
|---------|------|-------------|------------------|
| **Ollama** | Local LLM server | Easy model management, broad model support | No |
| **Xinference** | Model serving framework | Production-grade inference, multi-model support | No |
| **Argos Translate** | Offline neural MT | Fully offline, no server required | No |

All local services implement the `BaseTranslator` interface [pdf2zh/translator.py:39-166]() and support the standard translation cache mechanism [pdf2zh/cache.py:1-60]().

**Sources:** [pdf2zh/translator.py:39-166](), [docs/ADVANCED.md:62-63](), [pdf2zh/cache.py:1-60]()

---

## Service Comparison Architecture

This diagram maps the high-level service concepts to the specific code entities and environment variables used for implementation.

```mermaid
graph TB
    subgraph "Local Translation Services"
        BaseTranslator["BaseTranslator [pdf2zh/translator.py]"]
        
        Ollama["OllamaTranslator [pdf2zh/translator.py:296]"]
        Xinference["XinferenceTranslator [pdf2zh/translator.py:348]"]
        Argos["ArgosTranslator [pdf2zh/translator.py:834]"]
    end
    
    subgraph "Ollama Stack"
        OllamaClient["ollama.Client"]
        OllamaHost["OLLAMA_HOST [pdf2zh/translator.py:307]"]
        OllamaModel["OLLAMA_MODEL [pdf2zh/translator.py:308]"]
        OllamaOptions["Options: temperature=0, num_predict=2000"]
    end
    
    subgraph "Xinference Stack"
        XinferenceClient["xinference_client.RESTfulClient"]
        XinferenceHost["XINFERENCE_HOST [pdf2zh/translator.py:359]"]
        XinferenceModel["XINFERENCE_MODEL [pdf2zh/translator.py:360]"]
        XinferenceOptions["Options: temperature=0"]
    end
    
    subgraph "Argos Stack"
        ArgosPackage["argostranslate.package"]
        ArgosTranslate["argostranslate.translate"]
        ArgosLanguages["Language Packages"]
    end
    
    BaseTranslator --> Ollama
    BaseTranslator --> Xinference
    BaseTranslator --> Argos
    
    Ollama --> OllamaClient
    Ollama --> OllamaHost
    Ollama --> OllamaModel
    Ollama --> OllamaOptions
    
    Xinference --> XinferenceClient
    Xinference --> XinferenceHost
    Xinference --> XinferenceModel
    Xinference --> XinferenceOptions
    
    Argos --> ArgosPackage
    Argos --> ArgosTranslate
    Argos --> ArgosLanguages
```

**Sources:** [pdf2zh/translator.py:296-884](), [docs/ADVANCED.md:62-63]()

---

## Ollama Integration

### Overview

The `OllamaTranslator` class [pdf2zh/translator.py:296-346]() integrates with Ollama, a popular tool for running large language models locally. Ollama manages model downloads, loading, and inference with a simple server interface.

### Configuration

The translator accepts two primary environment variables [pdf2zh/translator.py:307-308]():

| Variable | Default | Description |
|----------|---------|-------------|
| `OLLAMA_HOST` | `http://127.0.0.1:11434` | Ollama server endpoint |
| `OLLAMA_MODEL` | `gemma2` | Model identifier to use for translation |

Configuration can be set via environment variables, the `config.json` file via `ConfigManager` [pdf2zh/config.py:1-60](), or passed directly during initialization [pdf2zh/translator.py:62-80]().

### Setup Steps

1. **Install Ollama**: Follow instructions at [Ollama](https://github.com/ollama/ollama).
2. **Pull a model**: `ollama pull gemma2`.
3. **Configure PDFMathTranslate**:
   ```bash
   pdf2zh document.pdf -s ollama
   ```

### Translation Flow

The following sequence describes the interaction between the translator class and the Ollama server.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant OT as "OllamaTranslator [pdf2zh/translator.py]"
    participant Cache as "TranslationCache [pdf2zh/cache.py]"
    participant Client as "ollama.Client"
    participant Server as "Ollama Server"
    
    App->>OT: translate(text) [pdf2zh/translator.py:89]
    OT->>Cache: get(text) [pdf2zh/cache.py:81]
    alt Cache Hit
        Cache-->>OT: cached_translation
        OT-->>App: cached_translation
    else Cache Miss
        OT->>OT: prompt(text) [pdf2zh/translator.py:112]
        OT->>Client: chat(model, messages, options) [pdf2zh/translator.py:330]
        Client->>Server: POST /api/chat
        Server-->>Client: response
        Client-->>OT: response.message.content
        OT->>OT: _remove_cot_content(content) [pdf2zh/translator.py:338]
        OT->>Cache: set(text, translation) [pdf2zh/cache.py:91]
        OT-->>App: translation
    end
```

### Implementation Details

*   **Temperature Configuration**: The translator sets `temperature=0` to ensure deterministic output, preventing random sampling from breaking formula markers [pdf2zh/translator.py:319-320]().
*   **Dynamic Token Limits**: The `num_predict` parameter is dynamically adjusted based on input length [pdf2zh/translator.py:327-328]().
*   **Chain-of-Thought Filtering**: The `_remove_cot_content` method removes `<thought>` tags or similar markers that some models insert [pdf2zh/translator.py:338-345]().

**Sources:** [pdf2zh/translator.py:296-346](), [docs/ADVANCED.md:62](), [pdf2zh/cache.py:81-91]()

---

## Xinference Integration

### Overview

The `XinferenceTranslator` class [pdf2zh/translator.py:348-397]() integrates with Xinference, an open-source model serving framework. It supports model parallelism and efficient resource management.

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `XINFERENCE_HOST` | `http://127.0.0.1:9997` | Xinference server endpoint |
| `XINFERENCE_MODEL` | `gemma-2-it` | Model UID or semicolon-separated fallback list |

### Multi-Model Fallback

Xinference translator supports specifying multiple models separated by semicolons. If one model fails, the translator automatically tries the next [pdf2zh/translator.py:371-372]():

```python
for model in self.model.split(";"):
    try:
        xf_model = self.client.get_model(model)
        # ... perform translation
```

### Implementation Details

*   **Response Length Validation**: Xinference translator validates response length to detect truncation [pdf2zh/translator.py:391-392]().
*   **Prompt Merging**: Messages are merged into a single user message for compatibility with specific Xinference model types [pdf2zh/translator.py:375-382]().

**Sources:** [pdf2zh/translator.py:348-397](), [docs/ADVANCED.md:63]()

---

## Argos Translate

### Overview

The `ArgosTranslator` class [pdf2zh/translator.py:834-884]() provides completely offline neural machine translation using the Argos Translate library. It downloads language pairs on-demand and requires no server.

### Language Package Management

Argos Translate automatically manages package installation during initialization [pdf2zh/translator.py:848-866]():

```python
def __init__(self, lang_in, lang_out, model, ignore_cache=False, **kwargs):
    # ...
    import argostranslate.package
    argostranslate.package.update_package_index()
    available_packages = argostranslate.package.get_available_packages()
    # ... finds and installs package
```

### Implementation Details

Argos Translate overrides the `translate()` method rather than `do_translate()` because it does not use the standard prompt-based LLM workflow [pdf2zh/translator.py:868-883]().

**Sources:** [pdf2zh/translator.py:834-884]()

---

## Configuration Management

All local services read configuration from environment variables via `set_envs()` [pdf2zh/translator.py:62-80]().

### Configuration Flow

```mermaid
graph TB
    DefaultEnvs["Class.envs [pdf2zh/translator.py:41]"]
    ConfigFile["ConfigManager [pdf2zh/config.py]"]
    EnvVars["Environment Variables [os.environ]"]
    DirectPass["envs parameter [pdf2zh/translator.py:62]"]
    
    SetEnvs["set_envs() [pdf2zh/translator.py:62]"]
    
    FinalEnvs["self.envs"]
    
    Translator["Translator Instance"]
    
    DefaultEnvs --> SetEnvs
    ConfigFile --> SetEnvs
    EnvVars --> SetEnvs
    DirectPass --> SetEnvs
    
    SetEnvs --> FinalEnvs
    FinalEnvs --> Translator
    
    SetEnvs -.->|"needUpdate=True"| ConfigFile
```

**Sources:** [pdf2zh/translator.py:62-80](), [pdf2zh/config.py:1-60]()

---

## Performance Considerations

### Threading

Local services can bottleneck translation speed. Adjust thread count based on model capacity via the `-t` flag [docs/ADVANCED.md:11]().

```bash
# Single thread for large models to avoid OOM
pdf2zh document.pdf -s ollama -m llama3.1:70b -t 1
```

### Caching

The `TranslationCache` [pdf2zh/cache.py:1-60]() is enabled by default to avoid redundant local inference. Cache keys include the service name, model, and language parameters [pdf2zh/translator.py:53-60]().

**Sources:** [pdf2zh/translator.py:53-60](), [pdf2zh/cache.py:1-60](), [docs/ADVANCED.md:11,16]()

---

# Page: Custom Prompts

# Custom Prompts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



This document explains the custom prompt system for Large Language Model (LLM)-based translation services in PDFMathTranslate. Custom prompts allow users to fine-tune how LLM services interpret and translate text from PDF documents.

---

## Overview

Custom prompts enable users to control the translation behavior of LLM-based services by providing instructions that supplement or replace the default translation prompt. This is particularly useful for domain-specific terminology, specialized formatting, and preserving specific notation conventions like LaTeX formulas.

In the codebase, the ability to use custom prompts is controlled by the `CustomPrompt` boolean flag in the `BaseTranslator` class and its subclasses [pdf2zh/translator.py:43]().

---

## Supported Services

The following translation services support custom prompts. Each service implementation sets `CustomPrompt = True` to indicate compatibility with the template system.

| Service | Base Class | File Reference |
|---------|------------|----------------|
| Ollama | `OllamaTranslator` | [pdf2zh/translator.py:303]() |
| Xinference | `XinferenceTranslator` | [pdf2zh/translator.py:355]() |
| OpenAI | `OpenAITranslator` | [pdf2zh/translator.py:407]() |
| Azure OpenAI | `AzureOpenAITranslator` | [pdf2zh/translator.py:476]() |
| ModelScope | `ModelScopeTranslator` | [pdf2zh/translator.py:524]() |
| Zhipu | `ZhipuTranslator` | [pdf2zh/translator.py:561]() |
| Silicon | `SiliconTranslator` | [pdf2zh/translator.py:606]() |
| 302.AI | `X302AITranslator` | [pdf2zh/translator.py:635]() |
| Gemini | `GeminiTranslator` | [pdf2zh/translator.py:664]() |
| DeepSeek | `DeepseekTranslator` | [pdf2zh/translator.py:947]() |
| Groq | `GroqTranslator` | [pdf2zh/translator.py:920]() |
| Grok | `GrokTranslator` | [pdf2zh/translator.py:893]() |

Services like Google, Bing, and DeepL do **not** support custom prompts as they utilize fixed translation APIs [pdf2zh/translator.py:166-220]().

**Sources**: [pdf2zh/translator.py:43](), [pdf2zh/translator.py:303-1018]()

---

## Prompt Template System

### Template Syntax
Custom prompts use Python's `string.Template` class [pdf2zh/translator.py:8](). The `BaseTranslator.prompt()` method performs a `safe_substitute()` to inject context into the template [pdf2zh/translator.py:119-125]().

### Available Variables
| Variable | Description | Source |
|----------|-------------|--------|
| `${lang_in}` | Source language (e.g., 'en') | [pdf2zh/translator.py:121]() |
| `${lang_out}` | Target language (e.g., 'zh') | [pdf2zh/translator.py:122]() |
| `${text}` | The actual text block extracted from the PDF | [pdf2zh/translator.py:123]() |

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how a user-provided prompt file is transformed into a request for an LLM API.

**Prompt Transformation Pipeline**
```mermaid
graph TD
    UserPrompt["'prompt.txt' (Natural Language)"]
    CLI["CLI --prompt flag"]
    TemplateObj["string.Template"]
    BaseTrans["BaseTranslator.prompt()"]
    SubMap["Substitution Map: lang_in, lang_out, text"]
    LLMRequest["LLM API Request (JSON)"]

    UserPrompt --> CLI
    CLI --> TemplateObj
    TemplateObj --> BaseTrans
    SubMap --> BaseTrans
    BaseTrans --> LLMRequest
```
**Sources**: [pdf2zh/translator.py:112-127](), [docs/ADVANCED.md:146-165]()

---

## Default Prompt

When no custom prompt is provided, the system falls back to a hardcoded prompt optimized for scientific documents. This prompt specifically instructs the model to preserve formula placeholders.

```text
You are a professional, authentic machine translation engine. 
Only Output the translated text, do not include any other text.

Translate the following markdown source text to ${self.lang_out}. 
Keep the formula notation {v*} unchanged. 
Output translation directly without any additional text.

Source Text: {text}

Translated Text:
```

**Sources**: [pdf2zh/translator.py:133-149]()

---

## Implementation Details

### The `prompt()` Method
The `prompt()` method in `BaseTranslator` is responsible for generating the message list for the LLM. It returns a list of dictionaries, typically with the role "user" [pdf2zh/translator.py:113-118]().

### Cache Integration
Custom prompts are considered part of the translation context. To ensure that changing a prompt results in a new translation (rather than hitting an old cache), the system adds the generated prompt to the cache impact parameters [pdf2zh/translator.py:81-88]().

**Cache Impact Logic**
```mermaid
graph LR
    subgraph "TranslationCache"
        Key["Cache Key Generation"]
    end
    
    PromptText["Generated Prompt Content"]
    ModelName["Model Name"]
    LangPair["Lang In/Out"]
    
    PromptText --> Key
    ModelName --> Key
    LangPair --> Key
```
**Sources**: [pdf2zh/translator.py:81-88](), [pdf2zh/translator.py:431]()

### Chain-of-Thought (CoT) Filtering
For models that output reasoning (like DeepSeek R1 or OpenAI o1), the codebase includes a regex filter to remove `` blocks before returning the final translation to the PDF reconstruction engine [pdf2zh/translator.py:339-345]().

**Sources**: [pdf2zh/translator.py:432-434](), [pdf2zh/translator.py:455]()

---

## Usage Examples

### Command Line Interface
To use a custom prompt, save your template to a file (e.g., `my_prompt.txt`) and use the `--prompt` flag:

```bash
pdf2zh paper.pdf --service openai --prompt my_prompt.txt
```

### Example: Medical Specialization
```text
You are a medical researcher. Translate this text from ${lang_in} to ${lang_out}.
Maintain the formal tone of a Lancet publication.
Do not translate terms in curly braces {v*}.

Text: ${text}
Translation:
```

**Sources**: [docs/ADVANCED.md:146-165]()

---

## Configuration Flag: CustomPrompt

In the implementation of new translators, the `CustomPrompt` flag serves as a toggle. If a translator does not support custom templates (e.g., due to a fixed schema in the provider's API), this flag remains `False` [pdf2zh/translator.py:43](). For LLM-based providers, it is set to `True` to enable the logic in `do_translate` that calls `self.prompt(text, self.prompttext)` [pdf2zh/translator.py:452]().

**Sources**: [pdf2zh/translator.py:407-456]()

---

# Page: PDF Processing Pipeline

# PDF Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)

</details>



## Purpose and Scope

This document describes the complete PDF processing pipeline in PDFMathTranslate, covering the journey of a PDF document from initial parsing through layout detection, content classification, translation, and final reconstruction. This page provides an overview of the entire pipeline and its five main stages.

For detailed information about translation service integration, see [Translation Services](#4). For information about configuration options, see [Advanced Configuration](#6). For the alternative BabelDOC pipeline implementation, see [BabelDOC Backend](#5.5).

## Pipeline Overview

The PDF processing pipeline is implemented primarily in three core modules working together: the high-level orchestration layer, the conversion layer, and the interpretation layer.

```mermaid
graph TB
    subgraph Input["Input Stage"]
        PDFFile["PDF File/Stream"]
        URLDownload["URL Download<br/>(requests)"]
    end
    
    subgraph Stage1["Stage 1: Document Loading"]
        PyMuPDFLoad["Document(stream)<br/>PyMuPDF"]
        FontInjection["Font Injection<br/>insert_font()"]
        XrefSetup["XRef Setup<br/>get_new_xref()"]
    end
    
    subgraph Stage2["Stage 2: Layout Analysis"]
        PageRender["get_pixmap()<br/>PyMuPDF"]
        ONNXModel["OnnxModel.predict()<br/>DocLayout-YOLO"]
        LayoutMatrix["Layout Classification Matrix<br/>np.ndarray[h,w]"]
    end
    
    subgraph Stage3["Stage 3: Content Parsing"]
        PDFParser["PDFParser<br/>pdfminer"]
        PDFPageCreate["PDFPage.create_pages()"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>process_page()"]
        PDFConverterEx["PDFConverterEx<br/>receive_layout()"]
    end
    
    subgraph Stage4["Stage 4: Content Classification"]
        CharLoop["LTChar iteration<br/>vflag() check"]
        ParagraphStack["sstk/pstk<br/>Paragraph stacks"]
        FormulaStack["vstk/var<br/>Formula stacks"]
    end
    
    subgraph Stage5["Stage 5: Translation"]
        ThreadPool["ThreadPoolExecutor<br/>max_workers=thread"]
        TranslatorWorker["worker(s)<br/>@retry decorator"]
        BaseTranslator["BaseTranslator.translate()"]
        Cache["TranslationCache<br/>SQLite"]
    end
    
    subgraph Stage6["Stage 6: Reconstruction"]
        OpGeneration["gen_op_txt()<br/>gen_op_line()"]
        StreamUpdate["update_stream()<br/>PyMuPDF"]
        FontSubset["subset_fonts()"]
        OutputGen["write() -> bytes"]
    end
    
    subgraph Output["Output Stage"]
        MonoPDF["Mono PDF<br/>(translated only)"]
        DualPDF["Dual PDF<br/>(interleaved pages)"]
    end
    
    PDFFile --> PyMuPDFLoad
    URLDownload --> PyMuPDFLoad
    PyMuPDFLoad --> FontInjection
    FontInjection --> XrefSetup
    XrefSetup --> PageRender
    
    PageRender --> ONNXModel
    ONNXModel --> LayoutMatrix
    
    LayoutMatrix --> PDFParser
    PDFParser --> PDFPageCreate
    PDFPageCreate --> PDFPageInterpreterEx
    PDFPageInterpreterEx --> PDFConverterEx
    
    PDFConverterEx --> CharLoop
    CharLoop --> ParagraphStack
    CharLoop --> FormulaStack
    
    ParagraphStack --> ThreadPool
    ThreadPool --> TranslatorWorker
    TranslatorWorker --> BaseTranslator
    BaseTranslator --> Cache
    Cache --> ThreadPool
    
    ThreadPool --> OpGeneration
    OpGeneration --> StreamUpdate
    StreamUpdate --> FontSubset
    FontSubset --> OutputGen
    
    OutputGen --> MonoPDF
    OutputGen --> DualPDF
```

**Sources**: [pdf2zh/high_level.py:171-250](), [pdf2zh/converter.py:49-528](), [pdf2zh/pdfinterp.py:1-48]()

## Entry Points

The pipeline has two primary entry points:

| Function | Location | Purpose | Return Type |
|----------|----------|---------|-------------|
| `translate()` | [pdf2zh/high_level.py:302-397]() | High-level file-based translation | `list[tuple[str, str]]` (paths to mono/dual PDFs) |
| `translate_stream()` | [pdf2zh/high_level.py:171-250]() | Low-level stream-based translation | `tuple[bytes, bytes]` (mono/dual PDF bytes) |

The `translate()` function handles file I/O, URL downloading, and optional PDF/A conversion, while `translate_stream()` performs the core translation pipeline on in-memory byte streams.

**Sources**: [pdf2zh/high_level.py:171-397]()

## Stage 1: Document Loading and Font Preparation

The first stage loads the PDF document and prepares it for translation by injecting necessary fonts into the document structure.

```mermaid
graph LR
    subgraph FontSelection["Font Selection"]
        LangOut["lang_out parameter"]
        LangMap["LANG_NAME_MAP<br/>noto_list mapping"]
        FontPath["download_remote_fonts()"]
    end
    
    subgraph FontTypes["Font Types"]
        Tiro["'tiro'<br/>(built-in Latin)"]
        NotoFont["NOTO_NAME='noto'<br/>(multilingual)"]
        SourceHan["SourceHanSerif<br/>(CJK languages)"]
        GoNoto["GoNotoKurrent<br/>(other languages)"]
    end
    
    subgraph DocPrep["Document Preparation"]
        LoadOriginal["Document(stream=stream)<br/>doc_en"]
        CloneDoc["doc_en.save(stream)<br/>Document(stream=stream)<br/>doc_zh"]
        InsertFonts["page.insert_font()<br/>for each font"]
        FontID["font_id dict<br/>xref mapping"]
        InjectXref["xref_get_key()<br/>font resource injection"]
    end
    
    LangOut --> LangMap
    LangMap --> FontPath
    FontPath --> NotoFont
    FontPath --> SourceHan
    FontPath --> GoNoto
    
    NotoFont --> InsertFonts
    SourceHan --> InsertFonts
    GoNoto --> InsertFonts
    Tiro --> InsertFonts
    
    LoadOriginal --> CloneDoc
    CloneDoc --> InsertFonts
    InsertFonts --> FontID
    FontID --> InjectXref
```

The font selection logic maps target languages to appropriate font files. For details, see [Font Management](#6.2).

The font injection process ([pdf2zh/high_level.py:202-227]()) iterates through all XRefs in the document and injects font references into the `/Font` resource dictionary, ensuring fonts are available for later text rendering.

**Sources**: [pdf2zh/high_level.py:189-227](), [pdf2zh/high_level.py:400-425]()

## Stage 2: Layout Detection and Analysis

This stage uses a YOLO-based neural network to detect document layout regions and classify them into translatable and non-translatable areas. For details, see [PDF Parsing and Layout Analysis](#5.1).

The layout detection process ([pdf2zh/high_level.py:130-159]()) generates a 2D classification matrix where each pixel is labeled:

- **0**: Preserve regions (formulas, figures, tables)
- **1**: Background/unused
- **2+**: Translatable text regions (numbered sequentially)

The layout matrix is stored in the `layout` dictionary and later consulted during content classification to determine whether each character should be translated or preserved.

**Sources**: [pdf2zh/high_level.py:130-159]()

## Stage 3: Content Parsing and Interpretation

The parsing stage extends Pdfminer.six's architecture with custom interpreter and converter classes that extract enhanced character-level information.

```mermaid
graph TB
    subgraph InterpreterLayer["Interpreter Layer"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>(pdfinterp.py)"]
        ProcessPage["process_page()"]
        ObjPatch["obj_patch dict<br/>(xref -> ops mapping)"]
    end
    
    subgraph ConverterLayer["Converter Layer"]
        PDFConverterEx["PDFConverterEx<br/>(converter.py:49-116)"]
        ReceiveLayout["receive_layout()<br/>returns ops string"]
        BeginPage["begin_page()<br/>LTPage creation"]
        RenderChar["render_char()<br/>LTChar enhancement"]
    end
    
    subgraph EnhancedData["Enhanced Character Data"]
        LTCharBase["LTChar<br/>(pdfminer base)"]
        CIDField["item.cid<br/>(character ID)"]
        FontField["item.font<br/>(font object)"]
    end
    
    subgraph ContentStreams["Content Streams"]
        OriginalStream["Original page content"]
        NewXref["page.page_xref<br/>(new xref for translated)"]
        UpdateStream["doc_zh.update_stream()"]
    end
    
    ProcessPage --> PDFConverterEx
    PDFConverterEx --> BeginPage
    BeginPage --> RenderChar
    RenderChar --> LTCharBase
    
    RenderChar --> CIDField
    RenderChar --> FontField
    
    RenderChar --> ReceiveLayout
    ReceiveLayout --> ObjPatch
    ObjPatch --> NewXref
    NewXref --> UpdateStream
```

### Key Modifications to Pdfminer

The `PDFConverterEx` class ([pdf2zh/converter.py:49-116]()) extends `PDFConverter` with several critical modifications:

1. **Character Enhancement** ([pdf2zh/converter.py:82-116]()): The `render_char()` method injects two additional fields into each `LTChar` object:
   - `item.cid`: The character's CID (Character ID) from the font encoding
   - `item.font`: Reference to the font object for later font matching

2. **Layout Return** ([pdf2zh/converter.py:64-80]()): Both `end_page()` and `end_figure()` methods return the processed layout, enabling the converter to both parse and render in a single pass.

3. **Page XRef Injection** ([pdf2zh/high_level.py:161-165]()): A new XRef is created for each page to hold translated content streams, keeping original and translated content separate.

**Sources**: [pdf2zh/converter.py:49-116](), [pdf2zh/pdfinterp.py:1-48](), [pdf2zh/high_level.py:110-168]()

## Stage 4: Content Classification and Extraction

The most complex stage processes the parsed layout to classify content into translatable text segments and preserved formula segments. For details, see [Content Classification](#5.2).

```mermaid
graph TB
    subgraph MainLoop["Character Iteration Loop"]
        ChildIter["for child in ltpage:<br/>LTChar/LTLine/LTFigure"]
        ReadLayout["cls = layout[cy, cx]"]
        VFlag["vflag(font, char)<br/>formula detection"]
    end
    
    subgraph TextStacks["Text/Paragraph Stacks"]
        SStack["sstk: list[str]<br/>(paragraph text)"]
        PStack["pstk: list[Paragraph]<br/>(paragraph attributes)"]
        ParagraphObj["Paragraph(y,x,x0,x1,<br/>y0,y1,size,brk)"]
    end
    
    subgraph FormulaStacks["Formula Stacks"]
        VStack["vstk: list[LTChar]<br/>(current formula chars)"]
        VLStack["vlstk: list[LTLine]<br/>(current formula lines)"]
        Var["var: list[list[LTChar]]<br/>(all formulas)"]
        VarL["varl: list[list[LTLine]]<br/>(all formula lines)"]
        VarF["varf: list[float]<br/>(vertical offsets)"]
    end
    
    subgraph Classification["Classification Logic"]
        ClsCheck["cls == 0<br/>(preserve region)"]
        SubscriptCheck["child.size < pstk[-1].size * 0.79<br/>(subscript)"]
        VFlagCheck["vflag() == True<br/>(formula font)"]
        VerticalCheck["matrix[0]==0 && matrix[3]==0<br/>(vertical text)"]
        BracketCheck["vbkt counter<br/>(bracket groups)"]
    end
    
    subgraph Output["Segmented Output"]
        TextSegments["Text segments:<br/>'hello world {v0} text'"]
        FormulaPlaceholders["{vN} placeholders"]
        FormulaData["Formula char arrays<br/>var[N]"]
    end
    
    ChildIter --> ReadLayout
    ReadLayout --> ClsCheck
    ChildIter --> VFlag
    VFlag --> VFlagCheck
    
    ClsCheck --> Classification
    SubscriptCheck --> Classification
    VFlagCheck --> Classification
    VerticalCheck --> Classification
    BracketCheck --> Classification
    
    Classification -->|Text| SStack
    Classification -->|Text| PStack
    PStack --> ParagraphObj
    
    Classification -->|Formula| VStack
    Classification -->|Formula| VLStack
    VStack --> Var
    VLStack --> VarL
    
    SStack --> TextSegments
    TextSegments --> FormulaPlaceholders
    Var --> FormulaData
```

### Formula Detection Logic

The `vflag()` function ([pdf2zh/converter.py:191-224]()) implements multi-criteria formula detection based on font patterns and Unicode categories.

### Paragraph Assembly

The paragraph assembly logic ([pdf2zh/converter.py:282-315]()) tracks boundaries, font properties, and line wrap status to ensure structural integrity during translation.

**Sources**: [pdf2zh/converter.py:170-341]()

## Stage 5: Multi-threaded Translation

Once text is segmented, the translation stage dispatches segments to the configured translation service using concurrent execution. For details, see [Translation Engine](#5.3).

```mermaid
graph LR
    subgraph InputQueue["Input Queue"]
        SStack["sstk: list[str]<br/>(text segments)"]
        EmptyCheck["Empty/formula check"]
    end
    
    subgraph ThreadPool["ThreadPoolExecutor"]
        MaxWorkers["max_workers=thread"]
        MapExecution["executor.map(worker, sstk)"]
        WorkerFunc["worker(s: str)<br/>@retry(wait_fixed=1)"]
    end
    
    subgraph Translation["Translation Layer"]
        TranslatorCall["translator.translate(s)"]
        CacheCheck["TranslationCache<br/>SQLite lookup"]
        APICall["Service API call<br/>(BaseTranslator impl)"]
        CacheStore["Cache.set(key, value)"]
    end
    
    subgraph ErrorHandling["Error Handling"]
        RetryDecorator["@retry decorator<br/>tenacity"]
        ExceptionLog["log.exception()"]
        Reraise["raise e"]
    end
    
    subgraph OutputQueue["Output Queue"]
        News["news: list[str]<br/>(translated segments)"]
    end
    
    SStack --> EmptyCheck
    EmptyCheck -->|skip| News
    EmptyCheck -->|translate| MapExecution
    MapExecution --> WorkerFunc
    
    WorkerFunc --> TranslatorCall
    TranslatorCall --> CacheCheck
    CacheCheck -->|miss| APICall
    CacheCheck -->|hit| News
    APICall --> CacheStore
    CacheStore --> News
    
    WorkerFunc --> RetryDecorator
    RetryDecorator --> ExceptionLog
    ExceptionLog --> Reraise
```

The `worker()` function ([pdf2zh/converter.py:347-363]()) implements translation with automatic retry using the `@retry` decorator from `tenacity`.

**Sources**: [pdf2zh/converter.py:344-363]()

## Stage 6: Document Reconstruction

The final stage reassembles the translated document, preserving layout while replacing text content with translations. For details, see [Document Reconstruction](#5.4).

```mermaid
graph TB
    subgraph InputData["Input Data"]
        News["news: list[str]<br/>(translations)"]
        PStack["pstk: list[Paragraph]<br/>(layout info)"]
        Var["var: list[list[LTChar]]<br/>(formulas)"]
        VarL["varl: list[list[LTLine]]<br/>(formula lines)"]
        VarF["varf: list[float]<br/>(offsets)"]
    end
    
    subgraph Rendering["Rendering Loop"]
        SegmentIter["for id, new in enumerate(news)"]
        CharIter["for ptr in range(len(new))"]
        VyRegex["re.match(r'{v(\\d+)}')<br/>formula placeholder"]
    end
    
    subgraph FontSelection["Font Selection"]
        TiroCheck["fontmap['tiro'].to_unichr(ord(ch))<br/>Latin font"]
        NotoFallback["self.noto_name<br/>universal fallback"]
        AdvCalc["adv = font.char_lengths()<br/>character width"]
    end
    
    subgraph OpGeneration["Operation Generation"]
        GenOpTxt["gen_op_txt(font,size,x,y,rtxt)<br/>text operator"]
        GenOpLine["gen_op_line(x,y,xlen,ylen,lw)<br/>line operator"]
        RawString["raw_string(fcur,cstk)<br/>hex encoding"]
    end
    
    subgraph LineWrapping["Line Wrapping"]
        BoundaryCheck["x + adv > x1 + 0.1*size"]
        LineHeight["LANG_LINEHEIGHT_MAP<br/>language-specific"]
        HeightAdjust["while (lidx+1)*size*lh > height<br/>line_height -= 0.05"]
        LidxIncrement["lidx += 1"]
    end
    
    subgraph Output["PDF Operations"]
        OpsList["ops_list: list[str]"]
        BTPair["'BT ... ET'<br/>text block"]
        UpdateStream["doc_zh.update_stream(xref, ops)"]
    end
    
    News --> SegmentIter
    PStack --> SegmentIter
    SegmentIter --> CharIter
    CharIter --> VyRegex
    
    CharIter --> TiroCheck
    TiroCheck --> NotoFallback
    NotoFallback --> AdvCalc
    
    VyRegex -->|formula| Var
    VyRegex -->|formula| VarL
    Var --> GenOpTxt
    VarL --> GenOpLine
    
    CharIter -->|text| GenOpTxt
    GenOpTxt --> RawString
    RawString --> OpsList
    GenOpLine --> OpsList
    
    AdvCalc --> BoundaryCheck
    BoundaryCheck --> LineHeight
    LineHeight --> HeightAdjust
    HeightAdjust --> LidxIncrement
    
    OpsList --> BTPair
    BTPair --> UpdateStream
```

The reconstruction logic generates standard PDF content stream operators ([pdf2zh/converter.py:384-388]()) and adjusts line height dynamically to fit translated text ([pdf2zh/converter.py:514-515]()).

**Sources**: [pdf2zh/converter.py:366-528]()

## Integration with Translation Services

The `TranslateConverter` constructor ([pdf2zh/converter.py:133-169]()) dynamically instantiates the appropriate translator based on the service parameter. This enables seamless switching between 24+ translation service implementations.

**Sources**: [pdf2zh/converter.py:133-169]()

## Output Generation

After all pages are processed, the pipeline generates two output variants:

1. **Monolingual PDF** ([pdf2zh/high_level.py:248]()): Contains only translated content.
2. **Bilingual PDF** ([pdf2zh/high_level.py:241-249]()): Interleaves original and translated pages.

Optional font subsetting ([pdf2zh/high_level.py:244-246]()) reduces file size by removing unused glyphs from embedded fonts.

**Sources**: [pdf2zh/high_level.py:241-250]()

---

# Page: PDF Parsing and Layout Analysis

# PDF Parsing and Layout Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/backend.py](pdf2zh/backend.py)
- [pdf2zh/doclayout.py](pdf2zh/doclayout.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)
- [pdf2zh/pdfinterp.py](pdf2zh/pdfinterp.py)

</details>



## Purpose and Scope

This document describes how PDFMathTranslate parses PDF documents and analyzes their layout structure. This includes the extraction of content from PDF files using `pdfminer.six` and the AI-powered detection of document layout elements using the **DocLayout-YOLO** ONNX model. 

For information about how extracted content is classified into text, formulas, figures, and tables, see [Content Classification](#5.2). For details on the translation execution process, see [Translation Engine](#5.3).

## Overview

PDF parsing and layout analysis in PDFMathTranslate operates in two parallel streams that are then integrated:

1. **Content Stream Parsing**: Uses `pdfminer.six` to parse PDF content streams and extract individual characters, fonts, and positioning information.
2. **Visual Layout Detection**: Uses an ONNX-based YOLO model to analyze page images and identify document structure elements (text blocks, formulas, figures, tables).

These two streams are merged to create a comprehensive understanding of both the low-level content and high-level structure of the document.

### System Entity Mapping

The following diagram maps high-level concepts to specific code entities and data flow paths.

```mermaid
flowchart TB
    subgraph Input["PDF Input"]
        PDFFile["PDF Document"]
    end
    
    subgraph ParsingPath["Content Stream Path (pdfminer)"]
        PDFParser["PDFParser<br/>pdfminer.pdfparser"]
        PDFDocument["PDFDocument<br/>pdfminer.pdfdocument"]
        PDFPage["PDFPage<br/>pdfminer.pdfpage"]
        PDFResourceManager["PDFResourceManager<br/>pdfminer.pdfinterp"]
        TranslateConverter["TranslateConverter<br/>[pdf2zh/converter.py]"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>[pdf2zh/pdfinterp.py]"]
    end
    
    subgraph VisualPath["Visual Layout Path (AI)"]
        PyMuPDF["PyMuPDF fitz.Document"]
        GetPixmap["page.get_pixmap()"]
        NumpyImage["NumPy Image Array<br/>RGB pixels"]
        OnnxModel["OnnxModel<br/>[pdf2zh/doclayout.py]"]
        YoloResult["YoloResult<br/>[pdf2zh/doclayout.py]"]
    end
    
    subgraph Integration["Layout Integration"]
        LayoutMask["layout dict (box array)<br/>[pdf2zh/high_level.py]"]
        CharacterLookup["receive_layout lookup<br/>[pdf2zh/converter.py]"]
    end
    
    PDFFile --> PDFParser
    PDFFile --> PyMuPDF
    
    PDFParser --> PDFDocument
    PDFDocument --> PDFPage
    PDFPage --> PDFResourceManager
    PDFResourceManager --> TranslateConverter
    TranslateConverter --> PDFPageInterpreterEx
    
    PyMuPDF --> GetPixmap
    GetPixmap --> NumpyImage
    NumpyImage --> OnnxModel
    OnnxModel --> YoloResult
    
    YoloResult --> LayoutMask
    PDFPageInterpreterEx --> CharacterLookup
    LayoutMask --> CharacterLookup
```
**Sources**: [pdf2zh/high_level.py:90-166](), [pdf2zh/converter.py:129-315](), [pdf2zh/pdfinterp.py:51-65]()

## PDF Content Stream Parsing

### PDFPageInterpreterEx Class

The `PDFPageInterpreterEx` class extends `pdfminer.pdfinterp.PDFPageInterpreter` to provide specialized handling for resources and vector graphics during translation.

| Method | Purpose | Key Behavior |
|--------|---------|--------------|
| `init_resources` | Initialize fonts/XObjects | Overrides font IDs and fixes `descent` to 0 [pdf2zh/pdfinterp.py:67-100]() |
| `do_S` | Stroke path | Filters non-formula lines; only black horizontal lines are painted [pdf2zh/pdfinterp.py:112-136]() |
| `do_f`/`do_F`/`do_B` | Fill/Stroke paths | Overridden to ignore non-formula filling operations [pdf2zh/pdfinterp.py:139-160]() |
| `do_Do` | Invoke XObject | Sets `obj_patch` for the XObject resource [pdf2zh/pdfinterp.py:196-206]() |

**Sources**: [pdf2zh/pdfinterp.py:51-206]()

### TranslateConverter Class

The `TranslateConverter` (inheriting from `PDFConverter`) is the primary engine for receiving layout events. It captures fine-grained character data that standard converters discard.

- **`render_char`**: Injects `cid` (original character code) and `font` object into `LTChar` items [pdf2zh/converter.py:210-226]().
- **`receive_layout`**: The core integration point where `LTPage` elements are mapped to the AI-generated `layout` mask [pdf2zh/converter.py:228-246]().

**Sources**: [pdf2zh/converter.py:129-226]()

## AI-Powered Layout Detection

### OnnxModel and Backend Selection

The `OnnxModel` class manages the **DocLayout-YOLO** model. It supports multiple hardware backends via ONNX Runtime `ExecutionProviders`.

**Backend Selection Logic**:
- **CPU**: `CPUExecutionProvider` [pdf2zh/doclayout.py:24]()
- **CUDA**: `CUDAExecutionProvider` (NVIDIA GPUs) [pdf2zh/doclayout.py:25]()
- **DML**: `DmlExecutionProvider` (DirectML for Windows/AMD/Intel) [pdf2zh/doclayout.py:26]()

The backend can be set globally using `set_backend(name)` [pdf2zh/doclayout.py:32-39]().

### Inference Workflow

The layout detection process follows a strict image processing pipeline to prepare PDF pages for the YOLO model.

```mermaid
sequenceDiagram
    participant HL as translate_patch
    participant OM as OnnxModel
    participant ORT as ONNX Runtime
    
    HL->>HL: Get page Pixmap via PyMuPDF
    HL->>OM: predict(image, imgsz)
    OM->>OM: resize_and_pad_image()
    Note right of OM: Scale to imgsz, align to stride
    OM->>OM: Normalize (float32 / 255.0)
    OM->>ORT: InferenceSession.run()
    ORT-->>OM: Raw predictions
    OM->>OM: postprocess (NMS)
    OM->>OM: scale_boxes (back to original size)
    OM-->>HL: YoloResult (boxes, names)
```
**Sources**: [pdf2zh/doclayout.py:89-234](), [pdf2zh/high_level.py:130-134]()

### Layout Mask Generation

In `translate_patch`, the system converts `YoloResult` into a spatial lookup mask (`box` array). This mask uses a two-pass approach to prioritize "abandon" regions (formulas, figures, tables) over text.

1. **Pass 1 (Text)**: Marks potential text regions with IDs `i + 2` [pdf2zh/high_level.py:139-148]().
2. **Pass 2 (Formulas/Figures)**: Overwrites regions belonging to `vcls` (`abandon`, `figure`, `table`, `isolate_formula`, `formula_caption`) with class `0` [pdf2zh/high_level.py:149-158]().

The resulting `box` array is stored in the `layout` dictionary keyed by `pageno` [pdf2zh/high_level.py:159]().

**Sources**: [pdf2zh/high_level.py:134-159]()

## Integration: Character-to-Layout Mapping

During `TranslateConverter.receive_layout`, every `LTChar` is checked against the spatial mask.

```python
# pdf2zh/converter.py:242-246
layout = self.layout[ltpage.pageid]
h, w = layout.shape
cx, cy = np.clip(int(child.x0), 0, w - 1), np.clip(int(child.y0), 0, h - 1)
cls = layout[cy, cx]
```

### Classification Logic
- **`cls == 0`**: The character is inside a region identified by YOLO as a formula, figure, or table. It is treated as a formula component (`cur_v = True`) [pdf2zh/converter.py:247-248]().
- **`cls >= 2`**: The character belongs to a specific text block. If the `cls` matches the previous character's `xt_cls`, they are grouped into the same paragraph [pdf2zh/converter.py:280-281]().
- **Font-based Fallback**: Even if YOLO identifies text, the system checks `vflag(font, char)` to see if font patterns indicate a formula (e.g., mathematical symbols) [pdf2zh/converter.py:249]().

**Sources**: [pdf2zh/converter.py:228-315]()

## Data Structures

### YoloResult and YoloBox
Helper classes in `pdf2zh/doclayout.py` wrap raw ONNX output:
- **`YoloBox`**: Contains `xyxy` coordinates, `conf` (confidence), and `cls` (class index) [pdf2zh/doclayout.py:80-86]().
- **`YoloResult`**: A collection of `YoloBox` objects sorted by confidence [pdf2zh/doclayout.py:71-77]().

### Paragraph Class
Used by `TranslateConverter` to track text blocks:
- **`x0, y0, x1, y1`**: Bounding box of the paragraph [pdf2zh/converter.py:121-124]().
- **`size`**: Average font size [pdf2zh/converter.py:125]().
- **`brk`**: Boolean indicating if the paragraph contains a hard line break [pdf2zh/converter.py:128]().

**Sources**: [pdf2zh/converter.py:118-128](), [pdf2zh/doclayout.py:71-86]()

## Performance and Backends

### Backend Selection
The system automatically detects available ONNX providers. Users can force a backend via the CLI or API, which updates `_preferred_backend` [pdf2zh/doclayout.py:29-39]().

### Optimized Models
On CPU-only backends, `OnnxModel` attempts to load or create an optimized version of the graph (`.optimized`) to improve inference speed [pdf2zh/doclayout.py:115-120]().

**Sources**: [pdf2zh/doclayout.py:101-126]()

---

# Page: Content Classification

# Content Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/backend.py](pdf2zh/backend.py)
- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/doclayout.py](pdf2zh/doclayout.py)

</details>



## Purpose and Scope

This document describes how PDFMathTranslate classifies PDF content into different categories during the translation pipeline. The classification stage determines which content should be translated as text, preserved as mathematical formulas, or passed through unchanged (figures, tables). This is a critical step that occurs after [PDF Parsing and Layout Analysis]() and before [Translation Engine]() execution.

For information about the broader PDF processing workflow, see [PDF Processing Pipeline]().

---

## Overview

Content classification operates on the parsed PDF structure to categorize each element as one of:

- **Text** - Natural language content that requires translation.
- **Math Formulas** - Mathematical expressions that must be preserved with precise positioning.
- **Figures/Images** - Visual content passed through unchanged.
- **Tables** - Structured data treated as layout elements.
- **Lines** - Graphical elements (often part of formulas or document structure).

The classification process combines two complementary approaches:
1. **AI-based layout detection** - `DocLayout-YOLO` ONNX model provides semantic understanding of document regions.
2. **Font pattern matching** - Heuristics identify mathematical symbols and special characters.

### Data Flow and Classification Engine

The `TranslateConverter.receive_layout` method serves as the primary engine for content classification, iterating through layout items and populating specialized stacks.

```mermaid
flowchart TB
    subgraph Input["Input Space: LTPage & Layout"]
        LTPage["LTPage Object<br/>(pdfminer.layout)"]
        LayoutArray["self.layout[pageid]<br/>(numpy.ndarray)"]
    end
    
    subgraph ClassificationEngine["Code Entity: TranslateConverter.receive_layout()"]
        Iterator["Iterate over LTPage children"]
        LTCharCheck{"Is child<br/>LTChar?"}
        LTLineCheck{"Is child<br/>LTLine?"}
        LTFigureCheck{"Is child<br/>LTFigure?"}
        
        LayoutLookup["Get cls from layout[cy,cx]"]
        FontCheck["vflag() font pattern check"]
        SizeCheck["Check font size for subscripts"]
        BracketCheck["Track bracket groups"]
        
        Classifier{"Classify<br/>Content"}
        
        TextPath["Text Content"]
        FormulaPath["Formula Content"]
        LinePath["Line Element"]
        FigurePath["Figure Element"]
    end
    
    subgraph Output["Code Entity: Stacks & Groups"]
        SSTK["sstk: list[str]<br/>(Paragraph text)"]
        PSTK["pstk: list[Paragraph]<br/>(Properties)"]
        VAR["var: list[list[LTChar]]<br/>(Formulas)"]
        VARL["varl: list[list[LTLine]]<br/>(Formula Lines)"]
        LSTK["lstk: list[LTLine]<br/>(Global Lines)"]
    end
    
    LTPage --> Iterator
    LayoutArray --> LayoutLookup
    
    Iterator --> LTCharCheck
    Iterator --> LTLineCheck
    Iterator --> LTFigureCheck
    
    LTCharCheck -->|Yes| LayoutLookup
    LayoutLookup --> FontCheck
    FontCheck --> SizeCheck
    SizeCheck --> BracketCheck
    BracketCheck --> Classifier
    
    LTLineCheck -->|Yes| LinePath
    LTFigureCheck -->|Yes| FigurePath
    
    Classifier -->|Text| TextPath
    Classifier -->|Formula| FormulaPath
    
    TextPath --> SSTK
    TextPath --> PSTK
    FormulaPath --> VAR
    FormulaPath --> VARL
    LinePath --> LSTK
    LinePath --> VARL
    FigurePath --> Output
```

**Sources:** [pdf2zh/converter.py:170-189](), [pdf2zh/converter.py:228-342]()

---

## Classification Categories

### Text Blocks

Text content represents natural language that requires translation. The system constructs paragraphs by tracking:
- **Continuity**: Characters with the same layout class (`cls`) belong to the same paragraph [pdf2zh/converter.py:283-291]().
- **Spacing**: Horizontal gaps trigger space insertion; negative gaps indicate line wraps [pdf2zh/converter.py:293-299]().
- **Font size**: Dynamic adjustment for drop caps and size variations.

Text is accumulated in `sstk` (string stack) with corresponding `pstk` (paragraph properties) entries tracking position and boundaries.

### Math Formulas

Mathematical formulas are preserved character-by-character with exact positioning. The system handles:
- **Inline formulas**: Embedded within text paragraphs, marked as `{v0}`, `{v1}`, etc [pdf2zh/converter.py:311-318]().
- **Display formulas**: Standalone equation blocks with absolute positioning.
- **Sub/superscripts**: Detected via font size ratios (<0.79 of base text) [pdf2zh/converter.py:241-246]().
- **Formula components**: Characters, symbols, and connecting lines.

Formula characters are stored in `var` (formula character groups) with associated lines in `varl`.

### Figures and Tables

`LTFigure` objects are passed through the classification stage via `receive_layout` [pdf2zh/converter.py:80](). Layout detection may mark figure regions with `cls=0` (preserve regions), which is used to protect content from translation.

### Lines

Lines (`LTLine`) are classified as either:
- **Formula lines**: Part of mathematical notation (fraction bars, root symbols, etc.) - stored in `varl` [pdf2zh/converter.py:326-328]().
- **Global lines**: Document structure elements (borders, underlines) - stored in `lstk` [pdf2zh/converter.py:323-324]().

**Sources:** [pdf2zh/converter.py:119-129](), [pdf2zh/converter.py:170-188](), [pdf2zh/converter.py:323-328]()

---

## Layout Detection Integration

### Layout Array Structure

The layout detection results from DocLayout-YOLO are stored in `self.layout`, a dictionary mapping page IDs to 2D NumPy arrays [pdf2zh/converter.py:231-232]().

```python
layout = self.layout[ltpage.pageid]  # Get layout for current page
h, w = layout.shape                   # Height and width in pixels
```

### Class Lookup

For each character, the system performs a pixel-based lookup [pdf2zh/converter.py:235-236]():

```python
cx, cy = np.clip(int(child.x0), 0, w - 1), np.clip(int(child.y0), 0, h - 1)
cls = layout[cy, cx]
```

**Special handling:**
- Bullet points (`•`) are forced to `cls=0` to prevent translation [pdf2zh/converter.py:238-240]().
- Coordinates are clamped to array bounds to avoid index errors.

**Sources:** [pdf2zh/converter.py:231-240](), [pdf2zh/doclayout.py:71-87]()

---

## Formula Detection Logic

The `vflag()` function implements multi-criteria formula detection based on font names and Unicode categories.

```mermaid
flowchart TD
    Start["Code Entity: vflag(font, char)"]
    
    CIDCheck{"Is char<br/>(cid:...)?"}
    CustomFont{"Custom vfont<br/>pattern set?"}
    MatchVFont{"Matches<br/>vfont regex?"}
    DefaultFont{"Matches default<br/>LaTeX fonts?"}
    
    CustomChar{"Custom vchar<br/>pattern set?"}
    MatchVChar{"Matches<br/>vchar regex?"}
    DefaultChar{"Unicode category<br/>in math/symbol set?"}
    GreekCheck{"Is Greek<br/>letter?"}
    
    ReturnTrue["Return True<br/>(Formula)"]
    ReturnFalse["Return False<br/>(Text)"]
    
    Start --> CIDCheck
    CIDCheck -->|Yes| ReturnTrue
    CIDCheck -->|No| CustomFont
    
    CustomFont -->|Yes| MatchVFont
    CustomFont -->|No| DefaultFont
    
    MatchVFont -->|Yes| ReturnTrue
    MatchVFont -->|No| CustomChar
    DefaultFont -->|Yes| ReturnTrue
    DefaultFont -->|No| CustomChar
    
    CustomChar -->|Yes| MatchVChar
    CustomChar -->|No| DefaultChar
    
    MatchVChar -->|Yes| ReturnTrue
    MatchVChar -->|No| ReturnFalse
    
    DefaultChar -->|Yes| ReturnTrue
    DefaultChar -->|No| GreekCheck
    
    GreekCheck -->|Yes| ReturnTrue
    GreekCheck -->|No| ReturnFalse
```

### Font Pattern Matching

**Default LaTeX font patterns** [pdf2zh/converter.py:205-209]():
Matches Computer Modern (excluding CMR), MathScript, TeX, Monospace, and specific "Math" or "Sym" suffixes.

### Character Properties

**Default character classification** [pdf2zh/converter.py:214-224]():
Identifies Unicode categories `Lm` (Letter Modifier), `Mn` (Non-spacing Mark), `Sk` (Symbol Modifier), `Sm` (Math Symbol), and Greek letter ranges.

**Sources:** [pdf2zh/converter.py:191-226]()

---

## Data Structures

### Paragraph Stack (`sstk`, `pstk`)

The paragraph stacks maintain synchronized text content and metadata.

| Stack | Type | Contents |
|-------|------|----------|
| `sstk` | `list[str]` | Paragraph text with `{vN}` formula markers |
| `pstk` | `list[Paragraph]` | Position, bounds, size, line break flags |

**Paragraph class definition** [pdf2zh/converter.py:119-129]():
Stores `y`, `x`, `x0`, `x1`, `y0`, `y1`, `size`, and `brk`.

### Formula Stacks

Formula content is stored across multiple synchronized stacks [pdf2zh/converter.py:175-183]():

| Stack | Type | Contents |
|-------|------|----------|
| `vstk` | `list[LTChar]` | Current formula character group (temp) |
| `vlstk` | `list[LTLine]` | Current formula line group (temp) |
| `var` | `list[list[LTChar]]` | All formula character groups |
| `varl` | `list[list[LTLine]]` | All formula line groups |
| `vlen` | `list[float]` | Formula widths |

**Sources:** [pdf2zh/converter.py:119-129](), [pdf2zh/converter.py:170-188]()

---

## Classification Algorithm

### Formula End Detection Logic

A formula is finalized when the current character is no longer classified as formula content, a paragraph boundary is crossed, or a significant horizontal gap (line wrap) is detected [pdf2zh/converter.py:301-318]().

```python
if (
    not cur_v                        # Current char is not formula
    or cls != xt_cls                 # Paragraph boundary crossed
    or (sstk[-1] != "" and abs(child.x0 - xt.x0) > vmax)  # Line wrap in text
):
    if vstk:  # Formula was active
        # Save formula
        sstk[-1] += f"{{v{len(var)}}}"
        var.append(vstk)
        varl.append(vlstk)
        varf.append(vfix)
        vstk = []
        vlstk = []
        vfix = 0
```

### Vertical Offset Correction

To maintain alignment, the system calculates `vfix` based on the vertical coordinate difference between formula characters and adjacent text characters [pdf2zh/converter.py:266-272](), [pdf2zh/converter.py:301-307]().

**Sources:** [pdf2zh/converter.py:228-342]()

---

# Page: Translation Engine

# Translation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/cache.py](pdf2zh/cache.py)
- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)
- [test/test_cache.py](test/test_cache.py)
- [test/test_translator.py](test/test_translator.py)

</details>



The Translation Engine is the core component responsible for executing text translation during PDF processing. It orchestrates multi-threaded translation requests, manages caching to avoid redundant API calls, handles service-specific API interactions, and implements error recovery strategies. This system sits between the content extraction stage (see [5.2]()) and document reconstruction stage (see [5.4]()) in the PDF processing pipeline.

For information about configuring translation services and API keys, see [4.1](). For details on the translation cache database, see [6.3]().

## Architecture Overview

The Translation Engine implements a layered architecture with clear separation between orchestration, caching, and service integration:

```mermaid
graph TB
    subgraph "Orchestration Layer"
        TranslateConverter["TranslateConverter<br/>(pdf2zh/converter.py:132-534)"]
        WorkerPool["ThreadPoolExecutor<br/>worker() function<br/>(converter.py:347-363)"]
    end
    
    subgraph "Abstraction Layer"
        BaseTranslator["BaseTranslator<br/>(pdf2zh/translator.py:39-165)"]
        translate_method["translate() method<br/>(translator.py:89-102)"]
        do_translate_method["do_translate() method<br/>(translator.py:104-110)"]
    end
    
    subgraph "Cache Layer"
        TranslationCache["TranslationCache<br/>(pdf2zh/cache.py:31-91)"]
        SQLiteDB["SQLite Database<br/>~/.cache/pdf2zh/cache.v1.db"]
    end
    
    subgraph "Service Layer"
        GoogleTranslator["GoogleTranslator<br/>(translator.py:166-193)"]
        OpenAITranslator["OpenAITranslator<br/>(translator.py:398-466)"]
        OllamaTranslator["OllamaTranslator<br/>(translator.py:295-345)"]
        DeepLTranslator["DeepLTranslator<br/>(translator.py:238-258)"]
        Others["20+ other translators"]
    end
    
    TranslateConverter -->|"creates"| BaseTranslator
    TranslateConverter -->|"spawns threads"| WorkerPool
    WorkerPool -->|"calls"| translate_method
    
    BaseTranslator -->|"implements"| translate_method
    translate_method -->|"checks cache"| TranslationCache
    translate_method -->|"calls"| do_translate_method
    
    TranslationCache -->|"reads/writes"| SQLiteDB
    
    do_translate_method -->|"overridden by"| GoogleTranslator
    do_translate_method -->|"overridden by"| OpenAITranslator
    do_translate_method -->|"overridden by"| OllamaTranslator
    do_translate_method -->|"overridden by"| DeepLTranslator
    do_translate_method -->|"overridden by"| Others
```

**Sources**: [pdf2zh/converter.py:132-534](), [pdf2zh/translator.py:39-165](), [pdf2zh/cache.py:31-91]()

## Translation Flow

The complete translation flow involves multiple stages from text extraction to cached translation results:

```mermaid
sequenceDiagram
    participant Conv as TranslateConverter
    participant Pool as ThreadPoolExecutor
    participant Worker as worker()
    participant Base as BaseTranslator
    participant Cache as TranslationCache
    participant Service as Concrete Translator
    participant DB as SQLite DB
    
    Conv->>Conv: Parse PDF & extract text blocks
    Conv->>Conv: Build sstk[] text array
    Note over Conv: converter.py:345
    
    Conv->>Pool: executor.map(worker, sstk)
    Note over Conv,Pool: converter.py:360-363
    
    loop For each text block
        Pool->>Worker: worker(text)
        
        alt Empty or formula-only
            Worker-->>Pool: Return unchanged
            Note over Worker: converter.py:349
        else Normal text
            Worker->>Base: translator.translate(text)
            Note over Worker: converter.py:352
            
            Base->>Base: Check ignore_cache flag
            Note over Base: translator.py:95
            
            alt Cache not ignored
                Base->>Cache: cache.get(text)
                Note over Base,Cache: translator.py:96-98
                
                Cache->>DB: Query with engine+params+text
                Note over Cache,DB: cache.py:73-79
                
                alt Cache hit
                    DB-->>Cache: Return cached translation
                    Cache-->>Base: Return translation
                    Base-->>Worker: Return translation
                else Cache miss
                    Cache-->>Base: Return None
                    Base->>Service: do_translate(text)
                    Note over Base,Service: translator.py:100
                    
                    Service->>Service: Make API call
                    Service-->>Base: Return translation
                    
                    Base->>Cache: cache.set(text, translation)
                    Note over Base,Cache: translator.py:101
                    
                    Cache->>DB: Insert/update record
                    Note over Cache,DB: cache.py:81-90
                    
                    Base-->>Worker: Return translation
                end
            else Cache ignored
                Base->>Service: do_translate(text)
                Service-->>Base: Return translation
                Base-->>Worker: Return translation
            end
            
            Worker-->>Pool: Return translation
        end
    end
    
    Pool-->>Conv: Return translations list
    Conv->>Conv: Reconstruct PDF with translations
```

**Sources**: [pdf2zh/converter.py:347-363](), [pdf2zh/translator.py:89-102](), [pdf2zh/cache.py:73-90]()

## BaseTranslator Interface

The `BaseTranslator` abstract class defines the translation interface that all service implementations must follow:

```mermaid
classDiagram
    class BaseTranslator {
        +str name
        +dict envs
        +dict lang_map
        +bool CustomPrompt
        +str lang_in
        +str lang_out
        +str model
        +bool ignore_cache
        +TranslationCache cache
        
        +__init__(lang_in, lang_out, model, ignore_cache)
        +set_envs(envs) void
        +add_cache_impact_parameters(k, v) void
        +translate(text, ignore_cache) str
        +do_translate(text)* str
        +prompt(text, prompt_template) list
        +get_formular_placeholder(id) str
        +get_rich_text_left_placeholder(id) str
        +get_rich_text_right_placeholder(id) str
    }
    
    class GoogleTranslator {
        +str name = "google"
        +Session session
        +str endpoint
        +do_translate(text) str
    }
    
    class OpenAITranslator {
        +str name = "openai"
        +bool CustomPrompt = True
        +OpenAI client
        +dict options
        +Template prompttext
        +Regex think_filter_regex
        +do_translate(text) str
    }
    
    class OllamaTranslator {
        +str name = "ollama"
        +bool CustomPrompt = True
        +Client client
        +dict options
        +Template prompt_template
        +do_translate(text) str
        +_remove_cot_content(content)$ str
    }
    
    class DeepLTranslator {
        +str name = "deepl"
        +Translator client
        +do_translate(text) str
    }
    
    BaseTranslator <|-- GoogleTranslator
    BaseTranslator <|-- OpenAITranslator
    BaseTranslator <|-- OllamaTranslator
    BaseTranslator <|-- DeepLTranslator
    
    note for BaseTranslator "Abstract base class\nDefines translation interface\nManages cache integration"
    note for GoogleTranslator "Free service\nNo authentication"
    note for OpenAITranslator "Supports custom prompts\nRetry logic for rate limits\nRemoves thinking tags"
    note for OllamaTranslator "Local LLM integration\nRemoves chain-of-thought"
```

The `translate()` method [pdf2zh/translator.py:89-102]() serves as the public interface and implements the caching logic:

1. Check `ignore_cache` flag (line 95)
2. Query cache for existing translation (lines 96-98)
3. If cache miss, call `do_translate()` (line 100)
4. Store result in cache (line 101)
5. Return translation (line 102)

Each concrete translator must implement `do_translate()` to perform the actual API call or local translation.

**Sources**: [pdf2zh/translator.py:39-165](), [pdf2zh/translator.py:166-258](), [pdf2zh/translator.py:295-466]()

## Cache System

The `TranslationCache` class provides thread-safe caching backed by SQLite:

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Database | `~/.cache/pdf2zh/cache.v1.db` | Persistent storage location [cache.py:97]() |
| Table | `_TranslationCache` [cache.py:12-28]() | Single table with unique constraint |
| Key Components | `translate_engine` + `translate_engine_params` + `original_text` | Composite unique key [cache.py:21-26]() |
| Thread Safety | SQLite WAL mode + busy timeout | Concurrent read/write support [cache.py:103-104]() |
| Conflict Resolution | `ON CONFLICT REPLACE` | Automatic cache updates [cache.py:27]() |

### Cache Key Generation

Cache keys are generated from three components to ensure translation quality variations are cached separately:

```mermaid
graph LR
    subgraph "Cache Key Components"
        Engine["translate_engine<br/>(e.g. 'openai')"]
        Params["translate_engine_params<br/>(JSON-serialized dict)"]
        Text["original_text<br/>(source text)"]
    end
    
    subgraph "Parameters Dictionary"
        LangIn["lang_in: 'en'"]
        LangOut["lang_out: 'zh'"]
        Model["model: 'gpt-4o-mini'"]
        Temperature["temperature: 0"]
        Prompt["prompt: [user prompt]"]
        Custom["...custom parameters"]
    end
    
    Params -->|"contains"| LangIn
    Params -->|"contains"| LangOut
    Params -->|"contains"| Model
    Params -->|"contains"| Temperature
    Params -->|"contains"| Prompt
    Params -->|"contains"| Custom
    
    Engine -->|"combine"| CacheKey["Composite Cache Key"]
    Params -->|"combine"| CacheKey
    Text -->|"combine"| CacheKey
    
    CacheKey -->|"lookup"| SQLiteDB["SQLite Database"]
```

The parameter dictionary is recursively sorted [pdf2zh/cache.py:33-42]() to ensure consistent cache keys regardless of insertion order. This means `{"a": 1, "b": 2}` and `{"b": 2, "a": 1}` produce identical cache keys.

Translators can add parameters that affect translation quality using `add_cache_impact_parameters()` [pdf2zh/translator.py:81-87](), for example:
- Temperature settings [pdf2zh/translator.py:323]()
- Custom prompts [pdf2zh/translator.py:431]()
- Model-specific options

**Sources**: [pdf2zh/cache.py:31-91](), [pdf2zh/translator.py:53-60](), [pdf2zh/translator.py:81-87]()

## Multi-threaded Execution

The `TranslateConverter` implements parallel translation using Python's `ThreadPoolExecutor`:

```mermaid
graph TB
    subgraph "Main Thread"
        ParsePDF["Parse PDF<br/>Extract text blocks"]
        CreateExecutor["ThreadPoolExecutor<br/>(max_workers=thread)"]
        MapTexts["executor.map(worker, sstk)"]
        WaitComplete["Wait for all threads"]
        Reconstruct["Reconstruct PDF<br/>with translations"]
    end
    
    subgraph "Worker Thread Pool"
        Worker1["worker(text1)"]
        Worker2["worker(text2)"]
        Worker3["worker(text3)"]
        WorkerN["worker(textN)"]
    end
    
    subgraph "Each Worker"
        CheckEmpty{"Empty or<br/>formula-only?"}
        CallTranslate["translator.translate(text)"]
        CheckCache["TranslationCache.get()"]
        APICall["do_translate()<br/>Make API call"]
        RetryLogic["@retry decorator<br/>wait_fixed(1)"]
        UpdateCache["TranslationCache.set()"]
    end
    
    ParsePDF --> CreateExecutor
    CreateExecutor --> MapTexts
    MapTexts --> Worker1
    MapTexts --> Worker2
    MapTexts --> Worker3
    MapTexts --> WorkerN
    
    Worker1 --> CheckEmpty
    Worker2 --> CheckEmpty
    Worker3 --> CheckEmpty
    WorkerN --> CheckEmpty
    
    CheckEmpty -->|"Yes"| WaitComplete
    CheckEmpty -->|"No"| CallTranslate
    CallTranslate --> CheckCache
    CheckCache -->|"Miss"| RetryLogic
    RetryLogic --> APICall
    APICall --> UpdateCache
    UpdateCache --> WaitComplete
    CheckCache -->|"Hit"| WaitComplete
    
    WaitComplete --> Reconstruct
```

The thread count is configurable via the `thread` parameter [pdf2zh/converter.py:152](). The default is 0, which typically means single-threaded execution, but users can specify higher values for parallel processing.

### Worker Function Implementation

The `worker()` function [pdf2zh/converter.py:347-359]() handles individual translation requests:

```python
@retry(wait=wait_fixed(1))
def worker(s: str):  # Multi-threaded translation
    if not s.strip() or re.match(r"^\{v\d+\}$", s):  # Skip empty and formulas
        return s
    try:
        new = self.translator.translate(s)
        return new
    except BaseException as e:
        # Log exception and re-raise for retry
        raise e
```

Key behaviors:
- **Formula preservation**: Text matching `{v\d+}` is returned unchanged [pdf2zh/converter.py:349]().
- **Retry logic**: `@retry(wait=wait_fixed(1))` retries failed translations after 1 second [pdf2zh/converter.py:347]().
- **Exception propagation**: All exceptions are logged and re-raised for the retry mechanism.

The `executor.map()` call [pdf2zh/converter.py:360-363]() blocks until all translations complete, returning results in the same order as input texts.

**Sources**: [pdf2zh/converter.py:347-363](), [pdf2zh/converter.py:132-169]()

## Error Handling and Retry Logic

The Translation Engine implements multi-layer error handling:

### Service-Level Retry (OpenAI)

OpenAI translator implements rate limit handling with exponential backoff [pdf2zh/translator.py:436-444]():

```python
@retry(
    retry=retry_if_exception_type(openai.RateLimitError),
    stop=stop_after_attempt(100),
    wait=wait_exponential(multiplier=1, min=1, max=15),
    before_sleep=lambda retry_state: logger.warning(...)
)
def do_translate(self, text) -> str:
    # Make API call
```

This configuration:
- Retries only on `RateLimitError`.
- Maximum 100 attempts.
- Exponential backoff: 1s, 2s, 4s, 8s, up to 15s maximum.
- Logs warning before each retry with attempt number.

### Worker-Level Retry

The worker function retries all exceptions with fixed 1-second intervals [pdf2zh/converter.py:347]():

```python
@retry(wait=wait_fixed(1))
def worker(s: str):
    # Translation logic
```

This catches transient network failures, API timeouts, and other temporary errors.

### Error Response Handling

Different services handle errors differently:

| Translator | Error Strategy | Implementation |
|------------|---------------|----------------|
| Google | Status code check | Returns `"IRREPARABLE TRANSLATION ERROR"` for 400 errors [translator.py:188-189]() |
| Bing | Raise for status | `response.raise_for_status()` [translator.py:234]() |
| Zhipu | Custom error code | Checks error code 1301 for content policy [translator.py:589-593]() |
| Ollama | Remove CoT content | Strips `<think>` tags from response [translator.py:337-344]() |
| OpenAI | Filter thinking | Removes `<think>` blocks via regex [translator.py:432-455]() |

**Sources**: [pdf2zh/translator.py:436-456](), [pdf2zh/converter.py:347-359](), [pdf2zh/translator.py:188-193](), [pdf2zh/translator.py:581-595]()

## Service Selection and Initialization

The `TranslateConverter` constructor initializes the translator based on the `service` parameter [pdf2zh/converter.py:158-167]():

```python
# Parse service string: "ollama:gemma2:9b" -> ["ollama", "gemma2:9b"]
param = service.split(":", 1)
service_name = param[0]
service_model = param[1] if len(param) > 1 else None

# Iterate through available translators and match by name
for translator in [GoogleTranslator, BingTranslator, DeepLTranslator, ...]:
    if service_name == translator.name:
        self.translator = translator(lang_in, lang_out, service_model, 
                                    envs=envs, prompt=prompt, 
                                    ignore_cache=ignore_cache)
```

The service string format supports two patterns:
- **Simple**: `"google"`, `"deepl"`, `"openai"`
- **With model**: `"openai:gpt-4"`, `"ollama:llama2"`, `"zhipu:glm-4-flash"`

Each translator has a class-level `name` attribute that serves as its identifier:

| Translator Class | Name Identifier | Service String Example |
|-----------------|-----------------|----------------------|
| `GoogleTranslator` | `"google"` | `"google"` |
| `OpenAITranslator` | `"openai"` | `"openai:gpt-4o-mini"` |
| `OllamaTranslator` | `"ollama"` | `"ollama:gemma2"` |
| `DeepLTranslator` | `"deepl"` | `"deepl"` |
| `ZhipuTranslator` | `"zhipu"` | `"zhipu:glm-4-flash"` |

**Sources**: [pdf2zh/converter.py:158-167](), [pdf2zh/translator.py:167-168](), [pdf2zh/translator.py:399-401]()

## Custom Prompts for LLM Services

Translators with `CustomPrompt = True` support user-defined prompt templates. The `prompt()` method [pdf2zh/translator.py:112-149]() constructs the chat message:

```mermaid
graph LR
    subgraph "Prompt Construction"
        UserTemplate["User-provided<br/>Template string"]
        DefaultPrompt["Default prompt<br/>template"]
        Variables["Variables:<br/>$lang_in<br/>$lang_out<br/>$text"]
    end
    
    subgraph "Template Processing"
        TryCustom{"Custom<br/>template<br/>provided?"}
        SafeSubstitute["Template.safe_substitute()"]
        UseDefault["Use default prompt"]
    end
    
    subgraph "Output"
        ChatMessage["Chat message array:<br/>[{role: 'user',<br/>content: '...'}]"]
    end
    
    UserTemplate --> TryCustom
    TryCustom -->|"Yes"| SafeSubstitute
    TryCustom -->|"No"| UseDefault
    Variables --> SafeSubstitute
    Variables --> UseDefault
    
    SafeSubstitute --> ChatMessage
    UseDefault --> ChatMessage
```

The default prompt [pdf2zh/translator.py:133-149]() instructs the LLM to:
1. Act as a professional translation engine.
2. Only output translated text.
3. Translate to `${self.lang_out}`.
4. Keep formula notation `{v*}` unchanged.
5. Output translation directly without additional text.

### Custom Prompt Example

Users can provide a Template object with variables:

```python
from string import Template
prompt = Template("""
Translate the following academic text from ${lang_in} to ${lang_out}.
Maintain technical terminology accuracy.
Keep mathematical formulas {v*} unchanged.

Source: ${text}
Translation:
""")

translator = OpenAITranslator(lang_in, lang_out, model, prompt=prompt)
```

The template variables `${lang_in}`, `${lang_out}`, and `${text}` are automatically substituted during translation.

**Sources**: [pdf2zh/translator.py:112-149](), [pdf2zh/translator.py:302](), [pdf2zh/translator.py:406](), [pdf2zh/converter.py:146]()

## Formula Placeholder System

The Translation Engine preserves mathematical formulas using a placeholder system. Translators can customize placeholder format via three methods:

| Method | Purpose | Default Format | OpenAI Format |
|--------|---------|---------------|---------------|
| `get_formular_placeholder(id)` | Complete formula marker | `<b{id}></b{id}>` | `{{v{id}}}` |
| `get_rich_text_left_placeholder(id)` | Opening marker | `<b{id}>` | `{{v{id}}}` |
| `get_rich_text_right_placeholder(id)` | Closing marker | `</b{id}>` | `{{v{id+1}}}` |

For example, a text with formula: `"The equation {v0} shows the relationship"` is sent to the translator, which should preserve the `{v0}` marker unchanged. The LLM is instructed in the prompt to keep these markers intact [pdf2zh/translator.py:141]():

```
"Keep the formula notation {v*} unchanged."
```

OpenAI translator uses a different format `{{v{id}}}` [pdf2zh/translator.py:458-465]() because curly braces are more reliably preserved by LLMs than angle brackets.

**Sources**: [pdf2zh/translator.py:154-164](), [pdf2zh/translator.py:458-465]()

## Translation Statistics and Debugging

When debug logging is enabled, the Translation Engine outputs detailed statistics:

```python
log.debug("\n==========[VSTACK]==========\n")
for id, v in enumerate(var):  # Log each formula
    l = max([vch.x1 for vch in v]) - v[0].x0
    log.debug(f'< {l:.1f} {v[0].x0:.1f} {v[0].y0:.1f} {v[0].cid} '
              f'{v[0].fontname} {len(varl[id])} > v{id} = '
              f'{"".join([ch.get_text() for ch in v])}')

log.debug("\n==========[SSTACK]==========\n")
for id, new in enumerate(news):  # Log each translation
    log.debug(f"< {y} {x} {x0} {x1} {size} {brk} > {sstk[id]} | {new}")
```

These logs show:
- **VSTACK**: Formula components with width, position, character ID, font name, and text content [pdf2zh/converter.py:337-341]().
- **SSTACK**: Translation results with paragraph position, size, break status, original text, and translated text [pdf2zh/converter.py:404]().

**Sources**: [pdf2zh/converter.py:337-341](), [pdf2zh/converter.py:404]()

---

# Page: Document Reconstruction

# Document Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)

</details>



## Purpose and Scope

Document Reconstruction is the final stage of the PDF translation pipeline where translated text is rendered back into the PDF document with accurate positioning, appropriate fonts, and preserved layout. This stage takes the translated paragraph strings from the translation engine and reconstructs them into valid PDF content streams while maintaining the original document's visual structure.

This page covers the mechanics of text positioning, font injection, coordinate transformations, XREF patching, and the generation of both monolingual and bilingual output PDFs.

**Sources:** [pdf2zh/converter.py:366-528](), [pdf2zh/high_level.py:169-250]()

---

## Reconstruction Pipeline Overview

```mermaid
flowchart TD
    subgraph InputData["Input Data"]
        TranslatedText["Translated Paragraphs<br/>(sstk: list[str])"]
        OriginalProps["Original Properties<br/>(pstk: list[Paragraph])"]
        FormulaData["Formula Components<br/>(var, varl, varf, vlen)"]
        LayoutData["Layout Map<br/>(layout: dict)"]
    end
    
    subgraph FontInjection["Font Injection Stage<br/>translate_stream()"]
        FontDownload["download_remote_fonts()<br/>Select font based on lang_out"]
        FontCreate["Font()<br/>Create PyMuPDF Font object"]
        FontInsert["page.insert_font()<br/>Add to each page"]
        FontMap["Build font_id mapping"]
    end
    
    subgraph TextRendering["Text Rendering Engine<br/>receive_layout() Section C"]
        ParseLoop["Parse translated text<br/>character by character"]
        FormulaDetect["Detect {v*} markers"]
        FontSelect["Select font:<br/>tiro (Latin) or noto (other)"]
        BufferManage["Manage text buffer (cstk)"]
        LineBreak["Handle line breaks<br/>when x > x1"]
        GenOps["Generate PDF operators:<br/>gen_op_txt(), gen_op_line()"]
    end
    
    subgraph FormulaRender["Formula Reconstruction"]
        FormulaChars["Render formula characters<br/>from var[vid]"]
        FormulaLines["Render formula lines<br/>from varl[vid]"]
        VerticalFix["Apply vertical offset<br/>from varf[vid]"]
    end
    
    subgraph LayoutAdjust["Layout Preservation"]
        LineHeight["Calculate line_height<br/>per language"]
        MultiLine["Position multi-line text<br/>lidx * size * line_height"]
        CoordTransform["Apply coordinate<br/>transformations (ctm)"]
    end
    
    subgraph Output["Output Generation"]
        StreamUpdate["Update PDF streams<br/>doc_zh.update_stream()"]
        MonoPDF["Monolingual PDF<br/>(translated only)"]
        DualPDF["Bilingual PDF<br/>(interleaved pages)"]
    end
    
    TranslatedText --> TextRendering
    OriginalProps --> TextRendering
    FormulaData --> FormulaRender
    LayoutData --> TextRendering
    
    FontDownload --> FontCreate
    FontCreate --> FontInsert
    FontInsert --> FontMap
    FontMap --> TextRendering
    
    ParseLoop --> FormulaDetect
    ParseLoop --> FontSelect
    FontSelect --> BufferManage
    BufferManage --> LineBreak
    FormulaDetect --> FormulaRender
    
    FormulaChars --> VerticalFix
    FormulaLines --> VerticalFix
    
    LineBreak --> LineHeight
    LineHeight --> MultiLine
    TextRendering --> GenOps
    FormulaRender --> GenOps
    MultiLine --> GenOps
    
    GenOps --> CoordTransform
    CoordTransform --> StreamUpdate
    StreamUpdate --> MonoPDF
    StreamUpdate --> DualPDF
```

**Diagram: Document Reconstruction Pipeline** - This diagram shows the complete flow from translated text and original document properties through font injection, text rendering, formula reconstruction, layout adjustment, and final PDF generation.

**Sources:** [pdf2zh/converter.py:366-528](), [pdf2zh/high_level.py:169-250]()

---

## Font Injection and Management

The font injection process ensures the output PDF has the necessary glyphs to display translated content, especially for non-Latin scripts.

### Font Selection and Injection Flow

```mermaid
graph TD
    subgraph FontProcess["Font Injection Mechanism"]
        Start["translate_stream()"]
        Download["download_remote_fonts(lang_out)<br/>Fetch font assets"]
        InitFont["Font(noto_name, font_path)<br/>PyMuPDF Font object"]
        PageLoop["for page in doc_zh"]
        Insert["page.insert_font(font_name, font_path)"]
        XrefPatch["XREF Patching:<br/>Update Resources/Font keys"]
    end
    
    Start --> Download
    Download --> InitFont
    InitFont --> PageLoop
    PageLoop --> Insert
    Insert --> XrefPatch
```

**Diagram: Font Injection Process** - Illustrates how `translate_stream` downloads language-specific fonts, inserts them into pages, and patches the XREF table to ensure the fonts are available for rendering.

**Sources:** [pdf2zh/high_level.py:191-227]()

### Font Selection Logic

The system maps the output language to specific font files. For CJK languages, it uses Source Han Serif; for others, it uses Noto fonts.

| Target Language | Font File |
| :--- | :--- |
| `zh-cn`, `zh-hans`, `zh` | `SourceHanSerifCN-Regular.ttf` |
| `zh-tw`, `zh-hant` | `SourceHanSerifTW-Regular.ttf` |
| `ja` | `SourceHanSerifJP-Regular.ttf` |
| `ko` | `SourceHanSerifKR-Regular.ttf` |
| `am`, `ar`, `bn`, `bg`, etc. | `GoNotoKurrent-Regular.ttf` |

**Sources:** [pdf2zh/high_level.py:400-425]()

---

## Text Rendering Engine

The `TranslateConverter.receive_layout` method (Section C) is responsible for converting translated strings back into PDF text operators.

### Core Rendering Logic

1.  **Character Buffer**: Characters are accumulated in `cstk` and flushed to an operator when the font changes, a formula is encountered, or a line break is needed [pdf2zh/converter.py:442-452]().
2.  **Font Switching**: The engine switches between `tiro` (for Latin characters) and `noto` (for target language characters) based on character availability [pdf2zh/converter.py:424-431]().
3.  **Hex Encoding**: Characters are converted to hex strings using `raw_string()` based on the font type (CID vs simple) [pdf2zh/converter.py:367-373]().

### PDF Operator Generation

The engine generates raw PDF syntax for text and lines:
- **Text**: `gen_op_txt` creates `/Font Size Tf 1 0 0 1 X Y Tm [ <HEX> ] TJ` [pdf2zh/converter.py:384-385]().
- **Lines**: `gen_op_line` creates graphics state operators (`q`, `cm`, `m`, `l`, `S`, `Q`) to draw formula components [pdf2zh/converter.py:386-388]().

**Sources:** [pdf2zh/converter.py:366-528]()

---

## Layout Preservation and Line Spacing

To preserve the visual structure, the system calculates vertical positioning using a language-specific line height map.

### LANG_LINEHEIGHT_MAP

The `LANG_LINEHEIGHT_MAP` defines the multiplier for the font size to determine the vertical distance between lines for different languages.

| Language | Line Height Multiplier |
| :--- | :--- |
| `zh-cn`, `zh-tw`, `zh` | 1.4 |
| `ja` | 1.1 |
| `ko`, `en` | 1.2 |
| `ar` | 1.0 |
| `ru`, `uk`, `ta` | 0.8 |

**Sources:** [pdf2zh/converter.py:376-380]()

### Dynamic Height Adjustment

If the translated text exceeds the original paragraph's height, the system dynamically reduces the `line_height` (minimum 1.0) to attempt to fit the text within the original layout boundaries [pdf2zh/converter.py:512-515]().

---

## Formula Reconstruction

Formulas are reconstructed by placing original characters (`var`) and lines (`varl`) at new coordinates calculated relative to the translated text.

### Vertical Alignment (vfix)

The system applies a vertical offset (`vfix`) to align formulas with the baseline of the translated text. This offset is calculated during parsing based on the relationship between the formula and surrounding text [pdf2zh/converter.py:266-271](), [pdf2zh/converter.py:301-306]().

**Sources:** [pdf2zh/converter.py:456-484]()

---

## Coordinate Transformations

The reconstruction uses a Coordinate Transformation Matrix (CTM) to handle page rotations and cropbox offsets.

### Page Normalization

`PDFPageInterpreterEx.process_page` calculates the CTM based on `page.rotate` (0, 90, 180, or 270 degrees) and `page.cropbox` to ensure all rendering occurs in a normalized space [pdf2zh/pdfinterp.py:259-267]().

### XREF Patching and Stream Update

1.  **New XREF**: A new XREF is created for each page to store the reconstructed instruction stream [pdf2zh/high_level.py:160-164]().
2.  **Stream Injection**: The `obj_patch` dictionary stores the mapping from XREF to the new content stream [pdf2zh/high_level.py:111-112]().
3.  **Final Update**: `doc_zh.update_stream` writes the encoded operators into the PDF object [pdf2zh/high_level.py:234]().

**Sources:** [pdf2zh/pdfinterp.py:254-279](), [pdf2zh/high_level.py:160-164]()

---

## Output Generation (Mono and Dual)

The pipeline produces two types of output files:

1.  **Monolingual PDF**: Contains only the translated content.
2.  **Bilingual (Dual) PDF**: Interleaves original pages with translated pages.

### Interleaving Logic

```python
doc_en.insert_file(doc_zh)
for id in range(page_count):
    doc_en.move_page(page_count + id, id * 2 + 1)
```

This logic appends the translated document (`doc_zh`) to the original (`doc_en`) and then moves each translated page to follow its corresponding original page [pdf2zh/high_level.py:241-243]().

### Font Subsetting

To minimize file size, the system performs font subsetting before saving, which discards unused glyphs from the embedded fonts [pdf2zh/high_level.py:244-246]().

**Sources:** [pdf2zh/high_level.py:241-250]()

---

# Page: BabelDOC Backend

# BabelDOC Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/gui.py](pdf2zh/gui.py)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



This document describes the BabelDOC backend, an experimental alternative translation pipeline for PDFMathTranslate. BabelDOC provides enhanced PDF compatibility, improved cross-column and cross-page semantic consistency, and handles a broader range of edge cases compared to the standard pipeline.

For information about the standard PDF processing pipeline, see [PDF Processing Pipeline](#5). For general CLI usage, see [Command-Line Interface](#3.1). For translation service configuration, see [Translation Services](#4).

## Purpose and Scope

The BabelDOC backend is a parallel implementation that represents an alternative approach to PDF translation, prioritizing compatibility and semantic coherence. This backend is available as an experimental option in the main repository via the `--babeldoc` flag.

**Sources**: [pdf2zh/pdf2zh.py:183-187](), [pdf2zh/pdf2zh.py:332-463]()

## Architecture Comparison

The following diagram illustrates how the BabelDOC backend integrates into the overall system architecture:

```mermaid
graph TB
    subgraph "User Input"
        CLI["CLI with --babeldoc flag"]
        Args["Command-line Arguments"]
    end
    
    subgraph "Entry Point Selection"
        ParseArgs["parse_args()<br/>pdf2zh.py:214-228"]
        MainFunc["main()<br/>pdf2zh.py:255-330"]
        RouteCheck{"babeldoc flag?"}
    end
    
    subgraph "Standard Pipeline"
        StandardTranslate["translate()<br/>high_level.py"]
    end
    
    subgraph "BabelDOC Pipeline"
        YadtMain["yadt_main()<br/>pdf2zh.py:332-463"]
        YadtInit["yadt_init()<br/>babeldoc"]
        YadtConfig["YadtConfig<br/>babeldoc"]
        YadtTranslate["async_translate()<br/>babeldoc"]
        ProgressHandler["create_progress_handler()<br/>babeldoc"]
    end
    
    subgraph "Shared Components"
        Translators["BaseTranslator Subclasses<br/>GoogleTranslator, OpenAI, etc."]
        FontDownload["download_remote_fonts()"]
        OnnxModel["BABELDOC_MODEL<br/>gui.py:72"]
    end
    
    CLI --> Args
    Args --> ParseArgs
    ParseArgs --> MainFunc
    MainFunc --> RouteCheck
    
    RouteCheck -->|"False"| StandardTranslate
    RouteCheck -->|"True"| YadtMain
    
    YadtMain --> YadtInit
    YadtMain --> FontDownload
    YadtMain --> YadtConfig
    YadtConfig --> YadtTranslate
    YadtTranslate --> ProgressHandler
    
    StandardTranslate --> Translators
    YadtMain --> Translators
    
    YadtMain -.->|"Lazy Loading"| OnnxModel
```

**Sources**: [pdf2zh/pdf2zh.py:255-330](), [pdf2zh/pdf2zh.py:332-463](), [pdf2zh/gui.py:55-72]()

## Key Differences from Standard Pipeline

The BabelDOC backend differs from the standard pipeline in several fundamental ways:

| Aspect | Standard Pipeline | BabelDOC Backend |
|--------|------------------|------------------|
| **Entry Function** | `translate()` in `high_level.py` | `yadt_main()` in `pdf2zh.py:332` |
| **Execution Model** | Synchronous | Asynchronous (`asyncio.run`) |
| **Progress Tracking** | TQDM-based | Event-based streaming progress |
| **Configuration** | Argument dictionary | `YadtConfig` object |
| **Initialization** | Implicit | Explicit `yadt_init()` call |
| **Model Loading** | `ModelInstance` | `_LazyModel` wrapper in GUI |

**Sources**: [pdf2zh/pdf2zh.py:320-329](), [pdf2zh/pdf2zh.py:332-463](), [pdf2zh/gui.py:55-72]()

## Implementation Flow

The following diagram traces the execution flow when BabelDOC backend is invoked:

```mermaid
sequenceDiagram
    participant User
    participant main["main()<br/>pdf2zh.py:255"]
    participant yadt_main["yadt_main()<br/>pdf2zh.py:332"]
    participant yadt_init["yadt_init()<br/>babeldoc"]
    participant Translator["Translator Instance"]
    participant YadtConfig["YadtConfig"]
    participant yadt_translate["async_translate()<br/>babeldoc"]
    participant progress["progress_handler"]
    
    User->>main: pdf2zh --babeldoc example.pdf
    main->>yadt_main: Route to yadt_main()
    
    yadt_main->>yadt_init: Initialize BabelDOC
    
    yadt_main->>Translator: Instantiate via service_map
    
    loop For each file
        yadt_main->>YadtConfig: Create config object
        yadt_main->>yadt_translate: async_translate(config)
        
        loop Translation events
            yadt_translate->>progress: Stream event
            
            alt Event type = finish
                yadt_translate-->>yadt_main: Translation result
                yadt_main->>User: Log result paths
            end
        end
    end
```

**Sources**: [pdf2zh/pdf2zh.py:332-463](), [pdf2zh/gui.py:74-99]()

## Configuration Object

The BabelDOC backend uses a `YadtConfig` object to encapsulate translation parameters. The configuration is constructed in `yadt_main`:

```python
yadt_config = YadtConfig(
    input_file=file,
    font=font_path,
    pages=",".join((str(x) for x in getattr(parsed_args, "raw_pages", []))),
    output_dir=outputdir,
    doc_layout_model=None,
    translator=translator,
    debug=parsed_args.debug,
    lang_in=lang_in,
    lang_out=lang_out,
    no_dual=False,
    no_mono=False,
    qps=parsed_args.thread,
)
```

**Sources**: [pdf2zh/pdf2zh.py:430-443]()

### Field Mappings

| Field | Description | Mapped From |
|-------|-------------|-------------|
| `input_file` | Path to input PDF | `parsed_args.files` |
| `font` | Target language font | `download_remote_fonts()` |
| `pages` | Page range string | `parsed_args.raw_pages` |
| `translator` | Service instance | `service_map` selection |
| `qps` | Queries per second | `parsed_args.thread` |

**Sources**: [pdf2zh/pdf2zh.py:332-443](), [pdf2zh/gui.py:74-99]()

## Lazy Model Loading

To ensure the GUI remains responsive, BabelDOC layout models are loaded lazily via the `_LazyModel` class.

```python
class _LazyModel:
    def __init__(self):
        self._model = None

    def _ensure_loaded(self):
        if self._model is None:
            self._model = OnnxModel.load_available()

    def __getattr__(self, name):
        self._ensure_loaded()
        return getattr(self._model, name)

BABELDOC_MODEL = _LazyModel()
```

This class defers the `OnnxModel.load_available()` call until the first time an attribute of `BABELDOC_MODEL` is accessed.

**Sources**: [pdf2zh/gui.py:55-72]()

## Asynchronous Execution Model

The BabelDOC backend uses Python's `asyncio` for event-driven processing. The main translation coroutine `yadt_translate_coro` handles the event stream:

```python
async def yadt_translate_coro(yadt_config):
    progress_context, progress_handler = create_progress_handler(yadt_config)
    with progress_context:
        async for event in yadt_translate(yadt_config):
            progress_handler(event)
            if event["type"] == "finish":
                result = event["translate_result"]
                # ... log results ...
                break
```

**Sources**: [pdf2zh/pdf2zh.py:445-462]()

### Event Types
*   **progress**: Updates the UI/CLI progress bar.
*   **finish**: Signals completion and provides the `translate_result` containing output paths.
*   **debug**: Provides internal logging information when the `--debug` flag is active.

**Sources**: [pdf2zh/pdf2zh.py:448-460]()

## Command-Line Usage

Enable the BabelDOC backend by adding the `--babeldoc` flag:

```bash
pdf2zh --babeldoc -s openai example.pdf
```

### Supported Flags
*   `-s, --service`: Selects the translator from `service_map`.
*   `-t, --thread`: Mapped to `qps` (Queries Per Second) in BabelDOC.
*   `-p, --pages`: Specifies the page range to process.
*   `--dir`: Enables batch directory processing using `find_all_files_in_directory`.

**Sources**: [pdf2zh/pdf2zh.py:183-187](), [pdf2zh/pdf2zh.py:231-252](), [pdf2zh/pdf2zh.py:333-336]()

---

# Page: Advanced Configuration

# Advanced Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/config.py](pdf2zh/config.py)

</details>



This document provides an overview of PDFMathTranslate's advanced configuration system and customization capabilities. It covers the hierarchy of configuration sources, available settings, and how to customize translation behavior, performance, and output.

For basic usage and getting started with default settings, see [Quick Start Guide](#2.2). For information about configuring specific translation services and their API credentials, see [Service Configuration](#4.1).

## Configuration System Overview

PDFMathTranslate uses a three-tier configuration hierarchy where settings can be specified through multiple sources. The system resolves configuration in the following priority order (highest to lowest):

1.  **Command-line flags** - Runtime options passed directly to `pdf2zh` command.
2.  **Environment variables** - System environment variables (e.g., `OPENAI_API_KEY`).
3.  **Configuration file** - Persistent settings stored in `~/.config/PDFMathTranslate/config.json`.

The `ConfigManager` class handles the persistence and retrieval of these settings, acting as a thread-safe singleton [pdf2zh/config.py:8-20]().

### Configuration Flow Diagram
This diagram associates high-level configuration sources with the internal `ConfigManager` and service components.

```mermaid
graph TB
    subgraph "Natural Language Space (User Input)"
        CLI["CLI Flags<br/>'--service openai'"]
        ENV["Environment Variables<br/>'OPENAI_API_KEY'"]
        FILE["JSON Config File<br/>'config.json'"]
    end
    
    subgraph "Code Entity Space (System Logic)"
        CM["ConfigManager<br/>(pdf2zh/config.py)"]
        REG["KernelRegistry<br/>(pdf2zh/pdf2zh.py)"]
        TRANS["BaseTranslator Subclasses<br/>(pdf2zh/translator.py)"]
    end
    
    CLI --> CM
    ENV --> CM
    FILE --> CM
    
    CM -- "get_translator_by_name()" --> REG
    REG -- "instantiates" --> TRANS
    CM -- "get_env_by_translatername()" --> TRANS
```
**Sources:** [pdf2zh/config.py:8-154](), [docs/ADVANCED.md:208-248]()

### Configuration Categories

| Category | Sub-page | Purpose | Key Symbols |
| :--- | :--- | :--- | :--- |
| **Configuration File** | [Configuration File](#6.1) | Persistent settings storage | `ConfigManager`, `config.json` |
| **Font Management** | [Font Management](#6.2) | Multilingual font handling | `NOTO_FONT_PATH`, `skip-subset-fonts` |
| **Translation Cache** | [Translation Cache](#6.3) | Performance optimization | `TranslationCache`, `cache.v1.db` |
| **Exception Handling** | [Exception Handling](#6.4) | Content preservation rules | `vfont`, `vchar` regex patterns |
| **Performance Tuning** | [Performance Tuning](#6.5) | Speed and resource optimization | `thread`, `pages`, `onnx` |

## Command-Line Configuration Options

The `pdf2zh` command accepts numerous flags to control translation behavior. These options override any settings from environment variables or configuration files.

| Flag | Code Reference | Purpose |
| :--- | :--- | :--- |
| `-p` | `pages` | Page selection (e.g., `1-3,5`) |
| `-li` | `lang_in` | Source language code |
| `-lo` | `lang_out` | Target language code |
| `-s` | `service` | Translation service (e.g., `openai:gpt-4o`) |
| `-t` | `thread` | Parallel translation threads |
| `-f` | `vfont` | Font exception regex (preserves formulas) |
| `-c` | `vchar` | Character exception regex |
| `--compatible` | `compatible` | Enhanced PDF/A compatibility |
| `--ignore-cache` | `ignore_cache` | Force fresh translation |
| `--babeldoc` | `babeldoc` | Use experimental BabelDOC pipeline |

**Sources:** [docs/ADVANCED.md:20-158](), [pdf2zh/pdf2zh.py:202-315]()

## Translation Service Configuration

Translation services require authentication credentials and configuration. The `ConfigManager` provides methods like `get_env_by_translatername` to fetch these from the persistent store or environment [pdf2zh/config.py:155-185]().

### Service Entity Mapping
This diagram bridges service names to their implementation classes and required environment variables.

```mermaid
graph LR
    subgraph "Service Identifiers"
        S_OPENAI["'openai'"]
        S_DEEPL["'deepl'"]
        S_OLLAMA["'ollama'"]
    end

    subgraph "Code Entities (Translators)"
        T_OPENAI["OpenAITranslator<br/>(pdf2zh/translator.py)"]
        T_DEEPL["DeepLTranslator<br/>(pdf2zh/translator.py)"]
        T_OLLAMA["OllamaTranslator<br/>(pdf2zh/translator.py)"]
    end

    subgraph "Required Variables"
        V_OPENAI["OPENAI_API_KEY<br/>OPENAI_MODEL"]
        V_DEEPL["DEEPL_AUTH_KEY"]
        V_OLLAMA["OLLAMA_HOST<br/>OLLAMA_MODEL"]
    end

    S_OPENAI --> T_OPENAI --> V_OPENAI
    S_DEEPL --> T_DEEPL --> V_DEEPL
    S_OLLAMA --> T_OLLAMA --> V_OLLAMA
```
**Sources:** [pdf2zh/translator.py:1-600](), [docs/ADVANCED.md:50-78]()

### Core System Environment Variables

| Variable | Purpose | Default |
| :--- | :--- | :--- |
| `NOTO_FONT_PATH` | Path to custom Noto fonts | Bundled assets |
| `USE_MODELSCOPE` | Enable ModelScope for ONNX downloads | `0` |
| `HF_ENDPOINT` | Hugging Face mirror endpoint | Standard HF URL |

**Sources:** [pdf2zh/config.py:103-107](), [docs/ADVANCED.md:222-245]()

## Detailed Configuration Topics

### 6.1 Configuration File
PDFMathTranslate stores persistent settings in `~/.config/PDFMathTranslate/config.json` [pdf2zh/config.py:28](). The `ConfigManager` singleton manages reading and writing to this file, ensuring that API keys and model selections persist across sessions.
For details, see [Configuration File](#6.1).

### 6.2 Font Management
The system uses Noto fonts and Source Han Serif to support multi-language PDF reconstruction. Users can provide custom font paths via `NOTO_FONT_PATH` or skip font subsetting with `--skip-subset-fonts` to improve compatibility with certain PDF viewers.
For details, see [Font Management](#6.2).

### 6.3 Translation Cache
To reduce costs and improve speed, translations are cached in a SQLite database located at `~/.cache/pdf2zh/cache.v1.db`. The `TranslationCache` class manages these records using the Peewee ORM.
For details, see [Translation Cache](#6.3).

### 6.4 Exception Handling
Users can protect specific content from being translated using regular expressions. The `-f` (`vfont`) flag protects text based on font names (critical for LaTeX formulas), while `-c` (`vchar`) protects specific character sequences.
For details, see [Exception Handling](#6.4).

### 6.5 Performance Tuning
Performance can be optimized by adjusting the `thread` count for parallel API calls, using the `--onnx` flag to specify layout models, or selecting different execution backends (CPU/CUDA) for layout analysis.
For details, see [Performance Tuning](#6.5).

**Sources:** [docs/ADVANCED.md:1-358](), [pdf2zh/config.py:1-205](), [pdf2zh/pdf2zh.py:202-315]()

---

# Page: Configuration File

# Configuration File

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/config.py](pdf2zh/config.py)

</details>



This document describes the configuration file system used by PDFMathTranslate to manage persistent settings, API credentials, and runtime behavior. The configuration file enables centralized management of translation services, default languages, font paths, and UI behavior without requiring environment variables for every setting.

---

## Purpose and Scope

The configuration system in PDFMathTranslate serves three primary purposes:

1.  **Persistent Storage**: Store API credentials, service configurations, and preferences across multiple translation sessions.
2.  **Centralized Management**: Define multiple translator configurations with different models and endpoints in a single file.
3.  **Deployment Configuration**: Control which services are available and how the UI displays credentials for public deployments.

The `ConfigManager` class [pdf2zh/config.py:8-20]() handles all configuration operations, reading from both the configuration file and environment variables with a defined priority order. It is implemented as a thread-safe singleton using an `RLock` [pdf2zh/config.py:10-20]().

**Sources**: [pdf2zh/config.py:8-20](), [docs/ADVANCED.md:208-249]()

---

## File Location and Loading

### Default Location

The configuration file is stored at:
`~/.config/PDFMathTranslate/config.json` [pdf2zh/config.py:28]()

- **Windows**: `C:\Users\<username>\.config\PDFMathTranslate\config.json`
- **Linux/macOS**: `/home/<username>/.config/PDFMathTranslate/config.json`

### Custom Location

You can specify a custom configuration file path using the `custome_config` method in the `ConfigManager` class [pdf2zh/config.py:80-91](). From the CLI, this is typically triggered by the `--config` flag.

```bash
pdf2zh example.pdf --config /path/to/config.json
```

**Sources**: [pdf2zh/config.py:28](), [pdf2zh/config.py:80-91](), [docs/ADVANCED.md:208-218]()

---

## Configuration Loading Flow

The `ConfigManager` ensures thread-safe access and automatic persistence.

### Entity Relationship: ConfigManager

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserEnv["Environment Variables"]
        FileSys["File System Storage"]
        AppCode["Application Logic"]
    end

    subgraph "Code Entity Space"
        CM["ConfigManager Singleton"]
        GetInst["get_instance()"]
        LoadConfig["_load_config()"]
        SaveConfig["_save_config()"]
        GetVal["get(key, default)"]
        SetVal["set(key, value)"]
    end

    UserEnv -.->|"os.environ"| GetVal
    FileSys <-->|"json.load/dump"| LoadConfig
    FileSys <-->|"json.load/dump"| SaveConfig
    AppCode --> GetInst
    GetInst --> CM
    CM --> GetVal
    CM --> SetVal
    GetVal --> LoadConfig
    SetVal --> SaveConfig
```

**Configuration Priority Order** (highest to lowest):
1.  **Environment Variables**: Checked inside `get()` via `os.environ` [pdf2zh/config.py:103-107]().
2.  **Config File**: Loaded from the JSON file into `_config_data` [pdf2zh/config.py:48-52]().
3.  **Default Values**: Provided as arguments to the `get()` method [pdf2zh/config.py:110-113]().

When a value is retrieved via an environment variable or a default value that wasn't in the config file, the `ConfigManager` automatically updates the internal dictionary and saves it back to the file [pdf2zh/config.py:105-113]().

**Sources**: [pdf2zh/config.py:48-52](), [pdf2zh/config.py:94-117](), [docs/ADVANCED.md:247-248]()

---

## Configuration Structure

### Basic Schema

The configuration file uses a JSON format. The `ConfigManager` includes logic to remove circular references before saving to ensure valid JSON [pdf2zh/config.py:54-77]().

```json
{
    "USE_MODELSCOPE": "0",
    "PDF2ZH_LANG_FROM": "English",
    "PDF2ZH_LANG_TO": "Simplified Chinese",
    "NOTO_FONT_PATH": "/app/SourceHanSerifCN-Regular.ttf",
    "ENABLED_SERVICES": ["Google", "OpenAI"],
    "HIDDEN_GRADIO_DETAILS": true,
    "translators": [
        {
            "name": "ollama",
            "envs": {
                "OLLAMA_HOST": "http://127.0.0.1:11434",
                "OLLAMA_MODEL": "gemma2"
            }
        }
    ]
}
```

**Sources**: [pdf2zh/config.py:54-77](), [docs/ADVANCED.md:220-245]()

---

## Configuration Options

### System Settings

| Setting | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `USE_MODELSCOPE` | string | `"0"` | Use ModelScope mirror for models in China [docs/ADVANCED.md:220]() |
| `PDF2ZH_LANG_FROM` | string | `"English"` | Default source language |
| `PDF2ZH_LANG_TO` | string | `"Simplified Chinese"` | Default target language |
| `NOTO_FONT_PATH` | string | Auto | Path to custom Noto font file |
| `PDF2ZH_VFONT` | string | `""` | Regex for custom formula font detection |

### UI and Display Settings

#### ENABLED_SERVICES
Controls the GUI dropdown. If specified, only listed services are shown. The system typically ensures `Google` and `Bing` are available as defaults.

#### HIDDEN_GRADIO_DETAILS
When set to `true`, API keys are masked in the Gradio interface. This is used for public deployments to prevent credential leakage.

**Sources**: [docs/ADVANCED.md:277-319]()

### Translator Configuration Array

The `translators` array allows defining environment variables specific to each service name.

| Field | Type | Description |
| :--- | :--- | :--- |
| `name` | string | Service identifier (e.g., `"openai"`, `"deepl"`) [pdf2zh/config.py:133]() |
| `envs` | object | Key-value pairs of environment variables for the service [pdf2zh/config.py:134]() |

**Sources**: [pdf2zh/config.py:128-153](), [docs/ADVANCED.md:228-243]()

---

## ConfigManager Implementation Details

The `ConfigManager` uses a singleton pattern with double-checked locking to ensure thread safety across the application [pdf2zh/config.py:12-20]().

### Data Flow: Translator Settings

```mermaid
sequenceDiagram
    participant App as Application Logic
    participant CM as ConfigManager
    participant FS as config.json

    App->>CM: get_translator_by_name("openai")
    CM->>CM: _load_config() (if needed)
    FS-->>CM: return JSON data
    CM-->>App: return {"OPENAI_API_KEY": "...", ...}
    
    App->>CM: set_translator_by_name("openai", new_envs)
    CM->>CM: update internal _config_data
    CM->>CM: _save_config()
    CM->>FS: write updated JSON
```

### Key Functions

*   `get_instance()`: Returns the singleton instance [pdf2zh/config.py:13-20]().
*   `get(key, default)`: Retrieves a top-level config value, checking `os.environ` if missing [pdf2zh/config.py:94-117]().
*   `set(key, value)`: Updates a value and triggers a file save [pdf2zh/config.py:120-125]().
*   `get_translator_by_name(name)`: Filters the `translators` list for a specific service's environment variables [pdf2zh/config.py:128-135]().
*   `set_translator_by_name(name, new_translator_envs)`: Updates or appends a translator configuration [pdf2zh/config.py:138-153]().

**Sources**: [pdf2zh/config.py:13-20](), [pdf2zh/config.py:94-153]()

---

## Common Patterns

### Environment Override Behavior

When `ConfigManager.get(key)` is called, it checks:
1.  Internal `_config_data` dictionary.
2.  `os.environ[key]`. If found here, it updates the config file for persistence [pdf2zh/config.py:103-107]().

### Docker Persistence

To persist settings across Docker container restarts, the config directory should be mounted as a volume:

```bash
docker run -v ~/.config/PDFMathTranslate:/root/.config/PDFMathTranslate byaidu/pdf2zh
```

**Sources**: [pdf2zh/config.py:103-107](), [docs/ADVANCED.md:247]()

---

# Page: Font Management

# Font Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)

</details>



## Purpose and Scope

This document explains how PDFMathTranslate manages fonts to enable multilingual translation support in PDF documents. Font management is critical because translated text often requires different fonts than the original document, especially when translating to/from languages with non-Latin scripts (Chinese, Japanese, Korean, Arabic, Thai, etc.).

This page covers font selection, installation, subsetting, and integration. For information about the broader PDF reconstruction process that uses these fonts, see [Document Reconstruction](#5.4). For configuration options related to fonts, see [Configuration File](#6.1).

**Sources**: [pdf2zh/high_level.py:1-426]()

---

## Font Architecture Overview

PDFMathTranslate uses a two-tier font system to support multilingual translations:

```mermaid
graph TB
    subgraph "Font Selection Layer"
        LangOut["lang_out parameter<br/>(target language)"]
        FontMapper["download_remote_fonts()<br/>Language→Font Mapping"]
        FontName["Font Name String"]
    end
    
    subgraph "Font Asset Sources"
        BabelDoc["babeldoc.assets.assets<br/>get_font_and_metadata()"]
        LocalCache["Local Font Cache<br/>NOTO_FONT_PATH"]
        RemoteDownload["Remote Font Download<br/>Hugging Face Hub"]
    end
    
    subgraph "Font Types"
        Noto["GoNotoKurrent-Regular.ttf<br/>Universal Multilingual<br/>57 Languages"]
        SourceHanCN["SourceHanSerifCN-Regular.ttf<br/>Simplified Chinese"]
        SourceHanTW["SourceHanSerifTW-Regular.ttf<br/>Traditional Chinese"]
        SourceHanJP["SourceHanSerifJP-Regular.ttf<br/>Japanese"]
        SourceHanKR["SourceHanSerifKR-Regular.ttf<br/>Korean"]
        Tiro["tiro<br/>PyMuPDF Base Font"]
    end
    
    subgraph "PyMuPDF Integration"
        FontObject["pymupdf.Font<br/>noto_name + font_path"]
        PageInsert["page.insert_font()<br/>font_id generation"]
        XRefUpdate["doc_zh.xref_set_key()<br/>Font Resource Injection"]
    end
    
    subgraph "Optimization"
        SubsetFonts["doc_zh.subset_fonts()<br/>Remove Unused Glyphs"]
    end
    
    LangOut --> FontMapper
    FontMapper --> FontName
    
    FontName --> BabelDoc
    BabelDoc -->|Check| LocalCache
    LocalCache -->|Miss| RemoteDownload
    LocalCache -->|Hit| FontObject
    RemoteDownload --> FontObject
    
    FontMapper --> Noto
    FontMapper --> SourceHanCN
    FontMapper --> SourceHanTW
    FontMapper --> SourceHanJP
    FontMapper --> SourceHanKR
    
    FontObject --> PageInsert
    Tiro --> PageInsert
    PageInsert --> XRefUpdate
    XRefUpdate --> SubsetFonts
    
    style FontMapper fill:#f9f9f9
    style BabelDoc fill:#f9f9f9
    style FontObject fill:#f9f9f9
```

The system maintains a `font_list` containing tuples of `(font_name, font_path)` pairs. The base font "tiro" (PyMuPDF's built-in font) is always included, and language-specific fonts are added based on the target translation language.

**Sources**: [pdf2zh/high_level.py:187-203](), [pdf2zh/high_level.py:400-426]()

---

## Language-to-Font Mapping

The system uses a comprehensive language code mapping to select appropriate fonts:

```mermaid
graph LR
    subgraph "CJK Languages"
        ZH_CN["zh-cn, zh-hans, zh"]
        ZH_TW["zh-tw, zh-hant"]
        JA["ja"]
        KO["ko"]
    end
    
    subgraph "Noto Universal Languages"
        AM["am (Amharic)"]
        AR["ar (Arabic)"]
        BN["bn (Bengali)"]
        BG["bg (Bulgarian)"]
        CHR["chr (Cherokee)"]
        EL["el (Greek)"]
        GU["gu (Gujarati)"]
        IW["iw (Hebrew)"]
        HI["hi (Hindi)"]
        KN["kn (Kannada)"]
        ML["ml (Malayalam)"]
        MR["mr (Marathi)"]
        RU["ru (Russian)"]
        SR["sr (Serbian)"]
        TA["ta (Tamil)"]
        TE["te (Telugu)"]
        TH["th (Thai)"]
        UR["ur (Urdu)"]
        UK["uk (Ukrainian)"]
    end
    
    subgraph "Font Files"
        SourceHanCN["SourceHanSerifCN-Regular.ttf"]
        SourceHanTW["SourceHanSerifTW-Regular.ttf"]
        SourceHanJP["SourceHanSerifJP-Regular.ttf"]
        SourceHanKR["SourceHanSerifKR-Regular.ttf"]
        NotoFont["GoNotoKurrent-Regular.ttf"]
    end
    
    ZH_CN --> SourceHanCN
    ZH_TW --> SourceHanTW
    JA --> SourceHanJP
    KO --> SourceHanKR
    
    AM --> NotoFont
    AR --> NotoFont
    BN --> NotoFont
    BG --> NotoFont
    CHR --> NotoFont
    EL --> NotoFont
    GU --> NotoFont
    IW --> NotoFont
    HI --> NotoFont
    KN --> NotoFont
    ML --> NotoFont
    MR --> NotoFont
    RU --> NotoFont
    SR --> NotoFont
    TA --> NotoFont
    TE --> NotoFont
    TH --> NotoFont
    UR --> NotoFont
    UK --> NotoFont
```

### Mapping Logic

The `LANG_NAME_MAP` dictionary in `download_remote_fonts()` implements this mapping:

| Language Code(s) | Font File | Coverage |
|------------------|-----------|----------|
| `am`, `ar`, `bn`, `bg`, `chr`, `el`, `gu`, `iw`, `hi`, `kn`, `ml`, `mr`, `ru`, `sr`, `ta`, `te`, `th`, `ur`, `uk` | `GoNotoKurrent-Regular.ttf` | Universal multilingual support for 57 languages |
| `zh-cn`, `zh-hans`, `zh` | `SourceHanSerifCN-Regular.ttf` | Simplified Chinese (China) |
| `zh-tw`, `zh-hant` | `SourceHanSerifTW-Regular.ttf` | Traditional Chinese (Taiwan) |
| `ja` | `SourceHanSerifJP-Regular.ttf` | Japanese |
| `ko` | `SourceHanSerifKR-Regular.ttf` | Korean |
| All others | `GoNotoKurrent-Regular.ttf` | Default fallback |

The language code is normalized to lowercase before lookup. If no match is found, the system defaults to `GoNotoKurrent-Regular.ttf`. The system also maintains a `noto_list` specifically for languages supported by the Noto font family.

**Sources**: [pdf2zh/high_level.py:38-58](), [pdf2zh/high_level.py:402-415]()

---

## Font Installation Process

### Font Loading and Insertion

```mermaid
flowchart TB
    Start["translate_stream()<br/>Entry Point"]
    
    subgraph "Step 1: Font List Creation"
        InitList["font_list = [('tiro', None)]"]
        DownloadFont["font_path = download_remote_fonts(lang_out)"]
        CreateFont["noto = Font(noto_name, font_path)"]
        AppendFont["font_list.append((noto_name, font_path))"]
    end
    
    subgraph "Step 2: Document Preparation"
        CreateDoc["doc_zh = Document(stream=stream)"]
        GetPageCount["page_count = doc_zh.page_count"]
    end
    
    subgraph "Step 3: Per-Page Font Insertion"
        IteratePages["for page in doc_zh"]
        IterateFonts["for font in font_list"]
        InsertFont["font_id[font[0]] = page.insert_font(font[0], font[1])"]
    end
    
    subgraph "Step 4: XRef Resource Update"
        XRefLoop["for xref in range(1, xreflen)"]
        GetFontRes["font_res = doc_zh.xref_get_key(xref, 'Font')"]
        CheckIndirect{{"font_res[0] == 'xref'?"}}
        ResolveIndirect["Extract resource_xref_id<br/>font_res = doc_zh.xref_object(xref)"]
        CheckDict{{"font_res[0] == 'dict'?"}}
        SetKey["doc_zh.xref_set_key(xref, target_key, font_id)"]
    end
    
    Start --> InitList
    InitList --> DownloadFont
    DownloadFont --> CreateFont
    CreateFont --> AppendFont
    
    AppendFont --> CreateDoc
    CreateDoc --> GetPageCount
    
    GetPageCount --> IteratePages
    IteratePages --> IterateFonts
    IterateFonts --> InsertFont
    InsertFont -->|Next Font| IterateFonts
    InsertFont -->|Done| XRefLoop
    
    XRefLoop --> GetFontRes
    GetFontRes --> CheckIndirect
    CheckIndirect -->|Yes| ResolveIndirect
    CheckIndirect -->|No| CheckDict
    ResolveIndirect --> CheckDict
    CheckDict -->|Yes| SetKey
    SetKey -->|Next XRef| XRefLoop
    CheckDict -->|No| XRefLoop
    
    style InsertFont fill:#f9f9f9
    style SetKey fill:#f9f9f9
```

### Font Insertion Details

The font installation process operates in four stages:

**Stage 1: Font List Creation** [pdf2zh/high_level.py:189-194]()
- Initializes with "tiro" (PyMuPDF base font with no file path)
- Calls `download_remote_fonts()` to obtain language-specific font path
- Creates a `pymupdf.Font` object with name `noto` (constant `NOTO_NAME`) and the downloaded path
- Appends to `font_list` as tuple `(noto_name, font_path)`

**Stage 2: Document Preparation** [pdf2zh/high_level.py:196-200]()
- Opens the PDF document from byte stream
- Creates a copy `doc_zh` for manipulation
- Determines total page count for iteration

**Stage 3: Per-Page Font Insertion** [pdf2zh/high_level.py:202-205]()
- Iterates through every page in the document
- For each font in `font_list`, calls `page.insert_font(font_name, font_path)`
- Stores returned font object ID in `font_id` dictionary keyed by font name
- This makes the font available for text rendering on that page

**Stage 4: XRef Resource Update** [pdf2zh/high_level.py:206-227]()
- Iterates through all cross-reference (xref) entries in the PDF
- Checks both direct resources (`Resources/Font`) and XObject-based resources
- Handles indirect references by resolving xref pointers
- Injected font references into resource dictionaries using `xref_set_key()`
- Ensures fonts are accessible throughout the document structure

The exception handling (`try/except`) around xref operations is necessary because some xref entries may be invalid or point to deleted objects.

**Sources**: [pdf2zh/high_level.py:189-227]()

---

## Font Resource Resolution

The system handles two types of font resource references in PDF structure:

```mermaid
graph TB
    subgraph "Font Resource Patterns"
        Direct["Direct Reference<br/>xref → Resources/Font → dict"]
        Indirect["Indirect Reference<br/>xref → Resources/Font → xref → dict"]
    end
    
    subgraph "Resolution Algorithm"
        GetKey["doc_zh.xref_get_key(xref, 'Resources/Font')"]
        CheckType{{"font_res[0] == 'xref'?"}}
        ExtractRef["Extract resource_xref_id from<br/>'\\d+ 0 R' pattern"]
        GetObject["font_res = doc_zh.xref_object(resource_xref_id)"]
        UpdatePrefix["target_key_prefix = ''"]
        CheckDict{{"font_res[0] == 'dict'?"}}
        InjectFont["doc_zh.xref_set_key(xref, target_key, font_id)"]
    end
    
    Direct --> GetKey
    Indirect --> GetKey
    
    GetKey --> CheckType
    CheckType -->|Yes, Indirect| ExtractRef
    CheckType -->|No, Direct| CheckDict
    ExtractRef --> GetObject
    GetObject --> UpdatePrefix
    UpdatePrefix --> CheckDict
    CheckDict -->|Yes| InjectFont
    
    style GetKey fill:#f9f9f9
    style GetObject fill:#f9f9f9
    style InjectFont fill:#f9f9f9
```

The `label` iteration (`["Resources/", ""]`) handles both standard resource dictionaries and XObject-based resources. The regex pattern `(\d+) 0 R` extracts the xref ID from indirect references.

**Sources**: [pdf2zh/high_level.py:206-227]()

---

## Font Subsetting Optimization

Font subsetting reduces file size by removing unused glyphs:

### Subsetting Control

The `skip_subset_fonts` parameter [pdf2zh/high_level.py:185]() controls whether subsetting is performed:

```python
# In translate_stream()
if not skip_subset_fonts:
    doc_zh.subset_fonts(fallback=True)
    doc_en.subset_fonts(fallback=True)
```

When subsetting is enabled (`skip_subset_fonts=False`, default):
- `doc_zh.subset_fonts(fallback=True)` removes unused glyphs from the translated PDF [pdf2zh/high_level.py:245]()
- `doc_en.subset_fonts(fallback=True)` removes unused glyphs from the bilingual PDF [pdf2zh/high_level.py:246]()
- The `fallback=True` parameter enables fallback behavior for problematic fonts

### Performance Impact

| Configuration | File Size | Translation Speed | Use Case |
|--------------|-----------|-------------------|----------|
| Subsetting enabled (default) | Smaller (50-80% reduction typical) | Slower (1-3s overhead per document) | Production, distribution, final output |
| Subsetting disabled | Larger (full font embedded) | Faster (no subsetting overhead) | Development, debugging, draft translations |

Subsetting is particularly effective for CJK fonts (SourceHanSerif*) which contain 20,000+ glyphs but typical documents use only a small fraction.

**Sources**: [pdf2zh/high_level.py:244-246]()

---

## Font Download and Caching

### Download Flow

```mermaid
sequenceDiagram
    participant TS as translate_stream()
    participant DRF as download_remote_fonts()
    participant CM as ConfigManager
    participant BD as babeldoc.assets
    participant HF as Hugging Face Hub
    
    TS->>DRF: download_remote_fonts(lang_out)
    DRF->>DRF: Normalize lang to lowercase
    DRF->>DRF: Map lang to font_name via LANG_NAME_MAP
    DRF->>CM: ConfigManager.get('NOTO_FONT_PATH')
    
    alt Docker Environment
        CM-->>DRF: /app/{font_name}
        DRF->>DRF: Check if Path exists
    end
    
    alt Path Does Not Exist
        DRF->>BD: get_font_and_metadata(font_name)
        BD->>HF: Download from Hugging Face Hub
        HF-->>BD: Font file bytes
        BD-->>DRF: (font_path, metadata)
        DRF->>DRF: Convert to posix path string
    end
    
    DRF->>DRF: Log font path
    DRF-->>TS: Return font_path
```

### Configuration Variables

| Environment Variable | Default Value | Purpose |
|---------------------|---------------|---------|
| `NOTO_FONT_PATH` | `/app/{font_name}` (Docker)<br/>`None` (local) | Override font file location |

### BabelDOC Integration

The `get_font_and_metadata()` function from `babeldoc.assets.assets` handles:
- Font file download from Hugging Face Hub
- Local caching to avoid repeated downloads
- Metadata retrieval (font metrics, license info)
- Cross-platform path handling

**Sources**: [pdf2zh/high_level.py:400-426](), [pdf2zh/high_level.py:32]()

---

## Font List Structure

The `font_list` data structure passed through the translation pipeline:

```python
# Structure: List[Tuple[str, Optional[str]]]
font_list = [
    ("tiro", None),                              # PyMuPDF built-in base font
    ("noto", "/path/to/font.ttf")                # Downloaded language-specific font
]

# Example for Chinese (Simplified)
font_list = [
    ("tiro", None),
    ("noto", "/root/.cache/babeldoc/fonts/SourceHanSerifCN-Regular.ttf")
]

# Example for Arabic
font_list = [
    ("tiro", None),
    ("noto", "/root/.cache/babeldoc/fonts/GoNotoKurrent-Regular.ttf")
]
```

The font name "noto" is a constant (`NOTO_NAME`) defined at [pdf2zh/high_level.py:34]().

**Sources**: [pdf2zh/high_level.py:34](), [pdf2zh/high_level.py:189-194]()

---

## Custom Font Configuration

### Environment-Based Override

To use a custom font instead of the default fonts:

```bash
# Set environment variable before running
export NOTO_FONT_PATH="/path/to/custom-font.ttf"

# Run translation
pdf2zh document.pdf -lo zh-cn
```

This overrides the default font selection but uses the same font injection mechanism.

### Font Requirements

Custom fonts must:
- Be in TrueType (.ttf) or OpenType (.otf) format
- Contain glyphs for the target language
- Be readable by PyMuPDF's `Font()` constructor
- Support Unicode character encoding

### Limitations

The current implementation only supports a single custom font via `NOTO_FONT_PATH`. Multi-font configurations require code modifications to the `font_list` creation logic.

**Sources**: [pdf2zh/high_level.py:418-421]()

---

## Troubleshooting Font Issues

### Common Problems and Solutions

| Problem | Symptom | Solution |
|---------|---------|----------|
| Missing glyphs | ☐ (box) characters in output | Verify font contains required Unicode ranges; try different font for language |
| Font download failure | Error from `babeldoc.assets` | Check network connectivity; verify Hugging Face Hub access; check disk space |
| XRef injection failure | Silent font fallback | Enable debug logging; check PDF structure validity; try `compatible=True` mode |
| Large file sizes | Output much larger than input | Enable font subsetting (`skip_subset_fonts=False`) |
| Slow translation | Long wait during finalization | Expected with subsetting; disable for development (`skip_subset_fonts=True`) |

### Debug Logging

The system logs the selected font path at INFO level: `"use font: {font_path}"` [pdf2zh/high_level.py:423]().

### PDF/A Compatibility Mode

If font injection fails due to PDF structure issues, use compatibility mode to convert to PDF/A first:

```bash
pdf2zh document.pdf -lo zh-cn --compatible
```

This normalizes the PDF structure before font operations.

**Sources**: [pdf2zh/high_level.py:423](), [pdf2zh/high_level.py:359-366]()

---

# Page: Translation Cache

# Translation Cache

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/cache.py](pdf2zh/cache.py)
- [test/test_cache.py](test/test_cache.py)
- [test/test_translator.py](test/test_translator.py)

</details>



## Purpose and Scope

The Translation Cache is a SQLite-based persistence layer that stores translation results to avoid redundant API calls to external services. It implements intelligent cache key generation based on the translation engine, its configuration parameters, and the source text. This system provides significant performance improvements and cost reduction, especially when translating documents with repetitive content or when re-translating the same document with different layout settings.

**Sources**: [pdf2zh/cache.py:1-147](), [pdf2zh/translator.py:40-111]()

## Architecture Overview

The cache acts as a middleware within the `BaseTranslator.translate()` method. Before any external API call is made, the system checks the local SQLite database for a matching entry.

### Translation Request Flow
```mermaid
graph TB
    subgraph "Natural Language Space (User Action)"
        UserReq["User requests translation of 'Hello World'"]
    end

    subgraph "Code Entity Space (pdf2zh/translator.py)"
        BaseTrans["BaseTranslator.translate(text)"]
        IgnoreCheck{"ignore_cache?"}
        DoTrans["do_translate(text)"]
    end

    subgraph "Code Entity Space (pdf2zh/cache.py)"
        TransCache["TranslationCache.get(text)"]
        PeeweeModel["_TranslationCache model"]
        CacheSet["TranslationCache.set(text, result)"]
    end

    subgraph "Persistence (SQLite)"
        DBFile["~/.cache/pdf2zh/cache.v1.db"]
    end

    UserReq --> BaseTrans
    BaseTrans --> IgnoreCheck
    IgnoreCheck -- "False" --> TransCache
    TransCache --> PeeweeModel
    PeeweeModel -- "Query" --> DBFile
    
    PeeweeModel -- "Miss" --> DoTrans
    PeeweeModel -- "Hit" --> BaseTrans
    
    DoTrans -- "Result" --> CacheSet
    CacheSet --> PeeweeModel
    PeeweeModel -- "Insert/Replace" --> DBFile
    
    IgnoreCheck -- "True" --> DoTrans
```

**Sources**: [pdf2zh/translator.py:90-103](), [pdf2zh/cache.py:73-91](), [pdf2zh/cache.py:93-107]()

## Database Schema and Peewee ORM

The system uses the **Peewee ORM** to manage the SQLite backend. The database is initialized with **Write-Ahead Logging (WAL)** mode to support concurrent access from multiple translation threads.

### _TranslationCache Model
The schema is defined in `pdf2zh/cache.py` [12-29]():

| Field | Type | Description |
|-------|------|-------------|
| `id` | `AutoField` | Primary key. |
| `translate_engine` | `CharField(20)` | Identifier for the service (e.g., `google`, `openai`). |
| `translate_engine_params` | `TextField` | JSON string of parameters that affect translation output. |
| `original_text` | `TextField` | The source text string. |
| `translation` | `TextField` | The cached translation result. |

**Constraints**: A composite `UNIQUE` constraint is placed on `(translate_engine, translate_engine_params, original_text)`. The `ON CONFLICT REPLACE` strategy ensures that updates to a specific text/param combination overwrite old entries [pdf2zh/cache.py:21-28]().

### Database Configuration
The database file is located at `~/.cache/pdf2zh/cache.v1.db` [pdf2zh/cache.py:94-97]().
It is initialized with specific pragmas for performance:
- `journal_mode: wal`: Enables concurrent readers and one writer [pdf2zh/cache.py:103]().
- `busy_timeout: 1000`: Prevents immediate "database is locked" errors by waiting up to 1 second [pdf2zh/cache.py:104]().

**Sources**: [pdf2zh/cache.py:12-29](), [pdf2zh/cache.py:93-107]()

## Cache Key Generation

A cache key is determined by the combination of the engine name, the text, and the engine parameters. To ensure that different key orders in a dictionary don't result in different cache keys, the system uses recursive sorting.

### Parameter Serialization Logic
```mermaid
graph LR
    subgraph "TranslationCache._sort_dict_recursively"
        Input["dict: {'b': 1, 'a': 2}"]
        Sort["Sort keys alphabetically"]
        Output["dict: {'a': 2, 'b': 1}"]
    end
    
    subgraph "JSON Serialization"
        Dump["json.dumps(Output)"]
        Final["'{\"a\": 2, \"b\": 1}'"]
    end
    
    Input --> Sort --> Output --> Dump --> Final
```

This logic is implemented in `TranslationCache._sort_dict_recursively` [pdf2zh/cache.py:32-42]() and applied during `replace_params` [pdf2zh/cache.py:54-60]().

**Sources**: [pdf2zh/cache.py:32-60](), [test/test_cache.py:90-124]()

## Integration with Translators

Every translator inheriting from `BaseTranslator` automatically manages its own `TranslationCache` instance.

### Parameter Registration
Translators register parameters that should influence the cache key using `add_cache_impact_parameters`. If any of these parameters change, the cache will treat the translation as a new request.

| Translator | Impacting Parameters | Call Site |
|------------|----------------------|-----------|
| `OllamaTranslator` | `temperature`, `num_predict` | [pdf2zh/translator.py:324]() |
| `OpenAIlikedTranslator` | `prompt`, `think_filter_regex` | [pdf2zh/translator.py:430-433]() |
| `BaseTranslator` | `lang_in`, `lang_out`, `model` | [pdf2zh/translator.py:56-61]() |

### Cache Bypass
Users can bypass the cache in two ways:
1. **Global Bypass**: Setting `ignore_cache=True` in the translator constructor [pdf2zh/translator.py:46]().
2. **Call-specific Bypass**: Passing `ignore_cache=True` to the `translate()` method [pdf2zh/translator.py:90]().

**Sources**: [pdf2zh/translator.py:40-111](), [pdf2zh/translator.py:324](), [pdf2zh/translator.py:430-433]()

## Performance and Concurrency

### Performance Benefits
- **Latency**: Local SQLite lookups typically take <5ms, compared to 200ms-5000ms for network APIs.
- **Cost**: Repeated sentences (common in technical manuals or academic papers) result in zero API cost after the first occurrence.

### Thread Safety
Since translation often runs in multiple threads (controlled by the `--thread` flag), the cache must be thread-safe. 
- Peewee and SQLite's `WAL` mode handle concurrent `get` and `set` operations without requiring explicit application-level Python locks [pdf2zh/cache.py:71-72]().
- `TranslationCache.replace_params` is not thread-safe, but it is typically called during initialization before the multi-threaded translation loop begins [pdf2zh/cache.py:51-53]().

**Sources**: [pdf2zh/cache.py:51-53](), [pdf2zh/cache.py:71-72](), [pdf2zh/cache.py:102-106]()

## Testing the Cache

The codebase includes a dedicated test suite `test/test_cache.py` that verifies:
- Basic `set` and `get` operations [test/test_cache.py:13-25]().
- Overwriting existing entries [test/test_cache.py:26-39]().
- Distinction between different engines and different parameters [test/test_cache.py:62-89]().
- Consistent serialization of nested dictionaries [test/test_cache.py:90-124]().

A temporary database is used for testing via `cache.init_test_db()` to avoid modifying the user's actual cache [pdf2zh/cache.py:110-124]().

**Sources**: [test/test_cache.py:1-215](), [pdf2zh/cache.py:110-140]()

---

# Page: Exception Handling

# Exception Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



## Purpose and Scope

This document describes the exception mechanism in PDFMathTranslate for preserving specific fonts and characters from translation using regex patterns. The term "exception" here refers to content that should be **excluded from translation**, not error handling or try-catch blocks. This feature is essential for preserving mathematical formulas, code snippets, and technical notation in scientific documents.

For information about translation service error handling and retry logic, see [Service Configuration](#4.1). For general translation engine behavior, see [Translation Engine](#5.3). For formula detection methodology, see [Content Classification](#5.2).

---

## Overview

Exception handling in PDFMathTranslate operates by pattern-matching content during the PDF processing pipeline. When text is extracted from the PDF, the system checks if it matches exception criteria based on two primary command-line arguments defined in the `create_parser` function [pdf2zh/pdf2zh.py:54-66]():

1.  **Font exceptions** (`--vfont` or `-f` flag): Regex patterns matching font names.
2.  **Character exceptions** (`--vchar` or `-c` flag): Regex patterns matching character sequences.

Content matching these patterns is preserved in its original form and excluded from translation requests to the translation service. This mechanism is critical for maintaining the integrity of mathematical notation, code blocks, and symbolic content in scientific papers.

Sources: [pdf2zh/pdf2zh.py:54-66](), [docs/ADVANCED.md:106-121]()

---

## Exception Processing Pipeline

The following diagram illustrates how the `vfont` and `vchar` parameters interact with the extraction process.

### Pipeline Logic

```mermaid
flowchart TB
    subgraph "Content Extraction"
        Extract["Text Block Extracted<br/>from PDF"]
        FontInfo["Font Name:<br/>e.g., CMR10"]
        TextContent["Text Content:<br/>e.g., x + y = 1"]
    end
    
    subgraph "Exception Checking Logic"
        FontCheck{"Font Name<br/>Matches vfont?"}
        CharCheck{"Characters<br/>Match vchar?"}
    end
    
    subgraph "Decision"
        Preserve["Mark as Exception<br/>Skip Translation"]
        Translate["Send to<br/>Translation Service"]
    end
    
    subgraph "Default Patterns"
        DefaultFont["Default vfont:<br/>(CM[^R]|MS.M|XY|MT|BL|RM|EU|LA|RS|<br/>LINE|LCIRCLE|TeX-|rsfs|txsy|wasy|<br/>stmary|.*Mono|.*Code|.*Ital|<br/>.*Sym|.*Math)"]
        DefaultChar["Default vchar:<br/>None (empty string)"]
    end
    
    Extract --> FontInfo
    Extract --> TextContent
    
    FontInfo --> FontCheck
    TextContent --> CharCheck
    
    DefaultFont -.->|"Applied if -f not specified"| FontCheck
    DefaultChar -.->|"Applied if -c not specified"| CharCheck
    
    FontCheck -->|"Yes"| Preserve
    FontCheck -->|"No"| CharCheck
    CharCheck -->|"Yes"| Preserve
    CharCheck -->|"No"| Translate
    
    Preserve --> Output["Original Content<br/>Preserved in PDF"]
    Translate --> TransOutput["Translated Content<br/>in Output PDF"]
```

**Diagram 1: Exception Processing Pipeline** - Shows how content flows through exception checks before reaching the translation service.

Sources: [pdf2zh/pdf2zh.py:54-66](), [docs/ADVANCED.md:106-121]()

---

## Font Exceptions (`--vfont` / `-f`)

### Purpose
Font exceptions preserve content based on the font used to render it. In scientific PDFs, mathematical formulas and code snippets typically use specialized fonts that serve as strong indicators of non-translatable content.

### Command-Line Usage
The `vfont` argument is added to the `Parser` argument group in the CLI [pdf2zh/pdf2zh.py:54-59]():

```bash
pdf2zh document.pdf -f "PATTERN"
```

The pattern is a regex that matches against font names extracted from the PDF.

### Default Font Pattern
When the `-f` flag is not specified, the system defaults to an empty string in the parser [pdf2zh/pdf2zh.py:57](), but the underlying logic applies a comprehensive default pattern to preserve common scientific notation fonts.

| Font Category | Pattern Component | Examples | Purpose |
|--------------|-------------------|----------|---------|
| Computer Modern | `CM[^R]` | CMMI10, CMSY10 | LaTeX mathematical fonts |
| Math Symbols | `MS.M` | MSBM, MSAM | Mathematical symbol fonts |
| Specialized Math | `XY`, `MT`, `BL`, `RM` | XYpic, MathTime | Various math notation systems |
| Monospace/Code | `.*Mono`, `.*Code` | Courier, Consolas | Programming code preservation |
| Italic | `.*Ital` | Times-Italic | Mathematical variables |

Sources: [pdf2zh/pdf2zh.py:54-59](), [docs/ADVANCED.md:114-118]()

---

## Character Exceptions (`--vchar` / `-c`)

### Purpose
Character exceptions preserve specific characters or character sequences regardless of font. This is useful for mathematical operators, delimiters, and technical symbols that should not be localized.

### Command-Line Usage
The `vchar` argument is also part of the `Parser` group [pdf2zh/pdf2zh.py:61-66]():

```bash
pdf2zh document.pdf -c "PATTERN"
```

### Common Character Patterns

*   **Mathematical Operators**: `pdf2zh paper.pdf -c "(\(|\||\)|\+|=|\d)"` preserves brackets, operators, and digits.
*   **Unicode Ranges**: `pdf2zh paper.pdf -c "([\u0080-\ufaff])"` preserves Latin Extended and CJK characters.

Sources: [pdf2zh/pdf2zh.py:61-66](), [docs/ADVANCED.md:108-112]()

---

## Implementation Detail: Argument Handling

The `pdf2zh.py` file handles these exceptions through the `argparse` setup in `create_parser()`:

| Argument | Code Definition | Default | Description |
| :--- | :--- | :--- | :--- |
| `--vfont` | [pdf2zh/pdf2zh.py:54-59]() | `""` | The regex to match font name of formula. |
| `--vchar` | [pdf2zh/pdf2zh.py:61-66]() | `""` | The regex to match character of formula. |

These parameters are passed into the translation functions `translate()` and `translate_stream()` [docs/APIS.md:18-35]().

### Code Entity Space to Natural Language Space

```mermaid
classDiagram
    class CLI_Parser {
        +vfont: str
        +vchar: str
    }
    class PDFConverterEx {
        <<Kernel Component>>
        +check_exception(font, text)
    }
    class BaseTranslator {
        <<Service Component>>
        +do_translate(text)
    }

    CLI_Parser --> PDFConverterEx : "Passes regex patterns"
    PDFConverterEx --> BaseTranslator : "Filters text before call"
    
    note for CLI_Parser "Defined in create_parser()<br/>[pdf2zh/pdf2zh.py:21]"
    note for PDFConverterEx "Uses vfont/vchar to flag<br/>non-translatable blocks"
```

Sources: [pdf2zh/pdf2zh.py:54-66](), [docs/APIS.md:18-35]()

---

## Practical Examples

### 1. Physics Paper with Equations
A physics paper uses Computer Modern fonts for equations and Times New Roman for body text:
```bash
pdf2zh physics_paper.pdf -f "(CM.*)" -lo zh
```
This preserves all Computer Modern content (equations) while translating Times New Roman text to Chinese.

### 2. Preserving Numbers and Operators
To ensure digits and basic operators are not altered by the LLM:
```bash
pdf2zh math_doc.pdf -c "(\d|\+|\-|\*|\/|=)"
```

### 3. Disabling Font Exceptions
If you find that the default regex is too aggressive and skipping text you want translated:
```bash
pdf2zh paper.pdf -f ""
```
*Note: This will likely cause mathematical formulas to be sent to the translator, which may result in errors or incorrect output.*

Sources: [docs/ADVANCED.md:106-121]()

---

## Performance and Integration

Exception matching occurs before the translation service is invoked. This provides several benefits:
1.  **Cost Reduction**: Characters matched by `vfont` or `vchar` are not sent to commercial APIs (e.g., OpenAI, DeepL), saving on token usage.
2.  **Cache Efficiency**: The `TranslationCache` (see [Translation Cache](#6.3)) is not populated with mathematical fragments, keeping the database clean.
3.  **Layout Integrity**: By preserving the original font and characters, the document reconstruction phase can maintain the exact coordinates and styling of formulas.

Sources: [docs/ADVANCED.md:106-121](), [pdf2zh/pdf2zh.py:198-201]()

---

# Page: Performance Tuning

# Performance Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [docs/PROXY_CONFIGURATION.md](docs/PROXY_CONFIGURATION.md)
- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)

</details>



This page covers optimization strategies for improving translation speed, reducing memory consumption, and managing resource utilization in PDFMathTranslate. Topics include thread configuration, selective page translation, cache management, font processing optimization, model backend selection, and translation service selection.

For information about translation service configuration and API credentials, see [Service Configuration](#4.1). For details about the translation cache implementation, see [6.3 Translation Cache]().

---

## Overview of Performance Factors

PDFMathTranslate's performance is influenced by several factors across the translation pipeline. The primary bottlenecks occur during layout detection, translation API calls, and document reconstruction.

### Performance Pipeline Diagram

```mermaid
graph TB
    subgraph "Performance Bottlenecks"
        ParsePDF["PDF Parsing<br/>pdfminer.six<br/>Low CPU impact"]
        LayoutDetect["Layout Detection<br/>DocLayout-YOLO ONNX<br/>Moderate CPU/Memory"]
        Extract["Content Extraction<br/>MinerU<br/>Low CPU impact"]
        Translate["Translation API Calls<br/>Network I/O bound<br/>HIGH LATENCY"]
        Reconstruct["Document Reconstruction<br/>Font injection + rendering<br/>Moderate CPU/Memory"]
    end
    
    subgraph "Optimization Strategies"
        ThreadOpt["Multi-threading<br/>-t flag<br/>Parallel API calls"]
        PageOpt["Page Selection<br/>-p flag<br/>Skip unnecessary pages"]
        CacheOpt["Translation Cache<br/>SQLite lookup<br/>Avoid repeat calls"]
        FontOpt["Font Subsetting<br/>--skip-subset-fonts<br/>Reduce processing"]
        BackendOpt["Backend Selection<br/>--backend flag<br/>CPU/CUDA/DML acceleration"]
        ServiceOpt["Service Selection<br/>-s flag<br/>Local vs Cloud"]
    end
    
    ParsePDF --> LayoutDetect
    LayoutDetect --> Extract
    Extract --> Translate
    Translate --> Reconstruct
    
    ThreadOpt -.->|"Speeds up"| Translate
    PageOpt -.->|"Reduces"| ParsePDF
    PageOpt -.->|"Reduces"| LayoutDetect
    CacheOpt -.->|"Bypasses"| Translate
    FontOpt -.->|"Speeds up"| Reconstruct
    BackendOpt -.->|"Speeds up"| LayoutDetect
    ServiceOpt -.->|"Reduces latency"| Translate
```

**Sources**: [pdf2zh/pdf2zh.py:96-101](), [pdf2zh/pdf2zh.py:149-154](), [pdf2zh/pdf2zh.py:190-195](), [pdf2zh/pdf2zh.py:198-201]()

---

## Thread Configuration

The `--thread` (or `-t`) flag controls the number of concurrent threads used for translation API calls. Translation occurs in `pdf2zh/converter.py` using Python's `concurrent.futures.ThreadPoolExecutor`.

### Thread Count Selection

| Thread Count | Use Case | Considerations |
|-------------|----------|----------------|
| `4` (default) | Standard | Balanced for most cloud APIs (OpenAI, DeepL, Google) [pdf2zh/pdf2zh.py:99]() |
| `1` | Serial processing | Debugging, rate-limited APIs, memory-constrained environments |
| `8-16` | High-throughput | Local LLMs (Ollama, Xinference) with no rate limits |
| `32+` | Extreme parallelism | Self-hosted services, large documents, high-bandwidth networks |

### Implementation Details

The executor applies a worker across all text segments extracted from the PDF. By increasing the thread count, the engine can overlap multiple network requests to translation providers.

**Diagram: Thread Pool Execution Flow**

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant Executor as "ThreadPoolExecutor<br/>max_workers=thread"
    participant Worker1 as "Worker Thread 1"
    participant Worker2 as "Worker Thread 2"
    participant API as "Translation Service API"
    participant Cache as "TranslationCache<br/>SQLite"
    
    Main->>Executor: executor.map(worker, sstk)
    Note over Executor: sstk = ["Paragraph 1", "Paragraph 2", ...]
    
    Executor->>Worker1: worker("Paragraph 1")
    Executor->>Worker2: worker("Paragraph 2")
    
    Worker1->>Cache: Check cache
    Cache-->>Worker1: Cache miss
    Worker1->>API: translate("Paragraph 1")
    API-->>Worker1: "Translated 1"
    Worker1->>Cache: Store translation
    
    Worker2->>Cache: Check cache
    Cache-->>Worker2: Cache hit
    Note over Worker2: Skip API call
    
    Worker1-->>Executor: "Translated 1"
    Worker2-->>Executor: "Translated 2"
    
    Executor-->>Main: Result List
```

**Sources**: [pdf2zh/pdf2zh.py:96-101](), [docs/ADVANCED.md:11-16]()

---

## Page Selection Strategies

The `--pages` (or `-p`) flag enables selective page translation, significantly reducing processing time for large documents.

### Page Selection Syntax

| Syntax | Meaning | Example |
|--------|---------|---------|
| `1` | Single page | `pdf2zh doc.pdf -p 1` |
| `1-5` | Page range | `pdf2zh doc.pdf -p 1-5` |
| `1,3,5` | Multiple pages | `pdf2zh doc.pdf -p 1,3,5` |
| `1-3,7-9` | Multiple ranges | `pdf2zh doc.pdf -p 1-3,7-9` |

The `parse_args` function in `pdf2zh/pdf2zh.py` converts these strings into a list of zero-indexed integers [pdf2zh/pdf2zh.py:217-228]().

### Performance Impact

Partial translation reduces the workload linearly across all stages: parsing, layout analysis, and API calls. For a 100-page document, translating only 5 pages reduces the processing time by approximately 95%.

**Sources**: [pdf2zh/pdf2zh.py:48-52](), [pdf2zh/pdf2zh.py:217-228](), [docs/ADVANCED.md:20-34]()

---

## Backend Selection (CPU/CUDA/DML)

The `--backend` flag allows users to choose the execution provider for the ONNX Runtime used in layout detection.

### Available Backends

| Backend | Description | Use Case |
|---------|-------------|----------|
| `auto` (default) | Automatically selects best available | General use |
| `cpu` | Uses system processor | Machines without dedicated GPUs |
| `cuda` | Uses NVIDIA GPU (requires CUDA) | High-speed layout analysis on Linux/Windows |
| `dml` | Uses DirectML (Windows) | Hardware acceleration on AMD/Intel/NVIDIA GPUs on Windows |

**Sources**: [pdf2zh/pdf2zh.py:149-154]()

---

## Cache Management

The translation cache stores previous results in a SQLite database to avoid redundant API calls.

### Cache Performance Impact

*   **Cache Hit**: ~1ms (Local SQLite lookup).
*   **Cache Miss**: 500ms - 3000ms (Network latency + API processing).

### Cache Strategies

*   **Default Behavior**: Cache is always checked before making an API call.
*   **Ignore Cache**: Use `--ignore-cache` to force a re-translation, useful if the translation service or prompt has changed [pdf2zh/pdf2zh.py:198-201]().

**Sources**: [pdf2zh/pdf2zh.py:198-201](), [docs/ADVANCED.md:16]()

---

## Font Processing Optimization

### Font Subsetting

By default, PDFMathTranslate subsets fonts to include only the glyphs used in the output document to keep file size small.

*   **Flag**: `--skip-subset-fonts` [pdf2zh/pdf2zh.py:190-195]().
*   **Impact**: Disabling subsetting speeds up the reconstruction phase (saving ~200-400ms per font) but significantly increases the output PDF file size.

**Sources**: [pdf2zh/pdf2zh.py:190-195](), [docs/ADVANCED.md:15]()

---

## Proxy and Service Selection

### Model and Service Impact

The choice of `--service` (or `-s`) drastically affects latency.

| Service Category | Latency | Example Services |
|------------------|---------|------------------|
| **Free APIs** | Moderate | `google`, `bing` |
| **Cloud LLMs** | High | `openai`, `gemini`, `deepseek` |
| **Local LLMs** | Variable | `ollama`, `xinference` |

### Proxy Configuration

For services like `grok` or `openai`, users can configure `*_BASE_URL` in `config.json` to point to custom proxies.

*   **Streaming**: Setting `*_STREAM` to `"false"` in the config can resolve compatibility issues with some proxies that don't handle chunked encoding correctly [docs/PROXY_CONFIGURATION.md:91-100]().
*   **Base URL**: Always ensure the proxy URL ends with `/v1` for OpenAI-compatible endpoints [docs/PROXY_CONFIGURATION.md:102-111]().

**Sources**: [pdf2zh/pdf2zh.py:82-87](), [docs/PROXY_CONFIGURATION.md:36-75](), [docs/PROXY_CONFIGURATION.md:162-175]()

---

## Summary Table of Tuning Options

| Parameter | CLI Flag | Default | Tuning Strategy |
|-----------|----------|---------|-----------------|
| **Threads** | `-t` | `4` | Increase for local LLMs; decrease for rate-limited APIs. |
| **Pages** | `-p` | All | Specify ranges to save time on large documents. |
| **Backend** | `--backend` | `auto` | Use `cuda` or `dml` for faster layout detection. |
| **Mode** | `--mode` | `fast` | Use `fast` for speed, `precise` for better layout. |
| **Fonts** | `--skip-subset-fonts` | Off | Turn On to speed up PDF generation at cost of file size. |
| **Cache** | `--ignore-cache` | Off | Turn On to force refresh translation data. |

**Sources**: [pdf2zh/pdf2zh.py:21-211](), [docs/ADVANCED.md:5-16]()

---

# Page: Deployment and Distribution

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes how PDFMathTranslate is packaged, built, published, and distributed across multiple platforms. It covers the automated CI/CD pipeline, version management, package publishing to PyPI, multi-architecture Docker image builds, Windows executable creation, and cloud platform deployment options.

For information about installing and running the distributed packages, see [Getting Started](#2). For details on the CI/CD pipeline implementation from a development perspective, see [CI/CD Pipeline](#8.5).

## Overview

PDFMathTranslate employs a multi-channel distribution strategy to serve different user segments:

| Distribution Channel | Target Users | Format | Platform Support |
|---------------------|--------------|--------|------------------|
| PyPI / TestPyPI | Developers, Python users | Python package | All platforms with Python 3.11-3.12 |
| Docker Hub / GHCR | System administrators, cloud deployments | Container images | linux/amd64, linux/arm64 |
| Windows Executable | End users (Windows) | Standalone .exe | Windows x64 |
| Cloud Platforms | Casual users | One-click deploy | Heroku, Render, Zeabur, Sealos, Koyeb |

The distribution pipeline is fully automated through GitHub Actions, triggered on every push to the `main` or `master` branches [[.github/workflows/python-publish.yml:3-7]](). Version detection determines whether to create a release (PyPI) or development build (TestPyPI).

**Sources:** [pyproject.toml:1-12](), [.github/workflows/python-publish.yml:1-25]()

## Version Management

### Version Detection and Bumping

Version management uses the `bumpver` tool configured in `pyproject.toml` [[pyproject.toml:88-99]]():

```toml
[bumpver]
current_version = "1.9.11"
version_pattern = "MAJOR.MINOR.PATCH[.PYTAGNUM]"

[bumpver.file_patterns]
"pyproject.toml" = [
    'current_version = "{version}"',
    'version = "{version}"'
]
"pdf2zh/__init__.py" = [
    '__version__ = "{version}"'
]
```

The CI/CD pipeline automatically detects version changes by comparing the current commit with its parent [[.github/workflows/python-publish.yml:73-86]]():

```mermaid
flowchart TD
    Push["Push to main branch"]
    CheckParent["check-parent-commit<br/>Extract parent SHA"]
    DetectVersion["check-version<br/>salsify/action-detect-and-tag-new-version"]
    ExtractVersion["Extract version from<br/>pyproject.toml:3"]
    
    IsRelease{"Version<br/>changed?"}
    
    BumpDev["Bump for dev release<br/>bumpver update --patch --tag=final --dry"]
    AppendTimestamp["Append .dev{timestamp}"]
    SetDevVersion["bumpver update --set-version"]
    
    GetReleaseVersion["Extract release version<br/>from pyproject.toml"]
    
    CreateTag["Create git tag<br/>v{VERSION}"]
    
    Push --> CheckParent
    CheckParent --> DetectVersion
    DetectVersion --> ExtractVersion
    ExtractVersion --> IsRelease
    
    IsRelease -->|No| BumpDev
    BumpDev --> AppendTimestamp
    AppendTimestamp --> SetDevVersion
    
    IsRelease -->|Yes| GetReleaseVersion
    GetReleaseVersion --> CreateTag
```

**Version Bump Logic:**
- **Release version**: When `version` in `pyproject.toml` increases, creates a git tag `v{VERSION}` and publishes to PyPI [[.github/workflows/python-publish.yml:78-86]]().
- **Development version**: Otherwise, calculates next patch version and appends `.dev{timestamp}`, publishes to TestPyPI [[.github/workflows/python-publish.yml:91-97]]().

**Sources:** [pyproject.toml:88-99](), [.github/workflows/python-publish.yml:73-105]()

## Package Distribution

For detailed information on publishing workflows and semantic versioning, see [Package Distribution](#7.1).

### Build Process

The `build` job creates Python distribution packages using `uv` [[.github/workflows/python-publish.yml:50-114]](). The build creates both source distribution (`.tar.gz`) and wheel (`.whl`) packages using the `hatchling` backend [[pyproject.toml:74-76]]().

### Publishing to PyPI

Two separate jobs handle publishing based on release status:
- **Release Publishing (PyPI)**: Triggered when a version tag is detected [[.github/workflows/python-publish.yml:115-136]]().
- **Development Publishing (TestPyPI)**: Triggered for developmental builds [[.github/workflows/python-publish.yml:137-160]]().

**Sources:** [pyproject.toml:74-76](), [.github/workflows/python-publish.yml:50-160]()

## Docker Multi-Platform Distribution

For details on the multi-platform build process and manifest lists, see [Docker Images](#7.2).

### Build Strategy

Docker images are built for `linux/amd64` and `linux/arm64` using a matrix strategy [[.github/workflows/python-publish.yml:162-171]](). The process uses **digest-based pushing** to enable multi-architecture manifest creation across parallel runners [[.github/workflows/python-publish.yml:229-251]]().

```mermaid
graph TB
    subgraph BuildJob["build-docker-image (Matrix)"]
        AMD64["Platform: linux/amd64<br/>Runner: ubuntu-latest"]
        ARM64["Platform: linux/arm64<br/>Runner: ubuntu-24.04-arm"]
    end
    
    BuildAMD["docker buildx build --push-by-digest"]
    BuildARM["docker buildx build --push-by-digest"]
    
    AMD64 --> BuildAMD
    ARM64 --> BuildARM
    
    MergeJob["merge-docker-image job"]
    CreateManifest["docker buildx imagetools create"]
    
    BuildAMD --> MergeJob
    BuildARM --> MergeJob
    MergeJob --> CreateManifest
```

**Sources:** [.github/workflows/python-publish.yml:161-316]()

## Windows Executable

For details on the PyStand-based Windows build and asset bundling, see [Windows Executable](#7.3).

### Build Architecture

The Windows executable uses **PyStand** to embed Python 3.12.9 [[.github/workflows/python-publish.yml:23]](). It bundles all dependencies into a standalone directory structure including a custom `_pystand_static.int` configuration and optional offline assets from BabelDOC [[.github/workflows/python-publish.yml:318-430]]().

**Sources:** [.github/workflows/python-publish.yml:23](), [.github/workflows/python-publish.yml:318-430]()

## Cloud Platform Deployment

For one-click deployment configuration for Heroku, Render, and others, see [Cloud Platform Deployment](#7.4).

PDFMathTranslate supports rapid deployment to several cloud platforms. Configuration is managed via files like `app.json` (for Heroku) or platform-specific templates that reference the Docker image `byaidu/pdf2zh:latest`.

**Sources:** [.github/workflows/python-publish.yml:18-22]()

---

# Page: Package Distribution

# Package Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This page documents how PDFMathTranslate is packaged and distributed as a Python package through PyPI and TestPyPI. It covers package metadata configuration, version management with `bumpver`, the build process, and the automated publication workflow.

For Docker image distribution, see [Docker Images](#7.2). For Windows standalone executables, see [Windows Executable](#7.3). For deployment to cloud platforms, see [Cloud Platform Deployment](#7.4).

---

## Package Metadata

The package is configured in [pyproject.toml:1-100]() following PEP 621 standards. The package is named `pdf2zh` and uses [hatchling](https://hatch.pypa.io/) as its build backend [pyproject.toml:75-76]().

### Core Metadata

| Field | Value | Description |
|-------|-------|-------------|
| **name** | `pdf2zh` | Package identifier on PyPI [pyproject.toml:2]() |
| **version** | `1.9.11` | Current semantic version [pyproject.toml:3]() |
| **requires-python** | `>=3.11,<3.13` | Python version compatibility [pyproject.toml:8]() |
| **license** | `AGPL-3.0` | Open source license [pyproject.toml:6]() |
| **build-backend** | `hatchling.build` | PEP 517 build system [pyproject.toml:76]() |

### Entry Points

The package provides command-line interfaces through the `project.scripts` defined in [pyproject.toml:78-80]():

```toml
[project.scripts]
pdf2zh = "pdf2zh.pdf2zh:main"
pdf2zh-setup-precise = "pdf2zh.kernel.precise:setup_precise_cli"
```

- `pdf2zh`: Invokes the `main()` function in [pdf2zh/pdf2zh.py]().
- `pdf2zh-setup-precise`: Provisions the isolated venv for the precise kernel [pyproject.toml:80]().

### Optional Dependencies

The package defines several optional dependency groups in [pyproject.toml:41-60]():

```mermaid
graph LR
    Base["pdf2zh<br/>(core dependencies)"]
    Backend["pdf2zh[backend]<br/>Flask + Celery + Redis"]
    Argos["pdf2zh[argostranslate]<br/>Offline translation"]
    MCP["pdf2zh[mcp]<br/>Model Context Protocol"]
    Cuda["pdf2zh[cuda]<br/>ONNX GPU Support"]
    Dml["pdf2zh[dml]<br/>DirectML Support"]
    
    Base -.->|"pip install pdf2zh[backend]"| Backend
    Base -.->|"pip install pdf2zh[argostranslate]"| Argos
    Base -.->|"pip install pdf2zh[mcp]"| MCP
    Base -.->|"pip install pdf2zh[cuda]"| Cuda
    Base -.->|"pip install pdf2zh[dml]"| Dml
```

**Sources:** [pyproject.toml:1-80]()

---

## Version Management System

PDFMathTranslate uses [bumpver](https://github.com/mbarkhau/bumpver) for automated version management. The configuration is defined in [pyproject.toml:88-100]().

### Version Pattern

```mermaid
graph LR
    Pattern["MAJOR.MINOR.PATCH[.PYTAGNUM]"]
    
    Example1["1.9.11<br/>(Release)"]
    Example2["1.9.12.dev1736123456<br/>(Development)"]
    
    Pattern --> Example1
    Pattern --> Example2
```

The version pattern allows for:
- **Release versions**: `MAJOR.MINOR.PATCH` (e.g., `1.9.11`) [pyproject.toml:90]()
- **Development versions**: `MAJOR.MINOR.PATCH.devTIMESTAMP` (e.g., `1.9.12.dev1736123456`) [.github/workflows/python-publish.yml:95-97]()

### Synchronized Version Files

Bumpver automatically updates version strings in multiple files to maintain consistency [pyproject.toml:92-100]():

```mermaid
graph TD
    Bumpver["bumpver command"]
    
    PyProject["pyproject.toml<br/>current_version = '1.9.11'<br/>version = '1.9.11'"]
    Init["pdf2zh/__init__.py<br/>__version__ = '1.9.11'"]
    
    Bumpver --> PyProject
    Bumpver --> Init
```

The synchronization is configured in [pyproject.toml:93-99]():

```toml
[bumpver.file_patterns]
"pyproject.toml" = [
    'current_version = "{version}"',
    'version = "{version}"'
]
"pdf2zh/__init__.py" = [
    '__version__ = "{version}"'
]
```

### Version Detection Workflow

The CI/CD pipeline automatically detects version changes by comparing the current commit with its parent in [.github/workflows/python-publish.yml:73-86]():

```mermaid
flowchart TD
    PushCommit["Push to main/master branch"]
    CheckParent["Check parent commit exists"]
    ExtractVersion["Extract version from pyproject.toml<br/>awk -F'\"' '{print $2}'"]
    CompareVersion["Compare with parent commit version"]
    
    IsNewVersion{"New version?"}
    TagRelease["Tag commit with 'v{VERSION}'<br/>action-detect-and-tag-new-version"]
    BumpDev["Bump to dev version<br/>bumpver update --patch --tag=final --dry<br/>Add .devTIMESTAMP suffix"]
    
    PushCommit --> CheckParent
    CheckParent --> ExtractVersion
    ExtractVersion --> CompareVersion
    CompareVersion --> IsNewVersion
    
    IsNewVersion -->|"Yes"| TagRelease
    IsNewVersion -->|"No"| BumpDev
    
    TagRelease --> BuildRelease["Build release package"]
    BumpDev --> BuildDev["Build dev package"]
```

**Sources:** [.github/workflows/python-publish.yml:73-105](), [pyproject.toml:88-100]()

---

## Build Process

The package build process uses modern Python packaging tools with `uv` as the workflow driver [.github/workflows/python-publish.yml:66-72]().

### Build Dependencies

The build system requires:

```mermaid
graph TD
    UV["uv (Astral UV)<br/>Fast Python package installer"]
    Hatchling["hatchling<br/>PEP 517 build backend"]
    BuildModule["build module<br/>PEP 517 frontend"]
    
    UV --> Hatchling
    UV --> BuildModule
    
    Source["Source code<br/>pyproject.toml + pdf2zh/"]
    
    Hatchling --> WheelDist["Wheel distribution<br/>pdf2zh-X.Y.Z-py3-none-any.whl"]
    Hatchling --> TarDist["Source distribution<br/>pdf2zh-X.Y.Z.tar.gz"]
    
    Source --> Hatchling
```

### Build Workflow Steps

The build job in [.github/workflows/python-publish.yml:50-114]() follows these steps:

```mermaid
sequenceDiagram
    participant Actions as GitHub Actions
    participant UV as uv tool
    participant Bumpver as bumpver
    participant Build as build system
    participant Artifacts as GitHub Artifacts
    
    Actions->>UV: Setup uv with Python 3.12
    Actions->>UV: uv sync (install dependencies)
    
    alt Is release version?
        Actions->>Actions: Use existing version from pyproject.toml
    else Is development version
        Actions->>Bumpver: bumpver update --patch --tag=final --dry
        Note over Bumpver: Calculates next patch version
        Actions->>Bumpver: bumpver update --set-version X.Y.Z.devTIMESTAMP
        Note over Bumpver: Adds dev suffix with Unix timestamp
    end
    
    Actions->>Build: uv build
    Note over Build: Creates wheel + source dist
    
    Build->>Artifacts: Upload python-package-distributions
    Note over Artifacts: dist/*.whl + dist/*.tar.gz
```

The build command is executed in [.github/workflows/python-publish.yml:107]():

```yaml
- name: Build package
  run: "uv build"
```

**Sources:** [.github/workflows/python-publish.yml:50-114](), [pyproject.toml:61-69]()

---

## Publication Workflow

PDFMathTranslate implements a dual-track publication strategy that automatically routes packages based on the `is_release` output from the build job [.github/workflows/python-publish.yml:57]().

### Publication Decision Logic

```mermaid
graph TD
    BuildComplete["Build job completes"]
    CheckVersion{"is_release<br/>output set?"}
    
    PyPI["publish-to-pypi job<br/>PyPI Registry<br/>pypi.org/p/pdf2zh"]
    TestPyPI["publish-to-testpypi job<br/>TestPyPI Registry<br/>test.pypi.org/p/pdf2zh"]
    
    BuildComplete --> CheckVersion
    CheckVersion -->|"Yes (Tagged version)"| PyPI
    CheckVersion -->|"No (Dev version)"| TestPyPI
```

### PyPI Publication (Release Versions)

Release versions are published to the official PyPI registry. The job is defined in [.github/workflows/python-publish.yml:115-136]().

**Trigger Condition:**
```yaml
if: needs.build.outputs.is_release != ''
```

**OIDC Authentication:**
The workflow uses Trusted Publishing (OIDC) instead of API tokens by setting `id-token: write` permissions [.github/workflows/python-publish.yml:127]():

```mermaid
graph LR
    Actions["GitHub Actions<br/>id-token: write permission"]
    PyPI["PyPI Trusted Publisher"]
    
    Actions -->|"OIDC token"| PyPI
    PyPI -->|"Authenticated"| Upload["pypa/gh-action-pypi-publish"]
```

### TestPyPI Publication (Development Versions)

Development versions are published to TestPyPI for testing. The job is defined in [.github/workflows/python-publish.yml:137-160]().

**Trigger Condition:**
```yaml
if: needs.build.outputs.is_release == ''
```

**Deployment:**
```yaml
- name: Publish distribution 📦 to TestPyPI
  uses: pypa/gh-action-pypi-publish@ed0c53931b1dc9bd32cbe73a98c7f6766f8a527e
  with:
    repository-url: https://test.pypi.org/legacy/
```

**Sources:** [.github/workflows/python-publish.yml:115-160]()

---

## Installation Methods

### Standard pip Installation

```bash
# From PyPI (release versions)
pip install pdf2zh

# From TestPyPI (development versions)
pip install --index-url https://test.pypi.org/simple/ pdf2zh
```

### UV Tool Installation

Using [Astral UV](https://docs.astral.sh/uv/) for isolated tool installation:

```bash
# Install as a standalone tool
uv tool install pdf2zh

# Run directly without installation
uvx pdf2zh
```

### Installation with Optional Dependencies

```bash
# With HTTP API backend support
pip install pdf2zh[backend]

# With GPU support for ONNX models
pip install pdf2zh[cuda]

# With MCP server support
pip install pdf2zh[mcp]
```

**Sources:** [pyproject.toml:41-60]()

---

## Version Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Development
    
    Development: Working on features
    Development: Version: X.Y.Z (in pyproject.toml)
    
    Development --> CommitVersion: Developer commits version bump
    
    CommitVersion --> TagCreation: Version change detected
    TagCreation: Create git tag vX.Y.Z
    
    TagCreation --> ReleaseBuild: Build release package
    ReleaseBuild: Version: X.Y.Z
    
    TagCreation --> DevBuild: Build continues (other commits)
    DevBuild: Version: X.Y.Z+1.devTIMESTAMP
    
    ReleaseBuild --> PyPI: Publish to PyPI
    DevBuild --> TestPyPI: Publish to TestPyPI
```

### Version Examples

| Commit State | Version in pyproject.toml | Published Version | Registry |
|--------------|---------------------------|-------------------|----------|
| CI detects version change | `1.9.11` | `1.9.11` | PyPI |
| Subsequent commits | `1.9.11` | `1.9.12.dev1736123456` | TestPyPI |

**Sources:** [.github/workflows/python-publish.yml:50-160](), [pyproject.toml:88-100]()

---

# Page: Docker Images

# Docker Images

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [Dockerfile](Dockerfile)
- [docker-compose.yml](docker-compose.yml)
- [pdf2zh/converter_docx.py](pdf2zh/converter_docx.py)
- [pdf2zh/mcp_server.py](pdf2zh/mcp_server.py)

</details>



This page documents the Docker image build and distribution system for PDFMathTranslate. It covers the multi-platform build process, digest-based build strategy, manifest list creation, registry publishing to both Docker Hub and GitHub Container Registry, and the versioning/tagging scheme. For information about running the Docker container, see [Docker Deployment](#3.3). For the overall CI/CD pipeline, see [CI/CD Pipeline](#8.5).

## Overview

PDFMathTranslate provides pre-built Docker images that support both `linux/amd64` and `linux/arm64` architectures. The images are distributed through two container registries:

- **Docker Hub**: `byaidu/pdf2zh` (primary registry) [[.github/workflows/python-publish.yml:22]]()
- **GitHub Container Registry**: `ghcr.io/byaidu/pdfmathtranslate` (fallback) [[.github/workflows/python-publish.yml:19-21]]()

All images are built using a digest-based multi-platform build strategy that ensures architecture-specific optimizations while providing a unified manifest list for seamless multi-arch pulls.

**Sources**: [.github/workflows/python-publish.yml:19-22](), [.github/workflows/python-publish.yml:161-316]()

## Multi-Platform Build Strategy

### Build Matrix

The Docker build process uses GitHub Actions matrix strategy to build images on native runners for each target architecture:

```mermaid
graph TB
    subgraph "Build Matrix Strategy"
        Trigger["Workflow Trigger<br/>(push to main/master)"]
        
        subgraph "Matrix Job: build-docker-image"
            AMD64["Platform: linux/amd64<br/>Runner: ubuntu-latest<br/>Job ID: build-docker-image-amd64"]
            ARM64["Platform: linux/arm64<br/>Runner: ubuntu-24.04-arm<br/>Job ID: build-docker-image-arm64"]
        end
        
        AMD64Build["Docker Build (amd64)<br/>native execution<br/>with GitHub Actions cache"]
        ARM64Build["Docker Build (arm64)<br/>native execution<br/>no cache"]
        
        AMD64Digest["Export Digest<br/>digests-linux-amd64"]
        ARM64Digest["Export Digest<br/>digests-linux-arm64"]
        
        MergeJob["Job: merge-docker-image<br/>Runner: ubuntu-latest"]
        
        DownloadDigests["Download All Digests<br/>merge-multiple: true"]
        CreateManifest["Create Manifest List<br/>docker buildx imagetools create"]
        
        PushDockerHub["Push to Docker Hub<br/>byaidu/pdf2zh"]
        PushGHCR["Push to GHCR<br/>ghcr.io/byaidu/pdfmathtranslate"]
    end
    
    Trigger --> AMD64
    Trigger --> ARM64
    
    AMD64 --> AMD64Build
    ARM64 --> ARM64Build
    
    AMD64Build --> AMD64Digest
    ARM64Build --> ARM64Digest
    
    AMD64Digest --> MergeJob
    ARM64Digest --> MergeJob
    
    MergeJob --> DownloadDigests
    DownloadDigests --> CreateManifest
    CreateManifest --> PushDockerHub
    CreateManifest --> PushGHCR
```

**Diagram: Multi-Platform Docker Build Workflow**

The build strategy separates the build and push phases:

1. **Parallel Build Phase**: Two jobs run simultaneously on architecture-specific runners (`ubuntu-latest` for amd64, `ubuntu-24.04-arm` for arm64) [[.github/workflows/python-publish.yml:162-170]]().
2. **Digest Export**: Each build pushes by digest and exports the digest hash as an artifact [[.github/workflows/python-publish.yml:229-252]]().
3. **Merge Phase**: A single job downloads all digests and creates a unified manifest list [[.github/workflows/python-publish.yml:257-316]]().
4. **Registry Push**: The manifest list is pushed to both Docker Hub and GHCR.

**Sources**: [.github/workflows/python-publish.yml:162-170](), [.github/workflows/python-publish.yml:229-252](), [.github/workflows/python-publish.yml:257-316]()

### Digest-Based Build Process

The workflow uses Docker Buildx's digest-based push feature to coordinate multi-platform builds:

```mermaid
flowchart LR
    subgraph "Per-Platform Build"
        BuildStep["docker/build-push-action@v6<br/>platforms: matrix.platform"]
        
        DigestOutput["Build Output<br/>push-by-digest: true<br/>name-canonical: true"]
        
        DigestFile["Export Digest File<br/>touch digests/sha256:xxx"]
        
        UploadArtifact["Upload Artifact<br/>name: digests-PLATFORM_PAIR<br/>retention: 1 day"]
    end
    
    subgraph "Merge Job"
        DownloadAll["Download Artifacts<br/>pattern: digests-*<br/>merge-multiple: true"]
        
        BuildxCreate["docker buildx imagetools create<br/>-t REPO:TAG<br/>REPO@sha256:digest1<br/>REPO@sha256:digest2"]
        
        ManifestList["Manifest List<br/>references all digests<br/>pushed to registries"]
    end
    
    BuildStep --> DigestOutput
    DigestOutput --> DigestFile
    DigestFile --> UploadArtifact
    
    UploadArtifact --> DownloadAll
    DownloadAll --> BuildxCreate
    BuildxCreate --> ManifestList
```

**Diagram: Digest-Based Push and Manifest Creation**

Key implementation details:
- **`push-by-digest: true`**: Images are pushed with their content-addressable digest instead of a tag [[.github/workflows/python-publish.yml:234]]().
- **`name-canonical: true`**: Uses canonical image name format for digest references [[.github/workflows/python-publish.yml:235]]().
- **Digest artifact**: Each platform stores its digest as a file named with the digest hash [[.github/workflows/python-publish.yml:242-246]]().
- **Merge via `imagetools create`**: Combines all digest references into a manifest list with proper tags [[.github/workflows/python-publish.yml:304-311]]().

**Sources**: [.github/workflows/python-publish.yml:234-246](), [.github/workflows/python-publish.yml:304-311]()

## Dockerfile Structure

### Base Image and Environment

The Dockerfile uses the official UV Python image with Debian Bookworm:

```dockerfile
FROM ghcr.io/astral-sh/uv:python3.12-bookworm-slim
WORKDIR /app
EXPOSE 7860
ENV PYTHONUNBUFFERED=1
```

**Sources**: [Dockerfile:1-8]()

### System Dependencies

The image installs system libraries required for PDF processing, Computer Vision, and Word document conversion:

```dockerfile
RUN apt-get update && \
     apt-get install --no-install-recommends -y libgl1 libglib2.0-0 libxext6 libsm6 libxrender1 libreoffice-core libreoffice-writer && \
     rm -rf /var/lib/apt/lists/*
```

Key libraries:
- **`libgl1`**: Required by OpenCV for layout analysis.
- **`libreoffice-core`, `libreoffice-writer`**: Required by `pdf2zh/converter_docx.py` to convert `.doc`/`.docx` files to PDF via `soffice --headless` [[pdf2zh/converter_docx.py:24-40]]().

**Sources**: [Dockerfile:17-19](), [pdf2zh/converter_docx.py:24-40]()

### Python Dependencies Installation

The build process installs dependencies in two stages to optimize caching:

```mermaid
graph LR
    Stage1["Stage 1: Install from pyproject.toml<br/>uv pip install --system --no-cache<br/>-r pyproject.toml"]
    
    Warmup1["BabelDOC Warmup<br/>babeldoc --warmup<br/>Download layout models"]
    
    CopyCode["Copy Application Code<br/>COPY . ."]
    
    Stage2["Stage 2: Install Application<br/>uv pip install --system --no-cache .<br/>Pin versions: babeldoc, pymupdf, pdfminer"]
    
    Warmup2["Final Warmup<br/>babeldoc --warmup<br/>Verify models"]
    
    Stage1 --> Warmup1
    Warmup1 --> CopyCode
    CopyCode --> Stage2
    Stage2 --> Warmup2
```

**Diagram: Two-Stage Dependency Installation**

The `babeldoc --warmup` command pre-downloads layout detection models into the image, ensuring containers are ready for offline use or restricted network environments [[Dockerfile:22]](), [[Dockerfile:26]](). Pinned versions for `babeldoc`, `pymupdf`, and `pdfminer-six` ensure compatibility with the layout engine and XREF patching logic [[Dockerfile:26]]().

**Sources**: [Dockerfile:21-26]()

## Docker Compose Configuration

The `docker-compose.yml` provides a self-contained configuration for building and running the service.

| Key | Value | Description |
|-----|-------|-------------|
| **Image** | Local Build | Uses `dockerfile_inline` to define the build steps [[docker-compose.yml:9-31]]() |
| **Ports** | `7860:7860` | Maps Gradio web interface [[docker-compose.yml:34-35]]() |
| **Command** | `["pdf2zh", "-i"]` | Launches in interactive (web) mode [[docker-compose.yml:42]]() |
| **TTY** | `true` | Enables interactive shell features [[docker-compose.yml:49]]() |

**Sources**: [docker-compose.yml:1-49]()

## Tagging Strategy

The workflow applies tags based on whether the build is a release or a development snapshot:

| Tag Type | Condition | Applied Tags |
|----------|-----------|--------------|
| **Development** | No version tag detected | `dev` [[.github/workflows/python-publish.yml:299]]() |
| **Release** | Version tag exists | `dev`, `latest`, `{VERSION}` [[.github/workflows/python-publish.yml:299-302]]() |

For development builds, the `bumpver` tool is used to generate a unique version string including a timestamp (e.g., `1.2.3.dev1234567890`) before building the Docker image [[.github/workflows/python-publish.yml:91-97]]().

**Sources**: [.github/workflows/python-publish.yml:91-97](), [.github/workflows/python-publish.yml:299-302]()

## MCP Server Support

The Docker image also supports running as an MCP (Model Context Protocol) server. While the default `CMD` is `pdf2zh -i`, the container can be started with `python3 -m pdf2zh.mcp_server` to provide translation tools to LLM clients via STDIO or SSE [[pdf2zh/mcp_server.py:95-123]]().

**Sources**: [pdf2zh/mcp_server.py:95-123]()

---

# Page: Windows Executable

# Windows Executable

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/exe-build.yml](.github/workflows/exe-build.yml)
- [.github/workflows/fork-test.yml](.github/workflows/fork-test.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [script/_pystand_static.int](script/_pystand_static.int)
- [script/build-win64.ps1](script/build-win64.ps1)

</details>



## Purpose and Scope

This document describes the Windows standalone executable distribution of PDFMathTranslate. The Windows executable provides a zero-installation experience for Windows users by bundling a Python runtime, all dependencies, and optional offline assets into a single directory. This distribution is designed to run without any prerequisites except the Visual C++ Redistributable.

The executable utilizes **PyStand** as a launcher that loads an embedded Python interpreter and executes the application logic. This approach differs from Docker deployment ([3.3]()) and PyPI package installation ([2.1]()), which require users to have Docker or a system Python installation respectively.

**Sources**: [.github/workflows/python-publish.yml:23-24](), [.github/workflows/exe-build.yml:1-17]()

## Build Architecture

The Windows executable uses a multi-layered architecture that combines PyStand launcher technology with Python's embeddable distribution:

Title: Windows Executable Component Architecture
```mermaid
graph TB
    subgraph "End User View"
        UserExe["pdf2zh.exe<br/>Double-click to run"]
    end
    
    subgraph "PyStand Layer"
        PyStandExe["PyStand.exe<br/>Renamed to pdf2zh.exe"]
        PyStandConfig["_pystand_static.int<br/>Entry point script"]
    end
    
    subgraph "Python Runtime"
        EmbedPython["runtime/python*.dll<br/>Python 3.12.9 Embedded"]
        StdLib["runtime/*.pyd<br/>Standard library"]
    end
    
    subgraph "Application Layer"
        SitePackages["site-packages/<br/>All dependencies"]
        PDF2ZHCode["site-packages/pdf2zh/<br/>Main application"]
        BabelDocCode["site-packages/babeldoc/<br/>Alternative backend"]
        Dependencies["site-packages/*/<br/>PyMuPDF, Gradio, etc."]
    end
    
    subgraph "Optional Assets"
        OfflineZip["offline_assets_*.zip<br/>BabelDOC models + fonts"]
        CacheDir["~/.cache/babeldoc<br/>Extracted on first run"]
    end
    
    subgraph "Runtime Dependencies"
        VCRedist["无法运行请安装vc_redist.x64.exe<br/>Visual C++ Redistributable"]
    end
    
    UserExe --> PyStandExe
    PyStandExe --> PyStandConfig
    PyStandConfig --> EmbedPython
    EmbedPython --> StdLib
    PyStandConfig --> SitePackages
    SitePackages --> PDF2ZHCode
    SitePackages --> BabelDocCode
    SitePackages --> Dependencies
    PyStandConfig -.->|Checks for| OfflineZip
    OfflineZip -.->|Extracts to| CacheDir
    PyStandExe -.->|Requires| VCRedist
```

**Architecture Components**:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `pdf2zh.exe` | `./build/pdf2zh.exe` | PyStand launcher renamed from `PyStand.exe` |
| `_pystand_static.int` | `./build/_pystand_static.int` | Entry point that PyStand executes |
| `runtime/` | `./build/runtime/` | Python 3.12.9 embeddable distribution |
| `site-packages/` | `./build/site-packages/` | All Python dependencies installed via `uv pip` |
| `offline_assets_*.zip` | `./build/offline_assets_*.zip` | Optional BabelDOC models and fonts (with-assets variant only) |
| `无法运行请安装vc_redist.x64.exe` | `./build/无法运行请安装vc_redist.x64.exe` | Visual C++ runtime installer for compatibility |

**Sources**: [script/build-win64.ps1:24-73](), [script/_pystand_static.int:1-29]()

## Build Process Overview

The Windows executable is built through a multi-stage GitHub Actions workflow or a local PowerShell script `script/build-win64.ps1`.

Title: Windows Build Pipeline
```mermaid
flowchart TD
    subgraph "Stage 1: Environment Setup"
        CheckoutCode["Checkout repository"]
        SetupUV["Setup UV with Python 3.12.9"]
        CreateDirs["Create build/ and dep_build/"]
    end
    
    subgraph "Stage 2: Dependency Acquisition"
        DownloadPython["Download Python 3.12.9 Zip"]
        DownloadPyStand["Download PyStand 1.1.4 Zip"]
        DownloadVCRedist["Download VC++ Redistributable"]
        ExtractPython["Extract to build/runtime/"]
        ExtractPyStand["Extract PyStand-x64-CLI/"]
    end
    
    subgraph "Stage 3: Application Packaging"
        CopyCode["Copy source to dep_build/"]
        CreateVenv["uv venv dep_build/venv"]
        InstallDeps["uv pip install ."]
        CopySitePackages["Copy venv/Lib/site-packages to build/"]
        CopyPyStandConfig["Copy _pystand_static.int to build/"]
        RenamePyStand["Copy PyStand.exe as build/pdf2zh.exe"]
    end
    
    subgraph "Stage 4: Offline Assets (Optional)"
        GenerateAssets["uv run babeldoc --generate-offline-assets"]
        BundleAssets["Create offline_assets_*.zip in build/"]
    end
    
    CheckoutCode --> SetupUV
    SetupUV --> CreateDirs
    
    CreateDirs --> DownloadPython
    CreateDirs --> DownloadPyStand
    CreateDirs --> DownloadVCRedist
    
    DownloadPython --> ExtractPython
    DownloadPyStand --> ExtractPyStand
    
    ExtractPython --> CopyCode
    ExtractPyStand --> RenamePyStand
    
    CopyCode --> CreateVenv
    CreateVenv --> InstallDeps
    InstallDeps --> CopySitePackages
    CopySitePackages --> CopyPyStandConfig
    
    CopyPyStandConfig --> GenerateAssets
    GenerateAssets --> BundleAssets
```

**Build Environment Configuration**:

| Variable | Value | Purpose |
|----------|-------|---------|
| `WIN_EXE_PYTHON_VERSION` | `3.12.9` | Python version for embedded runtime |
| `pythonUrl` | `https://www.python.org/ftp/python/{version}/...` | Python embeddable distribution source |
| `pystandUrl` | `https://github.com/skywind3000/PyStand/...` | PyStand launcher source |
| `vcRedistUrl` | `https://aka.ms/vs/17/release/vc_redist.x64.exe` | Visual C++ runtime installer |

**Sources**: [script/build-win64.ps1:1-80](), [.github/workflows/exe-build.yml:41-103]()

## PyStand Entry Point

The `script/_pystand_static.int` file serves as the application entry point that PyStand executes. This Python script performs initialization, offline assets detection, and launches the main application:

Title: Entry Point Logic ( _pystand_static.int )
```mermaid
flowchart LR
    subgraph "PyStand Execution"
        PyStandLauncher["pdf2zh.exe"]
        LoadRuntime["Load embedded Python"]
        ExecuteScript["Execute _pystand_static.int"]
    end
    
    subgraph "Script Logic"
        CheckArgs["Check sys.argv length"]
        AddDefaultArg["If no args:<br/>append '-i' for GUI"]
        ScanFiles["Scan for offline_assets_*.zip"]
        RestoreAssets["babeldoc.assets.restore_offline_assets_package()"]
        ExecuteMain["pdf2zh.pdf2zh.main()"]
    end
    
    PyStandLauncher --> LoadRuntime
    LoadRuntime --> ExecuteScript
    ExecuteScript --> CheckArgs
    CheckArgs --> AddDefaultArg
    AddDefaultArg --> ScanFiles
    ScanFiles --> RestoreAssets
    RestoreAssets --> ExecuteMain
```

**Key Logic in Entry Point**:

| Line Range | Functionality | Description |
|------------|---------------|-------------|
| [script/_pystand_static.int:8-10]() | GUI Default | Automatically adds `-i` (Gradio GUI) when no arguments provided. |
| [script/_pystand_static.int:12-16]() | Asset Restoration | Scans for `offline_assets_*.zip` and calls `restore_offline_assets_package()` to extract models/fonts. |
| [script/_pystand_static.int:19-20]() | Main Execution | Invokes `pdf2zh.pdf2zh.main()` which handles CLI parsing and translation. |

**Sources**: [script/_pystand_static.int:1-29]()

## Offline Assets Bundling

The "with-assets" variant includes pre-downloaded BabelDOC models and fonts, enabling completely offline operation:

1. **Generation**: The build script runs `uv run --active babeldoc --generate-offline-assets ./build` [script/build-win64.ps1:75-78]().
2. **Detection**: At runtime, `_pystand_static.int` checks for files starting with `offline_assets_` and ending in `.zip` [script/_pystand_static.int:12-14]().
3. **Extraction**: If found, it calls `babeldoc.assets.assets.restore_offline_assets_package` to extract them to the user's cache directory [script/_pystand_static.int:16]().

**Sources**: [script/build-win64.ps1:75-78](), [script/_pystand_static.int:12-16]()

## Testing Strategy

The Windows executable undergoes automated testing in the GitHub Actions workflow `test-win64-exe` to ensure stability:

Title: Windows Executable Testing Workflow
```mermaid
flowchart TD
    subgraph "Test Suite"
        Download["Download win64-exe artifact"]
        TestVer["Run ./build/pdf2zh.exe --version"]
        TestPlain["Translate plain text PDF"]
        TestFig["Translate PDF with figures"]
        TestClean["Delete assets & cache"]
        TestOnline["Translate without assets (online fallback)"]
    end
    
    Download --> TestVer
    TestVer --> TestPlain
    TestPlain --> TestFig
    TestFig --> TestClean
    TestClean --> TestOnline
```

**Test Scenarios**:
- **CLI Verification**: Running `--version` to ensure the PyStand wrapper correctly initializes the interpreter [exe-build.yml:127-129]().
- **Plain Text**: Translating `translate.cli.plain.text.pdf` to verify core text processing [exe-build.yml:131-133]().
- **Figures**: Translating `translate.cli.text.with.figure.pdf` to verify ONNX layout detection and figure preservation [exe-build.yml:135-137]().
- **Asset Fallback**: Deleting `offline_assets_*.zip` and the `~/.cache/babeldoc` directory to verify the application can still function by downloading assets on-demand [exe-build.yml:139-163]().

**Sources**: [.github/workflows/exe-build.yml:113-170]()

## Usage Instructions

**Installation**:
1. Download the zip artifact from GitHub Releases.
2. Extract to a local directory.
3. If errors occur regarding missing DLLs, install the bundled `无法运行请安装vc_redist.x64.exe` [script/build-win64.ps1:31-37]().

**Running**:
- **GUI Mode**: Double-click `pdf2zh.exe`. The launcher detects zero arguments and appends `-i` automatically [script/_pystand_static.int:8-10]().
- **CLI Mode**: Open a terminal in the folder and run `.\pdf2zh.exe <input.pdf>`.

**Sources**: [script/_pystand_static.int:1-29](), [script/build-win64.ps1:31-73]()

---

# Page: Cloud Platform Deployment

# Cloud Platform Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [app.json](app.json)

</details>



## Purpose and Scope

This page details the technical implementation and configuration for deploying PDFMathTranslate to cloud Platform-as-a-Service (PaaS) providers. The system supports one-click deployment mechanisms to Heroku, Render, Zeabur, Sealos, and Koyeb. These deployments leverage containerization to provide a consistent runtime environment for the Gradio-based web interface and the underlying translation engine.

**Sources**: [README.md:199-212]()

---

## Deployment Configuration Manifests

The repository includes specific configuration files to facilitate automated cloud deployments. The primary manifest is `app.json`, which defines the application metadata for platforms like Heroku.

### app.json Structure
The `app.json` file provides the basic identity for the deployment instance.

| Field | Value | Description |
|:---|:---|:---|
| `name` | "PDFMathTranslate" | The display name of the application on the PaaS dashboard. |
| `description` | "PDF scientific paper translation..." | Brief summary of the application's functionality. |
| `repository` | "https://github.com/Byaidu/PDFMathTranslate" | The source code origin for the build pipeline. |

**Sources**: [app.json:1-5]()

---

## Deployment Architecture

The following diagram maps the relationship between the cloud infrastructure entities and the core code components.

### Cloud-to-Code Mapping
```mermaid
graph TB
    subgraph "Cloud Platform Environment"
        EnvVars["Environment Variables<br/>(OPENAI_API_KEY, etc.)"]
        PortMapping["Port Mapping<br/>(External 443 -> Internal 7860)"]
    end

    subgraph "Container Space (byaidu/pdf2zh)"
        GradioUI["Gradio Web Server<br/>(pdf2zh.py -i)"]
        Kernel["Kernel Layer<br/>(KernelRegistry)"]
        Engine["Translation Engine<br/>(PDFConverterEx)"]
    end

    subgraph "External Services"
        LLM["Translation APIs<br/>(BaseTranslator subclasses)"]
        Models["Model Hub<br/>(HuggingFace/ModelScope)"]
    end

    EnvVars --> GradioUI
    PortMapping --> GradioUI
    GradioUI --> Kernel
    Kernel --> Engine
    Engine --> LLM
    Engine --> Models
```

**Sources**: [README.md:143-145](), [README.md:184-192](), [README.md:202-211]()

---

## Supported Platforms and Mechanisms

### 1. Heroku Deployment
Heroku utilizes the `app.json` manifest to initiate a build. It typically pulls the environment configuration and sets up a web dyno to run the Gradio interface.

- **Trigger**: `https://www.heroku.com/deploy?template=...`
- **Internal Port**: 7860 (Gradio default)
- **Configuration**: [app.json:1-5]()

### 2. Render Deployment
Render uses the `render.yaml` blueprint (referenced in the repository) to define a Web Service. It supports automatic deploys on git push to the `main` branch.

### 3. Zeabur Deployment
Zeabur provides a template-based deployment (Template ID: `5FQIGX`). It is particularly effective for deployments in the Asia-Pacific region.

### 4. Sealos Deployment
Sealos targets Kubernetes-based deployment. It uses a specialized template (`templateName=pdf2zh`) that configures the necessary K8s Pods and Services to expose the translator.

### 5. Koyeb Deployment
Koyeb offers a serverless container experience. It detects the `Dockerfile` in the repository and builds the image using its global edge network.

**Sources**: [README.md:202-211](), [app.json:1-5]()

---

## Data Flow in Cloud Environments

The data flow within a cloud-deployed instance follows a specific lifecycle from file upload to translated output retrieval.

### Cloud Translation Pipeline
```mermaid
sequenceDiagram
    participant Client as "Web Browser"
    participant Cloud as "PaaS Load Balancer"
    participant App as "Gradio App (pdf2zh.py)"
    participant Conv as "PDFConverterEx"
    participant API as "Translation API"

    Client->>Cloud: POST /upload (PDF File)
    Cloud->>App: Forward to Port 7860
    App->>Conv: Invoke translate()
    Note over Conv: Parse PDF & Detect Layout
    Conv->>API: Send text segments
    API-->>Conv: Return translated text
    Conv->>Conv: Reconstruct PDF
    Conv-->>App: Return File Path
    App-->>Cloud: Serve .zip / .pdf
    Cloud-->>Client: Download Result
```

**Sources**: [README.md:53-57](), [README.md:108-110](), [README.md:143-150]()

---

## Runtime Environment Variables

Cloud deployments rely heavily on environment variables to configure the `BaseTranslator` subclasses without modifying the `config.json` file manually.

| Variable | Target Code Entity | Purpose |
|:---|:---|:---|
| `OPENAI_API_KEY` | `OpenAITranslator` | Authentication for GPT models. |
| `DEEPL_AUTH_KEY` | `DeepLTranslator` | Authentication for DeepL API. |
| `OLLAMA_HOST` | `OllamaTranslator` | Endpoint for local/sidecar LLM. |
| `HF_ENDPOINT` | `OnnxModel` | Mirror site for downloading layout models. |

**Sources**: [README.md:224-241]()

---

## Resource Requirements

Deploying to cloud platforms requires selecting instance types that meet the following minimum specifications:

1.  **Memory**: Minimum 512MB (1GB recommended). The `DocLayout-YOLO` model and font loading for PDF reconstruction are memory-intensive.
2.  **Storage**: The Docker image is approximately 1.2GB. Platforms must support images of this size.
3.  **CPU**: Multi-core instances benefit the `PDFConverterEx` thread pool, accelerating the translation of large documents.

**Sources**: [README.md:69-70](), [README.md:190-191]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [pyproject.toml](pyproject.toml)

</details>



This document provides essential information for developers who want to contribute to PDFMathTranslate or understand its codebase architecture. It covers the development environment setup, code organization, testing procedures, and contribution workflow.

For information about using PDFMathTranslate as an end-user, see [Getting Started](#2). For information about deploying the application, see [Deployment and Distribution](#7).

## Purpose and Scope

This guide targets developers who need to:
- Understand the codebase structure and core components
- Set up a development environment for local testing
- Implement new features or fix bugs
- Add new translation service integrations
- Run tests and ensure code quality
- Navigate the CI/CD pipeline

The guide assumes familiarity with Python 3.11+, PDF processing concepts, and basic asynchronous programming patterns.

## Development Environment Setup

### Prerequisites

PDFMathTranslate requires Python 3.11 or 3.12. Python 3.13 is not supported due to dependency constraints [pyproject.toml:8]().

```bash
# Clone the repository
git clone https://github.com/Byaidu/PDFMathTranslate.git
cd PDFMathTranslate

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in editable mode with development dependencies
pip install -e .
pip install -e ".[backend,argostranslate,mcp]"
```

The development dependencies group includes [pyproject.toml:62-69]():
- `black` - Code formatter
- `flake8` - Linter
- `pre-commit` - Git hook framework
- `pytest` - Testing framework
- `build` - Package building tool
- `bumpver` - Version management

### Code Quality Tools

Install pre-commit hooks to automatically check code quality before commits:

```bash
pre-commit install
```

The configuration [.pre-commit-config.yaml:1-15]() enforces:
- **Black**: Automatic code formatting with line length 88
- **Flake8**: Linting with exceptions for E203, E261, E501, W503, E741 [pyproject.toml:82-84]()

Manual execution:
```bash
# Format code
black pdf2zh/ test/

# Lint code
flake8 pdf2zh/ test/
```

**Sources**: pyproject.toml:8-69, pyproject.toml:82-84, .pre-commit-config.yaml:1-15

## Project Module Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["pdf2zh.pdf2zh:main<br/>CLI entry point"]
        SetupPrecise["pdf2zh.kernel.precise:setup_precise_cli<br/>Precise kernel setup"]
    end
    
    subgraph "Core Processing"
        Converter["pdf2zh.converter<br/>PDFConverterEx<br/>TranslateConverter"]
    end
    
    subgraph "Translation Services"
        Translator["pdf2zh.translator<br/>BaseTranslator<br/>24+ implementations"]
    end
    
    subgraph "External Dependencies"
        PyMuPDF["fitz (PyMuPDF)<br/>Document manipulation"]
        PdfminerLib["pdfminer.six<br/>PDF parsing"]
        ONNX["onnxruntime<br/>Model inference"]
        BabelDOC["babeldoc<br/>Alternative backend"]
    end
    
    CLI --> Converter
    CLI --> BabelDOC
    
    Converter --> Translator
    Converter --> PyMuPDF
    Converter --> PdfminerLib
    Converter --> ONNX
```

**Module Responsibilities**:

| Module | Primary Classes/Functions | Purpose |
|--------|---------------------------|---------|
| `pdf2zh.pdf2zh` | `main()` | CLI argument parsing and execution [pyproject.toml:79]() |
| `pdf2zh.kernel.precise` | `setup_precise_cli()` | Isolated venv provisioning for precise mode [pyproject.toml:80]() |
| `pdf2zh.converter` | `PDFConverterEx`, `TranslateConverter` | PDF processing pipeline coordination |
| `pdf2zh.translator` | `BaseTranslator`, service implementations | Translation service abstractions |

**Sources**: pyproject.toml:78-80

## Core Class Hierarchy

```mermaid
classDiagram
    class PDFConverter {
        <<pdfminer.converter>>
    }
    
    class PDFConverterEx {
        +render_char()
        +begin_page()
        +receive_layout()
    }
    
    class TranslateConverter {
        +translator: BaseTranslator
        +receive_layout()
    }
    
    class BaseTranslator {
        <<abstract>>
        +lang_in: str
        +lang_out: str
        +translate(text)*
        +translate_stream(text)*
    }
    
    PDFConverter <|-- PDFConverterEx
    PDFConverterEx <|-- TranslateConverter
    TranslateConverter --> BaseTranslator
```

**Key Inheritance Relationships**:

- `PDFConverterEx` extends `pdfminer.converter.PDFConverter` to capture character-level rendering data.
- `TranslateConverter` extends `PDFConverterEx` to add translation capabilities.
- `BaseTranslator` defines the interface that all translation services implement.

**Sources**: pyproject.toml:13-39

## Development Workflow

```mermaid
flowchart TD
    Start["Start Development"]
    Fork["Fork repository<br/>on GitHub"]
    Clone["Clone fork locally"]
    Branch["Create feature branch"]
    
    subgraph "Development Loop"
        Code["Write code"]
        Format["Format with Black"]
        Lint["Lint with Flake8"]
        Test["Run tests with pytest"]
        CommitCheck{"Pre-commit<br/>hooks pass?"}
    end
    
    Commit["Commit changes"]
    Push["Push to fork"]
    PR["Create Pull Request"]
    
    Start --> Fork
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    
    Code --> Format
    Format --> Lint
    Lint --> Test
    Test --> CommitCheck
    
    CommitCheck -->|Failed| Code
    CommitCheck -->|Passed| Commit
    
    Commit --> Push
    Push --> PR
```

**Development Best Practices**:

1. **Branch Naming**: Use descriptive prefixes like `feature/`, `fix/`, `docs/`
2. **Code Style**: Follow Black formatting (88 char line length) [pyproject.toml:84]()
3. **Linting**: Address all Flake8 warnings except configured exceptions [pyproject.toml:82-83]()
4. **Testing**: Write tests for new functionality, maintain existing test coverage.
5. **Commits**: Write clear commit messages describing the change.

**Sources**: pyproject.toml:82-84, .pre-commit-config.yaml:1-15

## Version Management

PDFMathTranslate uses `bumpver` for semantic versioning [pyproject.toml:88-99]().

### Current Version

The version is defined in two locations:
- [pyproject.toml:3](): `version = "1.9.11"`
- [pyproject.toml:89](): `current_version = "1.9.11"`

### Version Pattern

Format: `MAJOR.MINOR.PATCH[.PYTAGNUM]` [pyproject.toml:90]()

### Bumping Versions

```bash
# Patch version (1.9.11 -> 1.9.12)
bumpver update --patch
```

Version updates automatically modify `pyproject.toml` and `pdf2zh/__init__.py` [pyproject.toml:92-99]().

**Sources**: pyproject.toml:88-99

## Build System

PDFMathTranslate uses `hatchling` as the build backend [pyproject.toml:75-76]().

### Package Metadata

Key package configuration [pyproject.toml:1-12]():
- **Name**: `pdf2zh`
- **License**: AGPL-3.0
- **Python Version**: `>=3.11,<3.13`
- **Entry Points**: `pdf2zh` and `pdf2zh-setup-precise` [pyproject.toml:78-80]()

### Optional Dependencies

Install optional feature sets [pyproject.toml:41-60]():

| Group | Dependencies | Purpose |
|-------|--------------|---------|
| `backend` | `flask`, `celery`, `redis` | HTTP API and task queue [pyproject.toml:42-46]() |
| `mcp` | `mcp>=1.6.0` | Model Context Protocol support [pyproject.toml:50-52]() |
| `cuda` | `onnxruntime-gpu` | GPU acceleration for ONNX [pyproject.toml:53-55]() |
| `precise` | (marker) | Isolated venv for precise mode [pyproject.toml:59]() |

**Sources**: pyproject.toml:1-80

## Dependency Management

### Core Dependencies

PDFMathTranslate integrates numerous specialized libraries [pyproject.toml:13-39]():

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| **PDF Processing** | `pymupdf<1.25.3`, `pdfminer-six==20250416`, `pikepdf` | Parsing and manipulation |
| **Machine Learning** | `onnx`, `onnxruntime`, `opencv-python-headless` | Layout detection |
| **Translation SDKs** | `openai`, `deepl`, `ollama`, `xinference-client`, `tencentcloud-sdk-python-tmt` | Service integrations |
| **Alternative Backend** | `babeldoc>=0.1.22, <0.3.0` | Experimental pipeline |
| **UI/Web** | `gradio<5.36`, `gradio_pdf>=0.0.21` | Web interface |
| **Database** | `peewee>=3.17.8` | SQLite ORM for caching |

**Sources**: pyproject.toml:13-39

## Child Pages

For more detailed information, please refer to the following sub-pages:

- [Project Structure](#8.1) — Organization of the codebase and main modules.
- [Core Components](#8.2) — Deep dive into `PDFConverterEx`, `BaseTranslator`, and registry systems.
- [Dependencies](#8.3) — Understanding the technology stack (PyMuPDF, ONNX, Gradio, etc.).
- [Testing](#8.4) — Test suite organization and running tests.
- [CI/CD Pipeline](#8.5) — GitHub Actions workflows and publishing process.
- [Adding a New Translation Service](#8.6) — Guide to implementing new `BaseTranslator` subclasses.

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/__init__.py](pdf2zh/__init__.py)
- [pdf2zh/kernel/__init__.py](pdf2zh/kernel/__init__.py)
- [pyproject.toml](pyproject.toml)

</details>



This document describes the organization of the PDFMathTranslate codebase, mapping the high-level system architecture to concrete file paths, modules, classes, and functions. It serves as a guide for developers who want to understand how the code is structured and where to find specific functionality.

For information about specific core components and their implementation details, see [8.2 Core Components](). For understanding the technology stack and external dependencies, see [8.3 Dependencies]().

---

## Repository Layout

The PDFMathTranslate repository follows a flat module structure with clear separation of concerns. The main source code resides in the `pdf2zh/` directory, with a specialized `kernel/` package for pluggable translation engines.

```
PDFMathTranslate/
├── pdf2zh/                  # Main application package
│   ├── __init__.py          # Package entry point, version definition
│   ├── pdf2zh.py            # CLI entry point (main function)
│   ├── high_level.py        # High-level translation API
│   ├── converter.py         # PDF conversion and layout processing
│   ├── interpreter.py       # PDF content interpretation
│   ├── translator.py        # Translation service implementations
│   ├── cache.py             # Translation caching (SQLite)
│   ├── gui.py               # Gradio web interface
│   ├── backend.py           # Flask HTTP API and Celery workers
│   ├── mcp_server.py        # Model Context Protocol server
│   ├── doclayout.py         # Layout detection (ONNX models)
│   ├── config.py            # Configuration management
│   ├── kernel/              # Hot-pluggable translation kernels
│   │   ├── __init__.py      # Kernel registry initialization
│   │   ├── registry.py      # KernelRegistry singleton
│   │   ├── legacy.py        # Standard layout-based kernel
│   │   └── precise.py       # Isolated PreciseKernel setup
│   └── fonts/               # Font assets (Noto, Source Han)
├── babeldoc/                # Alternative BabelDOC backend (submodule)
├── tests/                   # Test suite
├── pyproject.toml           # Project metadata and dependencies
└── README.md                # User documentation
```

**Sources:** [pdf2zh/__init__.py:1-9](), [pyproject.toml:1-100](), [pdf2zh/kernel/__init__.py:1-13]()

---

## Core Modules and Responsibilities

The following table maps each major module to its primary responsibilities and key classes/functions:

| Module | File Path | Primary Responsibility | Key Exports |
|--------|-----------|------------------------|-------------|
| **Package Entry** | `pdf2zh/__init__.py` | Package initialization, version management | `translate()`, `translate_stream()`, `__version__` |
| **CLI Entry** | `pdf2zh/pdf2zh.py` | Command-line interface, argument parsing | `main()`, `create_parser()`, `parse_args()` |
| **Kernel Registry** | `pdf2zh/kernel/registry.py` | Managing pluggable translation engines | `KernelRegistry` |
| **High-Level API** | `pdf2zh/high_level.py` | Translation orchestration, file handling | `translate()`, `translate_stream()` |
| **PDF Conversion** | `pdf2zh/converter.py` | PDF parsing, layout detection, reconstruction | `PDFConverterEx`, `TranslateConverter` |
| **PDF Interpretation** | `pdf2zh/interpreter.py` | Content stream parsing, text extraction | `PDFPageInterpreterEx` |
| **Translation Services** | `pdf2zh/translator.py` | Translation service abstraction | `BaseTranslator`, concrete translators |
| **Caching** | `pdf2zh/cache.py` | Translation result caching | `TranslationCache` |
| **Web GUI** | `pdf2zh/gui.py` | Gradio-based web interface | `setup_gui()` |
| **HTTP API** | `pdf2zh/backend.py` | Flask REST API, Celery task queue | `flask_app`, `celery_app` |
| **Layout Detection** | `pdf2zh/doclayout.py` | ONNX model loading and inference | `OnnxModel`, `ModelInstance` |
| **Configuration** | `pdf2zh/config.py` | Environment variable management | `ConfigManager` |

**Sources:** [pdf2zh/__init__.py:1-15](), [pdf2zh/kernel/registry.py:1-20](), [pyproject.toml:78-81]()

---

## Entry Points and Execution Paths

The system can be invoked through multiple entry points. The following diagram bridges the **Natural Language Space** (User Intent) to the **Code Entity Space** (Entry Point functions).

```mermaid
graph TB
    subgraph "User Intent (Natural Language)"
        IntentCLI["'I want to translate a file via terminal'"]
        IntentAPI["'I want to use it in my Python script'"]
        IntentPrecise["'I want to set up the precise engine'"]
    end
    
    subgraph "Code Entity Space (Entry Points)"
        CLI["pdf2zh.pdf2zh:main"]
        PythonAPI["pdf2zh:translate"]
        SetupPrecise["pdf2zh.kernel.precise:setup_precise_cli"]
    end

    subgraph "Execution Modes (Internal)"
        BatchMode["Batch Translation"]
        GuiMode["Gradio Web UI"]
        FlaskMode["Flask REST API"]
        MCPMode["MCP Server"]
    end
    
    IntentCLI --> CLI
    IntentAPI --> PythonAPI
    IntentPrecise --> SetupPrecise
    
    CLI --> BatchMode
    CLI --> GuiMode
    CLI --> FlaskMode
    CLI --> MCPMode
    
    PythonAPI --> BatchMode
```

### CLI Entry Point
The primary entry point is defined in `pdf2zh/pdf2zh.py`. The `main()` function handles argument parsing and routes to the specific mode (GUI, Flask, Celery, or Batch).

### Python API Entry Point
Direct programmatic usage is facilitated through `pdf2zh/__init__.py` which uses `__getattr__` to lazily load `translate` and `translate_stream` from `pdf2zh.high_level`.

### Precise Setup Entry Point
A specialized script `pdf2zh-setup-precise` is defined in `pyproject.toml` to provision the isolated environment required for the `PreciseKernel`.

**Sources:** [pdf2zh/__init__.py:10-15](), [pyproject.toml:78-81](), [pdf2zh/kernel/precise.py:1-20]()

---

## Kernel Package Layout

The `pdf2zh/kernel/` package implements a hot-pluggable architecture for translation engines. This allows the system to switch between different translation strategies (e.g., Legacy vs. Precise).

```mermaid
graph LR
    subgraph "Kernel Registry System"
        Registry["KernelRegistry<br/>(registry.py)"]
        Protocol["KernelProtocol<br/>(Interface)"]
    end
    
    subgraph "Implementations"
        Legacy["LegacyKernel<br/>(legacy.py)"]
        Precise["PreciseKernel<br/>(precise.py)"]
    end
    
    Registry -- "manages" --> Protocol
    Legacy -- "implements" --> Protocol
    Precise -- "implements" --> Protocol
    
    Init["kernel/__init__.py"] -- "registers" --> Registry
```

### Kernel Initialization
The `pdf2zh/kernel/__init__.py` file acts as the registration hub. It imports `KernelRegistry` and registers both the `LegacyKernel` and `PreciseKernel` upon package initialization.

**Sources:** [pdf2zh/kernel/__init__.py:1-13](), [pdf2zh/kernel/registry.py:1-10]()

---

## Module Dependency Graph

The following diagram illustrates how the system components interact, specifically linking high-level UI modules to the underlying PDF processing and translation kernels.

```mermaid
graph TB
    subgraph "UI Layer"
        CLI["pdf2zh.py"]
        GUI["gui.py"]
        MCP["mcp_server.py"]
    end
    
    subgraph "Orchestration Layer"
        HighLevel["high_level.py<br/>translate()"]
    end
    
    subgraph "Kernel Layer"
        Registry["kernel.registry<br/>KernelRegistry"]
        Legacy["kernel.legacy<br/>LegacyKernel"]
    end
    
    subgraph "Processing & Translation"
        Converter["converter.py<br/>PDFConverterEx"]
        Translator["translator.py<br/>BaseTranslator"]
        Cache["cache.py<br/>TranslationCache"]
    end
    
    CLI --> HighLevel
    GUI --> HighLevel
    MCP --> HighLevel
    
    HighLevel --> Registry
    Registry --> Legacy
    Legacy --> Converter
    Converter --> Translator
    Translator --> Cache
```

### Layer Responsibilities
1.  **UI Layer**: Handles user input and environment configuration.
2.  **Orchestration Layer**: Manages the high-level flow, including font downloads and file I/O.
3.  **Kernel Layer**: Decides which translation engine to use based on user flags.
4.  **Processing & Translation**: Performs the actual PDF parsing, layout analysis, and API calls to translation services.

**Sources:** [pdf2zh/high_level.py:1-50](), [pdf2zh/kernel/__init__.py:7-10](), [pdf2zh/converter.py:1-100]()

---

## Translation Service Registry

The system supports 20+ translation services. All services inherit from `BaseTranslator` in `pdf2zh/translator.py`.

| Service Name | Implementing Class | Dependency (pyproject.toml) |
| :--- | :--- | :--- |
| `openai` | `OpenAITranslator` | `openai>=1.0.0` |
| `deepl` | `DeepLTranslator` | `deepl` |
| `ollama` | `OllamaTranslator` | `ollama` |
| `xinference` | `XinferenceTranslator` | `xinference-client` |
| `tencent` | `TencentTranslator` | `tencentcloud-sdk-python-tmt` |
| `azure` | `AzureTranslator` | `azure-ai-translation-text` |

**Sources:** [pdf2zh/translator.py:1-500](), [pyproject.toml:13-39]()

---

## Summary of Execution Flow

1.  **Initialization**: `pdf2zh.pdf2zh:main` is called via the `pdf2zh` command.
2.  **Configuration**: `ConfigManager` loads settings from `config.json` or environment variables.
3.  **Kernel Selection**: The `KernelRegistry` provides the requested kernel (defaulting to `LegacyKernel`).
4.  **PDF Parsing**: `PDFConverterEx` (within the kernel) uses `pdfminer.six` and `doclayout.py` (ONNX) to analyze the document.
5.  **Translation**: The selected `BaseTranslator` subclass translates text blocks, utilizing `TranslationCache` for efficiency.
6.  **Reconstruction**: The translated content is merged back into a PDF structure, preserving the original layout.

**Sources:** [pdf2zh/pdf2zh.py:78-81](), [pdf2zh/kernel/registry.py:1-20](), [pdf2zh/converter.py:1-50]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/kernel/legacy.py](pdf2zh/kernel/legacy.py)
- [pdf2zh/kernel/precise.py](pdf2zh/kernel/precise.py)
- [pdf2zh/kernel/protocol.py](pdf2zh/kernel/protocol.py)
- [pdf2zh/kernel/registry.py](pdf2zh/kernel/registry.py)
- [pdf2zh/pdfinterp.py](pdf2zh/pdfinterp.py)

</details>



This page provides a detailed technical reference for the primary classes that implement the PDF translation pipeline: `PDFConverterEx`, `TranslateConverter`, `PDFPageInterpreterEx`, `BaseTranslator`, and the newer Kernel system (`KernelProtocol`, `KernelRegistry`, `TranslateRequest`, `TranslateResult`). These components work together to parse PDF content streams, classify text elements, invoke translation services, and reconstruct translated documents while preserving layout.

## Component Architecture Overview

The core translation engine is built on base classes that extend and customize functionality from the `pdfminer.six` library, and a kernel system that provides a unified interface for different translation backends.

```mermaid
graph TB
    subgraph "pdfminer.six Base Classes"
        PDFConverter["PDFConverter<br/>(pdfminer.converter)"]
        PDFPageInterpreter["PDFPageInterpreter<br/>(pdfminer.pdfinterp)"]
    end
    
    subgraph "pdf2zh Core Classes"
        PDFConverterEx["PDFConverterEx<br/>pdf2zh/converter.py:49-117<br/>Abstract converter with enhanced rendering"]
        TranslateConverter["TranslateConverter<br/>pdf2zh/converter.py:132-534<br/>Concrete translation implementation"]
        PDFPageInterpreterEx["PDFPageInterpreterEx<br/>pdf2zh/pdfinterp.py:51-367<br/>Extended PDF operator interpreter"]
        BaseTranslator["BaseTranslator<br/>pdf2zh/translator.py:40-165<br/>Abstract translation service interface"]
    end
    
    subgraph "Kernel System"
        KernelProtocol["KernelProtocol<br/>pdf2zh/kernel/protocol.py:42-66<br/>Unified kernel interface"]
        KernelRegistry["KernelRegistry<br/>pdf2zh/kernel/registry.py:12-60<br/>Hot-pluggable kernel switching"]
        LegacyKernel["LegacyKernel<br/>pdf2zh/kernel/legacy.py:15-91<br/>Fast mode adapter"]
        PreciseKernel["PreciseKernel<br/>pdf2zh/kernel/precise.py:32-214<br/>Isolated precise mode"]
    end
    
    PDFConverter --> PDFConverterEx
    PDFConverterEx --> TranslateConverter
    PDFPageInterpreter --> PDFPageInterpreterEx
    
    TranslateConverter --> BaseTranslator
    
    KernelRegistry --> KernelProtocol
    LegacyKernel -.->|"implements"| KernelProtocol
    PreciseKernel -.->|"implements"| KernelProtocol
    LegacyKernel -.->|"wraps"| TranslateConverter
```

**Sources**: [pdf2zh/converter.py:49-534](), [pdf2zh/pdfinterp.py:51-367](), [pdf2zh/kernel/protocol.py:42-66](), [pdf2zh/kernel/registry.py:12-60](), [pdf2zh/kernel/legacy.py:15-91](), [pdf2zh/kernel/precise.py:32-214]()

---

## Kernel System: Unified Translation Interface

The Kernel system decouples the user interface from the specific translation implementation, allowing for multiple backends like "fast" (standard pipeline) and "precise" (BabelDOC-based).

### Kernel Protocol and Data Models
The `KernelProtocol` defines the required interface for any translation backend [pdf2zh/kernel/protocol.py:42-66](). Communication between the UI and Kernels is handled via `TranslateRequest` and `TranslateResult` dataclasses.

| Class | Purpose | Key Fields |
|-------|---------|------------|
| `TranslateRequest` | Unified input container [pdf2zh/kernel/protocol.py:12-29]() | `files`, `lang_in`, `lang_out`, `service`, `pages`, `thread`, `envs`, `prompt` |
| `TranslateResult` | Unified output container [pdf2zh/kernel/protocol.py:33-38]() | `mono_pdf`, `dual_pdf`, `time_cost` |

### Kernel Registry
The `KernelRegistry` is a thread-safe singleton that manages available kernels and handles switching between them [pdf2zh/kernel/registry.py:12-60]().

- **`register(kernel)`**: Adds a kernel to the internal map [pdf2zh/kernel/registry.py:18-20]().
- **`switch(name)`**: Sets the active kernel and ensures its environment is ready (e.g., initializing venvs for `PreciseKernel`) [pdf2zh/kernel/registry.py:32-42]().
- **`get(name)`**: Retrieves the active or specified kernel [pdf2zh/kernel/registry.py:23-29]().

### Legacy vs. Precise Kernels
1.  **LegacyKernel**: Adapts the original `pdf2zh.high_level.translate()` function to the kernel protocol. It runs in the same process and uses `TranslateConverter` [pdf2zh/kernel/legacy.py:15-91]().
2.  **PreciseKernel**: Runs the `pdf2zh_next` (BabelDOC) pipeline in an isolated subprocess with its own virtual environment to manage complex dependencies [pdf2zh/kernel/precise.py:32-214]().

**Sources**: [pdf2zh/kernel/protocol.py:1-66](), [pdf2zh/kernel/registry.py:1-60](), [pdf2zh/kernel/legacy.py:1-91](), [pdf2zh/kernel/precise.py:1-214]()

---

## PDFConverterEx: Enhanced PDF Content Receiver

`PDFConverterEx` extends `pdfminer.converter.PDFConverter` to provide enhanced control over PDF content stream processing [pdf2zh/converter.py:49-54]().

### Key Responsibilities

| Responsibility | Implementation |
|---------------|---------------|
| **Character Injection** | Stores original CID (character ID) and font objects in `LTChar` items [pdf2zh/converter.py:114-115]() |
| **Figure Context** | Maintains page ID context when processing nested figures [pdf2zh/converter.py:72]() |
| **Layout Return** | Returns layout data from `end_page()` and `end_figure()` for downstream processing [pdf2zh/converter.py:64-66](), [pdf2zh/converter.py:74-80]() |
| **Cropbox Override** | Uses page cropbox instead of mediabox for coordinate calculations [pdf2zh/converter.py:56-62]() |

### Character Rendering Enhancement
The `render_char()` method intercepts characters to inject the original CID and font object [pdf2zh/converter.py:82-116](). This is critical for reconstruction, as it allows the system to use the exact character encoding from the original document.

**Sources**: [pdf2zh/converter.py:49-117]()

---

## PDFPageInterpreterEx: Custom PDF Operator Interpreter

`PDFPageInterpreterEx` extends `pdfminer.pdfinterp.PDFPageInterpreter` to customize how PDF content stream operators are processed [pdf2zh/pdfinterp.py:51-59]().

### Core Modifications
- **Font Initialization**: Fixes font descent to 0 to prevent baseline shift issues and builds bidirectional font mappings [pdf2zh/pdfinterp.py:67-110]().
- **Line Filtering**: `do_S()` is overridden to preserve only horizontal black lines (likely fraction bars or underlines in formulas) while discarding others [pdf2zh/pdfinterp.py:112-136]().
- **Object Patching**: The `obj_patch` mechanism allows replacing entire page content streams or XObject streams with translated versions [pdf2zh/pdfinterp.py:254-278]().

**Sources**: [pdf2zh/pdfinterp.py:51-367]()

---

## BaseTranslator: Abstract Translation Service Interface

`BaseTranslator` defines the contract for all translation service integrations (20+ services) and provides shared infrastructure for caching and prompt generation [pdf2zh/translator.py:40-44]().

### Core Methods
- **`translate(text)`**: The public entry point that handles cache lookups before calling the service-specific `do_translate()` [pdf2zh/translator.py:90-103]().
- **`set_envs(envs)`**: Configures service-specific environment variables and API keys [pdf2zh/translator.py:63-80]().
- **`prompt(text, template)`**: Generates structured messages for LLM-based translators, including instructions to preserve formula placeholders [pdf2zh/translator.py:113-150]().

**Sources**: [pdf2zh/translator.py:40-165]()

---

## TranslateConverter: Translation Pipeline Orchestrator

`TranslateConverter` coordinates the parsing, classification, translation, and reconstruction workflow [pdf2zh/converter.py:132-148]().

### Data Flow Through receive_layout()

```mermaid
graph LR
    subgraph "Parsing & Classification"
        vflag["vflag()<br/>Formula Detection"]
        sstk["sstk<br/>Text Stack"]
        var["var<br/>Formula Groups"]
    end
    
    subgraph "Translation"
        worker["worker()<br/>Threaded calls"]
        translator["Translator.translate()"]
    end
    
    subgraph "Reconstruction"
        layout["Layout Engine"]
        ops["PDF Operators"]
    end
    
    vflag --> sstk
    vflag --> var
    sstk --> worker
    worker --> translator
    translator --> layout
    var --> layout
    layout --> ops
```

### Formula Detection Logic
The `vflag()` function uses a multi-stage heuristic to identify formula characters [pdf2zh/converter.py:191-224]():
1.  **Font Name Match**: Matches against common LaTeX and math font patterns (e.g., `CM`, `Math`, `Sym`) [pdf2zh/converter.py:205-209]().
2.  **User Regex**: Checks against user-provided `vfont` or `vchar` patterns [pdf2zh/converter.py:201-204]().
3.  **Unicode Category**: Identifies math symbols, sub/superscripts, and non-spacing marks [pdf2zh/converter.py:214-220]().

**Sources**: [pdf2zh/converter.py:169-528]()

### Reconstruction and Line Height
During reconstruction, the converter calculates line heights based on the target language using `LANG_LINEHEIGHT_MAP` [pdf2zh/converter.py:376-380](). It generates PDF operators like `Tf` (font), `Tm` (matrix), and `TJ` (text) to place translated content precisely [pdf2zh/converter.py:384-388]().

**Sources**: [pdf2zh/converter.py:376-528]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/backend.py](pdf2zh/backend.py)
- [pdf2zh/doclayout.py](pdf2zh/doclayout.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the complete technology stack used by PDFMathTranslate, organized by functional purpose. Each dependency's role, selection rationale, and version constraints are explained to help developers understand the technical foundation of the system.

## Dependency Overview

PDFMathTranslate integrates 20+ core dependencies plus multiple optional packages to provide comprehensive PDF translation capabilities. The dependency architecture follows a "best-of-breed" approach, selecting specialized libraries for each functional domain rather than relying on monolithic frameworks.

```mermaid
graph TB
    subgraph "Core Application"
        App["pdf2zh Application<br/>(pdf2zh/pdf2zh.py)"]
    end
    
    subgraph "PDF Processing Layer"
        PyMuPDF["PyMuPDF (fitz)<br/>Document manipulation"]
        Pdfminer["pdfminer-six<br/>Content parsing"]
        PikePDF["pikepdf<br/>PDF/A conversion"]
        BabelDOC["babeldoc<br/>Content extraction"]
    end
    
    subgraph "ML & Computer Vision"
        ONNX["onnxruntime<br/>Model inference"]
        HFHub["huggingface_hub<br/>Model downloads"]
        NumPy["numpy<br/>Matrix operations"]
        OpenCV["opencv-python-headless<br/>Image processing"]
    end
    
    subgraph "Translation Services"
        OpenAI["openai>=1.0.0<br/>GPT models"]
        DeepL["deepl<br/>Neural MT"]
        Azure["azure-ai-translation-text<br/>Cognitive Services"]
        Tencent["tencentcloud-sdk-python-tmt<br/>TMT service"]
        Ollama["ollama<br/>Local LLMs"]
        Xinference["xinference-client<br/>Model server"]
    end
    
    subgraph "UI & Web Stack"
        Gradio["gradio<5.36<br/>Web interface"]
        GradioPDF["gradio_pdf>=0.0.21<br/>PDF preview"]
        Flask["flask (optional)<br/>HTTP API"]
        Celery["celery (optional)<br/>Task queue"]
        Redis["redis (optional)<br/>Message broker"]
    end
    
    subgraph "Infrastructure"
        Requests["requests<br/>HTTP client"]
        TQDM["tqdm<br/>Progress bars"]
        Tenacity["tenacity<br/>Retry logic"]
        Peewee["peewee>=3.17.8<br/>SQLite ORM"]
        Rich["rich<br/>Terminal output"]
        FontTools["fontTools<br/>Font manipulation"]
    end
    
    App --> PyMuPDF
    App --> Pdfminer
    App --> PikePDF
    App --> BabelDOC
    App --> ONNX
    App --> Gradio
    App --> Requests
    App --> Peewee
    App --> Rich
    App --> OpenAI
    App --> DeepL
    
    ONNX --> HFHub
    ONNX --> NumPy
    PyMuPDF --> NumPy
    PyMuPDF --> OpenCV
    Gradio --> GradioPDF
    
    App -.Optional.-> Flask
    Flask -.-> Celery
    Celery -.-> Redis
```

**Sources:** [pyproject.toml:13-39](), [pyproject.toml:41-52]()

## PDF Processing Dependencies

The system employs four complementary PDF libraries, each chosen for specific strengths:

### PyMuPDF (fitz)

**Package:** `pymupdf<1.25.3`

**Role:** High-level PDF document manipulation, page rendering, and final document assembly. PyMuPDF provides the fastest rendering performance and most complete font injection capabilities among Python PDF libraries.

**Version constraint rationale:** Version pinned below 1.25.3 to maintain compatibility with ARM64 Linux wheels [pyproject.toml:16]().

### Pdfminer.six

**Package:** `pdfminer-six==20250416`

**Role:** Robust low-level PDF content stream parsing and text extraction. Pdfminer.six provides precise character-level positioning information essential for layout preservation.

**Version constraint rationale:** Exact version pinned (20250416) to ensure consistent parsing behavior across installations [pyproject.toml:32]().

### PikePDF

**Package:** `pikepdf`

**Role:** Low-level PDF operations, particularly PDF/A conversion for enhanced compatibility [pyproject.toml:34]().

### BabelDOC

**Package:** `babeldoc>=0.1.22, <0.3.0`

**Role:** Alternative PDF translation backend providing enhanced PDF compatibility, semantic consistency, and improved layout detection compared to the standard pipeline [pyproject.toml:37]().

**Sources:** [pyproject.toml:16](), [pyproject.toml:32](), [pyproject.toml:34](), [pyproject.toml:37]()

## Machine Learning & Computer Vision

### ONNX Runtime

**Package:** `onnx`, `onnxruntime`

**Role:** Execute the DocLayout-YOLO model for AI-powered layout detection. ONNX provides cross-platform model inference without requiring framework-specific dependencies (PyTorch, TensorFlow, etc.).

**Implementation:**
The `OnnxModel` class in `pdf2zh/doclayout.py` manages the inference session. It supports different backends:
- `cpu`: `CPUExecutionProvider` [pdf2zh/doclayout.py:24]()
- `cuda`: `CUDAExecutionProvider` [pdf2zh/doclayout.py:25]()
- `dml`: `DmlExecutionProvider` (DirectML for Windows) [pdf2zh/doclayout.py:26]()

**Data Flow in Layout Detection:**
```mermaid
graph LR
    Input["Raw Image"]
    Resize["resize_and_pad_image<br/>(pdf2zh/doclayout.py)"]
    Session["onnxruntime.InferenceSession<br/>(pdf2zh/doclayout.py)"]
    Scale["scale_boxes<br/>(pdf2zh/doclayout.py)"]
    Result["YoloResult<br/>(pdf2zh/doclayout.py)"]

    Input --> Resize
    Resize -->|BCHW Tensor| Session
    Session -->|Raw Preds| Scale
    Scale --> Result
```

### Hugging Face Hub

**Package:** `huggingface_hub`

**Role:** Download pre-trained models. Specifically, `get_doclayout_onnx_model_path()` from `babeldoc` (used in `pdf2zh/doclayout.py`) utilizes this to fetch the ONNX model [pdf2zh/doclayout.py:8](), [pdf2zh/doclayout.py:129]().

### NumPy & OpenCV

**Packages:** `numpy`, `opencv-python-headless`

**Role:**
- **NumPy:** Used for image array manipulation and normalization (`pix.astype(np.float32) / 255.0`) [pdf2zh/doclayout.py:208]().
- **OpenCV:** Used for image resizing (`cv2.resize`) and padding (`cv2.copyMakeBorder`) during preprocessing [pdf2zh/doclayout.py:159-171]().

**Sources:** [pyproject.toml:19](), [pyproject.toml:28-30](), [pdf2zh/doclayout.py:1-213]()

## Translation Service SDKs

PDFMathTranslate integrates official SDKs for multiple translation services, enabling runtime service selection based on user requirements.

| Service | Package | Role |
|---------|---------|------|
| **OpenAI** | `openai>=1.0.0` | GPT-4 and compatible APIs [pyproject.toml:23]() |
| **DeepL** | `deepl` | High-quality Neural MT [pyproject.toml:22]() |
| **Azure** | `azure-ai-translation-text<=1.0.1` | Microsoft Azure Cognitive Services [pyproject.toml:24]() |
| **Tencent** | `tencentcloud-sdk-python-tmt` | Tencent Cloud TMT service [pyproject.toml:31]() |
| **Ollama** | `ollama` | Locally-hosted LLMs [pyproject.toml:20]() |
| **Xinference** | `xinference-client` | Xinference model serving [pyproject.toml:21]() |
| **Argos** | `argostranslate` | Fully offline translation (Optional) [pyproject.toml:48]() |

**Sources:** [pyproject.toml:20-24](), [pyproject.toml:31](), [pyproject.toml:47-49]()

## Web & User Interface Stack

### Gradio

**Package:** `gradio<5.36`

**Role:** Web-based GUI framework.
**Version constraint rationale:** Pinned below 5.36 due to a white screen rendering bug in version 5.36 [pyproject.toml:26]().
**Components:** Uses `gradio_pdf>=0.0.21` for PDF previews [pyproject.toml:33]().

### Flask, Celery, Redis (Optional Backend)

**Packages:** `flask`, `celery`, `redis` (optional dependency group: `backend`)

**Role:** HTTP API server with asynchronous task processing.
- **Flask:** Provides REST endpoints like `/v1/translate` [pdf2zh/backend.py:61]().
- **Celery:** Manages the `translate_task` asynchronously [pdf2zh/backend.py:39-58]().
- **Redis:** Acts as the broker and result backend [pdf2zh/backend.py:15-16]().

**Implementation Details:**
- `celery_init_app` integrates Flask with Celery [pdf2zh/backend.py:21-33]().
- `translate_task` calls `translate_stream` and updates progress via `self.update_state` [pdf2zh/backend.py:40-58]().

**Sources:** [pyproject.toml:42-46](), [pdf2zh/backend.py:1-101]()

## Typography & Infrastructure

### Typography

- **fontTools:** Used for programmatic font file manipulation, subsetting, and embedding [pyproject.toml:36]().

### Infrastructure Utilities

- **Requests:** HTTP client for all network operations and free translation APIs [pyproject.toml:14]().
- **TQDM:** Progress bar display for CLI and task progress [pyproject.toml:17]().
- **Tenacity:** Retry logic for handling transient API network errors [pyproject.toml:18]().
- **Peewee:** Lightweight ORM for SQLite-based translation cache [pyproject.toml:35]().
- **Rich:** Enhanced terminal output formatting [pyproject.toml:38]().

**Sources:** [pyproject.toml:14-18](), [pyproject.toml:35-38]()

## Optional Dependency Groups

PDFMathTranslate uses optional dependencies to keep the core package lightweight:

| Group | Command | Packages |
|-------|---------|----------|
| **backend** | `pip install "pdf2zh[backend]"` | `flask`, `celery`, `redis` [pyproject.toml:42-46]() |
| **mcp** | `pip install "pdf2zh[mcp]"` | `mcp>=1.6.0` [pyproject.toml:50-52]() |
| **cuda** | `pip install "pdf2zh[cuda]"` | `onnxruntime-gpu` [pyproject.toml:53-55]() |
| **dml** | `pip install "pdf2zh[dml]"` | `onnxruntime-directml` [pyproject.toml:56-58]() |
| **argostranslate** | `pip install "pdf2zh[argostranslate]"` | `argostranslate` [pyproject.toml:47-49]() |

**Sources:** [pyproject.toml:41-60]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-test.yml](.github/workflows/python-test.yml)
- [pdf2zh/cache.py](pdf2zh/cache.py)
- [test/file/translate.cli.font.unknown.pdf](test/file/translate.cli.font.unknown.pdf)
- [test/file/translate.cli.plain.text.pdf](test/file/translate.cli.plain.text.pdf)
- [test/file/translate.cli.text.with.figure.pdf](test/file/translate.cli.text.with.figure.pdf)
- [test/test_cache.py](test/test_cache.py)
- [test/test_cli.py](test/test_cli.py)
- [test/test_converter.py](test/test_converter.py)
- [test/test_doclayout.py](test/test_doclayout.py)
- [test/test_kernel.py](test/test_kernel.py)
- [test/test_translator.py](test/test_translator.py)

</details>



This page documents the test suite organization, test execution procedures, and continuous integration testing workflows for PDFMathTranslate. It covers unit tests, integration tests, test infrastructure, and automated testing in CI/CD pipelines.

---

## Test Suite Organization

The test suite is organized in the `test/` directory with separate test files for each major component. All tests use Python's `unittest` framework and are typically executed via `pytest`.

### Test File Structure

```mermaid
graph TB
    subgraph "test/"
        TestTranslator["test_translator.py<br/>Translation Services Tests"]
        TestCache["test_cache.py<br/>SQLite Cache Tests"]
        TestConverter["test_converter.py<br/>PDF Conversion Tests"]
        TestDocLayout["test_doclayout.py<br/>Layout Detection Tests"]
        TestKernel["test_kernel.py<br/>Kernel Abstraction Tests"]
        TestCli["test_cli.py<br/>CLI Loading Tests"]
        TestFiles["test/file/<br/>Sample PDFs"]
    end
    
    subgraph "Test Subjects"
        Translator["pdf2zh/translator.py<br/>BaseTranslator classes"]
        Cache["pdf2zh/cache.py<br/>TranslationCache"]
        Converter["pdf2zh/converter.py<br/>PDFConverterEx<br/>TranslateConverter"]
        DocLayout["pdf2zh/doclayout.py<br/>OnnxModel<br/>YoloResult"]
        Kernel["pdf2zh/kernel/<br/>Registry & Protocols"]
    end
    
    TestTranslator --> Translator
    TestCache --> Cache
    TestConverter --> Converter
    TestDocLayout --> DocLayout
    TestKernel --> Kernel
    
    TestTranslator -.->|uses| TestFiles
    TestConverter -.->|uses| TestFiles
```

**Sources**: [test/test_translator.py:1-25]() | [test/test_cache.py:1-5]() | [test/test_converter.py:1-8]() | [test/test_doclayout.py:1-11]() | [test/test_kernel.py:1-15]()

### Test File Purposes

| Test File | Purpose | Key Classes Tested |
|-----------|---------|-------------------|
| `test_translator.py` | Translation service functionality, caching behavior, prompt handling | `BaseTranslator`, `OllamaTranslator`, `OpenAIlikedTranslator` |
| `test_cache.py` | SQLite cache operations, thread safety, parameter serialization | `TranslationCache`, `_TranslationCache` |
| `test_converter.py` | PDF parsing, page rendering, character extraction | `PDFConverterEx`, `TranslateConverter` |
| `test_doclayout.py` | ONNX model inference, layout detection, bounding box processing | `OnnxModel`, `YoloResult`, `YoloBox` |
| `test_kernel.py` | Kernel registry, protocols, and v2 bridge CLI mapping | `KernelRegistry`, `TranslateRequest`, `LegacyKernel` |
| `test_cli.py` | Eager loading prevention and version flag efficiency | `pdf2zh.pdf2zh` |

**Sources**: [test/test_translator.py:25-229]() | [test/test_cache.py:5-216]() | [test/test_converter.py:8-106]() | [test/test_doclayout.py:11-106]() | [test/test_kernel.py:14-214]() | [test/test_cli.py:6-35]()

---

## Test Categories

### Unit Tests

Unit tests verify individual components in isolation using mocks and test fixtures.

**Translation Service Tests** ([test/test_translator.py:1-229]()):
- **Cache behavior**: Verifies translations are cached and retrieved correctly ([test/test_translator.py:32-50]()).
- **Cache impact parameters**: Tests that parameter changes invalidate cache ([test/test_translator.py:52-78]()).
- **Ollama CoT removal**: Tests `_remove_cot_content()` for stripping `<think>` tags ([test/test_translator.py:187-224]()).

**Cache Tests** ([test/test_cache.py:1-216]()):
- **Serialization**: Verifies nested structures and dictionary key order consistency ([test/test_cache.py:90-136]()).
- **Engine distinction**: Ensures different engines maintain separate cache namespaces ([test/test_cache.py:62-74]()).

**Kernel Abstraction Tests** ([test/test_kernel.py:1-214]()):
- **KernelRegistry**: Tests registration, switching between `fast` and `precise` kernels, and availability filtering ([test/test_kernel.py:49-118]()).
- **V2 Bridge**: Verifies that `TranslateRequest` objects are correctly mapped to CLI arguments for sub-processes ([test/test_kernel.py:157-214]()).

**Sources**: [test/test_translator.py:32-224]() | [test/test_cache.py:62-136]() | [test/test_kernel.py:49-214]()

---

## Test Infrastructure

### Test Database Management

The cache system provides dedicated test database utilities to ensure tests are isolated from the production `~/.cache/pdf2zh/cache.v1.db`.

```mermaid
graph LR
    subgraph "Test Lifecycle"
        setUp["setUp()<br/>Create test DB"]
        runTest["Run Test Cases"]
        tearDown["tearDown()<br/>Clean test DB"]
    end
    
    subgraph "Database Operations"
        initTestDB["cache.init_test_db()<br/>Creates temp SQLite file"]
        testDB["test_db: SqliteDatabase<br/>Isolated test database"]
        cleanTestDB["cache.clean_test_db(test_db)<br/>Drops tables & deletes files"]
    end
    
    setUp --> initTestDB
    initTestDB --> testDB
    testDB --> runTest
    runTest --> tearDown
    tearDown --> cleanTestDB
```

**Database Initialization** ([pdf2zh/cache.py:110-124]()):
The `init_test_db()` function creates an isolated SQLite instance in WAL mode with a busy timeout of 1000ms.

**Database Cleanup** ([pdf2zh/cache.py:127-140]()):
The `clean_test_db()` function drops tables, closes the connection, and deletes the main `.db` file along with `-wal` and `-shm` temporary files.

**Sources**: [pdf2zh/cache.py:110-140]() | [test/test_cache.py:6-11]()

---

## CI/CD Testing Workflows

### Python Test Workflow

The main test workflow runs on every pull request using `uv` for dependency management.

**Workflow Configuration** ([.github/workflows/python-test.yml:1-96]()):
- **Matrix Strategy**: Runs on Python `3.11` and `3.12` across `ubuntu-latest` and `ubuntu-24.04-arm` ([.github/workflows/python-test.yml:18-24]()).
- **System Dependencies**: Installs `libreoffice-core` and `libreoffice-writer` for document conversion tests ([.github/workflows/python-test.yml:54-65]()).

**Test Execution Steps**:
1. **Unit Test**: Executes `uv run pytest .` ([.github/workflows/python-test.yml:70-72]()).
2. **CLI Integration**: Translates sample PDFs:
   - `translate.cli.plain.text.pdf` ([.github/workflows/python-test.yml:74-75]()).
   - `translate.cli.text.with.figure.pdf` ([.github/workflows/python-test.yml:77-78]()).
3. **GUI Startup**: Launches the Gradio interface with a 10-second timeout to verify it initializes without errors ([.github/workflows/python-test.yml:84-85]()).

**Sources**: [.github/workflows/python-test.yml:18-85]()

### Test Fixtures (PDF Files)

The repository includes specific PDF files in `test/file/` to trigger different pipeline paths:
- `translate.cli.plain.text.pdf`: Tests standard text extraction ([test/file/translate.cli.plain.text.pdf:1-50]()).
- `translate.cli.text.with.figure.pdf`: Tests XObject and figure preservation ([test/file/translate.cli.text.with.figure.pdf:1-155]()).
- `translate.cli.font.unknown.pdf`: Tests fallback behavior for non-standard font encodings ([test/file/translate.cli.font.unknown.pdf:1-65]()).

**Sources**: [test/file/translate.cli.plain.text.pdf:1-50]() | [test/file/translate.cli.text.with.figure.pdf:1-155]() | [test/file/translate.cli.font.unknown.pdf:1-65]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/release-drafter.yml](.github/release-drafter.yml)
- [.github/workflows/black.format.yml](.github/workflows/black.format.yml)
- [.github/workflows/fork-build.yml](.github/workflows/fork-build.yml)
- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [.github/workflows/python-test.yml](.github/workflows/python-test.yml)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) pipeline for PDFMathTranslate, implemented through GitHub Actions workflows. The pipeline automates testing, building, versioning, and distribution across multiple platforms and package registries.

The pipeline ensures that every change to the `main` or `master` branches is validated via unit tests, packaged for distribution (PyPI, Docker, Windows EXE), and correctly versioned.

**Sources**: [.github/workflows/python-publish.yml:1-25](), [.github/workflows/python-test.yml:1-10]()

---

## Pipeline Architecture

The CI/CD system consists of three primary workflows that orchestrate testing, building, versioning, and publishing:

```mermaid
graph TB
    subgraph "Triggers"
        PushMain["Push to main/master"]
        ManualTrigger["workflow_dispatch"]
        PR["Pull Request"]
    end
    
    subgraph "python-publish.yml (Main)"
        RepoCheck["check-repository Job<br/>Detects doc-only commits"]
        TestMain["test Job<br/>Calls python-test.yml"]
        BuildMain["build Job<br/>uv build & versioning"]
        
        PyPI["publish-to-pypi Job<br/>OIDC Production"]
        TestPyPI["publish-to-testpypi Job<br/>OIDC Dev/Test"]
        
        DockerBuild["build-docker-image Job<br/>Matrix: amd64 + arm64"]
        DockerMerge["merge-docker-image Job<br/>Manifest creation"]
        
        WinBuild["build-win64-exe Job<br/>PyStand + Assets"]
        WinTest["test-win64-exe Job<br/>Offline validation"]
    end
    
    subgraph "python-test.yml (Validation)"
        UnitTest["Unit Tests<br/>pytest"]
        CLITest["CLI Translation Tests<br/>PDF examples"]
        GUITest["GUI Launch Test<br/>Gradio timeout"]
    end

    subgraph "fork-build.yml (Community)"
        ForkCheck["check-repository Job"]
        ForkTest["test Job"]
        ForkDocker["build Job<br/>GHCR Digest"]
        ForkMerge["merge Job<br/>GHCR Manifest"]
    end
    
    PushMain --> RepoCheck
    PR --> UnitTest
    ManualTrigger --> ForkCheck
    
    RepoCheck -->|Not Doc Only| TestMain
    TestMain --> BuildMain
    BuildMain -->|Release| PyPI
    BuildMain -->|Dev| TestPyPI
    BuildMain --> DockerBuild
    BuildMain --> WinBuild
    
    DockerBuild --> DockerMerge
    WinBuild --> WinTest
    
    ForkCheck -->|Fork| ForkTest
    ForkTest --> ForkDocker
    ForkDocker --> ForkMerge
```

**Sources**: [.github/workflows/python-publish.yml:25-53](), [.github/workflows/python-test.yml:12-96](), [.github/workflows/fork-build.yml:13-100]()

---

## Workflow Triggers and Repository Detection

### Trigger Configuration

The system differentiates between official releases and community contributions:
- **`python-publish.yml`**: Triggers on `push` to `main` or `master` [.github/workflows/python-publish.yml:3-7]().
- **`python-test.yml`**: Triggers on `pull_request` and via `workflow_call` [.github/workflows/python-test.yml:3-5]().
- **`fork-build.yml`**: Triggers via manual `workflow_dispatch` [.github/workflows/fork-build.yml:3-4]().

### Repository and Content Detection

The `check-repository` job determines the workflow path and filters out documentation-only changes to save CI minutes:
1. **Main Repo Check**: Validates if `github.repository == 'Byaidu/PDFMathTranslate'` [.github/workflows/python-publish.yml:31]().
2. **Doc-Only Detection**: Checks if the commit message starts with `doc:` or `doc(` [.github/workflows/python-publish.yml:35-43]().

**Sources**: [.github/workflows/python-publish.yml:26-44](), [.github/workflows/python-test.yml:15-17]()

---

## Version Management and Detection

The pipeline uses a dynamic versioning strategy to distinguish between stable releases and developmental builds.

### Detection Logic
The `build` job uses `salsify/action-detect-and-tag-new-version` to identify if the version in `pyproject.toml` has changed relative to the parent commit [.github/workflows/python-publish.yml:78-85]().

### Developmental Releases
If no version change is detected (standard push), the pipeline generates a developmental version:
1. Calculates the next patch version using `bumpver update --patch --tag=final --dry` [.github/workflows/python-publish.yml:95]().
2. Appends a timestamp: `version.dev$(date +%s)` [.github/workflows/python-publish.yml:96]().
3. Updates the project file: `bumpver update --set-version $version.dev$(date +%s)` [.github/workflows/python-publish.yml:97]().

**Sources**: [.github/workflows/python-publish.yml:78-105]()

---

## Build and Test Jobs

### Testing Suite (`python-test.yml`)
The testing workflow executes across a matrix of Python 3.11 and 3.12 on both `ubuntu-latest` and `ubuntu-24.04-arm` [.github/workflows/python-test.yml:20-24]().

| Test Step | Command | Purpose |
|-----------|---------|---------|
| Unit Tests | `uv run pytest .` | Core logic validation [.github/workflows/python-test.yml:72]() |
| CLI Plain | `uv run pdf2zh ...plain.text.pdf` | Text extraction check [.github/workflows/python-test.yml:75]() |
| CLI Figure | `uv run pdf2zh ...with.figure.pdf` | Layout analysis check [.github/workflows/python-test.yml:78]() |
| GUI Launch | `timeout 10 uv run pdf2zh -i` | Gradio interface sanity check [.github/workflows/python-test.yml:85]() |

**Sources**: [.github/workflows/python-test.yml:70-96]()

### Windows Executable Build
The Windows build creates a standalone environment using **PyStand** and **uv**:
1. **Python Embedding**: Downloads `python-3.12.9-embed-amd64.zip` and extracts it to `./build/runtime` [.github/workflows/python-publish.yml:365-371]().
2. **PyStand Integration**: Renames `PyStand.exe` to `pdf2zh.exe` and configures it via `_pystand_static.int` [.github/workflows/python-publish.yml:385-394]().
3. **Asset Packaging**: Uses `babeldoc --generate-offline-assets` to bundle ONNX models and fonts into the build directory [.github/workflows/python-publish.yml:416-419]().
4. **Redistributable**: Bundles `vc_redist.x64.exe` for systems missing Visual C++ runtimes [.github/workflows/python-publish.yml:373-377]().

**Sources**: [.github/workflows/python-publish.yml:348-422]()

---

## Docker Multi-Platform Build

The pipeline builds Docker images for both `linux/amd64` and `linux/arm64` architectures.

### Multi-Platform Strategy
1. **Build by Digest**: Each architecture is built on a native runner (`ubuntu-latest` for amd64, `ubuntu-24.04-arm` for arm64) and pushed to registries by SHA digest [.github/workflows/python-publish.yml:162-171](), [.github/workflows/python-publish.yml:240-245]().
2. **Manifest Creation**: The `merge-docker-image` job downloads all digests and creates a manifest list using `docker buildx imagetools create` [.github/workflows/python-publish.yml:298-301]().

### Registries
- **Docker Hub**: `byaidu/pdf2zh` [.github/workflows/python-publish.yml:22]()
- **GHCR**: `ghcr.io/${{ github.repository }}` [.github/workflows/python-publish.yml:21]()

**Sources**: [.github/workflows/python-publish.yml:161-316]()

---

## Distribution and Formatting

### Package Publishing
The pipeline uses GitHub's OIDC (OpenID Connect) for secure, passwordless publishing to PyPI and TestPyPI:
- **Production**: Published to `pypi.org/p/pdf2zh` if `is_release` is true [.github/workflows/python-publish.yml:115-136]().
- **Development**: Published to `test.pypi.org/p/pdf2zh` for developmental builds [.github/workflows/python-publish.yml:137-157]().

### Code Formatting
A dedicated `black.format.yml` workflow runs on every push and pull request to ensure code style consistency using the **Black** formatter [.github/workflows/black.format.yml:1-21]().

### Release Drafting
The `release-drafter.yml` configuration automates the generation of release notes by categorizing PRs into Features, Bug Fixes, Maintenance, and Documentation based on labels [.github/release-drafter.yml:3-21]().

**Sources**: [.github/workflows/python-publish.yml:115-157](), [.github/workflows/black.format.yml:1-21](), [.github/release-drafter.yml:1-55]()

---

# Page: Adding a New Translation Service

# Adding a New Translation Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pdf2zh/pdf2zh.py](pdf2zh/pdf2zh.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)

</details>



## Purpose and Scope

This document provides a step-by-step guide for developers who want to add a new translation service integration to PDFMathTranslate. It covers the implementation of a new `BaseTranslator` subclass, required methods and attributes, integration into the service selection system, and best practices for handling API credentials and error cases.

For information about configuring existing translation services, see [Service Configuration](#4.1). For details on the translation pipeline that uses these services, see [Translation Engine](#5.3).

---

## Translation Service Architecture

PDFMathTranslate uses a strategy pattern to support multiple translation backends. All translation services inherit from the `BaseTranslator` abstract base class, which defines the contract for text translation and caching behavior.

### System Components Interaction

```mermaid
graph TB
    subgraph "Core Abstraction"
        BaseTranslator["BaseTranslator<br/>(pdf2zh/translator.py:39-165)"]
    end
    
    subgraph "Service Categories"
        FreeServices["Free Services<br/>No Authentication"]
        CloudAPIs["Commercial Cloud APIs<br/>Require API Keys"]
        LocalServices["Local/Self-Hosted<br/>Privacy-Focused"]
        LLMVariants["LLM API Variants<br/>OpenAI-Compatible"]
    end
    
    subgraph "Example Implementations"
        GoogleTranslator["GoogleTranslator<br/>name='google'"]
        BingTranslator["BingTranslator<br/>name='bing'"]
        DeepLTranslator["DeepLTranslator<br/>name='deepl'<br/>envs={'DEEPL_AUTH_KEY'}"]
        OpenAITranslator["OpenAITranslator<br/>name='openai'<br/>CustomPrompt=True"]
        OllamaTranslator["OllamaTranslator<br/>name='ollama'<br/>CustomPrompt=True"]
        ArgosTranslator["ArgosTranslator<br/>name='argos'<br/>Offline"]
    end
    
    subgraph "Service Selection"
        ConverterInit["TranslateConverter.__init__<br/>(pdf2zh/converter.py:162-167)"]
        ServiceString["Service String<br/>e.g., 'ollama:gemma2:9b'"]
        NameMatch["Name Matching Loop<br/>translator.name == service_name"]
    end
    
    subgraph "Core Components"
        TranslationCache["TranslationCache<br/>(pdf2zh/cache.py)<br/>SQLite Backend"]
        ConfigManager["ConfigManager<br/>(pdf2zh/config.py)<br/>Environment Variables"]
    end
    
    BaseTranslator --> FreeServices
    BaseTranslator --> CloudAPIs
    BaseTranslator --> LocalServices
    BaseTranslator --> LLMVariants
    
    FreeServices --> GoogleTranslator
    FreeServices --> BingTranslator
    CloudAPIs --> DeepLTranslator
    LLMVariants --> OpenAITranslator
    LocalServices --> OllamaTranslator
    LocalServices --> ArgosTranslator
    
    ServiceString --> ConverterInit
    ConverterInit --> NameMatch
    NameMatch --> BaseTranslator
    
    BaseTranslator --> TranslationCache
    BaseTranslator --> ConfigManager
```

**Sources**: [pdf2zh/translator.py:39-165](), [pdf2zh/converter.py:162-167]()

---

## BaseTranslator Interface

Every translation service must implement the `BaseTranslator` interface. The class defines both required and optional methods and attributes.

### Required Class Attributes

| Attribute | Type | Purpose | Example |
|-----------|------|---------|---------|
| `name` | `str` | Unique identifier for service selection | `"google"`, `"deepl"`, `"ollama"` |
| `envs` | `dict[str, Any]` | Environment variable configuration | `{"DEEPL_AUTH_KEY": None}` |
| `lang_map` | `dict[str, str]` | Language code mappings for API compatibility | `{"zh": "zh-CN"}` |
| `CustomPrompt` | `bool` | Whether service supports custom prompt templates | `True` for LLM services |

### Required Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `__init__` | `(lang_in: str, lang_out: str, model: str, ...)` | Initialize translator with language pair and model |
| `do_translate` | `(text: str) -> str` | Perform actual translation via API |

### Optional Methods

| Method | Default Behavior | Override When |
|--------|------------------|---------------|
| `translate` | Checks cache, calls `do_translate`, stores result | Custom caching logic needed |
| `prompt` | Returns default LLM prompt | Service requires specialized prompts |
| `get_formular_placeholder` | Returns `<b{id}></b{id}>` | Service has special placeholder syntax |
| `set_envs` | Loads from `ConfigManager` and environment | Custom credential loading needed |

**Sources**: [pdf2zh/translator.py:39-165]()

---

## Implementation Steps

### Step 1: Define the Translator Class

Create a new class inheriting from `BaseTranslator` in [pdf2zh/translator.py]():

```python
class MyServiceTranslator(BaseTranslator):
    name = "myservice"  # Must be unique, lowercase, no spaces
    envs = {
        "MYSERVICE_API_KEY": None,  # Required API key
        "MYSERVICE_ENDPOINT": "https://api.myservice.com",  # Optional with default
        "MYSERVICE_MODEL": "default-model",  # Optional model selection
    }
    lang_map = {
        "zh": "zh-CN",  # Map generic codes to service-specific codes
        "en": "en-US",
    }
    CustomPrompt = False  # Set to True if service accepts custom prompts
```

**Key Considerations**:
- `name` must match the service identifier users will pass via CLI (e.g., `pdf2zh --service myservice`) [pdf2zh/pdf2zh.py:82-87]()
- `envs` keys should follow the pattern `SERVICENAME_VARIABLENAME` in uppercase
- Set default values in `envs` for optional configuration; use `None` for required values
- `lang_map` handles cases where your API uses different language codes than ISO 639-1 [pdf2zh/translator.py:46-47]()

**Sources**: [pdf2zh/translator.py:166-194](), [pdf2zh/translator.py:238-259](), [pdf2zh/pdf2zh.py:82-87]()

---

### Step 2: Implement the Constructor

The `__init__` method must initialize the API client and call the parent constructor:

```python
def __init__(
    self,
    lang_in: str,
    lang_out: str,
    model: str,
    envs: Dict = None,
    ignore_cache: bool = False,
    **kwargs
):
    # Load environment variables first
    self.set_envs(envs)
    
    # Use provided model or fall back to default
    if not model:
        model = self.envs["MYSERVICE_MODEL"]
    
    # Call parent constructor
    super().__init__(lang_in, lang_out, model, ignore_cache)
    
    # Initialize API client
    api_key = self.envs["MYSERVICE_API_KEY"]
    endpoint = self.envs["MYSERVICE_ENDPOINT"]
    self.client = MyServiceClient(api_key=api_key, endpoint=endpoint)
```

**Sources**: [pdf2zh/translator.py:45-60](), [pdf2zh/translator.py:246-253]()

---

### Step 3: Implement do_translate

The `do_translate` method contains the core translation logic:

```python
def do_translate(self, text: str) -> str:
    """
    Translate text using the service API.
    
    :param text: Source text to translate
    :return: Translated text
    """
    try:
        response = self.client.translate(
            text=text,
            source_lang=self.lang_in,
            target_lang=self.lang_out,
            model=self.model
        )
        
        # Extract translated text from response
        translated = response.get("text")
        
        # Post-process if needed
        translated = translated.strip()
        
        return translated
    except MyServiceAPIError as e:
        if e.code == "invalid_language_pair":
            return "IRREPARABLE TRANSLATION ERROR"
        raise
```

**Key Considerations**:
- Return `"IRREPARABLE TRANSLATION ERROR"` for unrecoverable errors [pdf2zh/translator.py:189-192]()
- Strip whitespace from results to ensure consistent formatting
- Text length limits should be handled here (e.g., Google's 5000 character limit) [pdf2zh/translator.py:179]()

**Sources**: [pdf2zh/translator.py:178-194](), [pdf2zh/translator.py:255-259]()

---

### Step 4: Add Custom Prompt Support (Optional)

For LLM-based services that support custom prompts, set `CustomPrompt = True` and optionally override the `prompt` method:

```python
class MyLLMTranslator(BaseTranslator):
    name = "myllm"
    CustomPrompt = True  # Enable custom prompt support
    
    def __init__(self, lang_in, lang_out, model, envs=None, prompt=None, ignore_cache=False):
        self.set_envs(envs)
        if not model:
            model = self.envs["MYLLM_MODEL"]
        super().__init__(lang_in, lang_out, model, ignore_cache)
        
        # Store custom prompt template
        self.prompt_template = prompt
        
        # Add prompt to cache parameters to distinguish translations
        self.add_cache_impact_parameters("prompt", self.prompt("", self.prompt_template))
```

The default `prompt` method generates a standard translation prompt using the provided template or a default system message [pdf2zh/translator.py:112-149]().

**Sources**: [pdf2zh/translator.py:43](), [pdf2zh/translator.py:112-149](), [pdf2zh/translator.py:81-87]()

---

### Step 5: Handle Formula Placeholders (Optional)

PDFMathTranslate uses placeholders like `<b{id}></b{id}>` to mark mathematical formulas during translation. Some services may work better with different placeholder syntax:

```python
def get_formular_placeholder(self, id: int):
    # Custom format
    return self.get_rich_text_left_placeholder(id) + self.get_rich_text_right_placeholder(id)
```

**Sources**: [pdf2zh/translator.py:154-164]()

---

## Integration into Service Selection

### Add to Converter Selection Loop

In [pdf2zh/converter.py](), your new translator must be added to the selection logic within `TranslateConverter.__init__`:

```python
# In pdf2zh/converter.py
for translator in [
    GoogleTranslator, BingTranslator, DeepLTranslator, 
    # ... other translators ...
    MyServiceTranslator,  # Add your new class here
]:
    if service_name == translator.name:
        self.translator = translator(
            lang_in, lang_out, service_model, 
            envs=envs, prompt=prompt, ignore_cache=ignore_cache
        )
```

**Sources**: [pdf2zh/converter.py:162-167]()

---

## Service Selection Flow

The following diagram shows how a service string is parsed and matched to a translator implementation:

```mermaid
flowchart TD
    UserInput["User Input<br/>'--service myservice:model-name'"]
    
    ParseService["Parse Service String<br/>(converter.py:157-159)<br/>Split on ':'"]
    
    ExtractName["service_name = param[0]<br/>service_model = param[1] or None"]
    
    LoopStart["for translator in<br/>[GoogleTranslator, BingTranslator,<br/>..., MyServiceTranslator]"]
    
    CheckName{"translator.name<br/>== service_name?"}
    
    Instantiate["self.translator = translator(<br/>lang_in, lang_out, service_model,<br/>envs=envs, prompt=prompt)"]
    
    LoadEnvs["translator.set_envs(envs)<br/>(translator.py:62-80)"]
    
    CheckConfig["ConfigManager.get_translator_by_name<br/>(config.py)"]
    
    CheckEnvVars["Check os.environ<br/>for MYSERVICE_* variables"]
    
    InitClient["Initialize API Client<br/>with credentials"]
    
    Ready["Translator Ready<br/>for use in pipeline"]
    
    NoMatch["No Match Found"]
    
    Error["raise ValueError<br/>'Unsupported translation service'"]
    
    UserInput --> ParseService
    ParseService --> ExtractName
    ExtractName --> LoopStart
    LoopStart --> CheckName
    CheckName -->|Yes| Instantiate
    CheckName -->|No| LoopStart
    Instantiate --> LoadEnvs
    LoadEnvs --> CheckConfig
    CheckConfig --> CheckEnvVars
    CheckEnvVars --> InitClient
    InitClient --> Ready
    LoopStart -->|End of list| NoMatch
    NoMatch --> Error
```

**Sources**: [pdf2zh/converter.py:156-167](), [pdf2zh/translator.py:62-80]()

---

## Translation Lifecycle

Understanding how your translator integrates into the broader translation pipeline:

```mermaid
sequenceDiagram
    participant Pipeline as Translation Pipeline<br/>(converter.py:347-363)
    participant Translator as YourTranslator Instance
    participant Cache as TranslationCache<br/>(cache.py)
    participant API as External API

    Pipeline->>Translator: translate(text)
    Note over Translator: BaseTranslator.translate()<br/>(translator.py:89-102)
    
    Translator->>Cache: get(text)
    
    alt Cache Hit
        Cache-->>Translator: cached_translation
        Translator-->>Pipeline: cached_translation
    else Cache Miss
        Translator->>Translator: do_translate(text)
        Note over Translator: Your implementation
        Translator->>API: API request
        API-->>Translator: response
        Translator->>Cache: set(text, translation)
        Translator-->>Pipeline: translation
    end
```

**Sources**: [pdf2zh/converter.py:347-363](), [pdf2zh/translator.py:89-102]()

---

## Best Practices

### Cache Impact Parameters

Add any parameter that affects translation quality to the cache using `add_cache_impact_parameters()` in the `__init__` method. This ensures that changing a setting (like an LLM prompt) correctly invalidates the cache for that specific configuration.

```python
self.add_cache_impact_parameters("temperature", 0.7)
```

**Sources**: [pdf2zh/translator.py:81-87]()

### Credential Loading

Always call `self.set_envs(envs)` before accessing `self.envs`. This method automatically handles merging values from `ConfigManager` (config.json) and `os.environ`.

**Sources**: [pdf2zh/translator.py:62-80]()

### Error Handling

Follow the pattern of returning `"IRREPARABLE TRANSLATION ERROR"` for status codes that indicate the text cannot be translated (e.g., HTTP 400 for specific content violations), while letting network errors propagate so the system can retry the request.

**Sources**: [pdf2zh/translator.py:188-192](), [pdf2zh/translator.py:28-30]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README_ja-JP.md](docs/README_ja-JP.md)
- [docs/README_ko-KR.md](docs/README_ko-KR.md)
- [docs/README_zh-CN.md](docs/README_zh-CN.md)
- [docs/README_zh-TW.md](docs/README_zh-TW.md)

</details>



This document describes the internationalization (i18n) capabilities of PDFMathTranslate, including localized documentation, multi-language translation support, and font infrastructure for rendering multilingual PDF content. For information about translation services and their configuration, see [Translation Services](#4). For font management details, see [Font Management](#6.2).

## Documentation Localization

PDFMathTranslate maintains fully localized documentation to support users worldwide. The project provides README files in five languages, accessible through language switchers at the top of each documentation page.

### Available Documentation Languages

The documentation structure follows a consistent pattern with a main English README and localized versions in a dedicated documentation directory:

```mermaid
graph TB
    [MainREADME] --> [DocsDir]
    [DocsDir] --> [ZhCN]
    [DocsDir] --> [ZhTW]
    [DocsDir] --> [JaJP]
    [DocsDir] --> [KoKR]
    
    [MainREADME] -.->|"Language Links"| [ZhCN]
    [MainREADME] -.->|"Language Links"| [ZhTW]
    [MainREADME] -.->|"Language Links"| [JaJP]
    [MainREADME] -.->|"Language Links"| [KoKR]

    subgraph "Filesystem"
    [MainREADME]["README.md<br/>(English)"]
    [DocsDir]["docs/ directory"]
    [ZhCN]["README_zh-CN.md<br/>(Simplified Chinese)"]
    [ZhTW]["README_zh-TW.md<br/>(Traditional Chinese)"]
    [JaJP]["README_ja-JP.md<br/>(Japanese)"]
    [KoKR]["README_ko-KR.md<br/>(Korean)"]
    end
```

| Language | File Location | Language Code |
|----------|--------------|---------------|
| English (Default) | `README.md` | en |
| Simplified Chinese | `docs/README_zh-CN.md` | zh-CN |
| Traditional Chinese | `docs/README_zh-TW.md` | zh-TW |
| Japanese | `docs/README_ja-JP.md` | ja-JP |
| Korean | `docs/README_ko-KR.md` | ko-KR |

Each localized README includes bidirectional navigation links at the top of the document, implemented as a language switcher bar.

**Sources:** [docs/README_zh-CN.md:3](), [docs/README_ja-JP.md:3](), [docs/README_zh-TW.md:3](), [docs/README_ko-KR.md:5]()

### Documentation Maintenance Structure

All localized documentation files maintain structural parity with the main English README, including:

- Feature descriptions and capabilities [docs/README_zh-CN.md:38-40]()
- Installation instructions for all platforms [docs/README_ja-JP.md:73-160]()
- Usage examples and CLI reference [docs/README_ko-KR.md:166-200]()
- Recent updates and contributor credits [docs/README_zh-TW.md:46-57]()

The localized versions translate interface text, examples, and explanations while preserving technical constants like environment variables (e.g., `HF_ENDPOINT`) and command-line flags.

**Sources:** [docs/README_zh-CN.md:1-209](), [docs/README_ja-JP.md:1-200](), [docs/README_ko-KR.md:1-200]()

## Translation Language Support

PDFMathTranslate supports a wide range of source and target languages. The system uses standardized language codes to identify languages across different translation backends.

### Language Code Mapping

The system handles language codes based on the selected service requirements. For instance, CLI options `-li` (lang-in) and `-lo` (lang-out) map to the respective service's API parameters.

```mermaid
graph LR
    [UserCLI] -- "-li / -lo" --> [KernelRegistry]
    [KernelRegistry] -- "params" --> [BaseTranslator]
    
    subgraph "Code Entity Space"
    [UserCLI]["CLI ArgumentParser"]
    [KernelRegistry]["KernelRegistry"]
    [BaseTranslator]["BaseTranslator Subclasses"]
    end

    subgraph "Language Logic"
    [GoogleCodes]["ISO 639-1<br/>(en, zh, ja)"]
    [DeepLCodes]["Service-Specific<br/>(EN, ZH, JA)"]
    end

    [BaseTranslator] --> [GoogleCodes]
    [BaseTranslator] --> [DeepLCodes]
```

**Sources:** [docs/README_zh-CN.md:231-232](), [docs/README_ja-JP.md:177-178]()

### Common Language Pairs

The most commonly used language pairs for scientific document translation:

| Language | CLI Code | Use Case |
|----------|-------------|----------|
| English | `en` | Source language for most scientific papers |
| Simplified Chinese | `zh` | Target language for Chinese users |
| Japanese | `ja` | Target language for Japanese users |
| Korean | `ko` | Target language for Korean users |
| Italian | `it` | Recently added GUI support [docs/README_ja-JP.md:50]() |

**Sources:** [docs/README_zh-CN.md:226](), [docs/README_ja-JP.md:50]()

## Font Infrastructure for Multilingual Output

PDFMathTranslate employs a font management system to render translated text correctly across diverse writing systems.

### Font Selection Strategy

1.  **Go Noto Universal**: Used for Latin, Cyrillic, Greek, and many other scripts to ensure broad compatibility.
2.  **Source Han Serif (Noto Serif CJK)**: Automatically utilized for Chinese, Japanese, and Korean (CJK) languages to ensure high-quality typographic rendering of ideographic characters.

### Font Injection Process

```mermaid
graph TB
    [PDFPageInterpreterEx] -- "Extract Text" --> [TranslateConverter]
    [TranslateConverter] -- "Translate" --> [BaseTranslator]
    [BaseTranslator] -- "Result" --> [DocumentReconstruction]
    [DocumentReconstruction] -- "Inject Fonts" --> [OutputPDF]

    subgraph "Font Logic"
    [NotoFonts]["Noto Fonts (Universal)"]
    [SourceHan]["Source Han Serif (CJK)"]
    end

    [NotoFonts] --> [DocumentReconstruction]
    [SourceHan] --> [DocumentReconstruction]
```

**Sources:** [docs/README_zh-CN.md:38](), [docs/README_ja-JP.md:38]()

## Language Configuration

Users configure source and target languages through command-line parameters, Python API arguments, or GUI selections.

### CLI Language Parameters

- **Source Language (`-li`)**: Specifies the original document language.
- **Target Language (`-lo`)**: Specifies the output language. Defaults to `zh`.

Example:
```bash
pdf2zh example.pdf -li en -lo ja
```

**Sources:** [docs/README_zh-CN.md:231-232](), [docs/README_ja-JP.md:177-178]()

### GUI Language Selection

The Gradio-based web interface (`pdf2zh -i`) provides interactive dropdowns for selecting source and target languages. The interface has been updated to support multiple UI languages, including Italian.

**Sources:** [docs/README_ja-JP.md:50](), [docs/README_zh-TW.md:53]()

## Language Detection and Fallback

When the source language (`-li`) is not specified, the system relies on the underlying translation service's ability to auto-detect the language from the extracted text stream.

- **Google/Bing**: Robust auto-detection capabilities.
- **LLM Services**: Detection depends on the prompt context and model capability.
- **Default Target**: If `-lo` is not provided, the system defaults to `zh` (Simplified Chinese).

**Sources:** [docs/README_zh-CN.md:226](), [docs/README_ko-KR.md:168]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/ADVANCED.md](docs/ADVANCED.md)
- [docs/APIS.md](docs/APIS.md)
- [docs/PROXY_CONFIGURATION.md](docs/PROXY_CONFIGURATION.md)
- [pdf2zh/backend.py](pdf2zh/backend.py)
- [pdf2zh/doclayout.py](pdf2zh/doclayout.py)

</details>



This document provides solutions to common issues encountered when installing, configuring, and using PDFMathTranslate. It covers installation problems, network connectivity issues, translation errors, PDF compatibility challenges, font rendering problems, and service-specific failures.

For information about configuring translation services, see [Service Configuration](#4.1). For advanced usage options, see [Advanced Configuration](#6). For API integration issues, see [Python API](#3.5) and [HTTP API](#3.4).

---

## Installation Issues

### Python Version Compatibility

PDFMathTranslate requires Python 3.11 or 3.12. Installation will fail with incompatible versions.

**Symptom:**
```bash
ERROR: Package 'pdf2zh' requires a different Python: 3.9.0 not in '>=3.11,<=3.12'
```

**Solution:**
Install a compatible Python version and use it explicitly:

```bash
# Using uv with specific Python version
pip install uv
uv tool install --python 3.12 pdf2zh

# Or use pip with correct version
pip install pdf2zh
```

**Sources:** [README.md:97-120]()

### Windows Visual C++ Runtime Missing

On Windows, the executable or ONNX runtime may fail to launch without the Visual C++ Redistributable.

**Symptom:**
- `pdf2zh.exe` does not start.
- Error dialog: "The code execution cannot proceed because VCRUNTIME140.dll was not found".
- Console error: `OSError: Microsoft Visual C++ Redistributable is not installed`.

**Solution:**
Download and install [vc_redist.x64.exe](https://aka.ms/vs/17/release/vc_redist.x64.exe), then restart the application.

**Sources:** [README.md:166-169](), [pdf2zh/doclayout.py:10-19]()

---

## Network and Model Download Issues

### AI Model Download Failures

The DocLayout-YOLO ONNX model is required for layout analysis. Network restrictions may prevent automatic downloading.

**Symptom:**
```bash
Cannot connect to Hugging Face Hub
OSError: We couldn't connect to 'https://huggingface.co' to load this model
```

**Solution 1 - Use Mirror (China Users):**
Set the `HF_ENDPOINT` environment variable before running:
```bash
# Linux/macOS
export HF_ENDPOINT=https://hf-mirror.com
# Windows CMD
set HF_ENDPOINT=https://hf-mirror.com
```

**Solution 2 - Manual Model Selection:**
If you have a local ONNX model, you can specify it via the `--onnx` flag.

**Sources:** [pdf2zh/doclayout.py:8-129](), [README.md:224-241]()

---

## Translation Service Errors

### Proxy and Custom Endpoint Issues

When using OpenAI-compatible proxies (like Grok or local Ollama), configuration errors in `config.json` or environment variables are common.

```mermaid
graph TD
    subgraph "Configuration Space"
        A["config.json (~/.config/PDFMathTranslate/)"]
        B["Environment Variables"]
        C["CLI Arguments"]
    end

    subgraph "Code Entity Space"
        D["ConfigManager [pdf2zh/config.py]"]
        E["BaseTranslator [pdf2zh/translator.py]"]
        F["OpenAIlikedTranslator [pdf2zh/translator.py]"]
    end

    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    
    style F stroke-width:2px
```
**Sources:** [pdf2zh/config.py:1-50](), [pdf2zh/translator.py:1-100](), [docs/PROXY_CONFIGURATION.md:1-35]()

### Common Proxy Errors

| Error Message | Cause | Solution |
|--------------|---------|-------|
| `'str' object has no attribute 'choices'` | Proxy returns streaming format but code expects non-streaming. | Set `*_STREAM` to `"false"` in config. [docs/PROXY_CONFIGURATION.md:91-100]() |
| `Model not found` | Proxy doesn't recognize the model name. | Verify model name via `/v1/models` endpoint. [docs/PROXY_CONFIGURATION.md:79-89]() |
| `Connection error` or `404` | Incorrect Base URL. | Ensure URL ends with `/v1`. [docs/PROXY_CONFIGURATION.md:102-111]() |

---

## PDF Compatibility and Rendering

### Compatibility Mode

Some PDFs use non-standard structures that cause parsing failures in the default engine.

**Solution:** Use the `--compatible` (or `-cp`) flag to enable fallback parsing strategies.
```bash
pdf2zh document.pdf --compatible
```
**Sources:** [README.md:266](), [docs/ADVANCED.md:255-259]()

### Font Rendering (Boxes/Squares)

**Symptom:** Output PDF shows boxes (□) instead of characters.
**Cause:** The default font doesn't support the target language.

**Solution:** Specify a font that supports the character set (e.g., Source Han Serif for CJK).
```bash
export NOTO_FONT_PATH=/path/to/font.ttf
pdf2zh document.pdf -lo zh
```
**Sources:** [docs/ADVANCED.md:222-244]()

---

## Translation Cache Issues

The SQLite cache stores results to save costs and time. If translations are "stuck" on old versions, the cache may need clearing.

**Location:** `~/.cache/pdf2zh/cache.v1.db`

**Commands:**
- **Ignore for one run:** `pdf2zh document.pdf --ignore-cache`
- **Clear cache:** Delete the file in `~/.cache/pdf2zh/`

**Sources:** [docs/ADVANCED.md:16-16](), [docs/ADVANCED.md:265-274]()

---

## HTTP API and Backend Issues

The HTTP API relies on a Flask/Celery/Redis stack.

```mermaid
sequenceDiagram
    participant C as Client (curl)
    participant F as flask_app [pdf2zh/backend.py]
    participant R as Redis Broker
    participant W as celery_app [pdf2zh/backend.py]
    participant T as translate_stream [pdf2zh/__init__.py]

    C->>F: POST /v1/translate
    F->>R: Enqueue Task
    R->>W: Fetch Task
    W->>T: Execute Translation
    T-->>W: Return Bytes
    W->>R: Store Result
    C->>F: GET /v1/translate/<id>
    F->>R: Check Status
    F-->>C: Status: SUCCESS
```
**Sources:** [pdf2zh/backend.py:12-100](), [docs/APIS.md:41-94]()

**Common Backend Failures:**
1. **Redis not running:** Flask will fail to submit tasks. Ensure `redis-server` is active.
2. **Worker not started:** Tasks will stay in `PENDING` state. Run `pdf2zh --celery worker`.
3. **Task failed:** Check worker logs. Often due to missing environment variables for the selected service.

**Sources:** [docs/APIS.md:41-94](), [pdf2zh/backend.py:12-36]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pdf2zh/cache.py](pdf2zh/cache.py)
- [pdf2zh/config.py](pdf2zh/config.py)
- [pdf2zh/converter.py](pdf2zh/converter.py)
- [pdf2zh/high_level.py](pdf2zh/high_level.py)
- [pdf2zh/kernel/protocol.py](pdf2zh/kernel/protocol.py)
- [pdf2zh/kernel/registry.py](pdf2zh/kernel/registry.py)
- [pdf2zh/translator.py](pdf2zh/translator.py)
- [test/test_cache.py](test/test_cache.py)
- [test/test_translator.py](test/test_translator.py)

</details>



This glossary defines technical terms, internal components, and domain-specific jargon used within the PDFMathTranslate codebase.

## Core System Components

### pdf2zh
The primary entry point and package name for the tool. It refers to both the CLI utility and the underlying logic for converting English (or other language) PDFs to translated versions (typically Chinese, hence "zh") while preserving mathematical formulas and layout [README.md:25-26]().

### BabelDOC
An experimental translation backend and service integration. It is used as a high-level provider for document translation [README.md:84](). In the codebase, it provides assets such as tiro and noto fonts via `babeldoc.assets.assets` [pdf2zh/high_level.py:32]().

### DocLayout-YOLO
The layout analysis engine used to identify different regions of a PDF page (text, tables, figures, formulas). It uses a YOLO-based ONNX model to predict bounding boxes and classifications [pdf2zh/high_level.py:134-159]().

### OnnxModel
A wrapper class located in `pdf2zh.doclayout` that manages the loading and inference of the DocLayout-YOLO model. It supports different backends like CPU, CUDA, and DirectML [pdf2zh/high_level.py:28]().

### TranslateConverter
The central logic class that inherits from `PDFConverterEx`. It orchestrates the translation process by identifying text blocks, managing formula placeholders, and calling the designated `BaseTranslator` [pdf2zh/converter.py:132-148]().

### PDFConverterEx
An extension of the `pdfminer.six` `PDFConverter`. It overrides methods like `begin_page`, `end_page`, and `render_char` to capture precise character positioning (`cid`, `font`) and layout information during the parsing phase [pdf2zh/converter.py:49-116]().

### PDFPageInterpreterEx
A customized interpreter that works with `TranslateConverter` to process PDF pages. It is responsible for executing the rendering commands and building the `obj_patch` used for document reconstruction [pdf2zh/high_level.py:112-165]().

### BaseTranslator
An abstract base class for all translation service implementations (e.g., Google, OpenAI, Ollama). It handles caching logic via `TranslationCache` and provides the `translate()` method which subclasses implement via `do_translate()` [pdf2zh/translator.py:39-102]().

## Kernel System

The Kernel system provides a unified interface for different translation execution strategies.

### KernelRegistry
A thread-safe singleton that manages available translation kernels. It allows hot-pluggable switching between kernels like `fast` (Legacy) and `precise` (v2.0) [pdf2zh/kernel/registry.py:12-30]().

### KernelProtocol
A `typing.Protocol` defining the required interface for any kernel implementation, including `translate()` and `translate_async()` methods [pdf2zh/kernel/protocol.py:42-66]().

### TranslateRequest & TranslateResult
Data structures used to bridge CLI/API arguments to the kernels. `TranslateRequest` contains all configuration (service, lang, vfont, etc.), while `TranslateResult` holds the resulting PDF bytes or paths [pdf2zh/kernel/protocol.py:11-40]().

### LegacyKernel (fast)
The original translation pipeline using `pdfminer.six` and `PyMuPDF`. It is optimized for speed and is the default kernel [pdf2zh/kernel/registry.py:29]().

### PreciseKernel (precise)
The v2.0 translation kernel that uses an isolated environment for higher fidelity document reconstruction [README.md:65]().

## Translation & Layout Jargon

### vflag
A heuristic function within `TranslateConverter` used to detect if a specific font or character belongs to a mathematical formula. It matches against font name patterns like `(CM[^R]|MS.M|MT|Math)` or specific Unicode categories [pdf2zh/converter.py:191-210]().

### sstk / pstk
Internal stacks used during layout parsing:
*   **sstk (String Stack):** Stores the text content of the current paragraph [pdf2zh/converter.py:172]().
*   **pstk (Paragraph Stack):** Stores `Paragraph` objects containing metadata like coordinates and font size [pdf2zh/converter.py:173]().

### var / varl / varf
Stacks used for formula preservation:
*   **var:** Stores `LTChar` objects representing formula symbols [pdf2zh/converter.py:180]().
*   **varl:** Stores `LTLine` objects for formula-related lines (e.g., fraction bars) [pdf2zh/converter.py:181]().
*   **varf:** Stores vertical offsets for formula alignment [pdf2zh/converter.py:182]().

### Formula Placeholders
Temporary strings (e.g., `{v1}`, `{v2}`) inserted into text sent to LLMs to protect mathematical notation. The `BaseTranslator` generates these using `get_formular_placeholder()` [pdf2zh/translator.py:160-164]().

### Mono vs. Dual PDF
*   **Mono PDF:** A translated PDF containing only the target language.
*   **Dual PDF:** A bilingual PDF where the original and translated text are presented together (often side-by-side or interlined) [pdf2zh/kernel/protocol.py:36-37]().

### XREF Patching
A technique where the system creates new PDF cross-reference (XREF) entries to store translated content streams without destroying the original document structure [pdf2zh/high_level.py:160-164]().

### LANG_LINEHEIGHT_MAP
A configuration mapping (internal to reconstruction logic) that adjusts line spacing based on the target language's typographic requirements.

## Infrastructure & Configuration

### TranslationCache
A persistence layer using SQLite and the `peewee` ORM. It stores original text, translation, and "impact parameters" (model, language) to avoid redundant API calls [pdf2zh/cache.py:31-91]().

### ConfigManager
A singleton class that manages the `config.json` file located at `~/.config/PDFMathTranslate/config.json`. It handles environment variable overrides and service-specific API keys [pdf2zh/config.py:8-32]().

### WAL Mode
The `journal_mode` used for the SQLite cache (`Write-Ahead Logging`). It improves concurrency by allowing multiple readers and one writer simultaneously [pdf2zh/cache.py:103]().

### vfont / vchar
Regex patterns provided by the user to manually include/exclude specific fonts or characters from the formula detection logic [pdf2zh/converter.py:150-151]().

### CoT Removal
Logic specifically for LLMs (like DeepSeek or Ollama) to strip "Chain of Thought" content (text between `<think>` tags) from the final translation result [test/test_translator.py:185-192]().

### MCP & Celery
*   **MCP:** Model Context Protocol server implementation for integration with AI agents like Claude Desktop.
*   **Celery:** A task queue used by the HTTP API for asynchronous processing of large PDF files.

---

## Architecture Diagrams

### Translation Data Flow
This diagram maps the natural language process of "Translating a PDF" to the internal code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
    PDF["Input PDF Document"]
    UserReq["Translation Request"]
    Result["Translated PDF"]
    end

    subgraph "Code Entity Space"
    TR["TranslateRequest"]
    KC["KernelRegistry"]
    TC["TranslateConverter"]
    BT["BaseTranslator"]
    Cache["TranslationCache (SQLite)"]
    ONNX["OnnxModel (Layout)"]
    
    UserReq --> TR
    TR --> KC
    KC --> TC
    TC --> ONNX
    TC --> BT
    BT --> Cache
    TC --> Result
    end

    style PDF stroke-dasharray: 5 5
    style Result stroke-dasharray: 5 5
```
**Sources:** [pdf2zh/kernel/protocol.py:11-40](), [pdf2zh/kernel/registry.py:12-30](), [pdf2zh/converter.py:132-148](), [pdf2zh/translator.py:39-60]()

### Parser Internal State
This diagram shows how `TranslateConverter` manages internal stacks to differentiate between text and formulas.

```mermaid
graph LR
    subgraph "Parsing Logic (TranslateConverter)"
    RC["render_char()"]
    VF["vflag()"]
    
    subgraph "Text Stacks"
    SSTK["sstk (Strings)"]
    PSTK["pstk (Paragraphs)"]
    end
    
    subgraph "Formula Stacks"
    VAR["var (Symbols)"]
    VARL["varl (Lines)"]
    end
    
    RC --> VF
    VF -- "is_formula=False" --> SSTK
    VF -- "is_formula=False" --> PSTK
    VF -- "is_formula=True" --> VAR
    VF -- "is_formula=True" --> VARL
    end
```
**Sources:** [pdf2zh/converter.py:82-116](), [pdf2zh/converter.py:172-183](), [pdf2zh/converter.py:191-210]()