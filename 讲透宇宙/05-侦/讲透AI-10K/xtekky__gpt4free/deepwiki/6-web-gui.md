<!-- source: DeepWiki mcp.deepwiki.com · repo xtekky/gpt4free · page 6 Web GUI · fetched 2026-11-19 -->

# Web GUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [g4f/gui/__init__.py](g4f/gui/__init__.py)
- [g4f/gui/gui_parser.py](g4f/gui/gui_parser.py)
- [g4f/gui/run.py](g4f/gui/run.py)

</details>



## Purpose and Scope

The Web GUI provides a browser-based graphical user interface for interacting with AI models and providers through a Flask-based web application [g4f/gui/__init__.py:4-6](). By default, it serves at `http://localhost:8080/` and integrates the core request processing pipeline with a rich frontend application [g4f/gui/__init__.py:13-48](). 

This page serves as a high-level overview of the Web GUI architecture, execution entry points, and component layout. For detailed information on specific subsystems, refer to the child pages:
- **[Chat Interface](#6.1)**: User interface implementation, message streaming, conversation history, and client-side customization.
- **[File Management & Buckets](#6.2)**: Document upload workflows, bucket storage directories, and automated text extraction.
- **[Media Display & Download](#6.3)**: Image, video, and audio serving, thumbnail generation, media caching, and local URL management.
- **[Website Rendering & Caching](#6.4)**: Static asset serving, remote content fetching, template rendering, and version-based caching.

**Sources:** [g4f/gui/__init__.py:4-48](), [g4f/gui/run.py:10-23]()

## System Architecture

The Web GUI is split into two primary server-side layers managed by the application factory in `g4f/gui/__init__.py` [g4f/gui/__init__.py:13-38](): the **Website** server [g4f/gui/server/website.py]() which handles static assets and HTML templates, and the **Backend API** [g4f/gui/server/backend_api.py]() which handles chat completions, model lists, and streaming Server-Sent Events (SSE).

```mermaid
graph TB
    subgraph "Client"
        Browser["Browser Client"]
    end
    
    subgraph "Flask Application"
        AppFactory["get_gui_app()<br/>g4f/gui/__init__.py"]
        WebsiteRoutes["Website Class<br/>g4f/gui/server/website.py"]
        BackendRoutes["Backend_Api Class<br/>g4f/gui/server/backend_api.py"]
    end
    
    subgraph "Core G4F Services"
        CoreApi["Api Class<br/>g4f/gui/server/api.py"]
        ModelService["get_model_and_provider()<br/>g4f/client/service.py"]
        Tools["iter_run_tools()<br/>g4f/tools/run_tools.py"]
    end
    
    Browser -->|"GET /chat/ , /dist/"| WebsiteRoutes
    Browser -->|"POST /backend-api/v2/conversation"| BackendRoutes
    
    WebsiteRoutes -->|"serves static files"| AppFactory
    BackendRoutes -->|"_create_response_stream()"| CoreApi
    
    CoreApi -->|"resolve provider"| ModelService
    CoreApi -->|"execute tools & stream"| Tools
```

**Sources:** [g4f/gui/__init__.py:13-38](), [g4f/gui/server/backend_api.py:108-118]()

## Execution and Configuration

The GUI can be invoked programmatically or via command-line arguments using the CLI parser defined in `g4f/gui/gui_parser.py` [g4f/gui/gui_parser.py:7-35](). The entry point `run_gui_args` processes host, port, debug flags, ignored providers, and browser cookie paths before launching the server [g4f/gui/run.py:10-23]().

| Argument | Type | Default | Description |
|---|---|---|---|
| `--host` | `str` | `"0.0.0.0"` | Hostname for the Flask server [g4f/gui/gui_parser.py:9]() |
| `--port`, `-p` | `int` | `8080` | Port number to bind the server [g4f/gui/gui_parser.py:10]() |
| `--debug`, `-d` | `flag` | `False` | Enable debug mode and verbose logging [g4f/gui/gui_parser.py:11-13]() |
| `--ignore-cookie-files` | `flag` | `False` | Skip reading `.har` and browser cookie files [g4f/gui/gui_parser.py:15-18]() |
| `--cookie-browsers` | `list` | `[]` | Browsers to extract authentication cookies from [g4f/gui/gui_parser.py:29-34]() |

**Sources:** [g4f/gui/gui_parser.py:7-35](), [g4f/gui/run.py:10-23]()

---

## Sub-Topics Overview

### 6.1 Chat Interface
The chat interface provides the primary UI for interacting with conversational models. It handles message input, markdown rendering, code highlighting, reasoning block toggles (`<think>` extraction), and real-time Server-Sent Events (SSE) rendering. For details, see [Chat Interface](#6.1).

### 6.2 File Management & Buckets
The bucket system allows users to upload documents, images, and other reference files to isolated session directories (`buckets/{bucket_id}/`). Uploaded assets are processed, converted using tools like MarkItDown where appropriate, and injected into the conversation context. For details, see [File Management & Buckets](#6.2).

### 6.3 Media Display & Download
Generated images, audio files, and videos are saved locally via media utility handlers (`get_media_dir()`) and served back to the UI through dedicated routes. This module manages thumbnail caching, format validation, and on-demand media downloads. For details, see [Media Display & Download](#6.3).

### 6.4 Website Rendering & Caching
The website module manages the lifecycle of frontend assets, serving HTML templates, compiled JavaScript bundles (`/dist/`), and usage statistics pages. It implements multi-tier caching strategies and version-based directory validation to ensure stale assets are updated. For details, see [Website Rendering & Caching](#6.4).

**Sources:** [g4f/gui/__init__.py:13-38](), [g4f/gui/server/website.py:20-145](), [g4f/gui/server/backend_api.py:49-120]()

---

