<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/signed-commits.yml](.github/workflows/signed-commits.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.ja.md](README.ja.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [adk/python/pyproject.toml](adk/python/pyproject.toml)
- [core/CONTRIBUTING.md](core/CONTRIBUTING.md)
- [core/package.json](core/package.json)
- [core/tsconfig.json](core/tsconfig.json)
- [extensions/CONTRIBUTING.md](extensions/CONTRIBUTING.md)
- [extensions/assistant-extension/README.md](extensions/assistant-extension/README.md)
- [extensions/assistant-extension/package.json](extensions/assistant-extension/package.json)
- [extensions/assistant-extension/tsconfig.json](extensions/assistant-extension/tsconfig.json)
- [extensions/conversational-extension/package.json](extensions/conversational-extension/package.json)
- [extensions/download-extension/package.json](extensions/download-extension/package.json)
- [extensions/llamacpp-extension/package.json](extensions/llamacpp-extension/package.json)
- [extensions/mlx-extension/package.json](extensions/mlx-extension/package.json)
- [extensions/rag-extension/package.json](extensions/rag-extension/package.json)
- [extensions/vector-db-extension/package.json](extensions/vector-db-extension/package.json)
- [packages/adk/package.json](packages/adk/package.json)
- [src-tauri/CONTRIBUTING.md](src-tauri/CONTRIBUTING.md)
- [src-tauri/plugins/CONTRIBUTING.md](src-tauri/plugins/CONTRIBUTING.md)
- [web-app/CONTRIBUTING.md](web-app/CONTRIBUTING.md)
- [web-app/package.json](web-app/package.json)
- [yarn.lock](yarn.lock)

</details>



## Purpose and Scope

This document provides a high-level technical introduction to the Jan application codebase, its architecture, and primary systems. It covers what Jan is, its key features, the overall system design, technology stack, and repository organization across the monorepo.

Jan is an open-source ChatGPT alternative that runs AI models locally with full privacy and control [README.md:1-27](). Built using Tauri (Rust) for native desktop integration with a React frontend (`web-app`), Jan provides a desktop application for macOS, Windows, and Linux [README.md:58-85]().

Sources: [README.md:1-27](), [README.md:58-85]()

## Key Features

| Feature | Description | Code / Extension Reference |
|---------|-------------|----------------------------|
| **Local AI Models** | Download and run LLMs (Llama, Gemma, Qwen, etc.) locally from HuggingFace [README.md:92]() | `[extensions/llamacpp-extension/package.json:1-51]()` |
| **Cloud Integration** | Connect to OpenAI, Anthropic, Mistral, and other cloud providers [README.md:93]() | `[web-app/package.json:14-21]()` |
| **Custom Assistants** | Create specialized AI assistants with custom instructions [README.md:94]() | `[extensions/assistant-extension/package.json:1-36]()` |
| **OpenAI-Compatible API** | Local API server running at `localhost:1337` [README.md:95]() | `[README.md:95]()` |
| **Model Context Protocol** | MCP integration for tool execution and agentic workflows [README.md:96]() | `[README.md:96]()` |
| **Privacy First** | Full offline capability ensuring data sovereignty [README.md:97]() | `[README.md:97]()` |

Sources: [README.md:90-98](), [web-app/package.json:14-21](), [extensions/llamacpp-extension/package.json:1-51](), [extensions/assistant-extension/package.json:1-36]()

## Repository Structure

Jan is organized as a monorepo managed via Yarn workspaces, separating frontend UI, core TypeScript SDK, modular extensions, native Tauri backend plugins, and documentation [CONTRIBUTING.md:109-132]().

```
jan/
├── web-app/                      # React frontend UI (Vite, TanStack Router)
├── core/                         # TypeScript SDK & Extension system (@janhq/core)
├── extensions/                   # Modular JS/TS extensions (llamacpp, assistant, etc.)
├── src-tauri/                    # Rust backend and native Tauri plugins
│   ├── src/                      # Core Rust backend modules
│   └── plugins/                  # Tauri native plugins (hardware, llamacpp, rag)
├── packages/                     # Shared packages and ADK
└── docs/                         # Documentation website
```

Sources: [CONTRIBUTING.md:109-132](), [core/package.json:1-53](), [web-app/package.json:1-149]()

## High-Level Architecture

Jan implements a layered architecture bridging the React frontend (`web-app`) to low-level native OS capabilities through Tauri Inter-Process Communication (IPC) [CONTRIBUTING.md:15-75]().

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserAction["UserChatRequest"]
        UIStream["MarkdownStreamRender"]
    end

    subgraph "Code Entity Space"
        WebApp["@janhq/web-app<br/>web-app/package.json"]
        CoreSDK["@janhq/core<br/>core/package.json"]
        Extensions["extensions/<br/>llamacpp-extension"]
        TauriBackend["src-tauri/<br/>src/lib.rs"]
        TauriPlugins["src-tauri/plugins/<br/>tauri-plugin-llamacpp"]
    end

    UserAction --> WebApp
    WebApp --> CoreSDK
    CoreSDK --> Extensions
    Extensions -- "invoke()" --> TauriBackend
    TauriBackend --> TauriPlugins
    TauriPlugins --> UIStream
```

Sources: [CONTRIBUTING.md:15-75](), [web-app/package.json:25-28](), [core/package.json:1-3]()

## Inference Architecture

Inference requests are routed from the React UI through extension interfaces down to the Tauri backend plugins and native binaries.

### Inference Data Flow Diagram

```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["PromptInput"]
        Response["TokenStream"]
    end

    subgraph "Code Entity Space"
        Service["ServiceHub"]
        LlamaExt["@janhq/llamacpp-extension<br/>package.json"]
        IPC["tauri::generate_handler!<br/>src-tauri/src/lib.rs"]
        Plugin["tauri-plugin-llamacpp<br/>plugin.rs"]
        Binary["llama-server"]
    end

    Prompt --> Service
    Service --> LlamaExt
    LlamaExt -- "fetch-retry" --> IPC
    IPC --> Plugin
    Plugin --> Binary
    Binary --> Response
```

Sources: [extensions/llamacpp-extension/package.json:1-51](), [CONTRIBUTING.md:77-108]()

## Technology Stack

Jan relies on a modern multi-language stack to guarantee high-performance local AI execution:
- **Frontend**: React 19, Vite, TanStack Router, Zustand, Vercel AI SDK (`@ai-sdk/react`), Streamdown [web-app/package.json:14-149]().
- **Core SDK**: `@janhq/core` providing extension management and RxJS event bus [core/package.json:1-53]().
- **Backend**: Rust via Tauri 2.x framework, managing native process execution and window states [CONTRIBUTING.md:52-74]().
- **Inference Engines**: `llama.cpp` (C++) via `tauri-plugin-llamacpp`, and MLX (Swift) for Apple Silicon via `tauri-plugin-mlx` [extensions/llamacpp-extension/package.json:1-51](), [extensions/mlx-extension/package.json:1-42]().

Sources: [web-app/package.json:14-149](), [core/package.json:1-53](), [extensions/llamacpp-extension/package.json:1-51](), [extensions/mlx-extension/package.json:1-42]()

## Development Workflow and Requirements

Developers can set up the workspace and launch the application locally using Yarn workspaces and Make targets [README.md:103-133]().

- **Prerequisites**: Node.js ≥ 20.0.0, Yarn ≥ 4.5.3, Make ≥ 3.81, Rust toolchain [README.md:103-109]().
- **Build & Run**: Executing `make dev` installs dependencies, builds core packages, and starts the development server [README.md:111-120]().

Sources: [README.md:103-133]()

---

