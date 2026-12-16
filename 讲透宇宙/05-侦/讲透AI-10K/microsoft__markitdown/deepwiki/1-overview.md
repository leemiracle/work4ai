<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/markitdown · page 1 Overview · fetched 2026-11-19 -->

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

