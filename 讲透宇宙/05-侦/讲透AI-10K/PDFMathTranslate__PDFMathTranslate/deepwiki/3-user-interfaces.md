<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 3 User Interfaces · fetched 2026-11-19 -->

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

