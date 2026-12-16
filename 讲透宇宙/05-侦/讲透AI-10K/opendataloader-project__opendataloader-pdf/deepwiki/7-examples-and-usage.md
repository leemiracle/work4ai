<!-- source: DeepWiki mcp.deepwiki.com · repo opendataloader-project/opendataloader-pdf · page 7 Examples and Usage · fetched 2026-11-19 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [examples/python/batch/README.md](examples/python/batch/README.md)
- [examples/python/batch/batch_processing.py](examples/python/batch/batch_processing.py)
- [examples/python/batch/requirements.txt](examples/python/batch/requirements.txt)
- [node/opendataloader-pdf/src/cli.ts](node/opendataloader-pdf/src/cli.ts)
- [node/opendataloader-pdf/src/index.ts](node/opendataloader-pdf/src/index.ts)
- [python/opendataloader-pdf/src/opendataloader_pdf/__init__.py](python/opendataloader-pdf/src/opendataloader_pdf/__init__.py)
- [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py](python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py)

</details>



This page provides comprehensive examples and usage patterns for integrating `opendataloader-pdf` across different programming languages and build systems. It demonstrates practical implementation patterns for Python, Node.js, Java (Maven/Gradle), and direct CLI usage, including high-performance batch processing and AI-agent integrations.

For details on specific implementation areas, see the following child pages:
- [Java Examples](#7.1) — Document the Java example projects including Maven and Gradle (Groovy/Kotlin DSL) configurations and usage patterns.
- [RAG Integration and Batch Processing](#7.2) — Explain how to integrate OpenDataLoader PDF into RAG pipelines, covering batch processing patterns, LangChain integration, chunking strategies, and bounding-box-based citations.
- [MCP Server Integration](#7.3) — Document the `opendataloader-pdf-mcp` package that exposes PDF conversion as an MCP tool for AI agents like Claude Desktop and Cursor.

## Overview

The `opendataloader-pdf` system provides multiple integration paths through language-specific wrappers that all invoke the same underlying Java CLI. The examples demonstrate how to configure and execute PDF processing workflows across different development environments.

### Integration Architecture

The following diagram bridges the high-level language SDKs to the core Java execution entities.

**Language to Code Entity Mapping**

```mermaid
graph TD
    subgraph "Language SDKs (User Space)"
        PySDK["python: opendataloader_pdf.convert()"]
        NodeSDK["nodejs: @opendataloader/pdf convert()"]
        JavaSDK["java: OpenDataLoaderPDF.processFile()"]
    end
    
    subgraph "Core Execution (Code Entity Space)"
        ConfigClass["org.opendataloader.pdf.api.Config"]
        CoreAPI["org.opendataloader.pdf.api.OpenDataLoaderPDF"]
        CLIJar["opendataloader-pdf-cli.jar"]
    end
    
    subgraph "Example Implementations"
        BatchPy["examples/python/batch/batch_processing.py"]
        MCPServer["opendataloader-pdf-mcp"]
        LangChainEx["langchain_opendataloader_pdf.OpenDataLoaderPDFLoader"]
    end
    
    PySDK -- "spawns" --> CLIJar
    NodeSDK -- "spawns" --> CLIJar
    JavaSDK -- "calls" --> CoreAPI
    
    BatchPy --> PySDK
    MCPServer --> NodeSDK
    LangChainEx --> PySDK
    
    CLIJar -- "uses" --> ConfigClass
    CoreAPI -- "uses" --> ConfigClass
```

**Sources:** [README.md:42-61](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [node/opendataloader-pdf/src/index.ts:152-164](), [examples/python/batch/batch_processing.py:26-33]()

## Language-Specific Quick Start

The library is available on major package registries. All wrappers require Java 11+ to be available on the system `PATH` [README.md:44-46]().

### Python
Install via pip: `pip install -U opendataloader-pdf` [README.md:49]().
The `convert()` function in `opendataloader_pdf.wrapper` is the primary entry point, supporting lists of files or directories [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89]().

### Node.js / TypeScript
Install via npm: `npm install @opendataloader/pdf` [README.md:22]().
The package exports an async `convert()` function in `node/opendataloader-pdf/src/index.ts` mirroring the Python API [node/opendataloader-pdf/src/index.ts:152-164]().

### Java
The core logic resides in `opendataloader-pdf-core`. Developers can integrate the `OpenDataLoaderPDF` class directly for high-performance processing without process-spawning overhead [README.md:23-24]().

**Sources:** [README.md:21-24](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:79-89](), [node/opendataloader-pdf/src/index.ts:152-164]()

## Batch Processing and Performance

For large-scale document pipelines, batching multiple files into a single invocation is critical to avoid the overhead of repeated Java JVM startups [examples/python/batch/batch_processing.py:5-7]().

| Environment | Pattern | Performance Tip |
|:---|:---|:---|
| **Python** | `opendataloader_pdf.convert(input_path=[...])` | One JVM process handles all files in the list [examples/python/batch/batch_processing.py:28-33](). |
| **Node.js** | `await convert(['file1.pdf', 'dir/'], options)` | `executeJar` spawns one process for the entire array [node/opendataloader-pdf/src/index.ts:134-150](). |
| **CLI** | `opendataloader-pdf file1.pdf file2.pdf folder/` | Pass multiple positional arguments to the CLI [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:97-99](). |

**Sources:** [examples/python/batch/batch_processing.py:26-33](), [node/opendataloader-pdf/src/index.ts:134-150](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:92-104]()

## Hybrid Mode and AI Agents

OpenDataLoader PDF supports a hybrid mode for complex documents and an MCP server for AI agents.

**AI and Agent Integration Mapping**

```mermaid
graph LR
    subgraph "Agent Interfaces"
        MCP["opendataloader-pdf-mcp"]
        Claude["Claude Desktop / Cursor"]
    end

    subgraph "Processing Logic"
        Wrapper["Language Wrapper (Node/Py)"]
        JavaCore["Java Core (Local Path)"]
    end

    subgraph "AI Backends"
        HybridSrv["opendataloader-pdf-hybrid"]
        Docling["Docling / OCR"]
    end

    Claude --> MCP
    MCP --> Wrapper
    Wrapper --> JavaCore
    JavaCore -- "Triage: Complex" --> HybridSrv
    HybridSrv --> Docling
```

**Sources:** [README.md:30-33](), [python/opendataloader-pdf/src/opendataloader_pdf/wrapper.py:7-9](), [node/opendataloader-pdf/src/cli.ts:3-5]()

### Batch Example (Python)
```python
import opendataloader_pdf

# Efficiently process multiple files in one JVM instance
opendataloader_pdf.convert(
    input_path=["report1.pdf", "report2.pdf", "data_folder/"],
    output_dir="output/",
    format="markdown,json"
)
```
**Sources:** [examples/python/batch/batch_processing.py:28-33](), [README.md:52-61]()

## RAG and LangChain Integration

OpenDataLoader PDF is optimized for RAG pipelines, providing structured Markdown for chunking and JSON with bounding boxes for precise source citations [README.md:33]().

- **Markdown Output**: Preserves heading hierarchy and table structures for semantic chunking.
- **JSON Output**: Provides coordinates for every element, enabling "click-to-source" features in AI UIs.

For advanced RAG patterns, including the official LangChain integration, see [RAG Integration and Batch Processing](#7.2).

**Sources:** [README.md:33](), [README.md:71-73]()

---

