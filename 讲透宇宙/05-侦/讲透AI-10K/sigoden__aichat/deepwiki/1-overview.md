<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)

</details>



## Purpose

This document provides a high-level introduction to the aichat codebase, explaining its architecture, core components, and capabilities. It serves as an entry point for understanding how the system is structured and how its major subsystems interact.

For detailed information about specific subsystems:
- Configuration and state management: see [Configuration System](#3)
- LLM provider integration: see [Model Registry and Provider System](#4)  
- Execution modes: see [Operational Modes](#5)
- Advanced AI features: see [AI Agents](#8) and [RAG System](#9)

**Sources:** [README.md:1-172](), [Cargo.toml:1-99]()

---

## What is AIChat?

AIChat is a command-line interface tool for interacting with Large Language Models (LLMs). It provides a unified interface to over 20 AI providers, three execution modes (one-shot commands, interactive REPL, and HTTP server), and advanced features including Retrieval-Augmented Generation (RAG), AI Agents, and function calling capabilities.

The application is implemented in Rust using asynchronous I/O (`tokio`), with the main entry point at [src/main.rs]().

**Key Characteristics:**
- **Multi-provider support**: Abstracts 20+ LLM providers behind a unified `Client` trait
- **Flexible execution**: Supports CMD (one-shot), REPL (interactive), and Server (HTTP API) modes
- **Advanced AI capabilities**: RAG, agents, function calling, and sessions
- **Rich I/O**: Handles text, files, URLs, command outputs, and streaming responses
- **Terminal-aware**: Provides markdown rendering with syntax highlighting when appropriate

**Sources:** [README.md:1-27](), [src/main.rs:1-50](), [Cargo.toml:5-6]()

---

## Core Architecture

The following diagram shows the primary systems and their relationships:

```mermaid
graph TB
    Main["main()<br/>src/main.rs"]
    
    subgraph "Configuration Layer"
        Config["Config<br/>GlobalConfig<br/>Arc<RwLock<Config>><br/>src/config/mod.rs"]
        Models["models.yaml<br/>Model Registry"]
        ConfigFile["config.yaml<br/>User Settings"]
    end
    
    subgraph "Execution Modes"
        CMD["cmd()<br/>src/main.rs"]
        REPL["Repl::run()<br/>src/repl/mod.rs"]
        Server["serve()<br/>src/serve.rs"]
    end
    
    subgraph "AI Provider Layer"
        ClientTrait["Client trait<br/>src/client/common.rs"]
        OpenAI["OpenAIClient"]
        Compatible["OpenAICompatibleClient"]
        Others["Gemini, Claude, etc."]
    end
    
    subgraph "Advanced Features"
        Agent["Agent<br/>src/config/agent.rs"]
        Rag["Rag<br/>src/rag/mod.rs"]
        Function["Functions<br/>src/function.rs"]
        Session["Session<br/>src/config/session.rs"]
    end
    
    subgraph "I/O Processing"
        Input["Input<br/>src/config/input.rs"]
        Render["RenderStream<br/>src/render/stream.rs"]
    end
    
    Main --> Config
    Config --> CMD
    Config --> REPL
    Config --> Server
    
    CMD --> Input
    REPL --> Input
    Server --> Input
    
    Input --> ClientTrait
    
    ClientTrait --> OpenAI
    ClientTrait --> Compatible
    ClientTrait --> Others
    
    ClientTrait --> Render
    
    Config --> Agent
    Config --> Rag
    Config --> Function
    Config --> Session
    
    Models --> Config
    ConfigFile --> Config
    
    Agent --> Function
    Agent --> Rag
    
    Input --> Rag
```

**Architecture Overview:**

The architecture follows a layered design with `Config` (wrapped in `Arc<RwLock<Config>>`) as the central coordination point. The system initializes through [src/main.rs](), which loads configuration from multiple sources ([models.yaml](), [config.yaml](), environment variables) and determines which execution mode to enter based on CLI arguments.

The **Execution Modes** layer provides three distinct operational patterns, all sharing the same underlying infrastructure. The **AI Provider Layer** abstracts provider-specific implementations behind a common `Client` trait, enabling seamless provider switching. The **Advanced Features** layer implements optional enhancements (agents, RAG, functions, sessions) that compose together. The **I/O Processing** layer handles multi-form input and streaming output with terminal-aware rendering.

**Sources:** [src/main.rs:1-100](), [src/config/mod.rs:1-100](), [src/client/common.rs:1-50]()

---

## Execution Modes

AIChat supports three distinct execution modes, determined at startup based on CLI arguments:

### Execution Mode Selection

```mermaid
graph LR
    Start["CLI Arguments<br/>Cli::parse()"]
    
    CheckServe{"`--serve`<br/>flag?"}
    CheckText{"`text`<br/>argument?"}
    
    ServerMode["serve()<br/>HTTP Server Mode<br/>src/serve.rs"]
    CMDMode["cmd()<br/>One-shot CMD Mode<br/>src/main.rs:cmd()"]
    REPLMode["Repl::run()<br/>Interactive REPL Mode<br/>src/repl/mod.rs"]
    
    Start --> CheckServe
    CheckServe -->|Yes| ServerMode
    CheckServe -->|No| CheckText
    CheckText -->|Present| CMDMode
    CheckText -->|Empty| REPLMode
```

**Mode Characteristics:**

| Mode | Entry Function | Use Case | State Persistence |
|------|---------------|----------|-------------------|
| **CMD** | `cmd()` in [src/main.rs]() | One-shot queries, shell integration, piping | Stateless |
| **REPL** | `Repl::run()` in [src/repl/mod.rs]() | Interactive conversations, debugging | Session-based |
| **Server** | `serve()` in [src/serve.rs]() | API proxy, web interfaces | Per-request |

### CMD Mode
Executes a single query and exits. Supports shell execution mode (`-e` flag) where the LLM output is treated as a shell command. Input can come from CLI arguments, stdin, files, or URLs.

**Key functions:** `cmd()` at [src/main.rs:200-300](), `Input::from_files()` at [src/config/input.rs:100-200]()

### REPL Mode
Provides an interactive terminal session with features like command history, tab completion, multi-line input, and session management. Uses the `reedline` library for terminal control.

**Key struct:** `Repl` at [src/repl/mod.rs:50-150]()

### Server Mode
Launches an HTTP server exposing OpenAI-compatible API endpoints (`/v1/chat/completions`, `/v1/embeddings`, `/v1/rerank`) plus web interfaces (playground, arena). Built on `hyper` and supports Server-Sent Events (SSE) for streaming.

**Key function:** `serve()` at [src/serve.rs:50-200]()

**Sources:** [src/main.rs:180-250](), [src/repl/mod.rs:1-100](), [src/serve.rs:1-100]()

---

## Configuration System

The `Config` struct, wrapped in `Arc<RwLock<Config>>`, serves as the application's central state manager. It maintains:

- Active model selection
- Active role (optional prompt template)
- Active session (optional conversation history)
- Active RAG (optional document corpus)
- Active agent (optional agent configuration)

Configuration sources (in order of precedence):
1. CLI arguments
2. Environment variables  
3. `.env` file
4. `config.yaml` file
5. `models.yaml` file (for model registry)

**State Flags:**

The `StateFlags` bitflags at [src/config/mod.rs:800-850]() track which optional features are active:

```rust
bitflags! {
    StateFlags: u32 {
        ROLE    = 0b0001
        SESSION = 0b0010
        RAG     = 0b0100
        AGENT   = 0b1000
    }
}
```

These flags ensure mutual exclusivity where needed and enable conditional behavior in commands and message building.

**Sources:** [src/config/mod.rs:1-200](), [src/config/mod.rs:800-850]()

---

## Provider Integration

### Multi-Provider Architecture

AIChat abstracts 20+ AI providers through a registration system centered on the `Client` trait:

```mermaid
graph TB
    subgraph "Registration System"
        Macro["register_client! macro<br/>src/client/mod.rs"]
        Models["models.yaml<br/>Provider Definitions"]
    end
    
    subgraph "Client Trait"
        Trait["Client trait<br/>src/client/common.rs"]
        Methods["chat_completions()<br/>chat_completions_streaming()<br/>embeddings()<br/>rerank()"]
        Trait --> Methods
    end
    
    subgraph "Native Implementations"
        OpenAI["OpenAIClient<br/>src/client/openai.rs"]
        Gemini["GeminiClient<br/>src/client/gemini.rs"]
        Claude["ClaudeClient<br/>src/client/claude.rs"]
        Vertex["VertexAIClient<br/>src/client/vertexai.rs"]
        Bedrock["BedrockClient<br/>src/client/bedrock.rs"]
    end
    
    subgraph "Compatible Providers"
        Compatible["OpenAICompatibleClient<br/>src/client/openai_compatible.rs"]
        Providers["17+ Providers:<br/>Groq, Deepseek, Perplexity,<br/>OpenRouter, etc."]
        Compatible -.->|"Adapts"| Providers
    end
    
    Macro --> Trait
    Models --> Macro
    
    Trait --> OpenAI
    Trait --> Gemini
    Trait --> Claude
    Trait --> Vertex
    Trait --> Bedrock
    Trait --> Compatible
```

**Provider Categories:**

1. **Native implementations**: Have provider-specific code (OpenAI, Gemini, Claude, VertexAI, Bedrock, Azure, Cohere, etc.)
2. **OpenAI-compatible**: Share implementation via `OpenAICompatibleClient` (Groq, Deepseek, OpenRouter, etc.)

The `register_client!` macro at [src/client/mod.rs:50-150]() generates initialization code that maps provider names to their config structs and client constructors. Each provider is defined in [models.yaml]() with properties like:

- `type`: Provider identifier (e.g., `openai`, `gemini`)
- `api_base`: Base URL for API calls
- `models`: List of available models with capabilities
- `supports_vision`, `supports_function_calling`: Feature flags

**Sources:** [src/client/mod.rs:1-200](), [src/client/common.rs:1-100](), [src/client/openai_compatible.rs:1-50](), [models.yaml:1-100]()

---

## Advanced Features Overview

### AI Agents

Agents combine instructions, tools (function calling), and documents (RAG) into reusable configurations. The `Agent` struct at [src/config/agent.rs]() represents the CLI equivalent of OpenAI's GPTs.

**Formula:** `Agent = Instructions + Tools + Documents`

Agents are defined in `.yaml` files in the `agents/` directory and loaded dynamically. They support:
- Custom prompts/instructions
- Function calling (tool use)
- RAG integration (document context)
- Variable systems (shared and session-scoped)

**Sources:** [src/config/agent.rs:1-200](), [README.md:102-106]()

### RAG (Retrieval-Augmented Generation)

The RAG system at [src/rag/mod.rs]() implements hybrid search combining:
- **HNSW index** (via `hnsw_rs` crate): Semantic vector search
- **BM25 index** (via `bm25` crate): Keyword-based search
- **Reciprocal Rank Fusion**: Combines results from both indexes
- **Reranking** (optional): Uses a reranker model to refine results

RAGs are defined in the `rags/` directory with document collections and configuration.

**Sources:** [src/rag/mod.rs:1-100](), [Cargo.toml:58-66]()

### Function Calling

The function system at [src/function.rs]() enables LLMs to invoke external tools. Functions are declared with JSON Schema parameter definitions, and the system:
1. Sends function declarations to the LLM
2. Receives `ToolCall` responses with function name and arguments
3. Executes functions via `run_llm_function()` 
4. Returns results back to the LLM

This enables workflows where the LLM can query APIs, run commands, or access external systems.

**Sources:** [src/function.rs:1-200]()

### Session Management

Sessions at [src/config/session.rs]() maintain conversation history with:
- **Auto-compression**: When message count exceeds threshold, older messages are compressed via LLM
- **Auto-naming**: Sessions automatically generate names based on content
- **Persistence**: Conversations saved to disk for later resumption

**Sources:** [src/config/session.rs:1-150]()

---

## Input Processing

The `Input` struct at [src/config/input.rs]() unifies six input types:

| Input Type | Example | Processing |
|------------|---------|------------|
| Plain text | `aichat "hello"` | Direct string |
| Local files | `aichat -f doc.pdf` | Loaded via document loaders |
| Directories | `aichat -f ./docs/` | Recursive glob expansion |
| Remote URLs | `aichat -f https://example.com` | HTTP fetch + HTML extraction |
| Commands | ```aichat -f `git diff` ``` | Execute command, capture output |
| Last reply | `.file %%` (REPL) | Reference previous AI response |

**Document Loaders:**

The system includes loaders for various file types (PDF, DOCX, Excel, etc.) that extract text content. Images are base64-encoded and included inline for vision-capable models.

**Message Building:**

`Input::build_messages()` at [src/config/input.rs:300-500]() constructs the final message array sent to the LLM, incorporating:
- Session history (if active)
- Role system message (if active)
- RAG context (if search performed)
- Current user input

**Sources:** [src/config/input.rs:1-500]()

---

## Rendering System

The rendering system at [src/render/stream.rs]() handles streaming LLM responses with terminal-aware formatting:

```mermaid
graph LR
    SseHandler["SseHandler<br/>Event Producer<br/>src/client/*/stream.rs"]
    Channel["UnboundedChannel<br/>SseEvent"]
    RenderStream["render_stream()<br/>src/render/stream.rs"]
    
    Detect{Is TTY?<br/>Highlight?}
    
    Markdown["MarkdownRender<br/>Syntax Highlighting<br/>Raw Terminal Mode"]
    Raw["Raw Output<br/>Direct print!"]
    
    SseHandler --> Channel
    Channel --> RenderStream
    RenderStream --> Detect
    
    Detect -->|Yes| Markdown
    Detect -->|No| Raw
```

**Rendering Modes:**

1. **Markdown Rendering** (interactive terminals):
   - Enables raw terminal mode for cursor control
   - Accumulates text buffer
   - Applies syntax highlighting via `syntect`
   - Updates display incrementally
   - Supports abort via `AbortSignal`

2. **Raw Rendering** (pipes/files):
   - Direct stdout writes
   - No formatting
   - Scriptable output

**Sources:** [src/render/stream.rs:1-300](), [src/render/markdown.rs:1-200]()

---

## Technology Stack

### Core Dependencies

| Dependency | Purpose | Key Usage |
|------------|---------|-----------|
| `tokio` | Async runtime | HTTP clients, concurrent operations |
| `reqwest` | HTTP client | Provider API calls |
| `reedline` | Terminal UI | REPL readline implementation |
| `clap` | CLI parsing | Argument parsing with derive macros |
| `serde` / `serde_json` | Serialization | Config parsing, API requests/responses |
| `hyper` | HTTP server | Server mode implementation |
| `syntect` | Syntax highlighting | Markdown code block rendering |
| `hnsw_rs` | Vector search | RAG semantic search |
| `bm25` | Keyword search | RAG keyword matching |

### Key Design Patterns

1. **Arc<RwLock<T>>**: Shared mutable state (Config)
2. **Trait-based abstraction**: Client trait for providers
3. **Macro-based registration**: `register_client!` for providers
4. **Channel-based streaming**: `UnboundedChannel` for SSE events
5. **Bitflags**: StateFlags for feature tracking

**Sources:** [Cargo.toml:13-99]()

---

## Project Structure

```
src/
├── main.rs                  # Entry point, mode selection
├── config/
│   ├── mod.rs              # GlobalConfig, core state
│   ├── agent.rs            # Agent definitions
│   ├── session.rs          # Session management
│   ├── role.rs             # Role system
│   └── input.rs            # Input processing
├── client/
│   ├── mod.rs              # Provider registration
│   ├── common.rs           # Client trait
│   ├── openai.rs           # OpenAI implementation
│   └── [other providers]   # Provider implementations
├── repl/
│   └── mod.rs              # REPL implementation
├── serve.rs                # HTTP server mode
├── function.rs             # Function calling system
├── rag/
│   └── mod.rs              # RAG implementation
└── render/
    ├── stream.rs           # Streaming renderer
    └── markdown.rs         # Markdown rendering
```

**Sources:** [src/main.rs:1-10](), file structure observation

---

## Next Steps

For deeper understanding of specific subsystems:

- **Configuration details**: [Configuration System](#3) covers `Config` initialization, state management, and the prelude system
- **Provider integration**: [Model Registry and Provider System](#4) explains `models.yaml` structure and provider patterns
- **REPL features**: [Interactive REPL Mode](#5.2) documents commands, keybindings, and interactive features
- **Agent development**: [AI Agents](#8) details agent composition, variables, and tool integration
- **RAG implementation**: [RAG System](#9) covers document ingestion, hybrid search, and reranking

**Sources:** Table of contents provided in context

---

