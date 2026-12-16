# Page: Overview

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

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.example.yaml](config.example.yaml)

</details>



This document covers the installation of AIChat and initial configuration required to begin using the tool. It includes installation methods, environment variable setup, configuration file creation, and provider authentication setup. For detailed configuration options and runtime behavior, see [Configuration File Reference](#3.1). For information about specific operational modes, see [Operational Modes](#6).

## Installation Methods

AIChat can be installed through multiple package managers or as a pre-built binary. The tool is distributed as a single executable with no runtime dependencies beyond the operating system.

### Package Manager Installation

```mermaid
graph LR
    subgraph "Package Managers"
        Cargo["cargo install aichat"]
        Brew["brew install aichat"]
        Pacman["pacman -S aichat"]
        Scoop["scoop install aichat"]
        Termux["pkg install aichat"]
    end
    
    subgraph "Binary Location"
        Binary["aichat executable"]
    end
    
    subgraph "System PATH"
        PATH["Added to $PATH"]
    end
    
    Cargo --> Binary
    Brew --> Binary
    Pacman --> Binary
    Scoop --> Binary
    Termux --> Binary
    
    Binary --> PATH
```

**Available Installation Methods:**

| Package Manager | Command | Platform |
|----------------|---------|----------|
| Cargo (Rust) | `cargo install aichat` | Cross-platform |
| Homebrew | `brew install aichat` | macOS, Linux |
| Pacman | `pacman -S aichat` | Arch Linux |
| Scoop | `scoop install aichat` | Windows |
| Termux | `pkg install aichat` | Android |

**Sources:** [README.md:11-17]()

### Pre-Built Binary Installation

Pre-built binaries are available from GitHub Releases for macOS, Linux, and Windows:

1. Download the appropriate binary from [GitHub Releases](https://github.com/sigoden/aichat/releases)
2. Extract the archive
3. Move the `aichat` executable to a directory in your `$PATH`

**Sources:** [README.md:19-21]()

## First Run and Initialization

On first execution, AIChat initializes its configuration directory and creates default configuration files. The entry point is the `main()` function in [src/main.rs](), which orchestrates the initialization sequence.

### Initialization Flow Diagram

```mermaid
graph TD
    main["main() entry point"]
    load_env_file["load_env_file()<br/>Load .env if exists"]
    Cli_parse["Cli::parse()<br/>Parse CLI arguments"]
    determine_mode{"Determine WorkingMode<br/>cli.serve? / text+files?"}
    
    WorkingMode_Serve["WorkingMode::Serve"]
    WorkingMode_Repl["WorkingMode::Repl"]
    WorkingMode_Cmd["WorkingMode::Cmd"]
    
    setup_logger["setup_logger(working_mode)"]
    Config_init["Config::init(is_interactive)"]
    
    subgraph "Config::init() internals"
        Config_load_file["Config::load_from_file()<br/>Parse config.yaml"]
        Config_load_dynamic["Config::load_dynamic()<br/>Load models.yaml + override"]
        Config_load_envs["Config::load_envs()<br/>Apply env vars"]
        Config_apply_prelude["Config::apply_prelude()<br/>Activate prelude"]
    end
    
    GlobalConfig["Arc<RwLock<Config>><br/>GlobalConfig"]
    
    run_serve["run_serve()"]
    run_repl["run_repl()"]
    run_cmd["run_cmd()"]
    
    main --> load_env_file
    load_env_file --> Cli_parse
    Cli_parse --> determine_mode
    
    determine_mode -->|"cli.serve == true"| WorkingMode_Serve
    determine_mode -->|"text.is_none() && files.is_empty()"| WorkingMode_Repl
    determine_mode -->|"has text or files"| WorkingMode_Cmd
    
    WorkingMode_Serve --> setup_logger
    WorkingMode_Repl --> setup_logger
    WorkingMode_Cmd --> setup_logger
    
    setup_logger --> Config_init
    
    Config_init --> Config_load_file
    Config_load_file --> Config_load_dynamic
    Config_load_dynamic --> Config_load_envs
    Config_load_envs --> Config_apply_prelude
    
    Config_apply_prelude --> GlobalConfig
    
    GlobalConfig --> run_serve
    GlobalConfig --> run_repl
    GlobalConfig --> run_cmd
```

### Initialization Code Path

The initialization sequence executes these code paths in order:

1. **Environment Loading** - [src/main.rs:36]() calls `load_env_file()` which loads `.env` from the config directory using `Config::config_dir()`
2. **CLI Parsing** - [src/main.rs:37]() invokes `Cli::parse()` from `clap` to parse command-line arguments into the `Cli` struct
3. **Mode Detection** - [src/main.rs:39-45]() determines `WorkingMode` enum variant:
   - `WorkingMode::Serve` if `cli.serve == true`
   - `WorkingMode::Repl` if no text/files provided
   - `WorkingMode::Cmd` if text or files are provided
4. **Logger Setup** - [src/main.rs:54]() calls `setup_logger(working_mode)` to configure `env_logger` based on execution mode
5. **Config Initialization** - [src/main.rs:55]() invokes `Config::init(is_interactive)` which:
   - Calls `Config::load_from_file()` to parse `config.yaml`
   - Calls `Config::load_dynamic()` to merge `models.yaml` and `models-override.yaml`
   - Calls `Config::load_envs()` to apply environment variable overrides
   - Calls `Config::apply_prelude()` to activate mode-specific preludes
6. **Config Wrapping** - Returns `Arc<RwLock<Config>>` as the `GlobalConfig` type alias

### Configuration Directory Location

The configuration directory is determined by `Config::config_dir()` in [src/config/mod.rs]():

| Platform | Path |
|----------|------|
| Linux/BSD | `~/.config/aichat/` |
| macOS | `~/Library/Application Support/aichat/` |
| Windows | `%APPDATA%\aichat\` |

**Override:** Set `AICHAT_CONFIG_DIR` environment variable to use a custom location.

**Sources:** [src/main.rs:34-61](), [src/config/mod.rs]()

## Environment Variables and .env File

AIChat supports environment-based configuration through a `.env` file in the config directory. This file is loaded before any other configuration processing occurs.

```mermaid
graph TD
    subgraph "Environment Sources"
        DotEnv[".env file<br/>in config directory"]
        SystemEnv["System environment variables"]
    end
    
    subgraph "Configuration Loading"
        LoadEnv["load_env_file()"]
        Priority{"Priority"}
    end
    
    subgraph "Runtime Configuration"
        GlobalConfig["GlobalConfig"]
        Clients["Client initialization"]
    end
    
    DotEnv --> LoadEnv
    SystemEnv --> Priority
    LoadEnv --> Priority
    
    Priority -->|"System env > .env"| GlobalConfig
    GlobalConfig --> Clients
```

### Common Environment Variables

| Variable | Purpose | Example |
|----------|---------|---------|
| `OPENAI_API_KEY` | OpenAI authentication | `sk-...` |
| `ANTHROPIC_API_KEY` | Claude (Anthropic) authentication | `sk-ant-...` |
| `GEMINI_API_KEY` | Google Gemini authentication | `...` |
| `AICHAT_CONFIG_DIR` | Override config directory location | `/custom/path` |
| `AICHAT_LIGHT_THEME` | Enable light color theme | `true` |
| `NO_COLOR` | Disable all color output | `1` |

**Provider-Specific Environment Variables:**

Each AI provider client can be configured via environment variables. The naming pattern follows `<PROVIDER>_API_KEY`, `<PROVIDER>_API_BASE`, etc. Examples from the codebase:

- `OPENAI_API_KEY`, `OPENAI_API_BASE`, `OPENAI_ORGANIZATION_ID`
- `ANTHROPIC_API_KEY`, `ANTHROPIC_API_BASE`
- `GEMINI_API_KEY`, `GEMINI_API_BASE`
- `AZURE_OPENAI_API_KEY`, `AZURE_OPENAI_API_BASE`
- `VERTEXAI_PROJECT_ID`, `VERTEXAI_LOCATION`, `VERTEXAI_ADC_FILE`
- `BEDROCK_ACCESS_KEY_ID`, `BEDROCK_SECRET_ACCESS_KEY`, `BEDROCK_REGION`

**Sources:** [src/main.rs:36](), [config.example.yaml:117-237]()

## Configuration File Structure

The primary configuration file is `config.yaml` located in the configuration directory. This file controls all runtime behavior and provider authentication.

### Configuration File Initialization

```mermaid
graph TD
    Config_init["Config::init(is_interactive)"]
    
    check_exists{"config.yaml exists?"}
    create_config["Create config.yaml<br/>from EXAMPLE_CONFIG"]
    load_from_file["Config::load_from_file()"]
    
    parse_yaml["parse config.yaml<br/>into Config struct"]
    
    load_dynamic["Config::load_dynamic()"]
    load_models["load models.yaml<br/>into models: Vec<ModelData>"]
    load_override["load models-override.yaml<br/>(if exists)"]
    merge_models["Merge model definitions"]
    
    build_registry["Build AllClients HashMap<br/>ClientType -> (ClientConfig, Vec<ModelData>)"]
    
    load_envs["Config::load_envs()<br/>Override from env vars"]
    apply_prelude["Config::apply_prelude()<br/>Activate repl_prelude/cmd_prelude"]
    
    ready["Config struct ready<br/>wrapped in Arc<RwLock<>>"]
    
    Config_init --> check_exists
    check_exists -->|"No"| create_config
    check_exists -->|"Yes"| load_from_file
    create_config --> load_from_file
    
    load_from_file --> parse_yaml
    
    parse_yaml --> load_dynamic
    
    load_dynamic --> load_models
    load_models --> load_override
    load_override --> merge_models
    
    merge_models --> build_registry
    
    build_registry --> load_envs
    load_envs --> apply_prelude
    apply_prelude --> ready
```

The `Config` struct is defined in [src/config/mod.rs]() and contains fields for:
- `model: Option<String>` - Active model identifier
- `clients: Vec<ClientConfig>` - Array of provider configurations
- `temperature`, `top_p` - LLM parameters
- `stream`, `save`, `keybindings` - Behavior settings
- `function_calling`, `mapping_tools`, `use_tools` - Function calling configuration
- `repl_prelude`, `cmd_prelude`, `agent_prelude` - Mode-specific preludes
- `save_session`, `compress_threshold` - Session management
- `rag_embedding_model`, `rag_reranker_model`, `rag_top_k` - RAG settings
- `highlight`, `light_theme`, `left_prompt`, `right_prompt` - Appearance
- Various other runtime flags

**Sources:** [src/config/mod.rs](), [config.example.yaml:1-318]()

### Configuration File Sections

The configuration file is divided into several logical sections:

| Section | Purpose | Key Settings |
|---------|---------|--------------|
| **llm** | Model selection and parameters | `model`, `temperature`, `top_p` |
| **behavior** | UI and interaction settings | `stream`, `save`, `keybindings`, `editor`, `wrap` |
| **function_calling** | Tool execution settings | `function_calling`, `mapping_tools`, `use_tools` |
| **prelude** | Default contexts per mode | `repl_prelude`, `cmd_prelude`, `agent_prelude` |
| **session** | Conversation persistence | `save_session`, `compress_threshold`, `summarize_prompt` |
| **rag** | Document retrieval settings | `rag_embedding_model`, `rag_reranker_model`, `rag_top_k`, `rag_template` |
| **appearance** | Visual customization | `highlight`, `light_theme`, `left_prompt`, `right_prompt` |
| **misc** | Miscellaneous settings | `serve_addr`, `user_agent`, `save_shell_history` |
| **clients** | Provider configurations | Array of client definitions |

**Sources:** [config.example.yaml:1-87]()

### Minimal Configuration Example

A minimal `config.yaml` requires only a client configuration:

```yaml
model: openai:gpt-4o

clients:
  - type: openai
    api_key: sk-your-key-here
```

**Sources:** [config.example.yaml:2](), [config.example.yaml:117-119]()

## Setting Up Your First Provider

AIChat supports over 20 AI providers through a unified client interface. The setup process involves configuring at least one provider in the `clients` section.

### Provider Configuration and Client Registry

```mermaid
graph TD
    config_yaml["config.yaml<br/>clients: Vec<ClientConfig>"]
    
    subgraph "ClientType Enum Variants"
        OpenAIType["ClientType::OpenAI"]
        GeminiType["ClientType::Gemini"]
        ClaudeType["ClientType::Claude"]
        OpenAICompatibleType["ClientType::OpenAICompatible"]
        AzureOpenAIType["ClientType::AzureOpenAI"]
        VertexAIType["ClientType::VertexAI"]
        BedrockType["ClientType::Bedrock"]
        CohereType["ClientType::Cohere"]
    end
    
    subgraph "ClientConfig Fields"
        client_type["type: String"]
        name["name: Option<String>"]
        api_key["api_key: Option<String>"]
        api_base["api_base: Option<String>"]
        models_field["models: Option<Vec<ModelConfig>>"]
        extra["extra: Option<ExtraConfig>"]
    end
    
    subgraph "AllClients Registry"
        all_clients["HashMap<ClientType, (ClientConfig, Vec<ModelData>)>"]
        register_client_macro["register_client! macro<br/>src/client/mod.rs"]
    end
    
    subgraph "Client Trait Implementations"
        OpenAIClient["OpenAIClient"]
        GeminiClient["GeminiClient"]
        ClaudeClient["ClaudeClient"]
        OpenAICompatibleClient["OpenAICompatibleClient"]
        AzureOpenAIClient["AzureOpenAIClient"]
        VertexAIClient["VertexAIClient"]
        BedrockClient["BedrockClient"]
        CohereClient["CohereClient"]
    end
    
    config_yaml --> client_type
    client_type --> OpenAIType
    client_type --> GeminiType
    client_type --> ClaudeType
    client_type --> OpenAICompatibleType
    client_type --> AzureOpenAIType
    client_type --> VertexAIType
    client_type --> BedrockType
    client_type --> CohereType
    
    OpenAIType --> register_client_macro
    GeminiType --> register_client_macro
    ClaudeType --> register_client_macro
    OpenAICompatibleType --> register_client_macro
    
    register_client_macro --> all_clients
    
    all_clients --> OpenAIClient
    all_clients --> GeminiClient
    all_clients --> ClaudeClient
    all_clients --> OpenAICompatibleClient
    all_clients --> AzureOpenAIClient
    all_clients --> VertexAIClient
    all_clients --> BedrockClient
    all_clients --> CohereClient
```

The client registration process uses the `register_client!` macro in [src/client/mod.rs]() to map each `ClientType` enum variant to its corresponding `ClientConfig` struct and `Client` trait implementation. The `Config` struct maintains an `AllClients` HashMap that maps each registered `ClientType` to a tuple of `(ClientConfig, Vec<ModelData>)`.

**Client Type Mapping:**

| `ClientType` Variant | Implementation | Config Struct | Source File |
|---------------------|----------------|---------------|-------------|
| `OpenAI` | `OpenAIClient` | `OpenAIConfig` | [src/client/openai.rs]() |
| `Gemini` | `GeminiClient` | `GeminiConfig` | [src/client/gemini.rs]() |
| `Claude` | `ClaudeClient` | `ClaudeConfig` | [src/client/claude.rs]() |
| `OpenAICompatible` | `OpenAICompatibleClient` | `OpenAICompatibleConfig` | [src/client/openai_compatible.rs]() |
| `AzureOpenAI` | `AzureOpenAIClient` | `AzureOpenAIConfig` | [src/client/azure_openai.rs]() |
| `VertexAI` | `VertexAIClient` | `VertexAIConfig` | [src/client/vertexai.rs]() |
| `Bedrock` | `BedrockClient` | `BedrockConfig` | [src/client/bedrock.rs]() |
| `Cohere` | `CohereClient` | `CohereConfig` | [src/client/cohere.rs]() |

**Sources:** [src/client/mod.rs](), [src/config/mod.rs](), [config.example.yaml:89-318]()

### OpenAI Provider Setup

The most common provider configuration is OpenAI:

```yaml
clients:
  - type: openai
    api_base: https://api.openai.com/v1    # Optional
    api_key: sk-your-api-key-here
    organization_id: org-xxx                # Optional
```

The `api_key` can also be provided via the `OPENAI_API_KEY` environment variable.

**Sources:** [config.example.yaml:117-120]()

### OpenAI-Compatible Provider Setup

Many providers implement the OpenAI API specification. These use the `openai-compatible` type:

```yaml
clients:
  - type: openai-compatible
    name: ollama                            # Distinguishes this client
    api_base: http://localhost:11434/v1
    api_key: optional                       # Some providers don't require this
    models:
      - name: llama3.1
        max_input_tokens: 128000
        supports_function_calling: true
      - name: llama3.2-vision
        max_input_tokens: 131072
        supports_vision: true
```

**18 OpenAI-Compatible Providers Supported:**

- `ollama`, `groq`, `mistral`, `deepseek`, `github`, `openrouter`, `perplexity`, `xai`, `ai21`, `cloudflare`, `ernie`, `qianwen`, `hunyuan`, `moonshot`, `zhipuai`, `minimax`, `deepinfra`, `voyageai`

**Sources:** [config.example.yaml:123-139]()

### Provider-Specific Authentication Examples

**Google Gemini:**
```yaml
clients:
  - type: gemini
    api_base: https://generativelanguage.googleapis.com/v1beta
    api_key: your-gemini-key
```

**Anthropic Claude:**
```yaml
clients:
  - type: claude
    api_base: https://api.anthropic.com/v1
    api_key: sk-ant-your-key
```

**Azure OpenAI:**
```yaml
clients:
  - type: azure-openai
    api_base: https://{RESOURCE}.openai.azure.com
    api_key: your-azure-key
    models:
      - name: gpt-4o                        # Deployment name
        max_input_tokens: 128000
        supports_vision: true
        supports_function_calling: true
```

**VertexAI (Google Cloud):**
```yaml
clients:
  - type: vertexai
    project_id: your-project-id
    location: us-central1
    adc_file: /path/to/application_default_credentials.json
```

**AWS Bedrock:**
```yaml
clients:
  - type: bedrock
    access_key_id: AKIA...
    secret_access_key: your-secret
    region: us-east-1
    session_token: optional-temporary-token
```

**Sources:** [config.example.yaml:142-236]()

## Verifying Installation

After installation and configuration, verify that AIChat is working correctly:

### Basic Verification Steps

After installation and configuration, verify AIChat functionality using these CLI commands:

```mermaid
graph TD
    subgraph "CLI Verification Commands"
        info_cmd["aichat --info"]
        list_models_cmd["aichat --list-models"]
        list_roles_cmd["aichat --list-roles"]
        list_sessions_cmd["aichat --list-sessions"]
        test_query["aichat 'hello'"]
        repl_mode["aichat<br/>(no args)"]
    end
    
    subgraph "Code Execution Paths"
        info_handler["if cli.info:<br/>config.sys_info()"]
        list_models_handler["if cli.list_models:<br/>config.list_models()"]
        list_roles_handler["if cli.list_roles:<br/>config.list_roles()"]
        list_sessions_handler["if cli.list_sessions:<br/>config.list_sessions()"]
        cmd_mode["WorkingMode::Cmd<br/>run_cmd()"]
        repl_start["WorkingMode::Repl<br/>run_repl()"]
    end
    
    subgraph "Expected Output"
        sys_info["System info:<br/>- config_dir<br/>- model<br/>- role/session/rag/agent<br/>- state flags"]
        models_list["Available models:<br/>provider:model-name<br/>from AllClients registry"]
        roles_list["List of roles:<br/>from roles/ directory"]
        sessions_list["List of sessions:<br/>from sessions/ directory"]
        llm_response["LLM response text"]
        repl_prompt["Interactive prompt<br/>> or custom left_prompt"]
    end
    
    info_cmd --> info_handler
    list_models_cmd --> list_models_handler
    list_roles_cmd --> list_roles_handler
    list_sessions_cmd --> list_sessions_handler
    test_query --> cmd_mode
    repl_mode --> repl_start
    
    info_handler --> sys_info
    list_models_handler --> models_list
    list_roles_handler --> roles_list
    list_sessions_handler --> sessions_list
    cmd_mode --> llm_response
    repl_start --> repl_prompt
```

**1. Display System Information (`--info`):**

```bash
aichat --info
```

Displays current configuration state including:
- Configuration directory path
- Active model
- Active role, session, RAG, or agent (if any)
- State flags

**Code path:** [src/main.rs:155-158]() calls `config.sys_info()` which prints formatted output.

**2. List Available Models (`--list-models`):**

```bash
aichat --list-models
```

Lists all chat models from configured providers in the format `provider:model-name`. Models are retrieved from the `AllClients` registry built during `Config::init()`.

**Code path:** [src/main.rs:71-76]() calls `config.list_models()`.

**3. List Roles (`--list-roles`):**

```bash
aichat --list-roles
```

Lists available roles from the `roles/` directory.

**Code path:** [src/main.rs:85-90]() calls `config.list_roles()`.

**4. List Sessions (`--list-sessions`):**

```bash
aichat --list-sessions
```

Lists saved sessions from the `sessions/` directory.

**Code path:** [src/main.rs:77-84]() calls `config.list_sessions()`.

**5. Test Basic Query (CMD Mode):**

```bash
aichat "What is 2+2?"
```

Sends a one-shot query in CMD mode. The text is processed by `run_cmd()` which:
- Creates an `Input` struct from the text
- Calls `create_client()` to get a `Client` trait object
- Invokes `call_chat_completions()` or `call_chat_completions_streaming()`
- Outputs the response

**Code path:** [src/main.rs:39-45]() determines `WorkingMode::Cmd`, then [src/main.rs]() calls `run_cmd()`.

**6. Enter REPL Mode:**

```bash
aichat
```

Launches the interactive REPL. You should see the prompt (default `> ` or customized `left_prompt`). Type `.help` to display available REPL commands.

**Code path:** [src/main.rs:39-45]() determines `WorkingMode::Repl`, then calls `run_repl()` in [src/repl/mod.rs]().

**Sources:** [src/main.rs:39-158](), [src/repl/mod.rs](), [src/config/mod.rs]()

### Common Configuration Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| `No API key found` | Missing or incorrect API key | Set environment variable or add `api_key` to client config |
| `No model specified` | No default model configured | Add `model: provider:model-name` to config.yaml |
| `Client not found` | Provider not configured | Add client configuration to `clients` array |
| `Connection timeout` | Network or API base URL issue | Check `api_base` URL and network connectivity |
| `Invalid API key` | Incorrect authentication | Verify API key with provider dashboard |

**Sources:** [config.example.yaml:89-120]()

## Configuration Directory Structure

After initialization, the configuration directory (obtained via `Config::config_dir()`) contains:

```
~/.config/aichat/
├── config.yaml                 # Main configuration file (Config struct)
├── models.yaml                 # Provider model catalog (ModelData array)
├── models-override.yaml        # Local model customizations (optional)
├── .env                        # Environment variables (loaded by load_env_file())
├── roles/                      # Custom role definitions (Role struct)
│   └── *.md                    # Role files in markdown format
├── sessions/                   # Saved conversation sessions (Session struct)
│   └── *.yaml                  # Session files with message history
├── rags/                       # RAG document collections (Rag struct)
│   └── {rag-name}/
│       ├── .rag/               # RAG metadata and indexes
│       │   ├── index.json      # RagData serialization
│       │   ├── bm25.bin        # BM25 keyword index
│       │   └── hnsw.bin        # HNSW vector index
│       └── {documents}         # Ingested document files
├── agents/                     # Agent definitions (Agent struct)
│   └── {agent-name}/
│       ├── index.yaml          # AgentDefinition (instructions, variables, documents)
│       ├── config.yaml         # AgentConfig overrides (optional)
│       ├── functions.json      # Function declarations (FunctionDeclaration array)
│       └── bin/                # Executable tool scripts
├── functions/                  # Global function tools
│   ├── functions.json          # Global FunctionDeclaration array
│   └── bin/                    # Global tool scripts
└── macros/                     # Saved command macros
    └── *.txt                   # Macro definitions (series of REPL commands)
```

**Directory Creation:**

These directories are created on-demand when features are first used:
- `roles/` - Created when first role is saved
- `sessions/` - Created when first session is saved
- `rags/` - Created when first RAG is initialized
- `agents/` - Created when first agent is created
- `functions/` - Created when global functions are configured
- `macros/` - Created when first macro is saved

**File Format Summary:**

| File | Format | Struct Type | Source |
|------|--------|-------------|--------|
| `config.yaml` | YAML | `Config` | [src/config/mod.rs]() |
| `models.yaml` | YAML | `Vec<ModelData>` | Built-in, synced from upstream |
| `models-override.yaml` | YAML | `Vec<ModelData>` | User-created |
| `roles/*.md` | Markdown | `Role` | [src/config/role.rs]() |
| `sessions/*.yaml` | YAML | `Session` | [src/config/session.rs]() |
| `rags/{name}/.rag/index.json` | JSON | `RagData` | [src/rag/mod.rs]() |
| `agents/{name}/index.yaml` | YAML | `AgentDefinition` | [src/config/agent.rs]() |
| `agents/{name}/config.yaml` | YAML | `AgentConfig` | [src/config/agent.rs]() |
| `functions.json` | JSON | `Vec<FunctionDeclaration>` | [src/function.rs]() |
| `macros/*.txt` | Plain text | Command sequence | [src/repl/mod.rs]() |

**Sources:** [src/config/mod.rs](), [src/config/role.rs](), [src/config/session.rs](), [src/config/agent.rs](), [src/rag/mod.rs](), [src/function.rs](), [README.md:153-164]()

## Next Steps

After successful installation and setup:

- **Learn the REPL:** See [Interactive REPL Mode](#6.2) for available commands and features
- **Configure a Role:** See [Role System](#3.3) to customize LLM behavior
- **Set up RAG:** See [RAG System](#9) to integrate external documents
- **Create an Agent:** See [Agent System](#8) for advanced automation
- **Explore Function Calling:** See [Function Calling and Tool Execution](#8.3) for tool integration

**Sources:** [README.md:153-165]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config/mod.rs](src/config/mod.rs)
- [src/main.rs](src/main.rs)

</details>



This page explains the high-level architectural design of aichat, focusing on how the major structural components interact. It covers the central role of `GlobalConfig`, the three operational modes (CMD, REPL, Server), the multi-provider client abstraction layer, and the data flow patterns that connect these systems.

For detailed information about specific subsystems, see:
- Application startup and initialization: [Application Entry and Initialization](#2.1)
- Configuration system internals: [Configuration System](#3)
- Individual operational mode details: [Operational Modes](#5)
- Client implementation details: [LLM Client System](#7)

## Architectural Overview

AIChat follows a **hub-and-spoke architecture** where `GlobalConfig` serves as the central coordination point for all major subsystems. The application supports three distinct execution modes (CMD, REPL, Server), all sharing the same underlying client abstraction layer and configuration state.

### System Component Diagram

```mermaid
graph TB
    subgraph "Entry Layer"
        main["main.rs::main()"]
        cli["Cli::parse()"]
        init["Config::init()"]
    end
    
    subgraph "Central Coordination"
        globalconfig["GlobalConfig<br/>Arc&lt;RwLock&lt;Config&gt;&gt;"]
        config["Config struct<br/>• model: Model<br/>• role: Option&lt;Role&gt;<br/>• session: Option&lt;Session&gt;<br/>• rag: Option&lt;Arc&lt;Rag&gt;&gt;<br/>• agent: Option&lt;Agent&gt;<br/>• functions: Functions"]
        
        globalconfig --> config
    end
    
    subgraph "Execution Modes"
        cmd["start_directive()<br/>One-shot execution"]
        repl["Repl::run()<br/>Interactive loop"]
        serve["serve::run()<br/>HTTP server"]
    end
    
    subgraph "Client Abstraction"
        input["Input::from_*<br/>Message builder"]
        client["Client trait<br/>20+ implementations"]
        api["call_chat_completions()<br/>call_chat_completions_streaming()"]
    end
    
    subgraph "Output Layer"
        render["render_stream()<br/>MarkdownRender"]
        output["stdout/HTTP response"]
    end
    
    main --> cli
    cli --> init
    init --> globalconfig
    
    globalconfig --> cmd
    globalconfig --> repl
    globalconfig --> serve
    
    cmd --> input
    repl --> input
    serve --> input
    
    input --> client
    client --> api
    api --> render
    render --> output
    
    globalconfig -.->|"reads state"| input
    globalconfig -.->|"updates state"| api
    
    style globalconfig fill:#f9f9f9,stroke:#333,stroke-width:3px
    style config fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/main.rs:1-383](), [src/config/mod.rs:99-243]()

## Core Components

### GlobalConfig: The Application Nerve Center

The `GlobalConfig` type is defined as `Arc<RwLock<Config>>` and serves as the single source of truth for all application state. It is thread-safe (via `Arc`) and supports concurrent read/write access (via `RwLock` from the `parking_lot` crate).

**Key characteristics:**
- **Shared ownership**: All subsystems hold a reference to the same `GlobalConfig` instance
- **Runtime mutability**: Configuration can be modified during execution (e.g., via REPL `.set` commands)
- **State coordination**: Manages mutually exclusive states (role, session, RAG, agent) via `StateFlags`

The `Config` struct contains over 50 fields organized into several categories:

| Category | Fields | Purpose |
|----------|--------|---------|
| **Model Configuration** | `model_id`, `temperature`, `top_p` | LLM parameters |
| **Operational Flags** | `dry_run`, `stream`, `save`, `function_calling` | Runtime behavior |
| **Active Components** | `role`, `session`, `rag`, `agent` | Current execution context |
| **Sub-configurations** | `clients`, `functions`, `document_loaders` | Provider configs and tools |
| **Metadata** | `working_mode`, `last_message`, `model` | Runtime state |

**Sources:** [src/config/mod.rs:99-243]()

### Working Modes

AIChat operates in one of three mutually exclusive modes, determined at startup:

```rust
pub enum WorkingMode {
    Cmd,    // One-shot command execution
    Repl,   // Interactive Read-Eval-Print Loop
    Serve,  // HTTP server
}
```

**Mode determination logic** ([src/main.rs:37-45]()):
1. If `--serve` flag is present → `WorkingMode::Serve`
2. Else if no text input and no files → `WorkingMode::Repl`
3. Otherwise → `WorkingMode::Cmd`

Each mode uses the same underlying systems but differs in:
- **State persistence**: CMD is stateless, REPL maintains session state, Server has per-request state
- **Input sources**: CMD uses CLI args, REPL uses interactive input, Server uses HTTP requests
- **Output handling**: CMD writes to stdout, REPL uses terminal rendering, Server sends HTTP responses

**Sources:** [src/main.rs:37-45](), [src/config/mod.rs:163]()

### Client Abstraction Layer

The client system provides a uniform interface to 20+ AI providers through the `Client` trait. This abstraction is defined in [src/client/common.rs]() and implemented by provider-specific structs.

**Core trait methods:**
- `chat_completions()` - Blocking completion requests
- `chat_completions_streaming()` - Streaming completion requests via Server-Sent Events (SSE)
- `embeddings()` - Generate text embeddings (for RAG)
- `rerank()` - Rerank search results (for RAG)

**Client creation pattern:**
```rust
// Input::create_client() determines which provider to use
let client = input.create_client()?;

// All calls go through generic functions
call_chat_completions(&input, print_output, extract_code, 
                     client.as_ref(), abort_signal).await?
```

The system supports two integration patterns:
1. **Native implementations**: Custom clients for OpenAI, Gemini, Claude, etc.
2. **OpenAI-compatible**: Single `OpenAICompatibleClient` handles 17+ compatible providers

**Sources:** [src/client/common.rs](), [src/client/mod.rs](), [src/main.rs:202-216]()

## Data Flow Through the System

The following diagram shows how data flows from user input to LLM response across all three operational modes:

```mermaid
graph LR
    subgraph "Input Stage"
        user_input["User Input<br/>(CLI/REPL/HTTP)"]
        input_construct["Input::from_*<br/>• text<br/>• files<br/>• last_message"]
        message_build["Input::build_messages()<br/>Returns Vec&lt;Message&gt;"]
    end
    
    subgraph "Enhancement Stage"
        rag_check{"RAG active?"}
        rag_search["Rag::search()<br/>Hybrid vector+keyword"]
        patch_input["Input::patch()<br/>Add context"]
    end
    
    subgraph "Execution Stage"
        client_create["Input::create_client()"]
        prepare_data["prepare_completion_data()"]
        api_call["Provider API<br/>(HTTP request)"]
    end
    
    subgraph "Response Stage"
        sse_handler["SseHandler<br/>(if streaming)"]
        render["render_stream()/<br/>render_output()"]
        tool_check{"Tool calls?"}
        tool_eval["ToolCall evaluation"]
    end
    
    subgraph "State Update"
        save_state["Config::after_chat_completion()<br/>• Update session<br/>• Store last_message"]
    end
    
    user_input --> input_construct
    input_construct --> message_build
    message_build --> rag_check
    
    rag_check -->|"Yes"| rag_search
    rag_search --> patch_input
    patch_input --> client_create
    
    rag_check -->|"No"| client_create
    
    client_create --> prepare_data
    prepare_data --> api_call
    api_call --> sse_handler
    sse_handler --> render
    render --> tool_check
    
    tool_check -->|"Yes"| tool_eval
    tool_eval -->|"Recursive call"| message_build
    
    tool_check -->|"No"| save_state
    
    style input_construct fill:#f9f9f9,stroke:#333,stroke-width:2px
    style rag_search fill:#f9f9f9,stroke:#333,stroke-width:2px
    style api_call fill:#f9f9f9,stroke:#333,stroke-width:2px
    style render fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/main.rs:195-233](), [src/config/input.rs](), [src/client/common.rs]()

### Input Construction Patterns

The `Input` struct has multiple construction methods to support different input sources:

| Method | Use Case | Source Location |
|--------|----------|-----------------|
| `Input::from_str()` | Plain text input | [src/config/input.rs]() |
| `Input::from_files()` | Files, URLs, commands | [src/config/input.rs]() |
| `Input::from_files_with_spinner()` | Files with progress indicator | [src/config/input.rs]() |

All construction paths eventually call `Input::build_messages()`, which:
1. Gathers session history (if in session)
2. Applies role instructions (if role is active)
3. Adds agent context (if agent is active)
4. Constructs the final `Vec<Message>` for the API

**Sources:** [src/config/input.rs]()

## State Management Pattern

AIChat uses a **bitflag-based state tracking system** to enforce mutual exclusivity and validate operations. The `StateFlags` struct tracks which high-level components are currently active:

```rust
bitflags! {
    pub struct StateFlags: u32 {
        const ROLE         = 0b00000001;
        const SESSION      = 0b00000010;
        const SESSION_EMPTY= 0b00000100;
        const RAG          = 0b00001000;
        const AGENT        = 0b00010000;
    }
}
```

**State computation** ([src/config/mod.rs:433-454]()):
```rust
pub fn state(&self) -> StateFlags {
    let mut flags = StateFlags::empty();
    if let Some(session) = &self.session {
        if session.is_empty() {
            flags |= StateFlags::SESSION_EMPTY;
        } else {
            flags |= StateFlags::SESSION;
        }
        if session.role_name().is_some() {
            flags |= StateFlags::ROLE;
        }
    } else if self.role.is_some() {
        flags |= StateFlags::ROLE;
    }
    if self.agent.is_some() {
        flags |= StateFlags::AGENT;
    }
    if self.rag.is_some() {
        flags |= StateFlags::RAG;
    }
    flags
}
```

### State Transition Rules

The following diagram illustrates valid state transitions and constraints:

```mermaid
graph TB
    empty["Empty State<br/>(default)"]
    role["Role Active"]
    session["Session Active"]
    session_role["Session + Role"]
    rag["RAG Active"]
    agent["Agent Active"]
    agent_session["Agent + Session"]
    
    empty -->|".role"| role
    empty -->|".session"| session
    empty -->|".rag"| rag
    empty -->|".agent"| agent
    
    role -->|".session"| session_role
    session -->|".role"| session_role
    
    empty -.->|"blocked"| agent_session
    agent -->|".session"| agent_session
    
    rag -.->|"mutually exclusive"| agent
    agent -.->|"includes RAG"| agent_session
    
    session_role -->|".exit role"| session
    session_role -->|".exit session"| role
    agent_session -->|".exit session"| agent
    agent -->|".exit agent"| empty
    
    style empty fill:#f9f9f9,stroke:#333,stroke-width:2px
    style agent fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key constraints:**
- **Agents and manual RAG are mutually exclusive**: Agents can define their own RAG, but you cannot use `.rag` while in an agent
- **Sessions can have roles**: A session can optionally have a role attached, creating a `SESSION + ROLE` state
- **Agents can have sessions**: Agent sessions track conversation history within the agent's context

**Sources:** [src/config/mod.rs:433-454](), [src/repl/mod.rs]()

## Component Interaction Patterns

### The RoleLike Trait

AIChat uses the `RoleLike` trait to provide a uniform interface for entities that can configure LLM behavior (roles, sessions, agents):

```rust
pub trait RoleLike {
    fn model(&self) -> &Model;
    fn temperature(&self) -> Option<f64>;
    fn top_p(&self) -> Option<f64>;
    fn use_tools(&self) -> Option<&str>;
    fn set_model(&mut self, model: Model);
    fn set_temperature(&mut self, value: Option<f64>);
    fn set_top_p(&mut self, value: Option<f64>);
    fn set_use_tools(&mut self, value: Option<String>);
}
```

This enables polymorphic access to configuration:

```rust
// Config::current_model() uses RoleLike hierarchy
pub fn current_model(&self) -> &Model {
    if let Some(session) = self.session.as_ref() {
        session.model()  // Session implements RoleLike
    } else if let Some(agent) = self.agent.as_ref() {
        agent.model()    // Agent implements RoleLike
    } else if let Some(role) = self.role.as_ref() {
        role.model()     // Role implements RoleLike
    } else {
        &self.model      // Fallback to global model
    }
}
```

**Sources:** [src/config/role.rs](), [src/config/mod.rs:502-512]()

### Abort Signal Pattern

All async operations use an `AbortSignal` (from the `tokio` ecosystem) to support graceful cancellation:

```rust
// Created at application start
let abort_signal = create_abort_signal();

// Passed through all async operations
Config::use_agent(&config, agent, session, abort_signal.clone()).await?;
Rag::init(config, name, path, docs, abort_signal.clone()).await?;
call_chat_completions(&input, true, false, client, abort_signal).await?;
```

This enables:
- **Ctrl+C handling**: User can interrupt long-running operations
- **Timeout support**: Operations can be canceled after a duration
- **Graceful shutdown**: Server mode can cleanly shut down pending requests

**Sources:** [src/main.rs:64](), [src/utils/mod.rs]()

### Function Calling Recursion

When the LLM returns tool calls, the system recursively calls `start_directive()` to evaluate tools and continue the conversation:

```rust
async fn start_directive(
    config: &GlobalConfig,
    input: Input,
    code_mode: bool,
    abort_signal: AbortSignal,
) -> Result<()> {
    // ... make API call ...
    let (output, tool_results) = call_chat_completions(...).await?;
    
    // Recursive call if tools were invoked
    if !tool_results.is_empty() {
        start_directive(
            config,
            input.merge_tool_results(output, tool_results),
            code_mode,
            abort_signal,
        )
        .await?;
    }
    
    Ok(())
}
```

This pattern supports multi-turn tool interactions without explicit loops, maintaining clean separation between conversation logic and tool execution.

**Sources:** [src/main.rs:195-233]()

## Initialization Sequence Summary

The application initialization follows this sequence:

1. **Parse CLI arguments** (`Cli::parse()`)
2. **Determine working mode** (CMD/REPL/Server)
3. **Initialize GlobalConfig** (`Config::init()`)
   - Load config file or create interactively
   - Load environment variables
   - Setup model registry
   - Load functions/tools
4. **Apply mode-specific setup**
   - CMD: Process flags and create input
   - REPL: Initialize `Repl` struct and start loop
   - Server: Start HTTP server with routes
5. **Execute primary workflow**

For detailed initialization flow, see [Application Entry and Initialization](#2.1).

**Sources:** [src/main.rs:34-193](), [src/config/mod.rs:246-287]()

---

# Page: Application Entry and Initialization

# Application Entry and Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/mod.rs](src/config/mod.rs)
- [src/main.rs](src/main.rs)

</details>



This document details the startup sequence of aichat, from program entry through `GlobalConfig` initialization to operational mode dispatch. It covers environment loading, CLI parsing, working mode determination, and the initialization pipeline that prepares the application state.

For information about the three operational modes (CMD, REPL, Server), see [Operational Modes](#5). For details on the configuration system itself, see [Configuration System](#3).

## Overview

The application entry point follows a linear initialization pipeline:

1. Load environment variables from `.env` file
2. Parse command-line arguments
3. Determine working mode (CMD, REPL, or Serve)
4. Initialize logging subsystem
5. Initialize `GlobalConfig` (the central state object)
6. Execute mode-specific startup logic

The entire initialization is synchronous except for `Config::init()`, which is async to support potential network operations during setup.

## Entry Point and Environment Loading

```mermaid
graph TD
    main["main()<br/>src/main.rs:34-61"]
    loadEnv["load_env_file()<br/>config/mod.rs:2422-2439"]
    envFile[".env file<br/>AICHAT_CONFIG_DIR/.env"]
    parseCli["Cli::parse()<br/>Parse command-line args"]
    determineMode["Determine WorkingMode<br/>Serve | Repl | Cmd"]
    setupLog["setup_logger()<br/>main.rs:352-383"]
    initConfig["Config::init()<br/>config/mod.rs:246-287"]
    runMain["run()<br/>main.rs:63-193"]
    
    main --> loadEnv
    loadEnv --> envFile
    envFile --> parseCli
    parseCli --> determineMode
    determineMode --> setupLog
    setupLog --> initConfig
    initConfig --> runMain
    
    parseCli --> cliText["cli.text()"]
    parseCli --> cliFlags["cli.serve, cli.file,<br/>cli.agent, etc."]
```

**Entry Point: `main()` Function**

The `main()` function at [src/main.rs:34-61]() orchestrates the entire startup sequence. It is an async function using the `tokio::main` macro, enabling async operations during initialization.

**Environment File Loading**

Before any other initialization, [src/main.rs:36]() calls `load_env_file()` [src/config/mod.rs:2422-2439](), which:
- Locates the `.env` file at `Config::env_file()` (typically `~/.config/aichat/.env`)
- Parses each line for `KEY=VALUE` pairs
- Calls `env::set_var()` to populate environment variables
- Ignores comments (lines starting with `#`) and empty lines

This allows users to set persistent configuration via environment variables without modifying shell profiles.

Sources: [src/main.rs:34-61](), [src/config/mod.rs:2422-2439]()

## CLI Parsing and Working Mode Determination

```mermaid
graph TB
    cliParse["Cli::parse()"]
    
    checkServe{"cli.serve.is_some()?"}
    checkFiles{"text.is_none() &&<br/>cli.file.is_empty()?"}
    
    modeServe["WorkingMode::Serve"]
    modeRepl["WorkingMode::Repl"]
    modeCmd["WorkingMode::Cmd"]
    
    infoFlag["info_flag = cli.info ||<br/>cli.sync_models ||<br/>cli.list_models ||<br/>cli.list_roles ||<br/>cli.list_agents ||<br/>cli.list_rags ||<br/>cli.list_macros ||<br/>cli.list_sessions"]
    
    cliParse --> checkServe
    checkServe -->|Yes| modeServe
    checkServe -->|No| checkFiles
    checkFiles -->|Yes| modeRepl
    checkFiles -->|No| modeCmd
    
    cliParse --> infoFlag
    
    modeServe --> toInit["Pass to Config::init()"]
    modeRepl --> toInit
    modeCmd --> toInit
    infoFlag --> toInit
```

**Working Mode Logic**

The working mode determination at [src/main.rs:39-45]() follows strict precedence:

1. **Serve Mode**: If `cli.serve` is present (with optional address)
2. **REPL Mode**: If no text input and no files specified
3. **CMD Mode**: Otherwise (text or files provided)

**Info Flag**

The `info_flag` at [src/main.rs:46-53]() indicates that the command is informational (listing resources, showing info) rather than interactive. When `info_flag` is true, certain validation steps in `Config::init()` are skipped to allow inspecting configuration even if it's incomplete.

Sources: [src/main.rs:37-55](), [src/config/mod.rs:99-175]()

## Logger Initialization

```mermaid
graph LR
    setupLogger["setup_logger(is_serve)"]
    
    logConfig["Config::log_config(is_serve)<br/>config/mod.rs:460-488"]
    
    determineLevel{"Determine log_level"}
    envVar["AICHAT_LOG_LEVEL env var"]
    debugDefault["Debug build: LevelFilter::Debug"]
    serveDefault["Serve mode: LevelFilter::Info"]
    offDefault["Otherwise: LevelFilter::Off"]
    
    determinePath{"Determine log_path"}
    envPath["AICHAT_LOG_PATH env var"]
    servePath["Serve: None (stdout)"]
    otherPath["Other: ~/.config/aichat/aichat.log"]
    
    setupLogger --> logConfig
    logConfig --> determineLevel
    determineLevel --> envVar
    determineLevel --> debugDefault
    determineLevel --> serveDefault
    determineLevel --> offDefault
    
    logConfig --> determinePath
    determinePath --> envPath
    determinePath --> servePath
    determinePath --> otherPath
    
    determineLevel --> createLogger["SimpleLogger or WriteLogger"]
    determinePath --> createLogger
```

The `setup_logger()` function at [src/main.rs:352-383]() configures the logging subsystem using the `simplelog` crate. Key behaviors:

- **Log Level**: Determined by `AICHAT_LOG_LEVEL` env var, or defaults based on build type and mode
- **Log Path**: `AICHAT_LOG_PATH` env var, or `~/.config/aichat/aichat.log` for non-serve modes
- **Filter**: Uses `AICHAT_LOG_FILTER` or defaults to `aichat` (or `aichat::serve` in serve mode)
- **Format**: Custom timestamp format with millisecond precision

Sources: [src/main.rs:352-383](), [src/config/mod.rs:460-488]()

## GlobalConfig Initialization Pipeline

```mermaid
graph TB
    initStart["Config::init(working_mode, info_flag)<br/>config/mod.rs:246-287"]
    
    configPath["Config::config_file()<br/>~/.config/aichat/config.yaml"]
    
    checkExists{"config_path.exists()?"}
    
    checkEnvProvider{"Check AICHAT_PROVIDER<br/>or AICHAT_PLATFORM"}
    
    loadFromFile["load_from_file(&config_path)<br/>Parse YAML into Config struct"]
    
    loadDynamic["load_dynamic(&provider)<br/>Generate dynamic config"]
    
    createConfig["create_config_file(&config_path)<br/>Interactive setup"]
    
    setMode["config.working_mode = working_mode<br/>config.info_flag = info_flag"]
    
    setupFunc["setup() closure"]
    
    loadEnvs["config.load_envs()<br/>config/mod.rs:2248-2381"]
    
    setWrap["config.set_wrap(&wrap)"]
    
    loadFunctions["config.load_functions()<br/>config/mod.rs:2383-2386"]
    
    setupModel["config.setup_model()<br/>config/mod.rs:2388-2400"]
    
    setupLoaders["config.setup_document_loaders()<br/>config/mod.rs:2402-2409"]
    
    setupUserAgent["config.setup_user_agent()<br/>config/mod.rs:2411-2419"]
    
    wrapRwLock["Arc::new(RwLock::new(config))"]
    
    initStart --> configPath
    configPath --> checkExists
    
    checkExists -->|No| checkEnvProvider
    checkEnvProvider -->|Some| loadDynamic
    checkEnvProvider -->|None| createConfig
    
    checkExists -->|Yes| loadFromFile
    
    loadFromFile --> setMode
    loadDynamic --> setMode
    createConfig --> setMode
    
    setMode --> setupFunc
    
    setupFunc --> loadEnvs
    loadEnvs --> setWrap
    setWrap --> loadFunctions
    loadFunctions --> setupModel
    setupModel --> setupLoaders
    setupLoaders --> setupUserAgent
    
    setupUserAgent --> wrapRwLock
```

**Config::init() Method**

The `Config::init()` method at [src/config/mod.rs:246-287]() is the central initialization function. It returns a `Config` struct (not yet wrapped in `Arc<RwLock<>>`).

**Configuration Source Priority**

The initialization follows this precedence for determining the configuration source:

1. **Existing config file** (`~/.config/aichat/config.yaml`): Load and parse YAML
2. **Environment variable provider** (`AICHAT_PROVIDER` or `AICHAT_PLATFORM`): Generate minimal config dynamically via `load_dynamic()` [src/config/mod.rs:2225-2246]()
3. **Interactive setup**: If terminal is available, prompt user to create config via `create_config_file()` [src/config/mod.rs:2624-2656]()

**load_from_file()**

The `load_from_file()` method at [src/config/mod.rs:2201-2223]() reads the YAML file and deserializes it into a `Config` struct using `serde_yaml`. It includes special error handling for the `clients` field to provide better error messages.

**load_dynamic()**

When no config file exists but `AICHAT_PROVIDER` is set, `load_dynamic()` [src/config/mod.rs:2225-2246]() constructs a minimal JSON config with:
- The specified model ID
- `save: false` (don't save messages)
- A client configuration for that provider

**setup() Closure**

The setup closure at [src/config/mod.rs:268-281]() performs environment-based overrides and subsystem initialization. If `info_flag` is true, errors are ignored to allow inspection of partially-configured systems.

Sources: [src/config/mod.rs:246-287](), [src/config/mod.rs:2201-2246](), [src/config/mod.rs:2624-2656]()

## Environment Variable Override System

```mermaid
graph TB
    loadEnvs["load_envs()<br/>config/mod.rs:2248-2381"]
    
    modelEnv["AICHAT_MODEL → model_id"]
    tempEnv["AICHAT_TEMPERATURE → temperature"]
    topPEnv["AICHAT_TOP_P → top_p"]
    
    streamEnv["AICHAT_STREAM → stream"]
    saveEnv["AICHAT_SAVE → save"]
    dryRunEnv["AICHAT_DRY_RUN → dry_run"]
    
    functionEnv["AICHAT_FUNCTION_CALLING → function_calling"]
    toolsEnv["AICHAT_USE_TOOLS → use_tools"]
    mappingEnv["AICHAT_MAPPING_TOOLS → mapping_tools"]
    
    preludeEnv["AICHAT_REPL_PRELUDE → repl_prelude<br/>AICHAT_CMD_PRELUDE → cmd_prelude<br/>AICHAT_AGENT_PRELUDE → agent_prelude"]
    
    sessionEnv["AICHAT_SAVE_SESSION → save_session<br/>AICHAT_COMPRESS_THRESHOLD → compress_threshold"]
    
    ragEnv["AICHAT_RAG_EMBEDDING_MODEL → rag_embedding_model<br/>AICHAT_RAG_RERANKER_MODEL → rag_reranker_model<br/>AICHAT_RAG_TOP_K → rag_top_k"]
    
    renderEnv["AICHAT_HIGHLIGHT → highlight<br/>AICHAT_THEME → theme<br/>NO_COLOR → highlight = false"]
    
    loadEnvs --> modelEnv
    loadEnvs --> tempEnv
    loadEnvs --> topPEnv
    loadEnvs --> streamEnv
    loadEnvs --> saveEnv
    loadEnvs --> dryRunEnv
    loadEnvs --> functionEnv
    loadEnvs --> toolsEnv
    loadEnvs --> mappingEnv
    loadEnvs --> preludeEnv
    loadEnvs --> sessionEnv
    loadEnvs --> ragEnv
    loadEnvs --> renderEnv
```

The `load_envs()` method at [src/config/mod.rs:2248-2381]() reads environment variables with the `AICHAT_` prefix and overrides corresponding config fields. This provides the highest precedence in the configuration hierarchy:

**Configuration Precedence (highest to lowest)**:
1. Environment variables (`AICHAT_*`)
2. Config file (`config.yaml`)
3. Default values

**Theme Detection**

Special logic at [src/config/mod.rs:2349-2361]() auto-detects terminal color scheme:
- Uses `terminal_colorsaurus` crate to query terminal
- Sets `theme` to "light" or "dark" if not already configured
- Respects `NO_COLOR` environment variable (sets `highlight = false`)

Sources: [src/config/mod.rs:2248-2381]()

## Subsystem Initialization

```mermaid
graph TD
    loadFunctions["load_functions()<br/>config/mod.rs:2383-2386"]
    functionsFile["~/.config/aichat/functions/<br/>functions.json"]
    functionsInit["Functions::init(&path)<br/>Parse JSON declarations"]
    
    setupModel["setup_model()<br/>config/mod.rs:2388-2400"]
    checkModelId{"model_id.is_empty()?"}
    listModels["list_models(self, ModelType::Chat)<br/>Get available models"]
    selectFirst["Use models[0].id()"]
    setModel["self.set_model(&model_id)"]
    
    setupLoaders["setup_document_loaders()<br/>config/mod.rs:2402-2409"]
    defaultLoaders["Insert defaults:<br/>pdf → pdftotext<br/>docx → pandoc"]
    
    setupUserAgent["setup_user_agent()<br/>config/mod.rs:2411-2419"]
    checkAuto{"user_agent == 'auto'?"}
    setVersion["Set to 'aichat/<version>'"]
    
    loadFunctions --> functionsFile
    functionsFile --> functionsInit
    
    setupModel --> checkModelId
    checkModelId -->|Yes| listModels
    listModels --> selectFirst
    checkModelId -->|No| setModel
    selectFirst --> setModel
    
    setupLoaders --> defaultLoaders
    
    setupUserAgent --> checkAuto
    checkAuto -->|Yes| setVersion
```

**load_functions()**

Initializes the function calling system at [src/config/mod.rs:2383-2386]() by loading function declarations from `~/.config/aichat/functions/functions.json`. See [Function Calling and Tool Execution](#8.4) for details.

**setup_model()**

The model setup at [src/config/mod.rs:2388-2400]() ensures a valid model is selected:
- If `model_id` is empty, lists available chat models
- Selects the first available model if none specified
- Calls `set_model()` to retrieve and validate the model

**setup_document_loaders()**

Configures default document loaders at [src/config/mod.rs:2402-2409]():
- `pdf`: Uses `pdftotext $1 -` command
- `docx`: Uses `pandoc --to plain $1` command

These can be overridden in `config.yaml` or via `AICHAT_DOCUMENT_LOADERS`.

**setup_user_agent()**

If `user_agent` is set to `"auto"`, replaces it with `"aichat/<version>"` at [src/config/mod.rs:2411-2419]().

Sources: [src/config/mod.rs:2383-2419]()

## GlobalConfig Wrapping and Dispatch

```mermaid
graph TB
    config["config: Config<br/>(plain struct)"]
    
    wrapRwLock["Arc::new(RwLock::new(config))<br/>src/main.rs:55"]
    
    globalConfig["config: GlobalConfig<br/>Type alias: Arc&lt;RwLock&lt;Config&gt;&gt;"]
    
    runFunc["run(config, cli, text)<br/>src/main.rs:63-193"]
    
    checkInfo{"Info commands?<br/>(sync_models,<br/>list_models, etc.)"}
    
    handleInfo["Handle info command<br/>and return early"]
    
    setupContext["Setup execution context:<br/>- Agent (-a)<br/>- Role (-r)<br/>- Session (-s)<br/>- RAG (--rag)"]
    
    applyPrelude["config.write().apply_prelude()<br/>config/mod.rs:1612-1650"]
    
    dispatchMode{"working_mode?"}
    
    startDirective["start_directive()<br/>CMD mode<br/>main.rs:195-233"]
    
    startInteractive["start_interactive()<br/>REPL mode<br/>main.rs:235-238"]
    
    serveRun["serve::run()<br/>Server mode<br/>serve.rs"]
    
    config --> wrapRwLock
    wrapRwLock --> globalConfig
    globalConfig --> runFunc
    
    runFunc --> checkInfo
    checkInfo -->|Yes| handleInfo
    checkInfo -->|No| setupContext
    
    setupContext --> applyPrelude
    applyPrelude --> dispatchMode
    
    dispatchMode -->|Cmd| startDirective
    dispatchMode -->|Repl| startInteractive
    dispatchMode -->|Serve| serveRun
```

**GlobalConfig Type**

At [src/main.rs:55](), the initialized `Config` is wrapped in `Arc<RwLock<>>` to create a `GlobalConfig`:

```rust
pub type GlobalConfig = Arc<RwLock<Config>>;
```

This allows:
- **Thread-safe shared ownership** (`Arc`)
- **Interior mutability** (`RwLock`) for concurrent read/write access

The `GlobalConfig` is passed to all major functions and subsystems.

**run() Function Structure**

The `run()` function at [src/main.rs:63-193]() handles:

1. **Info commands** (lines 66-96): Early return for listing/syncing operations
2. **Dry run flag** (lines 98-100): Override config if `--dry-run` specified
3. **Context setup** (lines 102-154): Configure agent, role, session, or RAG based on CLI flags
4. **Prelude application** (line 179): Auto-activate role/session via `apply_prelude()`
5. **Mode dispatch** (lines 180-192): Branch to appropriate execution mode

**apply_prelude()**

The prelude system at [src/config/mod.rs:1612-1650]() allows automatic context activation when entering a mode. It checks `repl_prelude`, `cmd_prelude`, or `agent_prelude` and parses patterns like:
- `"role:name"` → Activate role
- `"session:name"` → Start session
- `"session:role"` → Start session with role (if session is empty)

Sources: [src/main.rs:55-193](), [src/config/mod.rs:1612-1650](), [src/config/mod.rs:243]()

## Mode Dispatch Details

```mermaid
graph LR
    dispatch["Mode Dispatch"]
    
    cmdPath["CMD Mode<br/>start_directive()"]
    replPath["REPL Mode<br/>start_interactive()"]
    servePath["Server Mode<br/>serve::run()"]
    
    cmdFlow["1. Create input from text/files<br/>2. call_chat_completions()<br/>3. Handle tool calls recursively<br/>4. Exit session"]
    
    replFlow["1. Initialize Repl struct<br/>2. repl.run() - main loop<br/>3. Parse commands vs text<br/>4. Handle interactions"]
    
    serveFlow["1. Bind HTTP server<br/>2. Setup routes<br/>3. Handle /v1/chat/completions<br/>4. Stream or JSON responses"]
    
    dispatch --> cmdPath
    dispatch --> replPath
    dispatch --> servePath
    
    cmdPath --> cmdFlow
    replPath --> replFlow
    servePath --> serveFlow
```

**CMD Mode: start_directive()**

The directive mode at [src/main.rs:195-233]() handles one-shot command execution:
- Creates `Input` from text and files
- Calls embeddings if RAG is active
- Invokes `call_chat_completions()` or `call_chat_completions_streaming()`
- Recursively handles tool calls if functions are used
- Exits session on completion

**REPL Mode: start_interactive()**

The interactive mode at [src/main.rs:235-238]() initializes a `Repl` struct and calls `repl.run()`. See [Interactive REPL Mode](#5.2) for complete details.

**Server Mode: serve::run()**

Server mode at [src/main.rs:161]() delegates to `serve::run()` which starts an HTTP API server. See [Server Mode and HTTP API](#5.3) for details.

**Shell Execute Mode**

A special case exists for shell command generation. If `cli.execute` is true and mode is CMD, [src/main.rs:174-178]() calls `shell_execute()` instead, which:
- Uses the `SHELL_ROLE` to generate a shell command
- Presents interactive options: execute, revise, describe, copy, quit
- Optionally executes the command

Sources: [src/main.rs:174-233](), [src/main.rs:235-238](), [src/main.rs:161](), [src/main.rs:240-326]()

## Initialization Summary

| Step | Function | Location | Purpose |
|------|----------|----------|---------|
| 1 | `load_env_file()` | [src/config/mod.rs:2422-2439]() | Load `.env` file |
| 2 | `Cli::parse()` | [src/cli.rs]() | Parse command-line arguments |
| 3 | Working mode determination | [src/main.rs:39-45]() | Decide Serve/Repl/Cmd mode |
| 4 | `setup_logger()` | [src/main.rs:352-383]() | Initialize logging |
| 5 | `Config::init()` | [src/config/mod.rs:246-287]() | Initialize GlobalConfig |
| 6 | `Config::apply_prelude()` | [src/config/mod.rs:1612-1650]() | Auto-activate context |
| 7 | `run()` dispatch | [src/main.rs:63-193]() | Enter operational mode |

The initialization process is designed to be fail-fast: any error during setup causes the program to exit with an error message. The only exception is when `info_flag` is true, which allows partial initialization for inspection purposes.

Sources: [src/main.rs:34-193](), [src/config/mod.rs:246-287](), [src/config/mod.rs:2201-2439]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [src/config/mod.rs](src/config/mod.rs)

</details>



The Configuration System is the central state manager for aichat, implemented as the `Config` struct and exposed globally as `GlobalConfig` (type alias for `Arc<RwLock<Config>>`). This system coordinates all major subsystems: Role, Session, RAG, Agent, and Macro components. The configuration enforces mutual exclusivity constraints between active components using `StateFlags` bitflags and provides a hierarchical override system through the `RoleLike` trait.

Configuration is built from multiple sources with defined precedence: `config.yaml` (base), `.env` file (secrets), environment variables (overrides), and runtime CLI arguments (highest precedence). The system supports three working modes (CMD, REPL, Server), each with different initialization and lifecycle requirements.

**Related Pages:**
- Configuration file structure and parameters: [Configuration File Reference](#3.1)
- State transition mechanics and `RoleLike` trait: [State Management and Context Switching](#3.2)
- Individual component subsystems: [Role System](#3.3), [Session Management](#3.4), [Agent System](#8), [RAG System](#9)

## Core Config Structure

The `Config` struct contains both persisted configuration (loaded from files) and runtime state (active components and flags).

**Config Struct Organization**

```mermaid
graph TB
    subgraph ConfigStruct["Config Struct (lines 99-175)"]
        Config["Config"]
        
        subgraph PersistedSettings["Persisted Settings (Serialized to config.yaml)"]
            ModelParams["model_id: String<br/>temperature: Option&lt;f64&gt;<br/>top_p: Option&lt;f64&gt;"]
            BehaviorFlags["dry_run: bool<br/>stream: bool<br/>save: bool<br/>function_calling: bool<br/>keybindings: String"]
            RAGConfig["rag_embedding_model: Option&lt;String&gt;<br/>rag_reranker_model: Option&lt;String&gt;<br/>rag_top_k: usize<br/>rag_chunk_size: Option&lt;usize&gt;<br/>rag_chunk_overlap: Option&lt;usize&gt;<br/>rag_template: Option&lt;String&gt;"]
            SessionConfig["save_session: Option&lt;bool&gt;<br/>compress_threshold: usize<br/>summarize_prompt: Option&lt;String&gt;<br/>summary_prompt: Option&lt;String&gt;"]
            UISettings["highlight: bool<br/>theme: Option&lt;String&gt;<br/>wrap: Option&lt;String&gt;<br/>wrap_code: bool<br/>left_prompt: Option&lt;String&gt;<br/>right_prompt: Option&lt;String&gt;"]
            FunctionConfig["mapping_tools: IndexMap&lt;String, String&gt;<br/>use_tools: Option&lt;String&gt;"]
            PreludeConfig["repl_prelude: Option&lt;String&gt;<br/>cmd_prelude: Option&lt;String&gt;<br/>agent_prelude: Option&lt;String&gt;"]
            ClientsConfig["clients: Vec&lt;ClientConfig&gt;"]
            DocLoaders["document_loaders: HashMap&lt;String, String&gt;"]
        end
        
        subgraph RuntimeState["Runtime State (#[serde(skip)])"]
            ActiveComponents["role: Option&lt;Role&gt;<br/>session: Option&lt;Session&gt;<br/>rag: Option&lt;Arc&lt;Rag&gt;&gt;<br/>agent: Option&lt;Agent&gt;"]
            WorkingFlags["working_mode: WorkingMode<br/>macro_flag: bool<br/>info_flag: bool"]
            RuntimeData["model: Model<br/>functions: Functions<br/>last_message: Option&lt;LastMessage&gt;<br/>agent_variables: Option&lt;AgentVariables&gt;"]
        end
        
        Config --> ModelParams
        Config --> BehaviorFlags
        Config --> RAGConfig
        Config --> SessionConfig
        Config --> UISettings
        Config --> FunctionConfig
        Config --> PreludeConfig
        Config --> ClientsConfig
        Config --> DocLoaders
        Config --> ActiveComponents
        Config --> WorkingFlags
        Config --> RuntimeData
    end
```

**Sources:** [src/config/mod.rs:99-175]()

The `Config` struct separates persisted settings (serializable to YAML) from runtime state marked `#[serde(skip)]`. Persisted settings include model parameters, behavior flags, RAG configuration, session settings, UI preferences, function calling configuration, prelude strings, client configurations, and document loaders. Runtime state includes the four active optional components (`role`, `session`, `rag`, `agent`), working mode flags, and resolved runtime data like the active `Model` and loaded `Functions`.

## Global Configuration Architecture

AIChat uses a shared configuration model accessible throughout the application via the `GlobalConfig` type.

**GlobalConfig Threading Model**

```mermaid
graph TB
    subgraph EntryPoints["Application Entry Points"]
        Main["main()<br/>(src/main.rs)"]
        REPLCommands["REPL Commands<br/>(.role, .session, .rag, .agent)"]
        ServerEndpoints["HTTP Endpoints<br/>(/v1/chat/completions)"]
    end
    
    subgraph SharedConfig["Shared Configuration (line 243)"]
        GlobalConfig["GlobalConfig = Arc&lt;RwLock&lt;Config&gt;&gt;"]
    end
    
    subgraph AccessPatterns["RwLock Access Patterns"]
        ReadAccess["config.read()<br/>Immutable borrow<br/>Multiple concurrent readers"]
        WriteAccess["config.write()<br/>Mutable borrow<br/>Exclusive single writer"]
    end
    
    subgraph ConcurrentOps["Concurrent Background Tasks"]
        CompressTask["maybe_compress_session()<br/>tokio::spawn (lines 1224-1256)<br/>Reads/writes session state"]
        AutonameTask["maybe_autoname_session()<br/>tokio::spawn (lines 1294-1319)<br/>Reads/writes session autoname"]
        StreamRender["Stream Rendering<br/>Concurrent reads for prompt rendering"]
    end
    
    Main --> GlobalConfig
    REPLCommands --> GlobalConfig
    ServerEndpoints --> GlobalConfig
    
    GlobalConfig --> ReadAccess
    GlobalConfig --> WriteAccess
    
    ReadAccess --> CompressTask
    WriteAccess --> CompressTask
    ReadAccess --> AutonameTask
    WriteAccess --> AutonameTask
    ReadAccess --> StreamRender
```

**Sources:** [src/config/mod.rs:243](), [src/config/mod.rs:1224-1256](), [src/config/mod.rs:1294-1319]()

The `GlobalConfig` type alias (line 243) wraps `Config` in `Arc<RwLock<>>`, enabling safe concurrent access. The `RwLock` allows multiple concurrent readers (via `.read()`) or one exclusive writer (via `.write()`). This is critical for background tasks like `maybe_compress_session()` and `maybe_autoname_session()` which spawn tokio tasks that asynchronously modify session state while the main thread continues rendering output or processing commands.

## Configuration Initialization and Loading

Configuration is built from multiple sources in a well-defined precedence order.

**Configuration Loading Pipeline**

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Init as "Config::init()<br/>(lines 246-287)"
    participant LoadFile as "load_from_file()<br/>(lines 2201-2223)"
    participant LoadDynamic as "load_dynamic()<br/>(lines 2225-2246)"
    participant LoadEnvs as "load_envs()<br/>(lines 2248-2381)"
    participant SetupModel as "setup_model()<br/>(lines 2388-2400)"
    participant LoadFunctions as "load_functions()<br/>(lines 2383-2386)"
    
    Main->>Init: working_mode, info_flag
    
    alt config.yaml exists
        Init->>LoadFile: Config::config_file() path
        LoadFile-->>Init: Config (deserialized from YAML)
    else no config.yaml
        alt AICHAT_PROVIDER env var set
            Init->>LoadDynamic: provider string
            LoadDynamic-->>Init: Config (generated from env)
        else interactive terminal
            Init->>Main: create_config_file()
            Note over Main: Interactive setup wizard
            Main->>LoadFile: New config.yaml created
            LoadFile-->>Init: Config
        end
    end
    
    Init->>LoadEnvs: Overlay environment variables
    Note over LoadEnvs: AICHAT_MODEL, AICHAT_TEMPERATURE,<br/>AICHAT_STREAM, etc.
    
    Init->>SetupModel: Resolve model_id to Model
    SetupModel->>SetupModel: Model::retrieve_model()
    
    Init->>LoadFunctions: Initialize function registry
    LoadFunctions->>LoadFunctions: Functions::init()
    
    Init->>Init: setup_document_loaders()
    Init->>Init: setup_user_agent()
    
    Init-->>Main: Initialized Config
```

**Sources:** [src/config/mod.rs:246-287](), [src/config/mod.rs:2201-2223](), [src/config/mod.rs:2225-2246](), [src/config/mod.rs:2248-2381](), [src/config/mod.rs:2383-2400]()

**Initialization Precedence (lowest to highest):**

1. **Base Configuration (lines 2201-2223)**: Load from `config.yaml` at `Config::config_file()` path using `load_from_file()`, which deserializes YAML into `Config` struct
2. **Dynamic Configuration (lines 2225-2246)**: If no config file exists and `AICHAT_PROVIDER` or `AICHAT_PLATFORM` env var is set, generate minimal config via `load_dynamic()` with synthetic client configuration
3. **Interactive Setup (lines 2624-2681)**: If no config and no env var, prompt user with `create_config_file()` wizard to select provider and create config
4. **Environment Variables (lines 2248-2381)**: Overlay values from `AICHAT_*` prefixed environment variables via `load_envs()`
5. **Model Resolution (lines 2388-2400)**: Resolve `model_id` string to concrete `Model` struct from registry via `setup_model()`
6. **Subsystem Setup (lines 2383-2386, 2402-2409, 2411-2419)**: Initialize `Functions`, set default document loaders, configure user agent

## State Flags and Mutual Exclusivity

The configuration system enforces constraints on which components can be active simultaneously using `StateFlags`.

**StateFlags Definition and Usage**

```mermaid
graph TB
    subgraph StateFlagsDef["StateFlags Bitflags (lines 2583-2592)"]
        Flags["bitflags::bitflags!<br/>StateFlags: u32"]
        ROLE["ROLE = 1 << 0<br/>Role or Session.role active"]
        SESSION_EMPTY["SESSION_EMPTY = 1 << 1<br/>Session exists but is_empty()"]
        SESSION["SESSION = 1 << 2<br/>Session with messages"]
        RAG["RAG = 1 << 3<br/>config.rag is Some"]
        AGENT["AGENT = 1 << 4<br/>config.agent is Some"]
        
        Flags --> ROLE
        Flags --> SESSION_EMPTY
        Flags --> SESSION
        Flags --> RAG
        Flags --> AGENT
    end
    
    subgraph MutualExclusivity["Mutual Exclusivity Rules"]
        Rule1["Agent + Role<br/>DISALLOWED<br/>(see use_role_obj line 881)"]
        Rule2["Agent + Independent RAG<br/>DISALLOWED<br/>(see use_rag line 1345)"]
        Rule3["Session + Role<br/>ALLOWED<br/>(session can wrap role)"]
        Rule4["Multiple Sessions<br/>DISALLOWED<br/>(see use_session line 1074)"]
    end
    
    subgraph StateChecking["State Checking Methods"]
        StateMethod["Config::state()<br/>(lines 433-454)<br/>Returns current StateFlags"]
        AssertState["AssertState enum<br/>(lines 2594-2622)<br/>Validates REPL commands"]
    end
    
    StateMethod --> Flags
    AssertState --> Flags
    
    Flags -.enforces.-> Rule1
    Flags -.enforces.-> Rule2
    Flags -.allows.-> Rule3
    Flags -.enforces.-> Rule4
```

**Sources:** [src/config/mod.rs:2583-2592](), [src/config/mod.rs:433-454](), [src/config/mod.rs:2594-2622]()

The `state()` method (lines 433-454) computes current `StateFlags` from active components:

- **ROLE (1 << 0)**: Set if `config.role.is_some()` OR `config.session.role_name().is_some()`
- **SESSION_EMPTY (1 << 1)**: Set if session exists and `session.is_empty()` returns true
- **SESSION (1 << 2)**: Set if session exists and has messages
- **RAG (1 << 3)**: Set if `config.rag.is_some()`
- **AGENT (1 << 4)**: Set if `config.agent.is_some()`

The `AssertState` enum (lines 2594-2622) provides pattern matching for REPL command validation. For example, `.role` command requires `AssertState::False(AGENT)` to ensure no agent is active. When an agent is active, it takes exclusive control and prevents direct role manipulation (enforced at line 881 in `use_role_obj()`).

## Path Management System

Configuration paths are centralized and support environment variable overrides.

**Path Resolution Hierarchy**

| Path Type | Method (Lines) | Environment Variable | Default Location |
|-----------|----------------|---------------------|------------------|
| Config directory | `config_dir()` (289-298) | `AICHAT_CONFIG_DIR` or `XDG_CONFIG_HOME` | `~/.config/aichat/` |
| Config file | `config_file()` (304-309) | `AICHAT_CONFIG_FILE` | `~/.config/aichat/config.yaml` |
| Roles directory | `roles_dir()` (311-316) | `AICHAT_ROLES_DIR` | `~/.config/aichat/roles/` |
| Role file | `role_file(name)` (318-320) | N/A | `~/.config/aichat/roles/{name}.md` |
| Macros directory | `macros_dir()` (322-327) | `AICHAT_MACROS_DIR` | `~/.config/aichat/macros/` |
| Macro file | `macro_file(name)` (329-331) | N/A | `~/.config/aichat/macros/{name}.yaml` |
| Environment file | `env_file()` (333-337) | `AICHAT_ENV_FILE` | `~/.config/aichat/.env` |
| Messages file | `messages_file()` (340-348) | `AICHAT_MESSAGES_FILE` (or agent-specific) | `~/.config/aichat/messages.md` |
| Sessions directory | `sessions_dir()` (350-358) | `AICHAT_SESSIONS_DIR` (or agent-specific) | `~/.config/aichat/sessions/` |
| Session file | `session_file(name)` (382-387) | N/A | `~/.config/aichat/sessions/{name}.yaml` |
| RAGs directory | `rags_dir()` (360-365) | `AICHAT_RAGS_DIR` | `~/.config/aichat/rags/` |
| RAG file | `rag_file(name)` (389-394) | N/A (or agent-specific) | `~/.config/aichat/rags/{name}.yaml` |
| Functions directory | `functions_dir()` (367-371) | `AICHAT_FUNCTIONS_DIR` | `~/.config/aichat/functions/` |
| Functions file | `functions_file()` (373-376) | N/A | `~/.config/aichat/functions/functions.json` |
| Functions bin dir | `functions_bin_dir()` (378-380) | N/A | `~/.config/aichat/functions/bin/` |
| Agents data directory | `agents_data_dir()` (396-398) | N/A | `~/.config/aichat/agents/` |
| Agent data directory | `agent_data_dir(name)` (400-405) | `{NAME}_DATA_DIR` | `~/.config/aichat/agents/{name}/` |
| Agent config file | `agent_config_file(name)` (407-412) | `{NAME}_CONFIG_FILE` | `~/.config/aichat/agents/{name}/config.yaml` |
| Agent RAG file | `agent_rag_file(agent, rag)` (414-416) | N/A | `~/.config/aichat/agents/{agent}/{rag}.yaml` |
| Agent functions dir | `agent_functions_dir(name)` (422-427) | `{NAME}_FUNCTIONS_DIR` | `~/.config/aichat/functions/agents/{name}/` |
| Models override file | `models_override_file()` (429-431) | N/A | `~/.config/aichat/models-override.yaml` |

**Sources:** [src/config/mod.rs:289-431]()

**Agent Path Isolation:** When `config.agent` is Some, methods like `messages_file()` (lines 340-348) and `sessions_dir()` (lines 350-358) automatically redirect to agent-specific paths via `agent_data_dir()`. For example, `sessions_dir()` returns `agents/{agent_name}/sessions/` instead of the global `sessions/` directory. This isolation allows agents to maintain independent conversation histories and configuration without polluting the global namespace.

**Environment Variable Naming:** Path environment variables use the `AICHAT_` prefix (e.g., `AICHAT_CONFIG_DIR`), while agent-specific variables use the normalized agent name as prefix (e.g., `MY_AGENT_DATA_DIR` for an agent named "my-agent").

## Active Component Management

The configuration manages four optional active components with specific lifecycle methods.

**Component Lifecycle State Machine**

```mermaid
stateDiagram-v2
    [*] --> Bare: "Initial State"
    
    Bare --> RoleActive: "use_role(name)<br/>(lines 874-890)"
    Bare --> SessionEmpty: "use_session(name)<br/>(lines 1073-1127)"
    Bare --> RAGActive: "use_rag(name)<br/>(lines 1340-1372)"
    Bare --> AgentActive: "use_agent(name)<br/>(lines 1488-1516)"
    
    RoleActive --> Bare: "exit_role()<br/>(lines 907-915)"
    RoleActive --> SessionWithRole: "use_session()<br/>(assigns role to session)"
    
    SessionEmpty --> Bare: "exit_session()<br/>(lines 1148-1155)"
    SessionEmpty --> SessionWithRole: "use_role()<br/>(lines 884-886)"
    SessionEmpty --> SessionWithMessages: "add_message()<br/>(first message)"
    
    SessionWithRole --> SessionEmpty: "exit_role()<br/>(lines 909-911)"
    SessionWithRole --> SessionWithMessages: "add_message()"
    
    SessionWithMessages --> Bare: "exit_session()<br/>(saves if save_session=true)"
    
    RAGActive --> Bare: "exit_rag()<br/>(lines 1440-1443)"
    
    AgentActive --> AgentWithSession: "use_session(name)<br/>(lines 1511-1512)"
    AgentActive --> Bare: "exit_agent()<br/>(lines 1557-1564)"
    
    AgentWithSession --> AgentActive: "exit_agent_session()<br/>(lines 1566-1575)"
    AgentWithSession --> Bare: "exit_agent()<br/>(exits agent + session)"
    
    note right of RoleActive
        config.role = Some(Role)
        StateFlags::ROLE
    end note
    
    note right of SessionEmpty
        config.session = Some(Session)
        session.is_empty() = true
        StateFlags::SESSION_EMPTY | ROLE (if role set)
    end note
    
    note right of AgentActive
        config.agent = Some(Agent)
        config.rag = agent.rag()
        StateFlags::AGENT | RAG (if agent has RAG)
    end note
```

**Sources:** [src/config/mod.rs:874-890](), [src/config/mod.rs:1073-1127](), [src/config/mod.rs:1340-1372](), [src/config/mod.rs:1488-1516](), [src/config/mod.rs:907-915](), [src/config/mod.rs:1148-1155](), [src/config/mod.rs:1440-1443](), [src/config/mod.rs:1557-1575]()

**Component Management API by Type:**

### Role Management
- **`use_role(name: &str)`** (lines 874-877): Load role from file/builtin and activate via `use_role_obj()`
- **`use_role_obj(role: Role)`** (lines 879-890): Activate role directly; checks `agent.is_some()` and bails if true (line 881); if session exists, assigns role to session via `session.set_role()`, else sets `config.role`
- **`exit_role()`** (lines 907-915): Clear active role; if session exists and not empty, calls `session.guard_empty()` then `session.clear_role()`, else sets `config.role = None`
- **`retrieve_role(name: &str)`** (lines 917-947): Load role from `roles/{name}.md` or builtin registry, merge with current model config
- **`edit_role()`** (lines 964-982): Open active role's file in editor; requires non-empty session or standalone role
- **Constraint:** `use_role_obj()` bails if `config.agent.is_some()` (line 881)

### Session Management
- **`use_session(name: Option<&str>)`** (lines 1073-1127): Create new or load existing session; checks for existing session at line 1074 and bails; loads from `sessions/{name}.yaml` if exists; offers to incorporate last message if starting new session
- **`exit_session()`** (lines 1148-1155): Save and close session via `session.exit()`, calls `discontinuous_last_message()`
- **`save_session(name: Option<&str>)`** (lines 1157-1173): Persist session to file, uses autoname if available
- **`empty_session()`** (lines 1194-1205): Clear all messages via `session.clear_messages()`, syncs agent state if agent active
- **`edit_session()`** (lines 1175-1192): Save, open in editor, reload from file
- **Constraint:** Cannot activate multiple sessions (checked at line 1074)

### RAG Management
- **`use_rag(config, name, abort_signal)`** (lines 1340-1372): Initialize new or load existing RAG; checks agent at line 1345 and bails; creates temp RAG if name is None; loads from `rags/{name}.yaml` if exists
- **`exit_rag()`** (lines 1440-1443): Sets `config.rag = None`
- **`edit_rag_docs(config, abort_signal)`** (lines 1374-1408): Edit RAG document list in temp file, refresh documents on save
- **`rebuild_rag(config, abort_signal)`** (lines 1410-1420): Force rebuild of RAG indices
- **Constraint:** `use_rag()` bails if `config.agent.is_some()` (line 1345); agent owns its RAG

### Agent Management
- **`use_agent(config, name, session, abort_signal)`** (lines 1488-1516): Initialize agent via `Agent::init()`, set `config.rag` from `agent.rag()`, optionally create/load session, initialize agent variables
- **`exit_agent()`** (lines 1557-1564): Exit session via `exit_session()`, clear `config.agent` and `config.rag`, call `discontinuous_last_message()`
- **`exit_agent_session()`** (lines 1566-1575): Exit only the session, call `agent.exit_session()`, reinitialize shared variables if in REPL mode
- **Behavior:** Agent automatically takes ownership of RAG lifecycle; sets `config.rag = agent.rag()` at line 1508

## RoleLike Trait and Configuration Hierarchy

The `RoleLike` trait enables polymorphic configuration where Sessions, Agents, and Roles can all override model parameters.

**RoleLike Trait and Configuration Override Chain**

```mermaid
graph TB
    subgraph RoleLikeTrait["RoleLike Trait (src/config/role.rs)"]
        Trait["trait RoleLike<br/>model() -> &Model<br/>temperature() -> Option&lt;f64&gt;<br/>top_p() -> Option&lt;f64&gt;<br/>use_tools() -> Option&lt;String&gt;<br/>set_model(model: Model)<br/>set_temperature(value)<br/>set_top_p(value)<br/>set_use_tools(value)"]
    end
    
    subgraph Implementors["Implementors"]
        Role["Role<br/>(src/config/role.rs)<br/>Direct parameter storage"]
        Session["Session<br/>(src/config/session.rs)<br/>Wraps optional Role<br/>+ model override"]
        Agent["Agent<br/>(src/config/agent.rs)<br/>From AgentConfig<br/>+ model override"]
    end
    
    subgraph ConfigMethods["Config Methods (src/config/mod.rs)"]
        CurrentModel["current_model()<br/>(lines 502-512)<br/>Precedence chain traversal"]
        ExtractRole["extract_role()<br/>(lines 526-543)<br/>Coalesce to standalone Role"]
        RoleLikeMut["role_like_mut()<br/>(lines 514-524)<br/>Polymorphic mutable access"]
    end
    
    Trait -.implements.-> Role
    Trait -.implements.-> Session
    Trait -.implements.-> Agent
    
    CurrentModel -->|"1. Check session"| Session
    CurrentModel -->|"2. Check agent"| Agent
    CurrentModel -->|"3. Check role"| Role
    CurrentModel -->|"4. Fallback"| ConfigBase["Config base<br/>(config.model)"]
    
    ExtractRole --> CurrentModel
    RoleLikeMut --> CurrentModel
```

**Sources:** [src/config/mod.rs:502-512](), [src/config/mod.rs:514-524](), [src/config/mod.rs:526-543](), [src/config/role.rs]()

**Configuration Override Precedence (highest to lowest):**

1. **Session Level** (line 503-504): If `config.session.is_some()`, return `session.model()`
2. **Agent Level** (line 505-506): If `config.agent.is_some()` (and no session), return `agent.model()`
3. **Role Level** (line 507-508): If `config.role.is_some()` (and no session/agent), return `role.model()`
4. **Config Base** (line 509-511): Fallback to `&config.model`

**Key Methods:**

- **`current_model() -> &Model`** (lines 502-512): Traverses precedence chain to return active model reference
- **`role_like_mut() -> Option<&mut dyn RoleLike>`** (lines 514-524): Returns mutable reference to active RoleLike implementor (Session > Agent > Role), enabling polymorphic parameter updates
- **`extract_role() -> Role`** (lines 526-543): Coalesces current configuration into standalone `Role` object by copying active model and parameters; used for macro execution and prelude application where a concrete `Role` is needed

The `RoleLike` trait abstraction enables uniform handling of model parameters across Session, Agent, and Role components, with setters delegating to the appropriate active component via `role_like_mut()`.

## Configuration Update Operations

Runtime configuration updates follow a pattern of delegating to the active component when present.

**Runtime Configuration Update Methods**

| Setting | Method (Lines) | Delegation Pattern |
|---------|----------------|--------------------|
| Temperature | `set_temperature(value)` (766-771) | Calls `role_like_mut().set_temperature()` if available, else sets `config.temperature` |
| Top-P | `set_top_p(value)` (773-778) | Calls `role_like_mut().set_top_p()` if available, else sets `config.top_p` |
| Use Tools | `set_use_tools(value)` (780-785) | Calls `role_like_mut().set_use_tools()` if available, else sets `config.use_tools` |
| Max Output Tokens | `set_max_output_tokens(value)` (844-855) | Modifies model in active component via `role_like_mut()` or `config.model` directly |
| Model | `set_model(model_id)` (857-866) | Retrieves model, calls `role_like_mut().set_model()` if available, else sets `config.model` |
| Save Session | `set_save_session(value)` (787-793) | Calls `session.set_save_session()` if session active, else sets `config.save_session` |
| Compress Threshold | `set_compress_threshold(value)` (795-801) | Calls `session.set_compress_threshold()` if session active, else sets `config.compress_threshold` |
| RAG Reranker Model | `set_rag_reranker_model(config, value)` (803-816) | Validates model, updates via `update_rag()` if RAG active, else sets `config.rag_reranker_model` |
| RAG Top-K | `set_rag_top_k(config, value)` (818-828) | Updates via `update_rag()` if RAG active, else sets `config.rag_top_k` |

**Sources:** [src/config/mod.rs:766-866](), [src/config/mod.rs:803-828]()

**Delegation Patterns:**

1. **RoleLike Parameters** (temperature, top_p, use_tools, model): Check `role_like_mut()` for active Session/Agent/Role, delegate setter call, otherwise update `config.*` field
2. **Session Parameters** (save_session, compress_threshold): Check `config.session.as_mut()`, delegate setter call, otherwise update `config.*` field
3. **RAG Parameters** (reranker_model, top_k): Check `config.rag.is_some()`, use helper function `update_rag()` (lines 2723-2734 in original, not shown in excerpt) to clone-mutate-replace Arc, otherwise update `config.rag_*` fields

This delegation ensures changes affect the active component rather than global defaults. For example, setting temperature while a session is active updates that session's temperature, not the base config temperature.

## Environment Variable Loading

Environment variables provide deployment-specific overrides using the `AICHAT_` prefix.

**Environment Variable System**

```mermaid
graph LR
    subgraph EnvVars["Environment Variables (AICHAT_* prefix)"]
        AICHAT_MODEL["AICHAT_MODEL<br/>(line 2249)"]
        AICHAT_TEMPERATURE["AICHAT_TEMPERATURE<br/>(line 2252)"]
        AICHAT_STREAM["AICHAT_STREAM<br/>(line 2262)"]
        AICHAT_FUNCTION_CALLING["AICHAT_FUNCTION_CALLING<br/>(line 2283)"]
        AICHAT_RAG_EMBEDDING_MODEL["AICHAT_RAG_EMBEDDING_MODEL<br/>(line 2318)"]
        AICHAT_HIGHLIGHT["AICHAT_HIGHLIGHT<br/>(line 2343)"]
        AICHAT_REPL_PRELUDE["AICHAT_REPL_PRELUDE<br/>(line 2295)"]
        AICHAT_SAVE_SESSION["AICHAT_SAVE_SESSION<br/>(line 2305)"]
    end
    
    subgraph ConfigFields["Config Fields"]
        model_id["model_id: String"]
        temperature["temperature: Option&lt;f64&gt;"]
        stream["stream: bool"]
        function_calling["function_calling: bool"]
        rag_embedding_model["rag_embedding_model: Option&lt;String&gt;"]
        highlight["highlight: bool"]
        repl_prelude["repl_prelude: Option&lt;String&gt;"]
        save_session["save_session: Option&lt;bool&gt;"]
    end
    
    AICHAT_MODEL --> model_id
    AICHAT_TEMPERATURE --> temperature
    AICHAT_STREAM --> stream
    AICHAT_FUNCTION_CALLING --> function_calling
    AICHAT_RAG_EMBEDDING_MODEL --> rag_embedding_model
    AICHAT_HIGHLIGHT --> highlight
    AICHAT_REPL_PRELUDE --> repl_prelude
    AICHAT_SAVE_SESSION --> save_session
```

**Sources:** [src/config/mod.rs:2248-2381](), [src/config/mod.rs:2422-2439]()

The `load_envs()` method (lines 2248-2381) reads environment variables with the `AICHAT_` prefix via `get_env_name()` helper (defined in `src/utils.rs`). The method overlays these values onto the config loaded from `config.yaml`.

**Environment Variable Types:**

- **String Values** (lines 2249, 2268, 2273, etc.): Direct assignment via `env::var()`, e.g., `AICHAT_MODEL` → `config.model_id`
- **Numeric Values** (lines 2252-2257, 2308-2310, 2324-2326): Parsed via `read_env_value::<T>()`, e.g., `AICHAT_TEMPERATURE` → `config.temperature`
- **Boolean Values** (lines 2259-2267, 2279-2281, 2343-2345): Parsed via `read_env_bool()`, supporting "true"/"false", "1"/"0", e.g., `AICHAT_STREAM` → `config.stream`
- **Optional Boolean Values** (lines 2305-2307): Parsed as `Option<Option<bool>>` via `read_env_bool()` where "null" string sets to None, e.g., `AICHAT_SAVE_SESSION` → `config.save_session`
- **JSON Structures** (lines 2286-2290, 2337-2341): Parsed via `serde_json::from_str()`, e.g., `AICHAT_MAPPING_TOOLS` → `config.mapping_tools`

**Special Handling:**

- **Theme Detection** (lines 2349-2361): If `AICHAT_HIGHLIGHT=true` and `AICHAT_THEME` not set, uses `color_scheme()` to auto-detect terminal theme (dark/light)
- **NO_COLOR Standard** (line 2346-2348): Respects `NO_COLOR` env var to disable highlighting globally
- **.env File** (lines 2422-2439): `load_env_file()` reads `~/.config/aichat/.env` before config init, useful for API keys; supports `KEY=VALUE` format with `#` comments

**Variable Naming Convention:** All aichat environment variables use `AICHAT_` prefix, except standard vars like `EDITOR`, `NO_COLOR`, `COLORTERM`, and `XDG_CONFIG_HOME`.

## Info and Export System

The configuration provides introspection through `info()` and component-specific export methods.

**Info and Export System**

```mermaid
graph TB
    ConfigInfo["Config::info()<br/>(lines 545-568)"]
    
    AgentInfo["agent.export()<br/>Agent definition + config<br/>+ session if active<br/>(lines 546-558)"]
    SessionInfo["session.export()<br/>Session metadata<br/>+ message history<br/>(lines 559-560)"]
    RoleInfo["role.export()<br/>Role configuration<br/>(lines 561-562)"]
    RAGInfo["rag.export()<br/>RAG configuration<br/>+ documents<br/>(lines 563-564)"]
    SysInfo["sysinfo()<br/>System-wide settings<br/>+ paths<br/>(lines 565-567, 570-627)"]
    
    ConfigInfo -->|"if agent.is_some()"| AgentInfo
    ConfigInfo -->|"else if session.is_some()"| SessionInfo
    ConfigInfo -->|"else if role.is_some()"| RoleInfo
    ConfigInfo -->|"else if rag.is_some()"| RAGInfo
    ConfigInfo -->|"else"| SysInfo
    
    AgentInfo -->|"if agent has session"| SessionInfo
```

**Sources:** [src/config/mod.rs:545-568](), [src/config/mod.rs:570-627]()

**Context-Aware Info Hierarchy:**

The `info()` method (lines 545-568) returns context-aware output based on active components, following priority order:

1. **Agent Active** (lines 546-558): Call `agent.export()` to show agent definition, instructions, variables, functions, and RAG config. If agent has active session, format and indent `session.export()` output underneath agent info
2. **Session Active** (lines 559-560): Call `session.export()` to show session name, role, model, token usage, and message count
3. **Role Active** (lines 561-562): Call `role.export()` to show role name, prompt, model, and parameters
4. **RAG Active** (lines 563-564): Call `rag.export()` to show RAG name, embedding model, reranker, documents, and index stats
5. **Default** (lines 565-567): Call `sysinfo()` to show global configuration

**System Info Format:**

The `sysinfo()` method (lines 570-627) returns formatted key-value pairs including:
- Model parameters: model, temperature, top_p, use_tools, max_output_tokens
- Session settings: save_session, compress_threshold
- RAG settings: rag_reranker_model, rag_top_k
- Behavior flags: dry_run, function_calling, stream, save
- UI settings: keybindings, wrap, wrap_code, highlight, theme
- File paths: config_file, env_file, roles_dir, sessions_dir, rags_dir, macros_dir, functions_dir, messages_file, log_path

This info system provides introspection for debugging and is used by the `.info` REPL command.

## Message Persistence

Non-session messages are appended to a global messages file for history tracking.

**Message Saving Flow**

```mermaid
sequenceDiagram
    participant Chat as "Chat Completion"
    participant AfterHook as "after_chat_completion()"
    participant SaveMsg as "save_message()"
    participant File as "messages.md"
    
    Chat->>AfterHook: input, output, tool_results
    
    alt tool_results not empty
        AfterHook-->>Chat: Skip save (mid-tool-call)
    else final response
        AfterHook->>SaveMsg: input, output
        
        alt has active session
            SaveMsg->>Session: session.add_message()
            Note over Session: Persisted in session.yaml
        else no session and config.save=true
            SaveMsg->>File: Append to messages.md
            Note over File: Format: # CHAT: {summary} [{timestamp}]
        end
    end
```

**Sources:** [src/config/mod.rs:2049-2128]()

The `save_message()` method (lines 2076-2128) implements the persistence logic:
1. If input has an associated session, delegate to `session.add_message()` 
2. Else if `config.save` is true, append to `messages_file()` in markdown format
3. Include scope information (role name, RAG name) in the header
4. Include tool call information if present in `<tool_calls>` XML tags

The format preserves the full conversation context with timestamps, making it useful for post-hoc analysis and debugging.

---

**Sources:** [src/config/mod.rs:1-2745]()

---

# Page: Configuration File Reference

# Configuration File Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.yaml](config.example.yaml)
- [src/config/mod.rs](src/config/mod.rs)

</details>



This document provides a comprehensive reference for the `config.yaml` configuration file structure. It details all available configuration parameters, their types, default values, and purposes. For information about how configuration state is managed at runtime and context switching between different active components, see [State Management and Context Switching](#3.2).

The configuration file is loaded at application startup and can be overridden by environment variables. The system also supports dynamic configuration through CLI arguments for certain operational modes.

---

## Configuration Loading System

The configuration system follows a multi-layered initialization process that combines file-based configuration, environment variables, and runtime setup.

```mermaid
graph TB
    Start["Config::init()"]
    
    CheckFile{"config.yaml<br/>exists?"}
    EnvProvider{"Environment<br/>variable set?"}
    CreateInteractive["create_config_file()<br/>Interactive setup"]
    LoadFile["load_from_file()<br/>Parse YAML"]
    LoadDynamic["load_dynamic()<br/>Generate from env"]
    
    LoadEnvs["load_envs()<br/>Override from env vars"]
    LoadFunctions["load_functions()<br/>Load functions.json"]
    SetupModel["setup_model()<br/>Initialize default model"]
    SetupLoaders["setup_document_loaders()<br/>Configure loaders"]
    SetupUserAgent["setup_user_agent()<br/>Set HTTP User-Agent"]
    
    ConfigReady["Config Ready"]
    
    Start --> CheckFile
    CheckFile -->|No| EnvProvider
    CheckFile -->|Yes| LoadFile
    
    EnvProvider -->|Set| LoadDynamic
    EnvProvider -->|Not Set| CreateInteractive
    
    CreateInteractive --> LoadFile
    LoadFile --> LoadEnvs
    LoadDynamic --> LoadEnvs
    
    LoadEnvs --> LoadFunctions
    LoadFunctions --> SetupModel
    SetupModel --> SetupLoaders
    SetupLoaders --> SetupUserAgent
    SetupUserAgent --> ConfigReady
```

**Configuration Initialization Flow**

The initialization follows this sequence:

1. **File Detection**: Check if `config.yaml` exists at `Config::config_file()` path
2. **Source Selection**: Choose between file loading, dynamic generation, or interactive creation
3. **Base Configuration**: Parse YAML structure into `Config` struct
4. **Environment Overrides**: Apply `AICHAT_*` environment variable overrides
5. **System Setup**: Initialize functions, models, document loaders, and user agent

Sources: [src/config/mod.rs:246-287](), [src/config/mod.rs:2201-2223](), [src/config/mod.rs:2225-2246]()

---

## Configuration File Location

The configuration file path is determined by the following precedence:

| Priority | Source | Example |
|----------|--------|---------|
| 1 | `AICHAT_CONFIG_FILE` environment variable | `/custom/path/config.yaml` |
| 2 | `XDG_CONFIG_HOME` directory | `$XDG_CONFIG_HOME/aichat/config.yaml` |
| 3 | Platform default config directory | `~/.config/aichat/config.yaml` (Linux/macOS)<br/>`%APPDATA%\aichat\config.yaml` (Windows) |

**Related Configuration Paths:**

```mermaid
graph LR
    ConfigDir["Config Directory<br/>Config::config_dir()"]
    
    ConfigFile["config.yaml"]
    EnvFile[".env"]
    RolesDir["roles/"]
    SessionsDir["sessions/"]
    RagsDir["rags/"]
    MacrosDir["macros/"]
    FunctionsDir["functions/"]
    AgentsDir["agents/"]
    MessagesFile["messages.md"]
    
    ConfigDir --> ConfigFile
    ConfigDir --> EnvFile
    ConfigDir --> RolesDir
    ConfigDir --> SessionsDir
    ConfigDir --> RagsDir
    ConfigDir --> MacrosDir
    ConfigDir --> FunctionsDir
    ConfigDir --> AgentsDir
    ConfigDir --> MessagesFile
```

Sources: [src/config/mod.rs:289-309](), [src/config/mod.rs:311-427]()

---

## Configuration Structure Overview

The `Config` struct is defined with the following field categories:

```mermaid
graph TB
    subgraph "Config Struct"
        LLM["LLM Parameters<br/>model_id, temperature, top_p"]
        Behavior["Behavior Settings<br/>stream, save, keybindings"]
        Functions["Function Calling<br/>function_calling, mapping_tools"]
        Prelude["Prelude System<br/>repl_prelude, cmd_prelude"]
        Session["Session Management<br/>save_session, compress_threshold"]
        RAG["RAG Configuration<br/>rag_embedding_model, rag_top_k"]
        Loaders["Document Loaders<br/>document_loaders"]
        UI["Appearance<br/>highlight, theme, prompts"]
        Misc["Miscellaneous<br/>serve_addr, user_agent"]
        Clients["Clients Array<br/>clients: Vec&lt;ClientConfig&gt;"]
    end
    
    subgraph "Runtime State (not serialized)"
        Model["model: Model"]
        Role["role: Option&lt;Role&gt;"]
        SessionObj["session: Option&lt;Session&gt;"]
        RagObj["rag: Option&lt;Arc&lt;Rag&gt;&gt;"]
        Agent["agent: Option&lt;Agent&gt;"]
        FunctionsObj["functions: Functions"]
    end
    
    LLM -.-> Model
    Session -.-> SessionObj
    RAG -.-> RagObj
```

Sources: [src/config/mod.rs:99-175]()

---

## LLM Parameters

These parameters control the behavior of language model interactions.

### `model`

**Type**: `String` (field name: `model_id`)  
**Default**: First available model from clients  
**Environment**: `AICHAT_MODEL`

Specifies the default LLM to use. Format: `<provider>:<model-name>` (e.g., `openai:gpt-4o`, `claude:claude-3-5-sonnet-20241022`).

```yaml
model: openai:gpt-4o
```

### `temperature`

**Type**: `Option<f64>`  
**Default**: `null`  
**Environment**: `AICHAT_TEMPERATURE`  
**Range**: 0.0 to 1.0 (or model-specific range)

Controls randomness in model responses. Lower values make output more deterministic.

```yaml
temperature: 0.7
```

### `top_p`

**Type**: `Option<f64>`  
**Default**: `null`  
**Environment**: `AICHAT_TOP_P`  
**Range**: 0.0 to 1.0 (or 0.0 to 2.0 for some models)

Nucleus sampling parameter. Controls diversity by sampling from top probability mass.

```yaml
top_p: 0.9
```

Sources: [src/config/mod.rs:102-106](), [src/config/mod.rs:2249-2257](), [config.example.yaml:1-4]()

---

## Behavior Settings

These settings control the operational behavior of aichat.

### `stream`

**Type**: `bool`  
**Default**: `true`  
**Environment**: `AICHAT_STREAM`

Controls whether to use streaming API for real-time token generation.

```yaml
stream: true
```

### `save`

**Type**: `bool`  
**Default**: `false`  
**Environment**: `AICHAT_SAVE`

Indicates whether to persist messages to the messages file (`messages.md`).

```yaml
save: true
```

### `keybindings`

**Type**: `String`  
**Default**: `"emacs"`  
**Environment**: `AICHAT_KEYBINDINGS`  
**Options**: `"emacs"`, `"vi"`

Choose keybinding style for REPL mode line editing.

```yaml
keybindings: emacs
```

### `editor`

**Type**: `Option<String>`  
**Default**: `null` (falls back to `$VISUAL` or `$EDITOR`)  
**Environment**: `AICHAT_EDITOR`

Specifies the command used to edit input buffers or sessions. If not set, checks `$VISUAL`, then `$EDITOR`, finally defaults to `nano` (Unix) or `notepad` (Windows).

```yaml
editor: vim
```

### `wrap`

**Type**: `Option<String>`  
**Default**: `null` (no wrapping)  
**Environment**: `AICHAT_WRAP`  
**Options**: `"no"`, `"auto"`, or numeric value (e.g., `"80"`)

Controls text wrapping in output.

```yaml
wrap: auto
```

### `wrap_code`

**Type**: `bool`  
**Default**: `false`  
**Environment**: `AICHAT_WRAP_CODE`

Enables or disables wrapping of code blocks.

```yaml
wrap_code: false
```

### `dry_run`

**Type**: `bool`  
**Default**: `false`  
**Environment**: `AICHAT_DRY_RUN`

When enabled, displays the request that would be sent without actually making the API call.

Sources: [src/config/mod.rs:108-114](), [src/config/mod.rs:2259-2281](), [config.example.yaml:6-12]()

---

## Function Calling Configuration

Settings for integrating external tools via function calling. See [Function Calling and Tool Execution](#8.4) for implementation details.

### `function_calling`

**Type**: `bool`  
**Default**: `true`  
**Environment**: `AICHAT_FUNCTION_CALLING`

Globally enables or disables function calling capability.

```yaml
function_calling: true
```

### `mapping_tools`

**Type**: `IndexMap<String, String>`  
**Default**: `{}`  
**Environment**: `AICHAT_MAPPING_TOOLS` (JSON format)

Defines aliases for tool or toolset combinations. Maps a short name to a comma-separated list of function names.

```yaml
mapping_tools:
  fs: 'fs_cat,fs_ls,fs_mkdir,fs_rm,fs_write'
  web: 'web_search,web_scrape'
```

### `use_tools`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_USE_TOOLS`

Specifies which tools to use by default. Can reference function names directly or use aliases from `mapping_tools`.

```yaml
use_tools: 'fs,web_search'
```

Sources: [src/config/mod.rs:116-118](), [src/config/mod.rs:2283-2293](), [config.example.yaml:14-19]()

---

## Prelude System

Prelude settings automatically activate roles, sessions, or both when entering a specific working mode.

### `repl_prelude`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_REPL_PRELUDE`  
**Format**: `role:<name>`, `session:<name>`, or `<session>:<role>`

Set a default role or session for REPL mode.

```yaml
repl_prelude: 'session:default'
```

### `cmd_prelude`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_CMD_PRELUDE`  
**Format**: Same as `repl_prelude`

Set a default role or session for CMD mode (one-shot execution).

```yaml
cmd_prelude: 'role:code'
```

### `agent_prelude`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_AGENT_PRELUDE`

Set a session to use when starting an agent.

```yaml
agent_prelude: 'temp'
```

**Prelude Resolution Logic:**

```mermaid
graph TB
    Start["apply_prelude()"]
    
    CheckState{"state().is_empty()?"}
    CheckMode{"working_mode?"}
    
    GetPrelude["Get prelude for mode"]
    ParseFormat{"Parse format"}
    
    RoleOnly["use_role(name)"]
    SessionOnly["use_session(name)"]
    SessionRole["use_session(session)<br/>then use_role(role)"]
    
    Done["Prelude Applied"]
    Skip["Skip"]
    
    Start --> CheckState
    CheckState -->|No| Skip
    CheckState -->|Yes| CheckMode
    
    CheckMode -->|REPL| GetPrelude
    CheckMode -->|CMD| GetPrelude
    CheckMode -->|Serve| Skip
    
    GetPrelude --> ParseFormat
    
    ParseFormat -->|"role:name"| RoleOnly
    ParseFormat -->|"session:name"| SessionOnly
    ParseFormat -->|"session:role"| SessionRole
    
    RoleOnly --> Done
    SessionOnly --> Done
    SessionRole --> Done
```

Sources: [src/config/mod.rs:120-122](), [src/config/mod.rs:1612-1650](), [config.example.yaml:21-24]()

---

## Session Management

Configuration for session persistence, compression, and summarization.

### `save_session`

**Type**: `Option<bool>`  
**Default**: `null`  
**Environment**: `AICHAT_SAVE_SESSION`

Controls session persistence behavior:
- `true`: Auto-save sessions
- `false`: Never save sessions
- `null`: Prompt user when exiting

```yaml
save_session: null
```

### `compress_threshold`

**Type**: `usize`  
**Default**: `4000`  
**Environment**: `AICHAT_COMPRESS_THRESHOLD`

Token count threshold that triggers automatic session compression. When exceeded, the session history is summarized.

```yaml
compress_threshold: 4000
```

### `summarize_prompt`

**Type**: `Option<String>`  
**Default**: `"Summarize the discussion briefly in 200 words or less to use as a prompt for future context."`  
**Environment**: `AICHAT_SUMMARIZE_PROMPT`

Prompt used to generate a session summary during compression.

```yaml
summarize_prompt: 'Summarize the discussion briefly in 200 words or less to use as a prompt for future context.'
```

### `summary_prompt`

**Type**: `Option<String>`  
**Default**: `"This is a summary of the chat history as a recap: "`  
**Environment**: `AICHAT_SUMMARY_PROMPT`

Prefix text prepended to the summary when injected into the session.

```yaml
summary_prompt: 'This is a summary of the chat history as a recap: '
```

**Session Compression Flow:**

```mermaid
graph TB
    MessageAdd["Add message to session"]
    CheckTokens{"tokens >=<br/>compress_threshold?"}
    SetFlag["session.set_compressing(true)"]
    SpawnTask["tokio::spawn async task"]
    
    CreateInput["Input::from_str()<br/>with summarize_prompt"]
    FetchSummary["input.fetch_chat_text()"]
    CompressSession["session.compress()<br/>with summary"]
    ClearFlag["session.set_compressing(false)"]
    
    Continue["Continue"]
    
    MessageAdd --> CheckTokens
    CheckTokens -->|No| Continue
    CheckTokens -->|Yes| SetFlag
    SetFlag --> SpawnTask
    
    SpawnTask --> CreateInput
    CreateInput --> FetchSummary
    FetchSummary --> CompressSession
    CompressSession --> ClearFlag
```

Sources: [src/config/mod.rs:124-127](), [src/config/mod.rs:1224-1285](), [src/config/mod.rs:71-73](), [config.example.yaml:26-34]()

---

## RAG Configuration

Settings for Retrieval Augmented Generation. See [RAG System](#9) for detailed implementation.

### `rag_embedding_model`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_RAG_EMBEDDING_MODEL`

Specifies the embedding model used for document vectorization and context retrieval.

```yaml
rag_embedding_model: 'openai:text-embedding-3-small'
```

### `rag_reranker_model`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_RAG_RERANKER_MODEL`

Specifies the reranker model used for sorting retrieved documents by relevance.

```yaml
rag_reranker_model: 'cohere:rerank-english-v3.0'
```

### `rag_top_k`

**Type**: `usize`  
**Default**: `5`  
**Environment**: `AICHAT_RAG_TOP_K`

Number of documents to retrieve for answering queries.

```yaml
rag_top_k: 5
```

### `rag_chunk_size`

**Type**: `Option<usize>`  
**Default**: `null` (uses model default)  
**Environment**: `AICHAT_RAG_CHUNK_SIZE`

Defines the size of chunks for document processing in characters.

```yaml
rag_chunk_size: 1000
```

### `rag_chunk_overlap`

**Type**: `Option<usize>`  
**Default**: `null` (calculated as 10% of chunk_size)  
**Environment**: `AICHAT_RAG_CHUNK_OVERLAP`

Defines the character overlap between consecutive chunks.

```yaml
rag_chunk_overlap: 100
```

### `rag_template`

**Type**: `Option<String>`  
**Default**: See [src/config/mod.rs:75-92]()  
**Environment**: `AICHAT_RAG_TEMPLATE`

Template for structuring RAG-enhanced queries. Uses placeholders:
- `__CONTEXT__`: Replaced with retrieved document context
- `__INPUT__`: Replaced with user query

```yaml
rag_template: |
  Answer the query based on the context.
  
  <context>
  __CONTEXT__
  </context>
  
  <query>
  __INPUT__
  </query>
```

Sources: [src/config/mod.rs:129-134](), [src/config/mod.rs:2318-2335](), [src/config/mod.rs:75-92](), [config.example.yaml:36-63]()

---

## Document Loaders

Configuration for loading different file formats in RAG and file input operations.

### `document_loaders`

**Type**: `HashMap<String, String>`  
**Default**: `{ "pdf": "pdftotext $1 -", "docx": "pandoc --to plain $1" }`  
**Environment**: `AICHAT_DOCUMENT_LOADERS` (JSON format)

Maps file extensions to shell commands for loading documents. Use `$1` for input file and `$2` for output file (if `$2` is omitted, stdout is used).

```yaml
document_loaders:
  pdf: 'pdftotext $1 -'
  docx: 'pandoc --to plain $1'
  html: 'pandoc --from html --to plain $1'
  epub: 'pandoc --from epub --to plain $1'
```

**Loader Execution Flow:**

```mermaid
graph LR
    File["Document File"]
    
    ExtCheck{"File extension<br/>in loaders?"}
    GetLoader["Get loader command"]
    ReplaceVars["Replace $1 with file path"]
    Execute["Execute shell command"]
    Capture["Capture stdout/file"]
    
    Text["Plain Text Output"]
    PassThrough["Read file directly"]
    
    File --> ExtCheck
    ExtCheck -->|Yes| GetLoader
    ExtCheck -->|No| PassThrough
    
    GetLoader --> ReplaceVars
    ReplaceVars --> Execute
    Execute --> Capture
    Capture --> Text
    
    PassThrough --> Text
```

Sources: [src/config/mod.rs:136-137](), [src/config/mod.rs:2337-2341](), [src/config/mod.rs:2402-2409](), [config.example.yaml:64-70]()

---

## Appearance Settings

Configuration for visual rendering and terminal display.

### `highlight`

**Type**: `bool`  
**Default**: `true`  
**Environment**: `AICHAT_HIGHLIGHT`, `NO_COLOR`

Controls syntax highlighting for markdown and code blocks. Automatically disabled if `NO_COLOR` environment variable is set.

```yaml
highlight: true
```

### `theme`

**Type**: `Option<String>`  
**Default**: `null` (auto-detected from terminal color scheme)  
**Environment**: `AICHAT_THEME`  
**Options**: `"light"`, `"dark"`, or custom theme file path

Activates a color theme. Auto-detection uses terminal color scheme if available.

```yaml
theme: dark
```

**Theme Resolution:**

```mermaid
graph TB
    Start["render_options()"]
    
    CheckHighlight{"highlight<br/>enabled?"}
    CheckThemeSet{"theme<br/>configured?"}
    CheckCustom{"Custom theme<br/>file exists?"}
    
    LoadCustom["Load custom .tmTheme"]
    UseBuiltin["Use built-in theme"]
    AutoDetect["color_scheme()<br/>Auto-detect"]
    
    NoTheme["theme = None"]
    
    Start --> CheckHighlight
    CheckHighlight -->|No| NoTheme
    CheckHighlight -->|Yes| CheckThemeSet
    
    CheckThemeSet -->|Yes| CheckCustom
    CheckThemeSet -->|No| AutoDetect
    
    CheckCustom -->|Yes| LoadCustom
    CheckCustom -->|No| UseBuiltin
    
    AutoDetect --> UseBuiltin
```

### `left_prompt`

**Type**: `Option<String>`  
**Default**: See [src/config/mod.rs:94]()  
**Environment**: `AICHAT_LEFT_PROMPT`

Custom REPL left prompt template. Supports variable interpolation (see prompt customization guide).

```yaml
left_prompt: '{color.green}{role}{color.cyan}>{color.reset} '
```

### `right_prompt`

**Type**: `Option<String>`  
**Default**: See [src/config/mod.rs:95]()  
**Environment**: `AICHAT_RIGHT_PROMPT`

Custom REPL right prompt template.

```yaml
right_prompt: '{color.purple}{consume_tokens}{color.reset}'
```

Sources: [src/config/mod.rs:139-142](), [src/config/mod.rs:2343-2367](), [src/config/mod.rs:1911-1941](), [config.example.yaml:72-79]()

---

## Miscellaneous Settings

### `serve_addr`

**Type**: `Option<String>`  
**Default**: `"127.0.0.1:8000"`  
**Environment**: `AICHAT_SERVE_ADDR`

Server listening address for HTTP API mode. See [Server Mode and HTTP API](#5.3).

```yaml
serve_addr: 127.0.0.1:8000
```

### `user_agent`

**Type**: `Option<String>`  
**Default**: `null`  
**Environment**: `AICHAT_USER_AGENT`  
**Special**: Use `"auto"` to set to `aichat/<version>`

Set User-Agent HTTP header for API requests.

```yaml
user_agent: auto
```

### `save_shell_history`

**Type**: `bool`  
**Default**: `true`  
**Environment**: `AICHAT_SAVE_SHELL_HISTORY`

Whether to save shell execution commands to history file.

```yaml
save_shell_history: true
```

### `sync_models_url`

**Type**: `Option<String>`  
**Default**: `"https://raw.githubusercontent.com/sigoden/aichat/refs/heads/main/models.yaml"`  
**Environment**: `AICHAT_SYNC_MODELS_URL`

URL for syncing model definitions. Used by `.sync_models` command.

```yaml
sync_models_url: https://raw.githubusercontent.com/sigoden/aichat/refs/heads/main/models.yaml
```

Sources: [src/config/mod.rs:144-147](), [src/config/mod.rs:66-69](), [src/config/mod.rs:2369-2380](), [config.example.yaml:81-86]()

---

## Clients Configuration

The `clients` array defines AI provider configurations. Each client supports multiple models and can be customized with patches.

### Client Structure

```yaml
clients:
  - type: <provider-type>
    name: <optional-identifier>
    api_base: <base-url>
    api_key: <api-key>
    models:
      - name: <model-name>
        max_input_tokens: <integer>
        supports_vision: <boolean>
        supports_function_calling: <boolean>
    patch:
      chat_completions:
        <regex-pattern>:
          url: <override-url>
          body:
            <json-patches>
          headers:
            <key>: <value>
    extra:
      proxy: <proxy-url>
      connect_timeout: <seconds>
```

**Client Configuration Flow:**

```mermaid
graph TB
    ClientsArray["clients: Vec&lt;ClientConfig&gt;"]
    
    ParseYAML["Parse YAML into<br/>Vec&lt;ClientConfig&gt;"]
    CreateClients["create_client_config()<br/>for each client"]
    
    LoadModels["Load models from<br/>models.yaml"]
    MergeCustom["Merge custom model<br/>definitions"]
    RegisterClient["register_client!<br/>macro registration"]
    
    ClientReady["Client Ready<br/>for use"]
    
    ClientsArray --> ParseYAML
    ParseYAML --> CreateClients
    CreateClients --> LoadModels
    LoadModels --> MergeCustom
    MergeCustom --> RegisterClient
    RegisterClient --> ClientReady
```

### Common Client Types

| Type | Description | Example |
|------|-------------|---------|
| `openai` | OpenAI official API | `type: openai` |
| `openai-compatible` | OpenAI-compatible providers | `type: openai-compatible, name: ollama` |
| `gemini` | Google Gemini | `type: gemini` |
| `claude` | Anthropic Claude | `type: claude` |
| `cohere` | Cohere | `type: cohere` |
| `azure-openai` | Azure OpenAI Service | `type: azure-openai` |
| `vertexai` | Google Vertex AI | `type: vertexai` |
| `bedrock` | AWS Bedrock | `type: bedrock` |

### OpenAI Client Example

```yaml
- type: openai
  api_base: https://api.openai.com/v1
  api_key: sk-xxx
  organization_id: org-xxx
```

### OpenAI-Compatible Client Example

```yaml
- type: openai-compatible
  name: ollama
  api_base: http://localhost:11434/v1
  api_key: xxx
  models:
    - name: llama3.1
      max_input_tokens: 128000
      supports_function_calling: true
    - name: nomic-embed-text
      type: embedding
      default_chunk_size: 1000
      max_batch_size: 50
```

### Model Definition Fields

| Field | Type | Description |
|-------|------|-------------|
| `name` | String | Model identifier |
| `type` | String | Model type: `chat` (default), `embedding`, `reranker` |
| `max_input_tokens` | Integer | Maximum input context size |
| `max_output_tokens` | Integer | Maximum output token limit |
| `input_price` | Float | Price per million input tokens |
| `output_price` | Float | Price per million output tokens |
| `supports_vision` | Boolean | Whether model supports image input |
| `supports_function_calling` | Boolean | Whether model supports function calling |
| `default_chunk_size` | Integer | For embedding models: default chunk size |
| `max_batch_size` | Integer | For embedding models: max batch size |

### Patch System

The `patch` configuration allows modifying API requests per model or model pattern.

```yaml
patch:
  chat_completions:
    '.*':  # Regex pattern matching model names
      url: 'https://custom-endpoint.com/v1/chat'
      body:
        custom_param: value
      headers:
        X-Custom-Header: 'custom-value'
  embeddings:
    'embed-.*':
      body:
        encoding_format: 'float'
```

**Patch Application:**

```mermaid
graph LR
    Request["API Request"]
    
    CheckPatch{"Patch config<br/>exists?"}
    MatchModel{"Model name<br/>matches regex?"}
    
    ApplyURL["Apply URL patch"]
    ApplyBody["Merge body patches"]
    ApplyHeaders["Add headers"]
    
    Send["Send Request"]
    
    Request --> CheckPatch
    CheckPatch -->|Yes| MatchModel
    CheckPatch -->|No| Send
    
    MatchModel -->|Yes| ApplyURL
    MatchModel -->|No| Send
    
    ApplyURL --> ApplyBody
    ApplyBody --> ApplyHeaders
    ApplyHeaders --> Send
```

### Extra Configuration

```yaml
extra:
  proxy: socks5://127.0.0.1:1080
  connect_timeout: 10
```

Sources: [src/config/mod.rs:149](), [config.example.yaml:88-318]()

---

## Configuration Source Precedence

Configuration values are resolved in the following order (highest to lowest priority):

```mermaid
graph TB
    subgraph "Priority 1: Highest"
        EnvVars["Environment Variables<br/>AICHAT_* prefix"]
    end
    
    subgraph "Priority 2: Medium"
        ConfigFile["config.yaml<br/>User configuration"]
    end
    
    subgraph "Priority 3: Lowest"
        Defaults["Default Values<br/>Config::default()"]
    end
    
    subgraph "Special"
        EnvFile[".env File<br/>Loaded before everything"]
        DynamicConfig["Dynamic Config<br/>from AICHAT_PROVIDER env"]
    end
    
    EnvFile -.->|Sets env vars| EnvVars
    
    FinalConfig["Final Configuration<br/>Arc&lt;RwLock&lt;Config&gt;&gt;"]
    
    Defaults --> ConfigFile
    ConfigFile --> EnvVars
    EnvVars --> FinalConfig
    
    DynamicConfig -.->|Alternative to ConfigFile| EnvVars
```

**Resolution Process:**

1. **Load `.env` file** [src/config/mod.rs:2422-2439]() - Sets environment variables
2. **Load config file** [src/config/mod.rs:2201-2223]() or **generate dynamic config** [src/config/mod.rs:2225-2246]()
3. **Apply defaults** [src/config/mod.rs:177-241]() for unset fields
4. **Override with environment variables** [src/config/mod.rs:2248-2381]()

Sources: [src/config/mod.rs:246-287](), [src/config/mod.rs:2422-2439]()

---

## Environment Variable Reference

All configuration parameters can be overridden via environment variables with the `AICHAT_` prefix.

| Configuration Field | Environment Variable | Type |
|---------------------|---------------------|------|
| `model` | `AICHAT_MODEL` | String |
| `temperature` | `AICHAT_TEMPERATURE` | Float |
| `top_p` | `AICHAT_TOP_P` | Float |
| `dry_run` | `AICHAT_DRY_RUN` | Boolean |
| `stream` | `AICHAT_STREAM` | Boolean |
| `save` | `AICHAT_SAVE` | Boolean |
| `keybindings` | `AICHAT_KEYBINDINGS` | String |
| `editor` | `AICHAT_EDITOR` | String |
| `wrap` | `AICHAT_WRAP` | String |
| `wrap_code` | `AICHAT_WRAP_CODE` | Boolean |
| `function_calling` | `AICHAT_FUNCTION_CALLING` | Boolean |
| `mapping_tools` | `AICHAT_MAPPING_TOOLS` | JSON |
| `use_tools` | `AICHAT_USE_TOOLS` | String |
| `repl_prelude` | `AICHAT_REPL_PRELUDE` | String |
| `cmd_prelude` | `AICHAT_CMD_PRELUDE` | String |
| `agent_prelude` | `AICHAT_AGENT_PRELUDE` | String |
| `save_session` | `AICHAT_SAVE_SESSION` | Boolean |
| `compress_threshold` | `AICHAT_COMPRESS_THRESHOLD` | Integer |
| `summarize_prompt` | `AICHAT_SUMMARIZE_PROMPT` | String |
| `summary_prompt` | `AICHAT_SUMMARY_PROMPT` | String |
| `rag_embedding_model` | `AICHAT_RAG_EMBEDDING_MODEL` | String |
| `rag_reranker_model` | `AICHAT_RAG_RERANKER_MODEL` | String |
| `rag_top_k` | `AICHAT_RAG_TOP_K` | Integer |
| `rag_chunk_size` | `AICHAT_RAG_CHUNK_SIZE` | Integer |
| `rag_chunk_overlap` | `AICHAT_RAG_CHUNK_OVERLAP` | Integer |
| `rag_template` | `AICHAT_RAG_TEMPLATE` | String |
| `document_loaders` | `AICHAT_DOCUMENT_LOADERS` | JSON |
| `highlight` | `AICHAT_HIGHLIGHT` | Boolean |
| `theme` | `AICHAT_THEME` | String |
| `left_prompt` | `AICHAT_LEFT_PROMPT` | String |
| `right_prompt` | `AICHAT_RIGHT_PROMPT` | String |
| `serve_addr` | `AICHAT_SERVE_ADDR` | String |
| `user_agent` | `AICHAT_USER_AGENT` | String |
| `save_shell_history` | `AICHAT_SAVE_SHELL_HISTORY` | Boolean |
| `sync_models_url` | `AICHAT_SYNC_MODELS_URL` | String |

### Special Environment Variables

| Variable | Purpose |
|----------|---------|
| `AICHAT_CONFIG_DIR` | Override configuration directory |
| `AICHAT_CONFIG_FILE` | Override config file path |
| `AICHAT_PROVIDER` | Dynamic provider configuration (bypasses config file) |
| `AICHAT_PLATFORM` | Alias for `AICHAT_PROVIDER` |
| `NO_COLOR` | Disable all color output |
| `AICHAT_LOG_LEVEL` | Set logging level |
| `AICHAT_LOG_PATH` | Set log file path |

### Environment File (`.env`)

The system automatically loads environment variables from `.env` file at:
- `$AICHAT_ENV_FILE` (if set)
- `<config-dir>/.env`

```bash
# Example .env file
AICHAT_MODEL=openai:gpt-4o
AICHAT_TEMPERATURE=0.7
OPENAI_API_KEY=sk-xxx
```

Sources: [src/config/mod.rs:2248-2381](), [src/config/mod.rs:2422-2439]()

---

## Runtime Configuration Updates

Certain configuration parameters can be updated at runtime using the `.set` REPL command.

**Mutable Parameters:**

```mermaid
graph TB
    SetCommand[".set command"]
    
    ParseArgs["Parse key value"]
    
    UpdateTemp["set_temperature()"]
    UpdateTopP["set_top_p()"]
    UpdateTools["set_use_tools()"]
    UpdateMaxTokens["set_max_output_tokens()"]
    UpdateSession["set_save_session()"]
    UpdateCompress["set_compress_threshold()"]
    UpdateRAGReranker["set_rag_reranker_model()"]
    UpdateRAGTopK["set_rag_top_k()"]
    
    UpdateDirect["Direct field update"]
    
    Apply["Apply to Config"]
    
    SetCommand --> ParseArgs
    
    ParseArgs -->|temperature| UpdateTemp
    ParseArgs -->|top_p| UpdateTopP
    ParseArgs -->|use_tools| UpdateTools
    ParseArgs -->|max_output_tokens| UpdateMaxTokens
    ParseArgs -->|save_session| UpdateSession
    ParseArgs -->|compress_threshold| UpdateCompress
    ParseArgs -->|rag_reranker_model| UpdateRAGReranker
    ParseArgs -->|rag_top_k| UpdateRAGTopK
    
    ParseArgs -->|dry_run, stream, etc| UpdateDirect
    
    UpdateTemp --> Apply
    UpdateTopP --> Apply
    UpdateTools --> Apply
    UpdateMaxTokens --> Apply
    UpdateSession --> Apply
    UpdateCompress --> Apply
    UpdateRAGReranker --> Apply
    UpdateRAGTopK --> Apply
    UpdateDirect --> Apply
```

**Updatable at Runtime:**

| Parameter | Scope | Method |
|-----------|-------|--------|
| `temperature` | Current role/session/global | `Config::update()` |
| `top_p` | Current role/session/global | `Config::update()` |
| `use_tools` | Current role/session/global | `Config::update()` |
| `max_output_tokens` | Current model | `Config::update()` |
| `save_session` | Current session/global | `Config::update()` |
| `compress_threshold` | Current session/global | `Config::update()` |
| `rag_reranker_model` | Current RAG/global | `Config::set_rag_reranker_model()` |
| `rag_top_k` | Current RAG/global | `Config::set_rag_top_k()` |
| `dry_run` | Global | Direct field update |
| `function_calling` | Global | Direct field update |
| `stream` | Global | Direct field update |
| `save` | Global | Direct field update |
| `highlight` | Global | Direct field update |

Sources: [src/config/mod.rs:629-695](), [src/config/mod.rs:766-856]()

---

# Page: State Management and Context Switching

# State Management and Context Switching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/config/mod.rs](src/config/mod.rs)

</details>



This page documents AIChat's state management system, which enforces mutual exclusivity between major components (Role, Session, Agent, RAG) and manages configuration cascading through a hierarchy. The `StateFlags` bitflags structure tracks active components, the `RoleLike` trait provides polymorphic access to configuration, and the `AssertState` enum validates state transitions before command execution.

For information about the overall Config structure and file-based configuration, see [Configuration File Reference](#3.1). For details about individual components (Roles, Sessions, Agents, RAG), see their respective sections: [Role System](#3.3), [Session Management](#3.4), [Agent System](#8), and [RAG System](#9).

---

## StateFlags: Component Activity Tracking

The `StateFlags` bitflags structure (defined at [src/config/mod.rs:2583-2592]()) provides a compact representation of which components are currently active in the application. Each flag represents a distinct state, and the `Config::state()` method (at [src/config/mod.rs:433-454]()) computes the current flags based on the presence and state of components.

### StateFlags Bit Structure

```mermaid
graph TD
    subgraph "StateFlags Bitflags (u32)"
        ROLE["ROLE (1 << 0)<br/>Temporary or permanent role active"]
        SESSION_EMPTY["SESSION_EMPTY (1 << 1)<br/>Session exists but has no messages"]
        SESSION["SESSION (1 << 2)<br/>Session with messages active"]
        RAG["RAG (1 << 3)<br/>RAG instance attached"]
        AGENT["AGENT (1 << 4)<br/>Agent active"]
    end
    
    subgraph "Config Fields"
        ConfigRole["config.role: Option<Role>"]
        ConfigSession["config.session: Option<Session>"]
        ConfigRAG["config.rag: Option<Arc<Rag>>"]
        ConfigAgent["config.agent: Option<Agent>"]
    end
    
    ConfigRole -->|"Some(role)"| ROLE
    ConfigSession -->|"Some(session)"| SESSION_EMPTY
    ConfigSession -->|"Some(session) && !empty"| SESSION
    ConfigRAG -->|"Some(rag)"| RAG
    ConfigAgent -->|"Some(agent)"| AGENT
    
    SESSION_EMPTY -.->|"Special case: Session can also"| ROLE
    SESSION -.->|"contain a role, setting ROLE flag"| ROLE
```

**Sources:** [src/config/mod.rs:2583-2592](), [src/config/mod.rs:433-454]()

### State Computation Logic

The `Config::state()` method implements the flag computation:

```mermaid
flowchart TD
    Start["state() method called"] --> CheckSession{"session.is_some()?"}
    
    CheckSession -->|"Yes"| CheckEmpty{"session.is_empty()?"}
    CheckEmpty -->|"Yes"| SetSessionEmpty["flags |= SESSION_EMPTY"]
    CheckEmpty -->|"No"| SetSession["flags |= SESSION"]
    
    SetSessionEmpty --> CheckSessionRole{"session.role_name().is_some()?"}
    SetSession --> CheckSessionRole
    
    CheckSessionRole -->|"Yes"| SetSessionRoleFlag["flags |= ROLE"]
    CheckSessionRole -->|"No"| CheckDirectRole
    
    CheckSession -->|"No"| CheckDirectRole{"role.is_some()?"}
    CheckDirectRole -->|"Yes"| SetRoleFlag["flags |= ROLE"]
    CheckDirectRole -->|"No"| CheckAgent
    
    SetSessionRoleFlag --> CheckAgent
    SetRoleFlag --> CheckAgent
    
    CheckAgent{"agent.is_some()?"} -->|"Yes"| SetAgent["flags |= AGENT"]
    CheckAgent -->|"No"| CheckRAG
    SetAgent --> CheckRAG
    
    CheckRAG{"rag.is_some()?"} -->|"Yes"| SetRAG["flags |= RAG"]
    CheckRAG -->|"No"| Return
    SetRAG --> Return["return flags"]
```

**Key observations:**
- Sessions can contain roles, so both `SESSION` and `ROLE` flags can be set simultaneously
- `SESSION_EMPTY` is mutually exclusive with `SESSION` (checked first)
- Agents and RAG are independent flags that can coexist with sessions

**Sources:** [src/config/mod.rs:433-454]()

---

## Mutual Exclusivity Enforcement

AIChat enforces strict mutual exclusivity rules to prevent conflicting contexts from being active simultaneously. The primary rules are:

| Component | Cannot Coexist With | Enforcement Point |
|-----------|---------------------|-------------------|
| Agent | Another Agent | `use_agent()` at line 1497 |
| Agent | Role (direct) | `use_role_obj()` at line 880 |
| Agent | RAG (when starting) | `use_rag()` at line 1345 |
| Session | Another Session | `use_session()` at line 1074 |

### Mutual Exclusivity Enforcement Flow

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant SessionOpt as "config.session: Option<Session>"
    participant AgentOpt as "config.agent: Option<Agent>"
    participant RoleOpt as "config.role: Option<Role>"
    participant RAGOpt as "config.rag: Option<Arc<Rag>>"
    
    Note over User,RAGOpt: Attempting to start a Role
    User->>Config: use_role_obj(role)
    Config->>AgentOpt: is_some()?
    
    alt Agent is active
        AgentOpt-->>Config: true
        Config-->>User: bail!("Cannot perform this operation<br/>because you are using an agent")
    else No agent
        AgentOpt-->>Config: false
        Config->>SessionOpt: is_some()?
        
        alt Session exists
            SessionOpt-->>Config: true
            Config->>SessionOpt: guard_empty()?
            SessionOpt-->>Config: OK if empty
            Config->>SessionOpt: set_role(role)
            SessionOpt-->>User: Success
        else No session
            SessionOpt-->>Config: false
            Config->>RoleOpt: Some(role)
            RoleOpt-->>User: Success
        end
    end
    
    Note over User,RAGOpt: Attempting to start an Agent
    User->>Config: use_agent(name, ...)
    Config->>AgentOpt: is_some()?
    
    alt Already in agent
        AgentOpt-->>Config: true
        Config-->>User: bail!("Already in an agent,<br/>please run '.exit agent' first")
    else No agent
        AgentOpt-->>Config: false
        Config->>Config: Agent::init(...)
        Config->>AgentOpt: Some(agent)
        Config->>RAGOpt: agent.rag()
        AgentOpt-->>User: Success
    end
```

**Sources:** [src/config/mod.rs:879-890](), [src/config/mod.rs:1488-1516](), [src/config/mod.rs:1340-1372](), [src/config/mod.rs:1073-1127]()

### Validation Points in Code

The enforcement occurs at specific methods:

1. **`use_role_obj()`** ([src/config/mod.rs:879-890]()):
   - Checks `self.agent.is_some()` and bails if true
   - If session exists, calls `session.guard_empty()` to ensure no messages
   - Sets role on session or config directly

2. **`use_agent()`** ([src/config/mod.rs:1488-1516]()):
   - Checks `config.read().agent.is_some()` and bails if already in agent
   - Sets `config.rag` from agent's RAG (agents own their RAG)

3. **`use_rag()`** ([src/config/mod.rs:1340-1372]()):
   - Checks `config.read().agent.is_some()` and bails (agents control RAG)

4. **`use_session()`** ([src/config/mod.rs:1073-1127]()):
   - Checks `self.session.is_some()` and bails if already in session

**Sources:** [src/config/mod.rs:879-890](), [src/config/mod.rs:1488-1516](), [src/config/mod.rs:1340-1372](), [src/config/mod.rs:1073-1127]()

---

## RoleLike Trait and Configuration Hierarchy

The `RoleLike` trait (defined in [src/config/role.rs]()) provides a polymorphic interface for accessing and modifying configuration across Role, Session, and Agent components. This enables uniform configuration management regardless of which component is active.

### RoleLike Trait Implementation Hierarchy

```mermaid
classDiagram
    class RoleLike {
        <<trait>>
        +name() String
        +model() &Model
        +set_model(model: Model)
        +temperature() Option~f64~
        +set_temperature(value: Option~f64~)
        +top_p() Option~f64~
        +set_top_p(value: Option~f64~)
        +use_tools() Option~String~
        +set_use_tools(value: Option~String~)
        +to_role() Role
    }
    
    class Role {
        -name: String
        -model: Model
        -temperature: Option~f64~
        -top_p: Option~f64~
        -use_tools: Option~String~
    }
    
    class Session {
        -name: String
        -model: Model
        -role: Option~Role~
        -messages: Vec~Message~
        +delegate to role if present
    }
    
    class Agent {
        -name: String
        -config: AgentConfig
        -variables: HashMap
        +delegate to internal role
    }
    
    RoleLike <|.. Role : implements
    RoleLike <|.. Session : implements
    RoleLike <|.. Agent : implements
    
    Session --> Role : "may contain"
    Agent --> Role : "constructs from config"
```

**Sources:** [src/config/role.rs](), [src/config/mod.rs:514-524]()

### Configuration Access Pattern

The `Config::role_like_mut()` method ([src/config/mod.rs:514-524]()) provides polymorphic access to the active component:

```mermaid
flowchart TD
    Start["role_like_mut() called"] --> CheckSession{"self.session.as_mut()"}
    
    CheckSession -->|"Some(session)"| ReturnSession["return Some(session)<br/>as &mut dyn RoleLike"]
    CheckSession -->|"None"| CheckAgent{"self.agent.as_mut()"}
    
    CheckAgent -->|"Some(agent)"| ReturnAgent["return Some(agent)<br/>as &mut dyn RoleLike"]
    CheckAgent -->|"None"| CheckRole{"self.role.as_mut()"}
    
    CheckRole -->|"Some(role)"| ReturnRole["return Some(role)<br/>as &mut dyn RoleLike"]
    CheckRole -->|"None"| ReturnNone["return None"]
    
    style ReturnSession fill:#e1f5ff
    style ReturnAgent fill:#ffe1f5
    style ReturnRole fill:#e1ffe1
```

**Priority order:** Session > Agent > Role > None

This hierarchy means that when setting configuration (e.g., temperature), the value is applied to the most specific active component. For example:

- If in a session: `set_temperature()` modifies the session's temperature
- If using an agent (no session): modifies the agent's temperature
- If using a role only: modifies the role's temperature
- If none active: modifies global config temperature

**Sources:** [src/config/mod.rs:514-524](), [src/config/mod.rs:766-785]()

### Configuration Cascading

The `current_model()` method ([src/config/mod.rs:502-512]()) demonstrates how configuration reads cascade through the hierarchy:

```mermaid
flowchart LR
    Start["current_model() called"] --> CheckSession{"session.as_ref()"}
    
    CheckSession -->|"Some(session)"| SessionModel["return session.model()"]
    CheckSession -->|"None"| CheckAgent{"agent.as_ref()"}
    
    CheckAgent -->|"Some(agent)"| AgentModel["return agent.model()"]
    CheckAgent -->|"None"| CheckRole{"role.as_ref()"}
    
    CheckRole -->|"Some(role)"| RoleModel["return role.model()"]
    CheckRole -->|"None"| GlobalModel["return &self.model"]
    
    style SessionModel fill:#e1f5ff
    style AgentModel fill:#ffe1f5
    style RoleModel fill:#e1ffe1
    style GlobalModel fill:#fff4e1
```

**Read priority:** Session > Agent > Role > Global Config

This creates a cascading configuration system where more specific contexts override more general ones.

**Sources:** [src/config/mod.rs:502-512]()

---

## Context Switching Operations

Context switching operations activate or deactivate components, updating the `StateFlags` and enforcing mutual exclusivity. Each component has paired `use_*` and `exit_*` methods.

### Context Switching State Machine

```mermaid
stateDiagram-v2
    [*] --> Bare: "Initial state"
    
    Bare --> Role: "use_role(name)"
    Bare --> Session: "use_session(name)"
    Bare --> RAG: "use_rag(name)"
    Bare --> Agent: "use_agent(name, ...)"
    
    Role --> Bare: "exit_role()"
    Role --> RoleSession: "use_session(name)<br/>(if role is temp)"
    
    Session --> SessionRole: "use_role(name)<br/>(only if session empty)"
    Session --> Bare: "exit_session()"
    
    SessionRole --> Session: "exit_role()<br/>(only if session empty)"
    SessionRole --> Bare: "exit_session()"
    
    RAG --> Bare: "exit_rag()"
    
    Agent --> AgentSession: "use_session(name)<br/>OR auto-start from prelude"
    Agent --> Bare: "exit_agent()"
    
    AgentSession --> Agent: "exit_session()<br/>OR exit_agent_session()"
    AgentSession --> Bare: "exit_agent()"
    
    note right of Role
        StateFlags: ROLE
    end note
    
    note right of Session
        StateFlags: SESSION | SESSION_EMPTY
    end note
    
    note right of SessionRole
        StateFlags: SESSION | ROLE
        or SESSION_EMPTY | ROLE
    end note
    
    note right of RAG
        StateFlags: RAG
    end note
    
    note right of Agent
        StateFlags: AGENT | RAG
        (Agent owns RAG)
    end note
    
    note right of AgentSession
        StateFlags: AGENT | SESSION | RAG
    end note
```

**Sources:** [src/config/mod.rs:874-915](), [src/config/mod.rs:1073-1155](), [src/config/mod.rs:1340-1443](), [src/config/mod.rs:1488-1575]()

### Activation Methods

| Method | Component | Preconditions | Side Effects |
|--------|-----------|---------------|--------------|
| `use_role()` | Role | No agent active | Sets `config.role` or `session.role` |
| `use_session()` | Session | No session active | Creates/loads session, may prompt for last message continuation |
| `use_rag()` | RAG | No agent active | Creates/loads RAG, sets `config.rag` |
| `use_agent()` | Agent | No agent active, `function_calling` enabled | Sets `config.agent` and `config.rag`, may auto-start session |

**Sources:** [src/config/mod.rs:874-890](), [src/config/mod.rs:1073-1127](), [src/config/mod.rs:1340-1372](), [src/config/mod.rs:1488-1516]()

### Deactivation Methods

| Method | Component | Behavior | Cleanup |
|--------|-----------|----------|---------|
| `exit_role()` | Role | Clears role from session or config | Calls `session.guard_empty()` if in session |
| `exit_session()` | Session | Saves if needed, removes session | Calls `discontinuous_last_message()` |
| `exit_rag()` | RAG | Clears RAG reference | Simply sets `config.rag = None` |
| `exit_agent()` | Agent | Exits session first, then agent | Clears both agent and RAG, discontinues last message |
| `exit_agent_session()` | Agent Session | Exits session only, keeps agent | Agent remains with shared variables |

**Sources:** [src/config/mod.rs:907-915](), [src/config/mod.rs:1148-1155](), [src/config/mod.rs:1440-1443](), [src/config/mod.rs:1557-1575]()

### Special Case: Agent Context Switching

Agents have special context-switching behavior because they:

1. **Own their RAG**: When an agent activates, `config.rag` is set to `agent.rag()` ([src/config/mod.rs:1508]())
2. **May auto-start sessions**: The `agent_prelude` configuration can automatically start a session ([src/config/mod.rs:1501-1506]())
3. **Have shared vs. session variables**: Variables are initialized differently depending on whether in a session ([src/config/mod.rs:2130-2189]())

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Agent
    participant Session as "Optional Session"
    
    User->>Config: use_agent(name, session_name, ...)
    Config->>Config: Check agent.is_some() (bail if true)
    Config->>Agent: Agent::init(config, name, ...)
    Agent-->>Config: agent instance
    
    Config->>Agent: agent.rag()
    Agent-->>Config: Option<Arc<Rag>>
    Config->>Config: config.rag = agent.rag()
    
    Config->>Config: config.agent = Some(agent)
    
    alt session_name provided or agent_prelude set
        Config->>Config: use_session(session_name)
        Config->>Session: Create/load session
        Session-->>Config: session instance
        Config->>Config: init_agent_session_variables(new_session)
    else No session
        Config->>Config: init_agent_shared_variables()
    end
```

**Sources:** [src/config/mod.rs:1488-1516](), [src/config/mod.rs:2130-2189]()

---

## State Validation with AssertState

The `AssertState` enum ([src/config/mod.rs:2594-2622]()) provides a declarative way to validate that a command can execute in the current state. This is used extensively in the REPL command definitions to prevent invalid operations.

### AssertState Enum Variants

```mermaid
classDiagram
    class AssertState {
        <<enum>>
        True(StateFlags)
        False(StateFlags)
        TrueFalse(StateFlags, StateFlags)
        Equal(StateFlags)
        +assert(flags: StateFlags) bool
    }
    
    class StateFlags {
        <<bitflags>>
        ROLE
        SESSION_EMPTY
        SESSION
        RAG
        AGENT
    }
    
    AssertState --> StateFlags : "validates against"
    
    note for AssertState "True: At least one flag must be set\nFalse: All flags must be unset\nTrueFalse: True flags set AND False flags unset\nEqual: Flags must match exactly"
```

**Sources:** [src/config/mod.rs:2594-2622](), [src/config/mod.rs:2583-2592]()

### Validation Logic

The `AssertState::assert()` method ([src/config/mod.rs:2611-2621]()) implements the validation logic:

| Variant | Validation Rule | Example Use Case |
|---------|-----------------|------------------|
| `True(flags)` | At least one of `flags` must be set in current state | `.info role` requires `ROLE` flag |
| `False(flags)` | None of `flags` can be set in current state | `.role` requires no `AGENT` flag |
| `TrueFalse(true_flags, false_flags)` | All `true_flags` must be set AND all `false_flags` must be unset | Complex multi-condition checks |
| `Equal(flags)` | Current state must exactly match `flags` | `.role` in bare mode requires empty flags |

**Common validation patterns:**

```rust
// Must have a role (in any form)
AssertState::True(StateFlags::ROLE)

// Cannot have an agent active
AssertState::False(StateFlags::AGENT)

// Must be in bare state (no components)
AssertState::Equal(StateFlags::empty())

// Must have session but no agent
AssertState::TrueFalse(StateFlags::SESSION, StateFlags::AGENT)
```

**Sources:** [src/config/mod.rs:2594-2622]()

### Usage in REPL Commands

REPL commands (defined in [src/repl/mod.rs]()) use `AssertState` to validate preconditions. Example command definitions might look like:

```mermaid
flowchart TD
    Command["REPL Command Received"] --> GetState["config.read().state()"]
    GetState --> CurrentFlags["current_flags: StateFlags"]
    
    CurrentFlags --> CheckAssert["command.assert_state.assert(current_flags)"]
    
    CheckAssert -->|"false"| ErrorMsg["Return error:<br/>'Command cannot be used in current state'"]
    CheckAssert -->|"true"| Execute["Execute command handler"]
    
    Execute --> Success["Command succeeds"]
    
    style ErrorMsg fill:#ffe1e1
    style Success fill:#e1ffe1
```

**Examples of validation usage:**
- `.role` command: `AssertState::False(StateFlags::AGENT)` - cannot use when agent active
- `.info role` command: `AssertState::True(StateFlags::ROLE)` - requires a role to be active
- `.session` command: `AssertState::False(StateFlags::SESSION)` - cannot start session if already in one

**Sources:** [src/config/mod.rs:2594-2622](), [src/repl/mod.rs]()

---

## Configuration Precedence and Delegation

Configuration values flow through the hierarchy with specific precedence rules. Methods like `set_temperature()` delegate to the active component, while read methods like `current_model()` read from the most specific active component.

### Configuration Write Delegation

```mermaid
flowchart TD
    Start["Config::set_temperature(value)"] --> GetRoleLike["role_like_mut()"]
    
    GetRoleLike --> CheckResult{"Result?"}
    
    CheckResult -->|"Some(role_like)"| Delegate["role_like.set_temperature(value)"]
    CheckResult -->|"None"| SetGlobal["self.temperature = value"]
    
    Delegate --> DelegateDetails["Delegates to:<br/>- Session (if active)<br/>- Agent (if active)<br/>- Role (if active)"]
    
    DelegateDetails --> UpdatesModel["Component updates its<br/>internal temperature"]
    SetGlobal --> UpdatesGlobal["Global config temperature<br/>updated directly"]
    
    style Delegate fill:#e1f5ff
    style SetGlobal fill:#fff4e1
```

**Delegation methods** (examples from [src/config/mod.rs:766-855]()):
- `set_temperature(value)` - delegates to `role_like.set_temperature(value)`
- `set_top_p(value)` - delegates to `role_like.set_top_p(value)`
- `set_use_tools(value)` - delegates to `role_like.set_use_tools(value)`
- `set_max_output_tokens(value)` - delegates to `role_like` and updates model

**Sources:** [src/config/mod.rs:766-855](), [src/config/mod.rs:514-524]()

### Configuration Read Hierarchy

```mermaid
graph TD
    subgraph "Read Operations"
        CurrentModel["current_model()"]
        ExtractRole["extract_role()"]
    end
    
    subgraph "Priority Chain (Session > Agent > Role > Config)"
        L1["1. Check session.as_ref()"]
        L2["2. Check agent.as_ref()"]
        L3["3. Check role.as_ref()"]
        L4["4. Use global config"]
    end
    
    CurrentModel --> L1
    ExtractRole --> L1
    
    L1 -->|"Some(session)"| SessionVal["return session.model()<br/>return session.to_role()"]
    L1 -->|"None"| L2
    
    L2 -->|"Some(agent)"| AgentVal["return agent.model()<br/>return agent.to_role()"]
    L2 -->|"None"| L3
    
    L3 -->|"Some(role)"| RoleVal["return role.model()<br/>return role.clone()"]
    L3 -->|"None"| L4
    
    L4 --> ConfigVal["return &self.model<br/>construct default role"]
    
    style SessionVal fill:#e1f5ff
    style AgentVal fill:#ffe1f5
    style RoleVal fill:#e1ffe1
    style ConfigVal fill:#fff4e1
```

**Key read methods:**
- `current_model()` ([src/config/mod.rs:502-512]()): Returns model from most specific active component
- `extract_role()` ([src/config/mod.rs:526-543]()): Converts current state to a Role object for message building
- `role_info()` ([src/config/mod.rs:892-905]()): Returns info about active role (from session or direct)

**Sources:** [src/config/mod.rs:502-543](), [src/config/mod.rs:892-905]()

### Complete Configuration Flow Example

Here's how a temperature setting flows through the system:

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant RoleLike as "Active RoleLike"
    participant Session
    participant Role
    
    Note over User,Role: User is in a session with a role
    
    User->>Config: .set temperature 0.7
    Config->>Config: set_temperature(0.7)
    Config->>Config: role_like_mut()
    
    Config->>Session: as_mut() → Some(session)
    Session-->>Config: &mut dyn RoleLike
    
    Config->>Session: set_temperature(0.7)
    
    alt Session has its own role
        Session->>Role: role.set_temperature(0.7)
        Role->>Role: self.temperature = 0.7
        Role-->>Session: Success
    else Session has no role
        Session->>Session: self.temperature = 0.7
        Session-->>Config: Success
    end
    
    Note over User,Role: Later: Read current temperature
    
    User->>Config: current_model()
    Config->>Session: session.model()
    
    alt Session has role with model
        Session->>Role: role.model()
        Role-->>Session: &Model (with temp=0.7)
        Session-->>Config: &Model
    else Session has direct model
        Session-->>Config: &self.model (with temp=0.7)
    end
    
    Config-->>User: Model with temperature=0.7
```

**Sources:** [src/config/mod.rs:766-771](), [src/config/mod.rs:502-512](), [src/config/mod.rs:514-524]()

---

## Summary of Key Components

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `StateFlags` | [src/config/mod.rs:2583-2592]() | Bitflags tracking active components (Role, Session, RAG, Agent) |
| `Config::state()` | [src/config/mod.rs:433-454]() | Computes current StateFlags based on component presence |
| `AssertState` | [src/config/mod.rs:2594-2622]() | Validates state preconditions for commands |
| `RoleLike` trait | [src/config/role.rs]() | Polymorphic interface for Role/Session/Agent |
| `Config::role_like_mut()` | [src/config/mod.rs:514-524]() | Returns active component as `&mut dyn RoleLike` |
| `Config::current_model()` | [src/config/mod.rs:502-512]() | Reads model from hierarchy (Session > Agent > Role > Config) |
| `use_role()`/`use_session()` etc. | Various | Context activation methods with mutual exclusivity enforcement |
| `exit_role()`/`exit_session()` etc. | Various | Context deactivation methods with cleanup |

The state management system ensures that:
1. **Mutual exclusivity** is enforced at runtime (cannot have conflicting contexts)
2. **Configuration cascades** properly through the hierarchy (more specific overrides general)
3. **State transitions** are validated before execution (AssertState checks)
4. **Polymorphic access** is available via RoleLike trait (uniform interface)

**Sources:** [src/config/mod.rs:433-454](), [src/config/mod.rs:514-524](), [src/config/mod.rs:2583-2622](), [src/config/role.rs]()

---

# Page: Role System

# Role System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config/mod.rs](src/config/mod.rs)

</details>



The Role System provides a mechanism to customize LLM behavior through predefined prompts and model configurations. Roles act as reusable templates that modify how the AI responds, enabling specialized interactions without manual prompt engineering for each conversation.

For information about AI Agents (which extend roles with tools and RAG), see [AI Agents](#8). For session-based conversations, see [Session Management](#3.4).

## Purpose and Scope

This document covers:
- The `Role` struct and `RoleLike` trait architecture
- Built-in roles for common tasks (shell execution, code generation)
- Custom role creation, editing, and persistence
- Role lifecycle management (activation, retrieval, deactivation)
- Integration with sessions and agents through the `RoleLike` abstraction

## Role Architecture

### Core Types and Trait

```mermaid
graph TB
    RoleLike["RoleLike Trait<br/>(role.rs)"]
    Role["Role Struct"]
    Session["Session Struct"]
    Agent["Agent Struct"]
    
    Config["Config"]
    role_opt["role: Option&lt;Role&gt;"]
    session_opt["session: Option&lt;Session&gt;"]
    agent_opt["agent: Option&lt;Agent&gt;"]
    
    RoleLike --> Role
    RoleLike --> Session
    RoleLike --> Agent
    
    Config --> role_opt
    Config --> session_opt
    Config --> agent_opt
    
    role_opt -.implements.-> RoleLike
    session_opt -.implements.-> RoleLike
    agent_opt -.implements.-> RoleLike
    
    Model["Model"]
    Temperature["temperature: Option&lt;f64&gt;"]
    TopP["top_p: Option&lt;f64&gt;"]
    UseTools["use_tools: Option&lt;String&gt;"]
    
    Role --> Model
    Role --> Temperature
    Role --> TopP
    Role --> UseTools
```

**Sources:** [src/config/mod.rs:8-10](), [src/config/mod.rs:168-174](), [src/config/mod.rs:514-524]()

The `RoleLike` trait provides a unified interface for anything that can act as a role context. This abstraction allows `Config` to treat roles, sessions, and agents uniformly when applying model settings or extracting role information.

| Component | Description | RoleLike Implementation |
|-----------|-------------|------------------------|
| `Role` | Pure role with prompt and settings | Direct implementation |
| `Session` | Conversation context with optional role | Delegates to embedded role |
| `Agent` | AI agent with instructions, tools, RAG | Converts to role representation |

### Role Properties

A role encapsulates:

- **Prompt/Instructions**: The system message that guides LLM behavior
- **Model Configuration**: Optional model ID, temperature, top_p
- **Tool Settings**: Optional `use_tools` specification for function calling
- **Metadata**: Name and derived status

**Sources:** [src/config/mod.rs:534-542]()

## Built-in Roles

The system provides four specialized built-in roles for common tasks:

| Role Constant | Purpose | Usage Context |
|---------------|---------|---------------|
| `SHELL_ROLE` | Generate shell commands from natural language | Shell assistant mode |
| `EXPLAIN_SHELL_ROLE` | Explain shell command functionality | Command explanation |
| `CODE_ROLE` | Generate and extract code blocks | Code generation tasks |
| `CREATE_TITLE_ROLE` | Generate concise session titles | Session auto-naming |

**Sources:** [src/config/mod.rs:8-10](), [src/config/mod.rs:1331]()

Built-in roles are accessed through `Role::builtin(name)` and are prioritized during role retrieval. If a custom role exists with the same name as a built-in role, the custom role takes precedence.

**Sources:** [src/config/mod.rs:917-925]()

## Role Storage and File Structure

```mermaid
graph LR
    ConfigDir["Config Directory<br/>~/.config/aichat/"]
    RolesDir["roles/<br/>(ROLES_DIR_NAME)"]
    RoleFiles["*.md files"]
    
    EnvVar["AICHAT_ROLES_DIR<br/>environment variable"]
    
    ConfigDir --> RolesDir
    RolesDir --> RoleFiles
    EnvVar -.overrides.-> RolesDir
    
    Example1["shell.md"]
    Example2["translator.md"]
    Example3["code-reviewer.md"]
    
    RoleFiles --> Example1
    RoleFiles --> Example2
    RoleFiles --> Example3
```

**Sources:** [src/config/mod.rs:53](), [src/config/mod.rs:311-320]()

Roles are stored as Markdown files in the `roles/` directory. Each file contains:
- Role name (derived from filename without `.md` extension)
- Content (the prompt/instructions as Markdown text)
- Optional YAML frontmatter for model configuration

The roles directory location can be customized via the `AICHAT_ROLES_DIR` environment variable.

**File path resolution:**
- Default: `Config::config_dir().join("roles")`
- Custom: Value of `AICHAT_ROLES_DIR` environment variable
- Individual file: `Config::role_file(name)` returns `roles/{name}.md`

**Sources:** [src/config/mod.rs:311-320]()

## Role Lifecycle

### Role Activation Flow

```mermaid
stateDiagram-v2
    [*] --> Idle
    
    Idle --> Retrieving: use_role(name)
    Retrieving --> CheckBuiltin: "Role::list_builtin_roles()"
    CheckBuiltin --> CheckCustom: Not found
    CheckBuiltin --> ModelSetup: Found
    CheckCustom --> ModelSetup: Found in roles/
    CheckCustom --> Error: Not found
    
    ModelSetup --> ApplyConfig: "retrieve_role()"
    ApplyConfig --> ContextCheck: "use_role_obj()"
    
    ContextCheck --> SetSession: Has session
    ContextCheck --> SetRole: No session
    ContextCheck --> AgentError: Has agent
    
    SetSession --> Active: "session.set_role()"
    SetRole --> Active: "self.role = Some(role)"
    AgentError --> Error
    
    Active --> Idle: exit_role()
```

**Sources:** [src/config/mod.rs:874-915]()

### Key Methods

| Method | Signature | Purpose |
|--------|-----------|---------|
| `use_role` | `fn(&mut self, name: &str) -> Result<()>` | Activate role by name |
| `use_role_obj` | `fn(&mut self, role: Role) -> Result<()>` | Activate role object directly |
| `use_prompt` | `fn(&mut self, prompt: &str) -> Result<()>` | Create temporary role from prompt |
| `retrieve_role` | `fn(&self, name: &str) -> Result<Role>` | Load role and apply current model settings |
| `exit_role` | `fn(&mut self) -> Result<()>` | Deactivate current role |
| `role_info` | `fn(&self) -> Result<String>` | Export role information |

**Sources:** [src/config/mod.rs:868-915]()

### Role Retrieval Logic

```mermaid
flowchart TD
    Start["retrieve_role(name)"]
    CheckCustom{"Custom role<br/>exists?"}
    ListNames["Self::list_roles(false)"]
    LoadCustom["Read file from<br/>Self::role_file(name)"]
    LoadBuiltin["Role::builtin(name)"]
    
    GetModel["Get current_model()"]
    CheckModelId{"role.model_id()<br/>exists?"}
    ModelMatches{"Matches current<br/>model?"}
    RetrieveModel["Model::retrieve_model()"]
    UseCurrentModel["Use current model"]
    ApplyDefaults["Apply temperature/top_p<br/>from config if null"]
    
    Start --> ListNames
    ListNames --> CheckCustom
    CheckCustom -->|Yes| LoadCustom
    CheckCustom -->|No| LoadBuiltin
    
    LoadCustom --> GetModel
    LoadBuiltin --> GetModel
    
    GetModel --> CheckModelId
    CheckModelId -->|Yes| ModelMatches
    CheckModelId -->|No| UseCurrentModel
    
    ModelMatches -->|No| RetrieveModel
    ModelMatches -->|Yes| UseCurrentModel
    
    RetrieveModel --> Return["Return Role"]
    UseCurrentModel --> ApplyDefaults
    ApplyDefaults --> Return
```

**Sources:** [src/config/mod.rs:917-947]()

The retrieval process ensures roles inherit sensible defaults from the current configuration while respecting role-specific model overrides.

## Role Management Operations

### Creating and Editing Roles

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Editor
    participant FileSystem
    
    User->>Config: new_role(name)
    Config->>User: Confirm "Create new role?"
    User->>Config: Yes
    Config->>Config: upsert_role(name)
    Config->>Config: editor()
    Config->>FileSystem: Ensure parent exists
    Config->>Editor: edit_file(&editor, &role_path)
    Editor->>FileSystem: Write role content
    FileSystem->>Config: Role saved
    Config->>User: Display save confirmation
```

**Sources:** [src/config/mod.rs:949-993]()

**Role editing flow:**
1. `edit_role()` retrieves the active role name (from session or standalone role)
2. Guards against editing in non-empty sessions (would lose conversation state)
3. Delegates to `upsert_role(name)` which opens the role file in the configured editor
4. After editing, the role is reloaded via `use_role(name)`

**Sources:** [src/config/mod.rs:964-982]()

### Saving Roles

The `save_role()` method persists the current active role:

```mermaid
flowchart TD
    Start["save_role(name)"]
    CheckRole{"Has active<br/>role?"}
    CheckArgs{"Role has<br/>arguments?"}
    CheckTemp{"name == '%%'<br/>(TEMP_ROLE_NAME)?"}
    PromptName["Prompt for<br/>role name"]
    GetPath["Config::role_file(name)"]
    SaveFile["role.save()"]
    
    Start --> CheckRole
    CheckRole -->|No| Error1["Error: No role"]
    CheckRole -->|Yes| CheckArgs
    CheckArgs -->|Yes| Error2["Error: Cannot save<br/>role with arguments"]
    CheckArgs -->|No| CheckTemp
    CheckTemp -->|Yes| PromptName
    CheckTemp -->|No| GetPath
    PromptName --> GetPath
    GetPath --> SaveFile
```

**Sources:** [src/config/mod.rs:995-1028]()

Roles with arguments (those whose names contain `#`) cannot be saved, as they represent parameterized temporary roles.

## Role Integration with Other Components

### RoleLike Trait Pattern

The `RoleLike` trait enables polymorphic role behavior across different configuration states:

```mermaid
graph TB
    role_like_mut["Config::role_like_mut()"]
    HasSession{"session<br/>exists?"}
    HasAgent{"agent<br/>exists?"}
    HasRole{"role<br/>exists?"}
    
    role_like_mut --> HasSession
    HasSession -->|Yes| ReturnSession["Some(&mut session)"]
    HasSession -->|No| HasAgent
    HasAgent -->|Yes| ReturnAgent["Some(&mut agent)"]
    HasAgent -->|No| HasRole
    HasRole -->|Yes| ReturnRole["Some(&mut role)"]
    HasRole -->|No| ReturnNone["None"]
    
    SetTemp["set_temperature()"]
    SetTopP["set_top_p()"]
    SetTools["set_use_tools()"]
    SetModel["set_model()"]
    
    ReturnSession -.delegates to.-> SetTemp
    ReturnAgent -.delegates to.-> SetTemp
    ReturnRole -.delegates to.-> SetTemp
```

**Sources:** [src/config/mod.rs:514-524](), [src/config/mod.rs:766-785]()

This pattern is used throughout the codebase for setting model parameters. When a user runs `.set temperature 0.7`, the configuration checks the role-like hierarchy and applies the setting to the appropriate component.

### Role Extraction

```mermaid
flowchart TD
    extract["Config::extract_role()"]
    HasSession{"Has session?"}
    HasAgent{"Has agent?"}
    HasRole{"Has role?"}
    
    extract --> HasSession
    HasSession -->|Yes| ToRoleS["session.to_role()"]
    HasSession -->|No| HasAgent
    HasAgent -->|Yes| ToRoleA["agent.to_role()"]
    HasAgent -->|No| HasRole
    HasRole -->|Yes| CloneRole["role.clone()"]
    HasRole -->|No| CreateDefault["Create default Role<br/>with current model,<br/>temperature, top_p,<br/>use_tools"]
    
    ToRoleS --> Return["Return Role"]
    ToRoleA --> Return
    CloneRole --> Return
    CreateDefault --> Return
```

**Sources:** [src/config/mod.rs:526-543]()

The `extract_role()` method provides a consistent way to obtain a `Role` representation of the current configuration state, regardless of whether it's a pure role, session-based role, or agent-based role. This is used for displaying configuration info and preparing API requests.

### Current Model Resolution

The system determines which model to use based on the active component hierarchy:

| Priority | Component | Method |
|----------|-----------|--------|
| 1 | Session | `session.model()` |
| 2 | Agent | `agent.model()` |
| 3 | Role | `role.model()` |
| 4 | Config | `config.model` |

**Sources:** [src/config/mod.rs:502-512]()

This ensures that more specific contexts (sessions) override general settings (global config).

## Role Enumeration and Discovery

### Listing Roles

```mermaid
graph LR
    list_roles["Config::list_roles(with_builtin)"]
    ScanDir["read_dir(roles_dir)"]
    ExtractNames["Extract names from<br/>*.md files"]
    BuiltinCheck{"with_builtin<br/>== true?"}
    AddBuiltin["Role::list_builtin_role_names()"]
    Sort["Sort alphabetically"]
    
    list_roles --> ScanDir
    ScanDir --> ExtractNames
    ExtractNames --> BuiltinCheck
    BuiltinCheck -->|Yes| AddBuiltin
    BuiltinCheck -->|No| Sort
    AddBuiltin --> Sort
    Sort --> Return["Vec&lt;String&gt;"]
```

**Sources:** [src/config/mod.rs:1047-1066]()

The `list_roles(with_builtin)` method scans the roles directory for `.md` files and optionally includes built-in role names. This is used for:
- Tab completion in REPL mode
- Role selection prompts
- Displaying available roles to users

### All Roles with Details

The `all_roles()` method returns fully constructed `Role` objects for all available roles (custom and built-in):

**Sources:** [src/config/mod.rs:1030-1045]()

Process:
1. Start with all built-in roles in a HashMap
2. Scan roles directory for custom role files
3. Override built-in roles if custom versions exist
4. Sort by name and return as vector

This is used when the system needs complete role information, not just names.

## Role Context Switching

### Mutual Exclusivity with Agents

```mermaid
flowchart TD
    use_role_obj["use_role_obj(role)"]
    CheckAgent{"agent<br/>exists?"}
    CheckSession{"session<br/>exists?"}
    GuardEmpty["session.guard_empty()"]
    SetSessionRole["session.set_role(role)"]
    SetConfigRole["config.role = Some(role)"]
    
    use_role_obj --> CheckAgent
    CheckAgent -->|Yes| Error["Error: Cannot use role<br/>while in agent"]
    CheckAgent -->|No| CheckSession
    CheckSession -->|Yes| GuardEmpty
    CheckSession -->|No| SetConfigRole
    GuardEmpty -->|Empty| SetSessionRole
    GuardEmpty -->|Not empty| Error2["Error: Session not empty"]
```

**Sources:** [src/config/mod.rs:879-889]()

Roles cannot be activated while an agent is active because agents have their own instruction system that would conflict with role prompts. This prevents configuration ambiguity.

### Temporary Roles

The system supports temporary roles created from inline prompts:

```rust
// Creates a role with TEMP_ROLE_NAME ("%%")
config.use_prompt("You are a helpful translator")?;
```

**Sources:** [src/config/mod.rs:868-872](), [src/config/mod.rs:44]()

Temporary roles inherit the current model and are used for quick, one-off prompt modifications without creating a persisted role file.

## REPL Integration

### Tab Completion

The role system integrates with REPL tab completion:

**Sources:** [src/config/mod.rs:1747-1748]()

When the user types `.role <TAB>`, the system provides completions from `list_roles(true)`, including both custom and built-in roles.

### Role Commands Summary

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.role <name>` | Activate role by name | No agent active |
| `.role` | Show current role info | Role active |
| `.exit role` | Deactivate role | Role or session role active |
| `.save role [name]` | Save current role to file | Role active, no arguments |
| `.edit role` | Edit role in external editor | Role active, session empty |

**Sources:** Referenced throughout role-related methods

## Summary

The Role System provides a flexible abstraction for customizing LLM behavior through:

1. **Role Types**: Built-in roles for common tasks and custom roles stored as Markdown files
2. **RoleLike Trait**: Unified interface for roles, sessions, and agents
3. **Lifecycle Management**: Retrieval, activation, editing, and persistence operations
4. **Integration**: Seamless interaction with sessions and model configuration
5. **Storage**: File-based persistence with environment variable customization

The system prioritizes user flexibility while maintaining clear boundaries between different configuration modes (pure roles, sessions, agents).

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config/mod.rs](src/config/mod.rs)

</details>



**Purpose and Scope**: This page documents the Session Management system in aichat, which maintains conversation context across multiple interactions with the LLM. Sessions store message history, enable context-aware conversations, and provide features like auto-compression and auto-naming. For information about the Role system, see [Role System](#3.3). For information about AI Agents, see [AI Agents](#8).

## Overview

Sessions in aichat provide conversation memory, allowing the LLM to maintain context across multiple messages. Each session stores a history of user inputs and AI responses, manages token usage, and can be persisted to disk for later resumption.

**Key Features**:
- **Context Continuity**: Message history preserved across interactions
- **Persistent Storage**: Sessions saved as YAML files in the sessions directory
- **Auto-Compression**: Automatic summarization when token limits are approached
- **Auto-Naming**: LLM-generated session names based on conversation content
- **Temporary Sessions**: Support for ephemeral conversations via `temp` session
- **Role Integration**: Sessions can incorporate role context
- **Agent Support**: Sessions work with AI agents and maintain agent state

Sources: [src/config/mod.rs:11](), [src/config/mod.rs:170](), [src/config/mod.rs:1073-1127]()

## Session Data Model

```mermaid
graph TB
    Session["Session Struct<br/>(src/config/session.rs)"]
    
    SessionData["Session Data"]
    Name["name: String"]
    Path["path: Option&lt;PathBuf&gt;"]
    Model["model: Model"]
    Messages["messages: Vec&lt;Message&gt;"]
    DirtyFlag["dirty: bool"]
    
    CompressionState["Compression State"]
    Compressing["compressing: bool"]
    CompressThreshold["compress_threshold: Option&lt;usize&gt;"]
    
    NamingState["Auto-Naming State"]
    Autonaming["autonaming: bool"]
    Autoname["autoname: Option&lt;String&gt;"]
    
    SaveSettings["Save Settings"]
    SaveSession["save_session: Option&lt;bool&gt;"]
    SaveThisTime["save_session_this_time: bool"]
    
    RoleState["Role State"]
    RoleName["role_name: Option&lt;String&gt;"]
    RoleInstructions["role_instructions: Option&lt;String&gt;"]
    
    AgentState["Agent State"]
    AgentName["agent_name: Option&lt;String&gt;"]
    AgentInstructions["agent_instructions: String"]
    AgentVariables["agent_variables: AgentVariables"]
    
    Session --> SessionData
    SessionData --> Name
    SessionData --> Path
    SessionData --> Model
    SessionData --> Messages
    SessionData --> DirtyFlag
    
    Session --> CompressionState
    CompressionState --> Compressing
    CompressionState --> CompressThreshold
    
    Session --> NamingState
    NamingState --> Autonaming
    NamingState --> Autoname
    
    Session --> SaveSettings
    SaveSettings --> SaveSession
    SaveSettings --> SaveThisTime
    
    Session --> RoleState
    RoleState --> RoleName
    RoleState --> RoleInstructions
    
    Session --> AgentState
    AgentState --> AgentName
    AgentState --> AgentInstructions
    AgentState --> AgentVariables
```

**Session Fields**:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Session identifier (filename without extension) |
| `path` | `Option<PathBuf>` | File system path to session YAML file |
| `model` | `Model` | Model configuration for this session |
| `messages` | `Vec<Message>` | Conversation history |
| `dirty` | `bool` | Indicates unsaved changes |
| `compressing` | `bool` | Flag set during active compression |
| `compress_threshold` | `Option<usize>` | Token limit before compression triggers |
| `autonaming` | `bool` | Flag set during active auto-naming |
| `autoname` | `Option<String>` | LLM-generated session name |
| `save_session` | `Option<bool>` | Persistence preference |
| `save_session_this_time` | `bool` | One-time save override |
| `role_name` | `Option<String>` | Associated role identifier |
| `role_instructions` | `Option<String>` | Role prompt text |
| `agent_name` | `Option<String>` | Associated agent identifier |
| `agent_instructions` | `String` | Agent instructions |
| `agent_variables` | `AgentVariables` | Agent variable state |

Sources: [src/config/session.rs]() (inferred from usage in mod.rs)

## Session Lifecycle

```mermaid
stateDiagram-v2
    [*] --> NoSession: "Initial State"
    
    NoSession --> CreatingTemp: ".session or .session temp"
    NoSession --> CreatingNamed: ".session <name>"
    NoSession --> LoadingExisting: ".session <existing_name>"
    
    CreatingTemp --> TempSession: "Session::new(TEMP_SESSION_NAME)"
    CreatingNamed --> NewNamedSession: "Session::new(name)"
    LoadingExisting --> LoadedSession: "Session::load(name, path)"
    
    TempSession --> ActiveSession
    NewNamedSession --> ActiveSession
    LoadedSession --> ActiveSession
    
    ActiveSession --> AddingMessages: "User interaction"
    AddingMessages --> CheckCompression: "session.add_message()"
    CheckCompression --> Compressing: "need_compress() == true"
    CheckCompression --> CheckNaming: "need_compress() == false"
    Compressing --> ActiveSession: "compress_session()"
    CheckNaming --> Autonaming: "need_autoname() == true"
    CheckNaming --> ActiveSession: "need_autoname() == false"
    Autonaming --> ActiveSession: "autoname_session()"
    
    ActiveSession --> Saving: ".save [name]"
    ActiveSession --> Exiting: ".exit session"
    ActiveSession --> Emptying: ".clear"
    
    Saving --> ActiveSession: "save() to disk"
    Emptying --> ActiveSession: "clear_messages()"
    Exiting --> PersistDecision: "exit()"
    
    PersistDecision --> SaveOnExit: "save_session == true"
    PersistDecision --> DeleteTemp: "name == TEMP_SESSION_NAME"
    PersistDecision --> NoSave: "save_session == false"
    
    SaveOnExit --> NoSession: "save() to disk"
    DeleteTemp --> NoSession: "remove temp file"
    NoSave --> NoSession
    
    NoSession --> [*]
```

**Lifecycle Methods**:

| Method | Location | Purpose |
|--------|----------|---------|
| `use_session()` | [src/config/mod.rs:1073-1127]() | Create or load a session |
| `Session::new()` | [src/config/session.rs]() | Create new empty session |
| `Session::load()` | [src/config/session.rs]() | Load existing session from YAML |
| `add_message()` | [src/config/session.rs]() | Append message to history |
| `save()` | [src/config/session.rs]() | Persist session to disk |
| `exit()` | [src/config/session.rs]() | Exit session with optional save |
| `clear_messages()` | [src/config/session.rs]() | Empty message history |

Sources: [src/config/mod.rs:1073-1127](), [src/config/mod.rs:1148-1155](), [src/config/mod.rs:1157-1173](), [src/config/mod.rs:1194-1205]()

## Session Creation and Loading

### Creating a New Session

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Session
    participant FileSystem
    
    User->>Config: ".session <name>"
    Config->>Config: use_session(name)
    
    alt Name is None or "temp"
        Config->>FileSystem: Check temp session exists
        alt Temp exists
            Config->>FileSystem: remove_file(temp_session)
        end
        Config->>Session: Session::new(TEMP_SESSION_NAME)
    else Named session
        Config->>FileSystem: Check session_file(name) exists
        alt File does not exist
            Config->>Session: Session::new(name)
        else File exists
            Config->>FileSystem: Read YAML
            Config->>Session: Session::load(name, path)
        end
    end
    
    Session-->>Config: session instance
    
    alt Empty new session
        Config->>Config: Check last_message
        alt Include last Q&A
            Config->>User: Prompt to include last message
            User-->>Config: Confirmation
            alt Confirmed
                Config->>Session: add_message(last_input, last_output)
            end
        end
    end
    
    Config->>Config: init_agent_session_variables()
    Config-->>User: Session activated
```

**Key Logic**:

1. **Temporary Session** (`TEMP_SESSION_NAME = "temp"`): Ephemeral session that is automatically cleaned up
2. **Named Session**: Persistent session with a user-defined name
3. **Last Message Integration**: New sessions can optionally incorporate the most recent conversation
4. **Agent Variable Initialization**: If using an agent, session variables are initialized from agent state

Sources: [src/config/mod.rs:1073-1127](), [src/config/mod.rs:46](), [src/config/mod.rs:2152-2189]()

## Session Storage and Persistence

### Directory Structure

Sessions are stored in the sessions directory, with different paths for regular sessions vs agent sessions:

| Context | Directory Method | Path |
|---------|-----------------|------|
| Regular | `sessions_dir()` | `$CONFIG_DIR/sessions/` or `$AICHAT_SESSIONS_DIR` |
| Agent | `sessions_dir()` | `$CONFIG_DIR/agents/<agent_name>/sessions/` |
| Autonamed | Special subdirectory | `sessions/_/` |

**Session File Path Construction**:

```
Regular session:    sessions/<name>.yaml
Nested session:     sessions/<dir>/<name>.yaml
Autonamed session:  sessions/_/<name>.yaml
Agent session:      agents/<agent>/sessions/<name>.yaml
```

Sources: [src/config/mod.rs:350-358](), [src/config/mod.rs:382-387](), [src/config/mod.rs:1216-1222]()

### Session File Format

Sessions are persisted as YAML files with the following structure:

```yaml
# Example session structure (inferred)
model: "openai:gpt-4"
save_session: true
compress_threshold: 4000
role_name: "assistant"
role_instructions: "You are a helpful assistant"
messages:
  - role: "user"
    content: "Hello"
  - role: "assistant"
    content: "Hi there!"
# ... additional fields for agent state if applicable
```

**Save Operations**:

| Method | Location | Trigger |
|--------|----------|---------|
| `save_session()` | [src/config/mod.rs:1157-1173]() | Explicit `.save` command |
| `exit()` | Session struct | On session exit (conditional) |
| `set_save_session_this_time()` | [src/config/mod.rs:1207-1214]() | Force save for current interaction |

Sources: [src/config/mod.rs:1157-1173](), [src/config/mod.rs:1207-1214]()

## Auto-Compression

Auto-compression prevents sessions from exceeding model token limits by summarizing older messages when a threshold is reached.

```mermaid
sequenceDiagram
    participant Ask as "ask() function"
    participant Config
    participant Session
    participant LLM as "LLM API"
    
    Ask->>Config: after chat completion
    Config->>Config: maybe_compress_session()
    Config->>Session: need_compress(threshold)
    Session->>Session: Calculate tokens_usage()
    
    alt Tokens > compress_threshold
        Session-->>Config: true
        Config->>Session: set_compressing(true)
        Config->>User: Print compression notice
        Config->>Config: tokio::spawn(compress_session)
        
        par Async Compression
            Config->>Session: Get messages
            Config->>Config: Build summarize prompt
            Config->>LLM: Send summarization request
            LLM-->>Config: Summary text
            Config->>Session: compress(summary)
            Session->>Session: Replace messages with summary
            Config->>Session: set_compressing(false)
        end
    else Tokens <= compress_threshold
        Session-->>Config: false
        Config-->>Ask: No compression needed
    end
```

**Compression Configuration**:

| Setting | Config Field | Default | Description |
|---------|-------------|---------|-------------|
| Threshold | `compress_threshold` | `4000` | Token count that triggers compression |
| Summarize Prompt | `summarize_prompt` | `"Summarize the discussion..."` | Prompt for LLM summarization |
| Summary Prefix | `summary_prompt` | `"This is a summary..."` | Prefix for summary message |

**Compression Process**:

1. **Trigger Check**: After each message, `need_compress()` compares token count to `compress_threshold`
2. **Async Execution**: Compression runs in background via `tokio::spawn` to avoid blocking
3. **Summarization**: Uses configured model to generate concise summary of conversation
4. **Message Replacement**: Replaces message history with single summary message
5. **State Update**: Clears `compressing` flag when complete

**Key Implementation Details**:

- Compression is non-blocking - user can continue chatting while it runs
- Visual indicator shown: `📢 Compressing the session.`
- Summary is prepended with `summary_prompt` for LLM context
- Token calculation includes all messages in conversation

Sources: [src/config/mod.rs:1224-1256](), [src/config/mod.rs:1258-1285](), [src/config/mod.rs:71-73](), [src/config/mod.rs:125-127]()

## Auto-Naming

Auto-naming generates descriptive session names automatically using an LLM, making it easier to identify sessions later.

```mermaid
sequenceDiagram
    participant Ask as "ask() function"
    participant Config
    participant Session
    participant LLM as "LLM API"
    
    Ask->>Config: after chat completion
    Config->>Config: maybe_autoname_session()
    Config->>Session: need_autoname()
    
    alt Needs auto-naming
        Session-->>Config: true (first message, no autoname)
        Config->>Session: set_autonaming(true)
        Config->>User: Print autonaming notice
        Config->>Config: tokio::spawn(autoname_session)
        
        par Async Auto-Naming
            Config->>Session: chat_history_for_autonaming()
            Session-->>Config: Recent messages
            Config->>Config: retrieve_role(CREATE_TITLE_ROLE)
            Config->>Input: from_str(chat_history, role)
            Config->>LLM: Generate title
            LLM-->>Config: Generated title
            Config->>Session: set_autoname(title)
            Config->>Session: set_autonaming(false)
        end
    else No auto-naming needed
        Session-->>Config: false
        Config-->>Ask: Continue
    end
```

**Auto-Naming Logic**:

| Condition | Method | Check |
|-----------|--------|-------|
| Trigger | `need_autoname()` | First user message + no existing autoname |
| Content | `chat_history_for_autonaming()` | Extracts recent conversation |
| Role | `CREATE_TITLE_ROLE` | Built-in role for title generation |

**Auto-Naming Process**:

1. **Trigger**: First user message in session without existing autoname
2. **Background Execution**: Runs asynchronously via `tokio::spawn`
3. **Context Extraction**: Retrieves recent chat history
4. **LLM Generation**: Uses `CREATE_TITLE_ROLE` to generate descriptive title
5. **Storage**: Sets `autoname` field on session
6. **Directory**: Autonamed sessions stored in `sessions/_/` subdirectory

**Display in UI**:

- Visual indicator: `📢 Autonaming the session.`
- Autoname shown in session info and prompts
- Used as default name when saving session

Sources: [src/config/mod.rs:1294-1319](), [src/config/mod.rs:1321-1338](), [src/config/mod.rs:9]()

## Session State Management

### State Tracking

Sessions are tracked through `StateFlags` to enable context-aware command validation:

```mermaid
graph LR
    ConfigState["Config.state()"]
    
    CheckSession{"session.is_some()"}
    CheckEmpty{"session.is_empty()"}
    CheckRole{"session.role_name()"}
    
    EmptyFlag["StateFlags::SESSION_EMPTY"]
    SessionFlag["StateFlags::SESSION"]
    RoleFlag["StateFlags::ROLE"]
    
    ConfigState --> CheckSession
    CheckSession -->|false| NoFlags["StateFlags::empty()"]
    CheckSession -->|true| CheckEmpty
    CheckEmpty -->|true| EmptyFlag
    CheckEmpty -->|false| SessionFlag
    SessionFlag --> CheckRole
    CheckRole -->|Some| RoleFlag
    
    style EmptyFlag fill:#f9f9f9
    style SessionFlag fill:#f9f9f9
    style RoleFlag fill:#f9f9f9
```

**State Flags**:

| Flag | Value | Meaning |
|------|-------|---------|
| `SESSION_EMPTY` | `1 << 1` | Session exists but has no messages |
| `SESSION` | `1 << 2` | Active session with message history |
| `ROLE` | `1 << 0` | Role active (standalone or in session) |

Sources: [src/config/mod.rs:433-454](), [src/config/mod.rs:2583-2592]()

### Message Management

**Core Operations**:

| Operation | Method | Description |
|-----------|--------|-------------|
| Add Message | `add_message()` | Append user input and AI response |
| Clear Messages | `clear_messages()` | Empty history without destroying session |
| Guard Empty | `guard_empty()` | Prevent operations on non-empty sessions |
| User Message Count | `user_messages_len()` | Count user messages for UI display |
| Has Messages | `has_user_messages()` | Check if any user messages exist |

**Message Storage**:

Messages are stored as a vector with roles (user/assistant/system) and content. The `dirty` flag tracks unsaved modifications.

Sources: [src/config/mod.rs:2076-2082](), [src/config/mod.rs:1194-1205]()

## Integration with Roles and Agents

### Sessions with Roles

Sessions can incorporate role context, which affects model behavior and instructions:

```mermaid
graph TB
    SessionRole["Session with Role"]
    
    RoleAssignment["Role Assignment"]
    RoleName["role_name: String"]
    RoleInstructions["role_instructions: String"]
    RoleModel["Role's model config"]
    
    RoleMethods["Role Methods"]
    SetRole["set_role()"]
    ClearRole["clear_role()"]
    GuardEmpty["guard_empty()"]
    
    RoleInterface["RoleLike Trait"]
    ToRole["to_role()"]
    
    SessionRole --> RoleAssignment
    RoleAssignment --> RoleName
    RoleAssignment --> RoleInstructions
    RoleAssignment --> RoleModel
    
    SessionRole --> RoleMethods
    RoleMethods --> SetRole
    RoleMethods --> ClearRole
    RoleMethods --> GuardEmpty
    
    SessionRole --> RoleInterface
    RoleInterface --> ToRole
```

**Role in Session Constraints**:

1. **Empty Session Required**: Cannot change role in non-empty session (enforced by `guard_empty()`)
2. **Role Extraction**: Session implements `RoleLike` trait, enabling role-like operations
3. **Model Inheritance**: Session uses role's model configuration

**Role Operations**:

| Method | Location | Purpose |
|--------|----------|---------|
| `use_role_obj()` | [src/config/mod.rs:879-890]() | Set role in session or standalone |
| `guard_empty()` | Session struct | Prevent role changes in active session |
| `exit_role()` | [src/config/mod.rs:907-915]() | Clear role from session |

Sources: [src/config/mod.rs:879-890](), [src/config/mod.rs:907-915](), [src/config/mod.rs:514-524]()

### Sessions with Agents

Agent sessions maintain additional state for agent variables and instructions:

```mermaid
graph TB
    AgentSession["Agent Session"]
    
    AgentFields["Agent-Specific Fields"]
    AgentName["agent_name: Option&lt;String&gt;"]
    AgentInstructions["agent_instructions: String"]
    AgentVars["agent_variables: AgentVariables"]
    
    Synchronization["Sync Operations"]
    SyncAgent["sync_agent()"]
    UpdateInstructions["update_dynamic_instructions()"]
    
    VariableScopes["Variable Scopes"]
    SharedVars["Shared Variables<br/>(across all sessions)"]
    SessionVars["Session Variables<br/>(session-specific)"]
    
    InitMethods["Initialization"]
    InitShared["init_agent_shared_variables()"]
    InitSession["init_agent_session_variables()"]
    
    AgentSession --> AgentFields
    AgentFields --> AgentName
    AgentFields --> AgentInstructions
    AgentFields --> AgentVars
    
    AgentSession --> Synchronization
    Synchronization --> SyncAgent
    Synchronization --> UpdateInstructions
    
    AgentSession --> VariableScopes
    VariableScopes --> SharedVars
    VariableScopes --> SessionVars
    
    AgentSession --> InitMethods
    InitMethods --> InitShared
    InitMethods --> InitSession
```

**Agent Session Lifecycle**:

1. **Agent Activation**: `use_agent()` creates agent instance
2. **Session Creation**: Optionally creates session with agent context
3. **Variable Initialization**: Initializes shared or session-scoped variables
4. **Dynamic Instructions**: Updates agent instructions based on variables
5. **Sync State**: `sync_agent()` ensures session reflects current agent state

**Variable Scopes**:

| Scope | Storage | Lifecycle | Use Case |
|-------|---------|-----------|----------|
| Shared | `agent.shared_variables` | Agent lifetime | Configuration across sessions |
| Session | `session.agent_variables` | Session lifetime | Session-specific state |

**Key Methods**:

| Method | Location | Purpose |
|--------|----------|---------|
| `init_agent_shared_variables()` | [src/config/mod.rs:2130-2151]() | Initialize agent variables at agent start |
| `init_agent_session_variables()` | [src/config/mod.rs:2153-2189]() | Initialize session-specific variables |
| `sync_agent()` | Session struct | Copy agent state to session |

Sources: [src/config/mod.rs:2130-2151](), [src/config/mod.rs:2153-2189](), [src/config/mod.rs:1488-1516]()

## Session Commands (REPL)

The following REPL commands control session lifecycle:

| Command | Syntax | Description |
|---------|--------|-------------|
| Start Session | `.session [name]` | Create or resume named session; omit name for temp |
| Session Info | `.info` | Display session details (messages, tokens, etc.) |
| Save Session | `.save [name]` | Save session to disk with optional rename |
| Edit Session | `.edit` | Open session file in editor |
| Clear Messages | `.clear` | Empty session history without exiting |
| Exit Session | `.exit session` | Exit current session (may auto-save) |
| List Sessions | `.list session` | Show all available sessions |

**Session Configuration Commands**:

| Command | Example | Effect |
|---------|---------|--------|
| Set Save | `.set save_session true` | Enable automatic session saving |
| Set Threshold | `.set compress_threshold 5000` | Change compression threshold |

Sources: [src/config/mod.rs:629-695](), [src/repl/mod.rs]() (inferred from command handling)

## Token Management and Calculation

Sessions track token usage to enable compression and display consumption metrics:

```mermaid
graph LR
    TokenCalc["Token Calculation"]
    
    MessagesTokens["Message Tokens"]
    RoleTokens["Role Instructions Tokens"]
    TotalTokens["Total Tokens"]
    
    MaxTokens["Model.max_input_tokens()"]
    
    Usage["tokens_usage()"]
    Tokens["Consumed Tokens"]
    Percent["Percentage"]
    
    Display["UI Display"]
    RightPrompt["Right Prompt<br/>{consume_tokens}<br/>{consume_percent}"]
    
    TokenCalc --> MessagesTokens
    TokenCalc --> RoleTokens
    MessagesTokens --> TotalTokens
    RoleTokens --> TotalTokens
    
    TotalTokens --> Usage
    MaxTokens --> Usage
    Usage --> Tokens
    Usage --> Percent
    
    Tokens --> Display
    Percent --> Display
    Display --> RightPrompt
```

**Token Usage Display**:

The right prompt shows real-time token consumption:
```
{consume_tokens}({consume_percent}%)
```

Example: `2547(63%)` indicates 2547 tokens used out of ~4000 available.

**Calculation Logic**:

1. Sum all message tokens (user + assistant)
2. Add role/agent instruction tokens
3. Calculate percentage: `(used / max_input_tokens) * 100`
4. Update displayed in prompt via `generate_prompt_context()`

Sources: [src/config/mod.rs:2012-2016](), [src/config/mod.rs:95]()

## Session Listing and Selection

```mermaid
graph TB
    ListSessions["list_sessions()"]
    SessionsDir["sessions_dir()"]
    
    RegularSessions["Regular Sessions<br/>sessions/*.yaml"]
    AutonamedSessions["Autonamed Sessions<br/>sessions/_/*.yaml"]
    
    Filter["Filter .yaml files"]
    Sort["Sort alphabetically"]
    
    Return["Vec&lt;String&gt; of names"]
    
    ListSessions --> SessionsDir
    SessionsDir --> RegularSessions
    SessionsDir --> AutonamedSessions
    
    RegularSessions --> Filter
    AutonamedSessions --> Filter
    Filter --> Sort
    Sort --> Return
```

**Session Discovery**:

| Method | Location | Returns |
|--------|----------|---------|
| `list_sessions()` | [src/config/mod.rs:1216-1218]() | All regular session names |
| `list_autoname_sessions()` | [src/config/mod.rs:1220-1222]() | All autonamed session names |
| `list_file_names()` | Utility | File listing helper |

**REPL Completion**:

When typing `.session`, tab completion provides available session names including autonamed sessions (prefixed with `_/`).

Sources: [src/config/mod.rs:1216-1222](), [src/config/mod.rs:1754-1764]()

## Session Editing and Manipulation

### Manual Editing

Sessions can be edited directly as YAML files:

```mermaid
sequenceDiagram
    participant User
    participant Config
    participant Editor
    participant FileSystem
    participant Session
    
    User->>Config: ".edit"
    Config->>Config: Get current session name
    Config->>Config: save_session(name)
    Config->>FileSystem: Write YAML
    Config->>Config: editor()
    Config->>Editor: edit_file(session_path)
    Editor-->>User: Opens editor
    User->>Editor: Modify YAML
    Editor-->>FileSystem: Save changes
    Config->>FileSystem: Read modified YAML
    Config->>Session: Session::load(name, path)
    Session-->>Config: Reloaded session
    Config->>Config: discontinuous_last_message()
    Config-->>User: Session updated
```

**Edit Workflow**:

1. Current session saved to disk
2. Editor opened (configured via `editor` setting or `$EDITOR` env var)
3. User modifies YAML directly
4. Session reloaded from disk
5. Last message marked as discontinuous (prevents auto-session inclusion)

Sources: [src/config/mod.rs:1175-1192]()

### Clearing Session History

The `.clear` command empties message history while preserving session:

| Before | After |
|--------|-------|
| Session with 10 messages | Session with 0 messages |
| Token count: 2500 | Token count: ~0 |
| Dirty flag: varies | Dirty flag: true |

**Use Case**: Reset conversation context without creating new session.

Sources: [src/config/mod.rs:1194-1205]()

## Best Practices and Usage Patterns

### Temporary vs Named Sessions

| Pattern | Use Case | Command |
|---------|----------|---------|
| Temporary | Quick, disposable conversations | `.session` or `.session temp` |
| Named | Important conversations to preserve | `.session project-planning` |
| Autonamed | Let LLM name based on content | `.session` + wait for autonaming |

### Save Strategies

| Strategy | Configuration | Behavior |
|----------|--------------|----------|
| Auto-save | `save_session: true` | Always persists on exit |
| Manual | `save_session: false` | Only saves on `.save` |
| One-time | `.set save_session true` (in session) | Save this session once |

### Compression Tuning

| Model Context | Recommended Threshold | Rationale |
|---------------|----------------------|-----------|
| 4K tokens | 3000-3500 | Leave buffer for response |
| 8K tokens | 6000-7000 | Compress less frequently |
| 16K+ tokens | 12000-14000 | Rare compression |

**Configuration**:
```yaml
compress_threshold: 4000  # Default
summarize_prompt: "Summarize briefly..."  # Optional custom
summary_prompt: "Summary: "  # Optional custom prefix
```

Sources: [src/config/mod.rs:125](), [src/config/mod.rs:71-73]()

## Error Handling and Edge Cases

### Common Error Scenarios

| Scenario | Error | Resolution |
|----------|-------|------------|
| Session already active | "Already in a session..." | Exit current session first |
| Non-empty session role change | "Cannot perform this operation..." | Clear session or exit |
| Missing session file | Load failure | Create new session with same name |
| Temp session conflicts | File already exists | Automatically removed before creation |

### Guard Conditions

Sessions enforce state invariants through guard methods:

- **`guard_empty()`**: Prevents operations requiring empty session
- Agent presence blocks certain role/RAG operations
- Session presence blocks agent activation until exited

Sources: [src/config/mod.rs:1074-1078](), [src/config/mod.rs:880-881]()

---

# Page: Model Registry and Provider System

# Model Registry and Provider System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Argcfile.sh](Argcfile.sh)
- [models.yaml](models.yaml)
- [src/client/mod.rs](src/client/mod.rs)

</details>



The Model Registry and Provider System is the catalog layer that defines all supported AI providers and their models in aichat. It consists of a declarative YAML registry ([models.yaml]()) that maps provider names to model metadata, and a code-level registration system ([src/client/mod.rs]()) that binds providers to their client implementations. This page covers the registry structure, provider taxonomy, model types, and how the system loads and validates model configurations.

For information about how clients implement provider-specific API calls, see [Provider Integration Patterns](#4.2). For the testing framework that validates provider integrations, see [Provider CLI Testing Framework](#4.3). For how the configuration system uses registered models, see [Configuration System](#3).

## System Architecture

```mermaid
graph TB
    subgraph "Registry Layer"
        ModelsYAML["models.yaml<br/>Declarative Registry"]
        ProviderEntries["Provider Entries<br/>20+ providers"]
        ModelEntries["Model Entries<br/>200+ models"]
        
        ModelsYAML --> ProviderEntries
        ProviderEntries --> ModelEntries
    end
    
    subgraph "Code Registration Layer"
        RegisterMacro["register_client!<br/>src/client/mod.rs:15-34"]
        ClientImpls["Client Implementations<br/>OpenAIClient, GeminiClient, etc."]
        CompatArray["OPENAI_COMPATIBLE_PROVIDERS<br/>src/client/mod.rs:36-62"]
        
        RegisterMacro --> ClientImpls
        CompatArray --> ClientImpls
    end
    
    subgraph "Runtime System"
        Config["GlobalConfig<br/>Arc<RwLock<Config>>"]
        ModelLookup["Model::find()<br/>Runtime lookup"]
        ClientCreation["create_client()<br/>Client instantiation"]
        
        Config --> ModelLookup
        ModelLookup --> ClientCreation
    end
    
    ModelsYAML -.->|"Loaded into"| Config
    RegisterMacro -.->|"Registers"| ClientCreation
    CompatArray -.->|"Configures"| ClientCreation
    
    ModelEntries -.->|"Parsed into"| ModelLookup
```

**Diagram: Registry and Registration System Architecture**

The registry operates in three layers. The **Registry Layer** ([models.yaml:1-1710]()) is a declarative YAML file defining providers and models with metadata like token limits and pricing. The **Code Registration Layer** uses the `register_client!` macro to bind provider names to concrete client implementations, with special handling for OpenAI-compatible providers. The **Runtime System** loads the YAML into `GlobalConfig`, performs model lookups, and instantiates appropriate clients.

Sources: [models.yaml](), [src/client/mod.rs:1-63]()

## Provider Taxonomy

```mermaid
graph TB
    subgraph "Native Providers with Custom Clients"
        OpenAI["openai<br/>OpenAIClient"]
        Gemini["gemini<br/>GeminiClient"]
        Claude["claude<br/>ClaudeClient"]
        Cohere["cohere<br/>CohereClient"]
        AzureOpenAI["azure-openai<br/>AzureOpenAIClient"]
        VertexAI["vertexai<br/>VertexAIClient"]
        Bedrock["bedrock<br/>BedrockClient"]
    end
    
    subgraph "OpenAI-Compatible Providers"
        CompatClient["OpenAICompatibleClient<br/>Single implementation"]
        
        AI21["ai21"]
        Cloudflare["cloudflare"]
        DeepInfra["deepinfra"]
        DeepSeek["deepseek"]
        Ernie["ernie"]
        GitHub["github"]
        Groq["groq"]
        Hunyuan["hunyuan"]
        Minimax["minimax"]
        Mistral["mistral"]
        Moonshot["moonshot"]
        OpenRouter["openrouter"]
        Perplexity["perplexity"]
        Qianwen["qianwen"]
        XAI["xai"]
        ZhipuAI["zhipuai"]
        Jina["jina"]
        VoyageAI["voyageai"]
        
        AI21 --> CompatClient
        Cloudflare --> CompatClient
        DeepInfra --> CompatClient
        DeepSeek --> CompatClient
        Ernie --> CompatClient
        GitHub --> CompatClient
        Groq --> CompatClient
        Hunyuan --> CompatClient
        Minimax --> CompatClient
        Mistral --> CompatClient
        Moonshot --> CompatClient
        OpenRouter --> CompatClient
        Perplexity --> CompatClient
        Qianwen --> CompatClient
        XAI --> CompatClient
        ZhipuAI --> CompatClient
        Jina --> CompatClient
        VoyageAI --> CompatClient
    end
    
    RegisterMacro["register_client!<br/>src/client/mod.rs:15-34"]
    CompatArray["OPENAI_COMPATIBLE_PROVIDERS<br/>src/client/mod.rs:36-62"]
    
    RegisterMacro --> OpenAI
    RegisterMacro --> Gemini
    RegisterMacro --> Claude
    RegisterMacro --> Cohere
    RegisterMacro --> AzureOpenAI
    RegisterMacro --> VertexAI
    RegisterMacro --> Bedrock
    
    CompatArray --> CompatClient
```

**Diagram: Provider Taxonomy and Client Assignment**

Providers fall into two categories:

**Native Providers** have custom client implementations registered via the `register_client!` macro ([src/client/mod.rs:15-34]()). These include `openai`, `gemini`, `claude`, `cohere`, `azure-openai`, `vertexai`, and `bedrock`. Each has provider-specific request/response handling.

**OpenAI-Compatible Providers** share a single `OpenAICompatibleClient` implementation. The `OPENAI_COMPATIBLE_PROVIDERS` array ([src/client/mod.rs:36-62]()) lists 18 providers with their base URLs. These providers implement OpenAI's API specification, requiring only URL and authentication configuration differences.

Sources: [src/client/mod.rs:15-62]()

## models.yaml Structure

The registry follows a consistent YAML schema:

```yaml
- provider: <provider_name>
  models:
    - name: <model_name>
      type: <chat|embedding|reranker>  # optional, defaults to chat
      max_input_tokens: <integer>
      max_output_tokens: <integer>
      require_max_tokens: <boolean>
      input_price: <float>              # per million tokens
      output_price: <float>             # per million tokens
      supports_vision: <boolean>
      supports_function_calling: <boolean>
      real_name: <string>               # optional alias
      patch:                            # optional request modifications
        body:
          <key>: <value>
```

### Provider Entry Structure

Each provider entry consists of:
- **provider**: String identifier matching a registered client name
- **models**: Array of model definitions for this provider

Example provider entries: [models.yaml:4-73]() (OpenAI), [models.yaml:78-133]() (Gemini), [models.yaml:138-290]() (Claude).

### Model Entry Properties

| Property | Type | Purpose | Example |
|----------|------|---------|---------|
| `name` | string | Model identifier for API calls | `gpt-4o` |
| `type` | string | Model capability type | `chat`, `embedding`, `reranker` |
| `max_input_tokens` | integer | Context window size | `128000` |
| `max_output_tokens` | integer | Maximum generation length | `16384` |
| `require_max_tokens` | boolean | Whether API requires max_tokens parameter | `true` |
| `input_price` | float | Cost per million input tokens | `2.5` |
| `output_price` | float | Cost per million output tokens | `10` |
| `supports_vision` | boolean | Accepts image inputs | `true` |
| `supports_function_calling` | boolean | Supports tool use | `true` |
| `real_name` | string | Actual model name if using alias | `claude-sonnet-4-5-20250929` |
| `patch` | object | Request body modifications | See special models below |

### Special Model Properties

#### Embedding Models

Embedding models include additional properties for RAG systems:

```yaml
- name: text-embedding-3-large
  type: embedding
  input_price: 0.13
  max_tokens_per_chunk: 8191      # Maximum tokens per text chunk
  default_chunk_size: 2000        # Default chunking size
  max_batch_size: 100             # Maximum embeddings per batch request
```

Examples: [models.yaml:61-72]() (OpenAI embeddings), [models.yaml:128-133]() (Gemini embedding).

#### Reranker Models

Reranker models specify maximum document length:

```yaml
- name: rerank-v3.5
  type: reranker
  max_input_tokens: 4096
```

Examples: [models.yaml:414-422]() (Cohere rerankers).

#### Aliased Models with Patches

Some models use aliases with request body patches for specialized behaviors:

```yaml
- name: claude-sonnet-4-5-20250929:thinking
  real_name: claude-sonnet-4-5-20250929
  max_input_tokens: 200000
  max_output_tokens: 24000
  patch:
    body:
      temperature: null
      top_p: null
      thinking:
        type: enabled
        budget_tokens: 16000
```

The `:thinking` suffix creates an alias that enables extended thinking mode by patching the request body ([models.yaml:148-163]()). The `real_name` field specifies the actual model identifier sent to the API.

Sources: [models.yaml:1-1710]()

## Model Type Taxonomy

```mermaid
graph TB
    subgraph "Chat Models"
        ChatProps["Properties:<br/>max_input_tokens<br/>max_output_tokens<br/>supports_vision<br/>supports_function_calling<br/>require_max_tokens"]
        
        StandardChat["Standard Chat Models<br/>gpt-4o, gemini-2.5-flash<br/>claude-sonnet-4-5"]
        ThinkingChat["Extended Thinking Models<br/>claude-*:thinking<br/>deepseek-reasoner"]
        VisionChat["Vision Models<br/>gpt-4o, gemini-2.5-pro<br/>qwen3-vl-32b-instruct"]
        
        ChatProps --> StandardChat
        ChatProps --> ThinkingChat
        ChatProps --> VisionChat
    end
    
    subgraph "Embedding Models"
        EmbedProps["Properties:<br/>max_tokens_per_chunk<br/>default_chunk_size<br/>max_batch_size"]
        
        OpenAIEmbed["OpenAI Embeddings<br/>text-embedding-3-large"]
        CohereEmbed["Cohere Embeddings<br/>embed-v4.0"]
        OSEmbed["Open Source Embeddings<br/>bge-large-en-v1.5<br/>jina-embeddings-v3"]
        
        EmbedProps --> OpenAIEmbed
        EmbedProps --> CohereEmbed
        EmbedProps --> OSEmbed
    end
    
    subgraph "Reranker Models"
        RerankProps["Properties:<br/>max_input_tokens"]
        
        CohereRerank["Cohere Rerankers<br/>rerank-v3.5"]
        JinaRerank["Jina Rerankers<br/>jina-reranker-v2"]
        VoyageRerank["Voyage Rerankers<br/>rerank-2"]
        
        RerankProps --> CohereRerank
        RerankProps --> JinaRerank
        RerankProps --> VoyageRerank
    end
    
    ModelsYAML["models.yaml"]
    
    ModelsYAML --> ChatProps
    ModelsYAML --> EmbedProps
    ModelsYAML --> RerankProps
```

**Diagram: Model Type Classification and Properties**

### Chat Models (Default Type)

Chat models are the primary model type, used for conversational AI. When `type` is omitted, models default to chat ([models.yaml:6-60]()). Key properties:

- **max_input_tokens**: Context window size for input
- **max_output_tokens**: Maximum response length
- **supports_vision**: Boolean indicating image input support
- **supports_function_calling**: Boolean indicating tool use capability
- **require_max_tokens**: Whether the API requires explicit max_tokens in requests (Claude models: [models.yaml:143](), [models.yaml:167]())

### Embedding Models

Embedding models convert text to vector representations for RAG systems. Designated by `type: embedding` ([models.yaml:62](), [models.yaml:129]()). Properties specific to embeddings:

- **max_tokens_per_chunk**: Maximum tokens in a single embedding request
- **default_chunk_size**: Recommended chunk size for document splitting
- **max_batch_size**: Maximum embeddings that can be generated in one API call

Examples include OpenAI's `text-embedding-3-large` ([models.yaml:61-66]()), Cohere's `embed-v4.0` ([models.yaml:396-401]()), and open-source options like `BAAI/bge-large-en-v1.5` ([models.yaml:1811-1816]()).

### Reranker Models

Reranker models re-score search results for improved relevance in RAG pipelines. Designated by `type: reranker` ([models.yaml:415]()). Properties:

- **max_input_tokens**: Maximum document size for reranking

Rerankers are provided by Cohere ([models.yaml:414-422]()), Jina ([models.yaml:1865-1872]()), and Voyage AI ([models.yaml:1901-1908]()).

Sources: [models.yaml:1-1910]()

## Client Registration Mechanism

```mermaid
graph LR
    subgraph "Macro Invocation"
        RegisterCall["register_client!<br/>src/client/mod.rs:15"]
        
        Entry1["openai, 'openai',<br/>OpenAIConfig, OpenAIClient"]
        Entry2["openai_compatible,<br/>'openai-compatible',<br/>OpenAICompatibleConfig,<br/>OpenAICompatibleClient"]
        Entry3["gemini, 'gemini',<br/>GeminiConfig, GeminiClient"]
        Entry4["claude, 'claude',<br/>ClaudeConfig, ClaudeClient"]
        Entry5["cohere, 'cohere',<br/>CohereConfig, CohereClient"]
        Entry6["azure_openai,<br/>'azure-openai',<br/>AzureOpenAIConfig,<br/>AzureOpenAIClient"]
        Entry7["vertexai, 'vertexai',<br/>VertexAIConfig, VertexAIClient"]
        Entry8["bedrock, 'bedrock',<br/>BedrockConfig, BedrockClient"]
        
        RegisterCall --> Entry1
        RegisterCall --> Entry2
        RegisterCall --> Entry3
        RegisterCall --> Entry4
        RegisterCall --> Entry5
        RegisterCall --> Entry6
        RegisterCall --> Entry7
        RegisterCall --> Entry8
    end
    
    subgraph "Generated Code"
        ProviderMap["Provider Name -> Config Type<br/>Runtime mapping"]
        ClientFactory["create_client()<br/>Factory function"]
        TraitImpls["Client Trait<br/>Implementations"]
    end
    
    Entry1 --> ProviderMap
    Entry2 --> ProviderMap
    Entry3 --> ProviderMap
    Entry4 --> ProviderMap
    Entry5 --> ProviderMap
    Entry6 --> ProviderMap
    Entry7 --> ProviderMap
    Entry8 --> ProviderMap
    
    ProviderMap --> ClientFactory
    ClientFactory --> TraitImpls
```

**Diagram: register_client! Macro Expansion**

The `register_client!` macro ([src/client/mod.rs:15-34]()) is a declarative registration system that binds provider identifiers to their client implementations. Each entry has four components:

1. **Module name**: Internal module identifier (e.g., `openai`, `gemini`)
2. **Provider string**: String identifier matching `models.yaml` provider names (e.g., `"openai"`, `"gemini"`)
3. **Config type**: Configuration struct for provider-specific settings (e.g., `OpenAIConfig`)
4. **Client type**: Client implementation struct (e.g., `OpenAIClient`)

The macro generates:
- A provider name to configuration type mapping for runtime lookups
- A client factory function that instantiates the correct client based on provider
- Trait implementations ensuring all clients implement the `Client` trait

### Registration Entries

The seven native providers registered are:

| Provider | String ID | Config Type | Client Type |
|----------|-----------|-------------|-------------|
| openai | `"openai"` | `OpenAIConfig` | `OpenAIClient` |
| openai_compatible | `"openai-compatible"` | `OpenAICompatibleConfig` | `OpenAICompatibleClient` |
| gemini | `"gemini"` | `GeminiConfig` | `GeminiClient` |
| claude | `"claude"` | `ClaudeConfig` | `ClaudeClient` |
| cohere | `"cohere"` | `CohereConfig` | `CohereClient` |
| azure_openai | `"azure-openai"` | `AzureOpenAIConfig` | `AzureOpenAIClient` |
| vertexai | `"vertexai"` | `VertexAIConfig` | `VertexAIClient` |
| bedrock | `"bedrock"` | `BedrockConfig` | `BedrockClient` |

Sources: [src/client/mod.rs:15-34]()

## OpenAI-Compatible Provider Configuration

```mermaid
graph TB
    CompatArray["OPENAI_COMPATIBLE_PROVIDERS<br/>src/client/mod.rs:36-62"]
    
    subgraph "Provider Entries [provider_name, base_url]"
        AI21["ai21<br/>https://api.ai21.com/studio/v1"]
        Cloudflare["cloudflare<br/>https://api.cloudflare.com/.../ai/v1"]
        DeepInfra["deepinfra<br/>https://api.deepinfra.com/v1/openai"]
        DeepSeek["deepseek<br/>https://api.deepseek.com"]
        Ernie["ernie<br/>https://qianfan.baidubce.com/v2"]
        GitHub["github<br/>https://models.inference.ai.azure.com"]
        Groq["groq<br/>https://api.groq.com/openai/v1"]
        Hunyuan["hunyuan<br/>https://api.hunyuan.cloud.tencent.com/v1"]
        Minimax["minimax<br/>https://api.minimax.chat/v1"]
        Mistral["mistral<br/>https://api.mistral.ai/v1"]
        Moonshot["moonshot<br/>https://api.moonshot.cn/v1"]
        OpenRouter["openrouter<br/>https://openrouter.ai/api/v1"]
        Perplexity["perplexity<br/>https://api.perplexity.ai"]
        Qianwen["qianwen<br/>https://dashscope.aliyuncs.com/.../v1"]
        XAI["xai<br/>https://api.x.ai/v1"]
        ZhipuAI["zhipuai<br/>https://open.bigmodel.cn/api/paas/v4"]
    end
    
    subgraph "RAG-Dedicated Providers"
        Jina["jina<br/>https://api.jina.ai/v1"]
        VoyageAI["voyageai<br/>https://api.voyageai.com/v1"]
    end
    
    CompatArray --> AI21
    CompatArray --> Cloudflare
    CompatArray --> DeepInfra
    CompatArray --> DeepSeek
    CompatArray --> Ernie
    CompatArray --> GitHub
    CompatArray --> Groq
    CompatArray --> Hunyuan
    CompatArray --> Minimax
    CompatArray --> Mistral
    CompatArray --> Moonshot
    CompatArray --> OpenRouter
    CompatArray --> Perplexity
    CompatArray --> Qianwen
    CompatArray --> XAI
    CompatArray --> ZhipuAI
    CompatArray --> Jina
    CompatArray --> VoyageAI
    
    OpenAICompatClient["OpenAICompatibleClient<br/>Shared implementation"]
    
    AI21 --> OpenAICompatClient
    DeepInfra --> OpenAICompatClient
    DeepSeek --> OpenAICompatClient
    GitHub --> OpenAICompatClient
    Groq --> OpenAICompatClient
    Mistral --> OpenAICompatClient
    Moonshot --> OpenAICompatClient
    OpenRouter --> OpenAICompatClient
    Perplexity --> OpenAICompatClient
    XAI --> OpenAICompatClient
```

**Diagram: OpenAI-Compatible Provider Array Structure**

The `OPENAI_COMPATIBLE_PROVIDERS` constant ([src/client/mod.rs:36-62]()) is an array of tuples mapping provider names to their base API URLs. This array serves as configuration data for the `OpenAICompatibleClient`, which implements OpenAI's API specification.

Each entry contains:
1. **Provider identifier**: String matching the provider name in `models.yaml`
2. **Base URL**: API endpoint base path (some include placeholders like `{ACCOUNT_ID}`)

### Provider Categories

**General Purpose Providers** ([src/client/mod.rs:37-58]()):
- Major cloud platforms: `ai21`, `groq`, `mistral`, `moonshot`, `perplexity`, `xai`, `zhipuai`
- Aggregators: `openrouter` (routes to multiple providers), `github` (GitHub Models marketplace)
- Regional providers: `deepseek`, `ernie`, `qianwen`, `hunyuan`, `minimax` (Chinese market)
- Infrastructure providers: `cloudflare` (Workers AI), `deepinfra` (model hosting)

**RAG-Dedicated Providers** ([src/client/mod.rs:60-61]()):
- `jina`: Specialized in embeddings and reranking
- `voyageai`: High-quality embedding models

These providers all implement OpenAI's `/v1/chat/completions` and `/v1/embeddings` endpoints, allowing a single client implementation to serve all 18 providers.

Sources: [src/client/mod.rs:36-62]()

## Provider Testing Framework

The repository includes a comprehensive testing framework in [Argcfile.sh]() that validates provider integrations. This framework is documented in detail on the [Provider CLI Testing Framework](#4.3) page.

Key testing commands:

| Command | Purpose | File Reference |
|---------|---------|----------------|
| `test-clients` | Test streaming and non-streaming for multiple providers | [Argcfile.sh:58-67]() |
| `chat` | Interactive chat with any provider | [Argcfile.sh:84-120]() |
| `models` | List available models from a provider | [Argcfile.sh:122-161]() |
| `chat-<provider>` | Provider-specific chat functions | [Argcfile.sh:169-307]() |
| `models-<provider>` | Provider-specific model listing | [Argcfile.sh:177-286]() |

Example usage:
```bash
# Test OpenAI and Gemini clients
argc test-clients openai gemini

# Chat with a specific provider
argc chat openai:gpt-4o "What is 2+2?"

# List available models
argc models gemini --name-only
```

The testing framework ensures that:
1. Provider configurations in `models.yaml` are accurate
2. API endpoints are reachable
3. Both streaming and non-streaming modes work
4. Model listings match provider APIs

Sources: [Argcfile.sh:1-460]()

## Model Lookup and Validation

The system performs model lookups at runtime through the following flow:

1. **Provider Identification**: The system extracts the provider from the model string (e.g., `openai:gpt-4o` → provider=`openai`, model=`gpt-4o`)

2. **Registry Lookup**: The configuration system searches `models.yaml` for the provider entry, then finds the matching model by name

3. **Metadata Loading**: Model properties (token limits, pricing, capabilities) are loaded into a `Model` struct

4. **Client Selection**: Based on the provider, the appropriate client is instantiated:
   - If the provider is in `OPENAI_COMPATIBLE_PROVIDERS`, use `OpenAICompatibleClient` with the provider's base URL
   - Otherwise, use the provider's registered client (via `register_client!`)

5. **Validation**: The system validates:
   - Model exists in registry
   - Provider has required API credentials configured
   - Model capabilities match requested features (e.g., vision, function calling)
   - Token counts don't exceed model limits

This separation between declarative registry (`models.yaml`) and imperative registration (`register_client!`) allows:
- Model metadata updates without code changes
- Adding OpenAI-compatible providers by adding YAML entries only
- Provider-specific clients when API differences require custom logic
- Runtime flexibility in model selection and validation

Sources: [models.yaml:1-1910](), [src/client/mod.rs:1-63]()

## Summary

The Model Registry and Provider System provides a scalable architecture for integrating AI providers:

- **Declarative Registry**: `models.yaml` defines 200+ models across 20+ providers with standardized metadata
- **Dual Integration Pattern**: Native providers get custom clients, while OpenAI-compatible providers share a single implementation
- **Type System**: Models are categorized as chat, embedding, or reranker with type-specific properties
- **Testing Framework**: Comprehensive CLI tools validate provider integrations
- **Runtime Flexibility**: Model selection and client instantiation happen at runtime based on user configuration

This design enables aichat to support a diverse ecosystem of AI providers while maintaining a consistent interface for users.

---

# Page: models.yaml Structure and Model Types

# models.yaml Structure and Model Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Argcfile.sh](Argcfile.sh)
- [models.yaml](models.yaml)

</details>



This document details the schema and structure of the `models.yaml` file, which serves as the central registry for AI provider and model definitions in aichat. The file catalogs 20+ AI providers and defines properties for chat/completion models, embedding models, and reranker models.

For information about how these model definitions are loaded and integrated into the client system, see [Provider Integration Patterns](#4.2). For provider-specific testing procedures, see [Provider CLI Testing Framework](#4.3).

## Purpose and Scope

The `models.yaml` file is the single source of truth for:
- Supported AI providers and their models
- Model capabilities (vision, function calling, context limits)
- Pricing information (input/output costs per million tokens)
- Model-specific configuration (chunking for embeddings, request patching)
- Special model variants (thinking modes, extended context)

This configuration is loaded at startup and used throughout the application for model selection, token validation, and API request construction.

## File Structure Overview

```mermaid
graph TB
    subgraph "models.yaml Root"
        ProviderList["Provider List<br/>(Array of Provider Blocks)"]
    end
    
    subgraph "Provider Block"
        Provider["provider: string<br/>(e.g., 'openai', 'claude')"]
        Models["models: array"]
    end
    
    subgraph "Model Definition Types"
        ChatModel["Chat/Completion Model<br/>(default type)"]
        EmbedModel["Embedding Model<br/>type: embedding"]
        RerankModel["Reranker Model<br/>type: reranker"]
    end
    
    ProviderList --> Provider
    Provider --> Models
    Models --> ChatModel
    Models --> EmbedModel
    Models --> RerankModel
    
    subgraph "Chat Model Properties"
        ChatName["name"]
        ChatMaxIn["max_input_tokens"]
        ChatMaxOut["max_output_tokens"]
        ChatPrice["input_price, output_price"]
        ChatCaps["supports_vision<br/>supports_function_calling"]
        ChatPatch["patch (optional)<br/>real_name (optional)"]
    end
    
    ChatModel --> ChatName
    ChatModel --> ChatMaxIn
    ChatModel --> ChatMaxOut
    ChatModel --> ChatPrice
    ChatModel --> ChatCaps
    ChatModel --> ChatPatch
    
    subgraph "Embedding Model Properties"
        EmbedName["name"]
        EmbedType["type: embedding"]
        EmbedChunk["max_tokens_per_chunk"]
        EmbedDefault["default_chunk_size"]
        EmbedBatch["max_batch_size"]
        EmbedPrice["input_price"]
    end
    
    EmbedModel --> EmbedName
    EmbedModel --> EmbedType
    EmbedModel --> EmbedChunk
    EmbedModel --> EmbedDefault
    EmbedModel --> EmbedBatch
    EmbedModel --> EmbedPrice
    
    subgraph "Reranker Model Properties"
        RerankName["name"]
        RerankType["type: reranker"]
        RerankMax["max_input_tokens"]
        RerankPrice["input_price (optional)"]
    end
    
    RerankModel --> RerankName
    RerankModel --> RerankType
    RerankModel --> RerankMax
    RerankModel --> RerankPrice
```

**Sources:** [models.yaml:1-1909]()

## Provider Block Structure

Each provider block in the YAML follows this structure:

```yaml
- provider: <provider_name>
  models:
    - name: <model_name>
      # ... model properties
```

The `provider` field corresponds to the provider identifier used in the client registration system. Provider names include: `openai`, `gemini`, `claude`, `mistral`, `cohere`, `bedrock`, `vertexai`, `groq`, `openrouter`, `deepinfra`, and others.

**Example Provider Block:**

```yaml
- provider: openai
  models:
    - name: gpt-4o
      max_input_tokens: 128000
      max_output_tokens: 16384
      input_price: 2.5
      output_price: 10
      supports_vision: true
      supports_function_calling: true
```

**Sources:** [models.yaml:4-72]()

## Model Types

The system recognizes three distinct model types, differentiated by the optional `type` field:

| Model Type | `type` Value | Primary Use Case | Key Properties |
|------------|--------------|------------------|----------------|
| **Chat/Completion** | (omitted or absent) | Text generation, conversation | `max_input_tokens`, `max_output_tokens`, `supports_vision`, `supports_function_calling` |
| **Embedding** | `embedding` | Vector representations for RAG | `max_tokens_per_chunk`, `default_chunk_size`, `max_batch_size` |
| **Reranker** | `reranker` | Result reordering for search | `max_input_tokens` |

When `type` is omitted, the model defaults to chat/completion type.

**Sources:** [models.yaml:61-72, 128-133, 414-422]()

## Chat/Completion Model Properties

Chat models are the default type and represent conversational/generative models. These models support the standard chat completions API.

### Core Properties

```mermaid
graph LR
    subgraph "Chat Model Definition"
        Name["name"]
        MaxInput["max_input_tokens"]
        MaxOutput["max_output_tokens"]
        InPrice["input_price"]
        OutPrice["output_price"]
    end
    
    subgraph "Capability Flags"
        Vision["supports_vision: bool"]
        Functions["supports_function_calling: bool"]
        RequireMax["require_max_tokens: bool"]
    end
    
    subgraph "Advanced Configuration"
        RealName["real_name<br/>(for aliased models)"]
        Patch["patch<br/>(request modifications)"]
    end
    
    Name --> MaxInput
    Name --> MaxOutput
    MaxInput --> InPrice
    MaxOutput --> OutPrice
    
    Name -.-> Vision
    Name -.-> Functions
    Name -.-> RequireMax
    
    Name -.-> RealName
    Name -.-> Patch
```

**Property Reference Table:**

| Property | Type | Required | Description | Example Value |
|----------|------|----------|-------------|---------------|
| `name` | string | Yes | Model identifier used in API calls | `gpt-4o` |
| `max_input_tokens` | integer | No | Maximum context window size | `128000` |
| `max_output_tokens` | integer | No | Maximum completion length | `16384` |
| `input_price` | float | No | Cost per million input tokens (USD) | `2.5` |
| `output_price` | float | No | Cost per million output tokens (USD) | `10` |
| `supports_vision` | boolean | No | Supports image inputs (multimodal) | `true` |
| `supports_function_calling` | boolean | No | Supports tool/function calling | `true` |
| `require_max_tokens` | boolean | No | Requires max_tokens in request (Claude) | `true` |

**Example Chat Model:**

[models.yaml:41-47]() demonstrates a typical chat model definition:

```yaml
- name: gpt-4o
  max_input_tokens: 128000
  max_output_tokens: 16384
  input_price: 2.5
  output_price: 10
  supports_vision: true
  supports_function_calling: true
```

**Sources:** [models.yaml:6-60, 140-290]()

## Embedding Model Properties

Embedding models generate vector representations of text for semantic search and RAG systems. They have distinct properties focused on chunking and batch processing.

### Embedding-Specific Properties

```mermaid
graph TB
    subgraph "Embedding Model Definition"
        Name["name"]
        Type["type: embedding"]
        InputPrice["input_price"]
    end
    
    subgraph "Chunking Configuration"
        MaxPerChunk["max_tokens_per_chunk<br/>(max single chunk size)"]
        DefaultChunk["default_chunk_size<br/>(recommended chunk size)"]
        MaxBatch["max_batch_size<br/>(parallel processing limit)"]
    end
    
    Name --> Type
    Type --> InputPrice
    
    Name --> MaxPerChunk
    Name --> DefaultChunk
    Name --> MaxBatch
    
    MaxPerChunk -.->|"used for validation"| Processing["Document<br/>Processing"]
    DefaultChunk -.->|"used for splitting"| Processing
    MaxBatch -.->|"used for batching"| Processing
```

**Embedding Property Reference:**

| Property | Type | Required | Description | Example Value |
|----------|------|----------|-------------|---------------|
| `type` | string | Yes | Must be `"embedding"` | `embedding` |
| `name` | string | Yes | Model identifier | `text-embedding-3-large` |
| `input_price` | float | No | Cost per million tokens | `0.13` |
| `max_tokens_per_chunk` | integer | No | Maximum tokens per chunk | `8191` |
| `default_chunk_size` | integer | No | Recommended chunk size for splitting | `2000` |
| `max_batch_size` | integer | No | Maximum texts per batch request | `100` |

**Example Embedding Models:**

[models.yaml:61-72]() shows OpenAI embedding models:

```yaml
- name: text-embedding-3-large
  type: embedding
  input_price: 0.13
  max_tokens_per_chunk: 8191
  default_chunk_size: 2000
  max_batch_size: 100
- name: text-embedding-3-small
  type: embedding
  input_price: 0.02
  max_tokens_per_chunk: 8191
  default_chunk_size: 2000
  max_batch_size: 100
```

**Sources:** [models.yaml:61-72, 128-133, 344-350, 396-413]()

## Reranker Model Properties

Reranker models reorder search results to improve relevance. They are used in RAG systems after initial retrieval to refine result ranking.

### Reranker-Specific Properties

```mermaid
graph LR
    subgraph "Reranker Model Definition"
        Name["name"]
        Type["type: reranker"]
        MaxInput["max_input_tokens"]
        InputPrice["input_price<br/>(optional)"]
    end
    
    Name --> Type
    Type --> MaxInput
    Type --> InputPrice
    
    subgraph "Usage in RAG"
        InitialSearch["Initial Search<br/>(Vector + BM25)"]
        RerankStep["Rerank Results"]
        FinalResults["Refined Results"]
    end
    
    MaxInput -.->|"limits input size"| RerankStep
    InitialSearch --> RerankStep
    RerankStep --> FinalResults
```

**Reranker Property Reference:**

| Property | Type | Required | Description | Example Value |
|----------|------|----------|-------------|---------------|
| `type` | string | Yes | Must be `"reranker"` | `reranker` |
| `name` | string | Yes | Model identifier | `rerank-v3.5` |
| `max_input_tokens` | integer | No | Maximum input size | `4096` |
| `input_price` | float | No | Cost per million tokens | `0.05` |

**Example Reranker Models:**

[models.yaml:414-422]() shows Cohere reranker models:

```yaml
- name: rerank-v3.5
  type: reranker
  max_input_tokens: 4096
- name: rerank-english-v3.0
  type: reranker
  max_input_tokens: 4096
- name: rerank-multilingual-v3.0
  type: reranker
  max_input_tokens: 4096
```

**Sources:** [models.yaml:414-422, 1036-1039, 1233-1236, 1865-1872, 1901-1908]()

## Advanced Model Features

### Model Aliasing with `real_name`

Some models define a `real_name` property to create variants that use the same underlying model with different configurations. This is commonly used for "thinking" mode variants.

```yaml
- name: claude-sonnet-4-5-20250929:thinking
  real_name: claude-sonnet-4-5-20250929
  max_input_tokens: 200000
  max_output_tokens: 24000
  patch:
    body:
      temperature: null
      top_p: null
      thinking:
        type: enabled
        budget_tokens: 16000
```

**How it works:**
- The `name` field is the user-facing identifier (e.g., `model-name:thinking`)
- The `real_name` field specifies the actual API model to use
- This allows multiple configurations to share the same base model

**Sources:** [models.yaml:148-163, 172-187, 196-211]()

### Request Patching

The `patch` property allows model-specific request modifications before API calls. This is used to inject provider-specific parameters or override default values.

```mermaid
graph LR
    subgraph "Request Construction"
        BaseRequest["Base Request<br/>(from client code)"]
        ModelPatch["model.patch<br/>(from models.yaml)"]
        PatchedRequest["Patched Request"]
        APICall["API Call"]
    end
    
    BaseRequest --> PatchedRequest
    ModelPatch -.->|"merge into"| PatchedRequest
    PatchedRequest --> APICall
    
    subgraph "Patch Structure"
        Body["patch.body<br/>(body modifications)"]
        Headers["patch.headers<br/>(header modifications)"]
    end
    
    ModelPatch --> Body
    ModelPatch --> Headers
```

**Patch Examples:**

1. **Thinking Mode Configuration** [models.yaml:157-163]():
```yaml
patch:
  body:
    temperature: null
    top_p: null
    thinking:
      type: enabled
      budget_tokens: 16000
```

2. **Reasoning Mode for Perplexity** [models.yaml:1601-1610]():
```yaml
patch:
  body:
    include_reasoning: true
```

3. **Bedrock-specific Structure** [models.yaml:750-758]():
```yaml
patch:
  body:
    inferenceConfig:
      temperature: null
      topP: null
    additionalModelRequestFields:
      thinking:
        type: enabled
        budget_tokens: 16000
```

**Sources:** [models.yaml:157-163, 181-187, 205-211, 229-235, 253-259, 276-282]()

### Special Model Variants

The file defines several types of model variants:

1. **Thinking Models**: Extended reasoning capabilities with higher token budgets
   - Pattern: `<base-model-name>:thinking`
   - Example: `claude-sonnet-4-5-20250929:thinking`
   - Properties: Higher `max_output_tokens`, special `thinking` patch

2. **Instruct Models**: Disable thinking mode explicitly
   - Pattern: `<base-model-name>:instruct`
   - Example: `glm-4.7:instruct`
   - Patch: `thinking: { type: disabled }`

**Sources:** [models.yaml:148-282, 1212-1221]()

## Provider-Specific Considerations

### Claude/Anthropic Models

Claude models require the `require_max_tokens: true` flag, which forces the client to include `max_tokens` in every request (a Claude API requirement).

[models.yaml:140-290]():
```yaml
- name: claude-sonnet-4-5-20250929
  max_input_tokens: 200000
  max_output_tokens: 8192
  require_max_tokens: true
  input_price: 3
  output_price: 15
  supports_vision: true
  supports_function_calling: true
```

### Bedrock Models

AWS Bedrock uses different naming conventions (ARN-style) and requires different patch structures for features like thinking mode.

[models.yaml:734-891]() shows the pattern:
```yaml
- name: us.anthropic.claude-sonnet-4-5-20250929-v1:0
  # ...standard properties
- name: us.anthropic.claude-sonnet-4-5-20250929-v1:0:thinking
  real_name: us.anthropic.claude-sonnet-4-5-20250929-v1:0
  patch:
    body:
      inferenceConfig:
        temperature: null
        topP: null
      additionalModelRequestFields:
        thinking:
          type: enabled
          budget_tokens: 16000
```

### Cloudflare Models

Cloudflare models use a special naming convention with `@cf/` prefix and require `require_max_tokens: true`.

[models.yaml:959-1000]():
```yaml
- name: '@cf/meta/llama-4-scout-17b-16e-instruct'
  max_input_tokens: 131072
  max_output_tokens: 2048
  require_max_tokens: true
  input_price: 0
  output_price: 0
```

**Sources:** [models.yaml:140-290, 734-891, 957-1000]()

## Pricing Model

All prices in `models.yaml` are specified as USD per million tokens. The system uses these values for cost estimation and tracking.

### Price Properties

- `input_price`: Cost per 1 million input tokens
- `output_price`: Cost per 1 million output tokens (chat models only)

**Price Examples:**

| Model | Input Price | Output Price | Cost Tier |
|-------|-------------|--------------|-----------|
| gpt-5-nano | $0.05 | $0.40 | Budget |
| gpt-5-mini | $0.25 | $2.00 | Low |
| gpt-4o | $2.50 | $10.00 | Standard |
| claude-opus-4-1 | $15.00 | $75.00 | Premium |
| text-embedding-3-small | $0.02 | N/A | Embedding |

Many models (especially from Gemini, Groq, Cloudflare) have `input_price: 0` and `output_price: 0`, indicating free tier or promotional pricing.

**Sources:** [models.yaml:9-10, 23-24, 44-45, 192-193, 69]()

## Complete Model Definition Examples

### Full Chat Model with All Features

[models.yaml:140-163]() shows a complete definition with all optional features:

```yaml
- name: claude-sonnet-4-5-20250929
  max_input_tokens: 200000
  max_output_tokens: 8192
  require_max_tokens: true
  input_price: 3
  output_price: 15
  supports_vision: true
  supports_function_calling: true
- name: claude-sonnet-4-5-20250929:thinking
  real_name: claude-sonnet-4-5-20250929
  max_input_tokens: 200000
  max_output_tokens: 24000
  require_max_tokens: true
  input_price: 3
  output_price: 15
  supports_vision: true
  supports_function_calling: true
  patch:
    body:
      temperature: null
      top_p: null
      thinking:
        type: enabled
        budget_tokens: 16000
```

### Multi-Type Provider

[models.yaml:373-422]() shows Cohere with all three model types:

```yaml
- provider: cohere
  models:
    # Chat model
    - name: command-a-03-2025
      max_input_tokens: 262144
      max_output_tokens: 8192
      input_price: 2.5
      output_price: 10
      supports_function_calling: true
    
    # Embedding models
    - name: embed-v4.0
      type: embedding
      input_price: 0.12
      max_tokens_per_chunk: 2048
      default_chunk_size: 2000
      max_batch_size: 96
    
    # Reranker models
    - name: rerank-v3.5
      type: reranker
      max_input_tokens: 4096
```

**Sources:** [models.yaml:140-163, 373-422]()

## Schema Summary

```mermaid
graph TB
    subgraph "models.yaml Schema"
        Root["Root: Array<ProviderBlock>"]
    end
    
    subgraph "ProviderBlock Schema"
        ProviderName["provider: string"]
        ModelsList["models: Array<ModelDefinition>"]
    end
    
    subgraph "ModelDefinition Schema (Chat)"
        ChatFields["name: string<br/>max_input_tokens?: int<br/>max_output_tokens?: int<br/>input_price?: float<br/>output_price?: float<br/>supports_vision?: bool<br/>supports_function_calling?: bool<br/>require_max_tokens?: bool<br/>real_name?: string<br/>patch?: PatchConfig"]
    end
    
    subgraph "ModelDefinition Schema (Embedding)"
        EmbedFields["name: string<br/>type: 'embedding'<br/>input_price?: float<br/>max_tokens_per_chunk?: int<br/>default_chunk_size?: int<br/>max_batch_size?: int"]
    end
    
    subgraph "ModelDefinition Schema (Reranker)"
        RerankFields["name: string<br/>type: 'reranker'<br/>max_input_tokens?: int<br/>input_price?: float"]
    end
    
    subgraph "PatchConfig Schema"
        PatchFields["body?: object<br/>headers?: object"]
    end
    
    Root --> ProviderName
    Root --> ModelsList
    
    ModelsList --> ChatFields
    ModelsList --> EmbedFields
    ModelsList --> RerankFields
    
    ChatFields -.-> PatchFields
```

**Legend:**
- `?` suffix indicates optional field
- `string`, `int`, `float`, `bool` indicate primitive types
- `object` indicates nested structure
- No `type` field defaults to chat/completion model

**Sources:** [models.yaml:1-1909]()

---

# Page: Provider Integration Patterns

# Provider Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Argcfile.sh](Argcfile.sh)
- [models.yaml](models.yaml)
- [src/client/mod.rs](src/client/mod.rs)

</details>



## Purpose and Scope

This document explains the two architectural patterns used to integrate AI providers into aichat: **provider-specific clients** and **OpenAI-compatible providers**. It details how the `register_client!` macro system works to unify these patterns, and how the `models.yaml` configuration file defines provider-specific behavior through the request patching system. For details on model definitions and properties, see [models.yaml Structure and Model Types](#4.1). For information on client trait methods and request handling, see [Client Trait and Request Pipeline](#7.1).

---

## Two Integration Patterns

The codebase supports 25+ AI providers through two distinct integration patterns:

### Pattern 1: Provider-Specific Clients

Seven providers have dedicated client implementations due to their unique API structures:

| Provider | Client Type | Reason for Custom Implementation |
|----------|-------------|----------------------------------|
| `openai` | `OpenAIClient` | Reference implementation, native OpenAI API |
| `gemini` | `GeminiClient` | Unique Google API structure with `contents` and `parts` |
| `claude` | `ClaudeClient` | Anthropic-specific message format and headers |
| `cohere` | `CohereClient` | Cohere v2 API differences |
| `azure-openai` | `AzureOpenAIClient` | Azure-specific authentication and URL structure |
| `vertexai` | `VertexAIClient` | GCP authentication and regional endpoints |
| `bedrock` | `BedrockClient` | AWS SigV4 signing and streaming format |

These clients each implement the `Client` trait independently with provider-specific request building and response parsing logic.

### Pattern 2: OpenAI-Compatible Providers

Eighteen providers share a single `OpenAICompatibleClient` implementation because they expose OpenAI-compatible APIs:

```
ai21, cloudflare, deepinfra, deepseek, ernie, github, groq, 
hunyuan, minimax, mistral, moonshot, openrouter, perplexity, 
qianwen, xai, zhipuai, jina, voyageai
```

This pattern leverages API standardization: these providers accept OpenAI-formatted requests and return OpenAI-formatted responses, requiring only different base URLs and authentication.

**Sources:** [src/client/mod.rs:36-62]()

---

## Architecture: Provider Registration System

```mermaid
graph TB
    subgraph "Registration Layer"
        Macro["register_client! Macro<br/>(src/client/macros.rs)"]
        Invocation["Macro Invocation<br/>(src/client/mod.rs:15-34)"]
    end
    
    subgraph "Provider Definitions"
        OpenAI["openai<br/>OpenAIConfig<br/>OpenAIClient"]
        Gemini["gemini<br/>GeminiConfig<br/>GeminiClient"]
        Claude["claude<br/>ClaudeConfig<br/>ClaudeClient"]
        Compatible["openai-compatible<br/>OpenAICompatibleConfig<br/>OpenAICompatibleClient"]
        Others["+ 3 more providers"]
    end
    
    subgraph "Generated Code"
        InitClient["init_client function"]
        ListModels["list_models function"]
        ConfigEnum["ClientConfig enum"]
        
        InitClient --> ClientInstances["Client trait objects"]
        ListModels --> ModelLists["Model listings per provider"]
    end
    
    subgraph "Runtime Lookup"
        ProviderMap["OPENAI_COMPATIBLE_PROVIDERS<br/>Array of (name, base_url)"]
        ModelsYAML["models.yaml<br/>Provider blocks"]
    end
    
    Invocation --> Macro
    
    Macro --> OpenAI
    Macro --> Gemini
    Macro --> Claude
    Macro --> Compatible
    Macro --> Others
    
    OpenAI --> InitClient
    Gemini --> InitClient
    Claude --> InitClient
    Compatible --> InitClient
    
    Compatible -.->|"Uses"| ProviderMap
    InitClient -.->|"Reads"| ModelsYAML
    
    style Macro fill:#f9f,stroke:#333,stroke-width:2px
    style Compatible fill:#9f9,stroke:#333,stroke-width:2px
```

**Diagram: Provider Registration and Dispatching Architecture**

The system uses a macro-based registration pattern that generates provider-specific dispatching code at compile time. The `register_client!` macro takes provider tuples and generates unified initialization and listing functions.

**Sources:** [src/client/mod.rs:15-34](), [src/client/mod.rs:36-62]()

---

## The register_client! Macro System

### Macro Invocation Pattern

The macro is invoked with a list of provider tuples, each containing four elements:

```
register_client!(
    (module_name, "provider-string", ConfigType, ClientType),
    ...
);
```

[src/client/mod.rs:15-34]() shows the actual invocation:

```rust
register_client!(
    (openai, "openai", OpenAIConfig, OpenAIClient),
    (openai_compatible, "openai-compatible", OpenAICompatibleConfig, OpenAICompatibleClient),
    (gemini, "gemini", GeminiConfig, GeminiClient),
    (claude, "claude", ClaudeConfig, ClaudeClient),
    (cohere, "cohere", CohereConfig, CohereClient),
    (azure_openai, "azure-openai", AzureOpenAIConfig, AzureOpenAIClient),
    (vertexai, "vertexai", VertexAIConfig, VertexAIClient),
    (bedrock, "bedrock", BedrockConfig, BedrockClient),
);
```

### Macro Components

| Component | Type | Purpose |
|-----------|------|---------|
| `module_name` | Identifier | Rust module containing the client implementation |
| `"provider-string"` | String literal | User-facing provider name in `models.yaml` |
| `ConfigType` | Type | Configuration struct (API keys, base URLs, etc.) |
| `ClientType` | Type | Client implementation struct |

### Generated Code

The macro generates:

1. **`ClientConfig` enum** - Unified configuration type containing all provider configs
2. **`init_client()` function** - Pattern matches on provider name and instantiates the appropriate client
3. **`list_models()` function** - Returns available models for a given provider
4. **Provider-specific initialization logic** - Handles config loading and client construction

**Sources:** [src/client/mod.rs:4-5](), [src/client/mod.rs:15-34]()

---

## OpenAI-Compatible Provider Array

The `OPENAI_COMPATIBLE_PROVIDERS` constant defines the 18 providers using the OpenAI-compatible pattern:

```rust
pub const OPENAI_COMPATIBLE_PROVIDERS: [(&str, &str); 18] = [
    ("ai21", "https://api.ai21.com/studio/v1"),
    ("cloudflare", "https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1"),
    ("deepinfra", "https://api.deepinfra.com/v1/openai"),
    // ... 15 more entries
];
```

Each entry contains:
- **Provider name**: Matches the `provider` field in `models.yaml`
- **Base URL**: API endpoint, with optional template variables (e.g., `{ACCOUNT_ID}`)

The `OpenAICompatibleClient` uses this array to look up base URLs at runtime. Template variables are resolved from environment variables.

**Sources:** [src/client/mod.rs:36-62]()

---

## Provider Configuration in models.yaml

```mermaid
graph LR
    subgraph "models.yaml Structure"
        Provider["provider: openai"]
        Models["models: []"]
        
        Provider --> Models
    end
    
    subgraph "Model Definition"
        Name["name: gpt-4o"]
        Tokens["max_input_tokens: 128000"]
        Price["input_price: 2.5"]
        Features["supports_vision: true<br/>supports_function_calling: true"]
        Patch["patch:<br/>  body:<br/>    temperature: null"]
        
        Models --> Name
        Models --> Tokens
        Models --> Price
        Models --> Features
        Models --> Patch
    end
    
    subgraph "Request Processing"
        RequestBuilder["RequestData builder"]
        PatchSystem["patch_request()<br/>(per-provider patching)"]
        FinalRequest["Final HTTP request"]
        
        Patch --> PatchSystem
        RequestBuilder --> PatchSystem
        PatchSystem --> FinalRequest
    end
    
    style Patch fill:#ff9,stroke:#333,stroke-width:2px
```

**Diagram: models.yaml Configuration Flow to Request Patching**

### Provider Block Structure

Each provider in `models.yaml` follows this structure:

```yaml
- provider: <provider_name>
  models:
    - name: <model_name>
      max_input_tokens: <int>
      max_output_tokens: <int>
      input_price: <float>
      output_price: <float>
      supports_vision: <bool>
      supports_function_calling: <bool>
      type: <chat|embedding|reranker>  # optional, defaults to chat
      patch:                            # optional
        body:
          <field>: <value>
```

**Sources:** [models.yaml:1-290]()

### Request Patching System

The `patch` field enables model-specific request body modifications without changing client code. This is crucial for:

1. **Special modes** - Claude's `:thinking` variants ([models.yaml:148-163]())
2. **Parameter overrides** - Disabling temperature for reasoning models
3. **Provider-specific fields** - Adding custom request parameters

#### Example: Claude Thinking Mode

[models.yaml:157-163]() shows how `:thinking` models patch requests:

```yaml
- name: claude-sonnet-4-5-20250929:thinking
  real_name: claude-sonnet-4-5-20250929
  patch:
    body:
      temperature: null
      top_p: null
      thinking:
        type: enabled
        budget_tokens: 16000
```

This configuration:
- Uses `real_name` to map variant to base model
- Nullifies `temperature` and `top_p` (required by Claude's API)
- Adds `thinking` object with budget allocation

#### Example: Bedrock Thinking Mode

[models.yaml:750-758]() shows AWS Bedrock's different structure:

```yaml
patch:
  body:
    inferenceConfig:
      temperature: null
      topP: null
    additionalModelRequestFields:
      thinking:
        type: enabled
        budget_tokens: 16000
```

Bedrock requires nested configuration paths, demonstrating how the patch system handles provider-specific API differences.

**Sources:** [models.yaml:148-163](), [models.yaml:750-758](), [models.yaml:582-588]()

---

## Provider Testing Framework

```mermaid
graph TB
    subgraph "Argcfile.sh Test Commands"
        TestClients["test-clients<br/>argc test-clients &lt;providers&gt;"]
        Chat["chat<br/>argc chat &lt;provider&gt;:&lt;model&gt;"]
        Models["models<br/>argc models &lt;provider&gt;"]
    end
    
    subgraph "Provider-Specific Tests"
        ChatOpenAI["chat-openai-compatible"]
        ChatGemini["chat-gemini"]
        ChatClaude["chat-claude"]
        ChatCohere["chat-cohere"]
        ChatVertexAI["chat-vertexai"]
        ModelsGemini["models-gemini"]
        ModelsClaude["models-claude"]
        ModelsCohere["models-cohere"]
    end
    
    subgraph "Test Execution"
        BuildBody["_build_body<br/>Constructs request JSON"]
        Wrapper["_wrapper<br/>curl execution"]
        APICall["HTTP API calls"]
    end
    
    TestClients --> Chat
    Chat --> ChatOpenAI
    Chat --> ChatGemini
    Chat --> ChatClaude
    
    Models --> ModelsGemini
    Models --> ModelsClaude
    Models --> ModelsCohere
    
    ChatOpenAI --> BuildBody
    ChatGemini --> BuildBody
    ChatClaude --> BuildBody
    
    BuildBody --> Wrapper
    Wrapper --> APICall
    
    style TestClients fill:#f9f,stroke:#333,stroke-width:2px
    style BuildBody fill:#9f9,stroke:#333,stroke-width:2px
```

**Diagram: Testing Framework Architecture**

The `Argcfile.sh` script provides comprehensive testing utilities for validating provider integrations. It serves as both documentation and validation for API compatibility.

### Test Command Categories

| Command | Purpose | Example |
|---------|---------|---------|
| `test-clients` | Test multiple providers | `argc test-clients openai gemini claude` |
| `chat` | Interactive provider testing | `argc chat openai:gpt-4o "test prompt"` |
| `models` | List available models | `argc models --name-only gemini` |
| `chat-<provider>` | Provider-specific tests | `argc chat-gemini -m gemini-2.5-flash` |
| `models-<provider>` | Provider model listings | `argc models-claude --name-only` |

### OpenAI-Compatible Provider Detection

[Argcfile.sh:95-100]() shows the automatic pattern detection:

```bash
for provider_config in "${OPENAI_COMPATIBLE_PROVIDERS[@]}"; do
    if [[ "$argc_provider" == "${provider_config%%,*}" ]]; then
        _retrieve_api_base
        break
    fi
done
```

If a provider is in `OPENAI_COMPATIBLE_PROVIDERS`, it uses the generic OpenAI-compatible test path. Otherwise, it dispatches to provider-specific test functions.

### Request Body Construction

[Argcfile.sh:384-443]() implements `_build_body()` which generates provider-specific JSON payloads:

```bash
_build_body() {
    kind="$1"
    case "$kind" in
    openai|cohere)
        echo '{"model": "'$argc_model'", "messages": [...], "stream": '$stream'}'
        ;;
    claude)
        echo '{"model": "'$argc_model'", "messages": [...], "max_tokens": 4096, "stream": '$stream'}'
        ;;
    gemini|vertexai)
        echo '{"contents": [{"role": "user", "parts": [...]}], ...}'
        ;;
    esac
}
```

This mirrors the actual request structure differences that provider-specific clients handle.

**Sources:** [Argcfile.sh:58-67](), [Argcfile.sh:84-120](), [Argcfile.sh:122-161](), [Argcfile.sh:384-443]()

---

## Integration Pattern Decision Tree

```mermaid
graph TD
    Start["New Provider Integration"]
    
    CheckAPI{"Does provider expose<br/>OpenAI-compatible API?"}
    
    CheckAuth{"Standard Bearer token<br/>authentication?"}
    
    CheckFormat{"Request/response format<br/>identical to OpenAI?"}
    
    UseCompatible["Use OpenAI-Compatible Pattern<br/>1. Add to OPENAI_COMPATIBLE_PROVIDERS<br/>2. Add models to models.yaml<br/>3. Document API key env var"]
    
    CustomClient["Create Provider-Specific Client<br/>1. Implement Client trait<br/>2. Create Config struct<br/>3. Add to register_client! macro<br/>4. Add models to models.yaml"]
    
    UsePatch["Use Patch System<br/>Add 'patch' blocks in models.yaml<br/>for request customization"]
    
    Start --> CheckAPI
    
    CheckAPI -->|"Yes"| CheckAuth
    CheckAPI -->|"No"| CustomClient
    
    CheckAuth -->|"Yes"| CheckFormat
    CheckAuth -->|"No"| CustomClient
    
    CheckFormat -->|"Yes, with minor differences"| UsePatch
    CheckFormat -->|"Yes, identical"| UseCompatible
    CheckFormat -->|"No"| CustomClient
    
    UsePatch --> UseCompatible
```

**Diagram: Provider Integration Pattern Selection Process**

When integrating a new provider, this decision tree determines which pattern to use:

1. **OpenAI-compatible API?** - If yes, proceed to authentication check
2. **Standard auth?** - Bearer tokens in `Authorization` header
3. **Format identical?** - If minor differences exist, use patching; if major differences, create custom client

Most providers (18/25) use the OpenAI-compatible pattern, demonstrating the effectiveness of API standardization in the industry.

**Sources:** [src/client/mod.rs:15-34](), [src/client/mod.rs:36-62](), [models.yaml:1-1909]()

---

## Summary Table: All Providers

| Provider | Pattern | Client Implementation | Base URL | Authentication |
|----------|---------|----------------------|----------|----------------|
| openai | Specific | `OpenAIClient` | api.openai.com | Bearer token |
| gemini | Specific | `GeminiClient` | generativelanguage.googleapis.com | API key param |
| claude | Specific | `ClaudeClient` | api.anthropic.com | x-api-key header |
| cohere | Specific | `CohereClient` | api.cohere.ai | Bearer token |
| azure-openai | Specific | `AzureOpenAIClient` | User-defined | api-key header |
| vertexai | Specific | `VertexAIClient` | {region}-aiplatform.googleapis.com | OAuth token |
| bedrock | Specific | `BedrockClient` | bedrock-runtime.{region}.amazonaws.com | AWS SigV4 |
| ai21 | Compatible | `OpenAICompatibleClient` | api.ai21.com | Bearer token |
| cloudflare | Compatible | `OpenAICompatibleClient` | api.cloudflare.com | Bearer token |
| deepinfra | Compatible | `OpenAICompatibleClient` | api.deepinfra.com | Bearer token |
| deepseek | Compatible | `OpenAICompatibleClient` | api.deepseek.com | Bearer token |
| ernie | Compatible | `OpenAICompatibleClient` | qianfan.baidubce.com | Bearer token |
| github | Compatible | `OpenAICompatibleClient` | models.inference.ai.azure.com | Bearer token |
| groq | Compatible | `OpenAICompatibleClient` | api.groq.com | Bearer token |
| hunyuan | Compatible | `OpenAICompatibleClient` | api.hunyuan.cloud.tencent.com | Bearer token |
| minimax | Compatible | `OpenAICompatibleClient` | api.minimax.chat | Bearer token |
| mistral | Compatible | `OpenAICompatibleClient` | api.mistral.ai | Bearer token |
| moonshot | Compatible | `OpenAICompatibleClient` | api.moonshot.cn | Bearer token |
| openrouter | Compatible | `OpenAICompatibleClient` | openrouter.ai | Bearer token |
| perplexity | Compatible | `OpenAICompatibleClient` | api.perplexity.ai | Bearer token |
| qianwen | Compatible | `OpenAICompatibleClient` | dashscope.aliyuncs.com | Bearer token |
| xai | Compatible | `OpenAICompatibleClient` | api.x.ai | Bearer token |
| zhipuai | Compatible | `OpenAICompatibleClient` | open.bigmodel.cn | Bearer token |
| jina | Compatible | `OpenAICompatibleClient` | api.jina.ai | Bearer token |
| voyageai | Compatible | `OpenAICompatibleClient` | api.voyageai.com | Bearer token |

**Sources:** [src/client/mod.rs:15-62](), [models.yaml:1-1909]()

---

# Page: Provider CLI Testing Framework

# Provider CLI Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Argcfile.sh](Argcfile.sh)
- [models.yaml](models.yaml)

</details>



This page documents the Provider CLI Testing Framework, a Bash-based testing tool for interacting with AI providers during development and testing. The framework is implemented in `Argcfile.sh` and provides command-line utilities for testing provider integrations, function calling, and model listings.

**Purpose**: This framework serves as a development aid for testing provider API interactions without needing to run the full AIChat application. It allows developers to quickly test API requests, verify provider compatibility, and debug integration issues.

**Scope**: This page covers the Argcfile.sh testing script only. For production provider implementations, see [LLM Client System](#5). For model catalog configuration, see [Model Catalog and Provider Registry](#4).

## Overview

The testing framework uses [argc](https://github.com/sigoden/argc), a Bash argument parser, to provide structured commands for:
- Testing provider API integrations
- Verifying function calling support
- Listing available models
- Testing streaming and non-streaming responses
- Validating configuration initialization

**Architecture**

```mermaid
graph TB
    ArgcFile["Argcfile.sh<br/>Bash Script"]
    
    subgraph "Test Commands"
        TestInit["test-init-config<br/>Config initialization"]
        TestNoConfig["test-no-config<br/>Environment-only mode"]
        TestFunc["test-function-calling<br/>Tool calling tests"]
        TestClients["test-clients<br/>Multi-client tests"]
        TestServer["test-server<br/>Proxy server tests"]
    end
    
    subgraph "Chat Commands"
        ChatGeneric["chat<br/>Universal chat interface"]
        ChatOpenAI["chat-openai-compatible<br/>OpenAI API format"]
        ChatAzure["chat-azure-openai<br/>Azure endpoints"]
        ChatGemini["chat-gemini<br/>Gemini API"]
        ChatClaude["chat-claude<br/>Claude API"]
        ChatCohere["chat-cohere<br/>Cohere API"]
        ChatVertexAI["chat-vertexai<br/>Vertex AI"]
    end
    
    subgraph "Model Listing"
        ModelsGeneric["models<br/>Universal listing"]
        ModelsOpenAI["models-openai-compatible"]
        ModelsGemini["models-gemini"]
        ModelsClaude["models-claude"]
        ModelsCohere["models-cohere"]
    end
    
    subgraph "OpenAI-Compatible Providers"
        ProviderList["OPENAI_COMPATIBLE_PROVIDERS<br/>17 providers"]
    end
    
    subgraph "Helper Functions"
        BuildBody["_build_body<br/>Request body builder"]
        RetrieveBase["_retrieve_api_base<br/>Base URL resolver"]
        Wrapper["_wrapper<br/>Dry-run support"]
    end
    
    ArgcFile --> TestInit
    ArgcFile --> TestNoConfig
    ArgcFile --> TestFunc
    ArgcFile --> TestClients
    ArgcFile --> TestServer
    
    ArgcFile --> ChatGeneric
    ChatGeneric --> ChatOpenAI
    ChatGeneric --> ChatAzure
    ChatGeneric --> ChatGemini
    ChatGeneric --> ChatClaude
    ChatGeneric --> ChatCohere
    ChatGeneric --> ChatVertexAI
    
    ArgcFile --> ModelsGeneric
    ModelsGeneric --> ModelsOpenAI
    ModelsGeneric --> ModelsGemini
    ModelsGeneric --> ModelsClaude
    ModelsGeneric --> ModelsCohere
    
    ArgcFile --> ProviderList
    ProviderList --> ChatOpenAI
    ProviderList --> ModelsOpenAI
    
    ChatOpenAI --> BuildBody
    ChatAzure --> BuildBody
    ChatGemini --> BuildBody
    ChatClaude --> BuildBody
    ChatCohere --> BuildBody
    ChatVertexAI --> BuildBody
    
    ChatGeneric --> RetrieveBase
    ModelsGeneric --> RetrieveBase
    
    ChatOpenAI --> Wrapper
    ChatGemini --> Wrapper
    ChatClaude --> Wrapper
```

Sources: [Argcfile.sh:1-460]()

## Test Commands

The framework provides five test commands for different testing scenarios:

### test-init-config

Tests the configuration initialization flow by creating a temporary config directory and running AIChat without a pre-existing config file.

```bash
argc test-init-config [args...]
```

**Environment Variables**:
- `AICHAT_CONFIG_DIR=tmp/test-init-config` - Temporary config directory
- Unsets `OPENAI_API_KEY` to force configuration prompt

**Use Case**: Verify that AIChat correctly initializes configuration on first run.

Sources: [Argcfile.sh:7-18]()

### test-no-config

Tests running AIChat without a configuration file, relying entirely on environment variables.

```bash
argc test-no-config [args...]
```

**Environment Variables**:
- `AICHAT_PROVIDER!` - Required provider name
- `AICHAT_CONFIG_DIR=tmp/test-provider-env` - Temporary directory

**Use Case**: Test environment variable override behavior and verify the application works without `config.yaml`.

Sources: [Argcfile.sh:20-28]()

### test-function-calling

Tests function calling (tool use) capabilities with preset scenarios.

```bash
argc test-function-calling \
    [--model MODEL] \
    [--preset weather|multi-weathers] \
    [--no-stream] \
    [text...]
```

**Options**:
- `--model`: Specific model to test (defaults to role's model)
- `--preset`: Predefined test scenario
  - `weather`: Single location weather query
  - `multi-weathers`: Multiple location query
- `--no-stream`: Disable streaming response

**Presets**:
| Preset | Test Query | Line Reference |
|--------|-----------|----------------|
| `weather` (default) | "what is the weather in London?" | [Argcfile.sh:49]() |
| `multi-weathers` | "what is the weather in London and Pairs?" | [Argcfile.sh:46]() |

**Use Case**: Verify that models correctly invoke function calls and handle tool results.

Sources: [Argcfile.sh:30-56]()

### test-clients

Tests multiple models with both streaming and non-streaming modes.

```bash
argc test-clients <model1> [model2...]
```

**Execution Flow**:
1. For each specified model:
   - Tests streaming mode: `aichat -m <model> "1 + 2 = ?"`
   - Tests non-streaming mode: `aichat -m <model> -S "1 + 2 = ?"`

**Implementation Details**:
- Iterates through `argc_clients` array
- Executes streaming test: `aichat -m "$c" 1 + 2 = ?`
- Executes non-streaming test: `aichat -m "$c" -S 1 + 2 = ?`

**Use Case**: Quick smoke test across multiple models to verify basic functionality.

Sources: [Argcfile.sh:58-67]()

### test-server

Tests the AIChat proxy server (started with `--serve` flag).

```bash
argc test-server \
    [--model MODEL] \
    [--no-stream] \
    [text...]
```

**Configuration**:
- API Base: `http://localhost:8000/v1`
- Default Model: `default`

**Use Case**: Test the HTTP API gateway functionality documented in [Server Mode and HTTP API](#6.3).

Sources: [Argcfile.sh:69-82]()

## Chat Commands

Chat commands provide direct API interaction with various providers.

### Universal Chat Interface

The `chat` command provides a unified interface that routes to provider-specific implementations.

```bash
argc chat <provider[:model]> [text...]
```

**Provider Resolution Flow**:

```mermaid
graph TD
    Input["argc chat provider:model"]
    SplitCheck{"Contains ':' ?"}
    ExtractModel["Extract model<br/>from suffix"]
    UseProvider["Use provider<br/>name only"]
    
    CheckCompatible["Check against<br/>OPENAI_COMPATIBLE_PROVIDERS"]
    IsCompatible{"Is compatible?"}
    
    ResolveBase["_retrieve_api_base<br/>Get API base URL"]
    BuildEnv["Build environment<br/>PREFIX_API_KEY"]
    ResolveModel["Resolve model:<br/>1. Explicit<br/>2. Provider config<br/>3. PREFIX_MODEL env"]
    
    CallOpenAI["chat-openai-compatible"]
    CallSpecific["chat-<provider>"]
    
    Input --> SplitCheck
    SplitCheck -->|Yes| ExtractModel
    SplitCheck -->|No| UseProvider
    
    ExtractModel --> CheckCompatible
    UseProvider --> CheckCompatible
    
    CheckCompatible --> IsCompatible
    IsCompatible -->|Yes| ResolveBase
    IsCompatible -->|No| CallSpecific
    
    ResolveBase --> BuildEnv
    BuildEnv --> ResolveModel
    ResolveModel --> CallOpenAI
```

Sources: [Argcfile.sh:84-120]()

### Provider-Specific Commands

Each provider has a dedicated chat command with custom API requirements.

| Command | Environment Variables | Default Model |
|---------|----------------------|---------------|
| `chat-openai-compatible` | `--api-base`, `--api-key`, `--model` | Required parameters |
| `chat-azure-openai` | `--api-url`, `--api-key`, `--model` | Required parameters |
| `chat-gemini` | `GEMINI_API_KEY` | `gemini-1.5-pro-latest` |
| `chat-claude` | `CLAUDE_API_KEY` | `claude-3-haiku-20240307` |
| `chat-cohere` | `COHERE_API_KEY` | `command-r-08-2024` |
| `chat-vertexai` | `VERTEXAI_PROJECT_ID`, `VERTEXAI_LOCATION`, `gcloud` | `gemini-1.5-flash-002` |

**Example: Chat with Gemini**

```bash
export GEMINI_API_KEY="your-key"
argc chat-gemini --model gemini-2.0-flash "Explain quantum computing"
```

Sources: [Argcfile.sh:163-307]()

### Request Body Building

The `_build_body` function at [Argcfile.sh:384-443]() generates provider-specific JSON request bodies based on API requirements.

**Function Signature and Behavior**:

```mermaid
graph TB
    BuildBody["_build_body(kind, [args...])"]
    CheckArgs{"argc count == 1?"}
    
    FromFile["Read from file:<br/>BODY_FILE or<br/>tmp/body/<kind>.json"]
    SedReplace["sed substitution:<br/>Replace model & stream"]
    
    FromArgs["Build from CLI args"]
    SwitchKind{"kind value?"}
    
    OpenAICase["'openai' | 'cohere'<br/>Line 399-408"]
    ClaudeCase["'claude'<br/>Line 410-422"]
    GeminiCase["'gemini' | 'vertexai'<br/>Line 424-436"]
    DieCase["Error: unsupported"]
    
    Output["JSON string output"]
    
    BuildBody --> CheckArgs
    CheckArgs -->|"Yes"| FromFile
    CheckArgs -->|"No"| FromArgs
    
    FromFile --> SedReplace
    SedReplace --> Output
    
    FromArgs --> SwitchKind
    SwitchKind --> OpenAICase
    SwitchKind --> ClaudeCase
    SwitchKind --> GeminiCase
    SwitchKind --> DieCase
    
    OpenAICase --> Output
    ClaudeCase --> Output
    GeminiCase --> Output
```

**Body Structure by Provider**:

| Provider Kind | Required Fields | Max Tokens Field | Safety Settings |
|--------------|----------------|------------------|-----------------|
| `openai`, `cohere` | `model`, `messages[]`, `stream` | No | No |
| `claude` | `model`, `messages[]`, `stream`, `max_tokens: 4096` | Yes (4096) | No |
| `gemini`, `vertexai` | `contents[]`, `safetySettings[]` | No | Yes (BLOCK_ONLY_HIGH) |

**File-Based Bodies**: When invoked with a single argument, reads from `${BODY_FILE:-"tmp/body/$1.json"}` and performs variable substitution for `model` and `stream` parameters using `sed` at [Argcfile.sh:389-393]().

Sources: [Argcfile.sh:384-443]()

## OpenAI-Compatible Providers

The framework maintains a registry of 17 providers that implement the OpenAI API specification through the `OPENAI_COMPATIBLE_PROVIDERS` array.

### Provider Registry

The `OPENAI_COMPATIBLE_PROVIDERS` array (defined in `_argc_before` function at [Argcfile.sh:310-328]()) contains provider configurations in CSV format:

```
provider_name,default_model,api_base_url
```

**Provider List**:

| Provider | Default Model | API Base URL |
|----------|--------------|-------------|
| `openai` | `gpt-4o-mini` | `https://api.openai.com/v1` |
| `ai21` | `jamba-1.5-mini` | `https://api.ai21.com/studio/v1` |
| `cloudflare` | `@cf/meta/llama-3.1-8b-instruct` | `https://api.cloudflare.com/client/v4/accounts/${CLOUDFLARE_ACCOUNT_ID}/ai/v1` |
| `deepinfra` | `meta-llama/Meta-Llama-3.1-8B-Instruct` | `https://api.deepinfra.com/v1/openai` |
| `deepseek` | `deepseek-chat` | `https://api.deepseek.com` |
| `ernie` | `ernie-4.0-turbo-8k-latest` | `https://qianfan.baidubce.com/v2` |
| `github` | `gpt-4o-mini` | `https://models.inference.ai.azure.com` |
| `groq` | `llama-3.1-8b-instant` | `https://api.groq.com/openai/v1` |
| `hunyuan` | `hunyuan-large` | `https://api.hunyuan.cloud.tencent.com/v1` |
| `minimax` | `MiniMax-Text-01` | `https://api.minimax.chat/v1` |
| `mistral` | `mistral-small-latest` | `https://api.mistral.ai/v1` |
| `moonshot` | `moonshot-v1-8k` | `https://api.moonshot.cn/v1` |
| `openrouter` | `openai/gpt-4o-mini` | `https://openrouter.ai/api/v1` |
| `perplexity` | `llama-3.1-8b-instruct` | `https://api.perplexity.ai` |
| `qianwen` | `qwen-turbo-latest` | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| `xai` | `grok-beta` | `https://api.x.ai/v1` |
| `zhipuai` | `glm-4-0520` | `https://open.bigmodel.cn/api/paas/v4` |

Total: **17 providers**

**API Key Convention**: Each provider expects an API key in an environment variable named `<PROVIDER>_API_KEY` (uppercase).

Sources: [Argcfile.sh:310-328]()

### Provider Resolution

The `_retrieve_api_base` function resolves API base URLs:

```mermaid
graph TD
    Start["_retrieve_api_base()"]
    ExtractBase["Extract from<br/>provider_config"]
    CheckEmpty{"api_base<br/>empty?"}
    
    BuildKey["Build key:<br/>PROVIDER_API_BASE"]
    ReadEnv["Read from<br/>environment"]
    CheckEnvEmpty{"env value<br/>empty?"}
    
    Die["Error: miss api_base"]
    Success["Return api_base"]
    
    Start --> ExtractBase
    ExtractBase --> CheckEmpty
    CheckEmpty -->|No| Success
    CheckEmpty -->|Yes| BuildKey
    BuildKey --> ReadEnv
    ReadEnv --> CheckEnvEmpty
    CheckEnvEmpty -->|No| Success
    CheckEnvEmpty -->|Yes| Die
```

**Priority**:
1. Provider config third field (hardcoded URL)
2. `<PROVIDER>_API_BASE` environment variable

Sources: [Argcfile.sh:349-358]()

## Model Listing Commands

Model listing commands query provider APIs to retrieve available models.

### Universal Models Command

```bash
argc models [--name-only] <provider>
```

**Options**:
- `--name-only`: Output only model IDs (no full metadata)

**Resolution Logic**:

```mermaid
graph TD
    Input["argc models provider"]
    CheckCompatible["Check against<br/>OPENAI_COMPATIBLE_PROVIDERS"]
    IsCompatible{"Compatible?"}
    
    CallOpenAI["Call OpenAI-compatible<br/>models endpoint"]
    BuildJQ["Build jq filter<br/>based on provider"]
    
    CheckCustom["Check for<br/>models-<provider> function"]
    HasCustom{"Function<br/>exists?"}
    
    CallCustom["Call custom<br/>models function"]
    Error["Error: no models API"]
    
    Output["Output model list"]
    
    Input --> CheckCompatible
    CheckCompatible --> IsCompatible
    IsCompatible -->|Yes| CallOpenAI
    CallOpenAI --> BuildJQ
    BuildJQ --> Output
    
    IsCompatible -->|No| CheckCustom
    CheckCustom --> HasCustom
    HasCustom -->|Yes| CallCustom
    HasCustom -->|No| Error
    CallCustom --> Output
```

Sources: [Argcfile.sh:122-161]()

### Provider-Specific Endpoints

Different providers use different response structures:

| Provider | Endpoint | JQ Filter (name-only) |
|----------|----------|----------------------|
| OpenAI-compatible | `/v1/models` | `.data[].id` |
| Cloudflare | `/client/v4/accounts/{id}/ai/models/search` | `.result[].name` |
| GitHub | `/models` | `.[].name` |
| Gemini | `/v1beta/models?key={key}` | `.models[].name` |
| Claude | `/v1/models` | `.data[].id` |
| Cohere | `/v1/models` | `.models[].name` |

Sources: [Argcfile.sh:177-230](), [Argcfile.sh:249-286](), [Argcfile.sh:336-347]()

## Development Utilities

### Dry Run Mode

The `_wrapper` function supports dry-run mode for debugging:

```bash
export DRY_RUN=true
argc chat-gemini "test message"
# Outputs: curl -i https://... (without executing)
```

**Implementation**:
```bash
_wrapper() {
    if [[ "$DRY_RUN" == "true" ]] || [[ "$DRY_RUN" == "1" ]]; then
        echo "$@" >&2
    else
        "$@"
    fi
}
```

Sources: [Argcfile.sh:445-451]()

### Shell Completion Functions

The framework provides argc-compatible shell completion functions for interactive command-line usage:

| Function Name | Return Values | Implementation | Purpose |
|--------------|---------------|----------------|---------|
| `_choice_model` | Output of `aichat --list-models` | [Argcfile.sh:360-362]() | Model name completion |
| `_choice_provider_model` | Combined provider and model list | [Argcfile.sh:364-367]() | Provider:model syntax completion |
| `_choice_provider` | All providers (clients + compatible) | [Argcfile.sh:369-372]() | Provider name completion |
| `_choice_client` | `gemini claude cohere azure-openai vertexai bedrock` | [Argcfile.sh:374-376]() | First-party client names |
| `_choice_openai_compatible_provider` | Extracted from `OPENAI_COMPATIBLE_PROVIDERS` | [Argcfile.sh:378-382]() | Compatible provider names |

**Implementation Pattern**:

```mermaid
graph TB
    ChoiceFunc["_choice_* functions"]
    
    ChoiceModel["_choice_model<br/>Line 360-362"]
    CallAichat["aichat --list-models"]
    
    ChoiceProviderModel["_choice_provider_model<br/>Line 364-367"]
    CallProvider["_choice_provider"]
    CallModel["_choice_model"]
    
    ChoiceProvider["_choice_provider<br/>Line 369-372"]
    CallClient["_choice_client"]
    CallCompatible["_choice_openai_<br/>compatible_provider"]
    
    ChoiceClient["_choice_client<br/>Line 374-376"]
    PrintfClients["printf with<br/>hardcoded list"]
    
    ChoiceCompatible["_choice_openai_<br/>compatible_provider<br/>Line 378-382"]
    IterateProviders["Iterate OPENAI_<br/>COMPATIBLE_PROVIDERS"]
    ExtractNames["Extract first field<br/>before comma"]
    
    ChoiceFunc --> ChoiceModel
    ChoiceFunc --> ChoiceProviderModel
    ChoiceFunc --> ChoiceProvider
    ChoiceFunc --> ChoiceClient
    ChoiceFunc --> ChoiceCompatible
    
    ChoiceModel --> CallAichat
    
    ChoiceProviderModel --> CallProvider
    ChoiceProviderModel --> CallModel
    
    ChoiceProvider --> CallClient
    ChoiceProvider --> CallCompatible
    
    ChoiceClient --> PrintfClients
    
    ChoiceCompatible --> IterateProviders
    IterateProviders --> ExtractNames
```

**Note on Client Coverage**: The `_choice_client` function returns `gemini claude cohere azure-openai vertexai bedrock`, representing providers with dedicated `chat-<provider>` command implementations. While `bedrock` appears in the choice list, it refers to the AWS Bedrock provider implemented in the main AIChat client system at [src/client/bedrock.rs]() rather than a standalone bash command.

Sources: [Argcfile.sh:360-382]()

## Integration with Model Catalog

The testing framework works alongside the `models.yaml` catalog documented in [Model Catalog and Provider Registry](#4).

**Relationship**:

```mermaid
graph LR
    ModelsYAML["models.yaml<br/>Production catalog"]
    ArgcFile["Argcfile.sh<br/>Testing framework"]
    
    Providers["Provider implementations<br/>src/client/"]
    
    ModelsYAML -.->|"Defines capabilities"| Providers
    ArgcFile -.->|"Tests directly"| Providers
    
    ArgcFile -->|"Validates"| ModelsYAML
```

**Use Case**: Before adding a new provider to `models.yaml`, use Argcfile.sh to verify API compatibility:

```bash
# Test basic connectivity
argc chat <provider> "test message"

# List available models
argc models <provider> --name-only

# Test streaming
argc chat <provider> "longer test" 

# Test non-streaming
argc chat <provider> -S "test"
```

Sources: [models.yaml:1-2225](), [Argcfile.sh:1-460]()

## Usage Examples

### Testing a New Provider

```bash
# 1. Set API key
export NEWPROVIDER_API_KEY="sk-..."

# 2. Test basic chat
argc chat newprovider "Hello, world!"

# 3. List models
argc models newprovider --name-only

# 4. Test specific model
argc chat newprovider:specific-model-id "Complex query"

# 5. Test non-streaming
argc chat newprovider -S "Simple query"
```

### Debugging Provider Integration

```bash
# Enable dry-run to see exact API call
export DRY_RUN=true
argc chat-openai-compatible \
    --api-base "https://api.example.com/v1" \
    --api-key "test-key" \
    --model "test-model" \
    "What is the weather?"

# Output shows exact curl command
```

### Testing Function Calling

```bash
# Test with default weather scenario
argc test-function-calling

# Test with specific model
argc test-function-calling --model openai:gpt-4o

# Test multi-location scenario
argc test-function-calling --preset multi-weathers

# Test with custom query
argc test-function-calling "Get the weather in Tokyo and Sydney"
```

Sources: [Argcfile.sh:30-56](), [Argcfile.sh:84-120](), [Argcfile.sh:163-175]()

---

# Page: Operational Modes

# Operational Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



## Purpose and Scope

AIChat operates in three distinct execution modes that determine how the application processes user input and delivers AI responses. This page provides a comprehensive overview of the mode selection logic, execution flows, and key differences between:

- **CMD Mode**: One-shot command execution with optional shell integration
- **REPL Mode**: Interactive chat sessions with persistent state
- **Server Mode**: HTTP API server exposing OpenAI-compatible endpoints

For detailed documentation of REPL-specific features, see [Interactive REPL Mode](#5.2). For server endpoints and API specifications, see [Server Mode and HTTP API](#5.3). For command-line argument handling, see [Command Line (CMD) Mode](#5.1).

## Mode Determination Logic

The application determines its operational mode during startup based on CLI arguments. The selection occurs before configuration initialization and is immutable for the lifetime of the process.

```mermaid
graph TD
    Start["main() entry<br/>[src/main.rs:35]()"]
    ParseCLI["Cli::parse()<br/>[src/main.rs:37]()"]
    CheckServe{"cli.serve<br/>is Some?"}
    CheckText{"text is None &&<br/>cli.file.is_empty()?"}
    ServeMode["WorkingMode::Serve"]
    ReplMode["WorkingMode::Repl"]
    CmdMode["WorkingMode::Cmd"]
    InitConfig["Config::init(working_mode)<br/>[src/main.rs:55]()"]
    
    Start --> ParseCLI
    ParseCLI --> CheckServe
    CheckServe -->|Yes| ServeMode
    CheckServe -->|No| CheckText
    CheckText -->|Yes| ReplMode
    CheckText -->|No| CmdMode
    ServeMode --> InitConfig
    ReplMode --> InitConfig
    CmdMode --> InitConfig
    
    style ServeMode fill:#e8f4f8
    style ReplMode fill:#fff4e6
    style CmdMode fill:#f0f0f0
```

**Mode Selection Decision Tree**

| Condition | Mode | Rationale |
|-----------|------|-----------|
| `--serve` flag present | Server | User explicitly requests HTTP server |
| No text input AND no files | REPL | Interactive session for exploration |
| Text or files provided | CMD | Direct execution with immediate output |

The mode determination logic is implemented at [src/main.rs:39-45]():

```rust
let working_mode = if cli.serve.is_some() {
    WorkingMode::Serve
} else if text.is_none() && cli.file.is_empty() {
    WorkingMode::Repl
} else {
    WorkingMode::Cmd
};
```

**Sources:** [src/main.rs:39-45](), [src/config/mod.rs]() (WorkingMode enum)

## Execution Flow Comparison

The three modes exhibit fundamentally different execution patterns:

```mermaid
graph TB
    subgraph CMD["CMD Mode Execution"]
        CMD_Start["CLI arguments"]
        CMD_Config["GlobalConfig creation"]
        CMD_Input["Input::from_files_with_spinner<br/>[src/main.rs:182]()"]
        CMD_Embed["input.use_embeddings()<br/>[src/main.rs:183]()"]
        CMD_Direct["start_directive()<br/>[src/main.rs:184]()"]
        CMD_Client["create_client()"]
        CMD_API["call_chat_completions"]
        CMD_Exit["exit_session() & Exit"]
        
        CMD_Start --> CMD_Config
        CMD_Config --> CMD_Input
        CMD_Input --> CMD_Embed
        CMD_Embed --> CMD_Direct
        CMD_Direct --> CMD_Client
        CMD_Client --> CMD_API
        CMD_API --> CMD_Exit
    end
    
    subgraph REPL["REPL Mode Execution"]
        REPL_Start["Empty CLI arguments"]
        REPL_Config["GlobalConfig creation"]
        REPL_Init["Repl::init()<br/>[src/main.rs:236]()"]
        REPL_Loop["repl.run() loop"]
        REPL_Parse["parse_command()"]
        REPL_Dispatch{"Command<br/>or text?"}
        REPL_Exec["execute_command()"]
        REPL_Ask["ask() function"]
        REPL_Loop2["Loop continues"]
        
        REPL_Start --> REPL_Config
        REPL_Config --> REPL_Init
        REPL_Init --> REPL_Loop
        REPL_Loop --> REPL_Parse
        REPL_Parse --> REPL_Dispatch
        REPL_Dispatch -->|"Command"| REPL_Exec
        REPL_Dispatch -->|"Text"| REPL_Ask
        REPL_Exec --> REPL_Loop2
        REPL_Ask --> REPL_Loop2
        REPL_Loop2 --> REPL_Parse
    end
    
    subgraph Server["Server Mode Execution"]
        SRV_Start["--serve flag"]
        SRV_Config["GlobalConfig creation"]
        SRV_Serve["serve::run()<br/>[src/main.rs:161]()"]
        SRV_Listen["HTTP listener<br/>on port 8000"]
        SRV_Route["Route matching"]
        SRV_Handle["Handler function"]
        SRV_Response["HTTP response"]
        SRV_Wait["Wait for next request"]
        
        SRV_Start --> SRV_Config
        SRV_Config --> SRV_Serve
        SRV_Serve --> SRV_Listen
        SRV_Listen --> SRV_Route
        SRV_Route --> SRV_Handle
        SRV_Handle --> SRV_Response
        SRV_Response --> SRV_Wait
        SRV_Wait --> SRV_Route
    end
```

**Three Execution Patterns**

**Sources:** [src/main.rs:39-193](), [src/repl/mod.rs](), [src/serve.rs]()

## State Persistence Characteristics

Each mode has distinct state management behavior:

| Aspect | CMD Mode | REPL Mode | Server Mode |
|--------|----------|-----------|-------------|
| **State Lifetime** | Single request | Session lifetime | Per-request isolation |
| **Session Support** | Temporary only | Full persistence | Request-scoped |
| **Configuration Mutability** | Immutable after init | Mutable via commands | Per-request override |
| **Message History** | None | Accumulated | Not stored |
| **Output Destination** | `stdout` | Terminal REPL | HTTP response |
| **Process Lifecycle** | Exit after response | Runs until `.exit` | Runs indefinitely |

**Sources:** [src/config/mod.rs]() (Config struct), [src/config/session.rs](), [src/repl/mod.rs]()

## CMD Mode: Direct Execution

CMD mode provides stateless, one-shot command execution. It is optimized for scripting, pipelines, and shell integration.

### Standard CMD Flow

```mermaid
sequenceDiagram
    participant User
    participant main
    participant create_input
    participant Input
    participant start_directive
    participant Client
    participant API as "LLM Provider API"
    
    User->>main: aichat "explain this code" -f main.rs
    main->>create_input: text, files
    create_input->>Input: Input::from_files_with_spinner
    Input-->>create_input: Input object
    create_input-->>main: input
    main->>Input: use_embeddings()
    Input-->>main: enhanced input
    main->>start_directive: config, input, abort_signal
    start_directive->>Input: create_client()
    Input-->>start_directive: client
    start_directive->>Client: call_chat_completions
    Client->>API: HTTP request
    API-->>Client: response
    Client-->>start_directive: output, tool_results
    start_directive->>main: Result<()>
    main->>User: Output to stdout
    main->>main: process::exit()
```

**CMD Mode Sequence**

The `start_directive` function at [src/main.rs:196-233]() is the core execution handler. It supports recursive invocation for tool calling:

```rust
#[async_recursion::async_recursion]
async fn start_directive(
    config: &GlobalConfig,
    input: Input,
    code_mode: bool,
    abort_signal: AbortSignal,
) -> Result<()>
```

**Key characteristics:**
- **Stateless**: No conversation history beyond single request
- **Streaming**: Supports both streaming and non-streaming output based on terminal detection
- **Code Extraction**: Special mode for extracting code blocks with `--code` flag
- **Tool Calling**: Recursive execution when tools return results requiring follow-up
- **Session Cleanup**: Calls `exit_session()` to ensure temp sessions are not persisted

**Sources:** [src/main.rs:196-233](), [src/main.rs:328-350]()

### Shell Execution Mode

Shell execution mode is a specialized CMD variant activated with the `--execute` flag. It generates shell commands from natural language and provides an interactive approval workflow.

```mermaid
graph LR
    Input["User natural language<br/>describe task"]
    ShellExec["shell_execute()<br/>[src/main.rs:241]()"]
    Generate["call_chat_completions<br/>with SHELL_ROLE"]
    EvalStr["Generated command<br/>eval_str"]
    TTYCheck{"Is TTY?"}
    
    Prompt["Interactive prompt:<br/>execute, revise,<br/>describe, copy, quit"]
    Execute["run_command()<br/>Execute in shell"]
    Revise["Text::new prompt<br/>Recursively call<br/>shell_execute"]
    Describe["Switch to<br/>EXPLAIN_SHELL_ROLE<br/>Explain command"]
    Copy["set_text()<br/>Copy to clipboard"]
    Exit["process::exit()"]
    
    DirectPrint["Print command<br/>to stdout"]
    
    Input --> ShellExec
    ShellExec --> Generate
    Generate --> EvalStr
    EvalStr --> TTYCheck
    TTYCheck -->|"Yes"| Prompt
    TTYCheck -->|"No"| DirectPrint
    Prompt --> Execute
    Prompt --> Revise
    Prompt --> Describe
    Prompt --> Copy
    Prompt --> Exit
    Execute --> Exit
    Revise --> ShellExec
    Describe --> Prompt
    Copy --> Exit
    DirectPrint --> Exit
```

**Shell Execution Workflow**

The shell execution logic at [src/main.rs:241-326]() uses three special roles defined in [src/config/mod.rs]():
- `SHELL_ROLE`: Generates shell commands
- `EXPLAIN_SHELL_ROLE`: Explains generated commands
- `CODE_ROLE`: Used with `--code` flag for code generation

**Interactive Actions:**

| Key | Action | Description |
|-----|--------|-------------|
| `e` | Execute | Run command in shell, append to history if successful |
| `r` | Revise | Prompt for revision, recursively regenerate command |
| `d` | Describe | Explain the command using EXPLAIN_SHELL_ROLE |
| `c` | Copy | Copy command to clipboard without executing |
| `q` | Quit | Exit without action |

**Sources:** [src/main.rs:241-326](), [src/config/mod.rs]() (role constants), [src/utils/mod.rs]() (shell utilities)

## Terminal and Output Handling

CMD mode adapts its output behavior based on the execution environment:

### Terminal Detection Logic

```mermaid
graph TD
    CheckTTY{"*IS_STDOUT_TERMINAL<br/>[src/utils/mod.rs]()"}
    CheckExtract{"extract_code<br/>flag set?"}
    Stream{"config.stream<br/>enabled?"}
    
    StreamRender["call_chat_completions_streaming()<br/>Real-time markdown rendering"]
    BlockRender["call_chat_completions()<br/>render=true"]
    BlockExtract["call_chat_completions()<br/>extract_code=true"]
    
    CheckTTY -->|"True"| CheckExtract
    CheckTTY -->|"False"| CheckExtract
    
    CheckExtract -->|"True"| BlockExtract
    CheckExtract -->|"False"| Stream
    
    Stream -->|"True"| StreamRender
    Stream -->|"False"| BlockRender
```

**Output Mode Selection**

At [src/main.rs:203-216](), the code determines output strategy:

```rust
let extract_code = !*IS_STDOUT_TERMINAL && code_mode;
config.write().before_chat_completion(&input)?;
let (output, tool_results) = if !input.stream() || extract_code {
    call_chat_completions(&input, true, extract_code, client.as_ref(), abort_signal.clone()).await?
} else {
    call_chat_completions_streaming(&input, client.as_ref(), abort_signal.clone()).await?
};
```

**Behavior Matrix:**

| Environment | Stream Enabled | Code Mode | Output Method |
|-------------|----------------|-----------|---------------|
| TTY | Yes | No | Streaming with markdown rendering |
| TTY | No | No | Blocked with markdown rendering |
| TTY | Any | Yes | Interactive shell workflow |
| Pipe/File | Any | No | Raw text output |
| Pipe/File | Any | Yes | Code block extraction only |

**Sources:** [src/main.rs:203-216](), [src/utils/mod.rs]() (IS_STDOUT_TERMINAL), [src/render/stream.rs]()

## Info Commands and List Operations

CMD mode supports several informational commands that bypass normal chat execution:

```mermaid
graph TB
    InfoFlag["info_flag = cli.info<br/>|| cli.sync_models<br/>|| cli.list_*"]
    ConfigInit["Config::init(working_mode, info_flag)"]
    
    SyncModels{"cli.sync_models?"}
    ListModels{"cli.list_models?"}
    ListRoles{"cli.list_roles?"}
    ListAgents{"cli.list_agents?"}
    ListRAGs{"cli.list_rags?"}
    ListMacros{"cli.list_macros?"}
    ListSessions{"cli.list_sessions?"}
    ShowInfo{"cli.info?"}
    
    SyncOp["Config::sync_models()"]
    PrintModels["Print model IDs"]
    PrintRoles["Print role names"]
    PrintAgents["Print agent names"]
    PrintRAGs["Print RAG names"]
    PrintMacros["Print macro names"]
    PrintSessions["Print session list"]
    ShowInfoOp["config.read().info()"]
    
    Exit["Exit without chat"]
    
    InfoFlag --> ConfigInit
    ConfigInit --> SyncModels
    SyncModels -->|Yes| SyncOp
    SyncModels -->|No| ListModels
    ListModels -->|Yes| PrintModels
    ListModels -->|No| ListRoles
    ListRoles -->|Yes| PrintRoles
    ListRoles -->|No| ListAgents
    ListAgents -->|Yes| PrintAgents
    ListAgents -->|No| ListRAGs
    ListRAGs -->|Yes| PrintRAGs
    ListRAGs -->|No| ListMacros
    ListMacros -->|Yes| PrintMacros
    ListMacros -->|No| ListSessions
    ListSessions -->|Yes| PrintSessions
    ListSessions -->|No| ShowInfo
    ShowInfo -->|Yes| ShowInfoOp
    
    SyncOp --> Exit
    PrintModels --> Exit
    PrintRoles --> Exit
    PrintAgents --> Exit
    PrintRAGs --> Exit
    PrintMacros --> Exit
    PrintSessions --> Exit
    ShowInfoOp --> Exit
```

**Info Command Flow**

These commands execute before normal chat processing and immediately exit. Implemented at [src/main.rs:46-53]() (flag detection) and [src/main.rs:66-159]() (execution).

**Command Summary:**

| Flag | Function | Output |
|------|----------|--------|
| `--sync-models` | Sync models.yaml from upstream | Success/failure message |
| `--list-models` | List all chat models | Model IDs, one per line |
| `--list-roles` | List all roles | Role names, one per line |
| `--list-agents` | List all agents | Agent names, one per line |
| `--list-rags` | List all RAG instances | RAG names, one per line |
| `--list-macros` | List all macros | Macro names, one per line |
| `--list-sessions` | List all sessions | Session names, one per line |
| `--info` | Show config information | Formatted config dump |

**Sources:** [src/main.rs:46-159](), [src/config/mod.rs]() (list methods)

## Mode-Specific Configuration

The `WorkingMode` enum at [src/config/mod.rs]() influences configuration initialization:

```mermaid
graph LR
    WM["WorkingMode enum"]
    Cmd["WorkingMode::Cmd"]
    Repl["WorkingMode::Repl"]
    Serve["WorkingMode::Serve"]
    
    CmdBehavior["- No prelude application<br/>- Temp sessions allowed<br/>- Single execution"]
    ReplBehavior["- Prelude application<br/>- Persistent sessions<br/>- Command parsing<br/>- State mutations"]
    ServeBehavior["- HTTP endpoints<br/>- Request isolation<br/>- OpenAI compatibility<br/>- Logging to file"]
    
    WM --> Cmd
    WM --> Repl
    WM --> Serve
    Cmd --> CmdBehavior
    Repl --> ReplBehavior
    Serve --> ServeBehavior
```

**WorkingMode Impact**

The working mode affects:

1. **Logger Setup** [src/main.rs:352-383](): Server mode logs to file, others log to stderr
2. **Prelude Application** [src/main.rs:179](): Only applied in REPL mode
3. **Session Handling**: CMD uses temporary sessions, REPL persists, Server isolates per-request
4. **Abort Signal**: All modes create abort signal for cancellation support

**Sources:** [src/main.rs:352-383](), [src/config/mod.rs]() (WorkingMode enum), [src/main.rs:179]()

## Mode Selection Examples

**Example 1: CMD Mode (Default)**
```bash
# Direct execution with text input
aichat "explain the difference between HashMap and BTreeMap"

# With file input
aichat -f README.md "summarize this document"

# Piped input
cat error.log | aichat "diagnose these errors"
```

**Example 2: REPL Mode (Interactive)**
```bash
# Start REPL with no arguments
aichat

# Start REPL with session
aichat -s my-session

# Start REPL with agent
aichat -a coder
```

**Example 3: Server Mode**
```bash
# Start server on default port 8000
aichat --serve

# Start server on custom port
aichat --serve 127.0.0.1:9000
```

**Example 4: Shell Execution Mode**
```bash
# Generate and approve shell command
aichat --execute "find all large files in current directory"

# In non-TTY (just generate command)
aichat --execute "list all git branches" | sh
```

**Sources:** [README.md:29-60](), [src/main.rs:39-45]()

---

# Page: Command Line (CMD) Mode

# Command Line (CMD) Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main.rs](src/main.rs)

</details>



Command Line (CMD) Mode is aichat's execution mode for one-shot, non-interactive AI interactions. This mode processes a single request and outputs the result directly to stdout before terminating, making it ideal for shell scripting, pipelines, and automation workflows.

**Scope**: This page covers CMD mode execution flow, input processing, shell execution mode, code extraction, and tool calling behavior. For interactive conversations, see [Interactive REPL Mode](#5.2). For HTTP API access, see [Server Mode and HTTP API](#5.3). For details on how inputs are processed regardless of mode, see [Input Processing Pipeline](#6) and [Multi-Form Input and Document Loading](#6.1).

---

## Working Mode Determination

When aichat starts, it determines the operational mode based on CLI arguments. CMD mode is selected when user provides text input or file arguments without requesting the server or REPL.

```mermaid
graph TB
    Start["main()<br/>(src/main.rs:34)"]
    ParseCLI["Cli::parse()<br/>(src/main.rs:37)"]
    ExtractText["cli.text()"]
    CheckServe{"cli.serve.is_some()?"}
    CheckInput{"text.is_none() &&<br/>cli.file.is_empty()?"}
    ModeServe["WorkingMode::Serve"]
    ModeRepl["WorkingMode::Repl"]
    ModeCmd["WorkingMode::Cmd"]
    
    Start --> ParseCLI
    ParseCLI --> ExtractText
    ExtractText --> CheckServe
    CheckServe -->|Yes| ModeServe
    CheckServe -->|No| CheckInput
    CheckInput -->|Yes| ModeRepl
    CheckInput -->|No| ModeCmd
    
    style ModeCmd fill:#e0e0e0
```

**Mode Selection Logic**:
- If `--serve` flag present → Server Mode
- Else if no text AND no files → REPL Mode  
- Else → **CMD Mode**

**Sources**: [src/main.rs:39-45]()

---

## CMD Mode Execution Flow

CMD mode follows a linear, stateless execution pattern. Unlike REPL mode's cyclic loop, CMD processes one request and terminates.

```mermaid
graph LR
    Entry["run()<br/>(main.rs:63)"]
    CreateInput["create_input()<br/>(main.rs:328)"]
    UseEmbed["input.use_embeddings()<br/>(main.rs:183)"]
    StartDir["start_directive()<br/>(main.rs:196)"]
    CreateClient["input.create_client()<br/>(main.rs:202)"]
    BeforeChat["config.before_chat_<br/>completion()"]
    CallAPI["call_chat_completions()<br/>or streaming variant"]
    AfterChat["config.after_chat_<br/>completion()"]
    CheckTools{"tool_results<br/>empty?"}
    MergeTools["input.merge_tool_<br/>results()"]
    ExitSession["config.exit_session()"]
    
    Entry --> CreateInput
    CreateInput --> UseEmbed
    UseEmbed --> StartDir
    StartDir --> CreateClient
    CreateClient --> BeforeChat
    BeforeChat --> CallAPI
    CallAPI --> AfterChat
    AfterChat --> CheckTools
    CheckTools -->|No| MergeTools
    MergeTools --> StartDir
    CheckTools -->|Yes| ExitSession
    
    style StartDir fill:#e0e0e0
```

**Sources**: [src/main.rs:181-192](), [src/main.rs:196-233]()

---

## Basic CMD Usage

CMD mode accepts text input from three sources: command-line arguments, stdin, or both.

### Input Methods

| Input Method | Command Example | Description |
|-------------|----------------|-------------|
| CLI Arguments | `aichat hello world` | Text passed as positional arguments |
| stdin | `echo "hello" \| aichat` | Piped input from other commands |
| Both | `echo "context" \| aichat explain this` | Combines stdin and arguments |
| Files | `aichat -f data.txt summarize` | File contents with optional prompt |

### Text Extraction

The CLI text is extracted and combined from multiple sources:

```mermaid
graph TB
    CliParse["Cli::parse()"]
    TextMethod["cli.text()<br/>(cli.rs)"]
    CheckStdin{"!stdin().is_terminal()?"}
    ReadStdin["read_stdin()"]
    GetArgs["self.text.join(' ')"]
    Combine["Combine stdin + args<br/>with newline separator"]
    ReturnText["Some(String)"]
    ReturnNone["None"]
    
    CliParse --> TextMethod
    TextMethod --> CheckStdin
    CheckStdin -->|Yes| ReadStdin
    CheckStdin -->|No| GetArgs
    ReadStdin --> Combine
    GetArgs --> Combine
    Combine --> ReturnText
    GetArgs -->|empty| ReturnNone
```

When both stdin and CLI arguments are present, they are concatenated with a newline separator. If neither exists and no files are provided, aichat enters REPL mode instead.

**Sources**: [src/main.rs:38](), [README.md:52-60]()

---

## Input Construction in CMD Mode

The `create_input` function builds an `Input` object from text and file arguments.

```mermaid
graph TB
    CreateInput["create_input()<br/>(main.rs:328)"]
    CheckFiles{"file.is_empty()?"}
    FromStr["Input::from_str()<br/>Simple text input"]
    FromFiles["Input::from_files_<br/>with_spinner()<br/>Complex input with<br/>files/URLs/commands"]
    CheckEmpty{"input.is_empty()?"}
    BailError["bail!('No input')"]
    ReturnInput["Ok(Input)"]
    
    CreateInput --> CheckFiles
    CheckFiles -->|Yes| FromStr
    CheckFiles -->|No| FromFiles
    FromStr --> CheckEmpty
    FromFiles --> CheckEmpty
    CheckEmpty -->|Yes| BailError
    CheckEmpty -->|No| ReturnInput
    
    style FromFiles fill:#e0e0e0
```

### Input::from_str vs Input::from_files_with_spinner

| Constructor | Use Case | Processing |
|------------|----------|------------|
| `Input::from_str` | Plain text only | Immediate, no async loading |
| `Input::from_files_with_spinner` | Files, URLs, commands, or protocols | Async document loading with progress indicator |

The `from_files_with_spinner` function handles complex input types described in [Multi-Form Input and Document Loading](#6.1), including:
- Local files with glob expansion
- Remote URLs
- External command outputs (backtick-wrapped)
- Protocol paths (`loader:resource`)
- Last AI reply reference (`%%`)

**Sources**: [src/main.rs:328-350]()

---

## RAG Integration in CMD Mode

After input construction, CMD mode optionally enhances the input with RAG (Retrieval Augmented Generation) context.

```mermaid
graph TB
    CreateInput["Input created"]
    CallUseEmbed["input.use_embeddings(<br/>abort_signal)<br/>(main.rs:183)"]
    CheckRAG{"active_rag<br/>present?"}
    Search["RAG hybrid search<br/>HNSW + BM25"]
    PatchInput["Patch input with<br/>retrieved context"]
    Continue["Continue to<br/>start_directive()"]
    
    CreateInput --> CallUseEmbed
    CallUseEmbed --> CheckRAG
    CheckRAG -->|Yes| Search
    CheckRAG -->|No| Continue
    Search --> PatchInput
    PatchInput --> Continue
    
    style Search fill:#e0e0e0
```

The `use_embeddings` call searches the active RAG corpus if one is configured and augments the input with relevant document chunks. This happens before the LLM API call, ensuring context is included in the initial request.

**Sources**: [src/main.rs:183]()

---

## API Call Path: start_directive Function

The `start_directive` function orchestrates the LLM API call and handles tool calling recursively.

### Function Signature and Flow

```mermaid
graph TB
    StartDir["start_directive(<br/>config, input,<br/>code_mode, abort_signal)<br/>(main.rs:196)"]
    CreateClient["client = input.create_client()"]
    CheckExtract{"!IS_STDOUT_TERMINAL<br/>&& code_mode?"}
    SetExtract["extract_code = true"]
    BeforeHook["config.before_chat_<br/>completion(&input)"]
    CheckStream{"input.stream() ||<br/>extract_code?"}
    CallBlocking["call_chat_completions(<br/>extract_code=true)<br/>(main.rs:206-213)"]
    CallStreaming["call_chat_completions_<br/>streaming()<br/>(main.rs:215)"]
    AfterHook["config.after_chat_<br/>completion()"]
    CheckTools{"!tool_results.is_empty()?"}
    MergeRecurse["input.merge_tool_results()<br/>Recursive call to<br/>start_directive()"]
    ExitSession["config.exit_session()"]
    
    StartDir --> CreateClient
    CreateClient --> CheckExtract
    CheckExtract -->|Yes| SetExtract
    CheckExtract -->|No| BeforeHook
    SetExtract --> BeforeHook
    BeforeHook --> CheckStream
    CheckStream -->|blocking| CallBlocking
    CheckStream -->|streaming| CallStreaming
    CallBlocking --> AfterHook
    CallStreaming --> AfterHook
    AfterHook --> CheckTools
    CheckTools -->|Yes| MergeRecurse
    CheckTools -->|No| ExitSession
    MergeRecurse --> StartDir
```

### Streaming vs Non-Streaming Decision

CMD mode uses **streaming** by default when outputting to a terminal for real-time display. However, it uses **non-streaming** (blocking) mode when:

1. `--no-stream` flag is set (sets `config.stream = false`)
2. Output is redirected to a pipe/file (`!IS_STDOUT_TERMINAL`)
3. Code extraction is enabled (`code_mode && !IS_STDOUT_TERMINAL`)

The `extract_code` flag tells the rendering system to extract the first code block from the response, useful for shell execution mode.

**Sources**: [src/main.rs:196-233]()

---

## Shell Execution Mode

Shell execution mode (`--execute` or `-e` flag) converts natural language descriptions into shell commands. This is aichat's "Shell Assistant" feature.

### Activation

```mermaid
graph TB
    ParseCLI["CLI parsed"]
    CheckExecute{"cli.execute?"}
    UseRole["config.use_role(<br/>SHELL_ROLE)"]
    CheckRepl{"is_repl?"}
    CallShellExec["shell_execute()<br/>(main.rs:241)"]
    NormalFlow["Normal CMD flow"]
    
    ParseCLI --> CheckExecute
    CheckExecute -->|Yes| UseRole
    CheckExecute -->|No| NormalFlow
    UseRole --> CheckRepl
    CheckRepl -->|No| CallShellExec
    CheckRepl -->|Yes| NormalFlow
```

The `SHELL_ROLE` constant contains a specialized prompt that instructs the LLM to generate shell commands appropriate for the user's OS and shell environment.

**Sources**: [src/main.rs:124-125](), [src/main.rs:174-178]()

### Shell Execution Flow

The `shell_execute` function generates a command, then presents interactive options if running in a terminal.

```mermaid
graph TB
    ShellExec["shell_execute()<br/>(main.rs:241)"]
    CreateClient["input.create_client()"]
    CallAPI["call_chat_completions(<br/>extract_code=true)"]
    CheckEmpty{"eval_str.is_empty()?"}
    BailError["bail!('No command<br/>generated')"]
    CheckDryRun{"config.dry_run?"}
    PrintMD["print_markdown()"]
    CheckTTY{"IS_STDOUT_TERMINAL?"}
    InteractiveLoop["Interactive menu loop"]
    PrintCmd["println!(eval_str)"]
    
    ShellExec --> CreateClient
    CreateClient --> CallAPI
    CallAPI --> CheckEmpty
    CheckEmpty -->|Yes| BailError
    CheckEmpty -->|No| CheckDryRun
    CheckDryRun -->|Yes| PrintMD
    CheckDryRun -->|No| CheckTTY
    CheckTTY -->|Yes| InteractiveLoop
    CheckTTY -->|No| PrintCmd
    
    style InteractiveLoop fill:#e0e0e0
```

### Interactive Menu Options

When running in a terminal, the user is presented with five options:

| Key | Option | Behavior |
|-----|--------|----------|
| `e` | Execute | Runs the command via shell, exits with command's exit code |
| `r` | Revise | Prompts for revision text, recursively calls `shell_execute` with updated input |
| `d` | Describe | Uses `EXPLAIN_SHELL_ROLE` to explain what the command does |
| `c` | Copy | Copies command to clipboard using `set_text()` |
| `q` | Quit | Exits without executing |

```mermaid
graph TB
    PrintCmd["Print colored command"]
    ReadKey["read_single_key()<br/>Valid: e,r,d,c,q<br/>Default: e"]
    CheckKey{"answer_char?"}
    Execute["run_command(shell.cmd,<br/>[shell.arg, eval_str])<br/>process::exit(code)"]
    Revise["Prompt for revision<br/>Update input.text<br/>Recursive call"]
    Describe["Create Input with<br/>EXPLAIN_SHELL_ROLE<br/>Call LLM to explain"]
    Copy["set_text(eval_str)<br/>Clipboard copy"]
    Quit["Break loop"]
    
    PrintCmd --> ReadKey
    ReadKey --> CheckKey
    CheckKey -->|e| Execute
    CheckKey -->|r| Revise
    CheckKey -->|d| Describe
    CheckKey -->|c| Copy
    CheckKey -->|q| Quit
    Describe --> PrintCmd
```

The describe option is particularly useful: it creates a new `Input` using the `EXPLAIN_SHELL_ROLE`, which prompts the LLM to explain the generated command in plain language.

**Sources**: [src/main.rs:240-326]()

---

## Code Extraction Mode

Code extraction mode (`--code` flag) is designed for extracting executable code from LLM responses, bypassing markdown formatting.

### Activation and Role Assignment

```mermaid
graph TB
    ParseCLI["CLI parsed"]
    CheckCode{"cli.code?"}
    UseCodeRole["config.use_role(<br/>CODE_ROLE)"]
    CheckTTY{"IS_STDOUT_TERMINAL?"}
    SetExtract["extract_code = true"]
    NormalRender["Normal rendering"]
    
    ParseCLI --> CheckCode
    CheckCode -->|Yes| UseCodeRole
    CheckCode -->|No| NormalRender
    UseCodeRole --> CheckTTY
    CheckTTY -->|No| SetExtract
    CheckTTY -->|Yes| NormalRender
```

The `CODE_ROLE` constant provides a prompt instructing the LLM to generate code without explanations. When output is piped (`!IS_STDOUT_TERMINAL`), the `extract_code` flag is set to `true`.

### Code Block Extraction

When `extract_code` is true, the rendering system extracts the first code block:

```mermaid
graph TB
    RenderDone["Rendering complete"]
    CheckFlag{"extract_code?"}
    FindBlock["extract_code_block()<br/>Find first ```...``` block"]
    CheckFound{"Code block found?"}
    OutputCode["Output code only"]
    OutputFull["Output full text"]
    
    RenderDone --> CheckFlag
    CheckFlag -->|Yes| FindBlock
    CheckFlag -->|No| OutputFull
    FindBlock --> CheckFound
    CheckFound -->|Yes| OutputCode
    CheckFound -->|No| OutputFull
```

This allows piping clean code directly to other commands:
```bash
aichat --code "generate a Python function to sort a list" > sort.py
```

**Sources**: [src/main.rs:126-128](), [src/main.rs:199](), [src/main.rs:203]()

---

## Tool Calling and Recursive Execution

CMD mode supports function calling (tools), automatically executing tool calls and making follow-up requests until the LLM response contains no tool calls.

### Recursive Flow

```mermaid
graph TB
    FirstCall["start_directive() call"]
    APICall["call_chat_completions()"]
    GetResults["(output, tool_results)"]
    CheckTools{"!tool_results.is_empty()?"}
    MergeResults["input.merge_tool_results(<br/>output, tool_results)"]
    RecursiveCall["start_directive()<br/>(recursion via<br/>async_recursion)"]
    Done["config.exit_session()<br/>Return"]
    
    FirstCall --> APICall
    APICall --> GetResults
    GetResults --> CheckTools
    CheckTools -->|Yes| MergeResults
    CheckTools -->|No| Done
    MergeResults --> RecursiveCall
    RecursiveCall --> APICall
    
    style RecursiveCall fill:#e0e0e0
```

### Multi-Turn Tool Interaction

The `#[async_recursion::async_recursion]` attribute on `start_directive` enables recursive calls. Each iteration:

1. Calls LLM with current messages
2. Receives response with potential tool calls
3. Executes tools via `run_llm_function` (see [Function Calling and Tool Execution](#8.4))
4. Merges tool results into message history via `input.merge_tool_results()`
5. Recursively calls `start_directive` if tools were executed
6. Terminates when LLM returns a response without tool calls

This enables multi-step workflows where the LLM can call multiple tools sequentially to accomplish a task.

**Sources**: [src/main.rs:195](), [src/main.rs:221-229]()

---

## Output Handling

CMD mode output goes directly to stdout, with rendering mode determined by terminal detection.

### Output Path Decision

```mermaid
graph TB
    APIComplete["API call complete"]
    CheckTTY{"IS_STDOUT_TERMINAL?"}
    CheckHighlight{"config.highlight?"}
    MDRender["Markdown rendering<br/>with syntax highlighting"]
    RawRender["Raw text output<br/>direct println!"]
    
    APIComplete --> CheckTTY
    CheckTTY -->|Yes| CheckHighlight
    CheckTTY -->|No| RawRender
    CheckHighlight -->|Yes| MDRender
    CheckHighlight -->|No| RawRender
```

### Rendering Modes

| Terminal State | Highlighting Enabled | Rendering Mode | Output Method |
|---------------|---------------------|----------------|---------------|
| Yes | Yes | Markdown | Terminal control with syntax highlighting |
| Yes | No | Raw | Direct print to stdout |
| No (pipe/file) | N/A | Raw | Direct print to stdout |

For details on the rendering pipeline, see [Rendering and Output System](#10) and [Markdown vs Raw Rendering](#10.2).

**Sources**: [src/main.rs:214-216](), [Diagram 7 from context]

---

## State Management in CMD Mode

Unlike REPL mode, CMD mode is **stateless** by default. However, it supports optional state components:

### Stateful Components Support

```mermaid
graph TB
    ConfigInit["Config initialized"]
    CheckRole{"--role or --prompt?"}
    CheckSession{"--session?"}
    CheckRAG{"--rag?"}
    CheckAgent{"--agent?"}
    
    UseRole["config.use_role()"]
    UseSession["config.use_session()"]
    UseRAG["Config::use_rag()"]
    UseAgent["Config::use_agent()"]
    
    Execute["Execute CMD"]
    ExitSession["config.exit_session()<br/>Cleanup"]
    
    ConfigInit --> CheckRole
    CheckRole -->|Yes| UseRole
    CheckRole -->|No| CheckSession
    UseRole --> CheckSession
    CheckSession -->|Yes| UseSession
    CheckSession -->|No| CheckRAG
    UseSession --> CheckRAG
    CheckRAG -->|Yes| UseRAG
    CheckRAG -->|No| CheckAgent
    UseRAG --> CheckAgent
    CheckAgent -->|Yes| UseAgent
    CheckAgent -->|No| Execute
    UseAgent --> Execute
    Execute --> ExitSession
```

### Lifecycle

1. **Setup**: State components activated via CLI flags before execution
2. **Execution**: Single request processed with active state
3. **Cleanup**: `config.exit_session()` called after completion (line 231)

Sessions created with `--session` flag are automatically saved if `--save-session` or `save_session` config option is enabled. Temporary sessions (created with `--session` without a name) use the constant `TEMP_SESSION_NAME` and are not persisted.

**Sources**: [src/main.rs:120-137](), [src/main.rs:231]()

---

## Special Flags and Modifiers

CMD mode supports various flags that modify behavior:

### Flag Reference Table

| Flag | Effect | Code Reference |
|------|--------|----------------|
| `--model <id>` | Override active model | [main.rs:143-145]() |
| `--no-stream` | Disable streaming output | [main.rs:146-148]() |
| `--dry-run` | Print without executing (shell mode) | [main.rs:98-100]() |
| `--save-session` | Force session save | [main.rs:152-154]() |
| `--empty-session` | Start fresh session (ignore history) | [main.rs:149-151]() |
| `--info` | Print configuration and exit | [main.rs:155-159]() |
| `--execute` / `-e` | Shell execution mode | [main.rs:124-125]() |
| `--code` | Code extraction mode | [main.rs:126-128]() |
| `-f <path>` | Add file/URL input | [main.rs:182]() |
| `--agent <name>` | Use AI agent | [main.rs:102-118]() |

### Dry Run Mode

The `--dry-run` flag is particularly useful in shell execution mode for previewing generated commands without executing them:

```bash
aichat -e --dry-run "list all large files in home directory"
# Prints the command with markdown formatting but doesn't execute
```

**Sources**: [src/main.rs:98-159]()

---

## Error Handling

CMD mode uses the `render_error` function to display errors before exiting with code 1.

```mermaid
graph TB
    RunFunc["run() function"]
    CheckResult{"Result?"}
    Success["Exit with code 0"]
    Error["render_error(err)<br/>(render/error.rs)"]
    Exit1["process::exit(1)"]
    
    RunFunc --> CheckResult
    CheckResult -->|Ok| Success
    CheckResult -->|Err| Error
    Error --> Exit1
```

The error rendering formats the error chain using `eprintln!`, ensuring error output goes to stderr rather than stdout. This allows CMD mode to be safely used in pipelines where stdout is consumed by other tools.

**Sources**: [src/main.rs:56-60]()

---

## Integration Summary

CMD mode integrates with major aichat systems:

| System | Integration Point | Purpose |
|--------|------------------|---------|
| **Config System** | `GlobalConfig` read/write | Access models, roles, sessions, RAG |
| **Input Processing** | `Input::from_str` / `from_files_with_spinner` | Parse and load multi-form inputs |
| **Client System** | `input.create_client()` | Instantiate provider-specific client |
| **RAG System** | `input.use_embeddings()` | Enhance with document context |
| **Agent System** | `Config::use_agent()` | Activate agent with tools + instructions |
| **Function Calling** | Tool results in `call_chat_completions` | Execute external commands |
| **Render System** | `call_chat_completions_streaming` | Stream formatted output |

CMD mode is designed as a **linear, composable** interface to aichat's capabilities, suitable for automation and integration with external systems while supporting the full feature set including agents, RAG, and function calling.

**Sources**: [src/main.rs:1-384](), [README.md:29-60](), [Diagram 3 from context]

---

# Page: Interactive REPL Mode

# Interactive REPL Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/repl/mod.rs](src/repl/mod.rs)

</details>



The Interactive REPL (Read-Eval-Print Loop) mode provides an advanced shell environment for conversing with LLMs. This mode supports 36+ dot commands for managing roles, sessions, agents, and RAG systems, along with sophisticated features like multi-line input, command completion, syntax highlighting, and state-based command availability.

For information about executing single commands, see [Command Line (CMD) Mode](#6.1). For information about the HTTP server interface, see [Server Mode and HTTP API](#6.3).

## REPL Architecture

The REPL system is built on the `reedline` crate and consists of several integrated components that work together to provide an interactive shell experience.

```mermaid
graph TB
    subgraph "Core Structures [src/repl/mod.rs]"
        Repl["Repl<br/>editor: Reedline<br/>prompt: ReplPrompt<br/>abort_signal: AbortSignal"]
        Reedline["Reedline<br/>from reedline crate"]
        ReplPrompt["ReplPrompt<br/>src/repl/prompt.rs<br/>config: GlobalConfig"]
        AbortSignal["AbortSignal<br/>src/utils/mod.rs<br/>ctrlc/ctrld flags"]
    end
    
    subgraph "Reedline Components"
        ReplValidator["ReplValidator<br/>src/repl/mod.rs:361-372<br/>impl Validator"]
        ReplCompleter["ReplCompleter<br/>src/repl/completer.rs<br/>impl Completer"]
        ReplHighlighter["ReplHighlighter<br/>src/repl/highlighter.rs<br/>impl Highlighter"]
        ColumnarMenu["ColumnarMenu<br/>reedline::ColumnarMenu<br/>MENU_NAME = 'completion_menu'"]
        EditMode["EditMode<br/>Vi or Emacs<br/>default_vi_insert_keybindings()<br/>default_emacs_keybindings()"]
    end
    
    subgraph "Command Definitions [src/repl/mod.rs:34-188]"
        REPL_COMMANDS["REPL_COMMANDS<br/>LazyLock&lt;[ReplCommand; 36]&gt;<br/>static command registry"]
        ReplCommand["ReplCommand<br/>name: &'static str<br/>description: &'static str<br/>state: AssertState"]
    end
    
    subgraph "Parsing & Execution"
        COMMAND_RE["COMMAND_RE<br/>LazyLock&lt;Regex&gt;<br/>r'^\s*(\.\S*)\s*'"]
        MULTILINE_RE["MULTILINE_RE<br/>LazyLock&lt;Regex&gt;<br/>r'(?s)^\s*:::\s*(.*)\s*:::\s*$'"]
        parse_command["parse_command()<br/>line 780-790<br/>returns Option&lt;(&str, Option&lt;&str&gt;)&gt;"]
        run_repl_command["run_repl_command()<br/>line 374-717<br/>async command dispatcher"]
        ask["ask()<br/>line 719-759<br/>recursive LLM interaction"]
    end
    
    subgraph "State Management [src/config/mod.rs]"
        GlobalConfig["GlobalConfig<br/>Arc&lt;RwLock&lt;Config&gt;&gt;"]
        StateFlags["StateFlags<br/>ROLE | SESSION | SESSION_EMPTY<br/>RAG | AGENT"]
        AssertState["AssertState<br/>pass/bare/True/False<br/>TrueFalse/Equal"]
    end
    
    Repl --> Reedline
    Repl --> ReplPrompt
    Repl --> AbortSignal
    
    Reedline --> ReplValidator
    Reedline --> ReplCompleter
    Reedline --> ReplHighlighter
    Reedline --> ColumnarMenu
    Reedline --> EditMode
    
    REPL_COMMANDS --> ReplCommand
    ReplCommand --> AssertState
    
    Reedline --> parse_command
    parse_command --> COMMAND_RE
    parse_command --> MULTILINE_RE
    parse_command --> run_repl_command
    
    run_repl_command --> GlobalConfig
    run_repl_command --> ask
    GlobalConfig --> StateFlags
    AssertState --> StateFlags
```

**REPL Component Architecture**: The `Repl` struct ([src/repl/mod.rs:193-198]()) coordinates a `Reedline` editor with custom validation, completion, and highlighting components. The `REPL_COMMANDS` static array ([src/repl/mod.rs:34-188]()) defines 36 commands, each with an `AssertState` that determines contextual availability. Commands are parsed via `COMMAND_RE` ([src/repl/mod.rs:189]()) and dispatched to the async `run_repl_command()` function ([src/repl/mod.rs:374-717]()).

Sources: [src/repl/mod.rs:193-198](), [src/repl/mod.rs:34-188](), [src/repl/mod.rs:189-191](), [src/repl/mod.rs:339-358](), [src/repl/mod.rs:361-372]()

### Component Initialization

The REPL initializes through the `Repl::init()` method ([src/repl/mod.rs:201-213]()), which creates a `Reedline` editor via `Self::create_editor()` ([src/repl/mod.rs:263-292]()) with the following components:

| Component | Type | Initialization | Purpose |
|-----------|------|----------------|---------|
| `ReplCompleter` | `Box<dyn Completer>` | `Box::new(ReplCompleter::new(config))` | Provides fuzzy command and argument completion from `src/repl/completer.rs` |
| `ReplHighlighter` | `Box<dyn Highlighter>` | `Box::new(ReplHighlighter::new(config))` | Highlights commands and keywords from `src/repl/highlighter.rs` |
| `ReplValidator` | `Box<dyn Validator>` | `Box::new(ReplValidator)` | Validates multi-line `:::` blocks ([src/repl/mod.rs:361-372]()) |
| `ReplPrompt` | Custom prompt impl | `ReplPrompt::new(config)` | Renders dynamic prompts from `src/repl/prompt.rs` |
| `ColumnarMenu` | Completion menu | `ColumnarMenu::default().with_name(MENU_NAME)` | Displays completion suggestions, where `MENU_NAME = "completion_menu"` ([src/repl/mod.rs:32]()) |
| `EditMode` | `Box<dyn EditMode>` | `Vi` or `Emacs` based on `config.read().keybindings` | Configurable key bindings ([src/repl/mod.rs:320-331]()) |
| `CursorConfig` | Cursor styling | `vi_insert: SetCursorStyle::BlinkingBar`<br/>`vi_normal: SetCursorStyle::SteadyBlock` | Visual mode indicators ([src/repl/mod.rs:268-272]()) |

The editor is further configured with:
- **Quick completions**: Enabled via `with_quick_completions(true)` ([src/repl/mod.rs:279]())
- **Partial completions**: Enabled via `with_partial_completions(true)` ([src/repl/mod.rs:280]())
- **Bracketed paste**: Enabled via `use_bracketed_paste(true)` ([src/repl/mod.rs:281]())
- **ANSI colors**: Enabled via `with_ansi_colors(true)` ([src/repl/mod.rs:283]())
- **External editor**: Optional buffer editor using `temp_file("-repl-", ".md")` ([src/repl/mod.rs:285-289]())

Sources: [src/repl/mod.rs:201-213](), [src/repl/mod.rs:263-292](), [src/repl/mod.rs:320-331](), [src/repl/mod.rs:361-372]()

## Command Processing Flow

The REPL follows a clear execution flow from user input to response:

```mermaid
graph TD
    read_line["editor.read_line(&self.prompt)<br/>line 232<br/>Returns reedline::Signal"]
    signal_match{"Match Signal?"}
    success["Signal::Success(line)"]
    ctrlc["Signal::CtrlC<br/>line 248"]
    ctrld["Signal::CtrlD<br/>line 252"]
    
    multiline_check{"MULTILINE_RE.captures(line)?<br/>line 379<br/>Starts with :::?"}
    extract["captures.get(1).as_str()<br/>Extract inner text"]
    
    parse["parse_command(line)<br/>line 384<br/>Returns Option&lt;(&str, Option&lt;&str&gt;)&gt;"]
    
    is_command{"parse_command result?<br/>Some((cmd, args))"}
    match_cmd["match cmd<br/>line 385-704<br/>.help | .info | .model | .role<br/>.session | .agent | .rag | etc."]
    create_input["Input::from_str(config, line, None)<br/>line 707"]
    
    execute_cmd["Execute command logic<br/>config.write().use_role(name)?<br/>Config::use_rag(...).await?<br/>config.write().set_model(name)?"]
    call_ask["ask(config, abort_signal, input, true).await?<br/>line 708"]
    
    print_newline["if !config.read().macro_flag:<br/>    println!()<br/>line 712-714"]
    loop_continue["Continue loop<br/>Return Ok(false)"]
    exit_repl["Exit REPL<br/>Return Ok(true)<br/>line 695"]
    
    read_line --> signal_match
    signal_match -->|Success| success
    signal_match -->|CtrlC| ctrlc
    signal_match -->|CtrlD| ctrld
    
    success --> multiline_check
    multiline_check -->|Yes| extract
    multiline_check -->|No| parse
    extract --> parse
    
    parse --> is_command
    is_command -->|Some| match_cmd
    is_command -->|None| create_input
    
    match_cmd --> execute_cmd
    create_input --> call_ask
    
    execute_cmd --> print_newline
    call_ask --> print_newline
    print_newline --> loop_continue
    
    ctrlc --> loop_continue
    ctrld --> exit_repl
    loop_continue --> read_line
```

**Command Processing Pipeline**: The main loop ([src/repl/mod.rs:228-258]()) calls `editor.read_line()` which returns a `reedline::Signal`. For `Signal::Success`, the line is checked for multi-line `:::` delimiters via `MULTILINE_RE` ([src/repl/mod.rs:379-383]()), then `parse_command()` ([src/repl/mod.rs:780-790]()) extracts dot commands using `COMMAND_RE`. The `run_repl_command()` function ([src/repl/mod.rs:374-717]()) dispatches to a match statement on the command name ([src/repl/mod.rs:385-704]()) or creates an `Input::from_str()` for non-command natural language text ([src/repl/mod.rs:707]()).

Sources: [src/repl/mod.rs:228-258](), [src/repl/mod.rs:374-717](), [src/repl/mod.rs:780-790](), [src/repl/mod.rs:189-191]()

### Multi-line Input

The REPL supports multi-line input using `:::` delimiters:

- **Single-line mode**: Direct input, press Enter to submit
- **Multi-line mode**: Type `:::`, press Enter, continue typing, type `:::` to close
- **Validation**: The `ReplValidator` struct ([src/repl/mod.rs:361-372]()) implements the `Validator` trait. Its `validate()` method ([src/repl/mod.rs:364-371]()) returns `ValidationResult::Incomplete` if the line starts with `:::` but doesn't end with `:::`, preventing premature submission
- **Extraction**: After submission, `MULTILINE_RE` ([src/repl/mod.rs:190-191]()) extracts the inner text via the regex pattern `(?s)^\s*:::\s*(.*)\s*:::\s*$`, where `(?s)` enables dot to match newlines

**Multi-line Input Example**:
```
:::
This is a longer prompt
that spans multiple lines
and can include complex formatting
:::
```

When submitted, only the text between the `:::` delimiters is processed. The `MULTILINE_RE.captures(line)` call ([src/repl/mod.rs:379]()) extracts `captures.get(1)` ([src/repl/mod.rs:380-382]()), which contains the inner text without the delimiters.

Sources: [src/repl/mod.rs:361-372](), [src/repl/mod.rs:379-383](), [src/repl/mod.rs:190-191]()

## Command Reference

The REPL provides 36 commands organized into functional categories. Each command has associated state requirements defined via `AssertState`.

### Information Commands

Commands for querying system and context state:

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.help` | Show command help guide | Always available |
| `.info` | Show system info | Always available |
| `.info role` | Show current role info | Requires ROLE |
| `.info session` | Show session info | Requires SESSION |
| `.info rag` | Show RAG info | Requires RAG |
| `.info agent` | Show agent info | Requires AGENT |

Sources: [src/repl/mod.rs:34-188](), [src/repl/mod.rs:386-411]()

### Context Management Commands

Commands for entering and exiting different operational contexts:

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.role <name>` | Switch to or create role | Not in SESSION or AGENT |
| `.exit role` | Exit current role | ROLE without SESSION |
| `.session [name]` | Start/switch session | Not in SESSION |
| `.exit session` | Exit current session | In SESSION |
| `.agent <name>` | Use an agent | Empty state |
| `.exit agent` | Leave agent | In AGENT |
| `.rag [name]` | Initialize RAG | Not in AGENT |
| `.exit rag` | Leave RAG | In RAG, not in AGENT |

Sources: [src/repl/mod.rs:424-451](), [src/repl/mod.rs:676-692]()

### File and Input Commands

Commands for loading external content:

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.file <path>... [-- text]` | Include files/dirs/URLs | Always available |
| `.continue` | Continue previous response | Always available |
| `.regenerate` | Regenerate last response | Always available |
| `.copy` | Copy last response | Always available |

The `.file` command supports multiple input types:
- Local files: `/path/to/file.txt`
- Directories: `src/`
- URLs: `https://example.com/doc.pdf`
- Command output: `` `git diff` ``
- Loaders: `jina:https://example.com`
- Previous response: `%%`

Sources: [src/repl/mod.rs:592-616](), [src/repl/mod.rs:617-675]()

### Configuration Commands

Commands for modifying runtime settings:

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.model <name>` | Switch LLM model | Always available |
| `.set <key> <value>` | Modify runtime setting | Always available |
| `.edit config` | Edit configuration file | Not in AGENT |
| `.edit role` | Edit current role | ROLE without SESSION |
| `.edit session` | Edit current session | In SESSION |
| `.edit rag-docs` | Edit RAG documents | In RAG, not in AGENT |
| `.edit agent-config` | Edit agent config | In AGENT |

Settings that can be modified with `.set`:
- `temperature`, `top_p`, `use_tools`, `max_output_tokens`
- `save_session`, `compress_threshold`
- `rag_reranker_model`, `rag_top_k`
- `dry_run`, `function_calling`, `stream`, `save`, `highlight`

Sources: [src/repl/mod.rs:412-423](), [src/repl/mod.rs:518-556](), [src/repl/mod.rs:647-654]()

### Session Commands

Commands for managing conversation history:

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.save session [name]` | Save session to file | In SESSION |
| `.empty session` | Clear session messages | In SESSION |
| `.compress session` | Compress session messages | In SESSION |

Sources: [src/repl/mod.rs:507-563]()

### Macro and Agent Commands

Commands for automation and agent interaction:

| Command | Description | State Requirement |
|---------|-------------|-------------------|
| `.macro <name> [args]` | Execute a macro | Always available |
| `.starter [id]` | Use conversation starter | In AGENT |
| `.delete <type>` | Delete role/session/RAG/macro/agent-data | Always available |

Sources: [src/repl/mod.rs:582-591](), [src/repl/mod.rs:481-506](), [src/repl/mod.rs:655-662]()

## State-Based Command Availability

The REPL implements sophisticated command filtering based on the current operational state. Each `ReplCommand` ([src/repl/mod.rs:339-358]()) has a `state: AssertState` field that determines when it's available.

```mermaid
graph TB
    subgraph "StateFlags Bitflags [src/config/mod.rs]"
        ROLE["StateFlags::ROLE<br/>1 << 0<br/>line 2585"]
        SESSION_EMPTY["StateFlags::SESSION_EMPTY<br/>1 << 1<br/>line 2586"]
        SESSION["StateFlags::SESSION<br/>1 << 2<br/>line 2587"]
        RAG["StateFlags::RAG<br/>1 << 3<br/>line 2588"]
        AGENT["StateFlags::AGENT<br/>1 << 4<br/>line 2589"]
    end
    
    subgraph "Config.state() [src/config/mod.rs:433-454]"
        config_state["Config::state()<br/>Returns StateFlags"]
        check_role{"self.role.is_some() ||<br/>session.role_like().is_some()?<br/>line 439-441"}
        check_session{"self.session.is_some()?<br/>line 442-448"}
        check_empty{"session.is_empty()?<br/>line 444"}
        check_rag{"self.rag.is_some()?<br/>line 449"}
        check_agent{"self.agent.is_some()?<br/>line 450"}
        
        config_state --> check_role
        config_state --> check_session
        config_state --> check_rag
        config_state --> check_agent
        check_session -->|yes| check_empty
        
        check_role -->|yes| ROLE
        check_empty -->|yes| SESSION_EMPTY
        check_empty -->|no| SESSION
        check_rag -->|yes| RAG
        check_agent -->|yes| AGENT
    end
    
    subgraph "AssertState [src/config/mod.rs:2583-2622]"
        AssertState["AssertState enum<br/>line 2583-2592"]
        assert_method["assert(flags: StateFlags) -> bool<br/>line 2594-2622"]
        
        pass_impl["pass() => true<br/>line 2599"]
        bare_impl["bare() => flags.is_empty()<br/>line 2602"]
        true_impl["True(f) => flags.intersects(f)<br/>line 2605"]
        false_impl["False(f) => !flags.intersects(f)<br/>line 2608"]
        truefalse_impl["TrueFalse(t,f) =><br/>flags.intersects(t) &&<br/>!flags.intersects(f)<br/>line 2611-2612"]
        
        AssertState --> assert_method
        assert_method --> pass_impl
        assert_method --> bare_impl
        assert_method --> true_impl
        assert_method --> false_impl
        assert_method --> truefalse_impl
    end
    
    subgraph "Command Filtering [src/repl/mod.rs]"
        ReplCommand_is_valid["ReplCommand::is_valid(flags)<br/>line 355-357<br/>self.state.assert(flags)"]
        completion_filter["ReplCompleter::complete()<br/>src/repl/completer.rs<br/>Filters REPL_COMMANDS"]
        
        ROLE --> ReplCommand_is_valid
        SESSION_EMPTY --> ReplCommand_is_valid
        SESSION --> ReplCommand_is_valid
        RAG --> ReplCommand_is_valid
        AGENT --> ReplCommand_is_valid
        
        assert_method --> ReplCommand_is_valid
        ReplCommand_is_valid --> completion_filter
    end
```

**State-Based Command Filtering**: `Config::state()` ([src/config/mod.rs:433-454]()) computes current `StateFlags` by checking `role`, `session`, `rag`, and `agent` fields. Each `ReplCommand::is_valid()` ([src/repl/mod.rs:355-357]()) calls `self.state.assert(flags)` to determine availability. The `ReplCompleter` filters `REPL_COMMANDS` to show only contextually appropriate commands.

Sources: [src/config/mod.rs:433-454](), [src/config/mod.rs:2583-2622](), [src/repl/mod.rs:339-358](), [src/repl/mod.rs:355-357]()

### AssertState Validation Logic

The `AssertState` enum defines different validation strategies:

| AssertState Type | Logic | Example Use Case |
|-----------------|-------|------------------|
| `pass()` | Always returns `true` | `.help`, `.info`, `.set` |
| `bare()` | Only true if no flags set | `.agent` (requires clean state) |
| `True(flags)` | True if ANY of the flags are set | `.info role` (requires ROLE) |
| `False(flags)` | True if NONE of the flags are set | `.role` (cannot use in SESSION) |
| `TrueFalse(true, false)` | True if any true flag set AND no false flags set | `.edit role` (needs ROLE, not SESSION) |
| `Equal(flags)` | True only if flags match exactly | Unused currently |

Sources: [src/config/mod.rs:2594-2622]()

### Example State Scenarios

1. **Empty State** (no flags):
   - Available: `.help`, `.info`, `.model`, `.role`, `.session`, `.agent`, `.rag`, `.macro`, `.file`, `.set`
   - Hidden: `.exit role`, `.exit session`, `.info agent`, etc.

2. **Role Active** (ROLE flag):
   - Available: All empty state commands + `.info role`, `.save role`, `.exit role`
   - Hidden: `.role` (cannot switch while in role)

3. **Session Active** (SESSION flag):
   - Available: `.info session`, `.empty session`, `.save session`, `.exit session`, `.compress session`
   - Hidden: `.role`, `.session` (already in session)

4. **Agent Active** (AGENT flag):
   - Available: `.info agent`, `.exit agent`, `.starter`, `.edit agent-config`
   - Hidden: `.role`, `.edit config`, `.rag` (agent manages these)

Sources: [src/repl/mod.rs:34-188]()

## Auto-completion System

The REPL provides context-aware auto-completion for commands and their arguments via the `ReplCompleter` component from `src/repl/completer.rs`.

```mermaid
graph TB
    subgraph "Tab Press Flow"
        user_input["User types: .role dev<TAB>"]
        tab_binding["Tab keybinding<br/>ReedlineEvent::Menu or MenuNext<br/>src/repl/mod.rs:298-301"]
        completer_call["ReplCompleter::complete()<br/>src/repl/completer.rs<br/>impl Completer trait"]
    end
    
    subgraph "Completion Logic"
        parse_line["Parse line for command"]
        is_command{"Line starts with '.'?"}
        command_match{"Command recognized?"}
        
        filter_commands["Filter REPL_COMMANDS<br/>by ReplCommand::is_valid(flags)<br/>src/repl/mod.rs:355-357"]
        config_repl_complete["config.read().repl_complete(cmd, args)<br/>src/config/mod.rs:1738-1861"]
    end
    
    subgraph "Argument Sources [Config::repl_complete]"
        role_completion[".role<br/>Config::list_roles(true)<br/>line 1747-1757"]
        model_completion[".model<br/>list_models(config, ModelType::Chat)<br/>line 1762-1770"]
        session_completion[".session<br/>config.list_sessions()<br/>line 1775-1783"]
        rag_completion[".rag<br/>Config::list_rags()<br/>line 1788-1796"]
        agent_completion[".agent<br/>list_agents()<br/>line 1801-1809"]
        macro_completion[".macro<br/>Config::list_macros()<br/>line 1814-1822"]
        set_completion[".set<br/>13 setting keys or values<br/>line 1827-1850"]
        starter_completion[".starter<br/>agent.conversation_starters()<br/>line 1855-1859"]
    end
    
    subgraph "Fuzzy Filtering"
        fuzzy_filter["fuzzy_filter(values, filter_str)<br/>case-insensitive subsequence match<br/>src/config/mod.rs:1865-1876"]
        suggestions["Vec&lt;Suggestion&gt;<br/>value + optional description"]
    end
    
    user_input --> tab_binding
    tab_binding --> completer_call
    completer_call --> parse_line
    
    parse_line --> is_command
    is_command -->|no| filter_commands
    is_command -->|yes| command_match
    
    command_match -->|unknown| filter_commands
    command_match -->|known| config_repl_complete
    
    config_repl_complete --> role_completion
    config_repl_complete --> model_completion
    config_repl_complete --> session_completion
    config_repl_complete --> rag_completion
    config_repl_complete --> agent_completion
    config_repl_complete --> macro_completion
    config_repl_complete --> set_completion
    config_repl_complete --> starter_completion
    
    role_completion --> fuzzy_filter
    model_completion --> fuzzy_filter
    session_completion --> fuzzy_filter
    agent_completion --> fuzzy_filter
    macro_completion --> fuzzy_filter
    
    fuzzy_filter --> suggestions
```

**Completion Flow**: The `ReplCompleter` from `src/repl/completer.rs` parses the line to determine if it's a command or argument. For commands, it filters `REPL_COMMANDS` by calling `ReplCommand::is_valid()` with current state flags. For arguments, it calls `config.repl_complete()` ([src/config/mod.rs:1738-1861]()) which queries appropriate data sources (roles, models, sessions, etc.) and applies `fuzzy_filter()` ([src/config/mod.rs:1865-1876]()) for subsequence matching.

Sources: [src/config/mod.rs:1738-1861](), [src/config/mod.rs:1865-1876](), [src/repl/mod.rs:294-318](), [src/repl/mod.rs:355-357]()

### Completion Sources

Different commands query different data sources for completion:

| Command | Completion Source | Implementation |
|---------|------------------|----------------|
| `.role` | Built-in and custom roles | `Config::list_roles(true)` |
| `.model` | Available chat models | `list_models(config, ModelType::Chat)` |
| `.session` | Saved sessions | `config.list_sessions()` |
| `.rag` | RAG configurations | `Config::list_rags()` |
| `.agent` | Agent definitions | `list_agents()` |
| `.macro` | Macro files | `Config::list_macros()` |
| `.set` | Configuration keys | Hardcoded list of 13 keys |
| `.starter` | Agent conversation starters | `agent.conversation_starters()` |

For `.set` command with two arguments, completion provides valid values for the setting:
- Boolean settings: `true`, `false`
- Model settings: Lists available models of appropriate type
- Numeric settings: Shows current/max values

Sources: [src/config/mod.rs:1738-1861]()

## Syntax Highlighting

The `ReplHighlighter` provides visual feedback by highlighting different parts of the input:

- **Dot commands**: Highlighted when they match known commands
- **Keywords**: Special highlighting for multi-line delimiters (`:::`)
- **Invalid input**: Different styling for unrecognized commands

Sources: [src/repl/highlighter.rs:1-60]() (referenced)

## Keyboard Shortcuts

The REPL supports two keybinding modes configured by `config.keybindings`: **Emacs** (default) or **Vi**. Custom keybindings are added via `Self::extra_keybindings()` ([src/repl/mod.rs:294-318]()).

### Common Keybindings

| Key | ReedlineEvent | Description |
|-----|---------------|-------------|
| `Tab` | `ReedlineEvent::UntilFound([Menu, MenuNext])` | Show menu or cycle forward through completions |
| `Shift+Tab` | `ReedlineEvent::MenuPrevious` | Cycle backwards through completions |
| `Ctrl+C` | Signal handler | Cancel current operation, prints exit hint |
| `Ctrl+D` | Signal handler | Exit the REPL |
| `Ctrl+O` | Reedline buffer editor | Open external editor for input buffer |
| `Ctrl+Enter` | `ReedlineEvent::Edit([InsertNewline])` | Insert newline without submitting |
| `Ctrl+J` | `ReedlineEvent::Edit([InsertNewline])` | Insert newline without submitting |

The keybindings are added to either `default_emacs_keybindings()` or `default_vi_insert_keybindings()` depending on the mode ([src/repl/mod.rs:320-331]()).

### Editor Integration

External editor integration uses `editor.with_buffer_editor(command, temp_file)` ([src/repl/mod.rs:285-291]()):

1. Editor command resolved via `config.editor()` (from `editor` config field, `$EDITOR`, or `$VISUAL`)
2. Press `Ctrl+O` to trigger buffer editor
3. Temporary file created via `temp_file("-repl-", ".md")`
4. Editor opens with current buffer content
5. On save and exit, content loads back into REPL buffer

Sources: [src/repl/mod.rs:294-318](), [src/repl/mod.rs:285-291](), [src/repl/mod.rs:320-331]()

## Integration with Other Systems

The REPL acts as the primary interface to all AIChat subsystems:

```mermaid
graph LR
    subgraph "User Input"
        REPL_INPUT["REPL Input<br/>editor.read_line()"]
    end
    
    subgraph "REPL Commands [src/repl/mod.rs]"
        ROLE_CMD[".role line 424<br/>.prompt line 418"]
        SESSION_CMD[".session line 445<br/>.save session line 511"]
        AGENT_CMD[".agent line 452<br/>.starter line 481"]
        RAG_CMD[".rag line 449<br/>.edit rag-docs line 532"]
        MACRO_CMD[".macro line 582"]
        FILE_CMD[".file line 592"]
    end
    
    subgraph "Config Subsystems [src/config/mod.rs]"
        ROLE_SYS["Role System<br/>use_role() line 768<br/>exit_role() line 877"]
        SESSION_SYS["Session System<br/>use_session() line 1179<br/>exit_session() line 1308"]
        AGENT_SYS["Agent System<br/>use_agent() line 998<br/>exit_agent() line 1126"]
        RAG_SYS["RAG System<br/>use_rag() line 885<br/>exit_rag() line 986"]
        INPUT_SYS["Input System<br/>Input::from_str() src/config/input.rs<br/>Input::from_files_with_spinner()"]
    end
    
    subgraph "Execution [src/repl/mod.rs]"
        ASK_FN["ask()<br/>line 719-759<br/>Recursive function calling"]
        MACRO_EXEC["macro_execute()<br/>src/config/macro.rs<br/>Command sequence execution"]
        LLM_CLIENT["LLM Client<br/>call_chat_completions()<br/>call_chat_completions_streaming()<br/>src/client/mod.rs"]
    end
    
    REPL_INPUT --> ROLE_CMD
    REPL_INPUT --> SESSION_CMD
    REPL_INPUT --> AGENT_CMD
    REPL_INPUT --> RAG_CMD
    REPL_INPUT --> MACRO_CMD
    REPL_INPUT --> FILE_CMD
    
    ROLE_CMD --> ROLE_SYS
    SESSION_CMD --> SESSION_SYS
    AGENT_CMD --> AGENT_SYS
    RAG_CMD --> RAG_SYS
    FILE_CMD --> INPUT_SYS
    MACRO_CMD --> MACRO_EXEC
    
    ROLE_SYS --> ASK_FN
    SESSION_SYS --> ASK_FN
    AGENT_SYS --> ASK_FN
    RAG_SYS --> ASK_FN
    INPUT_SYS --> ASK_FN
    
    ASK_FN --> LLM_CLIENT
    MACRO_EXEC --> REPL_INPUT
```

**REPL System Integration**: Commands in `run_repl_command()` ([src/repl/mod.rs:374-717]()) map to `Config` methods that manage subsystem state. All natural language interactions route through the `ask()` function ([src/repl/mod.rs:719-759]()) for LLM communication via `call_chat_completions()` or `call_chat_completions_streaming()`.

Sources: [src/repl/mod.rs:374-717](), [src/repl/mod.rs:719-759](), [src/config/mod.rs:768-1308]()

### The ask() Function

The `ask()` function ([src/repl/mod.rs:719-759]()) is the central point for LLM interaction in REPL mode. It is marked with `#[async_recursion::async_recursion]` ([src/repl/mod.rs:719]()) to support recursive tool calling.

**Function Signature** ([src/repl/mod.rs:720-725]()):
```rust
async fn ask(
    config: &GlobalConfig,
    abort_signal: AbortSignal,
    mut input: Input,
    with_embeddings: bool,
) -> Result<()>
```

**Execution Flow**:

1. **Empty Check** ([src/repl/mod.rs:726-728]()): Returns early if `input.is_empty()`
2. **Embedding Injection** ([src/repl/mod.rs:729-731]()): If `with_embeddings` is true, calls `input.use_embeddings(abort_signal.clone()).await?` to inject RAG context
3. **Session Compression Wait** ([src/repl/mod.rs:732-734]()): Waits while `config.read().is_compressing_session()` returns true (async spin-wait with 100ms sleep intervals)
4. **Client Creation** ([src/repl/mod.rs:736]()): Creates LLM client via `input.create_client()?`
5. **Before Hook** ([src/repl/mod.rs:737]()): Calls `config.write().before_chat_completion(&input)?` to update `last_message` tracking
6. **Streaming Decision** ([src/repl/mod.rs:738-742]()): Checks `input.stream()` to choose between:
   - `call_chat_completions_streaming(&input, client.as_ref(), abort_signal.clone()).await?` for streaming
   - `call_chat_completions(&input, true, false, client.as_ref(), abort_signal.clone()).await?` for non-streaming
7. **After Hook** ([src/repl/mod.rs:743-745]()): Calls `config.write().after_chat_completion(&input, &output, &tool_results)?`
8. **Tool Calling Recursion** ([src/repl/mod.rs:746-753]()): If `!tool_results.is_empty()`, recursively calls `ask()` with `input.merge_tool_results(output, tool_results)` and `with_embeddings = false` to process tool results
9. **Session Management** ([src/repl/mod.rs:755-756]()): On final return (no tool results), calls:
   - `Config::maybe_autoname_session(config.clone())` - Auto-generates session names if needed
   - `Config::maybe_compress_session(config.clone())` - Compresses session history if threshold exceeded

Sources: [src/repl/mod.rs:719-759]()

## REPL Lifecycle

The main REPL loop is implemented in `Repl::run()` ([src/repl/mod.rs:215-261]()):

### Startup Phase

The `run()` method begins by checking if a welcome message should be displayed:

```rust
if AssertState::False(StateFlags::AGENT | StateFlags::RAG)
    .assert(self.config.read().state())
{
    print!(r#"Welcome to {} {}"#, env!("CARGO_CRATE_NAME"), env!("CARGO_PKG_VERSION"))
}
```

The welcome is suppressed when starting in agent or RAG mode (these contexts have their own banners).

### Main Read Loop

The loop continuously calls `self.editor.read_line(&self.prompt)` ([src/repl/mod.rs:232]()) and matches on the returned `Signal`:

| Signal | Handling | Code Location |
|--------|----------|---------------|
| `Signal::Success(line)` | Reset abort signal, call `run_repl_command()`, render errors | [src/repl/mod.rs:234-246]() |
| `Signal::CtrlC` | Set `abort_signal.set_ctrlc()`, print exit hint | [src/repl/mod.rs:248-250]() |
| `Signal::CtrlD` | Set `abort_signal.set_ctrld()`, break loop | [src/repl/mod.rs:252-255]() |
| Other | No action | [src/repl/mod.rs:256]() |

### Command Execution

For `Signal::Success`:
1. Call `run_repl_command(&self.config, self.abort_signal.clone(), &line).await`
2. Check return value: `Ok(true)` means exit requested
3. Handle errors with `render_error(err)` and print newline

### Exit Cleanup

When the loop breaks (via `Ctrl+D` or `.exit` command):
1. Call `self.config.write().exit_session()?` to save any active session
2. Return `Ok(())` which propagates to `main()`

Sources: [src/repl/mod.rs:215-261]()

### Abort Signal Handling

The REPL uses `AbortSignal` ([src/repl/mod.rs:197]()) to manage interruptions throughout async operations:

**Initialization**: Created via `create_abort_signal()` in `Repl::init()` ([src/repl/mod.rs:205]())

**Signal Detection**:
- `abort_signal.aborted_ctrld()`: Checked at loop start to exit early ([src/repl/mod.rs:229-231]())
- `Signal::CtrlC`: Calls `abort_signal.set_ctrlc()` ([src/repl/mod.rs:249]())
- `Signal::CtrlD`: Calls `abort_signal.set_ctrld()` ([src/repl/mod.rs:253]())

**Reset**: After successful command execution, `abort_signal.reset()` clears flags ([src/repl/mod.rs:235]())

**Propagation**: The `abort_signal` is cloned and passed to:
- `run_repl_command()` for command execution
- `ask()` for LLM interactions
- `Input::from_files_with_spinner()` for file loading
- `Config::use_rag()` for RAG initialization
- `Config::compress_session()` for session compression
- `Config::rebuild_rag()` for RAG rebuilding

These async operations periodically check the abort signal to enable graceful cancellation.

Sources: [src/repl/mod.rs:197](), [src/repl/mod.rs:229-256](), [src/repl/mod.rs:374-717]()

## Command Parsing Details

### parse_command() Function

The `parse_command()` function ([src/repl/mod.rs:780-790]()) uses the `COMMAND_RE` regex ([src/repl/mod.rs:189]()) to extract command and arguments:

**Regex Pattern**: `r"^\s*(\.\S*)\s*"` (leading whitespace, dot, non-whitespace command name)

**Implementation**:
```rust
fn parse_command(line: &str) -> Option<(&str, Option<&str>)> {
    match COMMAND_RE.captures(line) {
        Ok(Some(captures)) => {
            let cmd = captures.get(1)?.as_str();
            let args = line[captures[0].len()..].trim();
            let args = if args.is_empty() { None } else { Some(args) };
            Some((cmd, args))
        }
        _ => None,
    }
}
```

**Parsing Examples**:

| Input | Captures | Result |
|-------|----------|--------|
| `"  .role"` | `"  ."` → `".role"` | `(".role", None)` |
| `"  .role  "` | `"  ."` → `".role"` | `(".role", None)` |
| `".set dry_run true"` | `"."` → `".set"` | `(".set", Some("dry_run true"))` |
| `".prompt \nabc\n"` | `"."` → `".prompt"` | `(".prompt", Some("abc"))` |
| `"hello world"` | No match | `None` |

Sources: [src/repl/mod.rs:780-790](), [src/repl/mod.rs:189]()

### split_args_text() Function

The `split_args_text()` function handles complex argument parsing with quote support:

- Respects single quotes (`'`), double quotes (`"`), and backticks (`` ` ``)
- Handles escaped spaces (on non-Windows)
- Separates file arguments from text using `--` delimiter
- Platform-specific backslash handling

Examples:
```
"file.txt -- hello"              → (["file.txt"], "hello")
"'file 1.txt' file\ 2.txt"       → (["file 1.txt", "file 2.txt"], "")
"src/ Cargo.toml -- analyze"     → (["src/", "Cargo.toml"], "analyze")
```

Sources: [src/repl/mod.rs:799-869]()

---

# Page: Server Mode and HTTP API

# Server Mode and HTTP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/client/model.rs](src/client/model.rs)
- [src/config/input.rs](src/config/input.rs)
- [src/serve.rs](src/serve.rs)

</details>



## Purpose and Scope

This document explains the HTTP server mode in aichat, which exposes OpenAI-compatible REST APIs and web interfaces for interacting with LLMs. Server mode transforms aichat from a CLI tool into a deployable HTTP service that can proxy requests to any configured AI provider.

For information about the other operational modes, see [Command Line (CMD) Mode](#5.1) and [Interactive REPL Mode](#5.2). For details about the client system that server mode uses internally, see [LLM Client System](#7).

**Sources:** [src/serve.rs:1-65](), [README.md:108-145]()

---

## Architecture Overview

Server mode creates a lightweight HTTP server using `hyper` that wraps the existing client system. The `Server` struct maintains a snapshot of the configuration and available resources (models, roles, RAGs) at startup.

### Server Mode System Architecture

```mermaid
graph TB
    CLI["aichat --serve<br/>Entry Point"]
    RunFunc["run function<br/>src/serve.rs:41"]
    
    ServerStruct["Server struct<br/>src/serve.rs:67-106"]
    ConfigSnapshot["Config Snapshot<br/>models, roles, rags"]
    
    TcpListener["TcpListener<br/>tokio::net"]
    HyperServer["hyper_util::server<br/>HTTP/1.1 & HTTP/2"]
    
    HandleMethod["handle method<br/>src/serve.rs:142-196"]
    RouteDispatch["Route Dispatcher"]
    
    CLI --> RunFunc
    RunFunc --> ServerStruct
    RunFunc --> TcpListener
    
    ServerStruct --> ConfigSnapshot
    
    TcpListener --> HyperServer
    HyperServer --> HandleMethod
    HandleMethod --> RouteDispatch
    
    RouteDispatch --> ChatEndpoint["/v1/chat/completions<br/>chat_completions"]
    RouteDispatch --> EmbedEndpoint["/v1/embeddings<br/>embeddings"]
    RouteDispatch --> RerankEndpoint["/v1/rerank<br/>rerank"]
    RouteDispatch --> ModelsEndpoint["/v1/models<br/>list_models"]
    RouteDispatch --> RolesEndpoint["/v1/roles<br/>list_roles"]
    RouteDispatch --> RagsEndpoint["/v1/rags<br/>list_rags"]
    RouteDispatch --> SearchEndpoint["/v1/rags/search<br/>search_rag"]
    RouteDispatch --> PlaygroundEndpoint["/playground<br/>playground_page"]
    RouteDispatch --> ArenaEndpoint["/arena<br/>arena_page"]
    
    ChatEndpoint --> ClientSystem["Client System<br/>init_client"]
    EmbedEndpoint --> ClientSystem
    RerankEndpoint --> ClientSystem
    SearchEndpoint --> RagSystem["RAG System<br/>Config::search_rag"]
    
    style ServerStruct fill:#f9f9f9
    style HandleMethod fill:#f9f9f9
    style ClientSystem fill:#e8e8e8
```

**Sources:** [src/serve.rs:41-65](), [src/serve.rs:67-107](), [src/serve.rs:109-140](), [src/serve.rs:142-196]()

---

## Server Initialization and Lifecycle

The server lifecycle begins with the `run` function and involves several initialization steps before entering the request-handling loop.

### Initialization Process

| Step | Function/Line | Description |
|------|---------------|-------------|
| 1. Address Resolution | [src/serve.rs:42-53]() | Parse CLI address argument or use config default |
| 2. Server Creation | [src/serve.rs:54]() | Instantiate `Server` with config snapshot |
| 3. TCP Binding | [src/serve.rs:55]() | Bind `TcpListener` to resolved address |
| 4. Async Loop Start | [src/serve.rs:56]() | Spawn server loop with graceful shutdown |
| 5. Print Endpoints | [src/serve.rs:57-61]() | Display available API URLs |
| 6. Await Shutdown | [src/serve.rs:62]() | Block on CTRL+C signal |

**Sources:** [src/serve.rs:41-65]()

### Server Struct Construction

The `Server::new` constructor creates a snapshot of the application state at startup:

```mermaid
graph LR
    GlobalConfig["GlobalConfig<br/>Arc&lt;RwLock&lt;Config&gt;&gt;"]
    CloneConfig["config.read().clone()<br/>Static Snapshot"]
    
    GlobalConfig --> CloneConfig
    
    CloneConfig --> DefaultModel["default_model<br/>Insert at index 0"]
    CloneConfig --> AllModels["list_all_models<br/>All provider models"]
    CloneConfig --> AllRoles["Config::all_roles<br/>Built-in + custom"]
    CloneConfig --> AllRags["Config::list_rags<br/>Available RAG names"]
    CloneConfig --> NoFunctions["Functions::default()<br/>Disabled for API"]
    
    DefaultModel --> ModelsJSON["models: Vec&lt;Value&gt;<br/>OpenAI-compatible format"]
    AllModels --> ModelsJSON
    AllRoles --> RolesJSON["roles: Vec&lt;Role&gt;"]
    AllRags --> RagsJSON["rags: Vec&lt;String&gt;"]
    
    ModelsJSON --> ServerStruct["Server struct"]
    RolesJSON --> ServerStruct
    RagsJSON --> ServerStruct
    NoFunctions --> ServerStruct
```

**Sources:** [src/serve.rs:74-107]()

**Key Details:**
- **Functions Disabled**: [src/serve.rs:77]() sets `config.functions = Functions::default()` to prevent security risks from external command execution via API
- **Default Model**: [src/serve.rs:79-80]() creates a special model with ID `"default"` that maps to the configured default model
- **Model Format**: [src/serve.rs:82-100]() transforms internal `Model` structs into OpenAI-compatible JSON objects with fields like `id`, `object`, and `owned_by`

---

## HTTP API Endpoints

### Chat Completions API

The `/v1/chat/completions` endpoint provides OpenAI-compatible chat completions with support for streaming, function calling, and multiple models.

#### Chat Completions Request Flow

```mermaid
graph TB
    HTTPRequest["POST /v1/chat/completions<br/>ChatCompletionsReqBody"]
    ParseBody["Parse JSON Body<br/>src/serve.rs:262-278"]
    ParseMessages["parse_messages<br/>src/serve.rs:816-914"]
    ParseTools["parse_tools<br/>src/serve.rs:916-935"]
    
    HTTPRequest --> ParseBody
    ParseBody --> ParseMessages
    ParseBody --> ParseTools
    
    ParseMessages --> ValidateMessages["Validate Message Roles<br/>system/user/assistant/tool"]
    ParseMessages --> HandleToolResults["Aggregate tool_calls & tool results<br/>src/serve.rs:818-902"]
    
    ModelSelection["Model Selection<br/>src/serve.rs:291-301"]
    ParseBody --> ModelSelection
    ModelSelection --> DefaultCheck{"model == 'default'?"}
    DefaultCheck -->|Yes| UseDefault["Use config.model"]
    DefaultCheck -->|No| SetModel["config.write().set_model()"]
    
    InitClient["init_client(&config, None)<br/>src/serve.rs:303"]
    UseDefault --> InitClient
    SetModel --> InitClient
    
    InitClient --> SetMaxTokens["client.model_mut()<br/>.set_max_tokens<br/>src/serve.rs:304-306"]
    
    BuildData["ChatCompletionsData<br/>src/serve.rs:315-321"]
    ParseMessages --> BuildData
    ParseTools --> BuildData
    SetMaxTokens --> BuildData
    
    StreamCheck{"stream == true?"}
    BuildData --> StreamCheck
    
    StreamCheck -->|Yes| StreamPath["Streaming Response Path<br/>src/serve.rs:323-452"]
    StreamCheck -->|No| BlockingPath["Blocking Response Path<br/>src/serve.rs:453-467"]
```

**Sources:** [src/serve.rs:261-468]()

#### Request Body Schema

**ChatCompletionsReqBody** ([src/serve.rs:585-595]()):

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `model` | String | Yes | Model ID (e.g., `"claude:claude-3-5-sonnet"` or `"default"`) |
| `messages` | Vec\<Value\> | Yes | Array of message objects with `role` and `content` |
| `temperature` | Option\<f64\> | No | Sampling temperature (0.0-2.0) |
| `top_p` | Option\<f64\> | No | Nucleus sampling threshold |
| `max_tokens` | Option\<isize\> | No | Maximum output tokens |
| `stream` | bool | No | Enable streaming response (default: false) |
| `tools` | Option\<Vec\<Value\>\> | No | Function calling tool definitions |

#### Response Format

**Non-streaming** ([src/serve.rs:742-801]()):
```json
{
  "id": "chatcmpl-123456789",
  "object": "chat.completion",
  "created": 1234567890,
  "model": "claude:claude-3-5-sonnet",
  "choices": [{
    "index": 0,
    "message": {
      "role": "assistant",
      "content": "Response text"
    },
    "finish_reason": "stop"
  }],
  "usage": {
    "prompt_tokens": 10,
    "completion_tokens": 20,
    "total_tokens": 30
  }
}
```

**Streaming** (Server-Sent Events, [src/serve.rs:652-730]()):
- Content-Type: `text/event-stream`
- Each chunk: `data: {json}\n\n`
- Final chunk: `data: [DONE]\n\n`

**Sources:** [src/serve.rs:261-468](), [src/serve.rs:585-595](), [src/serve.rs:742-801]()

---

### Message Parsing Logic

The `parse_messages` function ([src/serve.rs:816-914]()) converts OpenAI-format messages into aichat's internal `Message` representation with special handling for function calling.

#### Message Type Handling

```mermaid
graph TB
    MessageArray["messages: Vec&lt;Value&gt;"]
    
    MessageArray --> SystemMsg["role: 'system'<br/>MessageRole::System"]
    MessageArray --> UserMsg["role: 'user'<br/>MessageRole::User"]
    MessageArray --> AssistantMsg["role: 'assistant'"]
    MessageArray --> ToolMsg["role: 'tool'"]
    
    AssistantMsg --> HasToolCalls{"Has tool_calls?"}
    HasToolCalls -->|No| SimpleAssist["MessageRole::Assistant<br/>MessageContent::Text"]
    HasToolCalls -->|Yes| StoreToolCalls["Store tool_calls metadata<br/>Wait for tool results"]
    
    ToolMsg --> MatchToolCall["Match with pending tool_calls<br/>by tool_call_id"]
    MatchToolCall --> BuildToolResult["ToolResult::new<br/>ToolCall + Value"]
    BuildToolResult --> CheckComplete{"All tools complete?"}
    CheckComplete -->|Yes| MessageToolCalls["MessageRole::Assistant<br/>MessageContent::ToolCalls"]
    CheckComplete -->|No| ContinueAccum["Continue accumulating"]
    
    SystemMsg --> Output["Vec&lt;Message&gt;"]
    UserMsg --> Output
    SimpleAssist --> Output
    MessageToolCalls --> Output
```

**Sources:** [src/serve.rs:816-914]()

**Key Behaviors:**
- **Tool Call Aggregation**: [src/serve.rs:849-867]() accumulates assistant messages with `tool_calls` arrays
- **Tool Result Matching**: [src/serve.rs:872-902]() matches subsequent `tool` role messages to pending tool calls by `tool_call_id`
- **Content Flexibility**: [src/serve.rs:822-836]() supports `content` as string, array, or null

---

### Streaming Architecture

Streaming responses use an unbounded channel to communicate between the client call and the HTTP response stream.

```mermaid
graph TB
    ClientCall["client.chat_completions_<br/>streaming_inner<br/>Async Task 1"]
    SseHandler["SseHandler<br/>sse_tx: UnboundedSender"]
    Channel["UnboundedChannel<br/>sse_tx/sse_rx"]
    MapEvent["map_event Function<br/>Async Task 2"]
    ResChannel["UnboundedChannel<br/>tx/rx"]
    HTTPStream["StreamBody&lt;Frame&lt;Bytes&gt;&gt;<br/>HTTP Response"]
    
    ClientCall --> SseHandler
    SseHandler --> Channel
    Channel --> MapEvent
    
    MapEvent --> FirstCheck{"is_first?"}
    FirstCheck -->|Yes| SendFirst["tx.send(ResEvent::First)<br/>Set is_first = false"]
    FirstCheck -->|No| Continue
    
    SendFirst --> ProcessEvent
    Continue --> ProcessEvent["Process SseEvent"]
    
    ProcessEvent --> TextEvent["SseEvent::Text<br/>tx.send(ResEvent::Text)"]
    ProcessEvent --> DoneEvent["SseEvent::Done<br/>tx.send(ResEvent::Done)"]
    
    TextEvent --> ResChannel
    DoneEvent --> ResChannel
    
    ResChannel --> FilterMap["filter_map<br/>src/serve.rs:419-445"]
    FilterMap --> TextFrame["create_text_frame<br/>src/serve.rs:652-665"]
    FilterMap --> ToolCallsFrame["create_tool_calls_frame<br/>src/serve.rs:667-719"]
    FilterMap --> DoneFrame["create_done_frame<br/>src/serve.rs:721-730"]
    
    TextFrame --> HTTPStream
    ToolCallsFrame --> HTTPStream
    DoneFrame --> HTTPStream
```

**Sources:** [src/serve.rs:323-452]()

**Stream Event Types** ([src/serve.rs:618-624]()):

| ResEvent Variant | Purpose | Maps To |
|------------------|---------|---------|
| `First(Option<String>)` | First event, optionally with error | Triggers response start |
| `Text(String)` | Content chunk | `data: {...delta...}\n\n` |
| `ToolCalls(Vec<ToolCall>)` | Function calls | Tool call delta frames |
| `Done` | End of stream | `finish_reason` + `[DONE]` |

**No-Stream Fallback** ([src/serve.rs:358-378]()): If `client.model().no_stream()` returns true, the system automatically falls back to non-streaming mode, wraps the result, and sends it through the same channel.

---

### Embeddings API

The `/v1/embeddings` endpoint generates vector embeddings using configured embedding models.

#### Embeddings Flow

```mermaid
graph LR
    Request["POST /v1/embeddings<br/>EmbeddingsReqBody"]
    ParseBody["Parse Request<br/>src/serve.rs:471-482"]
    
    Request --> ParseBody
    
    ParseBody --> InputType{"input type?"}
    InputType -->|Single| SingleText["texts = vec![input]"]
    InputType -->|Multiple| MultipleTexts["texts = input"]
    
    ParseBody --> RetrieveModel["Model::retrieve_model<br/>ModelType::Embedding<br/>src/serve.rs:486-487"]
    
    RetrieveModel --> InitClient["init_client(&config,<br/>Some(embedding_model))"]
    
    SingleText --> EmbedData["EmbeddingsData<br/>query: false<br/>texts: Vec&lt;String&gt;"]
    MultipleTexts --> EmbedData
    
    InitClient --> CallEmbeddings["client.embeddings(&data)<br/>src/serve.rs:494-499"]
    EmbedData --> CallEmbeddings
    
    CallEmbeddings --> FormatResponse["Format as OpenAI JSON<br/>src/serve.rs:500-523"]
```

**Sources:** [src/serve.rs:470-524]()

**Request Body** ([src/serve.rs:597-608]()):
- `input`: Single string or array of strings
- `model`: Embedding model ID (e.g., `"openai:text-embedding-3-small"`)

**Response Format**:
```json
{
  "object": "list",
  "data": [
    {
      "object": "embedding",
      "embedding": [0.123, -0.456, ...],
      "index": 0
    }
  ],
  "model": "openai:text-embedding-3-small",
  "usage": {
    "prompt_tokens": 0,
    "total_tokens": 0
  }
}
```

---

### Rerank API

The `/v1/rerank` endpoint scores document relevance to a query using reranker models.

**Request Flow** ([src/serve.rs:526-576]()):

```mermaid
graph LR
    Request["POST /v1/rerank"]
    ParseBody["RerankReqBody<br/>src/serve.rs:610-616"]
    
    Request --> ParseBody
    
    ParseBody --> Fields["model: String<br/>query: String<br/>documents: Vec&lt;String&gt;<br/>top_n: Option&lt;usize&gt;"]
    
    Fields --> DefaultTopN["top_n.unwrap_or<br/>(documents.len())"]
    
    Fields --> RetrieveModel["Model::retrieve_model<br/>ModelType::Reranker"]
    RetrieveModel --> InitClient["init_client(&config,<br/>Some(reranker_model))"]
    
    InitClient --> CallRerank["client.rerank(&RerankData)<br/>src/serve.rs:550-556"]
    DefaultTopN --> CallRerank
    
    CallRerank --> FormatResults["Format Results<br/>src/serve.rs:558-575"]
    FormatResults --> Response["JSON with index,<br/>relevance_score,<br/>document"]
```

**Sources:** [src/serve.rs:526-576](), [src/serve.rs:610-616]()

**Response Format**:
```json
{
  "id": "uuid",
  "results": [
    {
      "index": 0,
      "relevance_score": 0.95,
      "document": "Original document text"
    }
  ]
}
```

---

### Resource Listing Endpoints

Three simple endpoints expose available resources without requiring model inference.

| Endpoint | Method | Response Field | Source |
|----------|--------|----------------|--------|
| `/v1/models` | GET | `data: Vec<ModelData>` | [src/serve.rs:212-218]() |
| `/v1/roles` | GET | `data: Vec<Role>` | [src/serve.rs:220-226]() |
| `/v1/rags` | GET | `data: Vec<String>` | [src/serve.rs:228-234]() |

**Model List Format**: Each model includes OpenAI-compatible metadata ([src/serve.rs:86-98]()):
- `id`: Full model ID (e.g., `"openai:gpt-4"`)
- `object`: Always `"model"`
- `owned_by`: Client/provider name
- All fields from `ModelData` (max_tokens, pricing, capabilities)

---

### RAG Search Endpoint

The `/v1/rags/search` endpoint performs hybrid search on a RAG corpus without generating a completion.

**Search Flow** ([src/serve.rs:236-259]()):

```mermaid
graph TB
    Request["POST /v1/rags/search<br/>SearchRagReqBody"]
    ParseBody["name: String<br/>input: String<br/>src/serve.rs:242-243"]
    
    Request --> ParseBody
    ParseBody --> RagPath["config.read()<br/>.rag_file(&name)"]
    RagPath --> LoadRag["Rag::load(&config,<br/>&name, &rag_path)<br/>src/serve.rs:250"]
    
    LoadRag --> SearchRag["Config::search_rag<br/>(&config, &rag, &input,<br/>abort_signal)<br/>src/serve.rs:252"]
    
    SearchRag --> RagResult["Enhanced context string<br/>with relevant chunks"]
    
    RagResult --> JSONResponse["{'data': rag_result}"]
```

**Sources:** [src/serve.rs:236-259](), [src/serve.rs:579-583]()

---

## Web Interfaces

Server mode includes two HTML-based web interfaces served as static assets.

### Playground and Arena Pages

| Interface | Endpoint | Asset | Purpose |
|-----------|----------|-------|---------|
| **LLM Playground** | `/playground` or `/playground.html` | [src/serve.rs:36]() | Single-model chat interface |
| **LLM Arena** | `/arena` or `/arena.html` | [src/serve.rs:37]() | Side-by-side model comparison |

**Implementation** ([src/serve.rs:198-210]()):
- Both endpoints return static HTML with `Content-Type: text/html; charset=utf-8`
- HTML is embedded at compile time using `include_bytes!` macro
- Arena accepts `?num=N` query parameter to set number of models for comparison

**Sources:** [src/serve.rs:36-37](), [src/serve.rs:172-175](), [src/serve.rs:198-210]()

---

## Cross-Origin Resource Sharing (CORS)

All endpoints include permissive CORS headers to enable browser-based clients.

**CORS Configuration** ([src/serve.rs:637-650]()):

| Header | Value | Purpose |
|--------|-------|---------|
| `Access-Control-Allow-Origin` | `*` | Allow all origins |
| `Access-Control-Allow-Methods` | `GET,POST,PUT,PATCH,DELETE` | Permit common methods |
| `Access-Control-Allow-Headers` | `Content-Type,Authorization` | Allow standard headers |

**OPTIONS Handling** ([src/serve.rs:150-155]()): Pre-flight `OPTIONS` requests return `204 No Content` with CORS headers.

**Sources:** [src/serve.rs:150-155](), [src/serve.rs:637-650]()

---

## Error Handling and Logging

The server uses a consistent error handling pattern with structured logging.

### Error Response Format

**ret_err Function** ([src/serve.rs:803-814]()):
```json
{
  "error": {
    "message": "Error description",
    "type": "invalid_request_error"
  }
}
```

### Status Code Logic

The `handle` method ([src/serve.rs:142-196]()) sets HTTP status codes based on error type:

| Condition | Status Code | Description |
|-----------|-------------|-------------|
| Route not found | 404 NOT_FOUND | Path doesn't match any endpoint |
| Successful response | 200 OK | Normal operation |
| Error during processing | 400 BAD_REQUEST | Parse or validation error |

### Logging

Request logging occurs at two levels ([src/serve.rs:182-190]()):
- **Success**: `info!("{method} {uri} {status}")`
- **Error**: `error!("{method} {uri} {status} {err}")`

**Sources:** [src/serve.rs:142-196](), [src/serve.rs:803-814]()

---

## OpenAI API Compatibility

The server implements a subset of the OpenAI API specification with extensions for additional model types.

### Compatibility Matrix

| OpenAI Endpoint | aichat Equivalent | Notes |
|-----------------|-------------------|-------|
| `/v1/chat/completions` | `/v1/chat/completions` | Full compatibility including streaming and tools |
| `/v1/embeddings` | `/v1/embeddings` | Compatible request/response format |
| `/v1/models` | `/v1/models` | Extended with aichat-specific fields |
| - | `/v1/rerank` | aichat extension for reranker models |
| - | `/v1/roles` | aichat extension for role management |
| - | `/v1/rags` | aichat extension for RAG resources |

### Model ID Format

**Default Model Mapping** ([src/serve.rs:79-80](), [src/serve.rs:291-297]()):
- Client can use `"default"` as model ID
- Maps to `config.model` at request time
- Allows dynamic model changes without client code updates

**Full Model IDs** ([src/client/model.rs:91-97]()):
- Format: `<client_name>:<model_name>`
- Example: `"openai:gpt-4"`, `"claude:claude-3-5-sonnet"`
- Client name omitted if model has no specific name

**Sources:** [src/serve.rs:79-80](), [src/serve.rs:291-301](), [src/client/model.rs:91-97]()

---

## Graceful Shutdown

The server supports graceful shutdown via CTRL+C signal handling.

**Shutdown Flow** ([src/serve.rs:62-64](), [src/serve.rs:626-630]()):

```mermaid
graph LR
    TokioSpawn["tokio::spawn<br/>Server Loop"]
    OneShotChannel["oneshot::channel<br/>(tx, rx)"]
    
    TokioSpawn --> ListenLoop["Accept Connections<br/>Loop"]
    OneShotChannel --> ShutdownGuard["Shutdown::new<br/>tokio_graceful"]
    
    ShutdownGuard --> GuardCheck["tokio::select!<br/>listen vs guard"]
    ListenLoop --> GuardCheck
    
    MainThread["Main Thread"] --> AwaitSignal["shutdown_signal().await<br/>tokio::signal::ctrl_c()"]
    AwaitSignal --> SendShutdown["stop_server.send(())"]
    
    SendShutdown --> OneShotChannel
    OneShotChannel --> GuardCheck
    GuardCheck --> BreakLoop["Break Server Loop"]
```

**Sources:** [src/serve.rs:62-64](), [src/serve.rs:109-140](), [src/serve.rs:626-630]()

**Key Mechanisms:**
- **Oneshot Channel** ([src/serve.rs:110]()): Main thread sends shutdown signal to server task
- **tokio_graceful** ([src/serve.rs:112-113]()): Ensures in-flight requests complete before shutdown
- **CTRL+C Handler** ([src/serve.rs:626-630]()): Captures interrupt signal asynchronously

---

# Page: Input Processing Pipeline

# Input Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/model.rs](src/client/model.rs)
- [src/config/input.rs](src/config/input.rs)
- [src/config/mod.rs](src/config/mod.rs)
- [src/serve.rs](src/serve.rs)

</details>



This page documents the input processing pipeline in aichat, which transforms user input from diverse sources (text, files, URLs, external commands, protocol paths, last AI reply) into API-ready message structures. The pipeline handles document loading, media encoding, RAG context enhancement, and token limit validation before sending requests to LLM providers.

For information about how RAG search enhances input with document context, see [RAG System](#9). For details on message rendering and output display, see [Rendering and Output System](#10). For agent-specific input handling, see [AI Agents](#8).

## Input Structure and Core Responsibilities

The `Input` struct [src/config/input.rs:18-34]() serves as the central data structure for all user input throughout the system. It encapsulates the original user text, loaded documents, media files, RAG context patches, tool call history, and role configuration.

```rust
pub struct Input {
    config: GlobalConfig,
    text: String,                           // Processed text content
    raw: (String, Vec<String>),            // Original text + file paths
    patched_text: Option<String>,           // RAG-enhanced text
    last_reply: Option<String>,             // Previous AI response
    continue_output: Option<String>,        // For multi-turn continuations
    regenerate: bool,                       // Regeneration flag
    medias: Vec<String>,                    // Base64 data URLs
    data_urls: HashMap<String, String>,     // Hash -> original path mapping
    tool_calls: Option<MessageContentToolCalls>,  // Tool execution results
    role: Role,                             // Active role configuration
    rag_name: Option<String>,               // Active RAG name
    with_session: bool,                     // Session context flag
    with_agent: bool,                       // Agent context flag
}
```

The `Input` struct provides several key operations:

- **Construction**: `from_str()` for plain text, `from_files()` for multi-source input
- **RAG Enhancement**: `use_embeddings()` patches input with retrieved documents
- **Message Building**: `build_messages()` constructs the final message list
- **Client Preparation**: `prepare_completion_data()` creates API request data
- **Tool Integration**: `merge_tool_results()` combines tool execution outputs

**Sources:** [src/config/input.rs:18-375]()

## Input Construction Flow

The following diagram shows the complete flow from user input to Input object creation:

```mermaid
graph TB
    subgraph "Input Construction Entry Points"
        from_str["Input::from_str<br/>(Plain text only)"]
        from_files["Input::from_files<br/>(Multi-source)"]
        from_files_spinner["Input::from_files_with_spinner<br/>(With progress indicator)"]
    end
    
    subgraph "Path Resolution"
        resolve_paths["resolve_paths()<br/>Categorize input sources"]
        
        raw_paths["raw_paths: Vec&lt;String&gt;<br/>(For display)"]
        local_paths["local_paths: Vec&lt;String&gt;<br/>(File system)"]
        remote_urls["remote_urls: Vec&lt;String&gt;<br/>(HTTP/HTTPS)"]
        external_cmds["external_cmds: Vec&lt;String&gt;<br/>(Backtick-wrapped)"]
        protocol_paths["protocol_paths: Vec&lt;String&gt;<br/>(loader:resource)"]
        with_last_reply["with_last_reply: bool<br/>(%% reference)"]
    end
    
    subgraph "Document Loading"
        load_documents["load_documents()"]
        
        expand_glob["expand_glob_paths<br/>(Wildcard expansion)"]
        load_file["load_file<br/>(Document loaders)"]
        read_media["read_media_to_data_url<br/>(Base64 encoding)"]
        fetch_url["fetch_with_loaders<br/>(Remote fetching)"]
        run_cmd["duct::cmd<br/>(Shell execution)"]
        load_protocol["load_protocol_path<br/>(Protocol handlers)"]
    end
    
    subgraph "Content Aggregation"
        aggregate["Text Aggregation"]
        media_list["medias: Vec&lt;String&gt;"]
        data_url_map["data_urls: HashMap"]
        documents["documents: Vec"]
    end
    
    subgraph "Input Object"
        input_obj["Input struct<br/>Ready for processing"]
    end
    
    from_str --> input_obj
    from_files --> resolve_paths
    from_files_spinner --> from_files
    
    resolve_paths --> raw_paths
    resolve_paths --> local_paths
    resolve_paths --> remote_urls
    resolve_paths --> external_cmds
    resolve_paths --> protocol_paths
    resolve_paths --> with_last_reply
    
    local_paths --> load_documents
    remote_urls --> load_documents
    external_cmds --> load_documents
    protocol_paths --> load_documents
    
    load_documents --> expand_glob
    load_documents --> run_cmd
    
    expand_glob --> load_file
    expand_glob --> read_media
    
    load_documents --> fetch_url
    load_documents --> load_protocol
    
    load_file --> documents
    read_media --> media_list
    fetch_url --> documents
    run_cmd --> documents
    load_protocol --> documents
    
    documents --> aggregate
    media_list --> aggregate
    aggregate --> data_url_map
    
    with_last_reply --> aggregate
    aggregate --> input_obj
```

**Sources:** [src/config/input.rs:37-137](), [src/config/input.rs:397-503]()

## Six Input Source Types

The `resolve_paths` function [src/config/input.rs:397-439]() categorizes input paths into six distinct types:

| Source Type | Syntax | Detection Logic | Example |
|-------------|--------|-----------------|---------|
| **Plain Text** | Direct string | N/A (from_str) | `"What is Rust?"` |
| **Last AI Reply** | `%%` | Exact match `"%%"` | `%% -- summarize this` |
| **External Command** | `` `command` `` | Starts with `` ` `` and ends with `` ` `` | `` `ls -la` `` |
| **Remote URL** | `http(s)://...` | `is_url(&path)` | `https://example.com/doc.pdf` |
| **Protocol Path** | `loader:resource` | `is_loader_protocol()` | `jina:https://example.com` |
| **Local File** | `/path/to/file` or `~/file` | Everything else | `~/docs/*.md` |

### Last Reply Reference (`%%`)

When the user includes `%%` in their input, the system retrieves the last AI response from `config.last_message` and appends it to the input text [src/config/input.rs:80-94](). This enables users to reference previous responses without copying text manually.

### External Command Execution

Commands wrapped in backticks are executed via the shell using `duct::cmd` [src/config/input.rs:456-463](). The command output (stdout + stderr) is captured and included as document content:

```rust
let output = duct::cmd(&SHELL.cmd, &[&SHELL.arg, &cmd])
    .stderr_to_stdout()
    .unchecked()
    .read()
    .unwrap_or_else(|err| err.to_string());
files.push(("CMD", cmd, output));
```

### Protocol Paths and Document Loaders

Protocol paths use the syntax `loader:resource`, where `loader` is a registered document loader defined in `config.document_loaders` [src/config/mod.rs:137](). For example, `jina:https://example.com` uses the `jina` loader to fetch and process the URL. The `load_protocol_path` function [src/config/input.rs:492-500]() delegates to the appropriate loader implementation.

**Sources:** [src/config/input.rs:397-439](), [src/config/input.rs:441-503]()

## Document Loading Pipeline

The following diagram details the document loading process for each input source type:

```mermaid
graph TB
    subgraph "Local File Processing"
        glob["expand_glob_paths<br/>(Wildcard matching)"]
        check_image["is_image()<br/>Check extension"]
        
        read_file["load_file()<br/>Apply document loader"]
        encode_media["read_media_to_data_url()<br/>Base64 + MIME type"]
        
        glob --> check_image
        check_image -->|Image| encode_media
        check_image -->|Document| read_file
    end
    
    subgraph "Remote URL Processing"
        fetch["fetch_with_loaders()"]
        determine_type["Determine content type<br/>by extension"]
        
        fetch --> determine_type
        determine_type -->|MEDIA_URL_EXTENSION| encode_url_media["Store as data URL"]
        determine_type -->|Other| store_doc["Store as document"]
    end
    
    subgraph "External Command Processing"
        execute["duct::cmd()"]
        capture["Capture stdout + stderr"]
        
        execute --> capture
    end
    
    subgraph "Protocol Path Processing"
        parse_protocol["Parse loader:resource"]
        invoke_loader["Invoke registered loader"]
        
        parse_protocol --> invoke_loader
    end
    
    subgraph "Output Collections"
        files["files: Vec&lt;(kind, path, contents)&gt;"]
        medias["medias: Vec&lt;String&gt;<br/>(Base64 data URLs)"]
        data_urls["data_urls: HashMap&lt;hash, path&gt;"]
    end
    
    read_file --> files
    encode_media --> medias
    encode_media --> data_urls
    store_doc --> files
    encode_url_media --> medias
    encode_url_media --> data_urls
    capture --> files
    invoke_loader --> files
```

### Media File Handling

Images (png, jpeg, jpg, webp, gif) are converted to base64-encoded data URLs [src/config/input.rs:523-540](). The system:

1. Detects image files by extension using `is_image()` [src/config/input.rs:517-521]()
2. Reads the binary content
3. Determines MIME type from extension
4. Base64-encodes the content
5. Constructs a data URL: `data:{mime_type};base64,{encoded_image}`
6. Stores the hash-to-path mapping for display purposes

The `data_urls` HashMap [src/config/input.rs:28]() maps SHA256 hashes of data URLs back to their original file paths, enabling user-friendly display in the UI via `resolve_data_url()` [src/config/input.rs:505-515]().

### Glob Expansion

Local file paths support glob patterns (e.g., `*.md`, `**/*.txt`). The `expand_glob_paths` function (referenced in utils) recursively expands wildcards and returns all matching file paths [src/config/input.rs:465]().

**Sources:** [src/config/input.rs:441-503](), [src/config/input.rs:517-540]()

## RAG Context Enhancement

The `use_embeddings` method [src/config/input.rs:195-206]() integrates Retrieval Augmented Generation by searching the active RAG corpus and patching the input text with relevant document excerpts:

```mermaid
graph LR
    input_text["Input text"]
    check_rag{"Active RAG<br/>exists?"}
    search["Config::search_rag()<br/>Hybrid search + reranking"]
    patch["patched_text<br/>(RAG template filled)"]
    skip["No patching"]
    
    input_text --> check_rag
    check_rag -->|Yes| search
    check_rag -->|No| skip
    search --> patch
```

The RAG template [src/config/mod.rs:75-92]() wraps the original query with retrieved context:

```xml
<context>
__CONTEXT__
</context>

<rules>
- If you don't know, just say so.
- If you are not sure, ask for clarification.
...
</rules>

<user_query>
__INPUT__
</user_query>
```

The `patched_text` field stores this enhanced input, while the original `text` field remains unchanged. The `text()` method [src/config/input.rs:151-156]() returns `patched_text` if available, otherwise `text`.

**Sources:** [src/config/input.rs:195-206](), [src/config/mod.rs:75-92]()

## Message Building Architecture

The `build_messages` method [src/config/input.rs:252-265]() constructs the final message list that will be sent to the LLM API. The message structure depends on whether a session or agent is active:

```mermaid
graph TB
    build_messages["Input::build_messages()"]
    
    check_session{"with_session<br/>flag set?"}
    check_tool{"tool_calls<br/>present?"}
    
    session_build["session.build_messages(input)"]
    role_build["role.build_messages(input)"]
    
    append_tool["Append MessageContent::ToolCalls"]
    final_msgs["Final message list"]
    
    build_messages --> check_session
    check_session -->|Yes| session_build
    check_session -->|No| role_build
    
    session_build --> check_tool
    role_build --> check_tool
    
    check_tool -->|Yes| append_tool
    check_tool -->|No| final_msgs
    append_tool --> final_msgs
```

### Message Construction Logic

The message building process follows this hierarchy:

1. **Session Messages** [src/config/input.rs:253-254](): If `with_session` is true, `session.build_messages()` constructs messages from the session history, incorporating the current input
2. **Role Messages** [src/config/input.rs:256](): Otherwise, `role.build_messages()` constructs messages based on the role's system prompt and the current input
3. **Tool Call Appending** [src/config/input.rs:258-263](): If `tool_calls` is present, an assistant message with `MessageContent::ToolCalls` is appended

### Tool Result Integration

The `merge_tool_results` method [src/config/input.rs:212-220]() combines function execution outputs with the input:

```rust
pub fn merge_tool_results(mut self, output: String, tool_results: Vec<ToolResult>) -> Self {
    match self.tool_calls.as_mut() {
        Some(exist_tool_results) => {
            exist_tool_results.merge(tool_results, output);
        }
        None => self.tool_calls = Some(MessageContentToolCalls::new(tool_results, output)),
    }
    self
}
```

This enables recursive tool calling where the LLM can request multiple function executions across turns. See [Recursive Tool Calling Flow](#12) for details.

**Sources:** [src/config/input.rs:252-265](), [src/config/input.rs:212-220]()

## Token Management and Validation

The `prepare_completion_data` method [src/config/input.rs:233-250]() creates the API request data with token limit validation:

```mermaid
graph TB
    prepare["prepare_completion_data()"]
    
    build["build_messages()"]
    patch["patch_messages()<br/>Model-specific adjustments"]
    guard["model.guard_max_input_tokens()"]
    
    check_limit{"total_tokens >=<br/>max_input_tokens?"}
    
    create_data["Create ChatCompletionsData"]
    error["Bail: Exceed max_input_tokens"]
    
    prepare --> build
    build --> patch
    patch --> guard
    
    guard --> check_limit
    check_limit -->|No| create_data
    check_limit -->|Yes| error
    
    create_data --> temperature["Apply temperature"]
    create_data --> top_p["Apply top_p"]
    create_data --> functions["Select functions"]
    create_data --> stream["Set stream flag"]
```

### Token Calculation

The `Model::total_tokens` method [src/client/model.rs:271-282]() calculates the total token count for a message list:

```rust
pub fn total_tokens(&self, messages: &[Message]) -> usize {
    if messages.is_empty() {
        return 0;
    }
    let num_messages = messages.len();
    let message_tokens = self.messages_tokens(messages);
    if messages[num_messages - 1].role.is_user() {
        num_messages * PER_MESSAGES_TOKENS + message_tokens
    } else {
        (num_messages - 1) * PER_MESSAGES_TOKENS + message_tokens
    }
}
```

The calculation includes:
- Per-message overhead: `PER_MESSAGES_TOKENS = 5` [src/client/model.rs:15]()
- Message content tokens (estimated via `estimate_token_length`)
- Basis tokens: `BASIS_TOKENS = 2` [src/client/model.rs:16]()

For assistant messages (except the last one), the system strips `` tags before counting tokens [src/client/model.rs:241-243](), as these are not typically sent to the API.

### Token Limit Enforcement

The `guard_max_input_tokens` method [src/client/model.rs:284-292]() enforces the model's maximum input token limit:

```rust
pub fn guard_max_input_tokens(&self, messages: &[Message]) -> Result<()> {
    let total_tokens = self.total_tokens(messages) + BASIS_TOKENS;
    if let Some(max_input_tokens) = self.data.max_input_tokens {
        if total_tokens >= max_input_tokens {
            bail!("Exceed max_input_tokens limit")
        }
    }
    Ok(())
}
```

If the limit is exceeded, the request fails with an error. Session compression [src/config/mod.rs:1224-1285]() can reduce message count when thresholds are reached.

**Sources:** [src/config/input.rs:233-250](), [src/client/model.rs:271-292](), [src/client/model.rs:234-269]()

## Client Creation and API Invocation

The `create_client` method [src/config/input.rs:222-224]() instantiates the appropriate client implementation based on the active model:

```rust
pub fn create_client(&self) -> Result<Box<dyn Client>> {
    init_client(&self.config, Some(self.role().model().clone()))
}
```

The `init_client` function [src/client/mod.rs]() (referenced but not shown) uses the model's `client_name` to dispatch to the correct provider implementation (OpenAI, Gemini, Claude, etc.). See [LLM Client System](#7) for details on the client abstraction.

The `fetch_chat_text` helper [src/config/input.rs:226-231]() provides a simple interface for non-streaming text retrieval:

```rust
pub async fn fetch_chat_text(&self) -> Result<String> {
    let client = self.create_client()?;
    let text = client.chat_completions(self.clone()).await?.text;
    let text = strip_think_tag(&text).to_string();
    Ok(text)
}
```

This is used internally for session compression [src/config/mod.rs:1273]() and autonaming [src/config/mod.rs:1332]().

**Sources:** [src/config/input.rs:222-231]()

## Integration with Operational Modes

The Input processing pipeline integrates differently across the three operational modes:

### CMD Mode

In CMD mode [src/main.rs]() (referenced), the flow is:

1. Parse CLI arguments to extract text and file paths
2. Call `Input::from_files_with_spinner()` [src/config/input.rs:124-137]() with abort signal
3. Apply RAG enhancement via `use_embeddings()` if RAG is active
4. Call `input.prepare_completion_data()` to create API request
5. Send request via client
6. Render output directly to stdout

### REPL Mode

In REPL mode [src/repl/mod.rs]() (referenced), the flow is:

1. Parse user input line to distinguish commands from natural language
2. For natural language, split text and file paths
3. Call `Input::from_files()` or `Input::from_str()`
4. Apply RAG enhancement
5. Build messages with session history if applicable
6. Stream response and update session state

### Server Mode

In server mode [src/serve.rs:261-468](), the flow is:

1. Parse HTTP request body to extract messages and parameters
2. Use `parse_messages()` [src/serve.rs:816-914]() to convert JSON to `Message` structs
3. Create `ChatCompletionsData` directly (bypassing Input construction)
4. Build client and invoke API
5. Return SSE stream or JSON response

Server mode doesn't use the full Input pipeline because it receives pre-structured messages from HTTP clients. However, the RAG search endpoint [src/serve.rs:236-259]() does create an Input object internally.

**Sources:** [src/config/input.rs:124-137](), [src/serve.rs:261-468](), [src/serve.rs:816-914]()

## Input Metadata and Display

The Input struct maintains several fields for display and debugging purposes:

### Raw Input Tracking

The `raw` field [src/config/input.rs:22]() stores the original text and file paths as `(String, Vec<String>)`. The `raw()` method [src/config/input.rs:323-336]() reconstructs the user's original input string:

```rust
pub fn raw(&self) -> String {
    let (text, files) = &self.raw;
    let mut segments = files.to_vec();
    if !segments.is_empty() {
        segments.insert(0, ".file".into());
    }
    if !text.is_empty() {
        if !segments.is_empty() {
            segments.push("--".into());
        }
        segments.push(text.clone());
    }
    segments.join(" ")
}
```

This enables session replay and history display.

### Input Summary

The `summary()` method [src/config/input.rs:299-321]() creates a truncated version of the input text for display:

- Replaces control characters with spaces
- Calculates visual width using `unicode_width::UnicodeWidthStr`
- Truncates to `SUMMARY_MAX_WIDTH = 80` characters with "..." suffix if needed
- Handles CJK characters correctly

### Render Method

The `render()` method [src/config/input.rs:338-355]() creates a display-friendly string that shows both media files and text:

```rust
pub fn render(&self) -> String {
    let text = self.text();
    if self.medias.is_empty() {
        return text;
    }
    let tail_text = if text.is_empty() {
        String::new()
    } else {
        format!(" -- {text}")
    };
    let files: Vec<String> = self
        .medias
        .iter()
        .cloned()
        .map(|url| resolve_data_url(&self.data_urls, url))
        .collect();
    format!(".file {}{}", files.join(" "), tail_text)
}
```

This converts data URLs back to file paths for readability.

**Sources:** [src/config/input.rs:299-355]()

## Message Content Construction

The `message_content()` method [src/config/input.rs:357-374]() constructs the appropriate `MessageContent` enum variant:

```mermaid
graph LR
    message_content["message_content()"]
    
    check_media{"medias<br/>empty?"}
    
    text_only["MessageContent::Text"]
    array_content["MessageContent::Array"]
    
    build_parts["Build MessageContentPart list"]
    add_images["Add ImageUrl parts"]
    add_text["Prepend Text part if non-empty"]
    
    message_content --> check_media
    check_media -->|Yes| text_only
    check_media -->|No| array_content
    
    array_content --> add_images
    add_images --> add_text
    add_text --> build_parts
```

For vision models, this creates an array of parts with both text and images:

```rust
let mut list: Vec<MessageContentPart> = self
    .medias
    .iter()
    .cloned()
    .map(|url| MessageContentPart::ImageUrl {
        image_url: ImageUrl { url },
    })
    .collect();
if !self.text.is_empty() {
    list.insert(0, MessageContentPart::Text { text: self.text() });
}
MessageContent::Array(list)
```

This structure matches the format expected by vision-capable models like GPT-4 Vision, Claude 3, and Gemini.

**Sources:** [src/config/input.rs:357-374]()

## Complete Pipeline Diagram

This comprehensive diagram shows the entire input processing flow from user input to API call:

```mermaid
graph TB
    subgraph "User Input"
        text_input["Plain text"]
        file_paths["File paths"]
        cli_args["CLI arguments"]
        repl_line["REPL input line"]
        http_body["HTTP request body"]
    end
    
    subgraph "Input Construction"
        from_str["Input::from_str()"]
        from_files["Input::from_files()"]
        parse_msg["parse_messages()"]
    end
    
    subgraph "Document Processing"
        resolve["resolve_paths()"]
        load["load_documents()"]
        aggregate["Aggregate text + media"]
    end
    
    subgraph "Context Enhancement"
        check_rag{"RAG active?"}
        use_embed["use_embeddings()"]
        search["RAG search"]
        patch_input["Patch text"]
    end
    
    subgraph "Message Construction"
        build_msg["build_messages()"]
        check_session{"Session active?"}
        session_msgs["session.build_messages()"]
        role_msgs["role.build_messages()"]
        append_tools["Append tool calls"]
    end
    
    subgraph "API Preparation"
        prepare["prepare_completion_data()"]
        patch_msg["patch_messages()"]
        guard["guard_max_input_tokens()"]
        create_data["ChatCompletionsData"]
    end
    
    subgraph "Client Execution"
        create_client["create_client()"]
        init_client["init_client()"]
        api_call["client.chat_completions()"]
    end
    
    text_input --> from_str
    file_paths --> from_files
    cli_args --> from_files
    repl_line --> from_files
    http_body --> parse_msg
    
    from_str --> aggregate
    from_files --> resolve
    resolve --> load
    load --> aggregate
    
    aggregate --> check_rag
    check_rag -->|Yes| use_embed
    check_rag -->|No| build_msg
    use_embed --> search
    search --> patch_input
    patch_input --> build_msg
    
    build_msg --> check_session
    check_session -->|Yes| session_msgs
    check_session -->|No| role_msgs
    session_msgs --> append_tools
    role_msgs --> append_tools
    
    append_tools --> prepare
    prepare --> patch_msg
    patch_msg --> guard
    guard --> create_data
    
    create_data --> create_client
    create_client --> init_client
    init_client --> api_call
    
    parse_msg --> create_data
```

**Sources:** [src/config/input.rs:1-541](), [src/serve.rs:261-468]()

---

# Page: Multi-Form Input and Document Loading

# Multi-Form Input and Document Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/model.rs](src/client/model.rs)
- [src/config/input.rs](src/config/input.rs)
- [src/serve.rs](src/serve.rs)

</details>



## Purpose and Scope

This page documents aichat's multi-source input processing system, which enables users to provide input as plain text, files, URLs, command outputs, protocol-specific resources, or references to previous AI responses. It covers the `Input` struct, the six input source types, path resolution mechanisms, document loading pipeline, and media handling.

For information about how the loaded input is converted to API-ready messages, see [Message Building and Token Management](#6.2). For details on how RAG enhances input with document context, see [RAG System](#9).

---

## Input Struct Overview

The `Input` struct [src/config/input.rs:18-34]() is the central data structure that encapsulates all forms of user input and associated metadata. It serves as the unified representation of input regardless of its original source.

### Core Fields

```mermaid
graph TB
    Input["Input Struct"]
    
    Input --> text["text: String<br/>Processed text content"]
    Input --> raw["raw: (String, Vec&lt;String&gt;)<br/>Original text and paths"]
    Input --> patched_text["patched_text: Option&lt;String&gt;<br/>RAG-enhanced text"]
    Input --> medias["medias: Vec&lt;String&gt;<br/>Base64-encoded images"]
    Input --> data_urls["data_urls: HashMap&lt;String, String&gt;<br/>Hash to file path mapping"]
    Input --> tool_calls["tool_calls: Option&lt;MessageContentToolCalls&gt;<br/>Tool execution results"]
    Input --> role["role: Role<br/>Active role/agent"]
    Input --> flags["with_session: bool<br/>with_agent: bool<br/>Context flags"]
    
    style Input fill:#f9f9f9
```

**Key Design Decisions:**

| Field | Purpose | Example |
|-------|---------|---------|
| `text` | Aggregated text content from all sources | Combined file contents and user text |
| `raw` | Original input for rendering/display | `(".file doc.pdf", ["doc.pdf"])` |
| `patched_text` | RAG-enhanced version of `text` | Text with retrieved context prepended |
| `medias` | Data URLs for images | `["data:image/png;base64,..."]` |
| `data_urls` | Maps content hash to original path | For resolving data URLs back to paths |
| `tool_calls` | Accumulated tool execution results | Merged across multiple turns |

**Sources:** [src/config/input.rs:18-34]()

---

## Input Construction Methods

The `Input` struct provides two primary construction methods depending on whether files/URLs are involved:

```mermaid
graph LR
    subgraph "Simple Text Input"
        FromStr["Input::from_str"]
        FromStr --> DirectText["text: user_text<br/>raw: (user_text, [])<br/>medias: []"]
    end
    
    subgraph "Multi-Source Input"
        FromFiles["Input::from_files"]
        FromFiles --> ResolvePaths["resolve_paths()<br/>Categorize inputs"]
        ResolvePaths --> LoadDocs["load_documents()<br/>Fetch and process"]
        LoadDocs --> AggregateText["Aggregate text<br/>Collect media<br/>Build Input"]
    end
    
    FromStr -.-> "For plain text prompts" 
    FromFiles -.-> "For .file commands"
```

### Method 1: `Input::from_str`

Used for simple text-only input without files or URLs [src/config/input.rs:37-55]().

**Signature:** `pub fn from_str(config: &GlobalConfig, text: &str, role: Option<Role>) -> Self`

**Behavior:**
- Directly assigns text to `Input.text`
- Sets `raw` to `(text, vec![])`
- Initializes empty `medias` and `data_urls`
- Resolves role/session/agent context

**Use Case:** Direct user prompts in REPL or CMD mode without attachments.

### Method 2: `Input::from_files` / `Input::from_files_with_spinner`

Used when input includes files, URLs, commands, or protocol paths [src/config/input.rs:57-137]().

**Signature:** `pub async fn from_files(config: &GlobalConfig, raw_text: &str, paths: Vec<String>, role: Option<Role>) -> Result<Self>`

**Processing Pipeline:**
1. **Path Resolution:** Call `resolve_paths()` to categorize inputs
2. **Document Loading:** Call `load_documents()` to fetch and parse
3. **Text Aggregation:** Combine raw_text with document contents
4. **Media Collection:** Gather base64-encoded images
5. **Input Construction:** Build final `Input` struct

The `from_files_with_spinner` variant [src/config/input.rs:124-137]() wraps the async operation with a loading spinner for better UX.

**Sources:** [src/config/input.rs:37-137]()

---

## Six Input Source Types

The system categorizes input paths into six distinct types, each handled differently:

```mermaid
graph TB
    UserInput["User Input:<br/>Vec&lt;String&gt; paths"]
    
    ResolvePaths["resolve_paths()"]
    
    UserInput --> ResolvePaths
    
    ResolvePaths --> Type1["1. Plain Text<br/>Direct string"]
    ResolvePaths --> Type2["2. Local Files<br/>Glob patterns expanded"]
    ResolvePaths --> Type3["3. Remote URLs<br/>HTTP/HTTPS resources"]
    ResolvePaths --> Type4["4. External Commands<br/>`backtick-wrapped`"]
    ResolvePaths --> Type5["5. Protocol Paths<br/>loader:resource"]
    ResolvePaths --> Type6["6. Last Reply<br/>%% reference"]
    
    Type1 --> RawPaths["raw_paths: Vec&lt;String&gt;"]
    Type2 --> LocalPaths["local_paths: Vec&lt;String&gt;"]
    Type3 --> RemoteURLs["remote_urls: Vec&lt;String&gt;"]
    Type4 --> ExternalCmds["external_cmds: Vec&lt;String&gt;"]
    Type5 --> ProtocolPaths["protocol_paths: Vec&lt;String&gt;"]
    Type6 --> WithLastReply["with_last_reply: bool"]
```

### Type-by-Type Breakdown

#### 1. Plain Text (Implicit)
Raw text passed as the `raw_text` parameter, not part of the paths vector.

**Example:** `aichat "Explain this code"`

#### 2. Local Files
Local filesystem paths, with glob expansion support [src/config/input.rs:423-428]().

**Detection Logic:** Default case - any path not matching other patterns.

**Processing:**
- Home directory expansion (`~` → absolute path)
- Conversion to absolute paths
- Glob expansion via `expand_glob_paths()`

**Examples:**
- `aichat .file src/main.rs`
- `aichat .file "src/**/*.rs"` (glob pattern)
- `aichat .file ~/documents/report.pdf`

**Image Handling:** Files with extensions in `IMAGE_EXTS` (`png`, `jpeg`, `jpg`, `webp`, `gif`) are converted to data URLs [src/config/input.rs:15](), [src/config/input.rs:467-477]().

#### 3. Remote URLs
HTTP/HTTPS resources fetched remotely [src/config/input.rs:414-419]().

**Detection Logic:** `is_url(&path)` - checks for `http://` or `https://` prefix.

**Processing:**
- Direct addition to `remote_urls` vector
- Fetched via `fetch_with_loaders()` which applies appropriate document loaders
- Media URLs (returning `MEDIA_URL_EXTENSION`) are treated as images

**Examples:**
- `aichat .file https://example.com/doc.pdf`
- `aichat .file https://example.com/image.png`

**Restriction:** URLs ending with `**` are rejected [src/config/input.rs:415-417]().

#### 4. External Commands
Shell command outputs captured as input [src/config/input.rs:411-413]().

**Detection Logic:** Starts with `` ` ``, ends with `` ` ``, and length > 2.

**Processing:**
1. Extract command from backticks: `path[1..path.len()-1]`
2. Execute via `duct::cmd(&SHELL.cmd, &[&SHELL.arg, &cmd])`
3. Capture stdout and stderr (redirected to stdout)
4. Use output as document content with label "CMD"

**Examples:**
- `` aichat .file `cat config.yaml` ``
- `` aichat .file `git diff HEAD~1` ``
- `` aichat .file `curl https://api.example.com/data` ``

**Implementation:** [src/config/input.rs:456-463]()

#### 5. Protocol Paths
Resources loaded via custom protocol handlers [src/config/input.rs:420-422]().

**Detection Logic:** `is_loader_protocol(loaders, &path)` - matches format `<protocol>:<resource>`.

**Processing:**
- Protocol extracted from `<protocol>:` prefix
- Matched against `document_loaders` configuration
- Handler command executed with resource path
- Multiple documents can be returned from single protocol path

**Examples:**
- `aichat .file web:https://example.com` (custom web loader)
- `aichat .file notion:page-id` (Notion document loader)
- `aichat .file git:HEAD~5..HEAD` (git diff loader)

**Implementation:** [src/config/input.rs:492-500]()

#### 6. Last Reply Reference
Reference to the most recent AI response [src/config/input.rs:408-410]().

**Detection Logic:** Exact match with `"%%"`.

**Processing:**
1. Check `config.last_message` for previous interaction
2. Use `output` if non-empty, otherwise fall back to `input.last_reply`
3. Append to text with newline separator
4. Error if no last reply found and no other documents/media

**Example:** `aichat .file %% -- Translate this to Spanish`

**Implementation:** [src/config/input.rs:80-94]()

**Sources:** [src/config/input.rs:397-439]()

---

## Path Resolution Process

The `resolve_paths` function [src/config/input.rs:397-439]() categorizes input paths into their respective types using a series of pattern matches:

```mermaid
graph TB
    Start["resolve_paths(loaders, paths)"]
    
    Start --> Loop["For each path in paths"]
    
    Loop --> Check1{"path == '%%'?"}
    Check1 -->|Yes| LastReply["with_last_reply = true<br/>Add to raw_paths"]
    Check1 -->|No| Check2
    
    Check2{"Starts with `<br/>and ends with `?"}
    Check2 -->|Yes| ExtCmd["Strip backticks<br/>Add to external_cmds<br/>Add original to raw_paths"]
    Check2 -->|No| Check3
    
    Check3{"is_url(path)?"}
    Check3 -->|Yes| CheckGlob{"Ends with **?"}
    CheckGlob -->|Yes| Error["bail! Invalid website"]
    CheckGlob -->|No| RemoteURL["Add to remote_urls<br/>Add to raw_paths"]
    Check3 -->|No| Check4
    
    Check4{"is_loader_protocol<br/>(loaders, path)?"}
    Check4 -->|Yes| Protocol["Add to protocol_paths<br/>Add to raw_paths"]
    Check4 -->|No| LocalFile
    
    LocalFile["resolve_home_dir(path)<br/>to_absolute_path(path)<br/>Add resolved to local_paths<br/>Add absolute to raw_paths"]
    
    LastReply --> Loop
    ExtCmd --> Loop
    RemoteURL --> Loop
    Protocol --> Loop
    LocalFile --> Loop
    
    Loop --> Return["Return:<br/>(raw_paths,<br/>local_paths,<br/>remote_urls,<br/>external_cmds,<br/>protocol_paths,<br/>with_last_reply)"]
```

### Return Type Structure

```rust
type ResolvePathsOutput = (
    Vec<String>,  // raw_paths - for display/raw() rendering
    Vec<String>,  // local_paths - filesystem paths to load
    Vec<String>,  // remote_urls - HTTP(S) URLs to fetch
    Vec<String>,  // external_cmds - shell commands to execute
    Vec<String>,  // protocol_paths - custom protocol resources
    bool,         // with_last_reply - whether %% was specified
);
```

**Key Features:**
- Uses `IndexSet` to deduplicate paths while preserving order
- `raw_paths` stores original user input for display purposes
- Local paths are converted to absolute paths for `raw_paths` but keep original format for `local_paths`
- Validates URLs don't end with `**` (invalid website glob)

**Sources:** [src/config/input.rs:388-439]()

---

## Document Loading Pipeline

The `load_documents` function [src/config/input.rs:441-503]() orchestrates the fetching and processing of all categorized inputs:

```mermaid
graph TB
    subgraph "load_documents() Pipeline"
        Input["Inputs:<br/>local_paths,<br/>remote_urls,<br/>external_cmds,<br/>protocol_paths"]
        
        Input --> Step1["1. Execute External Commands"]
        Step1 --> Cmd["duct::cmd(SHELL.cmd, SHELL.arg, cmd)<br/>Capture stdout+stderr<br/>Label: 'CMD'"]
        
        Input --> Step2["2. Load Local Files"]
        Step2 --> Expand["expand_glob_paths(local_paths)"]
        Expand --> CheckType{"is_image(path)?"}
        CheckType -->|Yes| Media1["read_media_to_data_url(path)<br/>Base64 encode<br/>Add to medias<br/>Store hash → path in data_urls"]
        CheckType -->|No| Doc1["load_file(loaders, path)<br/>Apply document loader<br/>Label: 'FILE'"]
        
        Input --> Step3["3. Fetch Remote URLs"]
        Step3 --> Fetch["fetch_with_loaders(loaders, url)"]
        Fetch --> CheckExt{"extension ==<br/>MEDIA_URL_EXTENSION?"}
        CheckExt -->|Yes| Media2["Add to medias<br/>Store hash → url in data_urls"]
        CheckExt -->|No| Doc2["Label: 'URL'"]
        
        Input --> Step4["4. Load Protocol Paths"]
        Step4 --> Proto["load_protocol_path(loaders, path)<br/>Returns Vec&lt;Document&gt;<br/>Label: 'FROM'"]
        
        Cmd --> Files["files: Vec&lt;(kind, path, contents)&gt;"]
        Doc1 --> Files
        Doc2 --> Files
        Proto --> Files
        
        Media1 --> Medias["medias: Vec&lt;String&gt;"]
        Media2 --> Medias
        
        Files --> Output["Return:<br/>(files, medias, data_urls)"]
        Medias --> Output
    end
```

### Processing Details by Source Type

#### External Commands [src/config/input.rs:456-463]()
```rust
for cmd in external_cmds {
    let output = duct::cmd(&SHELL.cmd, &[&SHELL.arg, &cmd])
        .stderr_to_stdout()
        .unchecked()
        .read()
        .unwrap_or_else(|err| err.to_string());
    files.push(("CMD", cmd, output));
}
```
- Uses system shell (`sh -c` on Unix, `cmd /C` on Windows)
- Redirects stderr to stdout for unified output
- Errors are captured as output strings (unchecked mode)

#### Local Files [src/config/input.rs:465-478]()

**Glob Expansion:** `expand_glob_paths(&local_paths, true)` expands patterns like `src/**/*.rs`.

**File Type Detection:** [src/config/input.rs:517-521]()
- Extracts extension via `get_patch_extension(path)`
- Checks if extension is in `IMAGE_EXTS` constant

**Image Processing:** [src/config/input.rs:523-540]()
- Determines MIME type from extension mapping
- Reads file to byte buffer
- Base64 encodes using `base64_encode()`
- Constructs data URL: `data:{mime_type};base64,{encoded}`
- Stores SHA256 hash → path mapping for reverse lookup

**Document Processing:**
- Calls `load_file(loaders, &file_path)` which applies configured document loaders
- Document loaders are external commands (e.g., `pdftotext` for PDFs)
- Returns `Document { path, contents }`

#### Remote URLs [src/config/input.rs:480-490]()
- `fetch_with_loaders(loaders, &file_url, true)` downloads content
- Returns `(contents, extension)` tuple
- Extension determines if content is media or document
- Special `MEDIA_URL_EXTENSION` marker for image URLs

#### Protocol Paths [src/config/input.rs:492-500]()
- `load_protocol_path(loaders, &protocol_path)` executes custom loader
- Returns `Vec<Document>` allowing multiple documents per protocol
- Each document gets label "FROM"

### Return Value Structure

```rust
Ok((
    files: Vec<(&'static str, String, String)>,  // (kind, path, contents)
    medias: Vec<String>,                          // data URLs
    data_urls: HashMap<String, String>            // hash → original path
))
```

**Sources:** [src/config/input.rs:441-503]()

---

## Text Aggregation Strategy

After loading documents, `Input::from_files` aggregates text content [src/config/input.rs:76-104]():

```mermaid
graph TB
    Start["Text Aggregation"]
    
    Start --> AddRaw{"raw_text<br/>not empty?"}
    AddRaw -->|Yes| Text1["texts.push(raw_text)"]
    AddRaw -->|No| Skip1["Skip"]
    
    Start --> CheckLast{"with_last_reply<br/>== true?"}
    CheckLast -->|Yes| GetLast["Get last_message.output<br/>or last_message.input.last_reply"]
    GetLast --> AddLast["texts.push(newline + last_reply)"]
    CheckLast -->|No| Skip2["Skip"]
    
    Start --> AddDocs["For each document in documents"]
    AddDocs --> CheckSingle{"documents.len() == 1<br/>AND raw_text.is_empty()?"}
    CheckSingle -->|Yes| SimpleFormat["texts.push(newline + contents)"]
    CheckSingle -->|No| HeaderFormat["texts.push(<br/>newline + separator +<br/>kind: path + separator +<br/>contents)"]
    
    Text1 --> Join["final_text = texts.join(newline)"]
    AddLast --> Join
    SimpleFormat --> Join
    HeaderFormat --> Join
    
    Join --> InputText["Input.text = final_text"]
```

### Formatting Logic

**Single Document (No User Text):** [src/config/input.rs:97-98]()
```
\n{contents}
```

**Multiple Documents or Mixed Input:** [src/config/input.rs:100-102]()
```
\n============ {kind}: {path} ============
{contents}
```

**Example Output:**
```
User prompt text here

============ FILE: config.yaml ============
model: gpt-4
temperature: 0.7

============ URL: https://example.com/doc ============
Document content from URL

Last AI response here
```

This format helps the LLM distinguish between different input sources while maintaining readability.

**Sources:** [src/config/input.rs:76-104]()

---

## Document Loaders Configuration

Document loaders are external commands that convert proprietary formats to plain text. They're configured in `config.yaml`:

```yaml
document_loaders:
  pdf: "pdftotext $1 -"
  docx: "pandoc -f docx -t plain $1"
  xlsx: "ssconvert -S $1 fd://1"
  web: "jina_reader:$1"  # Custom protocol
```

### Loader Mechanics

**Placeholder Substitution:** `$1` is replaced with the file path or resource identifier.

**Output Requirements:** Loaders must write text to stdout.

**Error Handling:** If a loader fails, the error message is used as document content [src/config/input.rs:460-461]().

### Protocol Loaders

Special loaders prefixed with protocol name (e.g., `web:`, `notion:`) enable custom resource types [src/config/input.rs:420-422](), [src/config/input.rs:492-500]().

**Protocol Detection:** `is_loader_protocol(loaders, path)` checks if path starts with a registered protocol prefix.

**Processing:** The protocol handler command is executed with the resource identifier, potentially returning multiple documents.

**Sources:** Configuration file handling, [src/config/input.rs:420-422](), [src/config/input.rs:492-500]()

---

## Media Handling Deep Dive

Images are encoded as data URLs for multimodal model support [src/config/input.rs:523-540]().

### Encoding Process

```mermaid
graph LR
    ImageFile["Image File<br/>png, jpg, webp, gif"]
    
    ImageFile --> Detect["get_patch_extension(path)<br/>Check if in IMAGE_EXTS"]
    
    Detect --> ReadFile["File::open(path)<br/>Read to Vec&lt;u8&gt; buffer"]
    
    ReadFile --> MimeType["Map extension to MIME type<br/>png → image/png<br/>jpg/jpeg → image/jpeg<br/>webp → image/webp<br/>gif → image/gif"]
    
    MimeType --> Encode["base64_encode(buffer)"]
    
    Encode --> DataURL["Construct data URL:<br/>data:{mime_type};base64,{encoded}"]
    
    DataURL --> Hash["SHA256 hash of data URL"]
    
    Hash --> Store["Store in data_urls:<br/>hash → original_path"]
    
    DataURL --> Medias["Add to Input.medias"]
```

### Purpose of `data_urls` Map

The `data_urls` HashMap [src/config/input.rs:28](), [src/config/input.rs:470](), [src/config/input.rs:485]() maps SHA256 hashes of data URLs back to original file paths:

**Use Case 1: Display Rendering**
The `resolve_data_url()` function [src/config/input.rs:505-515]() converts data URLs back to paths for user-friendly display:
```rust
.file ~/images/photo.png -- Describe this
```
Instead of showing the full base64 data URL.

**Use Case 2: Session Storage**
When saving sessions, data URLs are resolved to paths to avoid storing large base64 strings.

### Multimodal Model Support

Models with `supports_vision: true` can process images via the `MessageContent::Array` variant [src/config/input.rs:357-374]():

```rust
pub fn message_content(&self) -> MessageContent {
    if self.medias.is_empty() {
        MessageContent::Text(self.text())
    } else {
        let mut list: Vec<MessageContentPart> = self
            .medias
            .iter()
            .cloned()
            .map(|url| MessageContentPart::ImageUrl {
                image_url: ImageUrl { url },
            })
            .collect();
        if !self.text.is_empty() {
            list.insert(0, MessageContentPart::Text { text: self.text() });
        }
        MessageContent::Array(list)
    }
}
```

This creates a message with both text and image parts for vision-capable models.

**Sources:** [src/config/input.rs:15](), [src/config/input.rs:467-477](), [src/config/input.rs:523-540](), [src/config/input.rs:505-515](), [src/config/input.rs:357-374]()

---

## Integration with RAG System

Loaded input can be enhanced with RAG (Retrieval Augmented Generation) context via the `use_embeddings` method [src/config/input.rs:195-206]():

```mermaid
graph TB
    Input["Input with text"]
    
    Input --> Check{"text.is_empty()?"}
    Check -->|Yes| Return["Return immediately"]
    Check -->|No| GetRAG["config.read().rag"]
    
    GetRAG --> HasRAG{"rag.is_some()?"}
    HasRAG -->|No| Return
    HasRAG -->|Yes| Search["Config::search_rag(<br/>&config, &rag, &text, abort_signal)"]
    
    Search --> RagResult["rag_result: String<br/>(enhanced text with context)"]
    
    RagResult --> Patch["self.patched_text = Some(rag_result)<br/>self.rag_name = Some(rag.name())"]
    
    Patch --> Text["When text() is called:<br/>Return patched_text if present,<br/>otherwise return text"]
```

### RAG Enhancement Flow

1. **Trigger:** Called before sending input to LLM [from pipeline in page 6.2]
2. **Search:** Performs hybrid search (vector + keyword) in RAG corpus
3. **Patch:** Stores enhanced text in `patched_text` field
4. **Retrieval:** `text()` method returns patched version transparently [src/config/input.rs:151-156]()

### Patched Text Behavior

The `text()` method [src/config/input.rs:151-156]() provides transparent RAG enhancement:

```rust
pub fn text(&self) -> String {
    match self.patched_text.clone() {
        Some(text) => text,
        None => self.text.clone(),
    }
}
```

This allows RAG enhancement to be optional and transparent to consumers of the `Input` API.

**Clearing Patches:** The `clear_patch()` method [src/config/input.rs:158-160]() resets `patched_text` to `None`, useful when regenerating without RAG.

**Sources:** [src/config/input.rs:195-206](), [src/config/input.rs:151-160]()

---

## Server Mode Input Processing

In Server Mode, input arrives as HTTP requests and follows a different path through the same underlying mechanisms [src/serve.rs:261-468]().

### Chat Completions Endpoint

```mermaid
graph TB
    Request["POST /v1/chat/completions"]
    
    Request --> Parse["Parse JSON body"]
    
    Parse --> Fields["Extract fields:<br/>model, messages,<br/>temperature, top_p,<br/>max_tokens, stream,<br/>tools"]
    
    Fields --> ParseMsgs["parse_messages(messages)"]
    
    ParseMsgs --> Messages["Vec&lt;Message&gt;<br/>Converted to internal format"]
    
    Messages --> PatchMsgs["patch_messages(&mut messages, model)"]
    
    PatchMsgs --> CompletionData["ChatCompletionsData {<br/>messages, temperature,<br/>top_p, functions, stream<br/>}"]
    
    CompletionData --> Client["init_client(&config, model)"]
    
    Client --> Stream{"stream == true?"}
    
    Stream -->|Yes| SSE["Server-Sent Events<br/>Streaming response"]
    Stream -->|No| JSON["JSON response"]
```

### Message Parsing from API

The `parse_messages` function [src/serve.rs:816-914]() converts OpenAI-format messages to internal `Message` structs:

**Supported Message Roles:**
- `system` → `MessageRole::System`
- `user` → `MessageRole::User`
- `assistant` → `MessageRole::Assistant` (with optional `tool_calls`)
- `tool` → Tool result messages (merged into `MessageContentToolCalls`)

**Content Types:**
- String content → `MessageContent::Text`
- Array content → `MessageContent::Array` (for multimodal)
- Null content → `MessageContent::Text("")`

**Tool Call Handling:** [src/serve.rs:848-896]()
- Assistant messages can include `tool_calls` array
- Subsequent `tool` messages provide results
- Paired by `tool_call_id` matching
- Merged into `MessageContentToolCalls` structure

This parsing ensures Server Mode can accept OpenAI-compatible API requests while using aichat's internal message representation.

**Sources:** [src/serve.rs:261-468](), [src/serve.rs:816-914]()

---

## Code Entity Reference

### Primary Types and Functions

| Symbol | Location | Purpose |
|--------|----------|---------|
| `Input` | [src/config/input.rs:18-34]() | Main input data structure |
| `Input::from_str` | [src/config/input.rs:37-55]() | Simple text input constructor |
| `Input::from_files` | [src/config/input.rs:57-122]() | Multi-source input constructor |
| `Input::from_files_with_spinner` | [src/config/input.rs:124-137]() | Async wrapper with loading UI |
| `resolve_paths` | [src/config/input.rs:397-439]() | Categorizes input paths by type |
| `load_documents` | [src/config/input.rs:441-503]() | Fetches and processes all inputs |
| `is_image` | [src/config/input.rs:517-521]() | Detects image files by extension |
| `read_media_to_data_url` | [src/config/input.rs:523-540]() | Converts images to base64 data URLs |
| `resolve_data_url` | [src/config/input.rs:505-515]() | Maps data URLs back to paths |
| `use_embeddings` | [src/config/input.rs:195-206]() | Enhances input with RAG context |
| `message_content` | [src/config/input.rs:357-374]() | Converts to API message format |
| `parse_messages` | [src/serve.rs:816-914]() | Parses OpenAI-format messages |

### Key Constants

| Constant | Value | Purpose |
|----------|-------|---------|
| `IMAGE_EXTS` | `["png", "jpeg", "jpg", "webp", "gif"]` | Supported image formats |
| `SUMMARY_MAX_WIDTH` | `80` | Max width for input summary display |

**Sources:** [src/config/input.rs:1-541](), [src/serve.rs:816-914]()

---

# Page: Message Building and Token Management

# Message Building and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/client/model.rs](src/client/model.rs)
- [src/config/input.rs](src/config/input.rs)
- [src/serve.rs](src/serve.rs)

</details>



This document explains how the `Input` struct constructs messages for LLM API calls and enforces token limits. Once input data is loaded from various sources (see [Multi-Form Input and Document Loading](#6.1)), the system must transform this data into a standardized message format and validate that token counts remain within model constraints.

For information about the broader input processing flow, see [Input Processing Pipeline](#6). For details on how messages are rendered to users, see [Rendering and Output System](#10).

---

## Purpose and Scope

This page covers:
- Message construction from `Input` data, sessions, and roles
- Tool call integration into message sequences
- Token calculation methods and their implementation
- Token limit enforcement and validation
- Server-side message parsing for HTTP API requests

---

## Message Building Architecture

The message building process transforms processed input data into the `Vec<Message>` format required by LLM clients. The construction logic differs based on whether a session or agent is active.

### Core Message Building Flow

```mermaid
graph TB
    Input["Input struct<br/>src/config/input.rs"]
    BuildMsg["build_messages()"]
    Session["Session Active?"]
    SessionBuild["session.build_messages()"]
    RoleBuild["role.build_messages()"]
    ToolCalls["Append ToolCalls<br/>if present"]
    Messages["Vec&lt;Message&gt;"]
    PrepareData["prepare_completion_data()"]
    PatchMsgs["patch_messages()"]
    GuardTokens["guard_max_input_tokens()"]
    ChatData["ChatCompletionsData"]
    
    Input --> BuildMsg
    BuildMsg --> Session
    Session -->|Yes| SessionBuild
    Session -->|No| RoleBuild
    SessionBuild --> ToolCalls
    RoleBuild --> ToolCalls
    ToolCalls --> Messages
    Messages --> PrepareData
    PrepareData --> PatchMsgs
    PatchMsgs --> GuardTokens
    GuardTokens --> ChatData
    
    style Messages fill:#e0e0e0
    style ChatData fill:#e0e0e0
```

**Sources:** [src/config/input.rs:252-265](), [src/config/input.rs:233-250]()

The `Input::build_messages()` method determines whether to delegate to session or role message building:

```mermaid
graph LR
    Input["Input"]
    SessionCheck{{"with_session<br/>flag"}}
    SessionOpt["config.session<br/>Option&lt;Session&gt;"]
    SessionBuild["session.build_messages(input)"]
    RoleOpt["self.role<br/>Role"]
    RoleBuild["role.build_messages(input)"]
    Messages["Vec&lt;Message&gt;"]
    
    Input --> SessionCheck
    SessionCheck -->|true| SessionOpt
    SessionCheck -->|false| RoleOpt
    SessionOpt --> SessionBuild
    RoleOpt --> RoleBuild
    SessionBuild --> Messages
    RoleBuild --> Messages
```

**Sources:** [src/config/input.rs:252-257](), [src/config/input.rs:275-285]()

### Tool Call Message Integration

When tool calls are present (from previous agent interactions), they're appended as an assistant message containing `MessageContentToolCalls`:

```mermaid
graph TB
    BaseMessages["Base Messages<br/>(Session or Role)"]
    ToolCallsCheck{{"tool_calls<br/>Option"}}
    AppendToolCalls["Append Assistant Message<br/>MessageContent::ToolCalls"]
    FinalMessages["Final Message List"]
    
    BaseMessages --> ToolCallsCheck
    ToolCallsCheck -->|Some| AppendToolCalls
    ToolCallsCheck -->|None| FinalMessages
    AppendToolCalls --> FinalMessages
    
    subgraph "ToolCalls Content"
        TCStruct["MessageContentToolCalls"]
        ToolResults["Vec&lt;ToolResult&gt;"]
        OutputText["String (output)"]
        TCStruct --> ToolResults
        TCStruct --> OutputText
    end
    
    AppendToolCalls -.-> TCStruct
```

**Sources:** [src/config/input.rs:258-263](), [src/config/input.rs:212-220]()

The tool call message structure allows the LLM to see both the tool execution results and any accompanying text output from previous turns.

---

## Message Content Types

Messages support three content variants defined in the `MessageContent` enum:

| Content Type | Use Case | Construction Method |
|--------------|----------|---------------------|
| `Text` | Plain text messages | `MessageContent::Text(String)` |
| `Array` | Multi-modal content (text + images) | `MessageContent::Array(Vec<MessageContentPart>)` |
| `ToolCalls` | Tool invocations and results | `MessageContent::ToolCalls(MessageContentToolCalls)` |

**Sources:** [src/client/message.rs]()

### Input Message Content Construction

The `Input::message_content()` method converts input data to the appropriate content type:

```mermaid
graph TB
    Input["Input"]
    MediaCheck{{"medias.is_empty()"}}
    TextOnly["MessageContent::Text<br/>(self.text())"]
    MultiModal["Build Array"]
    MediaParts["ImageUrl parts<br/>for each media"]
    TextPart["Text part<br/>if !text.is_empty()"]
    ArrayContent["MessageContent::Array"]
    
    Input --> MediaCheck
    MediaCheck -->|true| TextOnly
    MediaCheck -->|false| MultiModal
    MultiModal --> MediaParts
    MultiModal --> TextPart
    MediaParts --> ArrayContent
    TextPart --> ArrayContent
```

**Sources:** [src/config/input.rs:357-374]()

Images are represented as base64-encoded data URLs, converted during document loading (see [Multi-Form Input and Document Loading](#6.1)).

---

## Token Calculation

Token counting is critical for enforcing model limits and estimating costs. The `Model` struct provides methods to calculate token usage for message sequences.

### Token Calculation Components

```mermaid
graph TB
    Model["Model struct"]
    MessagesTokens["messages_tokens(messages)"]
    TotalTokens["total_tokens(messages)"]
    EstimateFunc["estimate_token_length(text)"]
    StripThink["strip_think_tag(text)"]
    
    subgraph "Constants"
        PER_MSG["PER_MESSAGES_TOKENS = 5"]
        BASIS["BASIS_TOKENS = 2"]
    end
    
    Model --> MessagesTokens
    Model --> TotalTokens
    MessagesTokens --> EstimateFunc
    MessagesTokens --> StripThink
    TotalTokens --> MessagesTokens
    TotalTokens --> PER_MSG
    TotalTokens --> BASIS
```

**Sources:** [src/client/model.rs:234-293](), [src/client/model.rs:15-16]()

### Message Token Calculation Algorithm

The `Model::messages_tokens()` method iterates through messages and sums token counts based on content type:

```mermaid
graph TB
    Start["messages_tokens(messages)"]
    Iterate["For each message"]
    ContentType{{"Content Type"}}
    
    Text["MessageContent::Text"]
    Array["MessageContent::Array"]
    ToolCalls["MessageContent::ToolCalls"]
    
    AssistantCheck{{"role.is_assistant() &&<br/>i != last_index"}}
    StripThink["strip_think_tag(text)"]
    EstimateText["estimate_token_length(text)"]
    
    EstimateArray["Sum token lengths<br/>for text parts"]
    EstimateTool["estimate_token_length(text) +<br/>sum of serialized tool_results"]
    
    Sum["Sum all tokens"]
    
    Start --> Iterate
    Iterate --> ContentType
    
    ContentType -->|Text| Text
    ContentType -->|Array| Array
    ContentType -->|ToolCalls| ToolCalls
    
    Text --> AssistantCheck
    AssistantCheck -->|true| StripThink
    AssistantCheck -->|false| EstimateText
    StripThink --> EstimateText
    
    Array --> EstimateArray
    ToolCalls --> EstimateTool
    
    EstimateText --> Sum
    EstimateArray --> Sum
    EstimateTool --> Sum
```

**Sources:** [src/client/model.rs:234-269]()

Key aspects:
- **Think tag stripping:** Assistant messages (except the last one) have `<think>` tags stripped before token estimation. This accounts for models that use internal reasoning tokens that may be removed in the final output.
- **Image tokens:** Images (`MessageContentPart::ImageUrl`) contribute 0 tokens to the simple estimate, as accurate image token counting is provider-specific.
- **Tool call tokens:** Tool results are serialized to JSON and token length is estimated from the JSON string.

### Total Token Calculation

The `Model::total_tokens()` method adds per-message overhead:

```
total_tokens = messages_tokens + (num_messages * PER_MESSAGES_TOKENS)
              (only count user messages, skip last assistant message if present)
```

**Sources:** [src/client/model.rs:271-282]()

The formula accounts for:
- **Per-message tokens (5):** Protocol overhead for each message
- **Basis tokens (2):** Fixed overhead added during validation
- **Message role handling:** If the last message is from the user, all messages count; otherwise, the last assistant message is excluded from the count

---

## Token Limit Enforcement

Token validation occurs in `prepare_completion_data()` before API calls:

```mermaid
graph TB
    PrepareData["prepare_completion_data()"]
    BuildMsgs["build_messages()"]
    PatchMsgs["patch_messages(messages, model)"]
    GuardTokens["guard_max_input_tokens(messages)"]
    CalcTotal["total_tokens(messages) + BASIS_TOKENS"]
    CheckLimit{{"total >= max_input_tokens?"}}
    Error["bail!('Exceed max_input_tokens limit')"]
    SelectFuncs["select_functions(role)"]
    CreateData["ChatCompletionsData"]
    
    PrepareData --> BuildMsgs
    BuildMsgs --> PatchMsgs
    PatchMsgs --> GuardTokens
    GuardTokens --> CalcTotal
    CalcTotal --> CheckLimit
    CheckLimit -->|Yes| Error
    CheckLimit -->|No| SelectFuncs
    SelectFuncs --> CreateData
```

**Sources:** [src/config/input.rs:233-250](), [src/client/model.rs:284-292]()

The `guard_max_input_tokens()` method enforces the model's `max_input_tokens` limit:

```rust
// Conceptual flow from model.rs:284-292
pub fn guard_max_input_tokens(&self, messages: &[Message]) -> Result<()> {
    let total_tokens = self.total_tokens(messages) + BASIS_TOKENS;
    if let Some(max_input_tokens) = self.data.max_input_tokens {
        if total_tokens >= max_input_tokens {
            bail!("Exceed max_input_tokens limit")
        }
    }
    Ok(())
}
```

**Sources:** [src/client/model.rs:284-292]()

---

## ChatCompletionsData Structure

After validation, input is converted to `ChatCompletionsData`, the standardized format passed to all LLM clients:

```mermaid
graph TB
    ChatData["ChatCompletionsData"]
    Messages["messages: Vec&lt;Message&gt;"]
    Temp["temperature: Option&lt;f64&gt;"]
    TopP["top_p: Option&lt;f64&gt;"]
    Functions["functions: Option&lt;Vec&lt;FunctionDeclaration&gt;&gt;"]
    Stream["stream: bool"]
    
    ChatData --> Messages
    ChatData --> Temp
    ChatData --> TopP
    ChatData --> Functions
    ChatData --> Stream
    
    subgraph "Sources"
        RoleTemp["role.temperature()"]
        RoleTopP["role.top_p()"]
        ConfigFuncs["config.select_functions(role)"]
        InputStream["input.stream()"]
    end
    
    Temp -.-> RoleTemp
    TopP -.-> RoleTopP
    Functions -.-> ConfigFuncs
    Stream -.-> InputStream
```

**Sources:** [src/client/common.rs:280-288](), [src/config/input.rs:233-250]()

The data structure contains:
- **messages:** The validated message sequence
- **temperature/top_p:** Sampling parameters from the active role
- **functions:** Tool declarations selected based on the role's configuration
- **stream:** Whether to request streaming responses

---

## Server-Side Message Parsing

The HTTP API server must parse incoming OpenAI-compatible message formats and convert them to internal types. This occurs in the `/v1/chat/completions` endpoint.

### Message Parsing Flow

```mermaid
graph TB
    Request["HTTP Request Body"]
    ParseJSON["serde_json::from_slice"]
    ReqBody["ChatCompletionsReqBody"]
    Messages["messages: Vec&lt;Value&gt;"]
    ParseMsgs["parse_messages(messages)"]
    
    Iterate["For each message"]
    Role["Extract role field"]
    Content["Extract content field"]
    
    RoleCheck{{"role type"}}
    System["MessageRole::System"]
    User["MessageRole::User"]
    Assistant["MessageRole::Assistant"]
    Tool["MessageRole::Tool"]
    
    ToolCallsCheck{{"tool_calls field?"}}
    StoreToolCalls["Store pending tool_calls"]
    RegularAssist["Regular assistant message"]
    
    MatchToolResults["Match tool results<br/>to pending calls"]
    BuildToolCalls["MessageContent::ToolCalls"]
    
    Output["Vec&lt;Message&gt;"]
    
    Request --> ParseJSON
    ParseJSON --> ReqBody
    ReqBody --> Messages
    Messages --> ParseMsgs
    ParseMsgs --> Iterate
    
    Iterate --> Role
    Iterate --> Content
    Role --> RoleCheck
    
    RoleCheck -->|system| System
    RoleCheck -->|user| User
    RoleCheck -->|assistant| Assistant
    RoleCheck -->|tool| Tool
    
    Assistant --> ToolCallsCheck
    ToolCallsCheck -->|Yes| StoreToolCalls
    ToolCallsCheck -->|No| RegularAssist
    
    Tool --> MatchToolResults
    MatchToolResults --> BuildToolCalls
    
    System --> Output
    User --> Output
    RegularAssist --> Output
    BuildToolCalls --> Output
```

**Sources:** [src/serve.rs:816-914]()

### Tool Call Reconstruction

The OpenAI API format represents tool calls as separate message pairs:
1. Assistant message with `tool_calls` array
2. One or more tool messages with `tool_call_id` and results

The parser reconstructs these into a single `MessageContent::ToolCalls`:

```mermaid
graph TB
    AssistMsg["Assistant Message<br/>with tool_calls"]
    ExtractCalls["Extract: (id, name, arguments)<br/>for each tool_call"]
    StorePending["Store: (text, tool_calls, results)"]
    
    ToolMsg1["Tool Message 1<br/>tool_call_id + result"]
    ToolMsg2["Tool Message 2<br/>tool_call_id + result"]
    ToolMsgN["Tool Message N<br/>tool_call_id + result"]
    
    AccumResults["Accumulate results"]
    CheckComplete{{"results.len() ==<br/>tool_calls.len()?"}}
    BuildToolResult["Build ToolResult objects"]
    CreateToolCalls["MessageContent::ToolCalls<br/>(results, text)"]
    AppendMsg["Append to message list"]
    
    AssistMsg --> ExtractCalls
    ExtractCalls --> StorePending
    
    StorePending -.-> ToolMsg1
    ToolMsg1 --> AccumResults
    ToolMsg2 --> AccumResults
    ToolMsgN --> AccumResults
    
    AccumResults --> CheckComplete
    CheckComplete -->|Yes| BuildToolResult
    CheckComplete -->|No| AccumResults
    BuildToolResult --> CreateToolCalls
    CreateToolCalls --> AppendMsg
```

**Sources:** [src/serve.rs:848-896]()

The parser ensures:
- Tool call IDs match between assistant and tool messages
- All tool calls have corresponding results before creating the final message
- Invalid sequences (e.g., tool message without prior assistant message) return errors

---

## Preparation Pipeline Summary

The complete flow from `Input` to API-ready data:

| Step | Method | Purpose | Key Validations |
|------|--------|---------|-----------------|
| 1. Build Messages | `Input::build_messages()` | Construct message sequence | Session/role delegation |
| 2. Patch Messages | `patch_messages()` | Apply model-specific transformations | System message handling |
| 3. Calculate Tokens | `Model::total_tokens()` | Estimate token usage | Per-message overhead |
| 4. Guard Limits | `Model::guard_max_input_tokens()` | Enforce token constraints | Fails if exceeds limit |
| 5. Select Functions | `Config::select_functions()` | Determine available tools | Based on role config |
| 6. Create Data | `ChatCompletionsData::new()` | Package for client | Includes all parameters |

**Sources:** [src/config/input.rs:233-250](), [src/client/model.rs:234-292]()

This pipeline ensures that every API call:
- Contains properly formatted messages
- Respects model token limits
- Includes appropriate tool declarations
- Uses correct sampling parameters

---

## Token Calculation Trade-offs

The system uses `estimate_token_length()` from the utils module, which provides a simple character-based estimate rather than using provider-specific tokenizers. This design choice:

**Advantages:**
- No external dependencies on tokenizer libraries
- Fast computation
- Provider-agnostic
- Sufficient for validation purposes

**Limitations:**
- Less accurate than provider-specific tokenizers
- May underestimate tokens for non-English text
- Image tokens require provider-specific handling (currently 0)

For most use cases, the estimation is conservative enough to prevent token limit errors while maintaining simplicity.

**Sources:** [src/client/model.rs:234-269](), [src/utils/mod.rs]()

---

# Page: LLM Client System

# LLM Client System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/client/mod.rs](src/client/mod.rs)

</details>



**Purpose**: This document explains the client abstraction layer that provides a unified interface for communicating with 20+ AI providers. The system handles request construction, provider-specific patching, streaming responses, and error handling.

**Scope**: This page covers the overall architecture of the client system, the `Client` trait interface, data types, and provider registration. For detailed information about the request pipeline and patching mechanism, see [Client Trait and Request Pipeline](#7.1). For OpenAI and OpenAI-compatible provider implementations, see [OpenAI and Compatible Providers](#7.2). For model selection and token management, see [Model Selection and Token Management](#7.3).

---

## System Overview

The LLM Client System abstracts away provider-specific API differences through a trait-based design. All providers implement the `Client` trait, which defines four core operations: chat completions (blocking and streaming), embeddings, and reranking. The system supports 8 directly-implemented providers and 18 OpenAI-compatible providers through a single adapter implementation.

```mermaid
graph TB
    subgraph "Client Trait Interface"
        ClientTrait["Client Trait<br/>(src/client/common.rs:38-192)"]
        
        ChatMethod["chat_completions()"]
        StreamMethod["chat_completions_streaming()"]
        EmbedMethod["embeddings()"]
        RerankMethod["rerank()"]
        
        ClientTrait --> ChatMethod
        ClientTrait --> StreamMethod
        ClientTrait --> EmbedMethod
        ClientTrait --> RerankMethod
    end
    
    subgraph "Direct Implementations"
        OpenAIClient["OpenAIClient"]
        GeminiClient["GeminiClient"]
        ClaudeClient["ClaudeClient"]
        CohereClient["CohereClient"]
        AzureOpenAIClient["AzureOpenAIClient"]
        VertexAIClient["VertexAIClient"]
        BedrockClient["BedrockClient"]
    end
    
    subgraph "Adapter Pattern"
        CompatibleClient["OpenAICompatibleClient"]
        CompatibleProviders["18 OpenAI-Compatible<br/>Providers<br/>(src/client/mod.rs:36-62)"]
        
        CompatibleClient --> CompatibleProviders
    end
    
    subgraph "Registration System"
        RegisterMacro["register_client!<br/>(src/client/mod.rs:15-34)"]
        ClientConfig["ClientConfig Enum"]
        
        RegisterMacro --> ClientConfig
    end
    
    ClientTrait -.implements.-> OpenAIClient
    ClientTrait -.implements.-> GeminiClient
    ClientTrait -.implements.-> ClaudeClient
    ClientTrait -.implements.-> CohereClient
    ClientTrait -.implements.-> AzureOpenAIClient
    ClientTrait -.implements.-> VertexAIClient
    ClientTrait -.implements.-> BedrockClient
    ClientTrait -.implements.-> CompatibleClient
    
    RegisterMacro --> OpenAIClient
    RegisterMacro --> GeminiClient
    RegisterMacro --> ClaudeClient
    RegisterMacro --> CohereClient
    RegisterMacro --> AzureOpenAIClient
    RegisterMacro --> VertexAIClient
    RegisterMacro --> BedrockClient
    RegisterMacro --> CompatibleClient
```

**Sources**: [src/client/common.rs:38-192](), [src/client/mod.rs:15-62]()

---

## Client Trait Interface

The `Client` trait defines the contract that all provider implementations must fulfill. It provides both synchronous and asynchronous methods for interacting with LLM APIs.

### Core Methods

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `chat_completions()` | Blocking chat completion request | `Result<ChatCompletionsOutput>` |
| `chat_completions_streaming()` | Streaming chat completion with SSE | `Result<()>` |
| `embeddings()` | Generate text embeddings | `Result<Vec<Vec<f32>>>` |
| `rerank()` | Rerank documents by relevance | `Result<RerankOutput>` |

### Required Trait Methods

```mermaid
graph LR
    subgraph "Configuration Access"
        GlobalConfigMethod["global_config()"]
        ExtraConfigMethod["extra_config()"]
        PatchConfigMethod["patch_config()"]
        NameMethod["name()"]
        ModelMethod["model()"]
    end
    
    subgraph "Request Building"
        BuildClient["build_client()"]
        RequestBuilder["request_builder()"]
        PatchRequest["patch_request_data()"]
    end
    
    subgraph "API Implementation"
        ChatInner["chat_completions_inner()"]
        StreamInner["chat_completions_streaming_inner()"]
        EmbedInner["embeddings_inner()"]
        RerankInner["rerank_inner()"]
    end
    
    GlobalConfigMethod --> BuildClient
    ExtraConfigMethod --> BuildClient
    PatchConfigMethod --> PatchRequest
    ModelMethod --> ChatInner
    
    BuildClient --> ChatInner
    BuildClient --> StreamInner
    
    RequestBuilder --> PatchRequest
    PatchRequest --> ChatInner
```

**Sources**: [src/client/common.rs:38-192]()

The trait provides default implementations for high-level methods (`chat_completions`, `chat_completions_streaming`, `embeddings`, `rerank`) that handle common concerns like dry-run mode, client building, and error context. Concrete implementations only need to implement the `*_inner` methods with provider-specific API logic.

---

## Request and Response Data Structures

The client system uses strongly-typed data structures to represent API requests and responses, ensuring type safety across all provider implementations.

### Request Types

**ChatCompletionsData** [src/client/common.rs:281-287]()
```
- messages: Vec<Message>
- temperature: Option<f64>
- top_p: Option<f64>
- functions: Option<Vec<FunctionDeclaration>>
- stream: bool
```

**EmbeddingsData** [src/client/common.rs:308-317]()
```
- texts: Vec<String>
- query: bool
```

**RerankData** [src/client/common.rs:322-336]()
```
- query: String
- documents: Vec<String>
- top_n: usize
```

### Response Types

**ChatCompletionsOutput** [src/client/common.rs:290-305]()
```
- text: String
- tool_calls: Vec<ToolCall>
- id: Option<String>
- input_tokens: Option<u64>
- output_tokens: Option<u64>
```

**EmbeddingsOutput**: Type alias for `Vec<Vec<f32>>` [src/client/common.rs:319]()

**RerankOutput**: Type alias for `Vec<RerankResult>` [src/client/common.rs:338]()

**RerankResult** [src/client/common.rs:340-344]()
```
- index: usize
- relevance_score: f64
```

**Sources**: [src/client/common.rs:281-344]()

---

## Request Construction and Execution Flow

The client system follows a consistent request construction and execution pattern across all providers:

```mermaid
sequenceDiagram
    participant Input
    participant Client
    participant RequestData
    participant Patching
    participant ReqwestClient
    participant Provider

    Input->>Client: chat_completions(input)
    Client->>Client: build_client()
    Note over Client: Creates ReqwestClient<br/>with timeout, proxy, user-agent
    
    Input->>Input: prepare_completion_data(model, stream)
    Input-->>Client: ChatCompletionsData
    
    Client->>Client: chat_completions_inner(client, data)
    
    Note over Client: Provider-specific implementation
    Client->>RequestData: Create RequestData<br/>(url, headers, body)
    
    Client->>Patching: patch_request_data(request_data)
    Note over Patching: Apply model patches<br/>Apply env var patches<br/>Apply config patches
    
    Patching-->>Client: Patched RequestData
    
    Client->>RequestData: into_builder(client)
    RequestData->>ReqwestClient: POST with JSON body
    
    ReqwestClient->>Provider: HTTP Request
    Provider-->>ReqwestClient: HTTP Response
    
    ReqwestClient-->>Client: Response data
    Client->>Client: Parse response
    Client-->>Input: ChatCompletionsOutput
```

**Sources**: [src/client/common.rs:68-78, 122-133, 151-191]()

### Key Steps

1. **Client Building** [src/client/common.rs:51-66](): Creates a `ReqwestClient` with configuration from `ExtraConfig` (proxy, timeout) and `GlobalConfig` (user-agent).

2. **Data Preparation**: `Input::prepare_completion_data()` converts the input into provider-agnostic `ChatCompletionsData`.

3. **Request Data Construction**: Provider-specific implementation creates a `RequestData` struct with URL, headers, and JSON body.

4. **Request Patching** [src/client/common.rs:160-191](): Applies model-specific patches, environment variable overrides, and configuration patches to the request.

5. **Request Execution**: `RequestData::into_builder()` [src/client/common.rs:249-259]() converts the data into a `reqwest::RequestBuilder` and executes the POST request.

6. **Response Parsing**: Provider-specific parsing logic converts the HTTP response into `ChatCompletionsOutput`.

---

## Request Patching System

The request patching system provides a flexible mechanism to modify API requests without changing core client logic. Patches can be applied at three levels (in order of precedence):

```mermaid
graph TB
    subgraph "Patch Sources"
        ModelPatch["Model Patch<br/>(models.yaml)"]
        EnvPatch["Environment Variable<br/>(AICHAT_PATCH_*)"]
        ConfigPatch["Config Patch<br/>(config.yaml)"]
    end
    
    subgraph "Patching Logic"
        CheckModel["Check model.patch()"]
        CheckEnv["Check env var<br/>AICHAT_PATCH_{CLIENT}_{API}"]
        CheckConfig["Check patch_config()<br/>RequestPatch"]
        ApplyPatch["Apply JSON patch<br/>to RequestData"]
    end
    
    subgraph "RequestData Fields"
        URL["url: String"]
        Headers["headers: IndexMap"]
        Body["body: Value"]
    end
    
    ModelPatch --> CheckModel
    EnvPatch --> CheckEnv
    ConfigPatch --> CheckConfig
    
    CheckModel --> ApplyPatch
    CheckEnv --> ApplyPatch
    CheckConfig --> ApplyPatch
    
    ApplyPatch --> URL
    ApplyPatch --> Headers
    ApplyPatch --> Body
```

**Sources**: [src/client/common.rs:160-191]()

### RequestData Structure

The `RequestData` struct [src/client/common.rs:215-278]() encapsulates all request components:

| Field | Type | Purpose |
|-------|------|---------|
| `url` | `String` | API endpoint URL |
| `headers` | `IndexMap<String, String>` | HTTP headers |
| `body` | `Value` | JSON request body |

### Patch Application

The `apply_patch()` method [src/client/common.rs:261-277]() supports:
- **URL replacement**: `patch["url"]` overrides the request URL
- **Body merging**: `patch["body"]` is merged with existing body using JSON merge patch
- **Header modification**: `patch["headers"]` adds or removes headers (null values remove headers)

**Sources**: [src/client/common.rs:215-278]()

---

## Provider Registration System

The `register_client!` macro [src/client/mod.rs:15-34]() provides a declarative way to register all supported providers. It generates boilerplate code for provider initialization and configuration management.

### Registered Providers

```rust
register_client!(
    (openai, "openai", OpenAIConfig, OpenAIClient),
    (openai_compatible, "openai-compatible", OpenAICompatibleConfig, OpenAICompatibleClient),
    (gemini, "gemini", GeminiConfig, GeminiClient),
    (claude, "claude", ClaudeConfig, ClaudeClient),
    (cohere, "cohere", CohereConfig, CohereClient),
    (azure_openai, "azure-openai", AzureOpenAIConfig, AzureOpenAIClient),
    (vertexai, "vertexai", VertexAIConfig, VertexAIClient),
    (bedrock, "bedrock", BedrockConfig, BedrockClient),
);
```

### OpenAI-Compatible Providers

The system supports 18 OpenAI-compatible providers through a single `OpenAICompatibleClient` implementation [src/client/mod.rs:36-62]():

| Provider | API Base |
|----------|----------|
| ai21 | `https://api.ai21.com/studio/v1` |
| cloudflare | `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1` |
| deepinfra | `https://api.deepinfra.com/v1/openai` |
| deepseek | `https://api.deepseek.com` |
| ernie | `https://qianfan.baidubce.com/v2` |
| github | `https://models.inference.ai.azure.com` |
| groq | `https://api.groq.com/openai/v1` |
| hunyuan | `https://api.hunyuan.cloud.tencent.com/v1` |
| minimax | `https://api.minimax.chat/v1` |
| mistral | `https://api.mistral.ai/v1` |
| moonshot | `https://api.moonshot.cn/v1` |
| openrouter | `https://openrouter.ai/api/v1` |
| perplexity | `https://api.perplexity.ai` |
| qianwen | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| xai | `https://api.x.ai/v1` |
| zhipuai | `https://open.bigmodel.cn/api/paas/v4` |
| jina | `https://api.jina.ai/v1` (RAG-dedicated) |
| voyageai | `https://api.voyageai.com/v1` (RAG-dedicated) |

**Sources**: [src/client/mod.rs:15-62]()

---

## API Execution Helpers

The client system provides high-level helper functions for executing API calls with common patterns:

### call_chat_completions

[src/client/common.rs:406-439]()

Executes a blocking chat completion request with spinner animation:
- Runs `client.chat_completions()` with abort signal support
- Optionally extracts code blocks from response
- Prints markdown-formatted output if requested
- Evaluates tool calls and returns results
- Returns `Result<(String, Vec<ToolResult>)>`

### call_chat_completions_streaming

[src/client/common.rs:441-475]()

Executes a streaming chat completion request:
- Creates an unbounded channel for SSE events
- Spawns parallel tasks for streaming (`client.chat_completions_streaming()`) and rendering (`render_stream()`)
- Handles abort signals
- Evaluates tool calls from accumulated stream
- Returns `Result<(String, Vec<ToolResult>)>`

**Sources**: [src/client/common.rs:406-475]()

---

## Configuration and Client Setup

### ExtraConfig

[src/client/common.rs:200-204]()

Provides optional HTTP client configuration:
- `proxy`: Optional proxy URL
- `connect_timeout`: Connection timeout in seconds (default: 10)

### RequestPatch

[src/client/common.rs:206-213]()

Defines API-specific patches:
- `chat_completions`: Patch for chat API
- `embeddings`: Patch for embeddings API
- `rerank`: Patch for rerank API

Each patch is an `ApiPatch` (type alias for `IndexMap<String, Value>`), mapping model name patterns to JSON patch objects.

**Sources**: [src/client/common.rs:200-213]()

---

## Error Handling

The `catch_error()` function [src/client/common.rs:493-533]() provides unified error parsing across providers. It handles multiple error response formats:

1. **Standard error object**: `data["error"]["type"]` and `data["error"]["message"]`
2. **Code-based errors**: `data["error"]["code"]` and `data["error"]["message"]`
3. **Array-based errors**: `data["errors"][0]["code"]` and `data["errors"][0]["message"]`
4. **Nested errors**: `data[0]["error"]["status"]` and `data[0]["error"]["message"]`
5. **Simple error strings**: `data["error"]` as string or `data["message"]` as string

The function returns formatted error messages with status codes or error types for debugging.

**Sources**: [src/client/common.rs:493-533]()

---

## Integration Points

The client system integrates with other major components:

| Component | Integration Point | Purpose |
|-----------|-------------------|---------|
| GlobalConfig | `client.global_config()` | Access to application configuration |
| Input | `input.prepare_completion_data()` | Convert input to API-ready format |
| Function Calling | `eval_tool_calls()` | Evaluate tool calls from response |
| Rendering | `render_stream()` | Display streaming responses |
| Model Registry | `client.model()` | Access model properties and limits |
| RAG System | `embeddings()` and `rerank()` | Document retrieval operations |

**Sources**: [src/client/common.rs:1-677]()

---

# Page: Client Trait and Request Pipeline

# Client Trait and Request Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)

</details>



## Purpose and Scope

This document describes the `Client` trait abstraction layer and the request processing pipeline that unifies communication with 20+ AI providers. It covers the trait interface, `RequestData` construction, the request patching system, and the flow from `Input` objects to HTTP requests. For details on specific provider implementations (OpenAI, Gemini, etc.), see [OpenAI and Compatible Providers](#7.2). For information on how models are selected and validated, see [Model Selection and Token Management](#7.3).

## The Client Trait Interface

The `Client` trait defines the contract that all AI provider implementations must satisfy. It provides four primary capabilities: chat completions (both streaming and non-streaming), embeddings generation, and document reranking.

```mermaid
graph TB
    ClientTrait["Client trait<br/>(src/client/common.rs:38)"]
    
    subgraph "Core Abstract Methods"
        ChatInner["chat_completions_inner<br/>(async)"]
        StreamInner["chat_completions_streaming_inner<br/>(async)"]
        EmbedInner["embeddings_inner<br/>(async, default impl bails)"]
        RerankInner["rerank_inner<br/>(async, default impl bails)"]
    end
    
    subgraph "Public API Methods"
        Chat["chat_completions<br/>(line 68)"]
        Stream["chat_completions_streaming<br/>(line 80)"]
        Embed["embeddings<br/>(line 108)"]
        Rerank["rerank<br/>(line 115)"]
    end
    
    subgraph "Configuration Accessors"
        GlobalCfg["global_config() -> &GlobalConfig"]
        ExtraCfg["extra_config() -> Option&lt;ExtraConfig&gt;"]
        PatchCfg["patch_config() -> Option&lt;RequestPatch&gt;"]
        ModelRef["model() -> &Model"]
    end
    
    subgraph "Request Construction"
        BuildClient["build_client() -> ReqwestClient"]
        RequestBuilder["request_builder() -> RequestBuilder"]
        PatchData["patch_request_data(&mut RequestData)"]
    end
    
    ClientTrait --> ChatInner
    ClientTrait --> StreamInner
    ClientTrait --> EmbedInner
    ClientTrait --> RerankInner
    
    ClientTrait --> Chat
    ClientTrait --> Stream
    ClientTrait --> Embed
    ClientTrait --> Rerank
    
    ClientTrait --> GlobalCfg
    ClientTrait --> ExtraCfg
    ClientTrait --> PatchCfg
    ClientTrait --> ModelRef
    
    ClientTrait --> BuildClient
    ClientTrait --> RequestBuilder
    ClientTrait --> PatchData
    
    Chat --> ChatInner
    Stream --> StreamInner
    Embed --> EmbedInner
    Rerank --> RerankInner
```

**Sources:** [src/client/common.rs:38-192]()

### Trait Methods

The `Client` trait defines three layers of methods:

**Configuration Accessors** [src/client/common.rs:39-49](): These methods provide access to configuration data that implementations must store:
- `global_config()`: Returns reference to the `GlobalConfig` (wrapped in `Arc<RwLock<Config>>`)
- `extra_config()`: Returns optional `ExtraConfig` with proxy and timeout settings
- `patch_config()`: Returns optional `RequestPatch` for request modifications
- `model()` and `model_mut()`: Access to the `Model` being used
- `name()`: Provider name identifier

**Public API Methods** provide orchestration logic with error handling, dry-run support, and abort signal handling:
- `chat_completions()` [src/client/common.rs:68-78](): Non-streaming chat completion with spinner
- `chat_completions_streaming()` [src/client/common.rs:80-106](): Streaming chat with `SseHandler`
- `embeddings()` [src/client/common.rs:108-113](): Text embedding generation
- `rerank()` [src/client/common.rs:115-120](): Document reranking

**Abstract Inner Methods** must be implemented by each provider:
- `chat_completions_inner()` [src/client/common.rs:122-126](): Core chat logic
- `chat_completions_streaming_inner()` [src/client/common.rs:128-133](): Streaming implementation
- `embeddings_inner()` [src/client/common.rs:135-141](): Embeddings (defaults to bail)
- `rerank_inner()` [src/client/common.rs:143-149](): Reranking (defaults to bail)

The separation between public and inner methods allows the trait to provide common functionality (dry-run handling, client building, error context) while delegating provider-specific logic to implementations.

**Sources:** [src/client/common.rs:38-149]()

## RequestData Structure and Construction

The `RequestData` struct [src/client/common.rs:215-219]() encapsulates all components needed to build an HTTP request:

| Field | Type | Purpose |
|-------|------|---------|
| `url` | `String` | API endpoint URL |
| `headers` | `IndexMap<String, String>` | HTTP headers (preserves insertion order) |
| `body` | `Value` | JSON request body |

### RequestData API

```mermaid
graph LR
    New["RequestData::new(url, body)"]
    BearerAuth["bearer_auth(token)"]
    Header["header(key, value)"]
    IntoBuilder["into_builder(client) -> RequestBuilder"]
    ApplyPatch["apply_patch(patch: Value)"]
    
    New --> BearerAuth
    BearerAuth --> Header
    Header --> ApplyPatch
    ApplyPatch --> IntoBuilder
    
    IntoBuilder --> ReqwestBuilder["reqwest::RequestBuilder"]
```

**RequestData Construction Flow:**

1. **Initialization** [src/client/common.rs:222-231](): Create with `new(url, body)` - initializes empty headers
2. **Authentication** [src/client/common.rs:233-239](): Call `bearer_auth(token)` to add `Authorization: Bearer {token}` header
3. **Custom Headers** [src/client/common.rs:241-247](): Add headers with `header(key, value)`
4. **Patching** [src/client/common.rs:261-277](): Apply modifications via `apply_patch(patch)` (see next section)
5. **Conversion** [src/client/common.rs:249-259](): Convert to `reqwest::RequestBuilder` with `into_builder(client)`

The `into_builder()` method [src/client/common.rs:249-259]() creates a POST request, applies all headers, and sets the JSON body. It logs the request URL and body at debug level for troubleshooting.

**Sources:** [src/client/common.rs:215-278]()

## Request Patching System

The request patching system allows dynamic modification of HTTP requests based on model names, provider types, or environment variables. This is crucial for supporting provider-specific API variations without hardcoding logic in each client implementation.

### Patch Sources and Precedence

```mermaid
graph TB
    Start["patch_request_data() invoked<br/>(line 160)"]
    
    ModelPatch["Model-level patch<br/>model().patch()"]
    EnvPatch["Environment variable patch<br/>AICHAT_PATCH_{CLIENT}_{API_TYPE}"]
    ConfigPatch["Config-level patch<br/>patch_config().{api_type}"]
    RegexMatch["Regex match against model name"]
    
    Start --> ModelPatch
    ModelPatch -->|"Some(patch)"| Apply1["apply_patch(patch)"]
    Apply1 --> CheckEnvOrConfig
    
    ModelPatch -->|None| CheckEnvOrConfig
    
    CheckEnvOrConfig{{"Env var exists OR<br/>config patch exists?"}}
    CheckEnvOrConfig -->|Yes| GetPatch["Get ApiPatch (IndexMap&lt;String, Value&gt;)"]
    CheckEnvOrConfig -->|No| End["Return (no further patching)"]
    
    GetPatch --> IterateKeys["Iterate patch keys"]
    IterateKeys --> EscapeSlash["Escape slashes: s|/|\\/|g"]
    EscapeSlash --> BuildRegex["Build regex: ^({key})$"]
    BuildRegex --> RegexMatch
    
    RegexMatch -->|"Match"| Apply2["apply_patch(value)<br/>and return"]
    RegexMatch -->|"No match"| NextKey["Next key"]
    NextKey --> IterateKeys
    
    Apply2 --> End
```

**Sources:** [src/client/common.rs:160-191]()

### Patch Application Logic

The `patch_request_data()` method [src/client/common.rs:160-191]() applies patches in this order:

1. **Model-Specific Patch** [src/client/common.rs:162-164](): If `model().patch()` returns a patch, apply it immediately via `request_data.apply_patch()`

2. **Environment Variable Patch** [src/client/common.rs:166-172](): Check for environment variable named `AICHAT_PATCH_{CLIENT}_{API_TYPE}` (e.g., `AICHAT_PATCH_OPENAI_CHAT_COMPLETIONS`). If present and valid JSON, parse into `ApiPatch` (type alias for `IndexMap<String, Value>`)

3. **Configuration Patch** [src/client/common.rs:173-177](): If no env var, extract patch from `patch_config()` using `model_type.extract_patch()`, which returns the appropriate patch based on API type (chat_completions, embeddings, or rerank)

4. **Regex Matching** [src/client/common.rs:182-190](): For each key-value pair in the patch map:
   - Escape forward slashes in the key (e.g., `gpt-4/turbo` → `gpt-4\/turbo`)
   - Build regex pattern `^({key})$` to match model names
   - If the regex matches `model().name()`, apply that patch and return
   - This allows patterns like `gpt-4.*` to match multiple models

**Patch Structure** [src/client/common.rs:261-277]():

The `apply_patch()` method supports three modification types:

```json
{
  "url": "https://override.api.url/v1/chat",  // Replace entire URL
  "body": {                                   // Merge into request body
    "temperature": 0.8,
    "custom_param": "value"
  },
  "headers": {                                // Modify headers
    "X-Custom-Header": "value",               // Add or replace
    "Authorization": null                     // Remove if null
  }
}
```

Body patches use JSON merge-patch semantics via `json_patch::merge()` [src/client/common.rs:266](). Header patches support both addition (string values) and removal (null values) [src/client/common.rs:268-275]().

**Sources:** [src/client/common.rs:160-191](), [src/client/common.rs:206-213](), [src/client/common.rs:261-277]()

## Request Pipeline Flow

The following diagram shows the complete flow from `Input` object to HTTP request:

```mermaid
sequenceDiagram
    participant Input as Input
    participant Client as Client (trait impl)
    participant BuildClient as build_client()
    participant PrepareData as prepare_completion_data()
    participant RequestBuilder as request_builder()
    participant PatchData as patch_request_data()
    participant RequestData as RequestData
    participant Reqwest as reqwest::Client
    
    Input->>Client: chat_completions(input)
    Client->>Client: Check dry_run flag (line 69)
    
    alt dry_run = true
        Client->>Input: echo_messages()
        Input-->>Client: message text
        Client-->>Input: Return ChatCompletionsOutput
    else dry_run = false
        Client->>BuildClient: build_client()
        BuildClient->>Reqwest: Create ReqwestClient with timeout/proxy
        Reqwest-->>BuildClient: client
        
        Client->>PrepareData: input.prepare_completion_data(model, false)
        PrepareData-->>Client: ChatCompletionsData
        
        Client->>Client: chat_completions_inner(&client, data)
        Note over Client: Provider implementation creates RequestData
        
        Client->>RequestBuilder: request_builder(&client, request_data)
        RequestBuilder->>PatchData: patch_request_data(&mut request_data)
        
        PatchData->>PatchData: Apply model patch
        PatchData->>PatchData: Apply env/config patch with regex
        PatchData-->>RequestBuilder: (patched request_data)
        
        RequestBuilder->>RequestData: request_data.into_builder(client)
        RequestData->>Reqwest: POST url with headers and JSON body
        Reqwest-->>RequestData: reqwest::RequestBuilder
        RequestData-->>RequestBuilder: builder
        RequestBuilder-->>Client: builder
        
        Client->>Reqwest: Execute request
        Reqwest-->>Client: Response
        Client-->>Input: ChatCompletionsOutput
    end
```

**Sources:** [src/client/common.rs:68-78](), [src/client/common.rs:51-66](), [src/client/common.rs:151-158](), [src/client/common.rs:160-191](), [src/client/common.rs:249-259]()

### Build Client Flow

The `build_client()` method [src/client/common.rs:51-66]() constructs a configured `reqwest::Client`:

1. **Timeout Configuration** [src/client/common.rs:54](): Extracts `connect_timeout` from `ExtraConfig`, defaults to 10 seconds
2. **Proxy Setup** [src/client/common.rs:55-57](): If proxy is configured in `ExtraConfig`, applies it via `set_proxy()`
3. **User Agent** [src/client/common.rs:58-60](): If `user_agent` is set in `GlobalConfig`, applies it to the builder
4. **Build** [src/client/common.rs:61-65](): Creates the client with the configured timeout

**Sources:** [src/client/common.rs:51-66]()

### Request Builder Flow

The `request_builder()` method [src/client/common.rs:151-158]() is the primary entry point for creating HTTP requests:

```rust
fn request_builder(
    &self,
    client: &reqwest::Client,
    mut request_data: RequestData,
) -> RequestBuilder {
    self.patch_request_data(&mut request_data);
    request_data.into_builder(client)
}
```

This method:
1. Receives a mutable `RequestData` from the provider implementation
2. Applies all patches via `patch_request_data()`
3. Converts to `reqwest::RequestBuilder`

Provider implementations create the initial `RequestData` with their API endpoint and request body structure, then call this method to get a fully configured request ready for execution.

**Sources:** [src/client/common.rs:151-158]()

## Response Data Types

The client system defines strongly-typed response structures for each API type:

### ChatCompletionsOutput

[src/client/common.rs:289-305]()

| Field | Type | Purpose |
|-------|------|---------|
| `text` | `String` | Generated text response |
| `tool_calls` | `Vec<ToolCall>` | Function/tool calls requested by the model |
| `id` | `Option<String>` | Response identifier (provider-specific) |
| `input_tokens` | `Option<u64>` | Number of tokens in the input |
| `output_tokens` | `Option<u64>` | Number of tokens in the output |

**Sources:** [src/client/common.rs:289-305]()

### EmbeddingsData and Output

**Request:** [src/client/common.rs:307-317]()

| Field | Type | Purpose |
|-------|------|---------|
| `texts` | `Vec<String>` | Text strings to embed |
| `query` | `bool` | Whether these are query embeddings (vs document embeddings) |

**Response:** [src/client/common.rs:319]()
```rust
pub type EmbeddingsOutput = Vec<Vec<f32>>;
```

Each text produces a vector of float32 values. The dimensionality depends on the embedding model.

**Sources:** [src/client/common.rs:307-319]()

### RerankData and Output

**Request:** [src/client/common.rs:321-336]()

| Field | Type | Purpose |
|-------|------|---------|
| `query` | `String` | Search query |
| `documents` | `Vec<String>` | Documents to rerank |
| `top_n` | `usize` | Number of top results to return |

**Response:** [src/client/common.rs:338-344]()
```rust
pub type RerankOutput = Vec<RerankResult>;

pub struct RerankResult {
    pub index: usize,           // Original document index
    pub relevance_score: f64,   // Relevance score (higher = more relevant)
}
```

**Sources:** [src/client/common.rs:321-344]()

## Top-Level API Functions

The module provides convenience functions for executing chat completions:

### call_chat_completions

[src/client/common.rs:406-439]()

Non-streaming chat completion with optional spinner and code extraction:

```rust
pub async fn call_chat_completions(
    input: &Input,
    print: bool,           // Print result to stdout
    extract_code: bool,    // Extract first code block
    client: &dyn Client,
    abort_signal: AbortSignal,
) -> Result<(String, Vec<ToolResult>)>
```

This function:
1. Executes `client.chat_completions()` wrapped in `abortable_run_with_spinner()` for progress feedback
2. If successful and `extract_code` is true, extracts the first code block from the response
3. If `print` is true, renders the output via `global_config().print_markdown()`
4. Evaluates any tool calls via `eval_tool_calls()`
5. Returns the text and tool results

**Sources:** [src/client/common.rs:406-439]()

### call_chat_completions_streaming

[src/client/common.rs:441-475]()

Streaming chat completion with real-time rendering:

```rust
pub async fn call_chat_completions_streaming(
    input: &Input,
    client: &dyn Client,
    abort_signal: AbortSignal,
) -> Result<(String, Vec<ToolResult>)>
```

This function:
1. Creates an unbounded channel (`tx`/`rx` pair) for event communication
2. Creates an `SseHandler` with the transmitter and abort signal
3. Spawns two concurrent tasks via `tokio::join!`:
   - `client.chat_completions_streaming()`: Produces SSE events into the channel
   - `render_stream()`: Consumes events and renders to terminal
4. Checks abort status and propagates errors
5. Extracts accumulated text and tool calls from the handler
6. Evaluates tool calls and returns results

**Sources:** [src/client/common.rs:441-475]()

## Error Handling

### catch_error Function

[src/client/common.rs:493-533]()

The `catch_error()` function provides standardized error parsing across different provider API error formats. It examines the response JSON for various error structures:

```mermaid
graph TD
    Start["catch_error(data, status)"]
    CheckStatus{{"Status in 200-299?"}}
    
    CheckStatus -->|Yes| Success["Return Ok()"]
    CheckStatus -->|No| LogError["debug! log response"]
    
    LogError --> Error1{{"data['error'] is object?"}}
    Error1 -->|Yes| TypeMsg{{"Has 'type' and 'message'?"}}
    TypeMsg -->|Yes| Bail1["bail!(message + type)"]
    TypeMsg -->|No| CodeMsg{{"Has 'code' and 'message'?"}}
    CodeMsg -->|Yes| Bail2["bail!(message + code)"]
    
    Error1 -->|No| Error2{{"data['errors'][0] is object?"}}
    Error2 -->|Yes| CodeMsg2{{"Has 'code' and 'message'?"}}
    CodeMsg2 -->|Yes| Bail3["bail!(message + status)"]
    
    Error2 -->|No| Error3{{"data[0]['error'] is object?"}}
    Error3 -->|Yes| StatusMsg{{"Has 'status' and 'message'?"}}
    StatusMsg -->|Yes| Bail4["bail!(message + status)"]
    
    Error3 -->|No| DetailStatus{{"Has 'detail' and 'status'?"}}
    DetailStatus -->|Yes| Bail5["bail!(detail + status)"]
    
    DetailStatus -->|No| ErrorStr{{"data['error'] is string?"}}
    ErrorStr -->|Yes| Bail6["bail!(error)"]
    
    ErrorStr -->|No| MessageStr{{"data['message'] is string?"}}
    MessageStr -->|Yes| Bail7["bail!(message)"]
    
    MessageStr -->|No| BailGeneric["bail!(Invalid response data)"]
```

This function handles error formats from multiple providers including OpenAI, Anthropic, Cohere, and others. It returns `Ok(())` for successful status codes (200-299) and attempts to extract meaningful error messages for all other cases.

**Sources:** [src/client/common.rs:493-533]()

## Configuration Structures

### ExtraConfig

[src/client/common.rs:200-204]()

```rust
pub struct ExtraConfig {
    pub proxy: Option<String>,
    pub connect_timeout: Option<u64>,
}
```

Provides client-level configuration for network settings. Used by `build_client()` to configure the HTTP client.

### RequestPatch

[src/client/common.rs:206-211]()

```rust
pub struct RequestPatch {
    pub chat_completions: Option<ApiPatch>,
    pub embeddings: Option<ApiPatch>,
    pub rerank: Option<ApiPatch>,
}

pub type ApiPatch = IndexMap<String, Value>;
```

Defines patches for each API type. The `ApiPatch` is a map from model name patterns (strings, potentially regex) to JSON patch objects.

**Sources:** [src/client/common.rs:200-213]()

---

# Page: OpenAI and Compatible Providers

# OpenAI and Compatible Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/mod.rs](src/client/mod.rs)
- [src/client/openai.rs](src/client/openai.rs)

</details>



This page documents the OpenAI client implementation and the OpenAI-compatible adapter that enables AIChat to connect to 18 additional LLM providers. The OpenAI client serves as both a direct implementation for OpenAI's API and as the foundational pattern for compatible providers. For the broader client abstraction system, see [Client Trait and Request Pipeline](#5.1). For model selection and metadata, see [Model Selection and Management](#5.3).

---

## OpenAI Client Architecture

The OpenAI client is implemented in [src/client/openai.rs]() and registered in [src/client/mod.rs:15-16](). It consists of a configuration structure and client implementation that adheres to the `Client` trait interface.

### OpenAIConfig Structure

```mermaid
graph TB
    subgraph "OpenAIConfig Structure"
        Config["OpenAIConfig<br/>(lines 12-22)"]
        
        Config --> Name["name: Option&lt;String&gt;"]
        Config --> ApiKey["api_key: Option&lt;String&gt;"]
        Config --> ApiBase["api_base: Option&lt;String&gt;<br/>default: https://api.openai.com/v1"]
        Config --> OrgId["organization_id: Option&lt;String&gt;"]
        Config --> Models["models: Vec&lt;ModelData&gt;"]
        Config --> Patch["patch: Option&lt;RequestPatch&gt;"]
        Config --> Extra["extra: Option&lt;ExtraConfig&gt;"]
    end
    
    subgraph "Client Implementation"
        Client["OpenAIClient"]
        Client --> ConfigFn["get_api_key()<br/>get_api_base()"]
        Client --> Prompts["PROMPTS: [PromptAction]<br/>Interactive setup"]
    end
    
    Config -.contains.-> Client
```

**Sources:** [src/client/openai.rs:12-29]()

The `OpenAIConfig` structure [src/client/openai.rs:12-22]() defines all configuration parameters:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `Option<String>` | Provider identifier |
| `api_key` | `Option<String>` | Authentication credential |
| `api_base` | `Option<String>` | Base URL override (default: `https://api.openai.com/v1`) |
| `organization_id` | `Option<String>` | OpenAI organization header |
| `models` | `Vec<ModelData>` | Model catalog entries |
| `patch` | `Option<RequestPatch>` | Request body/header modifications |
| `extra` | `Option<ExtraConfig>` | Additional provider-specific settings |

The `OpenAIClient` struct provides configuration accessor methods via the `config_get_fn!` macro [src/client/openai.rs:25-26](), which generate `get_api_key()` and `get_api_base()` helper functions.

---

## Client Trait Implementation

The OpenAI client implements the `Client` trait through the `impl_client_trait!` macro invocation [src/client/openai.rs:31-40]():

```mermaid
graph LR
    subgraph "Client Trait Methods"
        Chat["chat_completions /<br/>chat_completions_streaming"]
        Embed["embeddings"]
        Rerank["rerank"]
    end
    
    subgraph "OpenAI Implementations"
        PrepChat["prepare_chat_completions<br/>(lines 42-63)"]
        ExecChat["openai_chat_completions<br/>(lines 85-98)"]
        StreamChat["openai_chat_completions_streaming<br/>(lines 100-198)"]
        
        PrepEmbed["prepare_embeddings<br/>(lines 65-83)"]
        ExecEmbed["openai_embeddings<br/>(lines 200-214)"]
        
        NoopRerank["noop_prepare_rerank /<br/>noop_rerank"]
    end
    
    Chat --> PrepChat
    PrepChat --> ExecChat
    PrepChat --> StreamChat
    
    Embed --> PrepEmbed
    PrepEmbed --> ExecEmbed
    
    Rerank --> NoopRerank
```

**Sources:** [src/client/openai.rs:31-40]()

The implementation specifies three function groups:
1. **Chat completions:** `(prepare_chat_completions, openai_chat_completions, openai_chat_completions_streaming)`
2. **Embeddings:** `(prepare_embeddings, openai_embeddings)`
3. **Rerank:** `(noop_prepare_rerank, noop_rerank)` - OpenAI does not support reranking

---

## Chat Completions Request Pipeline

### Request Preparation

The `prepare_chat_completions` function [src/client/openai.rs:42-63]() constructs the HTTP request:

```mermaid
sequenceDiagram
    participant Client as "OpenAIClient"
    participant Prep as "prepare_chat_completions"
    participant Body as "openai_build_chat_completions_body"
    participant Request as "RequestData"
    
    Client->>Prep: ChatCompletionsData
    Prep->>Prep: get_api_key()
    Prep->>Prep: get_api_base()<br/>default: API_BASE
    
    Prep->>Body: data, model
    Body->>Body: Transform messages
    Body->>Body: Add temperature, top_p
    Body->>Body: Add max_tokens
    Body->>Body: Add tools if present
    Body-->>Prep: JSON body
    
    Prep->>Request: new(url, body)
    Prep->>Request: bearer_auth(api_key)
    
    alt organization_id present
        Prep->>Request: header("OpenAI-Organization", id)
    end
    
    Prep-->>Client: RequestData
```

**Sources:** [src/client/openai.rs:42-63]()

The function:
1. Retrieves `api_key` from configuration (required)
2. Constructs URL: `{api_base}/chat/completions` [src/client/openai.rs:51]()
3. Builds request body via `openai_build_chat_completions_body`
4. Sets Bearer authentication header
5. Optionally adds `OpenAI-Organization` header [src/client/openai.rs:58-60]()

### Message Body Construction

The `openai_build_chat_completions_body` function [src/client/openai.rs:226-344]() performs complex message transformation:

```mermaid
graph TB
    subgraph "Input Transformation"
        Input["ChatCompletionsData<br/>messages, temperature, top_p, functions, stream"]
        
        Input --> Transform["Message Transformation<br/>(lines 236-305)"]
    end
    
    subgraph "Message Content Handling"
        Transform --> ToolCalls["MessageContent::ToolCalls"]
        Transform --> Text["MessageContent::Text"]
        
        ToolCalls --> Sequence["sequence flag check"]
        Sequence -->|false| Batch["Batch mode:<br/>One assistant msg + N tool msgs"]
        Sequence -->|true| Sequential["Sequential mode:<br/>N pairs of (assistant + tool)"]
        
        Text --> StripThink["Strip \n\n` when regular content resumes (state 1→0)

### Tool Call Reconstruction

Tool calls are reconstructed incrementally [src/client/openai.rs:149-193]():

1. **Call ID Tracking** [src/client/openai.rs:160-161](): Each tool call has a composite ID `{id}/{index}`
2. **Name Accumulation** [src/client/openai.rs:180-186](): Function names arrive in fragments and are concatenated
3. **Argument Accumulation** [src/client/openai.rs:187-189](): JSON arguments stream as substrings
4. **Emission Logic** [src/client/openai.rs:162-174](): When a new call ID is detected, the previous tool call is finalized and emitted via `handler.tool_call()`

---

## Embeddings Support

The embeddings pipeline consists of request preparation [src/client/openai.rs:65-83]() and response handling [src/client/openai.rs:200-214]():

```mermaid
graph TB
    subgraph "Request Preparation"
        PrepEmbed["prepare_embeddings"]
        PrepEmbed --> GetKey["get_api_key()"]
        PrepEmbed --> GetBase["get_api_base()"]
        PrepEmbed --> BuildBody["openai_build_embeddings_body"]
        BuildBody --> EmbedBody["{ input: texts[],<br/>model: name }"]
        PrepEmbed --> Auth["bearer_auth(api_key)"]
        PrepEmbed --> OrgHeader["OpenAI-Organization header"]
    end
    
    subgraph "Response Handling"
        ExecEmbed["openai_embeddings"]
        ExecEmbed --> Send["send().await"]
        Send --> Parse["Parse JSON"]
        Parse --> Extract["EmbeddingsResBody"]
        Extract --> Data["data[].embedding"]
        Data --> Output["Vec&lt;Vec&lt;f32&gt;&gt;"]
    end
    
    PrepEmbed --> ExecEmbed
```

**Sources:** [src/client/openai.rs:65-83](), [src/client/openai.rs:200-214](), [src/client/openai.rs:346-351]()

The embeddings request body [src/client/openai.rs:346-351]() is minimal:
```json
{
  "input": ["text1", "text2", ...],
  "model": "model-name"
}
```

The response structure [src/client/openai.rs:216-224]() is deserialized and mapped to a flat vector of embeddings:
```rust
struct EmbeddingsResBody {
    data: Vec<EmbeddingsResBodyEmbedding>,
}

struct EmbeddingsResBodyEmbedding {
    embedding: Vec<f32>,
}
```

---

## OpenAI-Compatible Providers

AIChat uses an adapter pattern to support 18 additional providers with OpenAI-compatible APIs, defined in [src/client/mod.rs:36-62]():

```mermaid
graph TB
    subgraph "OpenAI-Compatible Adapter"
        Adapter["OpenAICompatibleClient<br/>(openai-compatible)"]
        
        Adapter --> ConfigOverride["Configuration Override"]
        ConfigOverride --> ApiBase["api_base from provider map"]
        ConfigOverride --> OrgHeader["No organization_id"]
    end
    
    subgraph "Supported Providers (18 total)"
        P1["ai21<br/>api.ai21.com/studio/v1"]
        P2["cloudflare<br/>api.cloudflare.com/.../ai/v1"]
        P3["deepinfra<br/>api.deepinfra.com/v1/openai"]
        P4["deepseek<br/>api.deepseek.com"]
        P5["ernie<br/>qianfan.baidubce.com/v2"]
        P6["github<br/>models.inference.ai.azure.com"]
        P7["groq<br/>api.groq.com/openai/v1"]
        P8["hunyuan<br/>api.hunyuan.cloud.tencent.com/v1"]
        P9["minimax<br/>api.minimax.chat/v1"]
        P10["mistral<br/>api.mistral.ai/v1"]
        P11["moonshot<br/>api.moonshot.cn/v1"]
        P12["openrouter<br/>openrouter.ai/api/v1"]
        P13["perplexity<br/>api.perplexity.ai"]
        P14["qianwen<br/>dashscope.aliyuncs.com/.../v1"]
        P15["xai<br/>api.x.ai/v1"]
        P16["zhipuai<br/>open.bigmodel.cn/api/paas/v4"]
        
        RAG1["jina<br/>api.jina.ai/v1"]
        RAG2["voyageai<br/>api.voyageai.com/v1"]
    end
    
    Adapter -.provides.-> P1
    Adapter -.provides.-> P2
    Adapter -.provides.-> P3
    Adapter -.provides.-> P4
    Adapter -.provides.-> P5
    Adapter -.provides.-> P6
    Adapter -.provides.-> P7
    Adapter -.provides.-> P8
    Adapter -.provides.-> P9
    Adapter -.provides.-> P10
    Adapter -.provides.-> P11
    Adapter -.provides.-> P12
    Adapter -.provides.-> P13
    Adapter -.provides.-> P14
    Adapter -.provides.-> P15
    Adapter -.provides.-> P16
    Adapter -.provides.-> RAG1
    Adapter -.provides.-> RAG2
```

**Sources:** [src/client/mod.rs:18-22](), [src/client/mod.rs:36-62]()

### Provider Catalog

The `OPENAI_COMPATIBLE_PROVIDERS` constant [src/client/mod.rs:36-62]() maps provider names to their base URLs:

| Provider | API Base URL | Category |
|----------|--------------|----------|
| ai21 | `https://api.ai21.com/studio/v1` | General LLM |
| cloudflare | `https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/v1` | General LLM |
| deepinfra | `https://api.deepinfra.com/v1/openai` | General LLM |
| deepseek | `https://api.deepseek.com` | General LLM |
| ernie | `https://qianfan.baidubce.com/v2` | General LLM |
| github | `https://models.inference.ai.azure.com` | General LLM |
| groq | `https://api.groq.com/openai/v1` | General LLM |
| hunyuan | `https://api.hunyuan.cloud.tencent.com/v1` | General LLM |
| minimax | `https://api.minimax.chat/v1` | General LLM |
| mistral | `https://api.mistral.ai/v1` | General LLM |
| moonshot | `https://api.moonshot.cn/v1` | General LLM |
| openrouter | `https://openrouter.ai/api/v1` | General LLM |
| perplexity | `https://api.perplexity.ai` | General LLM |
| qianwen | `https://dashscope.aliyuncs.com/compatible-mode/v1` | General LLM |
| xai | `https://api.x.ai/v1` | General LLM |
| zhipuai | `https://open.bigmodel.cn/api/paas/v4` | General LLM |
| jina | `https://api.jina.ai/v1` | RAG-dedicated (embeddings) |
| voyageai | `https://api.voyageai.com/v1` | RAG-dedicated (embeddings) |

### Configuration Pattern

Compatible providers are registered using the same configuration structure pattern but with the `openai-compatible` client type [src/client/mod.rs:18-22](). The system:

1. Uses the same request/response format as OpenAI
2. Overrides `api_base` with provider-specific URLs
3. Removes OpenAI-specific headers like `OpenAI-Organization`
4. Applies provider-specific patches via the `RequestPatch` system (documented in [Client Trait and Request Pipeline](#5.1))

The adapter reuses the OpenAI implementation functions:
- `openai_build_chat_completions_body` for request construction
- `openai_chat_completions` / `openai_chat_completions_streaming` for response handling
- `openai_build_embeddings_body` and `openai_embeddings` for embeddings

This design allows 18 providers to be supported with minimal code duplication, relying on the fact that many providers have adopted OpenAI's API format as a de facto standard.

**Sources:** [src/client/mod.rs:15-34](), [src/client/mod.rs:36-62]()

---

# Page: Model Selection and Token Management

# Model Selection and Token Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/client/model.rs](src/client/model.rs)
- [src/config/input.rs](src/config/input.rs)
- [src/serve.rs](src/serve.rs)

</details>



This document explains how aichat selects models for API calls and manages token limits. It covers the `Model` struct, the `retrieve_model()` function for model selection, token calculation algorithms, and token limit validation. For information about how models are defined in `models.yaml` and provider integration, see [models.yaml Structure and Model Types](#4.1). For the `Client` trait interface and how clients use models, see [Client Trait and Request Pipeline](#7.1).

---

## Model Structure and Properties

The `Model` struct represents a configured LLM model with metadata about its capabilities and token limits. Each model is identified by a `client_name` (provider) and contains a `ModelData` struct with properties.

**Model Identification and Properties**

```mermaid
graph TB
    Model["Model Struct<br/>[model.rs:18-22]()"]
    ModelData["ModelData Struct<br/>[model.rs:295-334]()"]
    
    Model --> client_name["client_name: String"]
    Model --> data["data: ModelData"]
    
    data --> ModelData
    
    ModelData --> name["name: String"]
    ModelData --> model_type["model_type: String"]
    ModelData --> max_input["max_input_tokens: Option&lt;usize&gt;"]
    ModelData --> max_output["max_output_tokens: Option&lt;isize&gt;"]
    ModelData --> input_price["input_price: Option&lt;f64&gt;"]
    ModelData --> output_price["output_price: Option&lt;f64&gt;"]
    ModelData --> vision["supports_vision: bool"]
    ModelData --> functions["supports_function_calling: bool"]
    ModelData --> no_stream["no_stream: bool"]
    ModelData --> patch["patch: Option&lt;Value&gt;"]
    
    ModelData --> embedding_props["Embedding-only:<br/>max_tokens_per_chunk<br/>default_chunk_size<br/>max_batch_size"]
```

**Sources:** [src/client/model.rs:18-334]()

The `Model` struct exposes accessor methods for its properties:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `id()` | `String` | Returns `{client_name}:{model_name}` or just `{client_name}` if name is empty |
| `client_name()` | `&str` | Provider name (e.g., "openai", "anthropic") |
| `name()` | `&str` | Model name as stored in config |
| `real_name()` | `&str` | Actual API model name (falls back to `name()` if not set) |
| `model_type()` | `ModelType` | Chat, Embedding, or Reranker based on `model_type` field |
| `max_input_tokens()` | `Option<usize>` | Maximum input token limit |
| `max_output_tokens()` | `Option<isize>` | Maximum output token limit |
| `patch()` | `Option<&Value>` | Request patch for model-specific modifications |

**Sources:** [src/client/model.rs:91-219]()

---

## Model Type System

Models are categorized into three types, each serving different purposes in the system.

```mermaid
graph LR
    ModelType["ModelType Enum<br/>[model.rs:356-361]()"]
    
    ModelType --> Chat["Chat<br/>Text generation<br/>Function calling<br/>Vision support"]
    ModelType --> Embedding["Embedding<br/>Vector generation<br/>RAG support<br/>Chunking params"]
    ModelType --> Reranker["Reranker<br/>Document ranking<br/>Relevance scoring"]
    
    Chat --> chat_api["API: chat_completions"]
    Embedding --> embed_api["API: embeddings"]
    Reranker --> rerank_api["API: rerank"]
```

**Sources:** [src/client/model.rs:356-397]()

The `ModelType` enum provides helper methods:

- **`can_create_from_name()`**: Returns `true` for Chat and Reranker models, which can be dynamically created from just a name. Embedding models require explicit configuration due to chunking parameters.
- **`api_name()`**: Returns the API endpoint name ("chat_completions", "embeddings", or "rerank")
- **`extract_patch()`**: Extracts the appropriate request patch from `RequestPatch` based on model type

**Sources:** [src/client/model.rs:373-397]()

---

## Model Selection and Retrieval

Model selection happens through the `Model::retrieve_model()` function, which resolves model identifiers to concrete `Model` instances.

**Model Retrieval Flow**

```mermaid
graph TB
    Start["retrieve_model(config, model_id, model_type)"]
    
    Start --> ParseID["Parse model_id"]
    
    ParseID --> HasColon{"Contains ':'?"}
    
    HasColon -->|Yes| SplitID["Split into<br/>client_name:model_name"]
    HasColon -->|No| ClientOnly["client_name only<br/>model_name = None"]
    
    SplitID --> CheckName{"model_name<br/>is_empty()?"}
    CheckName -->|Yes| ClientOnly
    CheckName -->|No| HasName["Has explicit model_name"]
    
    HasName --> FindExact["Search in list_all_models()<br/>for exact id match"]
    ClientOnly --> FindByClient["Search in list_all_models()<br/>for client_name + model_type"]
    
    FindExact --> MatchFound{"Found?"}
    MatchFound -->|Yes| ValidateType["Validate model_type<br/>matches requested"]
    ValidateType --> Return["Return Model"]
    
    MatchFound -->|No| CheckDynamic{"client_name valid<br/>and can_create_<br/>from_name()?"}
    CheckDynamic -->|Yes| CreateNew["Create new Model<br/>with model_type"]
    CheckDynamic -->|No| Error["bail! Unknown model"]
    
    FindByClient --> ClientFound{"Found?"}
    ClientFound -->|Yes| Return
    ClientFound -->|No| Error
    
    CreateNew --> Return
```

**Sources:** [src/client/model.rs:48-89]()

**Model ID Format**

Model IDs follow the pattern `{client_name}:{model_name}`:
- `"openai:gpt-4"` - Explicit model selection
- `"openai:"` - Use default model for client
- `"openai"` - Shorthand for default model

**Sources:** [src/client/model.rs:50-59]()

**Example Usage in Server Mode**

The server mode demonstrates model retrieval for different model types:

```
// Chat model selection
config.write().set_model(&model_name)?;
let client = init_client(&config, None)?;

// Embedding model retrieval
let embedding_model = Model::retrieve_model(
    &config.read(), 
    &embedding_model_id, 
    ModelType::Embedding
)?;

// Reranker model retrieval
let reranker_model = Model::retrieve_model(
    &config.read(), 
    &reranker_model_id, 
    ModelType::Reranker
)?;
```

**Sources:** [src/serve.rs:291-549]()

---

## Token Calculation

Token calculation is critical for managing API costs and staying within model limits. The system estimates tokens using character-based heuristics.

**Token Estimation Components**

```mermaid
graph TB
    total_tokens["total_tokens(messages)<br/>[model.rs:271-282]()"]
    
    total_tokens --> messages_tokens["messages_tokens(messages)<br/>[model.rs:234-269]()"]
    total_tokens --> per_msg["PER_MESSAGES_TOKENS = 5<br/>[model.rs:15]()"]
    total_tokens --> basis["BASIS_TOKENS = 2<br/>[model.rs:16]()"]
    
    messages_tokens --> content_type{"Message Content Type"}
    
    content_type --> text["MessageContent::Text<br/>estimate_token_length(text)"]
    content_type --> array["MessageContent::Array<br/>Sum of text parts<br/>Images = 0 tokens"]
    content_type --> tools["MessageContent::ToolCalls<br/>text + serialized tool_results"]
    
    text --> strip_think["Strip think tags<br/>from assistant messages<br/>[model.rs:241-243]()"]
    
    total_tokens --> formula["Formula:<br/>message_tokens +<br/>num_messages * 5"]
```

**Sources:** [src/client/model.rs:15-282]()

**Token Calculation Formula**

The `total_tokens()` method implements the calculation:

```
total_tokens = messages_tokens + (num_messages * PER_MESSAGES_TOKENS) + BASIS_TOKENS
```

However, if the last message is from the assistant (not user), it uses:
```
total_tokens = messages_tokens + ((num_messages - 1) * PER_MESSAGES_TOKENS)
```

This adjustment accounts for the fact that assistant messages don't trigger a new API call.

**Sources:** [src/client/model.rs:271-282]()

**Special Token Handling**

The system applies special processing for token calculation:

1. **Think Tags**: For assistant messages (except the last one), the system strips `` tags before counting tokens using `strip_think_tag()`. This prevents internal reasoning tokens from counting against limits.

2. **Images**: In `MessageContent::Array`, image parts (`MessageContentPart::ImageUrl`) contribute 0 tokens to the count, as image tokens are calculated separately by providers.

3. **Tool Calls**: Tool results are serialized to JSON and their token count is estimated from the serialized form.

**Sources:** [src/client/model.rs:234-269]()

---

## Token Validation and Limits

Token validation ensures requests don't exceed model limits before sending to APIs.

**Token Validation Flow**

```mermaid
graph TB
    PrepareData["prepare_completion_data()<br/>[input.rs:233-250]()"]
    
    PrepareData --> BuildMsgs["build_messages()"]
    BuildMsgs --> PatchMsgs["patch_messages(model)"]
    PatchMsgs --> Guard["model.guard_max_input_tokens(messages)"]
    
    Guard --> CalcTotal["total = total_tokens(messages)<br/>+ BASIS_TOKENS"]
    CalcTotal --> CheckLimit{"max_input_tokens<br/>defined?"}
    
    CheckLimit -->|No| Return["Return ChatCompletionsData"]
    CheckLimit -->|Yes| Compare{"total >= max?"}
    
    Compare -->|No| Return
    Compare -->|Yes| Error["bail! 'Exceed max_input_tokens limit'"]
```

**Sources:** [src/config/input.rs:233-250](), [src/client/model.rs:284-292]()

**Guard Implementation**

The `guard_max_input_tokens()` method enforces token limits:

```rust
pub fn guard_max_input_tokens(&self, messages: &[Message]) -> Result<()> {
    let total_tokens = self.total_tokens(messages) + BASIS_TOKENS;
    if let Some(max_input_tokens) = self.data.max_input_tokens {
        if total_tokens >= max_input_tokens {
            bail!("Exceed max_input_tokens limit")
        }
    }
    Ok(())
}
```

The validation is called in `Input::prepare_completion_data()` before constructing the API request:

```rust
let mut messages = self.build_messages()?;
patch_messages(&mut messages, model);
model.guard_max_input_tokens(&messages)?;  // Validation here
```

**Sources:** [src/client/model.rs:284-292](), [src/config/input.rs:238-240]()

---

## Max Tokens Parameter Management

The system manages the `max_tokens` parameter (output limit) separately from input token validation.

**Max Tokens Configuration**

```mermaid
graph TB
    ModelData["ModelData"]
    
    ModelData --> max_out["max_output_tokens:<br/>Option&lt;isize&gt;"]
    ModelData --> require["require_max_tokens:<br/>bool"]
    
    max_out --> param["max_tokens_param()"]
    require --> param
    
    param --> Check{"require_max_tokens?"}
    Check -->|Yes| Return1["Some(max_output_tokens)"]
    Check -->|No| Return2["None"]
    
    SetMethod["set_max_tokens(max, required)"]
    SetMethod --> Update1["Update max_output_tokens"]
    SetMethod --> Update2["Update require_max_tokens"]
```

**Sources:** [src/client/model.rs:213-232]()

**API Usage**

The `max_tokens_param()` method determines whether to include `max_tokens` in API requests:

- Returns `Some(max_output_tokens)` if `require_max_tokens` is true
- Returns `None` otherwise (letting the provider use its default)

Some models (like Claude) require explicit `max_tokens` values, while others make it optional. The `set_max_tokens()` method allows runtime modification:

```rust
client.model_mut().set_max_tokens(max_tokens, true);
```

In server mode, this is used to respect client-provided `max_tokens` values:

```rust
if max_tokens.is_some() {
    client.model_mut().set_max_tokens(max_tokens, true);
}
```

**Sources:** [src/client/model.rs:213-232](), [src/serve.rs:304-306]()

---

## Model Registry and ALL_PROVIDER_MODELS

The system maintains a global registry of all available models loaded from `models.yaml`.

**Model Registry Structure**

```mermaid
graph TB
    LazyLock["ALL_PROVIDER_MODELS<br/>LazyLock&lt;Vec&lt;ProviderModels&gt;&gt;<br/>[common.rs:25-29]()"]
    
    LazyLock --> Init["Initialization"]
    Init --> TryOverride["Config::loal_models_override()"]
    TryOverride --> CheckResult{"Override exists?"}
    
    CheckResult -->|Yes| UseOverride["Use override models"]
    CheckResult -->|No| UseBuiltin["serde_yaml::from_str(MODELS_YAML)"]
    
    UseBuiltin --> EmbeddedYAML["MODELS_YAML = include_str!<br/>('../../models.yaml')<br/>[common.rs:23]()"]
    
    UseOverride --> ProviderModels
    UseBuiltin --> ProviderModels
    
    ProviderModels["Vec&lt;ProviderModels&gt;"]
    ProviderModels --> Provider["ProviderModels {<br/>  provider: String,<br/>  models: Vec&lt;ModelData&gt;<br/>}"]
```

**Sources:** [src/client/common.rs:23-29](), [src/client/model.rs:346-350]()

The `ALL_PROVIDER_MODELS` lazy static is initialized once on first access and contains all models from `models.yaml` (or a user-provided override). The `list_all_models()` function iterates over this registry to build the complete list of available `Model` instances:

```rust
pub static ALL_PROVIDER_MODELS: LazyLock<Vec<ProviderModels>> = LazyLock::new(|| {
    Config::loal_models_override()
        .ok()
        .unwrap_or_else(|| serde_yaml::from_str(MODELS_YAML).unwrap())
});
```

**Sources:** [src/client/common.rs:25-29]()

---

## Model Description Generation

The `description()` method generates human-readable summaries of model capabilities for display purposes.

**Description Format by Model Type**

| Model Type | Format | Example |
|------------|--------|---------|
| Chat | `{max_in} / {max_out} \| {in_price} / {out_price} {capabilities}` | `128000 / 4096 \| 0.0025 / 0.01 👁 ⚒` |
| Embedding | `max-tokens:{max};max-batch:{batch};price:{price}` | `max-tokens:8192;max-batch:100;price:0.00013` |
| Reranker | Empty string | `""` |

Capabilities icons:
- 👁 = `supports_vision`
- ⚒ = `supports_function_calling`

**Sources:** [src/client/model.rs:129-175]()

---

## Integration with Input Processing

The model selection and token management integrate tightly with the `Input` struct during request preparation.

**Input to API Request Flow**

```mermaid
graph TB
    Input["Input Struct"]
    
    Input --> CreateClient["create_client()<br/>[input.rs:222-224]()"]
    CreateClient --> InitClient["init_client(config, role.model())"]
    
    Input --> PrepareData["prepare_completion_data(model, stream)<br/>[input.rs:233-250]()"]
    
    PrepareData --> BuildMsgs["build_messages()<br/>From session or role"]
    BuildMsgs --> Patch["patch_messages(model)<br/>Model-specific adjustments"]
    Patch --> Guard["model.guard_max_input_tokens()<br/>Validate token limits"]
    Guard --> Extract["Extract temperature,<br/>top_p, functions"]
    Extract --> Construct["ChatCompletionsData {<br/>  messages,<br/>  temperature,<br/>  top_p,<br/>  functions,<br/>  stream<br/>}"]
```

**Sources:** [src/config/input.rs:222-250]()

The `Input::create_client()` method obtains the model from the role:

```rust
pub fn create_client(&self) -> Result<Box<dyn Client>> {
    init_client(&self.config, Some(self.role().model().clone()))
}
```

Then `prepare_completion_data()` uses that model for token validation and building the final request data structure.

**Sources:** [src/config/input.rs:222-250]()

---

# Page: AI Agents

# AI Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.agent.example.yaml](config.agent.example.yaml)
- [src/config/agent.rs](src/config/agent.rs)
- [src/function.rs](src/function.rs)

</details>



AI Agents represent the highest-level abstraction in aichat for creating specialized AI assistants. An agent combines three core components: **Instructions** (prompt/behavior), **Tools** (function calling), and **Documents** (RAG). This makes agents the CLI equivalent of OpenAI's GPTs, providing a self-contained, configurable AI assistant with access to external capabilities and knowledge.

Agents differ from [Roles](#3.3) by including tool access and document integration, and from [Sessions](#3.4) by defining behavior rather than managing conversation history. For details on function calling mechanics, see [Function Calling and Tool Execution](#8.4). For RAG integration details, see [RAG System](#9).

**Sources:** [README.md:102-107](), [src/config/agent.rs:1-30]()

## Agent Composition and Architecture

### Core Components

The `Agent` struct in [src/config/agent.rs:18-30]() is composed of multiple subsystems:

```mermaid
graph TB
    Agent["Agent Struct<br/>(src/config/agent.rs)"]
    
    subgraph "Configuration Layer"
        AgentConfig["AgentConfig<br/>model, temperature, top_p,<br/>use_tools, agent_prelude,<br/>instructions, variables"]
        AgentDefinition["AgentDefinition<br/>name, description, version,<br/>instructions, dynamic_instructions,<br/>variables, conversation_starters,<br/>documents"]
    end
    
    subgraph "Runtime State"
        SharedVars["shared_variables:<br/>AgentVariables"]
        SessionVars["session_variables:<br/>Option&lt;AgentVariables&gt;"]
        SharedDynInst["shared_dynamic_instructions:<br/>Option&lt;String&gt;"]
        SessionDynInst["session_dynamic_instructions:<br/>Option&lt;String&gt;"]
    end
    
    subgraph "External Systems"
        Functions["functions: Functions<br/>Tool declarations"]
        RAG["rag: Option&lt;Arc&lt;Rag&gt;&gt;<br/>Document corpus"]
        Model["model: Model<br/>LLM instance"]
    end
    
    Agent --> AgentConfig
    Agent --> AgentDefinition
    Agent --> SharedVars
    Agent --> SessionVars
    Agent --> SharedDynInst
    Agent --> SessionDynInst
    Agent --> Functions
    Agent --> RAG
    Agent --> Model
    
    AgentConfig -.->|"loaded from"| ConfigFile["config.yaml"]
    AgentDefinition -.->|"loaded from"| IndexFile["index.yaml"]
    Functions -.->|"loaded from"| FunctionsFile["functions.json"]
    RAG -.->|"loaded from"| RagFile["rag.bin"]
```

**Sources:** [src/config/agent.rs:18-30](), [src/config/agent.rs:369-385](), [src/config/agent.rs:433-450]()

### Agent vs AgentConfig vs AgentDefinition

The agent system separates concerns across three data structures:

| Structure | Purpose | Location | Mutability |
|-----------|---------|----------|------------|
| `Agent` | Runtime container with active state | Memory | Mutable during execution |
| `AgentConfig` | User-configurable parameters | `config.yaml` | User-editable |
| `AgentDefinition` | Agent metadata and schema | `index.yaml` | Agent author-defined |

**AgentConfig** [src/config/agent.rs:369-385]() contains operational parameters that users can override:
- `model_id`: LLM to use (falls back to global config if unset)
- `temperature` / `top_p`: Generation parameters
- `use_tools`: Comma-separated list of additional tools to enable
- `agent_prelude`: Session name to auto-start when agent activates
- `instructions`: Static override for agent instructions
- `variables`: Default values for agent variables

**AgentDefinition** [src/config/agent.rs:433-450]() contains immutable agent metadata:
- `name`, `description`, `version`: Agent identity
- `instructions`: Base prompt template with variable placeholders
- `dynamic_instructions`: Boolean flag for runtime instruction generation
- `variables`: Variable schema (name, description, default)
- `conversation_starters`: Suggested prompts for users
- `documents`: Paths to files for RAG initialization

**Sources:** [src/config/agent.rs:369-431](), [src/config/agent.rs:433-509]()

## File System Layout and Initialization

### Directory Structure

Each agent occupies a directory under the functions directory with this structure:

```
<config-dir>/functions/<agent-name>/
├── index.yaml           # AgentDefinition (required)
├── config.yaml          # AgentConfig (optional)
├── functions.json       # FunctionDeclarations (optional)
├── bin/                 # Executable tools (optional)
│   └── <tool-scripts>
├── <documents>          # RAG source files
└── data/
    └── rag.bin         # Embedded document index
```

The agent name is also registered in `<config-dir>/functions/agents.txt` for discovery [src/config/agent.rs:521-538]().

**Sources:** [src/config/agent.rs:38-45]()

### Initialization Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Agent_init["Agent::init()"]
    participant FS["File System"]
    participant AgentDefinition
    participant AgentConfig
    participant Functions
    participant Rag
    
    Caller->>Agent_init: init(config, name, abort_signal)
    
    Agent_init->>FS: Check index.yaml exists
    FS-->>Agent_init: definition_file_path
    
    alt index.yaml missing
        Agent_init-->>Caller: bail "Unknown agent"
    end
    
    Agent_init->>AgentDefinition: load(definition_file_path)
    AgentDefinition-->>Agent_init: definition
    
    Agent_init->>FS: Check config.yaml exists
    alt config.yaml exists
        Agent_init->>AgentConfig: load(config_path)
        AgentConfig-->>Agent_init: agent_config
    else no config.yaml
        Agent_init->>AgentConfig: new(global_config)
        AgentConfig-->>Agent_init: agent_config
    end
    
    Agent_init->>AgentConfig: load_envs(agent_name)
    Note over AgentConfig: Override from env vars
    
    Agent_init->>FS: Check functions.json exists
    alt functions.json exists
        Agent_init->>Functions: init(functions_file_path)
        Functions-->>Agent_init: functions
    else no functions.json
        Agent_init-->>Agent_init: Functions::default()
    end
    
    Agent_init->>AgentDefinition: replace_tools_placeholder(functions)
    Note over AgentDefinition: Inject tool list into instructions
    
    Agent_init->>Agent_init: Determine model
    Note over Agent_init: From agent_config or global_config
    
    Agent_init->>FS: Check rag.bin exists
    alt rag.bin exists
        Agent_init->>Rag: load(config, name, rag_path)
        Rag-->>Agent_init: rag
    else documents defined
        Agent_init->>Caller: Prompt: "init RAG?"
        alt User confirms
            Agent_init->>Rag: init(config, name, rag_path, documents)
            Rag-->>Agent_init: rag
        end
    end
    
    Agent_init-->>Caller: Agent instance
```

Key initialization steps from [src/config/agent.rs:33-119]():

1. **Definition Loading** (line 39): Load `index.yaml` or fail if missing
2. **Config Loading** (line 46-50): Load `config.yaml` if present, otherwise create default from global config
3. **Environment Override** (line 59): Apply environment variable overrides (e.g., `OPENAI_AGENT_RESEARCHER_MODEL`)
4. **Functions Loading** (line 52-56): Load `functions.json` if present
5. **Tools Placeholder** (line 57): Replace `{{__tools__}}` in instructions with numbered tool list
6. **Model Resolution** (line 61-75): Use agent-specific model or inherit from global config
7. **RAG Initialization** (line 77-105): Load existing RAG or prompt to create from documents

**Sources:** [src/config/agent.rs:33-119](), [src/config/agent.rs:387-431]()

## Variable System

### Variable Scopes and Lifecycle

Agents support two variable scopes with different lifecycles:

```mermaid
stateDiagram-v2
    [*] --> AgentCreated: Agent::init()
    
    AgentCreated --> SharedScope: Set shared_variables
    SharedScope --> SharedScope: Variables persist across<br/>all sessions
    
    SharedScope --> SessionScope: Start session<br/>(set session_variables)
    SessionScope --> SessionScope: Variables isolated<br/>to session
    
    SessionScope --> SharedScope: exit_session()
    SharedScope --> [*]: Agent dropped
    
    note right of SharedScope
        Variables active when<br/>no session is running
    end note
    
    note right of SessionScope
        Variables scoped to<br/>active session only
    end note
```

The `Agent` struct maintains both scopes [src/config/agent.rs:23-24]():
- `shared_variables`: Active when no session is running
- `session_variables`: Active during session, overrides shared scope

The `variables()` method [src/config/agent.rs:248-253]() returns the appropriate scope:

```rust
pub fn variables(&self) -> &AgentVariables {
    match &self.session_variables {
        Some(variables) => variables,
        None => &self.shared_variables,
    }
}
```

**Sources:** [src/config/agent.rs:23-24](), [src/config/agent.rs:248-253](), [src/config/agent.rs:275-290]()

### Variable Definition and Initialization

Variables are defined in `AgentDefinition` as `AgentVariable` structs [src/config/agent.rs:511-519]():

```yaml
# In index.yaml
variables:
  - name: api_key
    description: "API key for service X"
    default: null
  - name: threshold
    description: "Score threshold for filtering"
    default: "0.8"
```

The `init_agent_variables()` function [src/config/agent.rs:121-181]() initializes variables with this precedence:

1. **Provided values**: Variables passed explicitly by caller
2. **Default values**: From `AgentVariable.default` field
3. **Interactive prompt**: For missing required variables (terminal only)
4. **Error**: If required variables unset in non-interactive mode

Variable initialization flow:

```mermaid
graph TD
    Start["init_agent_variables(agent_variables,<br/>provided_variables, no_interaction)"]
    
    Start --> CheckEmpty{agent_variables<br/>empty?}
    CheckEmpty -->|Yes| ReturnEmpty["return {}"]
    CheckEmpty -->|No| IterateVars["Iterate defined variables"]
    
    IterateVars --> CheckProvided{Variable in<br/>provided_variables?}
    CheckProvided -->|Yes| UseProvided["Use provided value"]
    CheckProvided -->|No| CheckDefault{Has default<br/>value?}
    
    CheckDefault -->|Yes| UseDefault["Use default value"]
    CheckDefault -->|No| CheckInteractive{no_interaction<br/>flag?}
    
    CheckInteractive -->|Yes| Skip["Skip variable"]
    CheckInteractive -->|No| CheckTerminal{IS_STDOUT_TERMINAL?}
    
    CheckTerminal -->|No| AddToUnset["Add to unset_variables"]
    CheckTerminal -->|Yes| Prompt["Prompt user for value"]
    
    UseProvided --> AddToOutput["Add to output map"]
    UseDefault --> AddToOutput
    Prompt --> AddToOutput
    Skip --> Next["Next variable"]
    AddToUnset --> Next
    AddToOutput --> Next
    
    Next --> MoreVars{More variables?}
    MoreVars -->|Yes| IterateVars
    MoreVars -->|No| CheckUnset{unset_variables<br/>empty?}
    
    CheckUnset -->|No| Error["bail! with list of<br/>required variables"]
    CheckUnset -->|Yes| Return["return output map"]
```

**Sources:** [src/config/agent.rs:121-181](), [src/config/agent.rs:511-519]()

### Variable Interpolation and Environment Export

Variables are interpolated into instructions using `{{variable_name}}` syntax [src/config/agent.rs:230-242]():

```rust
pub fn interpolated_instructions(&self) -> String {
    let mut output = /* ... get base instructions ... */;
    for (k, v) in self.variables() {
        output = output.replace(&format!("{{{{{k}}}}}"), v)
    }
    interpolate_variables(&mut output);
    output
}
```

Variables are also exported as environment variables for tool execution [src/config/agent.rs:255-265]():

```rust
pub fn variable_envs(&self) -> HashMap<String, String> {
    self.variables()
        .iter()
        .map(|(k, v)| {
            (
                format!("LLM_AGENT_VAR_{}", normalize_env_name(k)),
                v.clone(),
            )
        })
        .collect()
}
```

For example, a variable `api_key=sk-123` becomes environment variable `LLM_AGENT_VAR_API_KEY=sk-123` when tools execute.

**Sources:** [src/config/agent.rs:230-242](), [src/config/agent.rs:255-265]()

## Dynamic Instructions System

### Static vs Dynamic Instructions

Agents support two instruction modes:

| Mode | Determination | When Used |
|------|---------------|-----------|
| **Static** | `dynamic_instructions: false` | Instructions are fixed strings from definition/config |
| **Dynamic** | `dynamic_instructions: true` | Instructions generated at runtime by `_instructions` function |

Dynamic instructions enable agents to adapt behavior based on runtime context (e.g., current date, external API state, variable values).

**Sources:** [src/config/agent.rs:292-294](), [src/config/agent.rs:442-443]()

### Dynamic Instruction Lifecycle

```mermaid
sequenceDiagram
    participant Caller
    participant Agent
    participant InstructionsFn["_instructions function<br/>(external command)"]
    
    Note over Agent: Shared scope (no session)
    Caller->>Agent: update_shared_dynamic_instructions(force)
    
    alt is_dynamic_instructions() == true
        alt force || shared_instructions == None
            Agent->>Agent: run_instructions_fn()
            Agent->>InstructionsFn: Execute with variable envs
            InstructionsFn-->>Agent: Generated instructions
            Agent->>Agent: Set shared_dynamic_instructions
        end
    end
    
    Note over Agent: Session scope
    Caller->>Agent: update_session_dynamic_instructions(value)
    
    alt is_dynamic_instructions() == true
        alt value is None
            Agent->>Agent: run_instructions_fn()
            Agent->>InstructionsFn: Execute with variable envs
            InstructionsFn-->>Agent: Generated instructions
        else value is Some(v)
            Agent->>Agent: Use provided value
        end
        Agent->>Agent: Set session_dynamic_instructions
    end
    
    Note over Agent: Instruction retrieval
    Caller->>Agent: interpolated_instructions()
    Agent->>Agent: Resolve instruction source
    Note over Agent: Priority:<br/>1. session_dynamic_instructions<br/>2. shared_dynamic_instructions<br/>3. config.instructions<br/>4. definition.instructions
    Agent->>Agent: Interpolate variables
    Agent-->>Caller: Final instructions
```

The `run_instructions_fn()` method [src/config/agent.rs:314-324]() executes the `_instructions` function:

```rust
fn run_instructions_fn(&self) -> Result<String> {
    let value = run_llm_function(
        self.name().to_string(),
        vec!["_instructions".into(), "{}".into()],
        self.variable_envs(),
    )?;
    match value {
        Some(v) => Ok(v),
        _ => bail!("No return value from '_instructions' function"),
    }
}
```

The function receives agent variables as environment variables and must write instructions to `$LLM_OUTPUT`.

**Sources:** [src/config/agent.rs:292-324](), [src/config/agent.rs:230-242]()

### Instruction Resolution Priority

The `interpolated_instructions()` method [src/config/agent.rs:230-242]() resolves instructions with this priority order:

1. **Session dynamic instructions**: Generated for current session
2. **Shared dynamic instructions**: Generated once, reused across sessions
3. **Config instructions**: Static override from `config.yaml`
4. **Definition instructions**: Base instructions from `index.yaml`

This priority allows session-specific behavior (priority 1) while supporting shared dynamic instructions (priority 2) and user customization (priority 3).

**Sources:** [src/config/agent.rs:230-242]()

## Function Calling Integration

### Agent Functions vs Global Functions

Agents can expose two types of functions:

```mermaid
graph TB
    subgraph "Agent Functions Directory"
        AgentDir["<agent-name>/"]
        FunctionsJSON["functions.json<br/>FunctionDeclaration[]"]
        BinDir["bin/<br/>Executable scripts"]
        
        AgentDir --> FunctionsJSON
        AgentDir --> BinDir
    end
    
    subgraph "Global Functions"
        GlobalBin["<config-dir>/functions/bin/<br/>Global executables"]
    end
    
    subgraph "Function Declaration"
        FuncDecl["FunctionDeclaration"]
        AgentFlag["agent: bool"]
        
        FuncDecl --> AgentFlag
    end
    
    FunctionsJSON --> FuncDecl
    
    AgentFlag -->|"true"| Routed1["Routed to:<br/><agent-name> <fn-name> <args>"]
    AgentFlag -->|"false"| Routed2["Routed to:<br/><fn-name> <args>"]
    
    Routed1 -.-> BinDir
    Routed2 -.-> GlobalBin
    
    style AgentFlag fill:#f9f9f9
```

The `agent` flag in `FunctionDeclaration` [src/function.rs:98-105]() determines routing:
- `agent: true`: Function name becomes first argument to agent command
- `agent: false`: Function executed directly as global command

**Sources:** [src/function.rs:98-105](), [src/config/agent.rs:217-220]()

### Tool Call Evaluation Flow

When a tool call is evaluated, the system resolves the execution path differently for agent vs non-agent contexts:

```mermaid
graph TD
    ToolCall["ToolCall.eval(config)"]
    
    ToolCall --> CheckAgent{Agent active?}
    
    CheckAgent -->|"Yes"| AgentPath["extract_call_config_from_agent()"]
    CheckAgent -->|"No"| GlobalPath["extract_call_config_from_config()"]
    
    AgentPath --> FindInAgent{Function in<br/>agent.functions()?}
    
    FindInAgent -->|"Yes"| CheckAgentFlag{function.agent<br/>== true?}
    FindInAgent -->|"No"| GlobalPath
    
    CheckAgentFlag -->|"Yes"| AgentRouting["CallConfig:<br/>cmd_name = agent_name<br/>cmd_args = [fn_name]<br/>envs = agent.variable_envs()"]
    CheckAgentFlag -->|"No"| DirectRouting["CallConfig:<br/>cmd_name = fn_name<br/>cmd_args = []<br/>envs = {}"]
    
    GlobalPath --> CheckGlobal{Function in<br/>config.functions?}
    CheckGlobal -->|"Yes"| DirectRouting
    CheckGlobal -->|"No"| Error["bail! 'Unexpected call'"]
    
    AgentRouting --> Execute["run_llm_function(cmd_name,<br/>cmd_args + [json_data], envs)"]
    DirectRouting --> Execute
    
    Execute --> Result["Return Value"]
```

The extraction methods [src/function.rs:205-246]() build a `CallConfig` tuple:

```rust
type CallConfig = (String, String, Vec<String>, HashMap<String, String>);
// (call_name, cmd_name, cmd_args, envs)
```

For agent functions with `agent: true`, the config becomes:
- `call_name`: `"{agent_name}-{function_name}"`
- `cmd_name`: `agent_name`
- `cmd_args`: `[function_name]`
- `envs`: Agent variable environment map

**Sources:** [src/function.rs:173-246](), [src/function.rs:142-143]()

### Tool Execution Path Resolution

The `run_llm_function()` [src/function.rs:248-293]() constructs the execution environment:

1. **PATH construction** [src/function.rs:255-269]():
   - If agent function: prepend `<agent-name>/bin/` to PATH
   - Always prepend `<config-dir>/functions/bin/` to PATH

2. **Environment setup** [src/function.rs:250-273]():
   - Merge provided `envs` (agent variables)
   - Set `LLM_OUTPUT` to temporary file path
   - Set `PATH` with agent/global bin directories

3. **Command execution** [src/function.rs:279-283]():
   - Execute `cmd_name` with `cmd_args` and environment
   - Check exit code

4. **Output retrieval** [src/function.rs:284-292]():
   - Read `$LLM_OUTPUT` temporary file
   - Return contents or `None`

**Sources:** [src/function.rs:248-293]()

## RAG Integration

### Agent Document Configuration

Agents declare documents in `AgentDefinition` [src/config/agent.rs:448-449]():

```yaml
# In index.yaml
documents:
  - "docs/"                    # Relative to agent directory
  - "manual.pdf"               # Relative to agent directory
  - "https://example.com/api"  # Remote URL
```

During initialization, the agent converts relative paths to absolute paths relative to the agent's functions directory [src/config/agent.rs:87-96]():

```rust
for path in &definition.documents {
    if is_url(path) {
        document_paths.push(path.to_string());
    } else {
        let new_path = safe_join_path(&functions_dir, path)
            .ok_or_else(|| anyhow!("Invalid document path: '{path}'"))?;
        document_paths.push(new_path.display().to_string())
    }
}
```

**Sources:** [src/config/agent.rs:77-105](), [src/config/agent.rs:448-449]()

### RAG Lifecycle and Storage

```mermaid
stateDiagram-v2
    [*] --> CheckRagBin: Agent::init()
    
    CheckRagBin --> LoadExisting: rag.bin exists
    CheckRagBin --> CheckDocuments: rag.bin missing
    
    LoadExisting --> AgentReady: Rag::load()
    
    CheckDocuments --> NoRAG: documents empty
    CheckDocuments --> PromptUser: documents defined
    
    PromptUser --> InitRAG: User confirms
    PromptUser --> NoRAG: User declines
    
    InitRAG --> BuildRAG: Rag::init()
    BuildRAG --> AgentReady: Save to rag.bin
    
    NoRAG --> AgentReady: rag = None
    
    AgentReady --> [*]
    
    note right of LoadExisting
        File: <agent-name>/data/rag.bin
    end note
    
    note right of BuildRAG
        Process documents,
        generate embeddings,
        build HNSW + BM25 indices
    end note
```

The RAG initialization [src/config/agent.rs:77-105]() follows this logic:

1. **Check for existing RAG** (line 77): Look for `rag.bin` in agent data directory
2. **Load if present** (line 78): Load pre-built RAG from binary file
3. **Check documents** (line 79): If no RAG but documents defined, prompt to initialize
4. **Initialize RAG** (line 97-99): Call `Rag::init()` with document paths and save to `rag.bin`

The RAG is stored as `Option<Arc<Rag>>` [src/config/agent.rs:28](), allowing multiple references without copying the large index structures.

**Sources:** [src/config/agent.rs:77-105](), [src/config/agent.rs:222-224]()

### Agent RAG Usage Pattern

When an agent has RAG enabled, the Input processing pipeline [Diagram 6 from context] automatically uses it if `use_embeddings` is configured. The agent exposes its RAG through the `rag()` method [src/config/agent.rs:222-224]():

```rust
pub fn rag(&self) -> Option<Arc<Rag>> {
    self.rag.clone()
}
```

The Input system calls `config.rag()` which returns the agent's RAG if an agent is active, enabling automatic context enhancement without explicit agent involvement.

**Sources:** [src/config/agent.rs:222-224]()

## RoleLike Trait Implementation

### Role Conversion and Inheritance

Agents implement the `RoleLike` trait [src/config/agent.rs:327-367](), allowing them to function as roles within the system:

```mermaid
classDiagram
    class RoleLike {
        <<trait>>
        +to_role() Role
        +model() Model
        +temperature() Option~f64~
        +top_p() Option~f64~
        +use_tools() Option~String~
        +set_model(Model)
        +set_temperature(Option~f64~)
        +set_top_p(Option~f64~)
        +set_use_tools(Option~String~)
    }
    
    class Agent {
        -name: String
        -config: AgentConfig
        -definition: AgentDefinition
        -model: Model
        +to_role() Role
        +model() &Model
        +temperature() Option~f64~
    }
    
    class Role {
        -name: String
        -prompt: String
        -model: Model
        +new(name, prompt) Role
        +sync(RoleLike)
    }
    
    RoleLike <|.. Agent: implements
    Agent ..> Role: converts to
```

The `to_role()` method [src/config/agent.rs:328-333]() creates a `Role` from the agent:

```rust
fn to_role(&self) -> Role {
    let prompt = self.interpolated_instructions();
    let mut role = Role::new("", &prompt);
    role.sync(self);
    role
}
```

This conversion allows agents to participate in the message building pipeline that expects `RoleLike` objects.

**Sources:** [src/config/agent.rs:327-367]()

### Parameter Inheritance

Agent parameters follow this inheritance chain:

```
AgentConfig → AgentDefinition → GlobalConfig → Model defaults
```

| Parameter | Resolution Logic |
|-----------|------------------|
| `model` | `agent_config.model_id` → `config.current_model()` |
| `temperature` | `agent_config.temperature` → `config.temperature` → `None` |
| `top_p` | `agent_config.top_p` → `config.top_p` → `None` |
| `use_tools` | `agent_config.use_tools` → `config.use_tools` → `None` |

The model resolution occurs during initialization [src/config/agent.rs:61-75]():

```rust
let model = {
    let config = config.read();
    match agent_config.model_id.as_ref() {
        Some(model_id) => Model::retrieve_model(&config, model_id, ModelType::Chat)?,
        None => {
            if agent_config.temperature.is_none() {
                agent_config.temperature = config.temperature;
            }
            if agent_config.top_p.is_none() {
                agent_config.top_p = config.top_p;
            }
            config.current_model().clone()
        }
    }
};
```

**Sources:** [src/config/agent.rs:61-75](), [src/config/agent.rs:335-366]()

## Agent Discovery and Metadata

### Agent Listing

Agents are discovered via `agents.txt` [src/config/agent.rs:521-538]():

```
# <config-dir>/functions/agents.txt
researcher    # Discoverable agents
writer
# disabled   # Commented out agents are ignored
```

The `list_agents()` function parses this file, filtering empty lines and comments.

### Agent Export and Introspection

The `export()` method [src/config/agent.rs:183-208]() serializes the complete agent state as YAML:

```rust
pub fn export(&self) -> Result<String> {
    let mut value = json!({});
    value["name"] = json!(self.name());
    let variables = self.variables();
    if !variables.is_empty() {
        value["variables"] = serde_json::to_value(variables)?;
    }
    value["config"] = json!(self.config);
    let mut definition = self.definition.clone();
    definition.instructions = self.interpolated_instructions();
    value["definition"] = json!(definition);
    value["functions_dir"] = Config::agent_functions_dir(&self.name)
        .display().to_string().into();
    value["data_dir"] = Config::agent_data_dir(&self.name)
        .display().to_string().into();
    value["config_file"] = Config::agent_config_file(&self.name)
        .display().to_string().into();
    let data = serde_yaml::to_string(&value)?;
    Ok(data)
}
```

This export includes:
- Agent name and current variables
- Full configuration (including defaults)
- Definition with interpolated instructions
- File system paths for debugging

The `banner()` method [src/config/agent.rs:210-212]() generates a formatted display showing agent metadata and conversation starters [src/config/agent.rs:461-488]().

**Sources:** [src/config/agent.rs:183-212](), [src/config/agent.rs:461-488](), [src/config/agent.rs:521-538]()

---

# Page: Agent Architecture and Configuration

# Agent Architecture and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.agent.example.yaml](config.agent.example.yaml)
- [src/config/agent.rs](src/config/agent.rs)
- [src/function.rs](src/function.rs)

</details>



This document explains the agent system architecture in AIChat, which provides the CLI equivalent of OpenAI's GPTs. Agents combine three core components—**Instructions**, **Tools** (function calling), and **RAG** (document retrieval)—to create specialized AI assistants. The page covers agent composition, the distinction between `AgentConfig` and `AgentDefinition`, the initialization flow, and the variable system that enables agent customization.

For dynamic instruction generation via the `_instructions` function, see [Dynamic Instructions System](#8.3). For tool execution details, see [Function Calling and Tool Execution](#8.4). For RAG implementation, see [RAG System](#9).

## Agent Composition Model

Agents in AIChat are structured as a three-component system:

```mermaid
graph TB
    subgraph "Agent Components [src/config/agent.rs:18-30]"
        Agent["Agent struct"]
        
        Instructions["Instructions<br/>definition.instructions<br/>+ interpolated variables"]
        Tools["Tools (Functions)<br/>functions: Functions<br/>function declarations"]
        RAG["RAG (Documents)<br/>rag: Option&lt;Arc&lt;Rag&gt;&gt;<br/>document retrieval"]
        
        Agent --> Instructions
        Agent --> Tools
        Agent --> RAG
    end
    
    subgraph "Supporting Infrastructure"
        Config["config: AgentConfig<br/>Runtime settings"]
        Definition["definition: AgentDefinition<br/>Static metadata"]
        Variables["Variables<br/>shared + session scopes"]
        Model["model: Model<br/>LLM selection"]
        
        Agent --> Config
        Agent --> Definition
        Agent --> Variables
        Agent --> Model
    end
    
    Instructions -.uses.-> Variables
    Tools -.execute with.-> Variables
    RAG -.enhances.-> Instructions
    
    style Instructions fill:#ffe6e6
    style Tools fill:#e6f3ff
    style RAG fill:#fff3e6
```

**Sources:** [src/config/agent.rs:18-30]()

The `Agent` struct [src/config/agent.rs:18-30]() composes:

1. **Instructions**: Text prompts that define the agent's behavior, loaded from `definition.instructions` [src/config/agent.rs:441]() and interpolated with variables via `interpolated_instructions()` [src/config/agent.rs:230-242]()

2. **Tools (Functions)**: Executable functions declared in `functions.json`, loaded via `Functions::init()` [src/function.rs:64-79]() and stored in `Agent.functions` [src/config/agent.rs:27]()

3. **RAG (Documents)**: Optional document retrieval system initialized from paths in `definition.documents` [src/config/agent.rs:449]() and stored in `Agent.rag` [src/config/agent.rs:28]()

This three-part composition enables agents to have specialized knowledge (RAG), take actions (Tools), and maintain consistent behavior (Instructions).

## AgentConfig vs AgentDefinition

The agent system separates **static metadata** (what the agent is) from **runtime configuration** (how the agent runs):

```mermaid
graph TB
    subgraph "File System [&lt;config-dir&gt;/agents/&lt;name&gt;/]"
        IndexFile["index.yaml"]
        ConfigFile["config.yaml"]
        FunctionsFile["functions.json"]
        BinDir["bin/"]
        DataDir["data/"]
    end
    
    subgraph "AgentDefinition [src/config/agent.rs:433-450]"
        DefName["name: String"]
        DefDesc["description: String"]
        DefVersion["version: String"]
        DefInstr["instructions: String"]
        DefDynamic["dynamic_instructions: bool"]
        DefVarSchema["variables: Vec&lt;AgentVariable&gt;"]
        DefStarters["conversation_starters: Vec&lt;String&gt;"]
        DefDocs["documents: Vec&lt;String&gt;"]
    end
    
    subgraph "AgentConfig [src/config/agent.rs:369-385]"
        CfgModel["model_id: Option&lt;String&gt;"]
        CfgTemp["temperature: Option&lt;f64&gt;"]
        CfgTopP["top_p: Option&lt;f64&gt;"]
        CfgTools["use_tools: Option&lt;String&gt;"]
        CfgPrelude["agent_prelude: Option&lt;String&gt;"]
        CfgInstr["instructions: Option&lt;String&gt;"]
        CfgVarVals["variables: AgentVariables"]
    end
    
    subgraph "Agent Runtime [src/config/agent.rs:18-30]"
        AgentStruct["Agent struct"]
        Field_Def["definition: AgentDefinition"]
        Field_Cfg["config: AgentConfig"]
        Field_Funcs["functions: Functions"]
        Field_Rag["rag: Option&lt;Arc&lt;Rag&gt;&gt;"]
        Field_Model["model: Model"]
    end
    
    IndexFile -.loads to.-> DefName
    IndexFile -.loads to.-> DefInstr
    IndexFile -.loads to.-> DefVarSchema
    IndexFile -.loads to.-> DefDocs
    
    ConfigFile -.loads to.-> CfgModel
    ConfigFile -.loads to.-> CfgTemp
    ConfigFile -.loads to.-> CfgVarVals
    
    DefName --> Field_Def
    DefInstr --> Field_Def
    DefVarSchema --> Field_Def
    
    CfgModel --> Field_Cfg
    CfgTemp --> Field_Cfg
    CfgVarVals --> Field_Cfg
    
    Field_Def --> AgentStruct
    Field_Cfg --> AgentStruct
    FunctionsFile -.loads to.-> Field_Funcs
    DefDocs -.initializes.-> Field_Rag
    
    style DefName fill:#ffe6e6
    style DefInstr fill:#ffe6e6
    style DefVarSchema fill:#ffe6e6
    style CfgModel fill:#e6f3ff
    style CfgTemp fill:#e6f3ff
    style CfgVarVals fill:#e6f3ff
```

**Sources:** [src/config/agent.rs:18-30](), [src/config/agent.rs:369-385](), [src/config/agent.rs:433-450]()

### AgentDefinition (Static Metadata)

The `AgentDefinition` struct [src/config/agent.rs:433-450]() defines the agent's identity and behavior template:

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Agent identifier used in directory structure |
| `description` | `String` | Human-readable description for documentation |
| `version` | `String` | Version string for tracking changes |
| `instructions` | `String` | Instruction template with `{{variable}}` placeholders |
| `dynamic_instructions` | `bool` | Whether agent uses `_instructions` function |
| `variables` | `Vec<AgentVariable>` | Variable schema: name, description, default |
| `conversation_starters` | `Vec<String>` | Suggested conversation prompts |
| `documents` | `Vec<String>` | Document paths for RAG initialization |

Loaded from `index.yaml` via `AgentDefinition::load()` [src/config/agent.rs:453-459](), this defines **what** the agent is.

### AgentConfig (Runtime Settings)

The `AgentConfig` struct [src/config/agent.rs:369-385]() contains runtime parameters:

| Field | Type | Purpose |
|-------|------|---------|
| `model_id` | `Option<String>` | Override model selection |
| `temperature` | `Option<f64>` | Sampling temperature (0-1) |
| `top_p` | `Option<f64>` | Nucleus sampling parameter |
| `use_tools` | `Option<String>` | Additional tool specifications |
| `agent_prelude` | `Option<String>` | Session to activate on agent start |
| `instructions` | `Option<String>` | Runtime instruction override |
| `variables` | `AgentVariables` | Default variable values (not schema) |

Loaded from `config.yaml` via `AgentConfig::load()` [src/config/agent.rs:396-402]() or created as default via `AgentConfig::new()` [src/config/agent.rs:388-394](), this defines **how** the agent runs.

**Key Distinction**: `variables` in `AgentDefinition` defines the schema (which variables exist, their descriptions, defaults), while `variables` in `AgentConfig` provides runtime default values.

**Sources:** [src/config/agent.rs:369-385](), [src/config/agent.rs:388-402](), [src/config/agent.rs:433-450](), [src/config/agent.rs:453-459]()

## Agent Initialization Flow

The `Agent::init()` method [src/config/agent.rs:33-119]() orchestrates a multi-stage initialization process:

```mermaid
sequenceDiagram
    participant Caller as "Agent::init()"
    participant FS as "File System"
    participant Def as "AgentDefinition"
    participant Cfg as "AgentConfig"
    participant Funcs as "Functions"
    participant Env as "Environment"
    participant RagSys as "Rag System"
    
    Caller->>FS: "Check definition_file_path.exists()<br/>[line 40]"
    alt index.yaml not found
        FS-->>Caller: "bail!(Unknown agent)"
    end
    
    Caller->>Def: "AgentDefinition::load(index.yaml)<br/>[line 51]"
    Def-->>Caller: "definition"
    
    Caller->>FS: "Check config_path.exists()<br/>[line 46]"
    alt config.yaml exists
        Caller->>Cfg: "AgentConfig::load(config_path)<br/>[line 47]"
    else no config.yaml
        Caller->>Cfg: "AgentConfig::new(&config.read())<br/>[line 49]"
    end
    Cfg-->>Caller: "agent_config"
    
    Caller->>Funcs: "Functions::init(functions.json)<br/>[lines 52-56]"
    Funcs-->>Caller: "functions"
    
    Caller->>Def: "replace_tools_placeholder(&functions)<br/>[line 57]"
    Note over Def: "Replace {{__tools__}} in<br/>instructions with function list"
    
    Caller->>Env: "agent_config.load_envs(name)<br/>[line 59]"
    Note over Env: "Override with env vars:<br/>{AGENT}_MODEL<br/>{AGENT}_TEMPERATURE<br/>{AGENT}_VARIABLES"
    
    Caller->>Caller: "Model selection [lines 61-75]"
    alt model_id specified in config
        Note over Caller: "Model::retrieve_model(model_id)"
    else no model_id
        Note over Caller: "Use config.current_model()<br/>+ inherit temp/top_p if not set"
    end
    
    Caller->>FS: "Check rag_path.exists() [line 77]"
    alt RAG file exists
        Caller->>RagSys: "Rag::load(rag_path)<br/>[line 78]"
        RagSys-->>Caller: "Some(Arc::new(rag))"
    else documents defined && !info_flag
        alt User confirms RAG init
            Caller->>RagSys: "Rag::init(documents, abort_signal)<br/>[line 98]"
            RagSys-->>Caller: "Some(Arc::new(rag))"
        else User declines
            Caller->>Caller: "rag = None"
        end
    else no RAG needed
        Caller->>Caller: "rag = None"
    end
    
    Caller->>Caller: "Construct Agent struct [lines 107-118]"
    Note over Caller: "With empty shared_variables,<br/>None session_variables,<br/>None dynamic instructions"
```

**Sources:** [src/config/agent.rs:33-119]()

### Initialization Stages

1. **Definition Loading** [lines 38-42]: Load `index.yaml` from `Config::agent_functions_dir(name).join("index.yaml")`. Bail if not found.

2. **Configuration Loading** [lines 46-50]: Load `config.yaml` if exists, otherwise create default from `GlobalConfig` via `AgentConfig::new(&config.read())`

3. **Function Loading** [lines 52-56]: Load `functions.json` if exists, otherwise use `Functions::default()`

4. **Tools Placeholder Replacement** [line 57]: Replace `{{__tools__}}` in instructions with enumerated function list via `replace_tools_placeholder()` [src/config/agent.rs:490-508]()

5. **Environment Variable Override** [line 59]: Apply environment-specific settings via `load_envs()` [src/config/agent.rs:404-430]()

6. **Model Selection** [lines 61-75]: Choose between agent-specific model (if `model_id` set) or global model (inheriting temperature/top_p if not overridden)

7. **RAG Initialization** [lines 77-105]: 
   - If RAG file exists at `Config::agent_rag_file(name, "rag")`, load it
   - Else if `definition.documents` not empty and not in info mode, prompt user for RAG initialization
   - Resolve document paths (URL or relative to functions_dir) and call `Rag::init()`

8. **Agent Construction** [lines 107-118]: Create `Agent` struct with:
   - Empty `shared_variables` [line 111]
   - `None` for `session_variables` [line 112]
   - `None` for dynamic instructions [lines 113-114]
   - Loaded functions, RAG, and model

**Sources:** [src/config/agent.rs:33-119](), [src/config/agent.rs:388-394](), [src/config/agent.rs:396-402](), [src/config/agent.rs:404-430](), [src/config/agent.rs:490-508]()

### Environment Variable Overrides

The `load_envs()` method [src/config/agent.rs:404-430]() applies environment-specific overrides using the pattern `{AGENT_NAME}_{SETTING}`:

| Environment Variable | Target Field | Type |
|---------------------|--------------|------|
| `{AGENT}_MODEL` | `model_id` | String |
| `{AGENT}_TEMPERATURE` | `temperature` | f64 |
| `{AGENT}_TOP_P` | `top_p` | f64 |
| `{AGENT}_USE_TOOLS` | `use_tools` | String |
| `{AGENT}_AGENT_PRELUDE` | `agent_prelude` | String |
| `{AGENT}_INSTRUCTIONS` | `instructions` | String |
| `{AGENT}_VARIABLES` | `variables` | JSON string |

The agent name is normalized to uppercase with underscores via `normalize_env_name(&format!("{name}_{field}"))` [line 405].

**Sources:** [src/config/agent.rs:404-430]()

## Variable System

The agent variable system enables parameterization and reuse. Variables are defined in the schema (`AgentDefinition.variables`), provided default values in configuration (`AgentConfig.variables`), and resolved at runtime through a precedence hierarchy.

### Variable Storage and Scoping

```mermaid
graph TB
    subgraph "Variable Storage [src/config/agent.rs:23-24]"
        SharedVars["shared_variables: AgentVariables<br/>Used outside sessions"]
        SessionVars["session_variables: Option&lt;AgentVariables&gt;<br/>Used in session context"]
    end
    
    subgraph "Variable Sources"
        DefSchema["definition.variables: Vec&lt;AgentVariable&gt;<br/>Schema + defaults [line 445]"]
        CfgDefaults["config.variables: AgentVariables<br/>Config-level defaults [line 384]"]
    end
    
    subgraph "Variable Access [lines 248-253]"
        VarMethod["variables() method"]
        
        Check{{"session_variables<br/>is Some?"}}
        RetSession["Return &session_variables"]
        RetShared["Return &shared_variables"]
        
        VarMethod --> Check
        Check -->|"Yes"| RetSession
        Check -->|"No"| RetShared
    end
    
    DefSchema -.defines schema for.-> SharedVars
    DefSchema -.defines schema for.-> SessionVars
    CfgDefaults -.provides defaults for.-> SharedVars
    
    SessionVars -.set via.-> SetSession["set_session_variables()<br/>[lines 279-281]"]
    SharedVars -.set via.-> SetShared["set_shared_variables()<br/>[lines 275-277]"]
    
    SessionVars -.cleared via.-> ExitSession["exit_session()<br/>[lines 287-290]"]
```

**Sources:** [src/config/agent.rs:23-24](), [src/config/agent.rs:248-253](), [src/config/agent.rs:275-281](), [src/config/agent.rs:287-290](), [src/config/agent.rs:445](), [src/config/agent.rs:384]()

The `Agent` struct maintains two variable storage contexts:
- **shared_variables** [line 23]: Used for non-session agent invocations
- **session_variables** [line 24]: `Option<AgentVariables>` used within session context

The `variables()` method [lines 248-253] returns session variables if present, otherwise shared variables.

### Variable Precedence Hierarchy

```mermaid
graph TB
    subgraph "Variable Resolution Flow"
        Request["Variable Request<br/>{{variable_name}}"]
        
        Check1{{"session_variables<br/>exists?"}}
        Check2{{"found in<br/>shared_variables?"}}
        Check3{{"found in<br/>config.variables?"}}
        Check4{{"found in<br/>definition.variables<br/>with default?"}}
        
        SessionVal["Use session_variables[key]"]
        SharedVal["Use shared_variables[key]"]
        ConfigVal["Use config.variables[key]"]
        DefaultVal["Use definition.variables[].default"]
        Prompt["Interactive prompt<br/>or error"]
        
        Request --> Check1
        Check1 -->|"Yes"| SessionVal
        Check1 -->|"No"| Check2
        Check2 -->|"Yes"| SharedVal
        Check2 -->|"No"| Check3
        Check3 -->|"Yes"| ConfigVal
        Check3 -->|"No"| Check4
        Check4 -->|"Yes"| DefaultVal
        Check4 -->|"No"| Prompt
    end
    
    subgraph "Precedence Levels [src/config/agent.rs]"
        Level1["1. Session Variables<br/>lines 279-281<br/>Highest Priority"]
        Level2["2. Shared Variables<br/>lines 275-277"]
        Level3["3. Config Variables<br/>lines 267-269"]
        Level4["4. Definition Defaults<br/>lines 139-142"]
        Level5["5. User Prompt/Error<br/>lines 146-167<br/>Lowest Priority"]
    end
    
    SessionVal -.corresponds to.-> Level1
    SharedVal -.corresponds to.-> Level2
    ConfigVal -.corresponds to.-> Level3
    DefaultVal -.corresponds to.-> Level4
    Prompt -.corresponds to.-> Level5
```

**Sources:** [src/config/agent.rs:248-253](), [src/config/agent.rs:267-277](), [src/config/agent.rs:121-181]()

The `variables()` method [src/config/agent.rs:248-253]() implements this hierarchy by returning `session_variables` if set, otherwise `shared_variables`. Variable initialization [src/config/agent.rs:121-181]() resolves the full precedence chain.


### Variable Initialization and Validation

The `init_agent_variables()` function [src/config/agent.rs:121-181]() validates and initializes variables according to the precedence hierarchy:

```mermaid
graph TB
    subgraph "Resolution Flow [src/config/agent.rs:121-181]"
        Start["For each AgentVariable in schema"]
        
        Check1{{"Variable in<br/>input map?"}}
        Check2{{"Has default<br/>in schema?"}}
        Check3{{"TTY mode?"}}
        
        Use1["Use input value<br/>[lines 134-137]"]
        Use2["Use schema default<br/>[lines 139-142]"]
        Prompt["Interactive prompt<br/>[lines 151-163]"]
        Skip["Add to unset_variables<br/>[line 165]"]
        
        Done{{"All variables<br/>processed?"}}
        ValidateUnset{{"unset_variables<br/>empty?"}}
        
        Success["Return Ok(AgentVariables)"]
        Error["Return Err listing<br/>required variables<br/>[lines 171-178]"]
        
        Start --> Check1
        Check1 -->|"Yes"| Use1
        Check1 -->|"No"| Check2
        Check2 -->|"Yes"| Use2
        Check2 -->|"No"| Check3
        Check3 -->|"Yes"| Prompt
        Check3 -->|"No"| Skip
        
        Use1 --> Done
        Use2 --> Done
        Prompt --> Done
        Skip --> Done
        
        Done -->|"No"| Start
        Done -->|"Yes"| ValidateUnset
        
        ValidateUnset -->|"Yes"| Success
        ValidateUnset -->|"No"| Error
    end
```

**Sources:** [src/config/agent.rs:121-181]()

The function attempts resolution in order:
1. **Input variables** [lines 134-137]: Values explicitly provided by caller
2. **Schema defaults** [lines 139-142]: `default` field in `AgentVariable`
3. **Interactive prompt** [lines 146-167]: User input in TTY mode with validation
4. **Error** [lines 171-178]: List all unset required variables

If any required variable (no default, not provided) cannot be satisfied in non-interactive mode, initialization fails with a detailed error.

### Variable Interpolation in Instructions

The `interpolated_instructions()` method [src/config/agent.rs:230-242]() builds the final instruction text by selecting a base template and performing variable substitution:

```mermaid
graph TB
    subgraph "Instruction Source Selection [src/config/agent.rs:231-236]"
        SelectBase["Select base instructions"]
        
        CheckSession{{"session_dynamic_instructions<br/>is Some?"}}
        CheckShared{{"shared_dynamic_instructions<br/>is Some?"}}
        CheckConfig{{"config.instructions<br/>is Some?"}}
        UseDef["Use definition.instructions"]
        
        SelectBase --> CheckSession
        CheckSession -->|"Yes"| UseSession["Use session_dynamic_instructions"]
        CheckSession -->|"No"| CheckShared
        CheckShared -->|"Yes"| UseShared["Use shared_dynamic_instructions"]
        CheckShared -->|"No"| CheckConfig
        CheckConfig -->|"Yes"| UseConfig["Use config.instructions"]
        CheckConfig -->|"No"| UseDef
    end
    
    subgraph "Variable Substitution [lines 237-240]"
        Base["Base instruction string"]
        
        AgentVars["Replace {{key}} with value<br/>for each in variables()<br/>[lines 237-239]"]
        
        GlobalVars["interpolate_variables(&mut output)<br/>Process {{ENV:...}}, {{SESSION:...}}<br/>[line 240]"]
        
        Final["Return interpolated string"]
        
        Base --> AgentVars
        AgentVars --> GlobalVars
        GlobalVars --> Final
    end
    
    UseSession --> Base
    UseShared --> Base
    UseConfig --> Base
    UseDef --> Base
```

**Sources:** [src/config/agent.rs:230-242]()

Interpolation occurs in two phases:
1. **Agent Variable Substitution** [lines 237-239]: Replace `{{variable_name}}` with values from `variables()` map
2. **Global Variable Interpolation** [line 240]: Process `{{ENV:VAR}}` and `{{SESSION:key}}` patterns via `interpolate_variables()`

This two-phase approach ensures agent variables shadow global variables with the same name.

### Variable Export to Function Execution

When agent functions execute, variables are exported as environment variables for tool access:

```mermaid
graph LR
    subgraph "Variable Export Pipeline"
        Agent["Agent.variables()"]
        
        Transform["variable_envs()<br/>[src/config/agent.rs:255-265]"]
        
        EnvMap["HashMap&lt;String, String&gt;<br/>Pattern: LLM_AGENT_VAR_{KEY}"]
        
        ToolCall["ToolCall.eval(config)<br/>[src/function.rs:173-203]"]
        
        Extract["extract_call_config_from_agent()<br/>[src/function.rs:205-229]"]
        
        RunFunc["run_llm_function(cmd, args, envs)<br/>[src/function.rs:248-293]"]
        
        Agent --> Transform
        Transform --> EnvMap
        EnvMap --> ToolCall
        ToolCall --> Extract
        Extract --> RunFunc
    end
    
    subgraph "Example"
        Var1["api_key: 'sk-abc123'"]
        Var2["region: 'us-west'"]
        
        Env1["LLM_AGENT_VAR_API_KEY=sk-abc123"]
        Env2["LLM_AGENT_VAR_REGION=us-west"]
        
        Var1 -.becomes.-> Env1
        Var2 -.becomes.-> Env2
    end
```

**Sources:** [src/config/agent.rs:255-265](), [src/function.rs:173-203](), [src/function.rs:205-229](), [src/function.rs:248-293]()

The `variable_envs()` method [src/config/agent.rs:255-265]() converts `AgentVariables` to environment variables:
- Pattern: `LLM_AGENT_VAR_{KEY}` where `KEY` is normalized via `normalize_env_name()`
- Example: `api_key` → `LLM_AGENT_VAR_API_KEY`

When `ToolCall.eval()` [src/function.rs:173-203]() executes agent functions, it calls `extract_call_config_from_agent()` [src/function.rs:205-229]() which retrieves `agent.variable_envs()` and passes them to `run_llm_function()` [src/function.rs:248-293](), making variables accessible in the tool execution environment.

## RoleLike Trait Implementation

The `Agent` struct implements the `RoleLike` trait [src/config/agent.rs:327-367](), allowing it to participate in the configuration hierarchy described in [State Management and Context Switching](#3.2). This enables agents to override model parameters at the agent level:

| RoleLike Method | Agent Implementation |
|----------------|---------------------|
| `model()` | Returns `&self.model` [lines 335-337] |
| `temperature()` | Returns `self.config.temperature` [lines 339-341] |
| `top_p()` | Returns `self.config.top_p` [lines 343-345] |
| `use_tools()` | Returns `self.config.use_tools` [lines 347-349] |
| `set_model()` | Updates both `config.model_id` and `model` [lines 351-354] |

The `to_role()` method [lines 328-333] converts the agent to a `Role` with interpolated instructions, enabling agents to be used anywhere roles are expected.

**Sources:** [src/config/agent.rs:327-367]()

## Agent Export and Introspection

The `export()` method [src/config/agent.rs:183-208]() serializes the complete agent state to YAML:

```yaml
name: example-agent
variables:
  api_key: "secret"
  environment: "production"
config:
  model: openai:gpt-4o
  temperature: 0.7
definition:
  name: example-agent
  instructions: "You are a helpful assistant with {{environment}} access"
functions_dir: "/path/to/agents/example-agent"
data_dir: "/path/to/agents/example-agent/data"
config_file: "/path/to/agents/example-agent/config.yaml"
```

This export includes the interpolated instructions [line 192], making it useful for debugging variable resolution.

**Sources:** [src/config/agent.rs:183-208]()

---

# Page: Agent Variable System

# Agent Variable System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.agent.example.yaml](config.agent.example.yaml)
- [src/config/agent.rs](src/config/agent.rs)
- [src/function.rs](src/function.rs)

</details>



The Agent Variable System provides a runtime parameterization mechanism for AI agents, enabling dynamic customization of agent behavior through key-value pairs. Variables support scoping (shared vs. session), interpolation into instructions, and export as environment variables for tool execution. For information about agent architecture overall, see [Agent Architecture and Configuration](#8.1). For details on how variables interact with dynamic instructions, see [Dynamic Instructions System](#8.3).

## Variable Scoping Model

The system implements a two-tier scoping hierarchy: **shared variables** and **session variables**. Shared variables persist across the agent's lifetime and apply to all interactions, while session variables are ephemeral and specific to a single REPL session.

```mermaid
graph TB
    subgraph AgentStruct["Agent Struct"]
        SharedVars["shared_variables<br/>AgentVariables<br/>(IndexMap&lt;String, String&gt;)"]
        SessionVars["session_variables<br/>Option&lt;AgentVariables&gt;"]
    end
    
    subgraph AccessLogic["Variable Access (variables method)"]
        Check{"session_variables<br/>is Some?"}
        ReturnSession["Return<br/>session_variables"]
        ReturnShared["Return<br/>shared_variables"]
    end
    
    subgraph SessionLifecycle["Session Lifecycle"]
        Enter["Session Start<br/>set_session_variables"]
        Exit["Session End<br/>exit_session"]
        Clear["Set session_variables<br/>to None"]
    end
    
    AgentStruct --> AccessLogic
    Check -->|Yes| ReturnSession
    Check -->|No| ReturnShared
    
    SessionVars -.-> Check
    SharedVars -.-> Check
    
    Enter --> SessionVars
    Exit --> Clear
    Clear --> SessionVars
    
    style SharedVars fill:#f9f9f9
    style SessionVars fill:#f9f9f9
    style Check fill:#e0e0e0
```

**Variable Precedence Rule**: The `variables()` method implements a simple precedence: if session variables exist, they are returned; otherwise, shared variables are returned. This creates an override mechanism where session-specific values mask shared defaults.

**Sources**: [src/config/agent.rs:18-30](), [src/config/agent.rs:248-253](), [src/config/agent.rs:275-281](), [src/config/agent.rs:287-290]()

## Variable Definition Schema

Variables are defined through the `AgentVariable` struct, which specifies metadata and optional default values. These definitions are stored in the agent's `index.yaml` file.

| Field | Type | Purpose |
|-------|------|---------|
| `name` | `String` | Variable identifier used in interpolation patterns |
| `description` | `String` | Human-readable explanation for interactive prompting |
| `default` | `Option<String>` | Optional default value if not provided elsewhere |
| `value` | `String` | Runtime value (not serialized to disk) |

**Example from index.yaml**:
```yaml
variables:
  - name: api_key
    description: API key for external service
    default: null
  - name: temperature
    description: Model temperature
    default: "0.7"
```

**Sources**: [src/config/agent.rs:511-519](), [src/config/agent.rs:445]()

## Variable Initialization Flow

Variable initialization follows a multi-source precedence chain, combining config file defaults, environment overrides, and interactive prompting.

```mermaid
graph TB
    subgraph InputSources["Input Sources (Precedence Order)"]
        EnvVars["Environment Variables<br/>{AGENT_NAME}_VARIABLES"]
        ConfigFile["config.yaml<br/>AgentConfig.variables"]
        Definitions["index.yaml<br/>AgentDefinition.variables"]
    end
    
    subgraph InitFunction["init_agent_variables Method"]
        Start["Input: agent_variables,<br/>variables, no_interaction"]
        Loop["Iterate agent_variables"]
        
        CheckExist{"Variable exists<br/>in variables?"}
        UseExisting["Use existing value"]
        
        CheckDefault{"Has default<br/>value?"}
        UseDefault["Use default value"]
        
        CheckInteractive{"no_interaction<br/>is false?"}
        Prompt["Interactive prompt<br/>with validator"]
        Skip["Skip (unset)"]
        
        Validate["Check required<br/>variables"]
        Return["Return AgentVariables"]
    end
    
    subgraph AgentInit["Agent::init Flow"]
        LoadConfig["Load AgentConfig<br/>from config.yaml"]
        LoadDef["Load AgentDefinition<br/>from index.yaml"]
        LoadEnvs["AgentConfig.load_envs"]
        CallInit["Call init_agent_variables"]
        SetShared["Set shared_variables"]
    end
    
    EnvVars --> LoadEnvs
    ConfigFile --> LoadConfig
    Definitions --> LoadDef
    
    LoadConfig --> LoadEnvs
    LoadEnvs --> CallInit
    LoadDef --> CallInit
    
    CallInit --> Start
    Start --> Loop
    Loop --> CheckExist
    
    CheckExist -->|Yes| UseExisting
    CheckExist -->|No| CheckDefault
    CheckDefault -->|Yes| UseDefault
    CheckDefault -->|No| CheckInteractive
    CheckInteractive -->|Yes| Prompt
    CheckInteractive -->|No| Skip
    
    UseExisting --> Loop
    UseDefault --> Loop
    Prompt --> Loop
    Skip --> Loop
    
    Loop --> Validate
    Validate --> Return
    Return --> SetShared
    
    style EnvVars fill:#f9f9f9
    style Prompt fill:#ffe6e6
```

**Initialization Precedence**:
1. **Highest**: Values passed to `init_agent_variables` (from CLI or prior state)
2. **Medium**: Environment variable `{AGENT_NAME}_VARIABLES` (JSON format)
3. **Lowest**: Default values in `AgentVariable` definitions

**Interactive Prompting**: If a variable has no value and no default, the system prompts the user (when `no_interaction` is false and stdout is a terminal). The prompt uses `inquire::Text` with validation requiring non-empty input.

**Sources**: [src/config/agent.rs:121-181](), [src/config/agent.rs:33-119](), [src/config/agent.rs:404-430]()

## Variable Interpolation in Instructions

Variables are interpolated into agent instructions using a double-brace syntax: `{{variable_name}}`. The interpolation occurs in the `interpolated_instructions` method, which produces the final instruction string sent to the LLM.

```mermaid
graph LR
    subgraph InstructionSources["Instruction Source Priority"]
        SessionDynamic["session_dynamic_instructions"]
        SharedDynamic["shared_dynamic_instructions"]
        ConfigInstr["config.instructions"]
        DefInstr["definition.instructions"]
    end
    
    subgraph InterpolationProcess["interpolated_instructions Method"]
        Select["Select source<br/>(first non-None)"]
        ReplaceVars["Replace {{key}}<br/>with variable values"]
        InterpolateVars["interpolate_variables<br/>(env var expansion)"]
        Output["Final instruction string"]
    end
    
    SessionDynamic --> Select
    SharedDynamic --> Select
    ConfigInstr --> Select
    DefInstr --> Select
    
    Select --> ReplaceVars
    ReplaceVars --> InterpolateVars
    InterpolateVars --> Output
    
    Variables["variables() method<br/>(session or shared)"]
    Variables -.->|"Iterate (k, v)"| ReplaceVars
    
    style Select fill:#e0e0e0
    style ReplaceVars fill:#f0f0f0
```

**Example**:
```yaml
# index.yaml
instructions: |
  You are a customer support agent for {{company_name}}.
  Use API key: {{api_key}} for authentication.

variables:
  - name: company_name
    description: Company name
  - name: api_key
    description: API key
```

**Interpolation Implementation**: The method iterates over all variables from `variables()` and performs string replacement: `output.replace(&format!("{{{{{k}}}}}"), v)`. After variable substitution, the utility function `interpolate_variables` handles additional environment variable expansion.

**Sources**: [src/config/agent.rs:230-242](), [src/config/agent.rs:236-239]()

## Environment Variable Export for Tool Execution

When agents execute tools (functions), variables are exported as environment variables with the prefix `LLM_AGENT_VAR_`, enabling tool scripts to access agent context.

```mermaid
graph TB
    subgraph VariableExport["variable_envs Method"]
        GetVars["Get variables()<br/>(session or shared)"]
        Transform["Transform to HashMap"]
        Normalize["Normalize key:<br/>LLM_AGENT_VAR_{NORMALIZED}"]
        EnvMap["HashMap&lt;String, String&gt;"]
    end
    
    subgraph ToolExecution["Tool Call Execution Path"]
        ToolCall["ToolCall.eval"]
        ExtractConfig["extract_call_config_from_agent"]
        GetEnvs["agent.variable_envs()"]
        RunFunction["run_llm_function<br/>(cmd_name, args, envs)"]
        SetEnv["Set environment variables<br/>for subprocess"]
        Execute["Execute tool command"]
    end
    
    GetVars --> Transform
    Transform --> Normalize
    Normalize --> EnvMap
    
    ToolCall --> ExtractConfig
    ExtractConfig --> GetEnvs
    GetEnvs --> EnvMap
    EnvMap --> RunFunction
    RunFunction --> SetEnv
    SetEnv --> Execute
    
    style GetEnvs fill:#f0f0f0
    style SetEnv fill:#e6ffe6
```

**Normalization**: Variable names are normalized using `normalize_env_name`, which converts keys to uppercase and replaces non-alphanumeric characters with underscores.

**Example**:
```yaml
variables:
  - name: api-key
    description: API key
  - name: user.name
    description: Username
```

Exported as:
- `LLM_AGENT_VAR_API_KEY=<value>`
- `LLM_AGENT_VAR_USER_NAME=<value>`

**Tool Access**: Tool scripts can read these environment variables directly:
```bash
#!/bin/bash
# Example tool script
API_KEY="${LLM_AGENT_VAR_API_KEY}"
curl -H "Authorization: Bearer $API_KEY" https://api.example.com
```

**Sources**: [src/config/agent.rs:255-265](), [src/function.rs:205-228](), [src/function.rs:248-293]()

## Configuration Reference

### Agent Config File (config.yaml)

Variables can be configured in the agent-specific `config.yaml` file located at `<aichat-config-dir>/agents/<agent-name>/config.yaml`.

```yaml
variables:
  api_key: "sk-1234567890"
  temperature: "0.7"
  max_retries: "3"
```

**Sources**: [config.agent.example.yaml:10-11](), [src/config/agent.rs:383-384]()

### Environment Variable Override

The entire variable map can be overridden via environment variable using JSON format:

```bash
export {AGENT_NAME}_VARIABLES='{"api_key":"sk-abcdef","temperature":"0.9"}'
```

The `load_envs` method parses this JSON and assigns it to `AgentConfig.variables`.

**Sources**: [src/config/agent.rs:425-429]()

## Complete Variable Resolution Flow

This diagram maps the complete flow from variable definition to runtime usage, showing all code entities involved.

```mermaid
graph TB
    subgraph DefinitionFiles["Definition Files"]
        IndexYAML["index.yaml<br/>AgentDefinition.variables:<br/>Vec&lt;AgentVariable&gt;"]
        ConfigYAML["config.yaml<br/>AgentConfig.variables:<br/>AgentVariables"]
    end
    
    subgraph AgentInitialization["Agent::init"]
        LoadDef["AgentDefinition::load"]
        LoadConfig["AgentConfig::load"]
        LoadEnvs["AgentConfig.load_envs"]
        InitVars["Agent::init_agent_variables"]
        SetShared["agent.shared_variables = ..."]
    end
    
    subgraph RuntimeAccess["Runtime Access"]
        VarsMethod["agent.variables()<br/>→ &AgentVariables"]
        InterpolateInstr["agent.interpolated_instructions<br/>→ String"]
        VarEnvs["agent.variable_envs<br/>→ HashMap"]
    end
    
    subgraph UsageContexts["Usage Contexts"]
        Instructions["LLM Instructions<br/>({{key}} replacement)"]
        ToolExec["Tool Execution<br/>(LLM_AGENT_VAR_* env)"]
        Export["Agent Export<br/>(agent.export JSON)"]
    end
    
    IndexYAML --> LoadDef
    ConfigYAML --> LoadConfig
    
    LoadDef --> InitVars
    LoadConfig --> LoadEnvs
    LoadEnvs --> InitVars
    InitVars --> SetShared
    
    SetShared --> VarsMethod
    
    VarsMethod --> InterpolateInstr
    VarsMethod --> VarEnvs
    VarsMethod --> Export
    
    InterpolateInstr --> Instructions
    VarEnvs --> ToolExec
    
    style VarsMethod fill:#f0f0f0
    style InitVars fill:#ffe6e6
```

**Key Methods**:
- `Agent::init` [src/config/agent.rs:33-119](): Orchestrates variable initialization during agent loading
- `Agent::init_agent_variables` [src/config/agent.rs:121-181](): Static method for variable initialization with prompting
- `Agent::variables` [src/config/agent.rs:248-253](): Returns active variable scope (session or shared)
- `Agent::variable_envs` [src/config/agent.rs:255-265](): Exports variables as environment map
- `Agent::interpolated_instructions` [src/config/agent.rs:230-242](): Performs variable interpolation
- `AgentConfig::load_envs` [src/config/agent.rs:404-430](): Loads environment variable overrides

**Sources**: [src/config/agent.rs:33-119](), [src/config/agent.rs:121-181](), [src/config/agent.rs:230-265](), [src/config/agent.rs:404-430]()

## Session Variable Management

Session variables enable per-session customization without affecting the agent's shared state. They are managed through explicit setter methods and cleared on session exit.

| Method | Purpose | Source |
|--------|---------|--------|
| `set_session_variables(AgentVariables)` | Initialize session variables | [src/config/agent.rs:279-281]() |
| `exit_session()` | Clear session variables and dynamic instructions | [src/config/agent.rs:287-290]() |
| `variables()` | Access current variable scope | [src/config/agent.rs:248-253]() |

**Usage Pattern**:
1. User enters agent session (REPL mode)
2. System calls `agent.set_session_variables(...)` with session-specific values
3. All variable accesses use session scope
4. User exits session
5. System calls `agent.exit_session()`, clearing session state
6. Agent reverts to shared variables

**Sources**: [src/config/agent.rs:279-281](), [src/config/agent.rs:287-290]()

## Variable Completion and Introspection

The system provides utility functions for shell completion and variable discovery.

**`complete_agent_variables(agent_name: &str)`** [src/config/agent.rs:540-559](): Returns completions for variable assignments in the format `name=` with descriptions including default values. Used by shell completion systems to suggest available variables.

**`Agent::export()`** [src/config/agent.rs:183-208](): Serializes agent state to YAML/JSON, including current variable values. Output includes `variables` field with the active scope's values.

**`Agent::defined_variables()`** [src/config/agent.rs:283-285](): Returns the original `Vec<AgentVariable>` from the definition, useful for introspection of variable schema.

**Sources**: [src/config/agent.rs:183-208](), [src/config/agent.rs:283-285](), [src/config/agent.rs:540-559]()

---

# Page: Dynamic Instructions System

# Dynamic Instructions System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.agent.example.yaml](config.agent.example.yaml)
- [src/config/agent.rs](src/config/agent.rs)
- [src/function.rs](src/function.rs)

</details>



The Dynamic Instructions System enables agents to generate their instruction prompts at runtime by executing a special `_instructions` function. This allows agents to adapt their behavior based on current context, variable values, or external data sources, rather than using static instructions defined in configuration files. For information about static agent instructions and configuration, see [Agent Architecture and Configuration](#8.1). For details on the variable system used to parameterize instructions, see [Agent Variable System](#8.2).

## Overview and Purpose

Traditional agents use static instructions defined in `index.yaml`. The Dynamic Instructions System provides an alternative where instructions are generated programmatically at runtime. When an agent has `dynamic_instructions: true` in its definition, the system invokes an external function named `_instructions` to produce the instruction text.

**Key characteristics:**
- Instructions are computed at runtime rather than loaded from configuration
- Uses the function calling infrastructure (`run_llm_function`) for execution
- Supports two-level caching: shared (global) and session-scoped
- Receives agent variables as environment variables for context
- Falls back gracefully to static instructions if the function fails

**Sources:** [src/config/agent.rs:18-30](), [src/config/agent.rs:433-450]()

## Agent Structure for Dynamic Instructions

The `Agent` struct maintains multiple instruction sources with a clear precedence hierarchy:

| Field | Type | Scope | Priority |
|-------|------|-------|----------|
| `session_dynamic_instructions` | `Option<String>` | Per-session | Highest |
| `shared_dynamic_instructions` | `Option<String>` | Global | High |
| `config.instructions` | `Option<String>` | Configuration override | Medium |
| `definition.instructions` | `String` | Static baseline | Lowest |

The `AgentDefinition` struct declares whether dynamic instructions are enabled via the `dynamic_instructions: bool` flag. When true, the system will attempt to call the `_instructions` function to populate the dynamic instruction fields.

**Sources:** [src/config/agent.rs:18-30](), [src/config/agent.rs:433-450]()

## Two-Level Caching Architecture

```mermaid
graph TB
    subgraph "Initialization Phase"
        AgentInit["Agent::init()"]
        LoadDef["Load AgentDefinition<br/>from index.yaml"]
        CheckFlag{"dynamic_instructions<br/>== true?"}
    end
    
    subgraph "Shared Level (Global)"
        UpdateShared["update_shared_dynamic_<br/>instructions(force)"]
        SharedCache["shared_dynamic_<br/>instructions:<br/>Option&lt;String&gt;"]
        RunShared["run_instructions_fn()"]
        SharedCheck{"force || is_none()?"}
    end
    
    subgraph "Session Level (Per-Conversation)"
        UpdateSession["update_session_dynamic_<br/>instructions(value)"]
        SessionCache["session_dynamic_<br/>instructions:<br/>Option&lt;String&gt;"]
        RunSession["run_instructions_fn()"]
        ValueCheck{"value provided?"}
    end
    
    subgraph "Instruction Retrieval"
        GetInstr["interpolated_<br/>instructions()"]
        PriorityCheck{"Which cache<br/>has value?"}
        SessionInstr["Return session<br/>instructions"]
        SharedInstr["Return shared<br/>instructions"]
        ConfigInstr["Return config<br/>instructions"]
        DefInstr["Return definition<br/>instructions"]
        VarInterpolate["Variable interpolation<br/>{{key}} replacement"]
        FinalInstr["Final Instructions"]
    end
    
    AgentInit --> LoadDef
    LoadDef --> CheckFlag
    CheckFlag -->|Yes| UpdateShared
    CheckFlag -->|No| DefInstr
    
    UpdateShared --> SharedCheck
    SharedCheck -->|Yes| RunShared
    SharedCheck -->|No| SharedCache
    RunShared --> SharedCache
    
    UpdateSession --> ValueCheck
    ValueCheck -->|Yes| SessionCache
    ValueCheck -->|No| RunSession
    RunSession --> SessionCache
    
    GetInstr --> PriorityCheck
    PriorityCheck -->|"session_dynamic<br/>_instructions"| SessionInstr
    PriorityCheck -->|"shared_dynamic<br/>_instructions"| SharedInstr
    PriorityCheck -->|"config.instructions"| ConfigInstr
    PriorityCheck -->|Fallback| DefInstr
    
    SessionInstr --> VarInterpolate
    SharedInstr --> VarInterpolate
    ConfigInstr --> VarInterpolate
    DefInstr --> VarInterpolate
    VarInterpolate --> FinalInstr
```

**Shared instructions** are cached globally for the agent and persist across session boundaries. They are generated once when first needed or when explicitly forced to refresh. This is appropriate for instructions that depend on agent configuration but not conversation context.

**Session instructions** are scoped to a specific conversation session. They can incorporate session-specific context or state. When a session exits, session instructions are cleared via `exit_session()`.

The two-level system optimizes performance by avoiding redundant function calls while allowing fine-grained control over when instructions are regenerated.

**Sources:** [src/config/agent.rs:25-26](), [src/config/agent.rs:230-242](), [src/config/agent.rs:287-312]()

## The _instructions Function Invocation

```mermaid
graph LR
    subgraph "Caller Context"
        Caller["update_shared_dynamic_instructions()<br/>or<br/>update_session_dynamic_instructions()"]
    end
    
    subgraph "Agent Methods"
        RunInstrFn["run_instructions_fn()"]
        GetAgentName["self.name()"]
        GetVarEnvs["self.variable_envs()"]
    end
    
    subgraph "Function Execution"
        RunLLMFunc["run_llm_function()<br/>(function.rs)"]
        CmdName["cmd_name: agent_name"]
        CmdArgs["cmd_args: [_instructions, {}]"]
        EnvVars["envs: LLM_AGENT_VAR_* mappings"]
    end
    
    subgraph "External Process"
        BinDirs["Search bin directories:<br/>agents/{name}/bin<br/>functions/bin"]
        ExecCmd["Execute command:<br/>{agent_name} _instructions {}"]
        EnvExport["Environment variables:<br/>LLM_AGENT_VAR_{KEY}=value<br/>LLM_OUTPUT=temp_file<br/>PATH=..."]
        TempFile["$LLM_OUTPUT<br/>temp file"]
    end
    
    subgraph "Result Processing"
        ReadOutput["Read from temp file<br/>or command output"]
        ValidateOutput{"Output exists?"}
        ReturnValue["Return String"]
        ErrorBail["bail! No return value"]
    end
    
    Caller --> RunInstrFn
    RunInstrFn --> GetAgentName
    RunInstrFn --> GetVarEnvs
    GetAgentName --> RunLLMFunc
    GetVarEnvs --> RunLLMFunc
    
    RunLLMFunc --> CmdName
    RunLLMFunc --> CmdArgs
    RunLLMFunc --> EnvVars
    
    CmdName --> BinDirs
    CmdArgs --> BinDirs
    EnvVars --> BinDirs
    BinDirs --> ExecCmd
    ExecCmd --> EnvExport
    EnvExport --> TempFile
    
    TempFile --> ReadOutput
    ReadOutput --> ValidateOutput
    ValidateOutput -->|Yes| ReturnValue
    ValidateOutput -->|No| ErrorBail
```

The `_instructions` function is invoked through the standard function calling infrastructure. The execution flow:

1. **Function name construction**: The function name is `_instructions` (a special reserved name)
2. **Command formation**: `run_llm_function()` is called with:
   - `cmd_name`: The agent's name (e.g., "my_agent")
   - `cmd_args`: `["_instructions", "{}"]` (function name + empty JSON object)
   - `envs`: Agent variables exported as `LLM_AGENT_VAR_<KEY>=<value>`

3. **Execution environment**:
   - Searches for executables in `agents/{agent_name}/bin` and `functions/bin`
   - Sets `LLM_OUTPUT` to a temporary file path for output capture
   - Augments `PATH` to include agent-specific and global function directories

4. **Return value processing**:
   - The command writes its output to `$LLM_OUTPUT` or stdout
   - The system reads the output and returns it as the instruction string
   - If no output is produced, an error is raised

**Sources:** [src/config/agent.rs:314-324](), [src/function.rs:248-293]()

## Instruction Resolution and Variable Interpolation

```mermaid
graph TB
    subgraph "Call Site"
        ToRole["RoleLike::to_role()"]
        GetPrompt["Need prompt text"]
    end
    
    subgraph "interpolated_instructions() Method"
        GetInterp["interpolated_instructions()"]
        
        CheckSession{"session_dynamic_<br/>instructions?"}
        CheckShared{"shared_dynamic_<br/>instructions?"}
        CheckConfig{"config.instructions?"}
        GetDef["definition.instructions"]
        
        SelectSource["Select source:<br/>output"]
    end
    
    subgraph "Variable Interpolation"
        GetVars["self.variables()"]
        VarLoop["For each (k, v) in variables"]
        Replace["output.replace(<br/>'{{k}}', v)"]
        InterpFunc["interpolate_variables(&mut output)<br/>(env vars)"]
    end
    
    subgraph "Final Output"
        FinalStr["Final instruction string<br/>with all placeholders replaced"]
    end
    
    ToRole --> GetPrompt
    GetPrompt --> GetInterp
    GetInterp --> CheckSession
    
    CheckSession -->|Some| SelectSource
    CheckSession -->|None| CheckShared
    CheckShared -->|Some| SelectSource
    CheckShared -->|None| CheckConfig
    CheckConfig -->|Some| SelectSource
    CheckConfig -->|None| GetDef
    GetDef --> SelectSource
    
    SelectSource --> GetVars
    GetVars --> VarLoop
    VarLoop --> Replace
    Replace --> InterpFunc
    InterpFunc --> FinalStr
```

The `interpolated_instructions()` method implements a four-tier fallback system:

1. **Session dynamic instructions** (highest priority): If present, these override all other sources
2. **Shared dynamic instructions**: Global dynamically-generated instructions
3. **Config instructions**: Static override from `config.yaml`
4. **Definition instructions**: Baseline instructions from `index.yaml`

After selecting the source, the method performs variable interpolation:

```
For each variable (key, value):
    Replace all occurrences of {{key}} with value

Then call interpolate_variables() for environment variable expansion
```

The `variables()` method returns either session or shared variables depending on context, ensuring that the correct variable scope is applied.

**Sources:** [src/config/agent.rs:230-242](), [src/config/agent.rs:247-253]()

## Configuration Schema

The `AgentDefinition` struct in `index.yaml` declares dynamic instructions capability:

```yaml
name: my_agent
description: "Agent description"
version: "1.0"
instructions: "Static fallback instructions"
dynamic_instructions: true  # Enable runtime instruction generation
variables:
  - name: context_type
    description: "Type of context to load"
    default: "default"
```

The agent can override generated instructions via `config.yaml`:

```yaml
# agents/my_agent/config.yaml
instructions: "Override instructions (static)"  # Has no effect if dynamic_instructions is true
```

However, the comment in the config example notes that static overrides have no effect when dynamic instructions are enabled. The precedence is session dynamic > shared dynamic > static override > definition baseline.

**Sources:** [src/config/agent.rs:433-450](), [config.agent.example.yaml:9]()

## Lifecycle and State Management

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    
    Uninitialized --> LoadDefinition: Agent::init()
    LoadDefinition --> CheckDynamic: Load index.yaml
    
    CheckDynamic --> StaticMode: dynamic_instructions == false
    CheckDynamic --> DynamicMode: dynamic_instructions == true
    
    DynamicMode --> SharedGenerated: update_shared_dynamic_instructions()
    SharedGenerated --> SharedCached: Store in shared_dynamic_instructions
    
    SharedCached --> SessionStart: New session
    SessionStart --> SessionGenerated: update_session_dynamic_instructions()
    SessionGenerated --> SessionCached: Store in session_dynamic_instructions
    
    SessionCached --> Active: Ready for use
    Active --> SessionCached: Continue session
    
    Active --> SharedCached: exit_session()
    SharedCached --> SessionStart: New session
    
    Active --> Refresh: Force refresh
    Refresh --> SharedGenerated: update_shared(force=true)
    Refresh --> SessionGenerated: update_session(None)
    
    StaticMode --> [*]: Use definition.instructions
    SharedCached --> [*]: Agent destroyed
```

**Initialization**: When `Agent::init()` loads an agent, it checks the `dynamic_instructions` flag. If false, the system uses static instructions throughout the agent's lifecycle.

**Shared generation**: The first call to `update_shared_dynamic_instructions(force=false)` generates and caches shared instructions. Subsequent calls use the cache unless `force=true`.

**Session generation**: Each session can optionally generate its own instructions via `update_session_dynamic_instructions()`. If called with `Some(value)`, it uses the provided value. If called with `None`, it executes `run_instructions_fn()`.

**Session exit**: When `exit_session()` is called, the agent clears `session_dynamic_instructions` and `session_variables`, reverting to shared instructions for the next session.

**Sources:** [src/config/agent.rs:33-119](), [src/config/agent.rs:287-312]()

## Integration with Function Calling System

The Dynamic Instructions System leverages the same infrastructure used for agent tool calls. The key integration points:

| Component | Role in Dynamic Instructions |
|-----------|------------------------------|
| `run_llm_function()` | Executes the `_instructions` command with agent context |
| `variable_envs()` | Exports agent variables as `LLM_AGENT_VAR_*` environment variables |
| `Config::agent_functions_dir()` | Provides the search path for agent-specific binaries |
| `LLM_OUTPUT` | Environment variable pointing to temporary file for output capture |

The `_instructions` function is treated as a special tool call but follows the same execution pattern as regular function calls:

1. Command name resolution (agent name)
2. Argument construction (function name + JSON args)
3. Environment variable injection
4. Binary search in agent/global bin directories
5. Process execution with captured output

This unified infrastructure means `_instructions` can be implemented in any language supported by the function calling system (shell scripts, Python, Node.js, compiled binaries, etc.).

**Sources:** [src/config/agent.rs:314-324](), [src/function.rs:248-293]()

## Error Handling and Validation

The system enforces strict requirements on the `_instructions` function:

```rust
fn run_instructions_fn(&self) -> Result<String> {
    let value = run_llm_function(
        self.name().to_string(),
        vec!["_instructions".into(), "{}".into()],
        self.variable_envs(),
    )?;
    match value {
        Some(v) => Ok(v),
        _ => bail!("No return value from '_instructions' function"),
    }
}
```

**Validation requirements:**
- The `_instructions` function **must** return a non-empty string
- If the function returns `None` or empty output, the agent fails to initialize
- Command execution failures (non-zero exit codes) propagate as errors
- File system errors (missing temp file) are caught and reported

**Graceful degradation:**
- If dynamic instructions are enabled but initialization fails, the error bubbles up to prevent agent creation
- There is no automatic fallback to static instructions on error
- Operators must ensure the `_instructions` function is robust and always returns valid output

**Sources:** [src/config/agent.rs:314-324](), [src/function.rs:279-283]()

## Use Cases and Examples

**Context-aware instructions**: An agent that adjusts its persona based on variable values:
```bash
#!/bin/bash
# agents/adaptive_assistant/bin/adaptive_assistant

if [ "$1" = "_instructions" ]; then
  TONE="${LLM_AGENT_VAR_TONE:-professional}"
  DOMAIN="${LLM_AGENT_VAR_DOMAIN:-general}"
  
  cat <<EOF > "$LLM_OUTPUT"
You are a ${TONE} assistant specializing in ${DOMAIN}.
Adapt your responses to match this context.
EOF
fi
```

**Time-based instructions**: Generate instructions that include current date/time:
```python
#!/usr/bin/env python3
# agents/scheduler/bin/scheduler

import sys
import os
from datetime import datetime

if sys.argv[1] == "_instructions":
    now = datetime.now()
    instructions = f"""
You are a scheduling assistant. Current date/time: {now.isoformat()}
Consider this context when handling scheduling requests.
"""
    with open(os.environ["LLM_OUTPUT"], "w") as f:
        f.write(instructions.strip())
```

**Data-driven instructions**: Load instructions from external sources (databases, APIs):
```javascript
#!/usr/bin/env node
// agents/data_agent/bin/data_agent

const fs = require('fs');
const fetch = require('node-fetch');

if (process.argv[2] === '_instructions') {
  fetch('https://api.example.com/agent-config')
    .then(res => res.json())
    .then(data => {
      fs.writeFileSync(process.env.LLM_OUTPUT, data.instructions);
    });
}
```

**Sources:** [src/config/agent.rs:314-324](), [src/function.rs:248-293]()

---

# Page: Function Calling and Tool Execution

# Function Calling and Tool Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.agent.example.yaml](config.agent.example.yaml)
- [src/config/agent.rs](src/config/agent.rs)
- [src/function.rs](src/function.rs)

</details>



## Purpose and Scope

This page documents the function calling and tool execution system in aichat, which enables LLMs to invoke external tools and commands. The system bridges LLM-generated tool calls with actual command execution, supporting both global functions and agent-specific functions.

This page covers:
- Function declaration schemas and loading
- Tool call structure and evaluation
- External command execution pipeline
- Agent-specific function integration
- Environment variable handling and output capture

For information about how agents orchestrate tools with instructions and RAG, see [Agent Architecture and Configuration](#8.1). For recursive tool calling patterns across multiple LLM turns, see [Recursive Tool Calling Flow](#12).

---

## Function Calling Architecture

The function calling system implements a three-stage pipeline: declaration, invocation, and execution.

```mermaid
graph TB
    subgraph "Declaration Phase"
        FuncJSON["functions.json"]
        AgentFuncJSON["agents/&lt;name&gt;/functions.json"]
        FuncInit["Functions::init()"]
        FuncDecl["FunctionDeclaration[]<br/>name, description,<br/>parameters: JsonSchema"]
        
        FuncJSON --> FuncInit
        AgentFuncJSON --> FuncInit
        FuncInit --> FuncDecl
    end
    
    subgraph "Invocation Phase"
        LLMResponse["LLM Response"]
        ToolCalls["Vec&lt;ToolCall&gt;<br/>name, arguments, id"]
        EvalCalls["eval_tool_calls()"]
        Dedup["ToolCall::dedup()<br/>Prevent infinite loops"]
        
        LLMResponse --> ToolCalls
        ToolCalls --> EvalCalls
        EvalCalls --> Dedup
    end
    
    subgraph "Execution Phase"
        CallEval["ToolCall::eval()"]
        ExtractConfig["extract_call_config"]
        RunFunc["run_llm_function()"]
        ExecCmd["External Command<br/>with env vars"]
        CaptureOutput["Capture from<br/>LLM_OUTPUT temp file"]
        ToolResult["ToolResult<br/>call, output: Value"]
        
        Dedup --> CallEval
        CallEval --> ExtractConfig
        ExtractConfig --> RunFunc
        RunFunc --> ExecCmd
        ExecCmd --> CaptureOutput
        CaptureOutput --> ToolResult
    end
    
    FuncDecl -.->|"Available to LLM"| LLMResponse
    
    GlobalConfig[("GlobalConfig<br/>functions")]
    Agent[("Agent<br/>functions")]
    
    FuncDecl --> GlobalConfig
    FuncDecl --> Agent
    ExtractConfig --> GlobalConfig
    ExtractConfig --> Agent
```

**Sources:** [src/function.rs:1-310](), [src/config/agent.rs:1-119]()

---

## Function Declarations

Function declarations define the interface that the LLM uses to understand available tools. They are stored in `functions.json` files and loaded via the `Functions` struct.

### FunctionDeclaration Structure

| Field | Type | Description |
|-------|------|-------------|
| `name` | `String` | Unique identifier for the function |
| `description` | `String` | Natural language description for LLM understanding |
| `parameters` | `JsonSchema` | JSON Schema defining expected arguments |
| `agent` | `bool` | Whether this is an agent-specific function (default: false) |

The `JsonSchema` type supports complex parameter definitions:

```mermaid
graph TB
    JsonSchema["JsonSchema"]
    TypeValue["type_value: Option&lt;String&gt;<br/>'object', 'string', 'array', etc."]
    Properties["properties: Option&lt;IndexMap&lt;String, JsonSchema&gt;&gt;<br/>Nested parameters"]
    Items["items: Option&lt;Box&lt;JsonSchema&gt;&gt;<br/>Array element type"]
    AnyOf["any_of: Option&lt;Vec&lt;JsonSchema&gt;&gt;<br/>Union types"]
    EnumValue["enum_value: Option&lt;Vec&lt;String&gt;&gt;<br/>Allowed values"]
    Required["required: Option&lt;Vec&lt;String&gt;&gt;<br/>Required properties"]
    
    JsonSchema --> TypeValue
    JsonSchema --> Properties
    JsonSchema --> Items
    JsonSchema --> AnyOf
    JsonSchema --> EnumValue
    JsonSchema --> Required
    
    Properties --> JsonSchema
```

**Sources:** [src/function.rs:98-134]()

### Functions Registry

The `Functions` struct maintains a registry of available function declarations:

```mermaid
graph LR
    Functions["Functions"]
    Declarations["declarations: Vec&lt;FunctionDeclaration&gt;"]
    
    Functions --> Declarations
    
    Init["Functions::init(path)"]
    Find["find(name) → Option&lt;FunctionDeclaration&gt;"]
    Contains["contains(name) → bool"]
    GetDecls["declarations() → &[FunctionDeclaration]"]
    
    Functions -.-> Init
    Functions -.-> Find
    Functions -.-> Contains
    Functions -.-> GetDecls
```

The `Functions::init()` method loads declarations from a JSON file path. If the file doesn't exist, it returns an empty `Functions` instance. The registry provides lookup methods (`find`, `contains`) used during tool call evaluation.

**Sources:** [src/function.rs:58-96]()

### Agent Function Integration

Agents can define their own functions in `agents/<agent-name>/functions.json`. During agent initialization, the `AgentDefinition` may reference a `{{__tools__}}` placeholder in instructions, which is replaced with a formatted list of available tools:

```
1. function_name: Description of the function
2. another_function: Description of another function
```

This replacement occurs in `AgentDefinition::replace_tools_placeholder()`.

**Sources:** [src/config/agent.rs:490-508]()

---

## Tool Call Structure

When an LLM decides to invoke a tool, it generates a `ToolCall` object containing the function name, arguments, and optional identifier.

### ToolCall Fields

```mermaid
graph TB
    ToolCall["ToolCall"]
    Name["name: String<br/>Function identifier"]
    Arguments["arguments: Value<br/>JSON arguments"]
    ID["id: Option&lt;String&gt;<br/>Call identifier for tracking"]
    
    ToolCall --> Name
    ToolCall --> Arguments
    ToolCall --> ID
```

**Sources:** [src/function.rs:136-171]()

### Deduplication Logic

The `ToolCall::dedup()` method prevents duplicate execution of identical tool calls, which is critical for avoiding infinite loops. It uses the `id` field to identify duplicates:

```mermaid
graph TB
    Input["Vec&lt;ToolCall&gt;<br/>input calls"]
    Reverse["Reverse order"]
    Iterate["Iterate through calls"]
    CheckID{"Has id?"}
    SeenBefore{"ID seen<br/>before?"}
    Add["Add to output"]
    Skip["Skip duplicate"]
    ReverseOutput["Reverse output"]
    Output["Vec&lt;ToolCall&gt;<br/>deduplicated"]
    
    Input --> Reverse
    Reverse --> Iterate
    Iterate --> CheckID
    CheckID -->|"Yes"| SeenBefore
    CheckID -->|"No"| Add
    SeenBefore -->|"No"| Add
    SeenBefore -->|"Yes"| Skip
    Add --> Iterate
    Skip --> Iterate
    Iterate --> ReverseOutput
    ReverseOutput --> Output
```

The algorithm processes calls in reverse order to maintain the most recent occurrence of each ID, then reverses the result to preserve original ordering.

**Sources:** [src/function.rs:146-163]()

---

## Tool Call Evaluation Pipeline

The evaluation pipeline transforms `ToolCall` objects into `ToolResult` objects through command execution.

### eval_tool_calls Flow

```mermaid
graph TB
    Entry["eval_tool_calls(config, calls)"]
    Empty{"calls.is_empty()?"}
    ReturnEmpty["Return empty Vec"]
    Dedup["ToolCall::dedup(calls)"]
    CheckDedup{"Deduped empty?"}
    InfiniteLoop["Bail: Infinite loop detected"]
    
    Iterate["For each call"]
    Eval["call.eval(config)"]
    CheckNull{"result.is_null()?"}
    SetDone["result = 'DONE'"]
    KeepResult["Keep result"]
    CreateToolResult["ToolResult::new(call, result)"]
    
    CheckAllNull{"All results null?"}
    ClearOutput["output = []"]
    ReturnOutput["Return Vec&lt;ToolResult&gt;"]
    
    Entry --> Empty
    Empty -->|"Yes"| ReturnEmpty
    Empty -->|"No"| Dedup
    Dedup --> CheckDedup
    CheckDedup -->|"Yes"| InfiniteLoop
    CheckDedup -->|"No"| Iterate
    
    Iterate --> Eval
    Eval --> CheckNull
    CheckNull -->|"Yes"| SetDone
    CheckNull -->|"No"| KeepResult
    SetDone --> CreateToolResult
    KeepResult --> CreateToolResult
    CreateToolResult --> Iterate
    
    Iterate --> CheckAllNull
    CheckAllNull -->|"Yes"| ClearOutput
    CheckAllNull -->|"No"| ReturnOutput
    ClearOutput --> ReturnOutput
```

The function includes special handling for null results (converting to `"DONE"`) and clears output if all results are null to signal completion without tool outputs.

**Sources:** [src/function.rs:21-44]()

### ToolCall::eval Implementation

Individual tool call evaluation extracts configuration and delegates to `run_llm_function`:

```mermaid
graph TB
    Start["ToolCall::eval(config)"]
    CheckAgent{"Agent active?"}
    AgentConfig["extract_call_config_from_agent()"]
    GlobalConfig["extract_call_config_from_config()"]
    MergeConfig["CallConfig:<br/>call_name, cmd_name,<br/>cmd_args, envs"]
    
    ParseArgs{"arguments.is_object()?"}
    UseDirectly["Use arguments directly"]
    IsString{"arguments.is_str()?"}
    ParseJSON["Parse JSON string"]
    InvalidArgs["Bail: Invalid arguments"]
    
    AppendArg["cmd_args.push(json_data.to_string())"]
    RunFunc["run_llm_function(cmd_name, cmd_args, envs)"]
    ParseOutput["Parse output as JSON<br/>or wrap in {output: ...}"]
    Return["Return Value"]
    
    Start --> CheckAgent
    CheckAgent -->|"Yes"| AgentConfig
    CheckAgent -->|"No"| GlobalConfig
    AgentConfig --> MergeConfig
    GlobalConfig --> MergeConfig
    
    MergeConfig --> ParseArgs
    ParseArgs -->|"Yes"| UseDirectly
    ParseArgs -->|"No"| IsString
    IsString -->|"Yes"| ParseJSON
    IsString -->|"No"| InvalidArgs
    UseDirectly --> AppendArg
    ParseJSON --> AppendArg
    
    AppendArg --> RunFunc
    RunFunc --> ParseOutput
    ParseOutput --> Return
```

**Sources:** [src/function.rs:173-203]()

---

## Call Configuration Extraction

The system uses two different extraction paths depending on whether an agent is active.

### Agent-Specific Extraction

```mermaid
graph TB
    Start["extract_call_config_from_agent(config, agent)"]
    Lookup["agent.functions().find(function_name)"]
    Found{"Function found?"}
    CheckAgentFlag{"function.agent == true?"}
    
    AgentFunc["CallConfig:<br/>call_name: agent-function<br/>cmd_name: agent_name<br/>cmd_args: [function_name]<br/>envs: agent.variable_envs()"]
    
    GlobalFunc["CallConfig:<br/>call_name: function_name<br/>cmd_name: function_name<br/>cmd_args: []<br/>envs: empty"]
    
    Fallback["extract_call_config_from_config(config)"]
    
    Start --> Lookup
    Lookup --> Found
    Found -->|"Yes"| CheckAgentFlag
    Found -->|"No"| Fallback
    CheckAgentFlag -->|"Yes"| AgentFunc
    CheckAgentFlag -->|"No"| GlobalFunc
```

When `function.agent` is true, the command structure becomes: `<agent_name> <function_name> <arguments>`, allowing the agent's main executable to dispatch to specific function handlers. Agent variables are exported as environment variables.

**Sources:** [src/function.rs:205-232]()

### Global Function Extraction

```mermaid
graph TB
    Start["extract_call_config_from_config(config)"]
    Check["config.read().functions.contains(function_name)"]
    Found{"Found?"}
    
    Return["CallConfig:<br/>call_name: function_name<br/>cmd_name: function_name<br/>cmd_args: []<br/>envs: empty"]
    
    Error["Bail: Unexpected call"]
    
    Start --> Check
    Check --> Found
    Found -->|"Yes"| Return
    Found -->|"No"| Error
```

Global functions are simpler: the command name matches the function name exactly, with no additional arguments or environment variables.

**Sources:** [src/function.rs:234-246]()

---

## External Command Execution

The `run_llm_function()` function executes external commands with proper environment setup and output capture.

### Execution Flow

```mermaid
graph TB
    Start["run_llm_function(cmd_name, cmd_args, envs)"]
    
    SetupBin["Setup bin_dirs:<br/>- agents/&lt;name&gt;/bin (if agent)<br/>- functions/bin"]
    
    ModifyPath["Prepend bin_dirs to PATH:<br/>PATH = bin_dirs + current_PATH"]
    
    CreateTemp["Create temp file for output:<br/>envs['LLM_OUTPUT'] = temp_file_path"]
    
    WindowsPolyfill["Windows: polyfill_cmd_name()<br/>Check PATHEXT for .exe, .bat, etc."]
    
    PrintPrompt["Print: 'Call cmd_name args...'<br/>(if IS_STDOUT_TERMINAL)"]
    
    RunCommand["run_command(cmd_name, cmd_args, envs)"]
    
    CheckExit{"exit_code == 0?"}
    
    Error["Bail: Tool call exit with code"]
    
    CheckFile{"temp_file exists?"}
    
    ReadFile["Read LLM_OUTPUT contents"]
    
    CheckEmpty{"contents.is_empty()?"}
    
    ReturnSome["Return Some(contents)"]
    ReturnNone["Return None"]
    
    Start --> SetupBin
    SetupBin --> ModifyPath
    ModifyPath --> CreateTemp
    CreateTemp --> WindowsPolyfill
    WindowsPolyfill --> PrintPrompt
    PrintPrompt --> RunCommand
    RunCommand --> CheckExit
    CheckExit -->|"No"| Error
    CheckExit -->|"Yes"| CheckFile
    CheckFile -->|"Yes"| ReadFile
    CheckFile -->|"No"| ReturnNone
    ReadFile --> CheckEmpty
    CheckEmpty -->|"No"| ReturnSome
    CheckEmpty -->|"Yes"| ReturnNone
```

**Sources:** [src/function.rs:248-293]()

### PATH Manipulation

The function prepends multiple bin directories to the PATH environment variable:

| Priority | Directory | Condition |
|----------|-----------|-----------|
| 1 | `agents/<agent_name>/bin` | If `cmd_args.len() > 1` (agent-specific function) |
| 2 | `functions/bin` | Always |
| 3 | System PATH | Always (preserved) |

The separator is `;` on Windows, `:` on Unix systems (defined at [src/function.rs:16-19]()).

**Sources:** [src/function.rs:254-269]()

### Output Capture Mechanism

Tool functions write their output to a temporary file path provided via the `LLM_OUTPUT` environment variable:

1. `temp_file` is created using `temp_file("-eval-", "")`
2. Path is exported as `LLM_OUTPUT` environment variable
3. External command writes output to this file
4. After execution, `run_llm_function` reads the file contents
5. If empty or non-existent, returns `None`; otherwise returns `Some(contents)`

This mechanism allows tools to return structured data (typically JSON) without interfering with stdout logging.

**Sources:** [src/function.rs:271-292]()

### Windows Command Name Polyfill

On Windows, executable extensions (`.exe`, `.bat`, `.cmd`, `.ps1`, etc.) may be omitted. The `polyfill_cmd_name()` function checks the `PATHEXT` environment variable and searches bin directories for files with these extensions:

```mermaid
graph TB
    Start["polyfill_cmd_name(cmd_name, bin_dirs)"]
    GetPathExt["Get PATHEXT env var<br/>(e.g., '.COM;.EXE;.BAT;.CMD')"]
    Split["Split by ';'"]
    Iterate["For each extension"]
    Concat["name = cmd_name + ext"]
    CheckDirs["For each bin_dir"]
    CheckExists{"dir.join(name)<br/>exists?"}
    ReturnName["Return name with extension"]
    ReturnOrig["Return original cmd_name"]
    
    Start --> GetPathExt
    GetPathExt --> Split
    Split --> Iterate
    Iterate --> Concat
    Concat --> CheckDirs
    CheckDirs --> CheckExists
    CheckExists -->|"Yes"| ReturnName
    CheckExists -->|"No"| CheckDirs
    CheckDirs --> Iterate
    Iterate --> ReturnOrig
```

**Sources:** [src/function.rs:295-309]()

---

## Agent Variable Environment Export

Agent-specific functions receive agent variables as environment variables, enabling context-aware tool execution.

### Variable Export Mechanism

```mermaid
graph TB
    Agent["Agent"]
    Vars["variables(): AgentVariables<br/>IndexMap&lt;String, String&gt;"]
    Export["variable_envs(): HashMap&lt;String, String&gt;"]
    
    Transform["For each (key, value) in variables:<br/>LLM_AGENT_VAR_&lt;NORMALIZED_KEY&gt; = value"]
    
    Normalize["normalize_env_name(key)<br/>Uppercase, replace invalid chars"]
    
    Example1["'api_key' → LLM_AGENT_VAR_API_KEY"]
    Example2["'max-results' → LLM_AGENT_VAR_MAX_RESULTS"]
    
    PassToFunc["Passed to run_llm_function(envs)"]
    
    Agent --> Vars
    Vars --> Export
    Export --> Transform
    Transform --> Normalize
    Normalize --> Example1
    Normalize --> Example2
    Example1 --> PassToFunc
    Example2 --> PassToFunc
```

The `normalize_env_name()` function converts variable names to valid environment variable names by uppercasing and replacing non-alphanumeric characters with underscores.

**Sources:** [src/config/agent.rs:255-265]()

### Scoping: Shared vs Session Variables

Agent variables can exist in two scopes:

| Scope | Field | Lifetime | Use Case |
|-------|-------|----------|----------|
| Shared | `shared_variables` | Entire agent instance | Cross-session state |
| Session | `session_variables` | Current session only | Session-specific overrides |

The `Agent::variables()` method returns session variables if present, otherwise shared variables:

```rust
pub fn variables(&self) -> &AgentVariables {
    match &self.session_variables {
        Some(variables) => variables,
        None => &self.shared_variables,
    }
}
```

When a session ends, `Agent::exit_session()` clears the session variables by setting `session_variables` to `None`.

**Sources:** [src/config/agent.rs:248-290]()

---

## Tool Result Structure

After tool execution, results are packaged into `ToolResult` objects for return to the LLM.

### ToolResult Composition

```mermaid
graph LR
    ToolResult["ToolResult"]
    Call["call: ToolCall<br/>Original invocation"]
    Output["output: Value<br/>JSON result"]
    
    ToolResult --> Call
    ToolResult --> Output
    
    OrigName["call.name"]
    OrigArgs["call.arguments"]
    OrigID["call.id"]
    
    Call --> OrigName
    Call --> OrigArgs
    Call --> OrigID
```

The `ToolResult` preserves the original `ToolCall` for correlation, along with the parsed JSON output. If the external command returns non-JSON output, it's wrapped in `{"output": "<contents>"}` format.

**Sources:** [src/function.rs:46-56]()

### Output Transformation

The output handling in `ToolCall::eval()` follows this logic:

| Condition | Transformation |
|-----------|----------------|
| `run_llm_function()` returns `Some(contents)` and contents parse as JSON | Use parsed JSON directly |
| `run_llm_function()` returns `Some(contents)` but not valid JSON | Wrap in `{"output": contents}` |
| `run_llm_function()` returns `None` | Return `Value::Null` |

Additionally, in `eval_tool_calls()`:

| Condition | Transformation |
|-----------|----------------|
| Individual result is `Value::Null` | Convert to `"DONE"` string |
| All results are null (before conversion) | Return empty vector |

**Sources:** [src/function.rs:195-202](), [src/function.rs:31-42]()

---

## Function Discovery and Loading

Functions are discovered from filesystem locations during initialization.

### File System Layout

```mermaid
graph TB
    ConfigDir["&lt;aichat-config-dir&gt;"]
    
    FunctionsDir["functions/"]
    FunctionsBin["functions/bin/<br/>Global function executables"]
    FunctionsJSON["functions/functions.json<br/>Global function declarations"]
    
    AgentsDir["agents/"]
    AgentDir["agents/&lt;agent-name&gt;/"]
    AgentIndex["agents/&lt;agent-name&gt;/index.yaml<br/>Agent definition"]
    AgentFunctions["agents/&lt;agent-name&gt;/functions.json<br/>Agent function declarations"]
    AgentBin["agents/&lt;agent-name&gt;/bin/<br/>Agent-specific executables"]
    AgentConfig["agents/&lt;agent-name&gt;/config.yaml<br/>Agent configuration"]
    
    ConfigDir --> FunctionsDir
    ConfigDir --> AgentsDir
    
    FunctionsDir --> FunctionsBin
    FunctionsDir --> FunctionsJSON
    
    AgentsDir --> AgentDir
    AgentDir --> AgentIndex
    AgentDir --> AgentFunctions
    AgentDir --> AgentBin
    AgentDir --> AgentConfig
```

**Sources:** [src/config/agent.rs:38-45](), [src/function.rs:248-270]()

### Loading Sequence

```mermaid
graph TB
    Start["Agent::init(config, name, abort_signal)"]
    
    DefinitionPath["definition_file_path =<br/>functions_dir.join('index.yaml')"]
    CheckExists{"definition_file_path<br/>exists?"}
    BailUnknown["Bail: Unknown agent"]
    
    FunctionsPath["functions_file_path =<br/>functions_dir.join('functions.json')"]
    
    CheckFuncExists{"functions_file_path<br/>exists?"}
    LoadFunctions["Functions::init(functions_file_path)"]
    EmptyFunctions["Functions::default()"]
    
    LoadDefinition["AgentDefinition::load(definition_file_path)"]
    
    ReplacePlaceholder["definition.replace_tools_placeholder(&functions)"]
    
    StoreInAgent["agent.functions = functions"]
    
    Start --> DefinitionPath
    DefinitionPath --> CheckExists
    CheckExists -->|"No"| BailUnknown
    CheckExists -->|"Yes"| FunctionsPath
    FunctionsPath --> CheckFuncExists
    CheckFuncExists -->|"Yes"| LoadFunctions
    CheckFuncExists -->|"No"| EmptyFunctions
    LoadFunctions --> LoadDefinition
    EmptyFunctions --> LoadDefinition
    LoadDefinition --> ReplacePlaceholder
    ReplacePlaceholder --> StoreInAgent
```

**Sources:** [src/config/agent.rs:33-119]()

---

## Configuration Integration

Function calling behavior can be configured at multiple levels.

### use_tools Configuration

The `use_tools` setting controls which additional functions are available:

| Configuration Level | Field | Precedence |
|---------------------|-------|------------|
| Global Config | `config.use_tools` | Lowest |
| Agent Config | `agent_config.use_tools` | Medium |
| Runtime Override | Via REPL command | Highest |

The value is a comma-separated string of tool names (e.g., `"fs,web_search"`) or `null` to disable additional tools.

**Sources:** [config.agent.example.yaml:7](), [src/config/agent.rs:347-349](), [src/config/agent.rs:364-366]()

### Agent Configuration File

Agent-specific configuration in `agents/<agent-name>/config.yaml` can override function calling behavior:

```yaml
use_tools: "fs,web_search"        # Enable specific additional tools
instructions: "..."               # Override default instructions
variables:                        # Default variable values
  api_key: "sk-..."
  max_results: "10"
```

These settings are loaded via `AgentConfig::load()` and can be further overridden by environment variables with the pattern `<AGENT_NAME>_USE_TOOLS`, `<AGENT_NAME>_INSTRUCTIONS`, etc.

**Sources:** [config.agent.example.yaml:1-12](), [src/config/agent.rs:396-431]()

---

## Summary

The function calling system enables LLMs to invoke external tools through a structured pipeline:

1. **Declarations** define available functions with JSON schemas
2. **Tool Calls** are generated by LLMs and deduplicated to prevent infinite loops
3. **Evaluation** extracts configuration (agent-specific or global) and prepares commands
4. **Execution** runs external commands with modified PATH and environment variables
5. **Output Capture** uses the `LLM_OUTPUT` environment variable for structured results
6. **Results** are packaged and returned to the LLM for further processing

Agent integration adds context through variable exports and agent-specific function namespacing, while the global function system provides a simpler execution model for general-purpose tools.

**Sources:** [src/function.rs:1-310](), [src/config/agent.rs:1-560]()

---

# Page: RAG System

# RAG System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/rag/mod.rs](src/rag/mod.rs)
- [src/utils/path.rs](src/utils/path.rs)

</details>



## Purpose and Scope

The RAG (Retrieval-Augmented Generation) system provides document-based context retrieval to enhance LLM responses. It processes documents into searchable embeddings, retrieves relevant context for user queries, and injects that context into prompts. This document covers RAG initialization, configuration, document processing, search operations, and integration with the input pipeline.

For information about agent-specific RAG usage, see [Agent System](#8). For general input processing, see [Input Processing System](#7). For RAG configuration within agents, see [Agent Configuration and Variables](#8.1).

---

## System Architecture

The RAG system operates as a self-contained enhancement layer that intercepts user input, searches indexed documents via dual indexing (vector + keyword), and patches the input text with retrieved context before LLM processing.

### Core Data Structures

The RAG system is built around several key structures defined in [src/rag/mod.rs]():

**`Rag` struct** [src/rag/mod.rs:21-30]()
- `config: GlobalConfig` - Reference to global configuration
- `name: String` - RAG instance name
- `path: String` - File path to persisted RAG data
- `embedding_model: Model` - Model used for generating embeddings
- `hnsw: Hnsw<'static, f32, DistCosine>` - Vector similarity index
- `bm25: SearchEngine<DocumentId>` - Keyword search index
- `data: RagData` - Serializable RAG data
- `last_sources: RwLock<Option<String>>` - Tracking for last query sources

**`RagData` struct** [src/rag/mod.rs:692-705]()
- `embedding_model: String` - Embedding model identifier
- `chunk_size: usize` - Maximum characters per chunk
- `chunk_overlap: usize` - Overlap between chunks
- `reranker_model: Option<String>` - Optional reranker model
- `top_k: usize` - Number of results to retrieve
- `batch_size: Option<usize>` - Batch size for embedding generation
- `next_file_id: FileId` - Counter for file identification
- `document_paths: Vec<String>` - Original document path specifications
- `files: IndexMap<FileId, RagFile>` - Indexed file data
- `vectors: IndexMap<DocumentId, Vec<f32>>` - Document embeddings

**`DocumentId` encoding** [src/rag/mod.rs:832-855]()

The `DocumentId` struct provides space-efficient compound indexing:

| Operation | Implementation | Description |
|-----------|----------------|-------------|
| Encoding | `(file_index << (usize::BITS / 2)) \| document_index` | High bits store file ID, low bits store document index |
| Decoding | `split()` returns `(high >> half_bits, low & mask)` | Extract both components |
| Debug Format | `{file_index}-{document_index}` | Human-readable representation |

This allows a single `usize` to reference any document chunk within any file, supporting up to 2^32 files with 2^32 chunks each on 64-bit systems.

**Sources:** [src/rag/mod.rs:21-30](), [src/rag/mod.rs:692-705](), [src/rag/mod.rs:832-855]()

### RAG Data Flow

```mermaid
graph TB
    subgraph "Document Sources"
        LocalFiles["Local Files<br/>pdf, docx, txt, etc."]
        URLs["Remote URLs"]
        ProtocolPaths["Protocol Paths<br/>loader:resource"]
        RecursiveURLs["Recursive URLs<br/>url/**"]
    end
    
    subgraph "Rag::sync_documents"
        ResolvePaths["resolve_paths()<br/>categorize inputs"]
        LoadFile["load_file()<br/>src/utils/mod.rs"]
        LoadURL["load_url()<br/>src/utils/mod.rs"]
        LoadProtocol["load_protocol_path()<br/>src/utils/mod.rs"]
        LoadRecursive["load_recursive_url()<br/>src/utils/mod.rs"]
        LoadedDoc["LoadedDocument<br/>{path, contents, metadata}"]
        Sha256["sha256()<br/>content hash"]
        GetSeparators["get_separators(extension)<br/>src/rag/splitter.rs"]
        Splitter["RecursiveCharacterTextSplitter::new<br/>chunk_size, chunk_overlap"]
        SplitDocs["split_documents()<br/>SplitterChunkHeaderOptions"]
        RagFile["RagFile<br/>{hash, path, documents}"]
    end
    
    subgraph "Rag::create_embeddings"
        BatchChunks["texts.chunks(batch_size)"]
        EmbedClient["embedding_client.embeddings()<br/>Client trait"]
        RetryLoop["retry loop<br/>AICHAT_EMBEDDINGS_RETRY_LIMIT"]
        EmbedOutput["EmbeddingsOutput<br/>Vec<Vec<f32>>"]
    end
    
    subgraph "RagData indexing"
        NextFileId["next_file_id: FileId"]
        FilesMap["files: IndexMap<FileId, RagFile>"]
        VectorsMap["vectors: IndexMap<DocumentId, Vec<f32>>"]
        DocumentIds["document_ids: Vec<DocumentId><br/>DocumentId::new(file_id, doc_index)"]
        AddMethod["RagData::add()<br/>files, document_ids, embeddings"]
    end
    
    subgraph "Index Building"
        BuildHNSW["RagData::build_hnsw()<br/>Hnsw::new(32, len, 16, 200)"]
        ParallelInsert["hnsw.parallel_insert(&list)"]
        BuildBM25["RagData::build_bm25()<br/>SearchEngineBuilder::with_documents"]
        BM25Engine["SearchEngine<DocumentId>"]
    end
    
    subgraph "Persistence"
        SerdeYAML["serde_yaml::to_string(&self.data)"]
        SavePath["~/.config/aichat/rags/{name}.yaml"]
    end
    
    LocalFiles --> ResolvePaths
    URLs --> ResolvePaths
    ProtocolPaths --> ResolvePaths
    RecursiveURLs --> ResolvePaths
    
    ResolvePaths --> LoadFile
    ResolvePaths --> LoadURL
    ResolvePaths --> LoadProtocol
    ResolvePaths --> LoadRecursive
    
    LoadFile --> LoadedDoc
    LoadURL --> LoadedDoc
    LoadProtocol --> LoadedDoc
    LoadRecursive --> LoadedDoc
    
    LoadedDoc --> Sha256
    Sha256 --> GetSeparators
    GetSeparators --> Splitter
    Splitter --> SplitDocs
    SplitDocs --> RagFile
    
    RagFile --> BatchChunks
    BatchChunks --> EmbedClient
    EmbedClient --> RetryLoop
    RetryLoop --> EmbedOutput
    
    RagFile --> NextFileId
    NextFileId --> DocumentIds
    EmbedOutput --> DocumentIds
    DocumentIds --> AddMethod
    AddMethod --> FilesMap
    AddMethod --> VectorsMap
    
    FilesMap --> BuildHNSW
    VectorsMap --> BuildHNSW
    BuildHNSW --> ParallelInsert
    
    FilesMap --> BuildBM25
    BuildBM25 --> BM25Engine
    
    FilesMap --> SerdeYAML
    VectorsMap --> SerdeYAML
    SerdeYAML --> SavePath
```

**Sources:** [src/rag/mod.rs:313-507](), [src/rag/mod.rs:632-689](), [src/rag/mod.rs:777-796](), [src/rag/mod.rs:764-775]()

---

## RAG Configuration

RAG behavior is controlled through configuration parameters that define embedding models, retrieval parameters, chunking strategy, and prompt templates.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `rag_embedding_model` | String | null | Model for generating document embeddings (e.g., `openai:text-embedding-3-small`) |
| `rag_reranker_model` | String | null | Model for reranking retrieved documents (e.g., `cohere:rerank-english-v3.0`) |
| `rag_top_k` | usize | 5 | Number of documents to retrieve for each query |
| `rag_chunk_size` | usize | null | Size of text chunks in characters (provider-specific defaults) |
| `rag_chunk_overlap` | usize | null | Overlap between consecutive chunks in characters |
| `rag_template` | String | RAG_TEMPLATE | Template for injecting context into queries |
| `document_loaders` | HashMap | pdf, docx | Commands for loading specific file formats |

The configuration is stored in [src/config/mod.rs:129-137]() and can be set via `config.yaml` or environment variables with the `AICHAT_RAG_*` prefix [src/config/mod.rs:2318-2335]().

**Sources:** [src/config/mod.rs:129-137](), [src/config/mod.rs:2318-2335](), [config.example.yaml:36-70]()

### Default RAG Template

The default template structures context and user queries with XML tags and explicit rules:

```
Answer the query based on the context while respecting the rules.

<context>
__CONTEXT__
</context>

<rules>
- If you don't know, just say so.
- If you are not sure, ask for clarification.
- Answer in the same language as the user query.
- If the context appears unreadable or of poor quality, tell the user then answer as best as you can.
- If the answer is not in the context but you think you know the answer, explain that to the user then answer with your own knowledge.
- Answer directly and without using xml tags.
</rules>

<user_query>
__INPUT__
</user_query>
```

The template uses two placeholders: `__CONTEXT__` for retrieved documents and `__INPUT__` for the user's query. This is defined in [src/config/mod.rs:75-92]() and applied via `Config::rag_template()` [src/config/mod.rs:1477-1486]().

**Sources:** [src/config/mod.rs:75-92](), [src/config/mod.rs:1477-1486]()

---

## RAG Lifecycle

### Initialization and Storage

RAGs are persisted as YAML files containing serialized `RagData`. The YAML format stores document metadata, embeddings, and configuration in a human-readable format.

**Storage Locations:**

| RAG Type | Directory | Path Function |
|----------|-----------|---------------|
| Global RAGs | `~/.config/aichat/rags/` | `Config::rags_dir()` |
| Agent RAGs | `~/.config/aichat/agents/{name}/` | `Config::agent_data_dir(name)` |
| Temporary RAG | `~/.config/aichat/rags/temp.yaml` | `TEMP_RAG_NAME` constant |

**Serialization:** [src/rag/mod.rs:243-257]()
- Format: YAML via `serde_yaml`
- Special handling: `vectors` field uses custom serialization [src/rag/serde_vectors.rs]() to efficiently encode float arrays
- Atomic write: Ensures parent directory exists before writing

**Sources:** [src/rag/mod.rs:243-257](), [src/config/mod.rs:360-394](), [src/config/mod.rs:45]()

### Creating and Loading RAGs

RAGs are managed through three primary functions:

**`Rag::init()`** [src/rag/mod.rs:59-100]() - Create new RAG
1. Interactive setup (requires terminal):
   - Select embedding model via `create_config()`
   - Configure chunk_size and chunk_overlap
   - Configure reranker_model and top_k
   - Prompt for document paths if none provided
2. Initialize `RagData` structure
3. Call `sync_documents()` to load and embed documents
4. Save to disk

**`Rag::load()`** [src/rag/mod.rs:102-107]() - Load existing RAG
1. Read YAML file from disk
2. Deserialize into `RagData`
3. Call `Rag::create()` to build runtime structures

**`Rag::create()`** [src/rag/mod.rs:109-125]() - Construct runtime instance
1. Retrieve embedding model from catalog
2. Build HNSW index via `data.build_hnsw()`
3. Build BM25 index via `data.build_bm25()`
4. Initialize tracking structures (`last_sources`)

**Integration with Config:** [src/config/mod.rs:1340-1372]()
- `Config::use_rag(name, abort_signal)` orchestrates loading
- Temporary RAGs: Remove existing temp, create new via `Rag::init()`
- Named RAGs: Load if exists, otherwise create new
- Store as `config.rag = Some(Arc::new(rag))`
- Set `StateFlags::RAG` to indicate active state

**Sources:** [src/rag/mod.rs:59-125](), [src/config/mod.rs:1340-1372]()

---

## Document Processing

### Document Synchronization Pipeline

The `Rag::sync_documents()` method [src/rag/mod.rs:313-507]() handles the complete document ingestion pipeline:

```mermaid
graph TB
    subgraph "resolve_paths - src/rag/mod.rs:939-982"
        InputPaths["paths: &[String]"]
        ParseType["Parse path type"]
        RecursiveURLs["recursive_urls: IndexSet<br/>path.strip_suffix('**')"]
        URLs["urls: IndexSet<br/>is_url(path)"]
        ProtocolPaths["protocol_paths: IndexSet<br/>is_loader_protocol()"]
        LocalPaths["local_paths: IndexSet<br/>expand_glob_paths()"]
        DocumentPaths["document_paths: IndexSet"]
    end
    
    subgraph "Document Loading"
        LoadRecursive["load_recursive_url(loaders, url)<br/>crawl website"]
        LoadURL["load_url(loaders, url)<br/>fetch single page"]
        LoadProtocol["load_protocol_path(loaders, path)<br/>custom protocol"]
        LoadFile["load_file(loaders, path)<br/>read local file"]
        LoadedDocs["Vec<LoadedDocument><br/>{path, contents, metadata}"]
    end
    
    subgraph "Deduplication Logic"
        CurrentFiles["self.data.files<br/>IndexMap<FileId, RagFile>"]
        HashCalc["sha256(&contents)"]
        ToDeleted["to_deleted: IndexMap<hash, Vec<FileId>>"]
        HashMatch["Match by<br/>hash + path"]
        KeepExisting["Remove from<br/>to_deleted"]
        DeleteOld["Mark for<br/>deletion"]
    end
    
    subgraph "Text Splitting - src/rag/splitter.rs"
        ExtractExt["metadata.swap_remove<br/>(EXTENSION_METADATA)"]
        GetSep["get_separators(extension)<br/>file-type specific"]
        CreateSplitter["RecursiveCharacterTextSplitter::new<br/>(chunk_size, chunk_overlap, separator)"]
        SplitDoc["splitter.split_documents<br/>(&[document], &options)"]
        RagDocs["Vec<RagDocument><br/>{page_content, metadata}"]
    end
    
    subgraph "Embedding Generation - Rag::create_embeddings"
        CollectTexts["texts: Vec<String><br/>document.page_content"]
        AssignIDs["DocumentId::new<br/>(next_file_id, document_index)"]
        EmbedData["EmbeddingsData::new<br/>(texts, query=false)"]
        BatchLoop["Batch by<br/>batch_size"]
        ClientEmbed["embedding_client.embeddings<br/>(&chunk_data)"]
        Vectors["EmbeddingsOutput<br/>Vec<Vec<f32>>"]
    end
    
    subgraph "Index Rebuild - RagData"
        DelMethod["RagData::del<br/>(to_delete_file_ids)"]
        AddMethod["RagData::add<br/>(next_file_id, files, document_ids, embeddings)"]
        BuildHNSW["self.hnsw = self.data.build_hnsw()"]
        BuildBM25["self.bm25 = self.data.build_bm25()"]
    end
    
    InputPaths --> ParseType
    ParseType --> RecursiveURLs
    ParseType --> URLs
    ParseType --> ProtocolPaths
    ParseType --> LocalPaths
    ParseType --> DocumentPaths
    
    RecursiveURLs --> LoadRecursive
    URLs --> LoadURL
    ProtocolPaths --> LoadProtocol
    LocalPaths --> LoadFile
    
    LoadRecursive --> LoadedDocs
    LoadURL --> LoadedDocs
    LoadProtocol --> LoadedDocs
    LoadFile --> LoadedDocs
    
    LoadedDocs --> HashCalc
    CurrentFiles --> ToDeleted
    HashCalc --> HashMatch
    ToDeleted --> HashMatch
    HashMatch --> KeepExisting
    HashMatch --> DeleteOld
    
    LoadedDocs --> ExtractExt
    ExtractExt --> GetSep
    GetSep --> CreateSplitter
    CreateSplitter --> SplitDoc
    SplitDoc --> RagDocs
    
    RagDocs --> CollectTexts
    RagDocs --> AssignIDs
    CollectTexts --> EmbedData
    AssignIDs --> EmbedData
    EmbedData --> BatchLoop
    BatchLoop --> ClientEmbed
    ClientEmbed --> Vectors
    
    DeleteOld --> DelMethod
    Vectors --> AddMethod
    AddMethod --> BuildHNSW
    AddMethod --> BuildBM25
```

**Sources:** [src/rag/mod.rs:313-507](), [src/rag/mod.rs:939-982](), [src/rag/splitter.rs]()

### Document Loaders

Document loaders convert various file formats into plain text for embedding. The system supports custom loaders defined in the `document_loaders` configuration map.

| Format | Default Loader | Requirement |
|--------|---------------|-------------|
| `.pdf` | `pdftotext $1 -` | pdftotext (poppler-utils) |
| `.docx` | `pandoc --to plain $1` | pandoc |
| Others | Read as UTF-8 text | None |

The loader syntax uses `$1` for the input file and `$2` for the output file (stdout if omitted). Loaders are registered in [src/config/mod.rs:2402-2409]() and can be customized via `config.yaml` or the `AICHAT_DOCUMENT_LOADERS` environment variable [src/config/mod.rs:2337-2341]().

**Sources:** [src/config/mod.rs:2402-2409](), [src/config/mod.rs:2337-2341](), [config.example.yaml:64-70]()

### Text Chunking with RecursiveCharacterTextSplitter

Documents are split using `RecursiveCharacterTextSplitter` [src/rag/splitter.rs]() which attempts to split on natural boundaries:

**File-type specific separators** [src/rag/splitter.rs]()

The `get_separators()` function returns hierarchical separator lists:

| Extension | Separators (highest to lowest priority) |
|-----------|------------------------------------------|
| `.md`, `.mdx` | `\n## `, `\n### `, `\n#### `, `\n\n`, `\n`, `. `, ` ` |
| `.tex` | `\n\\chapter{`, `\n\\section{`, `\n\\subsection{`, `\n\n`, `\n`, `. `, ` ` |
| `.html` | `<body`, `<div`, `<p`, `<br`, `<li`, `<h1`, `\n\n`, `\n`, ` ` |
| `.rs`, `.py`, `.js`, etc. | `\nfn `, `\nclass `, `\ndef `, `\n\n`, `\n`, ` ` |
| Default | `\n\n`, `\n`, `. `, ` ` |

**Chunking Algorithm:**

```mermaid
graph TB
    RCSInit["RecursiveCharacterTextSplitter::new<br/>(chunk_size, chunk_overlap, separators)"]
    SplitDocs["split_documents<br/>(&[RagDocument], &options)"]
    
    subgraph "split_text - Recursive Logic"
        TryFirst["Try first separator<br/>in list"]
        Split["text.split(separator)"]
        CheckSize{"merged_size<br/>< chunk_size?"}
        Merge["Merge splits<br/>add overlap"]
        RecurseNext["Recurse with<br/>next separator"]
        FinalChunk["Create final chunk"]
    end
    
    RCSInit --> SplitDocs
    SplitDocs --> TryFirst
    TryFirst --> Split
    Split --> CheckSize
    CheckSize -->|Yes| Merge
    CheckSize -->|No| RecurseNext
    RecurseNext --> TryFirst
    Merge --> FinalChunk
```

**Chunking parameters:**
- `chunk_size`: Maximum characters per chunk (from `rag_chunk_size` config)
- `chunk_overlap`: Overlap between consecutive chunks (from `rag_chunk_overlap` config)
- Default overlap: `chunk_size / 20` [src/rag/mod.rs:190]()

The splitter recursively tries each separator until chunks fit within the size limit, preserving semantic boundaries where possible.

**Sources:** [src/rag/mod.rs:455-463](), [src/rag/mod.rs:190](), [src/rag/splitter.rs]()

### Embedding Batch Processing

`Rag::create_embeddings()` [src/rag/mod.rs:632-689]() handles batched embedding generation with retry logic:

**Batch Size Calculation:**

```mermaid
graph TB
    Start["EmbeddingsData<br/>{texts, query}"]
    GetModelBS["model.max_batch_size()<br/>or data.batch_size"]
    GetMaxTokens["model.max_input_tokens()"]
    
    CheckMaxTokens{"max_input_tokens<br/>is Some?"}
    CalcTokenBased["token_batch = max_input_tokens / chunk_size"]
    CompareBS["batch_size = min(token_batch, model_batch)"]
    UseModelBS["batch_size = model_batch or 1"]
    
    ChunkTexts["texts.chunks(batch_size.max(1))"]
    
    Start --> GetModelBS
    GetModelBS --> GetMaxTokens
    GetMaxTokens --> CheckMaxTokens
    CheckMaxTokens -->|Yes| CalcTokenBased
    CalcTokenBased --> CompareBS
    CheckMaxTokens -->|No| UseModelBS
    CompareBS --> ChunkTexts
    UseModelBS --> ChunkTexts
```

**Retry Mechanism:**

```rust
// src/rag/mod.rs:656-686
let retry_limit = env::var(get_env_name("embeddings_retry_limit"))
    .ok()
    .and_then(|v| v.parse::<u32>().ok())
    .unwrap_or(2);

for (index, texts) in batch_chunks.enumerate() {
    let chunk_data = EmbeddingsData { texts: texts.to_vec(), query };
    let mut retry = 0;
    let chunk_output = loop {
        retry += 1;
        match embedding_client.embeddings(&chunk_data).await {
            Ok(v) => break v,
            Err(e) if retry < retry_limit => {
                sleep(Duration::from_secs(2u64.pow(retry - 1))).await;
                continue;
            }
            Err(e) => return Err(e).context("Failed to create embedding")
        }
    };
    output.extend(chunk_output);
}
```

**Progress tracking:**
- Updates spinner with batch progress: "Creating embeddings [N/total]"
- Processes chunks sequentially to avoid rate limits

**Sources:** [src/rag/mod.rs:632-689](), [src/rag/mod.rs:656-686]()

---

## Search and Retrieval

The RAG system implements hybrid search combining vector similarity (HNSW) and keyword matching (BM25) with optional reranking.

### Dual Indexing Architecture

The RAG system maintains two independent search indices:

**HNSW (Hierarchical Navigable Small World) Index** [src/rag/mod.rs:777-781]()

```rust
// RagData::build_hnsw()
let hnsw = Hnsw::new(
    32,                  // M: max connections per layer
    self.vectors.len(),  // nb_data: expected data points
    16,                  // ef_construction: search accuracy during build
    200,                 // max_nb_connection: max connections
    DistCosine {}        // distance metric
);
let list: Vec<_> = self.vectors.iter()
    .map(|(k, v)| (v, k.0))  // (embedding, id)
    .collect();
hnsw.parallel_insert(&list);
```

- Fast approximate nearest neighbor search with O(log n) complexity
- Returns `Vec<Neighbour<f32>>` with `{d_id, distance}` pairs
- Used in `self.hnsw.parallel_search(&embeddings, top_k, ef=30)`

**BM25 Keyword Index** [src/rag/mod.rs:784-796]()

```rust
// RagData::build_bm25()
let mut documents = vec![];
for (file_index, file) in self.files.iter() {
    for (document_index, document) in file.documents.iter().enumerate() {
        let id = DocumentId::new(*file_index, document_index);
        documents.push(bm25::Document::new(id, &document.page_content))
    }
}
SearchEngineBuilder::<DocumentId>::with_documents(Language::English, documents)
    .k1(1.5)   // term frequency saturation
    .b(0.75)   // length normalization
    .build()
```

- Full-text search over document content with term frequency weighting
- Returns `Vec<SearchResult<DocumentId>>` with `{document: {id}, score}` tuples
- Used in `self.bm25.search(query, top_k)`

Both indices are rebuilt from `RagData` on load and after document synchronization [src/rag/mod.rs:502-504]().

**Sources:** [src/rag/mod.rs:777-796](), [src/rag/mod.rs:502-504]()

### Hybrid Search Pipeline

The search process uses `Rag::hybird_search()` [src/rag/mod.rs:509-575]() which orchestrates parallel vector and keyword searches:

```mermaid
graph TB
    subgraph "Rag::hybird_search - src/rag/mod.rs:509-575"
        Query["query: &str<br/>top_k: usize<br/>rerank_model: Option<&str>"]
        TokioJoin["tokio::join!<br/>(vector_search, keyword_search)"]
    end
    
    subgraph "Rag::vector_search - src/rag/mod.rs:577-609"
        SplitQuery["RecursiveCharacterTextSplitter<br/>split_text(query)"]
        QueryEmbed["EmbeddingsData::new<br/>(texts, query=true)"]
        CreateEmbed["self.create_embeddings<br/>(embeddings_data, None)"]
        HNSWSearch["self.hnsw.parallel_search<br/>(&embeddings, top_k, ef=30)"]
        VectorResults["Vec<(DocumentId, f32)><br/>score = 1.0 - distance"]
    end
    
    subgraph "Rag::keyword_search - src/rag/mod.rs:611-630"
        BM25Search["self.bm25.search<br/>(query, top_k)"]
        KeywordResults["Vec<(DocumentId, f32)><br/>BM25 score"]
    end
    
    subgraph "Fusion Logic"
        CheckReranker{"rerank_model<br/>is Some?"}
        MergeIDs["IndexSet<DocumentId><br/>deduplicate results"]
        GetDocTexts["documents_ids.iter()<br/>self.data.get(id).page_content"]
        RerankData["RerankData::new<br/>(query, documents, top_k)"]
        ClientRerank["client.rerank(&data)<br/>returns Vec<RerankResult>"]
        MapBack["documents_ids.get(item.index)"]
        RRFCall["reciprocal_rank_fusion<br/>(vec![vector_ids, keyword_ids],<br/>vec![1.125, 1.0], top_k)"]
        FinalIDs["Vec<DocumentId>"]
    end
    
    subgraph "Document Assembly"
        GetDocs["self.data.get(id)<br/>returns Option<&RagDocument>"]
        Output["Vec<(DocumentId, String)><br/>(id, page_content)"]
    end
    
    Query --> TokioJoin
    
    TokioJoin --> SplitQuery
    SplitQuery --> QueryEmbed
    QueryEmbed --> CreateEmbed
    CreateEmbed --> HNSWSearch
    HNSWSearch --> VectorResults
    
    TokioJoin --> BM25Search
    BM25Search --> KeywordResults
    
    VectorResults --> CheckReranker
    KeywordResults --> CheckReranker
    
    CheckReranker -->|Yes| MergeIDs
    MergeIDs --> GetDocTexts
    GetDocTexts --> RerankData
    RerankData --> ClientRerank
    ClientRerank --> MapBack
    MapBack --> FinalIDs
    
    CheckReranker -->|No| RRFCall
    RRFCall --> FinalIDs
    
    FinalIDs --> GetDocs
    GetDocs --> Output
```

**Sources:** [src/rag/mod.rs:509-575](), [src/rag/mod.rs:577-609](), [src/rag/mod.rs:611-630](), [src/rag/mod.rs:990-1013]()

### Reciprocal Rank Fusion (RRF)

When no reranker is configured, `reciprocal_rank_fusion()` [src/rag/mod.rs:990-1013]() combines vector and keyword results:

**Algorithm Implementation:**

```rust
// src/rag/mod.rs:990-1013
fn reciprocal_rank_fusion(
    list_of_document_ids: Vec<Vec<DocumentId>>,
    list_of_weights: Vec<f32>,
    top_k: usize,
) -> Vec<DocumentId> {
    let rrf_k = top_k * 2;
    let mut map: IndexMap<DocumentId, f32> = IndexMap::new();
    
    for (document_ids, weight) in list_of_document_ids.into_iter()
        .zip(list_of_weights.into_iter()) 
    {
        for (index, &item) in document_ids.iter().enumerate() {
            *map.entry(item).or_default() += 
                (1.0 / ((rrf_k + index + 1) as f32)) * weight;
        }
    }
    
    let mut sorted_items: Vec<(DocumentId, f32)> = map.into_iter().collect();
    sorted_items.sort_by(|a, b| b.1.partial_cmp(&a.1).unwrap());
    
    sorted_items.into_iter().take(top_k).map(|(v, _)| v).collect()
}
```

**Call site:** [src/rag/mod.rs:558-564]()
```rust
let ids = reciprocal_rank_fusion(
    vec![vector_search_ids, keyword_search_ids],
    vec![1.125, 1.0],  // Vector search weighted higher
    top_k,
);
```

**Weight Distribution:**
- Vector search: 1.125 (12.5% preference for semantic similarity)
- Keyword search: 1.0 (baseline BM25 weight)
- `rrf_k = top_k * 2`: Normalization constant to prevent early ranks from dominating

This approach balances semantic understanding (embeddings) with exact term matching (keywords).

**Sources:** [src/rag/mod.rs:990-1013](), [src/rag/mod.rs:558-564]()

### Reranking Strategy

When `rerank_model` is configured [src/rag/mod.rs:530-556]():

1. Merge vector and keyword results into `IndexSet<DocumentId>` (deduplication)
2. Retrieve full document text for each ID
3. Call `client.rerank(query, documents, top_k)`
4. Reranker returns indices sorted by cross-attention relevance
5. Map indices back to DocumentIds and take top-k

Reranker models provide more accurate relevance scores than pure embedding similarity by analyzing query-document interactions.

**Sources:** [src/rag/mod.rs:530-556]()

### Vector Search Implementation

`Rag::vector_search()` [src/rag/mod.rs:577-609]() performs HNSW-based retrieval:

1. Split query into chunks using `RecursiveCharacterTextSplitter` (handles long queries)
2. Generate embeddings via `create_embeddings(texts, query=true)`
3. Call `hnsw.parallel_search(&embeddings, top_k, ef=30)`
4. Filter results by minimum similarity score (1.0 - distance)
5. Flatten multi-query results into single list

**Sources:** [src/rag/mod.rs:577-609]()

### Keyword Search Implementation

`Rag::keyword_search()` [src/rag/mod.rs:611-630]() performs BM25 retrieval:

1. Call `bm25.search(query, top_k)` - tokenizes query automatically
2. Extract `(DocumentId, score)` tuples
3. Filter by minimum BM25 score threshold
4. Return scored results

**Sources:** [src/rag/mod.rs:611-630]()

---

## Context Injection

### Template Variable Substitution

The `Config::rag_template()` method injects retrieved context into the prompt:

1. If no embeddings are retrieved, return the original query unchanged
2. Retrieve the template string (custom or default `RAG_TEMPLATE`)
3. Replace `__CONTEXT__` with concatenated document text
4. Replace `__INPUT__` with the user's query

Implementation is in [src/config/mod.rs:1477-1486](). The patched text becomes `Input.patched_text`, which overrides `Input.text` during message building.

**Sources:** [src/config/mod.rs:1477-1486]()

### Integration with Input System

RAG integrates into the input pipeline at the `Input::use_embeddings()` stage. This is called during input preparation, after file loading but before message building.

**Integration Flow:**

```mermaid
graph TB
    subgraph "Input Creation"
        FromStr["Input::from_str(text)"]
        FromFiles["Input::from_files(paths)"]
        InputStruct["Input struct<br/>{text, data, patched_text}"]
    end
    
    subgraph "Input::use_embeddings - src/config/input.rs"
        CheckRAG{"config.rag<br/>is Some?"}
        SearchRAG["config.search_rag<br/>(text, abort_signal)"]
        GetTemplate["config.rag_template<br/>(embeddings, text)"]
        PatchText["input.patched_text = Some(patched)"]
    end
    
    subgraph "Config::search_rag - src/config/mod.rs:1445-1458"
        GetRAG["self.rag.clone()"]
        GetConfig["rag.get_config()<br/>-> (reranker_model, top_k)"]
        RagSearch["rag.search<br/>(text, top_k, reranker_model, abort_signal)"]
        SetSources["rag.set_last_sources(source_ids)"]
        ReturnEmbed["return (embeddings, source_ids)"]
    end
    
    subgraph "Config::rag_template - src/config/mod.rs:1477-1486"
        CheckEmpty{"embeddings<br/>is empty?"}
        GetTemplate2["self.read().rag_template.clone()"]
        ReplaceContext["template.replace<br/>('__CONTEXT__', embeddings)"]
        ReplaceInput["template.replace<br/>('__INPUT__', text)"]
        ReturnPatched["return patched_text"]
    end
    
    subgraph "Message Building"
        BuildMessages["Input::build_messages()"]
        UsePatched{"patched_text<br/>is Some?"}
        UseOriginal["Use input.text"]
        UsePatch["Use patched_text"]
    end
    
    FromStr --> InputStruct
    FromFiles --> InputStruct
    InputStruct --> CheckRAG
    
    CheckRAG -->|Yes| SearchRAG
    CheckRAG -->|No| BuildMessages
    
    SearchRAG --> GetRAG
    GetRAG --> GetConfig
    GetConfig --> RagSearch
    RagSearch --> SetSources
    SetSources --> ReturnEmbed
    
    ReturnEmbed --> GetTemplate
    GetTemplate --> CheckEmpty
    CheckEmpty -->|No| GetTemplate2
    CheckEmpty -->|Yes| PatchText
    GetTemplate2 --> ReplaceContext
    ReplaceContext --> ReplaceInput
    ReplaceInput --> ReturnPatched
    ReturnPatched --> PatchText
    
    PatchText --> BuildMessages
    BuildMessages --> UsePatched
    UsePatched -->|Yes| UsePatch
    UsePatched -->|No| UseOriginal
```

**Key Methods:**

| Method | Location | Function |
|--------|----------|----------|
| `Config::search_rag()` | [src/config/mod.rs:1445-1458]() | Performs hybrid search, returns `(embeddings, source_ids)` |
| `Config::rag_template()` | [src/config/mod.rs:1477-1486]() | Applies template with `__CONTEXT__` and `__INPUT__` substitution |
| `Rag::search()` | [src/rag/mod.rs:295-311]() | Core search implementation with spinner |
| `Input::use_embeddings()` | [src/config/input.rs]() | Entry point for RAG integration in input pipeline |

This design ensures RAG context is transparent to downstream systems (Role, Session, Agent), as they only see the final patched text in messages.

**Sources:** [src/config/mod.rs:1445-1458](), [src/config/mod.rs:1477-1486](), [src/rag/mod.rs:295-311]()

---

## RAG Operations

### Editing Documents

The `.rag edit` command allows modifying the document list for an active RAG through `Config::edit_rag_docs()`:

1. Extract current document paths from the RAG
2. Write paths to a temporary file
3. Open the file in the user's editor
4. Parse the modified paths
5. Call `Rag::refresh_document_paths()` to rebuild embeddings

The implementation is in [src/config/mod.rs:1374-1408](). Document paths can include local files, URLs, or command outputs.

**Sources:** [src/config/mod.rs:1374-1408]()

### Rebuilding Embeddings

The `.rag rebuild` command forces re-embedding of all documents via `Config::rebuild_rag()` [src/config/mod.rs:1410-1420]():

**Process:**
1. Clone the active RAG instance
2. Extract current document paths
3. Call `Rag::refresh_document_paths()` with `refresh=true` flag [src/rag/mod.rs:131-150]()
4. Replace the old RAG with the newly rebuilt instance

**When to rebuild:**
- Switching to a different embedding model
- Fixing corrupted or inconsistent embeddings
- Updating documents that have changed content but retain same path
- Resolving index inconsistencies

The `refresh=true` flag in `sync_documents()` causes all existing files to be marked for deletion [src/rag/mod.rs:326-332](), forcing complete re-processing and re-embedding.

**Sources:** [src/config/mod.rs:1410-1420](), [src/rag/mod.rs:131-150](), [src/rag/mod.rs:326-332]()

### Viewing Sources

The `.rag sources` command displays which documents contributed to the last search result:

**Tracking mechanism:** [src/rag/mod.rs:206-229]()
1. After each search, `Rag::set_last_sources(ids)` is called
2. Method converts `DocumentId` to file paths with chunk indices
3. Groups by file path: `path (0-0, 0-1, 1-2)`
4. Stores formatted output in `last_sources: RwLock<Option<String>>`

**Display:** [src/config/mod.rs:1422-1430]()
- `Config::rag_sources()` retrieves stored sources
- Output format: One line per file with contributing chunk IDs
- Example: `docs/api.md (0-5,0-7,0-12)`

This enables users to verify the provenance of RAG-augmented responses and trace which specific document chunks informed the LLM's answer.

**Sources:** [src/rag/mod.rs:206-229](), [src/config/mod.rs:1422-1430]()

### Listing RAGs

`Config::list_rags()` [src/config/mod.rs:1460-1475]() enumerates available RAGs:

**Process:**
1. Scan `Config::rags_dir()` for `.yaml` files
2. Extract RAG names by stripping `.yaml` extension
3. Filter out temporary RAGs (name == `TEMP_RAG_NAME`)
4. Return sorted list of names

The listing excludes:
- Temporary RAGs (`temp.yaml`)
- Agent-specific RAGs (stored in agent directories, not global `rags/`)

Used by REPL tab completion and `.rag` command without arguments.

**Sources:** [src/config/mod.rs:1460-1475]()

---

## State Management

### RAG State in Config

The active RAG is stored as `Config.rag: Option<Arc<Rag>>` [src/config/mod.rs:172](). The `Arc` wrapper enables shared ownership across async operations. The `StateFlags::RAG` bit indicates RAG is active [src/config/mod.rs:450-452]().

State transitions:
- **Activate**: `Config::use_rag()` sets `config.rag = Some(Arc::new(rag))`
- **Query**: `Config.state()` checks `config.rag.is_some()` and sets `StateFlags::RAG`
- **Deactivate**: `Config::exit_rag()` calls `config.rag.take()` [src/config/mod.rs:1440-1443]()

**Sources:** [src/config/mod.rs:172](), [src/config/mod.rs:450-452](), [src/config/mod.rs:1440-1443]()

### Mutual Exclusivity with Agent

RAG can be used standalone or within an agent context. When using `.rag` in the REPL, the system enforces `agent.is_none()` [src/config/mod.rs:1345-1347](). However, agents can have embedded RAG instances, accessed via `Agent::rag()`.

**Sources:** [src/config/mod.rs:1345-1347]()

---

## Configuration Methods

### Setting RAG Parameters

RAG-specific configuration can be modified at runtime:

| Method | Description |
|--------|-------------|
| `Config::set_rag_reranker_model()` | Sets or updates the reranker model [src/config/mod.rs:803-816]() |
| `Config::set_rag_top_k()` | Sets the number of documents to retrieve [src/config/mod.rs:818-828]() |

These methods update either the global configuration or the active RAG instance if one exists. They validate that the specified models exist in the model registry.

**Sources:** [src/config/mod.rs:803-828]()

### Retrieving RAG Configuration

Current RAG settings can be queried through `Config::sysinfo()` [src/config/mod.rs:570-627](), which includes:
- `rag_reranker_model`: Current or configured reranker
- `rag_top_k`: Current or configured top-k value
- `rags_dir`: Path to RAG storage directory

If a RAG is active, `Rag::get_config()` provides instance-specific values [src/config/mod.rs:576-579]().

**Sources:** [src/config/mod.rs:576-579](), [src/config/mod.rs:570-627]()

---

## REPL Commands

The RAG system provides several REPL commands for interactive management. All commands validate state using `AssertState` patterns defined in [src/repl/mod.rs]().

| Command | Description | State Requirements | Function |
|---------|-------------|--------------------|----------|
| `.rag [NAME]` | Activate a RAG (or create temp RAG if no name) | No agent active | `Config::use_rag()` |
| `.rag edit` | Edit document list for active RAG | RAG must be active | `Config::edit_rag_docs()` |
| `.rag rebuild` | Rebuild embeddings from current documents | RAG must be active | `Config::rebuild_rag()` |
| `.rag sources` | Show documents used in last query | RAG must be active | `Config::rag_sources()` |
| `.rag reranker MODEL` | Set reranker model | RAG must be active | `Config::set_rag_reranker_model()` |
| `.rag top_k N` | Set number of results to retrieve | RAG must be active | `Config::set_rag_top_k()` |
| `.info` | Display current RAG configuration | RAG must be active | `Config::sysinfo()` |
| `.exit rag` | Deactivate the current RAG | RAG must be active | `Config::exit_rag()` |

**Command processing:**
- Commands parsed by REPL loop in [src/repl/mod.rs]()
- State validation via `cmd.assert_state(&config.read())?`
- Async execution for operations requiring I/O (init, edit, rebuild)
- Synchronous for configuration changes (reranker, top_k)

**Sources:** [src/config/mod.rs:1340-1443](), [src/config/mod.rs:803-828]()

---

## Integration Examples

### Using RAG in REPL

```
# Activate a RAG
.rag my_docs

# Ask a question (automatically uses RAG context)
How does the authentication system work?

# View which documents were used
.rag sources

# Deactivate RAG
.exit rag
```

### Using RAG with Sessions

RAG can be combined with sessions for persistent, context-aware conversations:

```
# Start a session with RAG
.session code_review
.rag codebase

# Multiple queries maintain session history + RAG context
Review the authentication module
What about the error handling?

# Session saves both conversation and RAG state
```

### RAG in Agent Context

Agents can have embedded RAG instances that activate automatically:

```
# Agent with built-in RAG
.agent code_assistant

# RAG is active within agent context
# Queries automatically retrieve from agent's documents
```

The agent's RAG is loaded from the agent's data directory and stored in `Agent::rag()` [src/config/mod.rs:1508]().

**Sources:** [src/config/mod.rs:1508]()

---

# Page: RAG Architecture and Data Model

# RAG Architecture and Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rag/mod.rs](src/rag/mod.rs)
- [src/utils/path.rs](src/utils/path.rs)

</details>



## Purpose and Scope

This page documents the data structures and architecture underlying the RAG (Retrieval Augmented Generation) system. It explains how documents are organized, indexed, and stored, focusing on the `RagData` model, document hierarchy, `DocumentId` encoding, and the separation between file content and vector embeddings. For information on the document ingestion process, see [Document Ingestion Pipeline](#9.2). For details on the search algorithms, see [Hybrid Search System](#9.3).

---

## Core Data Structures

The RAG system is built around two primary structures: `Rag` (the runtime system) and `RagData` (the persistent data model).

### The Rag Structure

The `Rag` struct [src/rag/mod.rs:21-30]() is the operational RAG system containing both persistent data and runtime indexes:

```
Rag {
    config: GlobalConfig,
    name: String,
    path: String,
    embedding_model: Model,
    hnsw: Hnsw<'static, f32, DistCosine>,
    bm25: SearchEngine<DocumentId>,
    data: RagData,
    last_sources: RwLock<Option<String>>,
}
```

**Key Properties:**
- **config**: Reference to the global configuration system
- **name**: RAG instance identifier (or `TEMP_RAG_NAME` for temporary RAGs)
- **path**: File system path where the RAG is persisted
- **embedding_model**: The `Model` used to generate embeddings
- **hnsw**: In-memory HNSW index for vector similarity search (not serialized)
- **bm25**: In-memory BM25 index for keyword search (not serialized)
- **data**: The `RagData` containing all persistent state
- **last_sources**: Thread-safe tracking of the most recent search result sources

The `Rag` implements `Clone` [src/rag/mod.rs:43-56]() by rebuilding the HNSW and BM25 indexes from `RagData` rather than cloning them, since these indexes are not `Clone`.

### The RagData Structure

`RagData` [src/rag/mod.rs:692-705]() is the serializable data model containing all persistent state:

```
RagData {
    embedding_model: String,
    chunk_size: usize,
    chunk_overlap: usize,
    reranker_model: Option<String>,
    top_k: usize,
    batch_size: Option<usize>,
    next_file_id: FileId,
    document_paths: Vec<String>,
    files: IndexMap<FileId, RagFile>,
    vectors: IndexMap<DocumentId, Vec<f32>>,
}
```

**Configuration Fields:**
- **embedding_model**: Model ID used for generating embeddings
- **chunk_size**: Number of characters per text chunk
- **chunk_overlap**: Overlap between consecutive chunks
- **reranker_model**: Optional model for reranking search results
- **top_k**: Number of top results to return
- **batch_size**: Number of texts to embed in a single API call

**Data Fields:**
- **next_file_id**: Monotonic counter for assigning `FileId` values
- **document_paths**: Original user-provided paths (may include globs, URLs)
- **files**: Map from `FileId` to `RagFile` (file metadata + chunks)
- **vectors**: Map from `DocumentId` to embedding vector (Vec<f32>)

The separation between `files` and `vectors` is architecturally significant (detailed below).

### RagFile and RagDocument

A `RagFile` [src/rag/mod.rs:799-804]() represents a single ingested document:

```
RagFile {
    hash: String,
    path: String,
    documents: Vec<RagDocument>,
}
```

- **hash**: SHA-256 hash of file contents (used for deduplication)
- **path**: Absolute path or URL to the source document
- **documents**: Text chunks split from the original document

A `RagDocument` [src/rag/mod.rs:806-810]() represents a single text chunk:

```
RagDocument {
    page_content: String,
    metadata: DocumentMetadata,
}
```

- **page_content**: The text content of the chunk
- **metadata**: `IndexMap<String, String>` for extensibility (currently unused)

**Sources:** [src/rag/mod.rs:21-30](), [src/rag/mod.rs:692-705](), [src/rag/mod.rs:799-810]()

---

## Data Model Hierarchy

The following diagram illustrates how data flows from user-provided paths down to individual embedding vectors:

```mermaid
graph TB
    subgraph "User Input Layer"
        Paths["document_paths<br/>Vec&lt;String&gt;<br/>['dir/**/*.md', 'https://site.com']"]
    end
    
    subgraph "File Layer"
        Files["files<br/>IndexMap&lt;FileId, RagFile&gt;"]
        File0["FileId: 0<br/>RagFile {<br/>hash: 'abc123...'<br/>path: '/docs/intro.md'<br/>documents: Vec&lt;RagDocument&gt;<br/>}"]
        File1["FileId: 1<br/>RagFile {<br/>hash: 'def456...'<br/>path: '/docs/guide.md'<br/>documents: Vec&lt;RagDocument&gt;<br/>}"]
        
        Files --> File0
        Files --> File1
    end
    
    subgraph "Document/Chunk Layer"
        Doc00["documents[0]<br/>RagDocument {<br/>page_content: '...'<br/>}"]
        Doc01["documents[1]<br/>RagDocument {<br/>page_content: '...'<br/>}"]
        Doc10["documents[0]<br/>RagDocument {<br/>page_content: '...'<br/>}"]
        
        File0 --> Doc00
        File0 --> Doc01
        File1 --> Doc10
    end
    
    subgraph "Vector Layer"
        Vectors["vectors<br/>IndexMap&lt;DocumentId, Vec&lt;f32&gt;&gt;"]
        Vec00["DocumentId(0,0)<br/>[0.123, -0.456, ...]"]
        Vec01["DocumentId(0,1)<br/>[0.789, 0.234, ...]"]
        Vec10["DocumentId(1,0)<br/>[-0.345, 0.678, ...]"]
        
        Vectors --> Vec00
        Vectors --> Vec01
        Vectors --> Vec10
    end
    
    Paths -.-> Files
    Doc00 -.-> Vec00
    Doc01 -.-> Vec01
    Doc10 -.-> Vec10
    
    NextFileId["next_file_id: 2<br/>(next available FileId)"]
```

**Hierarchy Levels:**

1. **Document Paths**: User-provided strings that may include:
   - Local file paths: `"/path/to/file.md"`
   - Glob patterns: `"dir/**/*.{md,txt}"`
   - URLs: `"https://example.com/doc.html"`
   - Recursive URLs: `"https://site.com/docs/**"`
   - Protocol paths: `"loader:resource"`

2. **Files**: Each unique document gets a `FileId` (a monotonic `usize` starting from 0). Files are stored in an `IndexMap` preserving insertion order. The `hash` field enables deduplication.

3. **Documents/Chunks**: Each file is split into multiple `RagDocument` chunks. The chunk index within a file is its position in the `documents` vector (0, 1, 2, ...).

4. **Vectors**: Each chunk gets an embedding vector. The key is a `DocumentId` that encodes both the `FileId` and the document index within that file.

**Sources:** [src/rag/mod.rs:692-705](), [src/rag/mod.rs:799-804]()

---

## DocumentId Encoding Scheme

The `DocumentId` [src/rag/mod.rs:832-855]() is a space-efficient identifier that encodes two `usize` values into a single `usize` using bit manipulation.

### Structure

```
DocumentId(usize)
```

The internal `usize` value is partitioned:
- **High bits**: `file_index` (FileId)
- **Low bits**: `document_index` (position within the file's documents vector)

### Encoding and Decoding

```mermaid
graph LR
    subgraph "Encoding: DocumentId::new"
        FileIndex["file_index: usize<br/>(e.g., 5)"]
        DocIndex["document_index: usize<br/>(e.g., 3)"]
        Shift["file_index &lt;&lt; (BITS/2)"]
        Or["| document_index"]
        Result["DocumentId(combined)"]
        
        FileIndex --> Shift
        DocIndex --> Or
        Shift --> Or
        Or --> Result
    end
    
    subgraph "Decoding: DocumentId::split"
        ID["DocumentId(value)"]
        LowMask["low_mask = (1 &lt;&lt; BITS/2) - 1"]
        Low["low = value & low_mask"]
        High["high = value &gt;&gt; (BITS/2)"]
        OutFile["file_index"]
        OutDoc["document_index"]
        
        ID --> LowMask
        ID --> Low
        ID --> High
        Low --> OutDoc
        High --> OutFile
    end
```

### Implementation Details

The `new` function [src/rag/mod.rs:843-846]():
```rust
pub fn new(file_index: usize, document_index: usize) -> Self {
    let value = (file_index << (usize::BITS / 2)) | document_index;
    Self(value)
}
```

The `split` function [src/rag/mod.rs:848-854]():
```rust
pub fn split(self) -> (usize, usize) {
    let value = self.0;
    let low_mask = (1 << (usize::BITS / 2)) - 1;
    let low = value & low_mask;
    let high = value >> (usize::BITS / 2);
    (high, low)
}
```

### Benefits

1. **Memory Efficiency**: One `usize` instead of a tuple `(usize, usize)`
2. **Hash/Eq Performance**: Single integer comparison
3. **Index Key Suitability**: Can be used as a map key or vector index
4. **Debug Formatting**: Custom `Debug` impl shows as `"5-3"` for readability [src/rag/mod.rs:835-840]()

### Limitations

- Each index is limited to `2^(BITS/2)` values (on 64-bit systems, up to 2^32 ≈ 4 billion)
- This is sufficient for RAG use cases where file counts and chunks-per-file are much smaller

**Sources:** [src/rag/mod.rs:832-855]()

---

## Separation of Files and Vectors

A key architectural decision is storing `files` and `vectors` in separate `IndexMap` collections rather than embedding vectors directly in `RagFile` or `RagDocument`.

### Data Model

```mermaid
graph TB
    subgraph "RagData Structure"
        RD["RagData"]
        FilesMap["files: IndexMap&lt;FileId, RagFile&gt;"]
        VectorsMap["vectors: IndexMap&lt;DocumentId, Vec&lt;f32&gt;&gt;"]
        
        RD --> FilesMap
        RD --> VectorsMap
    end
    
    subgraph "Files Collection"
        F0["FileId: 0 → RagFile"]
        F1["FileId: 1 → RagFile"]
        F2["FileId: 2 → RagFile"]
        
        FilesMap --> F0
        FilesMap --> F1
        FilesMap --> F2
        
        D00["documents[0]: RagDocument"]
        D01["documents[1]: RagDocument"]
        D02["documents[2]: RagDocument"]
        
        F0 --> D00
        F0 --> D01
        F0 --> D02
    end
    
    subgraph "Vectors Collection"
        V00["DocumentId(0,0) → Vec&lt;f32&gt;"]
        V01["DocumentId(0,1) → Vec&lt;f32&gt;"]
        V02["DocumentId(0,2) → Vec&lt;f32&gt;"]
        V10["DocumentId(1,0) → Vec&lt;f32&gt;"]
        
        VectorsMap --> V00
        VectorsMap --> V01
        VectorsMap --> V02
        VectorsMap --> V10
    end
    
    D00 -.->|"DocumentId(0,0)"| V00
    D01 -.->|"DocumentId(0,1)"| V01
    D02 -.->|"DocumentId(0,2)"| V02
```

### Rationale

**Serialization Efficiency:**
- Embedding vectors are large (typically 512-1536 floats)
- Custom serialization module `serde_vectors` [src/rag/mod.rs:7]() optimizes storage
- Separation allows different serialization strategies for text vs. vectors

**Lookup Patterns:**
- **During Search**: HNSW/BM25 return `DocumentId` → need vector or text
- **During Display**: Given `DocumentId`, retrieve text from files [src/rag/mod.rs:746-751]()
- Direct lookup via `DocumentId` is more efficient than nested iteration

**Memory Management:**
- Vectors can be loaded/unloaded independently of file metadata
- Enables potential future optimizations (e.g., memory-mapped vectors)

**Modification Operations:**
- Adding documents: append to both collections
- Deleting documents: remove from both collections [src/rag/mod.rs:753-762]()
- Updating vectors: modify `vectors` map without touching `files`

### IndexMap vs HashMap

The system uses `IndexMap` rather than `HashMap` for both collections:
- **Deterministic Iteration**: Important for reproducible results
- **Insertion Order**: Preserves document ordering
- **Debugging**: Easier to inspect in sorted order
- **Minimal Overhead**: Only slightly slower than `HashMap` for lookups

**Sources:** [src/rag/mod.rs:692-705](), [src/rag/mod.rs:7](), [src/rag/mod.rs:746-762]()

---

## Index Building

The RAG system maintains two in-memory indexes built from `RagData`: an HNSW index for vector search and a BM25 index for keyword search. These indexes are **not serialized**—they are rebuilt on load or clone.

### HNSW Index Construction

The `build_hnsw` function [src/rag/mod.rs:777-782]() constructs a Hierarchical Navigable Small World graph for approximate nearest neighbor search:

```rust
pub fn build_hnsw(&self) -> Hnsw<'static, f32, DistCosine> {
    let hnsw = Hnsw::new(32, self.vectors.len(), 16, 200, DistCosine {});
    let list: Vec<_> = self.vectors.iter().map(|(k, v)| (v, k.0)).collect();
    hnsw.parallel_insert(&list);
    hnsw
}
```

**Parameters:**
- **M = 32**: Maximum number of connections per layer
- **max_elements = vectors.len()**: Capacity
- **ef_construction = 16**: Size of dynamic candidate list during construction
- **max_layer = 200**: Maximum layer in the hierarchy
- **Distance = DistCosine**: Cosine distance metric

**Process:**
1. Create HNSW structure with parameters
2. Extract `(vector_reference, document_id.0)` pairs
3. Use `parallel_insert` for concurrent index building
4. Return populated index

The HNSW index maps the internal numeric ID (`DocumentId.0`) to vectors, enabling fast retrieval during vector search [src/rag/mod.rs:577-609]().

### BM25 Index Construction

The `build_bm25` function [src/rag/mod.rs:784-796]() constructs an inverted index for keyword-based search:

```rust
pub fn build_bm25(&self) -> SearchEngine<DocumentId> {
    let mut documents = vec![];
    for (file_index, file) in self.files.iter() {
        for (document_index, document) in file.documents.iter().enumerate() {
            let id = DocumentId::new(*file_index, document_index);
            documents.push(bm25::Document::new(id, &document.page_content))
        }
    }
    SearchEngineBuilder::<DocumentId>::with_documents(Language::English, documents)
        .k1(1.5)
        .b(0.75)
        .build()
}
```

**Parameters:**
- **Language::English**: Determines tokenization and stemming
- **k1 = 1.5**: Term frequency saturation parameter
- **b = 0.75**: Length normalization parameter

**Process:**
1. Iterate through all files and their documents
2. Construct `DocumentId` for each chunk
3. Create `bm25::Document` with ID and text content
4. Build inverted index with tuned BM25 parameters
5. Return search engine

The BM25 index enables fast keyword search returning `DocumentId` values [src/rag/mod.rs:611-630]().

### Rebuilding Strategy

```mermaid
graph TB
    subgraph "Load/Clone Flow"
        Load["Rag::load()<br/>or<br/>Rag::clone()"]
        LoadData["Deserialize RagData<br/>from YAML"]
        BuildH["build_hnsw()"]
        BuildB["build_bm25()"]
        Rag["Rag Instance"]
        
        Load --> LoadData
        LoadData --> BuildH
        LoadData --> BuildB
        BuildH --> Rag
        BuildB --> Rag
    end
    
    subgraph "Sync Flow"
        Sync["sync_documents()"]
        ModifyData["Modify RagData<br/>(add/del files & vectors)"]
        RebuildH["self.hnsw = build_hnsw()"]
        RebuildB["self.bm25 = build_bm25()"]
        
        Sync --> ModifyData
        ModifyData --> RebuildH
        ModifyData --> RebuildB
    end
    
    subgraph "Why Not Serialize?"
        Reason1["1. Index structures are large"]
        Reason2["2. Complex internal state"]
        Reason3["3. Fast to rebuild"]
        Reason4["4. Library types not Serializable"]
    end
```

**Rationale for Not Serializing Indexes:**

1. **Library Limitations**: Neither `hnsw_rs::Hnsw` nor `bm25::SearchEngine` implement `Serialize`/`Deserialize`
2. **Rebuild Speed**: Index construction is fast (typically <1s for thousands of documents)
3. **Storage Efficiency**: Serializing indexes would significantly increase file size
4. **Simplicity**: Rebuilding from canonical data avoids version compatibility issues

**Sources:** [src/rag/mod.rs:777-796](), [src/rag/mod.rs:43-56](), [src/rag/mod.rs:502-504]()

---

## Serialization and Persistence

RAG instances are persisted to disk as YAML files containing only the `RagData` structure. The indexes are ephemeral and rebuilt on load.

### Serialization Format

```mermaid
graph LR
    subgraph "In-Memory Rag"
        RagMem["Rag {<br/>config,<br/>name,<br/>path,<br/>embedding_model,<br/>hnsw ❌,<br/>bm25 ❌,<br/>data ✓,<br/>last_sources<br/>}"]
    end
    
    subgraph "Serialized YAML"
        YAML["rag.yaml<br/>---<br/>embedding_model: ...<br/>chunk_size: ...<br/>chunk_overlap: ...<br/>reranker_model: ...<br/>top_k: ...<br/>batch_size: ...<br/>next_file_id: ...<br/>document_paths: ...<br/>files: ...<br/>vectors: ..."]
    end
    
    RagMem -->|"serde_yaml::to_string<br/>(only RagData)"| YAML
    YAML -->|"serde_yaml::from_str<br/>+ rebuild indexes"| RagMem
```

### Save Operation

The `save` method [src/rag/mod.rs:243-257]() serializes only `RagData`:

```rust
pub fn save(&self) -> Result<bool> {
    if self.is_temp() {
        return Ok(false);  // Temporary RAGs are not persisted
    }
    let path = Path::new(&self.path);
    ensure_parent_exists(path)?;

    let content = serde_yaml::to_string(&self.data)
        .with_context(|| format!("Failed to serde rag '{}'", self.name))?;
    fs::write(path, content).with_context(|| {
        format!("Failed to save rag '{}' to '{}'", self.name, path.display())
    })?;

    Ok(true)
}
```

**Key Points:**
- Only serializes `self.data` (RagData), not the entire `Rag`
- Temporary RAGs (named `TEMP_RAG_NAME`) are not saved
- Creates parent directories if needed
- Returns `Ok(false)` for temp RAGs, `Ok(true)` for successful save

### Load Operation

The `load` method [src/rag/mod.rs:102-107]() deserializes and reconstructs:

```rust
pub fn load(config: &GlobalConfig, name: &str, path: &Path) -> Result<Self> {
    let err = || format!("Failed to load rag '{name}' at '{}'", path.display());
    let content = fs::read_to_string(path).with_context(err)?;
    let data: RagData = serde_yaml::from_str(&content).with_context(err)?;
    Self::create(config, name, path, data)
}
```

The `create` method [src/rag/mod.rs:109-125]() builds indexes:

```rust
pub fn create(config: &GlobalConfig, name: &str, path: &Path, data: RagData) -> Result<Self> {
    let hnsw = data.build_hnsw();
    let bm25 = data.build_bm25();
    let embedding_model =
        Model::retrieve_model(&config.read(), &data.embedding_model, ModelType::Embedding)?;
    let rag = Rag {
        config: config.clone(),
        name: name.to_string(),
        path: path.display().to_string(),
        data,
        embedding_model,
        hnsw,
        bm25,
        last_sources: RwLock::new(None),
    };
    Ok(rag)
}
```

### Custom Vector Serialization

The `serde_vectors` module [src/rag/mod.rs:7]() provides optimized serialization for the large `vectors` map. While the implementation details are in a separate module, it handles the conversion between the runtime `IndexMap<DocumentId, Vec<f32>>` and a compact YAML representation.

**YAML Structure Example:**

```yaml
embedding_model: "openai:text-embedding-3-small"
chunk_size: 1500
chunk_overlap: 75
reranker_model: null
top_k: 5
batch_size: 100
next_file_id: 3
document_paths:
  - "/docs/**/*.md"
  - "https://example.com/docs/**"
files:
  0:
    hash: "abc123..."
    path: "/docs/intro.md"
    documents:
      - page_content: "Introduction to..."
        metadata: {}
      - page_content: "Getting started..."
        metadata: {}
  1:
    hash: "def456..."
    path: "/docs/guide.md"
    documents:
      - page_content: "Configuration..."
        metadata: {}
vectors:
  # Compact representation via serde_vectors
  ...
```

**Sources:** [src/rag/mod.rs:243-257](), [src/rag/mod.rs:102-125](), [src/rag/mod.rs:7]()

---

## Data Access Patterns

The architecture supports several common access patterns efficiently:

### Pattern 1: Retrieve Document by ID

```rust
// Given a DocumentId from search results
pub fn get(&self, id: DocumentId) -> Option<&RagDocument> {
    let (file_index, document_index) = id.split();
    let file = self.files.get(&file_index)?;
    let document = file.documents.get(document_index)?;
    Some(document)
}
```

Used in: [src/rag/mod.rs:746-751](), search result formatting [src/rag/mod.rs:567-574]()

### Pattern 2: Add New Documents

```rust
pub fn add(
    &mut self,
    next_file_id: FileId,
    files: Vec<(FileId, RagFile)>,
    document_ids: Vec<DocumentId>,
    embeddings: EmbeddingsOutput,
) {
    self.next_file_id = next_file_id;
    self.files.extend(files);
    self.vectors.extend(document_ids.into_iter().zip(embeddings));
}
```

Used in: [src/rag/mod.rs:764-775](), document ingestion [src/rag/mod.rs:471-495]()

### Pattern 3: Delete Documents

```rust
pub fn del(&mut self, file_ids: Vec<FileId>) {
    for file_id in file_ids {
        if let Some(file) = self.files.swap_remove(&file_id) {
            for (document_index, _) in file.documents.iter().enumerate() {
                let document_id = DocumentId::new(file_id, document_index);
                self.vectors.swap_remove(&document_id);
            }
        }
    }
}
```

Used in: [src/rag/mod.rs:753-762](), document refresh [src/rag/mod.rs:493-494]()

### Pattern 4: Track Search Sources

The `last_sources` field enables displaying which documents contributed to an answer:

```rust
pub fn set_last_sources(&self, ids: &[DocumentId]) {
    let mut sources: IndexMap<String, Vec<String>> = IndexMap::new();
    for id in ids {
        let (file_index, _) = id.split();
        if let Some(file) = self.data.files.get(&file_index) {
            sources
                .entry(file.path.clone())
                .or_default()
                .push(format!("{id:?}"));  // Uses custom Debug: "5-3"
        }
    }
    // Format as: "/path/file.md (5-0,5-1,5-2)"
    ...
}
```

Used in: [src/rag/mod.rs:206-229](), search execution [src/rag/mod.rs:295-311]()

**Sources:** [src/rag/mod.rs:746-775](), [src/rag/mod.rs:206-229]()

---

## Summary

The RAG architecture demonstrates several key design principles:

| Aspect | Design Choice | Rationale |
|--------|---------------|-----------|
| **Data Structure** | Separate `files` and `vectors` maps | Enables efficient lookup, different serialization strategies, and independent modification |
| **Document Addressing** | `DocumentId` with bit-packing | Memory-efficient composite key, fast hash/equality operations |
| **Index Strategy** | Rebuild on load, don't serialize | Faster, smaller files, avoids version compatibility issues |
| **Collection Type** | `IndexMap` over `HashMap` | Deterministic iteration, preserved insertion order, debugging ease |
| **ID Assignment** | Monotonic `next_file_id` counter | Stable IDs across sessions, supports incremental updates |
| **Hash-Based Deduplication** | SHA-256 of file contents | Prevents redundant ingestion of identical documents |
| **Serialization Format** | YAML with custom vector handling | Human-readable configuration, compact vector storage |

This architecture balances performance (fast lookup, parallel search), persistence (compact YAML storage), and maintainability (clear separation of concerns, deterministic behavior).

**Sources:** [src/rag/mod.rs:21-856](), [src/utils/path.rs:1-270]()

---

# Page: Document Ingestion Pipeline

# Document Ingestion Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rag/mod.rs](src/rag/mod.rs)
- [src/utils/path.rs](src/utils/path.rs)

</details>



This document details the RAG document ingestion pipeline, covering path resolution, document loading, text chunking, embedding generation, and index building. For information about the overall RAG architecture and data model, see [RAG Architecture and Data Model](#9.1). For information about search and retrieval, see [Hybrid Search System](#9.3).

## Purpose and Scope

The document ingestion pipeline transforms user-provided document paths into searchable vector and keyword indexes. The pipeline is implemented primarily in the `sync_documents` method and handles diverse input sources including local files, remote URLs, recursive crawling, and custom loader protocols. This page covers the five-stage process: path resolution, document loading, chunking, embedding generation, and index construction.

## Pipeline Overview

The ingestion pipeline follows a linear flow from path specification to index construction:

```mermaid
graph TB
    Input["User-Provided Paths<br/>files, URLs, globs, protocols"]
    Resolve["resolve_paths<br/>Categorize by type"]
    Load["Document Loading<br/>load_file, load_url,<br/>load_recursive_url,<br/>load_protocol_path"]
    Chunk["Text Chunking<br/>RecursiveCharacterTextSplitter"]
    Embed["Embedding Generation<br/>create_embeddings<br/>Batched with retry"]
    Index["Index Building<br/>build_hnsw<br/>build_bm25"]
    Store["RagData<br/>files + vectors"]
    
    Input --> Resolve
    Resolve --> Load
    Load --> Chunk
    Chunk --> Embed
    Embed --> Index
    Index --> Store
    
    Resolve --> |"recursive_urls"| Load
    Resolve --> |"urls"| Load
    Resolve --> |"protocol_paths"| Load
    Resolve --> |"local_paths"| Load
```

**Diagram: Document Ingestion Flow**

The `sync_documents` method orchestrates this entire pipeline, updating the RAG instance's internal state and rebuilding indexes upon completion.

Sources: [src/rag/mod.rs:313-507]()

## Path Resolution and Categorization

The `resolve_paths` function categorizes input paths into five distinct types, each requiring different loading strategies:

```mermaid
graph TB
    Paths["Input Paths<br/>Array of strings"]
    
    Categorize{"Path Type<br/>Detection"}
    
    RecursiveURL["Recursive URLs<br/>ends with **"]
    SimpleURL["Simple URLs<br/>http/https"]
    Protocol["Protocol Paths<br/>loader:resource"]
    Local["Local Paths<br/>files/directories"]
    
    RecursiveURLSet["recursive_urls<br/>IndexSet&lt;String&gt;"]
    SimpleURLSet["urls<br/>IndexSet&lt;String&gt;"]
    ProtocolSet["protocol_paths<br/>IndexSet&lt;String&gt;"]
    LocalSet["local_paths<br/>IndexSet&lt;String&gt;"]
    DocPaths["document_paths<br/>IndexSet&lt;String&gt;<br/>All paths for tracking"]
    
    GlobExpand["expand_glob_paths<br/>Resolve wildcards"]
    
    Paths --> Categorize
    
    Categorize --> |"ends with **"| RecursiveURL
    Categorize --> |"is_url()"| SimpleURL
    Categorize --> |"is_loader_protocol()"| Protocol
    Categorize --> |"else"| Local
    
    RecursiveURL --> RecursiveURLSet
    SimpleURL --> SimpleURLSet
    Protocol --> ProtocolSet
    Local --> GlobExpand
    
    GlobExpand --> LocalSet
    
    RecursiveURL --> DocPaths
    SimpleURL --> DocPaths
    Protocol --> DocPaths
    GlobExpand --> DocPaths
    
    RecursiveURLSet --> Output["Tuple Return<br/>(document_paths,<br/>recursive_urls,<br/>urls,<br/>protocol_paths,<br/>local_paths)"]
    SimpleURLSet --> Output
    ProtocolSet --> Output
    LocalSet --> Output
    DocPaths --> Output
```

**Diagram: Path Resolution Categorization**

### Path Type Detection Logic

| Path Pattern | Detection Logic | Example | Purpose |
|--------------|----------------|---------|---------|
| Recursive URL | `is_url()` and ends with `**` | `https://example.com/**` | Crawl entire website |
| Simple URL | `is_url()` and no suffix | `https://example.com/doc.pdf` | Load single remote file |
| Protocol Path | `is_loader_protocol()` | `youtube:video_id` | Custom loader invocation |
| Local Path | Not URL/protocol | `/path/to/file.txt` or `dir/**/*.md` | Local filesystem |

The function tracks all resolved paths in `document_paths` for persistence, enabling differential updates during subsequent syncs.

Sources: [src/rag/mod.rs:939-982](), [src/utils/path.rs:33-50]()

### Glob Pattern Expansion

Local paths support glob patterns for bulk file selection:

```mermaid
graph LR
    Pattern["Glob Pattern<br/>dir/**/*.md"]
    Parse["parse_glob<br/>Extract base + suffixes"]
    Base["Base Path<br/>'dir'"]
    Suffixes["Suffixes<br/>['md']"]
    ListFiles["list_files<br/>Recursive traversal"]
    Filter["Extension Filtering"]
    Result["Absolute Paths<br/>IndexSet"]
    
    Pattern --> Parse
    Parse --> Base
    Parse --> Suffixes
    Base --> ListFiles
    Suffixes --> Filter
    ListFiles --> Filter
    Filter --> Result
```

**Diagram: Glob Pattern Processing**

Supported glob patterns:
- `**/*.ext` - All files with extension recursively from current directory
- `dir/**/*.ext` - All files with extension recursively from `dir`
- `dir/*.ext` - All files with extension in `dir` (non-recursive)
- `dir/**/*.{md,txt}` - Multiple extensions

The `parse_glob` function extracts the base path, file extensions, and recursion flag, while `list_files` performs async directory traversal with extension filtering.

Sources: [src/utils/path.rs:89-152](), [src/utils/path.rs:154-185]()

## Incremental Sync and Differential Updates

The pipeline supports both full refresh and incremental sync modes:

```mermaid
graph TB
    Start["sync_documents called<br/>paths, refresh flag"]
    
    RefreshCheck{"refresh<br/>flag?"}
    
    FullRefresh["Mark ALL existing<br/>files for deletion<br/>to_deleted map"]
    
    IncrementalMatch["Match existing files<br/>against new paths"]
    
    LoadNew["Load new documents<br/>that don't exist"]
    
    HashCompare["Hash Comparison<br/>sha256(contents)"]
    
    KeepUnchanged["Remove from<br/>to_deleted if<br/>hash matches"]
    
    DeleteOld["Delete files in<br/>to_deleted<br/>RagData.del()"]
    
    AddNew["Add new files<br/>RagData.add()"]
    
    Rebuild["Rebuild indexes<br/>build_hnsw()<br/>build_bm25()"]
    
    Start --> RefreshCheck
    RefreshCheck --> |"true"| FullRefresh
    RefreshCheck --> |"false"| IncrementalMatch
    
    FullRefresh --> LoadNew
    IncrementalMatch --> LoadNew
    
    LoadNew --> HashCompare
    HashCompare --> KeepUnchanged
    
    KeepUnchanged --> DeleteOld
    DeleteOld --> AddNew
    AddNew --> Rebuild
```

**Diagram: Incremental Sync Logic**

### Deletion Tracking

The `to_deleted` map tracks files marked for removal, indexed by content hash:

```
to_deleted: IndexMap<String, Vec<FileId>>
  key: SHA-256 hash of file contents
  value: List of FileIds with that hash
```

When a loaded document has a matching hash and path, it's removed from `to_deleted`, preserving existing embeddings and avoiding redundant processing. This optimization is critical for large document sets where only a few files change between syncs.

Sources: [src/rag/mod.rs:325-373]()

## Document Loading

Document loading is dispatched based on path type, with each loader handling format-specific extraction:

```mermaid
graph TB
    subgraph "Loading Dispatch"
        RecURLs["recursive_urls"]
        URLs["urls"]
        Protocols["protocol_paths"]
        Locals["local_paths"]
    end
    
    subgraph "Loader Functions"
        LoadRecURL["load_recursive_url<br/>Crawl website"]
        LoadURL["load_url<br/>Fetch single URL"]
        LoadProto["load_protocol_path<br/>Custom loader"]
        LoadFile["load_file<br/>Local file loader"]
    end
    
    subgraph "Output"
        LoadedDocs["Vec&lt;LoadedDocument&gt;<br/>path + contents + metadata"]
    end
    
    RecURLs --> LoadRecURL
    URLs --> LoadURL
    Protocols --> LoadProto
    Locals --> LoadFile
    
    LoadRecURL --> LoadedDocs
    LoadURL --> LoadedDocs
    LoadProto --> LoadedDocs
    LoadFile --> LoadedDocs
    
    LoadedDocs --> ErrorHandle["Error Handling<br/>Continue on failure<br/>Collect warnings"]
```

**Diagram: Document Loading Dispatch**

### LoadedDocument Structure

Each loader returns `LoadedDocument` instances with:
- `path: String` - Original path or URL
- `contents: String` - Extracted text content
- `metadata: HashMap<String, String>` - Includes `EXTENSION_METADATA` key

The `EXTENSION_METADATA` value determines which text splitter separators are used during chunking. If absent, `DEFAULT_EXTENSION` is used.

Sources: [src/rag/mod.rs:375-414]()

### Error Handling Strategy

The pipeline uses a "warn and continue" approach:

```rust
let mut has_error = false;
let handle_error = |error: anyhow::Error, has_error: &mut bool| {
    println!("{}", warning_text(&format!("⚠️ {error}")));
    *has_error = true;
};
```

After all loading attempts, if `has_error` is true and running in an interactive terminal, the user is prompted to confirm continuation. This prevents a single malformed document from blocking the entire ingestion pipeline.

Sources: [src/rag/mod.rs:376-427]()

## Text Chunking Strategy

The chunking stage splits documents into overlapping segments for embedding:

```mermaid
graph TB
    LoadedDoc["LoadedDocument<br/>path, contents, metadata"]
    
    Hash["Compute Hash<br/>sha256(contents)"]
    
    ExtractExt["Extract Extension<br/>from metadata"]
    
    GetSep["get_separators<br/>extension-specific"]
    
    CreateSplitter["RecursiveCharacterTextSplitter<br/>chunk_size, chunk_overlap"]
    
    SplitDoc["split_documents<br/>SplitterChunkHeaderOptions"]
    
    RagDoc["Vec&lt;RagDocument&gt;<br/>Chunked segments"]
    
    RagFile["RagFile<br/>hash, path, documents"]
    
    LoadedDoc --> Hash
    LoadedDoc --> ExtractExt
    ExtractExt --> GetSep
    GetSep --> CreateSplitter
    
    LoadedDoc --> SplitDoc
    CreateSplitter --> SplitDoc
    
    SplitDoc --> RagDoc
    
    Hash --> RagFile
    LoadedDoc --> RagFile
    RagDoc --> RagFile
```

**Diagram: Chunking Process**

### RecursiveCharacterTextSplitter

The splitter is instantiated with three parameters:

| Parameter | Source | Default/Calculation | Description |
|-----------|--------|---------------------|-------------|
| `chunk_size` | `RagData.chunk_size` | Model-dependent | Maximum characters per chunk |
| `chunk_overlap` | `RagData.chunk_overlap` | `chunk_size / 20` | Overlap between consecutive chunks |
| `separators` | `get_separators(extension)` | Extension-specific | Hierarchy of split points |

The "recursive" nature means it attempts to split on higher-priority separators first (e.g., double newlines for paragraphs), falling back to character-level splitting only when necessary.

Sources: [src/rag/mod.rs:454-463]()

### Chunk Overlap Rationale

The overlap (`chunk_overlap`) ensures that concepts spanning chunk boundaries aren't lost. For example, with `chunk_size=1000` and `chunk_overlap=50`:

```
Chunk 1: [characters 0-1000]
Chunk 2: [characters 950-1950]  // 50 char overlap
Chunk 3: [characters 1900-2900] // 50 char overlap
```

This redundancy increases storage costs but improves retrieval accuracy for queries related to boundary content.

Sources: [src/rag/mod.rs:455-459]()

## Embedding Generation

The `create_embeddings` method converts text chunks into vector representations with batching and retry logic:

```mermaid
graph TB
    Input["EmbeddingsData<br/>texts: Vec&lt;String&gt;<br/>query: bool"]
    
    CalcBatch["Calculate batch_size<br/>min(model.max_batch_size,<br/>max_input_tokens / chunk_size)"]
    
    Chunk["texts.chunks(batch_size)"]
    
    subgraph "Per-Batch Loop"
        CreateData["EmbeddingsData<br/>for batch"]
        
        RetryLoop{"Retry Loop<br/>retry < retry_limit"}
        
        CallAPI["embedding_client<br/>.embeddings()"]
        
        Success["Break loop<br/>on success"]
        
        Sleep["Exponential backoff<br/>2^(retry-1) seconds"]
        
        Fail["Return error<br/>after limit"]
        
        CreateData --> RetryLoop
        RetryLoop --> CallAPI
        CallAPI --> |"Ok"| Success
        CallAPI --> |"Err"| Sleep
        Sleep --> RetryLoop
        RetryLoop --> |"exhausted"| Fail
    end
    
    Collect["Collect all batches<br/>Vec&lt;Vec&lt;f32&gt;&gt;"]
    
    Input --> CalcBatch
    CalcBatch --> Chunk
    Chunk --> CreateData
    
    Success --> Collect
```

**Diagram: Embedding Generation with Batching**

### Batch Size Calculation

The batch size is determined by multiple constraints:

```rust
let batch_size = match self.embedding_model.max_input_tokens() {
    Some(max_input_tokens) => {
        let x = max_input_tokens / self.data.chunk_size;
        match batch_size {
            Some(y) => x.min(y),
            None => x,
        }
    }
    None => batch_size.unwrap_or(1),
};
```

This ensures that:
1. The total token count doesn't exceed the model's `max_input_tokens`
2. The batch doesn't exceed the model's `max_batch_size` (if specified)
3. Falls back to batch size of 1 if no limits are defined

Sources: [src/rag/mod.rs:643-652]()

### Retry Logic

The retry mechanism uses exponential backoff:

| Retry Attempt | Wait Time | Total Elapsed |
|---------------|-----------|---------------|
| 1 → 2 | 2^0 = 1s | 1s |
| 2 → 3 | 2^1 = 2s | 3s |
| 3 → fail | - | 3s |

The default `retry_limit` is 2 (configurable via `AICHAT_EMBEDDINGS_RETRY_LIMIT` environment variable), allowing up to 3 total attempts per batch.

Sources: [src/rag/mod.rs:656-685]()

### Progress Tracking

The `progress` function updates an optional spinner with batch progress:

```
Creating embeddings [1/15]
Creating embeddings [2/15]
...
```

This provides user feedback during long embedding operations, which can take minutes for large document sets.

Sources: [src/rag/mod.rs:660-664](), [src/rag/mod.rs:984-988]()

## Index Building

After embedding generation, two indexes are built for hybrid search:

```mermaid
graph TB
    subgraph "Input Data"
        Files["RagData.files<br/>IndexMap&lt;FileId, RagFile&gt;"]
        Vectors["RagData.vectors<br/>IndexMap&lt;DocumentId, Vec&lt;f32&gt;&gt;"]
    end
    
    subgraph "HNSW Index"
        HNSWInit["Hnsw::new<br/>M=32, max_elements=vectors.len<br/>ef_construction=16, max_level=200"]
        
        PrepareList["Prepare list<br/>Vec&lt;(&Vec&lt;f32&gt;, usize)&gt;"]
        
        ParallelInsert["hnsw.parallel_insert<br/>Build graph structure"]
        
        HNSWOut["Hnsw&lt;'static, f32, DistCosine&gt;"]
    end
    
    subgraph "BM25 Index"
        BuildDocs["Build bm25::Document list<br/>from files + documents"]
        
        BM25Build["SearchEngineBuilder<br/>k1=1.5, b=0.75<br/>Language::English"]
        
        BM25Out["SearchEngine&lt;DocumentId&gt;"]
    end
    
    Vectors --> PrepareList
    PrepareList --> ParallelInsert
    HNSWInit --> ParallelInsert
    ParallelInsert --> HNSWOut
    
    Files --> BuildDocs
    BuildDocs --> BM25Build
    BM25Build --> BM25Out
    
    HNSWOut --> Store["Rag struct<br/>hnsw field"]
    BM25Out --> Store2["Rag struct<br/>bm25 field"]
```

**Diagram: Dual Index Construction**

### HNSW Index Configuration

The Hierarchical Navigable Small World (HNSW) index is configured with:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `M` | 32 | Maximum connections per node |
| `max_elements` | `vectors.len()` | Capacity |
| `ef_construction` | 16 | Construction-time search accuracy |
| `max_level` | 200 | Maximum hierarchy levels |
| `distance` | `DistCosine` | Cosine distance metric |

The `parallel_insert` method distributes index construction across available CPU cores, significantly reducing build time for large document sets.

Sources: [src/rag/mod.rs:777-782]()

### BM25 Index Configuration

The BM25 index is built using standard Okapi BM25 parameters:

- `k1 = 1.5` - Term frequency saturation parameter
- `b = 0.75` - Length normalization parameter
- `Language::English` - Language-specific tokenization

Each document in the BM25 index is identified by a `DocumentId`, enabling direct lookup of corresponding vectors and content.

Sources: [src/rag/mod.rs:784-796]()

## Data Structure Design

### DocumentId Encoding

`DocumentId` packs file and document indices into a single `usize`:

```mermaid
graph TB
    FileId["FileId: usize<br/>Which file"]
    DocIndex["document_index: usize<br/>Which chunk in file"]
    
    Encode["Encoding:<br/>(file_id &lt;&lt; 32) | document_index"]
    
    DocId["DocumentId(usize)<br/>Compact representation"]
    
    Decode["Decoding:<br/>high = value &gt;&gt; 32<br/>low = value & low_mask"]
    
    FileId --> Encode
    DocIndex --> Encode
    Encode --> DocId
    DocId --> Decode
    Decode --> FileId
    Decode --> DocIndex
```

**Diagram: DocumentId Bit Packing**

Implementation:

```rust
impl DocumentId {
    pub fn new(file_index: usize, document_index: usize) -> Self {
        let value = (file_index << (usize::BITS / 2)) | document_index;
        Self(value)
    }

    pub fn split(self) -> (usize, usize) {
        let value = self.0;
        let low_mask = (1 << (usize::BITS / 2)) - 1;
        let low = value & low_mask;
        let high = value >> (usize::BITS / 2);
        (high, low)
    }
}
```

This encoding allows 2^32 files and 2^32 chunks per file on 64-bit systems, sufficient for virtually any RAG corpus while maintaining `Hash` and `Copy` traits.

Sources: [src/rag/mod.rs:832-855]()

### RagData Structure

`RagData` is the serializable representation of the RAG corpus:

| Field | Type | Purpose |
|-------|------|---------|
| `embedding_model` | `String` | Model ID used for embeddings |
| `chunk_size` | `usize` | Chunking parameter |
| `chunk_overlap` | `usize` | Overlap between chunks |
| `reranker_model` | `Option<String>` | Optional reranker |
| `top_k` | `usize` | Default retrieval count |
| `batch_size` | `Option<usize>` | Embedding batch size |
| `next_file_id` | `FileId` | Auto-increment counter |
| `document_paths` | `Vec<String>` | Original input paths |
| `files` | `IndexMap<FileId, RagFile>` | Loaded documents |
| `vectors` | `IndexMap<DocumentId, Vec<f32>>` | Embeddings |

The separation of `files` and `vectors` enables:
- Selective reloading of text content without embeddings
- Memory-efficient storage (embeddings use custom serialization)
- Independent updates to document metadata vs. vectors

Sources: [src/rag/mod.rs:692-797]()

### RagFile and RagDocument

The document hierarchy is:

```mermaid
graph TB
    RagData["RagData<br/>Corpus root"]
    RagFile["RagFile<br/>Per-file container"]
    RagDocument["RagDocument<br/>Individual chunk"]
    
    RagData --> |"files: IndexMap"| RagFile
    RagFile --> |"documents: Vec"| RagDocument
    
    RagFile --> Hash["hash: String<br/>SHA-256 of contents"]
    RagFile --> Path["path: String<br/>Original path/URL"]
    
    RagDocument --> Content["page_content: String<br/>Chunk text"]
    RagDocument --> Metadata["metadata: DocumentMetadata<br/>IndexMap&lt;String,String&gt;"]
```

**Diagram: Document Hierarchy**

`RagFile` groups chunks from the same source document, preserving the hash for incremental updates. `RagDocument` represents a single searchable chunk with optional metadata for filtering or display purposes.

Sources: [src/rag/mod.rs:799-828]()

## Complete Pipeline Example

For a concrete example, consider ingesting `docs/**/*.md`:

1. **Path Resolution**: Expands to `["docs/intro.md", "docs/api/reference.md", ...]`
2. **Document Loading**: Each file is read, content extracted
3. **Chunking**: `intro.md` (5000 chars) → 5 chunks of ~1000 chars each with 50 char overlap
4. **Hashing**: SHA-256 computed for each file's content
5. **Embedding**: 5 chunks batched, sent to embedding model, returns `5 × Vec<f32>`
6. **Storage**: 
   - `files[0] = RagFile { hash, path: "docs/intro.md", documents: [5 chunks] }`
   - `vectors[DocumentId(0-0)] = embedding_0`
   - `vectors[DocumentId(0-1)] = embedding_1`
   - ...
7. **Index Building**:
   - HNSW receives 5 vectors with IDs
   - BM25 receives 5 text documents with IDs
8. **Serialization**: `RagData` serialized to YAML file

On subsequent sync with `refresh=false`, if `intro.md` hasn't changed (same hash), steps 3-6 are skipped for that file.

Sources: [src/rag/mod.rs:313-507]()

---

# Page: Hybrid Search System

# Hybrid Search System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/rag/mod.rs](src/rag/mod.rs)
- [src/utils/path.rs](src/utils/path.rs)

</details>



## Purpose and Scope

This document explains the hybrid search implementation in the RAG system, which combines vector-based semantic search with keyword-based lexical search to retrieve relevant documents. The system executes both search methods in parallel, then merges results using either reciprocal rank fusion or neural reranking.

For information about RAG architecture and data model, see [RAG Architecture and Data Model](#9.1). For document ingestion and index creation, see [Document Ingestion Pipeline](#9.2).

## Overview

The hybrid search system implements a dual-path retrieval strategy that leverages both semantic understanding (via embeddings) and exact keyword matching (via BM25) to maximize recall and relevance. The system is invoked through the `Rag::search` method, which coordinates the entire search pipeline.

```mermaid
graph TB
    subgraph "Entry Point"
        Search["Rag::search()"]
    end
    
    subgraph "Parallel Search Execution"
        HybridSearch["hybird_search()"]
        VectorSearch["vector_search()"]
        KeywordSearch["keyword_search()"]
        
        HybridSearch --> VectorSearch
        HybridSearch --> KeywordSearch
    end
    
    subgraph "Index Structures"
        HNSW["HNSW Index<br/>Hnsw&lt;f32, DistCosine&gt;"]
        BM25["BM25 Index<br/>SearchEngine&lt;DocumentId&gt;"]
        Vectors["RagData.vectors<br/>IndexMap&lt;DocumentId, Vec&lt;f32&gt;&gt;"]
        Files["RagData.files<br/>IndexMap&lt;FileId, RagFile&gt;"]
        
        VectorSearch --> HNSW
        VectorSearch --> Vectors
        KeywordSearch --> BM25
        BM25 --> Files
    end
    
    subgraph "Result Fusion"
        Decision{Reranker<br/>Model?}
        RRF["reciprocal_rank_fusion()"]
        Rerank["Neural Reranking<br/>Client::rerank()"]
        
        HybridSearch --> Decision
        Decision -->|None| RRF
        Decision -->|Some| Rerank
    end
    
    subgraph "Output"
        Results["Vec&lt;(DocumentId, String)&gt;<br/>Ranked Documents"]
    end
    
    Search --> HybridSearch
    RRF --> Results
    Rerank --> Results
    HybridSearch --> Results
```

**Sources:** [src/rag/mod.rs:295-311](), [src/rag/mod.rs:509-575]()

## Vector Search Implementation

Vector search uses the HNSW (Hierarchical Navigable Small World) algorithm to perform approximate nearest neighbor search in the embedding space. The implementation uses cosine distance as the similarity metric.

### Query Processing

When a query is received, it undergoes the same chunking and embedding process as the indexed documents:

1. **Query Chunking**: The query text is split using the same `RecursiveCharacterTextSplitter` configured for the RAG instance
2. **Embedding Generation**: Each chunk is embedded using the RAG's embedding model
3. **Parallel Search**: All query embeddings are searched against the HNSW index in parallel

```mermaid
graph LR
    Query["Query Text"] --> Splitter["RecursiveCharacterTextSplitter<br/>chunk_size, chunk_overlap"]
    Splitter --> Chunks["Text Chunks"]
    Chunks --> EmbedData["EmbeddingsData<br/>query=true"]
    EmbedData --> CreateEmbed["create_embeddings()"]
    CreateEmbed --> QueryVectors["Vec&lt;Vec&lt;f32&gt;&gt;"]
    QueryVectors --> HNSWSearch["hnsw.parallel_search()<br/>top_k, ef=30"]
    HNSWSearch --> Results["Vec&lt;(DocumentId, f32)&gt;<br/>with distances"]
    Results --> ScoreConvert["Distance to Score<br/>score = 1.0 - distance"]
    ScoreConvert --> Filtered["Filtered by min_score"]
```

**Sources:** [src/rag/mod.rs:577-609]()

### HNSW Index Structure

The HNSW index is built from the `RagData.vectors` map, which stores embeddings for each document chunk. The index construction uses specific parameters optimized for retrieval quality:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `max_nb_connection` | 32 | Maximum edges per node in the graph |
| `nb_layer` | 16 | Number of hierarchical layers |
| `ef_construction` | 200 | Size of dynamic candidate list during construction |
| `distance` | `DistCosine` | Cosine distance metric |

```rust
// Index construction from vectors
let hnsw = Hnsw::new(32, self.vectors.len(), 16, 200, DistCosine {});
let list: Vec<_> = self.vectors.iter().map(|(k, v)| (v, k.0)).collect();
hnsw.parallel_insert(&list);
```

**Sources:** [src/rag/mod.rs:777-782]()

### Score Calculation

Vector search returns distances from the HNSW index, which are converted to similarity scores:

```
score = 1.0 - distance
```

Documents with scores below the `min_score` threshold are filtered out. In the hybrid search flow, `min_score` is set to 0.0, meaning all results are retained for fusion.

**Sources:** [src/rag/mod.rs:598-603]()

## Keyword Search Implementation

Keyword search uses the BM25 (Best Matching 25) algorithm, a probabilistic ranking function based on term frequency and inverse document frequency. This provides complementary retrieval to vector search by capturing exact term matches.

### BM25 Index Structure

The BM25 index is built from all document chunks in the RAG, with each chunk treated as a separate document:

```mermaid
graph TB
    Files["RagData.files<br/>IndexMap&lt;FileId, RagFile&gt;"]
    BuildLoop["Iterate files and<br/>document chunks"]
    Documents["Vec&lt;bm25::Document&gt;"]
    Builder["SearchEngineBuilder<br/>Language::English"]
    Engine["SearchEngine&lt;DocumentId&gt;"]
    
    Files --> BuildLoop
    BuildLoop --> |"DocumentId::new()<br/>page_content"| Documents
    Documents --> Builder
    Builder --> |"k1=1.5, b=0.75"| Engine
```

**Sources:** [src/rag/mod.rs:784-796]()

### BM25 Parameters

The BM25 algorithm is configured with standard parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `k1` | 1.5 | Term saturation parameter (controls term frequency scaling) |
| `b` | 0.75 | Length normalization parameter (0=no normalization, 1=full) |
| `language` | `Language::English` | Language for tokenization and stemming |

**Sources:** [src/rag/mod.rs:792-795]()

### Search Execution

Keyword search is straightforward:

```mermaid
graph LR
    Query["Query String"] --> BM25Search["bm25.search()<br/>query, top_k"]
    BM25Search --> Results["Vec&lt;bm25::Result&gt;"]
    Results --> Extract["Extract DocumentId<br/>and score"]
    Extract --> Filter["Filter by min_score"]
    Filter --> Output["Vec&lt;(DocumentId, f32)&gt;"]
```

**Sources:** [src/rag/mod.rs:611-630]()

## Result Fusion Strategies

After obtaining results from both vector and keyword search, the system must merge them into a single ranked list. Two strategies are available: reciprocal rank fusion (RRF) and neural reranking.

### Reciprocal Rank Fusion (RRF)

RRF is a parameter-free method that combines rankings from multiple sources. It assigns scores based on document positions in each result list rather than the raw similarity scores.

```mermaid
graph TB
    VectorIDs["Vector Search IDs<br/>weight=1.125"]
    KeywordIDs["Keyword Search IDs<br/>weight=1.0"]
    
    RRF["reciprocal_rank_fusion()"]
    
    subgraph "Algorithm"
        Init["Initialize score map<br/>rrf_k = top_k * 2"]
        Loop["For each result list"]
        CalcScore["score += (1 / (rrf_k + rank + 1)) * weight"]
        Sort["Sort by score descending"]
        TopK["Take top_k results"]
    end
    
    VectorIDs --> RRF
    KeywordIDs --> RRF
    RRF --> Init
    Init --> Loop
    Loop --> CalcScore
    CalcScore --> Sort
    Sort --> TopK
    TopK --> FinalIDs["Vec&lt;DocumentId&gt;"]
```

**Formula:**
```
For each document D in result list i at position rank:
    score[D] += (1 / (rrf_k + rank + 1)) * weight[i]

Where:
    rrf_k = top_k * 2  (typically 60 for top_k=30)
    weight[vector] = 1.125
    weight[keyword] = 1.0
```

The vector search is given slightly higher weight (1.125 vs 1.0) to favor semantic relevance over exact matches.

**Sources:** [src/rag/mod.rs:990-1013](), [src/rag/mod.rs:558-564]()

### Neural Reranking

When a reranker model is configured, the system uses a cross-encoder neural model to rescore candidate documents based on their relevance to the query.

```mermaid
graph TB
    VectorIDs["Vector Search IDs"]
    KeywordIDs["Keyword Search IDs"]
    
    Union["Union of IDs<br/>IndexSet&lt;DocumentId&gt;"]
    
    Retrieve["Retrieve full documents<br/>from RagData"]
    
    PrepareData["RerankData::new()<br/>query, documents, top_k"]
    
    Client["Reranker Client<br/>init_client()"]
    
    Rerank["client.rerank()"]
    
    Results["Vec&lt;RerankResult&gt;<br/>index, score"]
    
    Extract["Map indices to DocumentIds<br/>take top_k"]
    
    FinalIDs["Vec&lt;DocumentId&gt;"]
    
    VectorIDs --> Union
    KeywordIDs --> Union
    Union --> Retrieve
    Retrieve --> PrepareData
    PrepareData --> Client
    Client --> Rerank
    Rerank --> Results
    Results --> Extract
    Extract --> FinalIDs
```

**Process:**

1. **Candidate Collection**: Union the document IDs from vector and keyword search (preserves uniqueness via `IndexSet`)
2. **Document Retrieval**: Fetch full text content for all candidate documents from `RagData`
3. **Reranking**: Send query and all candidate documents to the reranker model
4. **Selection**: Take the top-k documents with highest reranker scores

This approach evaluates all candidates from both search methods but may retrieve more than 2*top_k documents initially. The reranker model performs query-document cross-attention to generate more accurate relevance scores.

**Sources:** [src/rag/mod.rs:530-556]()

## Parallel Execution

The hybrid search executes both vector and keyword searches concurrently using Tokio's `join!` macro, minimizing total latency:

```rust
let (vector_search_results, keyword_search_results) = tokio::join!(
    self.vector_search(query, top_k, 0.0),
    self.keyword_search(query, top_k, 0.0),
);
```

This parallelization is safe because:
- Both searches are read-only operations
- The HNSW and BM25 indexes are immutable during search
- Each search operates on different index structures (`self.hnsw` vs `self.bm25`)

**Sources:** [src/rag/mod.rs:515-518]()

## Configuration Parameters

The hybrid search behavior is controlled by several configuration parameters stored in `RagData`:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `top_k` | `usize` | Number of final results to return | Set during RAG initialization |
| `reranker_model` | `Option<String>` | Model ID for neural reranking | `None` (uses RRF) |
| `chunk_size` | `usize` | Size of document chunks (affects query chunking) | Model-dependent |
| `chunk_overlap` | `usize` | Overlap between chunks | `chunk_size / 20` |

These can be modified at runtime:
- `Rag::set_reranker_model()` - Enable/disable reranking
- `Rag::set_top_k()` - Adjust number of results

**Sources:** [src/rag/mod.rs:231-240](), [src/rag/mod.rs:198-200]()

## Integration with RAG Workflow

The hybrid search is invoked through the public `Rag::search` method, which adds a spinner and abort signal handling:

```mermaid
graph LR
    Input["Input::from_files_with_spinner()"]
    UseEmbed{"use_embeddings<br/>flag?"}
    RagSearch["Rag::search()"]
    Abortable["abortable_run_with_spinner()"]
    HybridSearch["hybird_search()"]
    Results["(embeddings_text, document_ids)"]
    PatchInput["Patch Input with<br/>RAG context"]
    BuildMessages["build_messages()"]
    
    Input --> UseEmbed
    UseEmbed -->|Yes| RagSearch
    RagSearch --> Abortable
    Abortable --> HybridSearch
    HybridSearch --> Results
    Results --> PatchInput
    PatchInput --> BuildMessages
```

The search returns:
1. **embeddings_text**: Concatenated page content from all retrieved documents (joined with `\n\n`)
2. **document_ids**: List of `DocumentId` values for source tracking

The embeddings text is inserted into the LLM prompt as additional context, while the document IDs are stored for displaying sources to the user.

**Sources:** [src/rag/mod.rs:295-311]()

## Source Tracking

After each search, the system records which documents were retrieved using `Rag::set_last_sources()`. This enables users to inspect which documents contributed to the AI's response:

```mermaid
graph LR
    DocIDs["Vec&lt;DocumentId&gt;"]
    Split["DocumentId::split()<br/>(file_index, document_index)"]
    Lookup["RagData.files.get(file_index)"]
    Group["Group by file path<br/>IndexMap&lt;String, Vec&lt;String&gt;&gt;"]
    Format["Format as:<br/>path (doc_ids)"]
    Store["Store in last_sources<br/>RwLock&lt;Option&lt;String&gt;&gt;"]
    
    DocIDs --> Split
    Split --> Lookup
    Lookup --> Group
    Group --> Format
    Format --> Store
```

Example output:
```
/path/to/doc1.txt (0-2,0-5)
/path/to/doc2.txt (1-0,1-3,1-7)
```

This shows which file chunks (FileId-DocumentIndex) were retrieved.

**Sources:** [src/rag/mod.rs:206-229]()

## Index Rebuilding

Both indexes are rebuilt whenever documents are added or removed via `Rag::sync_documents()`. After computing new embeddings and updating `RagData`, the system rebuilds both indexes:

```rust
self.hnsw = self.data.build_hnsw();
self.bm25 = self.data.build_bm25();
```

This ensures search results always reflect the current document corpus. The rebuild is relatively fast because:
- HNSW uses `parallel_insert()` for concurrent index construction
- BM25 index construction is a single-threaded operation but optimized for English text

**Sources:** [src/rag/mod.rs:502-504]()

---

# Page: Rendering and Output System

# Rendering and Output System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/render/mod.rs](src/render/mod.rs)
- [src/render/stream.rs](src/render/stream.rs)

</details>



## Purpose and Scope

The Rendering and Output System is responsible for displaying AI-generated responses to the user in real-time. It implements a dual-path architecture that chooses between rich markdown rendering (with syntax highlighting and formatted output) for interactive terminals or simple raw text output for pipes and non-TTY contexts. This system handles streaming responses via an asynchronous producer-consumer pattern using unbounded channels.

For information about how clients generate streaming responses, see [LLM Client System](#7). For details on input processing that precedes rendering, see [Input Processing Pipeline](#6). For REPL-specific interaction handling, see [Interactive REPL Mode](#5.2).

## Architecture Overview

The rendering system sits at the end of the execution pipeline, consuming streaming events from AI provider clients and displaying them to stdout. It makes runtime decisions about rendering mode based on terminal detection and user configuration.

```mermaid
graph TB
    subgraph "Client Layer"
        ClientImpl["Client Implementation<br/>(OpenAI, Gemini, etc.)"]
        SseHandler["SseHandler<br/>Event Producer"]
        ChatStream["chat_completions_streaming"]
    end
    
    subgraph "Channel Communication"
        Channel["UnboundedChannel<br/>mpsc::unbounded_channel()"]
        Tx["Sender (tx)"]
        Rx["Receiver (rx)"]
        
        Channel --> Tx
        Channel --> Rx
    end
    
    subgraph "Rendering Dispatcher"
        RenderStream["render_stream()<br/>src/render/mod.rs:13"]
        TermDetect{"IS_STDOUT_TERMINAL<br/>&&<br/>config.highlight?"}
    end
    
    subgraph "Markdown Path"
        EnableRaw["enable_raw_mode()<br/>crossterm"]
        MarkdownRender["MarkdownRender<br/>src/render/markdown.rs"]
        MarkdownStream["markdown_stream()<br/>src/render/stream.rs:17"]
        TermControl["Terminal Control<br/>cursor, scroll, clear"]
        DisableRaw["disable_raw_mode()"]
        
        EnableRaw --> MarkdownStream
        MarkdownStream --> MarkdownRender
        MarkdownStream --> TermControl
        MarkdownStream --> DisableRaw
    end
    
    subgraph "Raw Path"
        RawStream["raw_stream()<br/>src/render/stream.rs:35"]
        StdoutFlush["print! + stdout.flush()"]
        
        RawStream --> StdoutFlush
    end
    
    subgraph "Event Types"
        SseEvent["SseEvent enum"]
        TextEvent["SseEvent::Text(String)"]
        DoneEvent["SseEvent::Done"]
        
        SseEvent --> TextEvent
        SseEvent --> DoneEvent
    end
    
    ClientImpl --> ChatStream
    ChatStream --> SseHandler
    SseHandler --> Tx
    Tx --> Channel
    Channel --> Rx
    Rx --> RenderStream
    
    RenderStream --> TermDetect
    TermDetect -->|"Yes"| MarkdownStream
    TermDetect -->|"No"| RawStream
    
    SseEvent -.->|"flows through"| Channel
    
    AbortSignal["AbortSignal"] -.->|"cancellation"| RenderStream
    AbortSignal -.->|"cancellation"| MarkdownStream
    AbortSignal -.->|"cancellation"| RawStream
```

**Sources:** [src/render/mod.rs:13-26](), [src/render/stream.rs:17-65](), [src/client/common.rs:441-475]()

## Streaming Response Pipeline

The system uses Tokio's unbounded MPSC channel for asynchronous communication between the event producer (`SseHandler`) and consumer (`render_stream`).

### Channel Setup and Event Flow

The `call_chat_completions_streaming` function orchestrates the streaming pipeline:

```mermaid
sequenceDiagram
    participant Client as Client Trait
    participant Handler as SseHandler
    participant Channel as UnboundedChannel
    participant Render as render_stream
    participant Terminal as stdout
    
    Client->>Channel: unbounded_channel()
    Channel-->>Client: (tx, rx)
    Client->>Handler: new(tx, abort_signal)
    
    par Concurrent Execution
        Client->>Handler: chat_completions_streaming()
        Handler->>Channel: tx.send(SseEvent::Text)
        Handler->>Channel: tx.send(SseEvent::Text)
        Handler->>Channel: tx.send(SseEvent::Done)
    and
        Client->>Render: render_stream(rx, config)
        loop Until Done
            Channel->>Render: rx.recv()
            Render->>Terminal: display text
        end
    end
    
    Note over Client: tokio::join! waits for both
    Client->>Handler: take() -> (text, tool_calls)
```

### SseEvent Enum

The channel transmits two event types:

| Event Type | Purpose | Handling |
|------------|---------|----------|
| `SseEvent::Text(String)` | Incremental text chunk from AI | Accumulate and render |
| `SseEvent::Done` | End of stream signal | Break rendering loop |

The producer (`SseHandler`) sends text events as they arrive from the API, then sends a single `Done` event to signal completion. The consumer (`render_stream`) receives these events and updates the display accordingly.

**Sources:** [src/client/common.rs:441-475](), [src/render/mod.rs:13-26]()

## Rendering Mode Detection

The `render_stream` function determines which rendering path to use based on two conditions:

```mermaid
graph LR
    Start["render_stream()"] --> Check{"*IS_STDOUT_TERMINAL<br/>&&<br/>config.read().highlight"}
    Check -->|"true"| Markdown["markdown_stream()<br/>Rich formatting"]
    Check -->|"false"| Raw["raw_stream()<br/>Plain text"]
    
    Markdown --> RenderOpts["config.read().render_options()"]
    RenderOpts --> MarkdownRender["MarkdownRender::init()"]
    
    subgraph "Conditions"
        IsTTY["IS_STDOUT_TERMINAL<br/>Static LazyLock<bool>"]
        Highlight["config.highlight<br/>User setting"]
    end
```

The `IS_STDOUT_TERMINAL` static variable detects whether stdout is connected to a terminal (vs. a pipe or file redirect). The `highlight` configuration option allows users to explicitly disable syntax highlighting.

**Use Cases:**

- **Markdown path**: Interactive terminal sessions where users want formatted output
- **Raw path**: Piped output (`aichat ... | less`), file redirection, or disabled highlighting

**Sources:** [src/render/mod.rs:18-24](), [src/utils/mod.rs (IS_STDOUT_TERMINAL)]()

## Markdown Rendering Implementation

The markdown rendering path provides rich terminal output with syntax highlighting, proper text wrapping, and cursor control.

### Terminal Raw Mode

Markdown rendering requires direct terminal control, achieved via `crossterm`'s raw mode:

```mermaid
graph TB
    Entry["markdown_stream() entry"] --> Enable["enable_raw_mode()"]
    Enable --> Inner["markdown_stream_inner()"]
    Inner --> Disable["disable_raw_mode()"]
    Disable --> Exit["Return result"]
    
    Inner -.->|"on error"| ErrPrint["println!()"]
    ErrPrint --> Disable
    
    subgraph "Raw Mode Effects"
        NoEcho["No automatic echo"]
        NoBuff["No line buffering"]
        DirectCtrl["Direct cursor control"]
    end
```

Raw mode disables line buffering and automatic echoing, allowing the program to control cursor positioning, scrolling, and clearing operations directly.

**Sources:** [src/render/stream.rs:17-33]()

### Buffer Management and Incremental Rendering

The core rendering loop maintains a text buffer and tracks screen rows:

```mermaid
graph TB
    Init["Initialize<br/>buffer = ''<br/>buffer_rows = 1"] --> Loop["Event loop"]
    
    Loop --> Gather["gather_events(rx)<br/>Collect up to 50ms"]
    Gather --> Process["Process events"]
    
    Process --> TextEvt{"Event type?"}
    TextEvt -->|"Text"| TabReplace["Replace tabs with spaces"]
    TabReplace --> CursorPos["Get cursor position<br/>cursor::position()"]
    CursorPos --> KittyFix["Fix Kitty terminal<br/>duplicate line bug"]
    KittyFix --> Scroll["Calculate scroll amount"]
    Scroll --> Clear["Clear from cursor down<br/>terminal::Clear()"]
    
    Clear --> Newline{"Contains newline?"}
    Newline -->|"Yes"| Split["Split buffer+text<br/>split_line_tail()"]
    Split --> RenderFull["render.render(head)"]
    RenderFull --> PrintBlock["print_block()"]
    PrintBlock --> UpdateBuf["buffer = tail"]
    
    Newline -->|"No"| Append["buffer += text"]
    
    UpdateBuf --> RenderLine["render.render_line(buffer)"]
    Append --> RenderLine
    RenderLine --> Output["Queue and flush output"]
    Output --> CalcRows["Calculate buffer_rows<br/>need_rows()"]
    CalcRows --> Loop
    
    TextEvt -->|"Done"| Break["Break loop"]
    Break --> Return["Return Ok()"]
```

**Key Functions:**

- **`gather_events`** [src/render/stream.rs:165-190](): Batches events received within 50ms to reduce terminal update frequency
- **`split_line_tail`** [src/render/stream.rs:206-212](): Separates complete lines from partial trailing text
- **`print_block`** [src/render/stream.rs:192-204](): Outputs multi-line text with proper cursor positioning
- **`need_rows`** [src/render/stream.rs:214-217](): Calculates how many terminal rows the text occupies

### Terminal Control Operations

The markdown renderer uses `crossterm` commands for precise terminal manipulation:

| Operation | Crossterm Command | Purpose |
|-----------|------------------|---------|
| Move cursor | `cursor::MoveTo(col, row)` | Position cursor before writing |
| Scroll up | `terminal::ScrollUp(n)` | Make room for new content |
| Clear screen | `terminal::Clear(ClearType::FromCursorDown)` | Remove old rendered content |
| Print text | `style::Print(text)` | Output text with formatting |
| Move left | `cursor::MoveLeft(columns)` | Return to line start |

These operations are queued via `queue!` macro and executed together with `writer.flush()` to minimize terminal updates.

**Sources:** [src/render/stream.rs:67-163]()

### Syntax Highlighting via MarkdownRender

The `MarkdownRender` struct (from `src/render/markdown.rs`) provides syntax highlighting:

```mermaid
graph LR
    Init["MarkdownRender::init(options)"] --> RenderLine["render_line(text)"]
    Init --> RenderFull["render(text)"]
    
    RenderLine --> Partial["Partial markdown<br/>for incomplete buffer"]
    RenderFull --> Complete["Complete markdown<br/>for finished lines"]
    
    subgraph "RenderOptions"
        Theme["theme: String"]
        Wrap["wrap: Option<String>"]
        WrapWidth["wrap_width: Option<u16>"]
    end
    
    Theme -.-> Init
    Wrap -.-> Init
    WrapWidth -.-> Init
```

The `render_options()` method in `GlobalConfig` constructs `RenderOptions` from user configuration, controlling theme selection and text wrapping behavior.

**Sources:** [src/render/markdown.rs](), [src/render/mod.rs:4]()

## Raw Rendering Implementation

Raw rendering provides a simpler, synchronous output path suitable for non-interactive contexts:

```mermaid
graph TB
    Entry["raw_stream(rx, abort)"] --> Spinner["spawn_spinner('Generating')"]
    Spinner --> Loop["Event loop"]
    
    Loop --> Abort{"abort_signal.aborted()?"}
    Abort -->|"Yes"| Break["Break loop"]
    
    Abort -->|"No"| Recv["rx.recv().await"]
    Recv --> StopSpinner{"First event?"}
    StopSpinner -->|"Yes"| Stop["spinner.stop()"]
    Stop --> Match["Match event"]
    StopSpinner -->|"No"| Match
    
    Match --> TextCase{"Event type?"}
    TextCase -->|"Text"| Print["print!(text)<br/>stdout().flush()"]
    TextCase -->|"Done"| Break
    
    Print --> Loop
    Break --> CleanSpinner["Stop spinner if still active"]
    CleanSpinner --> Return["Ok()"]
```

**Characteristics:**

- **No terminal control**: Just `print!` macro and `stdout().flush()`
- **Spinner management**: Shows "Generating" spinner until first text arrives
- **Abort handling**: Checks abort signal on each loop iteration
- **Synchronous**: Each text chunk is immediately flushed to stdout

**Sources:** [src/render/stream.rs:35-65]()

## Integration with Client System

The client system integrates rendering via two main functions:

### Non-Streaming: call_chat_completions

For non-streaming requests, text is rendered after completion:

```mermaid
graph LR
    Call["call_chat_completions()"] --> Spinner["abortable_run_with_spinner"]
    Spinner --> Client["client.chat_completions()"]
    Client --> Extract{"extract_code?"}
    Extract -->|"Yes"| ExtractBlock["extract_code_block()"]
    Extract -->|"No"| Print{"print?"}
    ExtractBlock --> Print
    Print -->|"Yes"| Markdown["config.print_markdown()"]
    Print -->|"No"| Return["Return (text, tool_results)"]
    Markdown --> Return
```

The `print_markdown` method (in `GlobalConfig`) uses `MarkdownRender` to display the complete response with syntax highlighting.

**Sources:** [src/client/common.rs:406-439]()

### Streaming: call_chat_completions_streaming

For streaming requests, rendering happens concurrently with response generation:

```mermaid
graph TB
    Entry["call_chat_completions_streaming"] --> Channel["unbounded_channel()"]
    Channel --> Handler["SseHandler::new(tx, abort)"]
    
    Handler --> Join["tokio::join!"]
    
    subgraph "Concurrent Tasks"
        SendTask["client.chat_completions_streaming<br/>(input, handler)"]
        RenderTask["render_stream<br/>(rx, config, abort)"]
    end
    
    Join --> SendTask
    Join --> RenderTask
    
    SendTask --> Check{"handler.abort().aborted()?"}
    RenderTask --> Check
    
    Check -->|"Yes"| Aborted["bail!('Aborted.')"]
    Check -->|"No"| CheckErr{"render_ret?"}
    CheckErr -->|"Err"| PropErr["Propagate error"]
    CheckErr -->|"Ok"| Take["handler.take()"]
    Take --> Eval["eval_tool_calls()"]
    Eval --> FinalCheck{"!text.is_empty() &&<br/>!text.ends_with('\\n')?"}
    FinalCheck -->|"Yes"| Newline["println!()"]
    FinalCheck -->|"No"| Return["Ok((text, tool_results))"]
    Newline --> Return
```

**Key Points:**

- `tokio::join!` runs both tasks concurrently, waiting for both to complete
- `handler.abort()` provides a shared abort signal that cancels both tasks
- `handler.take()` retrieves accumulated text and tool calls after streaming completes
- Ensures output ends with newline if needed

**Sources:** [src/client/common.rs:441-475]()

## Error Rendering

The `render_error` function provides consistent error formatting across the application:

```mermaid
graph LR
    Error["anyhow::Error"] --> Pretty["pretty_error(err)<br/>Format with context chain"]
    Pretty --> Style["error_text(text)<br/>Apply red styling"]
    Style --> Print["eprintln!(formatted)"]
```

This function:
1. Uses `pretty_error` to format the error with its full context chain
2. Applies red text styling via `error_text`
3. Outputs to stderr via `eprintln!`

**Sources:** [src/render/mod.rs:28-30](), [src/utils/mod.rs (pretty_error, error_text)]()

## Code Extraction Feature

After rendering, the system optionally extracts code blocks for shell execution mode:

```mermaid
graph TB
    Output["Rendered text output"] --> Check{"extract_code flag?"}
    Check -->|"No"| Return["Return full text"]
    Check -->|"Yes"| Strip["strip_think_tag(text)<br/>Remove thinking tags"]
    Strip --> Extract["extract_code_block(text)"]
    Extract --> First["Find first code block<br/>by language priority"]
    First --> Return2["Return extracted code"]
    
    subgraph "Priority Order"
        Detect["1. Detected language"]
        Shell["2. Shell script"]
        Any["3. Any code block"]
        Fallback["4. Full text"]
    end
```

The `extract_code_block` function searches for code blocks in priority order:
1. Code block matching the detected language (e.g., `bash` for shell mode)
2. Any shell script block (`bash`, `sh`, `zsh`)
3. First code block of any language
4. Falls back to full text if no code blocks found

This feature enables shell execution mode where code responses are directly executable.

**Sources:** [src/client/common.rs:428-430](), [src/utils/mod.rs (extract_code_block)]()

## Abort Signal Handling

All rendering paths support cancellation via `AbortSignal`:

```mermaid
graph TB
    Signal["AbortSignal"] --> Check1["markdown_stream<br/>checks in loop"]
    Signal --> Check2["raw_stream<br/>checks in loop"]
    Signal --> Check3["tokio::select!<br/>in streaming client"]
    
    subgraph "Abort Sources"
        CtrlC["Ctrl+C signal"]
        Timeout["Timeout"]
        UserCmd["User command"]
    end
    
    CtrlC --> Signal
    Timeout --> Signal
    UserCmd --> Signal
    
    Check1 --> Stop1["Break loop"]
    Check2 --> Stop2["Break loop"]
    Check3 --> Stop3["handler.done()"]
    
    Stop1 --> Clean["Cleanup resources"]
    Stop2 --> Clean
    Stop3 --> Clean
```

The abort signal is checked:
- In the main event loops via `abort_signal.aborted()`
- In `gather_events` via `poll_abort_signal`
- In `tokio::select!` blocks via `wait_abort_signal`

When aborted, all tasks clean up gracefully, disable raw mode if active, and propagate the abortion status.

**Sources:** [src/render/stream.rs:42-44](), [src/render/stream.rs:81-83](), [src/render/stream.rs:154-156](), [src/client/common.rs:87-105]()

## Performance Optimizations

### Event Batching

The `gather_events` function batches events received within a 50ms window:

```mermaid
graph LR
    Start["gather_events(rx)"] --> Select["tokio::select!"]
    
    subgraph "Race Conditions"
        Recv["rx.recv() loop<br/>Collect all available"]
        Timeout["sleep(50ms)"]
    end
    
    Select --> Recv
    Select --> Timeout
    
    Recv --> Batch["Combine text events"]
    Timeout --> Batch
    Batch --> Return["Vec<SseEvent>"]
```

This reduces terminal update frequency, preventing flicker and improving perceived performance.

**Sources:** [src/render/stream.rs:165-190]()

### Terminal Size Caching

The markdown renderer caches terminal column count:

```rust
let columns = terminal::size()?.0;
```

This value is retrieved once per rendering session rather than on every text chunk, reducing system calls.

**Sources:** [src/render/stream.rs:76]()

### Buffer Row Tracking

Instead of recalculating cursor position after every update, the system maintains `buffer_rows` to track how many terminal rows the current buffer occupies. This enables efficient scrolling calculations.

**Sources:** [src/render/stream.rs:74](), [src/render/stream.rs:214-217]()

---

# Page: Streaming Response Architecture

# Streaming Response Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/render/mod.rs](src/render/mod.rs)
- [src/render/stream.rs](src/render/stream.rs)

</details>



## Purpose and Scope

This document explains the streaming response architecture that enables real-time display of AI-generated text in aichat. This covers the channel-based producer-consumer pattern, `SseHandler` event production, concurrent execution model, and the dual rendering paths (markdown/raw) for streaming output.

For information about how non-streaming responses are handled, see [LLM Client System](#7). For details on markdown rendering implementation, see [Markdown vs Raw Rendering](#10.2).

---

## Overview

The streaming architecture implements a **producer-consumer pattern** using Tokio's unbounded channels to separate event production (AI API responses) from event consumption (terminal rendering). This design allows the system to:

1. Stream AI responses token-by-token as they arrive from the API
2. Render responses in real-time without blocking
3. Support graceful cancellation via `AbortSignal`
4. Adapt rendering based on terminal capabilities

```mermaid
graph TB
    subgraph "Producer Side"
        ClientStream["chat_completions_streaming<br/>(Client trait method)"]
        SseHandler["SseHandler<br/>Event Producer"]
        Channel["UnboundedChannel&lt;SseEvent&gt;<br/>tokio::sync::mpsc"]
    end
    
    subgraph "Consumer Side"
        RenderStream["render_stream<br/>Event Consumer"]
        TermDetect{"Terminal<br/>Detection"}
        MarkdownRender["markdown_stream"]
        RawRender["raw_stream"]
    end
    
    subgraph "Coordination"
        TokioJoin["tokio::join!<br/>Concurrent Execution"]
        AbortSignal["AbortSignal<br/>Cancellation"]
    end
    
    ClientStream --> SseHandler
    SseHandler -->|"tx.send(event)"| Channel
    Channel -->|"rx.recv()"| RenderStream
    RenderStream --> TermDetect
    TermDetect -->|"Terminal + Highlight"| MarkdownRender
    TermDetect -->|"Pipe/File"| RawRender
    
    TokioJoin -.->|"Spawns"| ClientStream
    TokioJoin -.->|"Spawns"| RenderStream
    AbortSignal -.->|"Monitors"| ClientStream
    AbortSignal -.->|"Monitors"| RenderStream
```

**Sources:** [src/client/common.rs:80-106](), [src/client/common.rs:441-475](), [src/render/mod.rs:13-26]()

---

## Channel-Based Communication

The system uses **Tokio's unbounded channel** to decouple event production from consumption. This is a multi-producer, single-consumer (MPSC) channel that allows the `SseHandler` to send events without blocking, regardless of rendering speed.

### Channel Creation

```rust
// In call_chat_completions_streaming
let (tx, rx) = unbounded_channel();
let mut handler = SseHandler::new(tx, abort_signal.clone());
```

The channel is created in [src/client/common.rs:446-447]() and consists of:
- **`tx` (sender)**: Passed to `SseHandler` for event production
- **`rx` (receiver)**: Passed to `render_stream` for event consumption

### Unbounded vs Bounded

The system uses an **unbounded channel** because:
1. AI responses are naturally rate-limited by network speed
2. Rendering is typically fast enough to keep up
3. Backpressure would add complexity without significant benefit
4. Memory overhead is minimal for text streams

**Sources:** [src/client/common.rs:21](), [src/client/common.rs:446-447]()

---

## SseHandler: Event Production

`SseHandler` is the producer that converts Server-Sent Events (SSE) from the AI API into `SseEvent` enum instances sent through the channel.

```mermaid
graph LR
    subgraph "SseHandler Lifecycle"
        Creation["SseHandler::new<br/>(tx, abort_signal)"]
        TextEmit["handler.text(chunk)"]
        Done["handler.done()"]
        Take["handler.take()"]
    end
    
    subgraph "Internal State"
        TextBuffer["text: String"]
        ToolCalls["tool_calls: Vec&lt;ToolCall&gt;"]
        Sender["tx: UnboundedSender"]
        Abort["abort: AbortSignal"]
    end
    
    Creation --> TextEmit
    TextEmit --> Done
    Done --> Take
    
    TextEmit -.->|"Accumulates"| TextBuffer
    TextEmit -.->|"Sends"| Sender
    Done -.->|"Signals"| Sender
```

### SseEvent Types

The system defines two event types:

| Event Type | Purpose | Sent When |
|------------|---------|-----------|
| `SseEvent::Text(String)` | Incremental text chunk | Each token/chunk arrives from API |
| `SseEvent::Done` | Stream completion | API finishes or error occurs |

### Handler Methods

The `SseHandler` provides these key methods (conceptually, based on usage):

1. **`text(&mut self, chunk: &str)`** - [src/client/common.rs:91]()
   - Accumulates chunk in internal buffer
   - Sends `SseEvent::Text` through channel
   - Non-blocking operation

2. **`done(&mut self)`** - [src/client/common.rs:98]()
   - Sends `SseEvent::Done` to signal completion
   - Called automatically when streaming finishes

3. **`abort(&self) -> AbortSignal`** - [src/client/common.rs:85]()
   - Returns abort signal for cancellation checks

4. **`take(self) -> (String, Vec<ToolCall>)`** - [src/client/common.rs:460]()
   - Consumes handler to extract accumulated text and tool calls

**Sources:** [src/client/common.rs:80-106](), [src/client/common.rs:441-475]()

---

## Concurrent Execution Model

The streaming architecture uses **`tokio::join!`** to execute API streaming and rendering concurrently. This ensures both tasks run simultaneously without blocking each other.

```mermaid
graph TB
    subgraph "call_chat_completions_streaming"
        Entry["Entry Point"]
        CreateChannel["Create unbounded_channel"]
        CreateHandler["Create SseHandler"]
        Join["tokio::join!"]
        CheckAbort["Check if Aborted"]
        ProcessResult["Process Results"]
        Return["Return (text, tool_calls)"]
    end
    
    subgraph "Concurrent Tasks"
        SendTask["client.chat_completions_streaming<br/>(input, handler)"]
        RenderTask["render_stream<br/>(rx, config, abort_signal)"]
    end
    
    Entry --> CreateChannel
    CreateChannel --> CreateHandler
    CreateHandler --> Join
    Join -.->|"Spawns"| SendTask
    Join -.->|"Spawns"| RenderTask
    Join -->|"Awaits Both"| CheckAbort
    CheckAbort --> ProcessResult
    ProcessResult --> Return
```

### Implementation Pattern

```rust
// From call_chat_completions_streaming
let (send_ret, render_ret) = tokio::join!(
    client.chat_completions_streaming(input, &mut handler),
    render_stream(rx, client.global_config(), abort_signal.clone()),
);
```

This pattern at [src/client/common.rs:449-452]() ensures:

1. **Parallel Execution**: Both tasks run concurrently
2. **Synchronized Completion**: `join!` waits for both to finish
3. **Independent Results**: Each task returns its own result
4. **Error Isolation**: Errors from one task don't immediately cancel the other

### Result Handling

After concurrent execution completes:

```rust
if handler.abort().aborted() {
    bail!("Aborted.");
}

render_ret?;  // Check rendering errors

let (text, tool_calls) = handler.take();
match send_ret {
    Ok(_) => Ok((text, eval_tool_calls(...))),
    Err(err) => Err(err)
}
```

The sequence at [src/client/common.rs:454-474]():
1. Check abort signal first
2. Propagate rendering errors
3. Extract accumulated text and tool calls from handler
4. Evaluate tool calls if API call succeeded
5. Return combined result

**Sources:** [src/client/common.rs:441-475]()

---

## Event Flow and Client Integration

The streaming flow integrates with the `Client` trait's `chat_completions_streaming` method, which coordinates with the abort signal.

### Client Trait Method

```mermaid
graph TB
    subgraph "chat_completions_streaming Method"
        Entry["chat_completions_streaming<br/>(input, handler)"]
        GetAbort["abort_signal = handler.abort()"]
        TokioSelect["tokio::select!"]
        DryRun{"Dry Run<br/>Mode?"}
        BuildClient["build_client()"]
        PrepareData["prepare_completion_data"]
        StreamInner["chat_completions_streaming_inner"]
        WaitAbort["wait_abort_signal"]
        HandlerDone["handler.done()"]
        Return["Return Result"]
    end
    
    Entry --> GetAbort
    GetAbort --> TokioSelect
    TokioSelect -.->|"Branch 1"| DryRun
    TokioSelect -.->|"Branch 2"| WaitAbort
    DryRun -->|"Yes"| EchoText["Echo Messages"]
    DryRun -->|"No"| BuildClient
    EchoText --> HandlerDone
    BuildClient --> PrepareData
    PrepareData --> StreamInner
    StreamInner --> HandlerDone
    WaitAbort --> HandlerDone
    HandlerDone --> Return
```

### Abort Signal Pattern

The implementation at [src/client/common.rs:80-106]() uses `tokio::select!` to race two futures:

1. **Streaming Future**: Executes the actual API call
2. **Abort Future**: Waits for cancellation signal

Whichever completes first determines the outcome. Critically, `handler.done()` is called in both branches to ensure the rendering side receives completion notification.

### Dry Run Mode

When `dry_run` is enabled [src/client/common.rs:89-92]():
- Echoes input messages without API call
- Sends text directly through handler
- Useful for testing without consuming API credits

**Sources:** [src/client/common.rs:80-106]()

---

## Rendering Path Selection

The `render_stream` function determines which rendering path to use based on terminal capabilities and configuration.

```mermaid
graph TB
    Entry["render_stream<br/>(rx, config, abort_signal)"]
    Check{"IS_STDOUT_TERMINAL<br/>&&<br/>config.highlight?"}
    CreateRender["Create MarkdownRender<br/>with render_options"]
    MarkdownPath["markdown_stream<br/>(rx, render, abort_signal)"]
    RawPath["raw_stream<br/>(rx, abort_signal)"]
    Result["Result&lt;()&gt;"]
    
    Entry --> Check
    Check -->|"True"| CreateRender
    Check -->|"False"| RawPath
    CreateRender --> MarkdownPath
    MarkdownPath --> Result
    RawPath --> Result
```

### Selection Criteria

The decision logic at [src/render/mod.rs:18-24]():

| Condition | Result | Use Case |
|-----------|--------|----------|
| `IS_STDOUT_TERMINAL && config.highlight` | Markdown rendering | Interactive terminal sessions |
| Otherwise | Raw rendering | Piped output, file redirection, no highlighting |

### Path Characteristics

**Markdown Path** [src/render/stream.rs:17-33]():
- Enables raw terminal mode for cursor control
- Renders with syntax highlighting
- Requires terminal capabilities (cursor positioning, clearing)
- More complex but provides rich user experience

**Raw Path** [src/render/stream.rs:35-65]():
- Simple `print!` to stdout
- No terminal manipulation
- Compatible with pipes and file redirection
- Minimal overhead

**Sources:** [src/render/mod.rs:13-26](), [src/render/stream.rs:17-65]()

---

## Raw Stream Implementation

The raw streaming path provides minimal overhead for non-interactive output scenarios.

```mermaid
graph TB
    Entry["raw_stream<br/>(rx, abort_signal)"]
    CreateSpinner["spawn_spinner<br/>('Generating')"]
    Loop["Loop"]
    CheckAbort{"Aborted?"}
    RecvEvent["rx.recv().await"]
    StopSpinner["Stop Spinner"]
    EventType{"Event Type?"}
    PrintText["print!(text)<br/>stdout().flush()"]
    Break["Break Loop"]
    StopFinal["Stop Spinner (if exists)"]
    Return["Ok(())"]
    
    Entry --> CreateSpinner
    CreateSpinner --> Loop
    Loop --> CheckAbort
    CheckAbort -->|"Yes"| Break
    CheckAbort -->|"No"| RecvEvent
    RecvEvent --> StopSpinner
    StopSpinner --> EventType
    EventType -->|"SseEvent::Text"| PrintText
    EventType -->|"SseEvent::Done"| Break
    PrintText --> Loop
    Break --> StopFinal
    StopFinal --> Return
```

### Implementation Details

The raw stream at [src/render/stream.rs:35-65]():

1. **Spinner Management**: Shows "Generating" spinner until first event arrives [src/render/stream.rs:39]()
2. **Event Reception**: Blocks on `rx.recv().await` for next event [src/render/stream.rs:45]()
3. **Text Output**: Directly prints text chunks with immediate flush [src/render/stream.rs:51-54]()
4. **Completion**: Breaks on `SseEvent::Done` [src/render/stream.rs:55-57]()
5. **Abort Handling**: Checks abort signal each iteration [src/render/stream.rs:42-44]()

### Key Characteristics

- **No Terminal Control**: Uses standard `print!` macro, no cursor manipulation
- **Immediate Output**: Each chunk is flushed immediately for real-time display
- **Simplicity**: Minimal logic, suitable for pipes and redirects
- **Spinner Feedback**: Provides user feedback while waiting for first response

**Sources:** [src/render/stream.rs:35-65]()

---

## Markdown Stream Implementation

The markdown streaming path provides rich formatting with syntax highlighting for interactive terminal sessions.

```mermaid
graph TB
    Entry["markdown_stream<br/>(rx, render, abort_signal)"]
    EnableRaw["enable_raw_mode()"]
    GetStdout["io::stdout()"]
    Inner["markdown_stream_inner<br/>(rx, render, abort_signal, stdout)"]
    DisableRaw["disable_raw_mode()"]
    CheckErr{"Error?"}
    PrintNewline["println!()"]
    Return["Return Result"]
    
    Entry --> EnableRaw
    EnableRaw --> GetStdout
    GetStdout --> Inner
    Inner --> DisableRaw
    DisableRaw --> CheckErr
    CheckErr -->|"Yes"| PrintNewline
    CheckErr -->|"No"| Return
    PrintNewline --> Return
```

### Raw Mode Control

The markdown stream wrapper at [src/render/stream.rs:17-33]():

1. **Enables Raw Mode** [src/render/stream.rs:22](): Allows direct terminal manipulation (cursor positioning, clearing)
2. **Calls Inner Logic**: Delegates to `markdown_stream_inner` for actual rendering
3. **Disables Raw Mode** [src/render/stream.rs:27](): Restores terminal to normal state
4. **Error Handling**: Prints newline if error occurred to maintain terminal state [src/render/stream.rs:29-31]()

### Inner Stream Processing

```mermaid
graph TB
    subgraph "markdown_stream_inner Loop"
        Init["Initialize buffer<br/>buffer_rows = 1"]
        GetColumns["terminal::size()"]
        CreateSpinner["spawn_spinner"]
        Loop["Loop Start"]
        CheckAbort{"Aborted?"}
        GatherEvents["gather_events(rx)"]
        StopSpinner["Stop Spinner"]
        ProcessEvents["Process Events"]
        PollAbort["poll_abort_signal"]
        LoopBack["Continue Loop"]
    end
    
    Init --> GetColumns
    GetColumns --> CreateSpinner
    CreateSpinner --> Loop
    Loop --> CheckAbort
    CheckAbort -->|"Yes"| Exit["Exit Loop"]
    CheckAbort -->|"No"| GatherEvents
    GatherEvents --> StopSpinner
    StopSpinner --> ProcessEvents
    ProcessEvents --> PollAbort
    PollAbort --> LoopBack
    LoopBack --> Loop
```

### Event Batching

The `gather_events` function at [src/render/stream.rs:165-190]() implements **event batching** to reduce rendering overhead:

```rust
tokio::select! {
    _ = async {
        while let Some(reply_event) = rx.recv().await {
            match reply_event {
                SseEvent::Text(v) => texts.push(v),
                SseEvent::Done => { done = true; break; }
            }
        }
    } => {}
    _ = tokio::time::sleep(Duration::from_millis(50)) => {}
};
```

This pattern:
- Collects multiple `Text` events within 50ms window
- Concatenates them into single event
- Reduces terminal redraws for high-frequency updates
- Maintains responsiveness with timeout

### Buffer Management

The core rendering logic at [src/render/stream.rs:67-163]() maintains:

| State Variable | Purpose |
|----------------|---------|
| `buffer: String` | Accumulates text for incomplete markdown elements |
| `buffer_rows: u16` | Tracks number of terminal rows occupied by current buffer |
| `columns: u16` | Terminal width for text wrapping calculations |

### Text Processing Flow

For each `SseEvent::Text` [src/render/stream.rs:90-147]():

1. **Tab Expansion**: Replaces tabs with 4 spaces [src/render/stream.rs:92]()
2. **Cursor Position**: Gets current cursor location with retry logic [src/render/stream.rs:94-101]()
3. **Kitty Terminal Fix**: Handles duplicate line issue [src/render/stream.rs:104-106]()
4. **Cursor Repositioning**: Moves cursor to render area start [src/render/stream.rs:108-117]()
5. **Clear Screen**: Clears from cursor down [src/render/stream.rs:120]()
6. **Newline Handling**: Renders complete lines vs incomplete buffer [src/render/stream.rs:122-130]()
7. **Line Rendering**: Renders current buffer line [src/render/stream.rs:132-144]()
8. **Flush**: Pushes output to terminal [src/render/stream.rs:146]()

**Sources:** [src/render/stream.rs:17-33](), [src/render/stream.rs:67-163](), [src/render/stream.rs:165-190]()

---

## Abort Signal Integration

The abort signal provides graceful cancellation throughout the streaming pipeline.

```mermaid
graph TB
    subgraph "Abort Signal Flow"
        Create["AbortSignal Creation<br/>(in caller)"]
        PassClient["Pass to<br/>chat_completions_streaming"]
        PassHandler["Clone to SseHandler"]
        PassRender["Clone to render_stream"]
    end
    
    subgraph "Monitoring Points"
        ClientCheck["wait_abort_signal<br/>(in tokio::select!)"]
        RenderCheck["abort_signal.aborted()<br/>(in render loop)"]
        HandlerCheck["handler.abort().aborted()<br/>(after join)"]
    end
    
    Create --> PassClient
    PassClient --> PassHandler
    PassClient --> PassRender
    
    PassHandler --> ClientCheck
    PassRender --> RenderCheck
    PassClient --> HandlerCheck
```

### Abort Points

The system checks for abort at multiple points:

1. **Client Streaming** [src/client/common.rs:87-104]():
   - `tokio::select!` races streaming against `wait_abort_signal`
   - Early termination if abort occurs

2. **Render Stream** [src/render/stream.rs:42]() and [src/render/stream.rs:81]():
   - Checks `abort_signal.aborted()` at loop start
   - Breaks loop if aborted

3. **Post-Execution** [src/client/common.rs:454-456]():
   - Verifies `handler.abort().aborted()` after `tokio::join!`
   - Returns error if aborted

### Abort Signal Properties

The `AbortSignal` (defined elsewhere in codebase):
- **Cloneable**: Can be shared across tasks
- **Non-blocking Check**: `aborted()` returns boolean immediately
- **Async Wait**: `wait_abort_signal()` returns future for `tokio::select!`

**Sources:** [src/client/common.rs:85-104](), [src/client/common.rs:454-456](), [src/render/stream.rs:42](), [src/render/stream.rs:81]()

---

## Error Handling and Propagation

Errors can occur in both streaming and rendering paths and are handled carefully to ensure proper cleanup.

```mermaid
graph TB
    subgraph "Error Sources"
        ClientErr["API Call Failure<br/>(network, auth, etc)"]
        RenderErr["Rendering Failure<br/>(terminal errors)"]
        AbortErr["User Abort"]
    end
    
    subgraph "Error Handling"
        Join["tokio::join! returns<br/>(send_ret, render_ret)"]
        CheckAbort["if handler.abort().aborted()"]
        CheckRender["render_ret?"]
        CheckSend["match send_ret"]
    end
    
    subgraph "Cleanup Actions"
        HandlerDone["handler.done()<br/>(in both select branches)"]
        DisableRaw["disable_raw_mode()<br/>(in markdown path)"]
        Newline["println!() if error<br/>(in markdown path)"]
    end
    
    ClientErr -.-> Join
    RenderErr -.-> Join
    AbortErr -.-> Join
    
    Join --> CheckAbort
    CheckAbort -->|"Aborted"| BailAbort["bail!('Aborted.')"]
    CheckAbort -->|"Not Aborted"| CheckRender
    CheckRender --> CheckSend
    CheckSend -->|"Ok"| Success["Return Result"]
    CheckSend -->|"Err"| Failure["Return Error"]
    
    ClientErr -.-> HandlerDone
    RenderErr -.-> DisableRaw
    RenderErr -.-> Newline
```

### Error Handling Sequence

The error handling at [src/client/common.rs:454-474]():

1. **Abort Check**: If aborted, immediately return abort error
2. **Render Error**: Propagate rendering errors with `render_ret?`
3. **API Error**: Check `send_ret` for API failures
4. **Text Extraction**: Even if API fails, extract accumulated text
5. **Newline Management**: Ensure proper newline for incomplete text

### Terminal State Restoration

In markdown rendering [src/render/stream.rs:17-33]():
- **Raw Mode Disabled**: Always executed via defer-like pattern
- **Error Newline**: Printed if error occurred [src/render/stream.rs:29-31]()
- **Proper Cleanup**: Prevents terminal corruption on error

### Partial Results

Even on error, the system attempts to preserve partial results:

```rust
let (text, tool_calls) = handler.take();
match send_ret {
    Ok(_) => { /* return success */ },
    Err(err) => {
        if !text.is_empty() { println!(); }
        Err(err)
    }
}
```

This ensures users see partial responses even if the stream is interrupted.

**Sources:** [src/client/common.rs:454-474](), [src/render/stream.rs:27-31]()

---

## Terminal Compatibility Considerations

The markdown rendering path includes several workarounds for terminal-specific issues.

### Kitty Terminal Fix

```rust
// Fix unexpected duplicate lines on kitty
if col == 0 && row > 0 && display_width(&buffer) == columns as usize {
    row -= 1;
}
```

This fix at [src/render/stream.rs:104-106]() addresses a specific issue where Kitty terminal duplicates lines when buffer width exactly matches column width.

### Cursor Position Retry

```rust
let mut attempts = 0;
let (col, mut row) = loop {
    match cursor::position() {
        Ok(pos) => break pos,
        Err(_) if attempts < 3 => attempts += 1,
        Err(e) => return Err(e.into()),
    }
};
```

The retry logic at [src/render/stream.rs:94-101]() handles transient failures in obtaining cursor position, which can occur in some terminal emulators.

### Column Width Calculations

The system uses `display_width` from the `textwrap` crate to correctly handle:
- Multi-byte UTF-8 characters
- Emoji and special symbols
- Wide characters (e.g., CJK)

This ensures proper wrapping and row calculations at [src/render/stream.rs:214-217]().

**Sources:** [src/render/stream.rs:94-106](), [src/render/stream.rs:214-217]()

---

# Page: Markdown vs Raw Rendering

# Markdown vs Raw Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/render/mod.rs](src/render/mod.rs)
- [src/render/stream.rs](src/render/stream.rs)

</details>



## Purpose and Scope

This document explains the dual-path rendering system that outputs streaming AI responses to the user. The system dynamically selects between **markdown rendering** (rich terminal formatting with syntax highlighting) and **raw rendering** (plain text output) based on terminal detection and user configuration.

For information about the streaming response architecture and how events flow from the API to the renderer, see [Streaming Response Architecture](#10.1). This page focuses specifically on the two rendering implementations and their behavioral differences.

## Rendering Mode Selection

The rendering mode is determined at the entry point in `render_stream`, which evaluates two conditions:

```
markdown_mode = IS_STDOUT_TERMINAL && config.highlight
```

**Decision Logic:**

| Condition | Result | Use Case |
|-----------|--------|----------|
| `IS_STDOUT_TERMINAL == true` AND `highlight == true` | Markdown rendering | Interactive terminal with formatting enabled |
| `IS_STDOUT_TERMINAL == false` OR `highlight == false` | Raw rendering | Piped output, redirected files, or formatting disabled |

The `IS_STDOUT_TERMINAL` global flag ([src/utils/mod.rs]()) detects whether stdout is connected to a terminal device. The `highlight` configuration option ([src/config/mod.rs]()) allows users to disable rich formatting even in interactive terminals.

Sources: [src/render/mod.rs:18-24]()

```mermaid
graph TB
    Entry["render_stream<br/>(rx, config, abort_signal)"]
    Check{{"IS_STDOUT_TERMINAL<br/>&&<br/>config.highlight"}}
    InitMD["MarkdownRender::init<br/>(render_options)"]
    MDStream["markdown_stream<br/>(rx, render, abort_signal)"]
    RawStream["raw_stream<br/>(rx, abort_signal)"]
    
    Entry --> Check
    Check -->|"true"| InitMD
    Check -->|"false"| RawStream
    InitMD --> MDStream
    
    style Check fill:#f9f9f9
    style MDStream fill:#e8f5e9
    style RawStream fill:#fff3e0
```

**Diagram: Rendering Mode Selection Decision Tree**

Sources: [src/render/mod.rs:13-26]()

## Raw Rendering Path

Raw rendering provides a simple, stateless output mechanism suitable for non-interactive contexts. The implementation in `raw_stream` follows a straightforward loop-print-flush pattern.

### Implementation Details

The raw renderer maintains minimal state:
- A `spinner` that displays "Generating" while waiting for the first event
- Direct writing to `stdout()` without buffering

**Event Handling:**

```mermaid
graph LR
    Recv["rx.recv().await"]
    CheckEvt{{"Event Type"}}
    StopSpin["spinner.stop()"]
    PrintText["print!(text)<br/>stdout().flush()"]
    Break["break loop"]
    
    Recv --> StopSpin
    StopSpin --> CheckEvt
    CheckEvt -->|"SseEvent::Text"| PrintText
    CheckEvt -->|"SseEvent::Done"| Break
    PrintText --> Recv
```

**Diagram: Raw Rendering Event Loop**

Sources: [src/render/stream.rs:35-65]()

### Characteristics

| Aspect | Behavior |
|--------|----------|
| Terminal Control | None - writes directly to stdout |
| Formatting | Plain text only, no syntax highlighting |
| Buffering | Minimal - flushes after each text event |
| Performance | Low overhead, suitable for piped output |
| Tab Handling | Tabs preserved as-is |
| Error Recovery | Simple - error terminates stream |

The spinner is stopped immediately when the first `SseEvent::Text` arrives, ensuring no interference with actual output. Each text chunk is printed and flushed immediately, making the output suitable for real-time piping to other commands or file redirection.

Sources: [src/render/stream.rs:35-65]()

## Markdown Rendering Path

Markdown rendering provides a rich, interactive experience with syntax highlighting, proper text layout, and terminal control. This mode is significantly more complex due to real-time cursor management and incremental rendering.

### Terminal Raw Mode

The markdown renderer operates in **raw terminal mode**, which provides direct control over terminal behavior:

```
enable_raw_mode()  →  markdown_stream_inner()  →  disable_raw_mode()
```

Raw mode ([src/render/stream.rs:22](), [src/render/stream.rs:27]()) disables input buffering and line discipline, allowing the application to:
- Control cursor positioning with `cursor::MoveTo`
- Clear screen regions with `terminal::Clear`
- Scroll content with `terminal::ScrollUp`
- Query cursor position with `cursor::position()`

The mode is wrapped in proper error handling - if rendering fails, raw mode is still disabled ([src/render/stream.rs:29-31]()).

Sources: [src/render/stream.rs:17-33]()

### Rendering Pipeline

The markdown rendering pipeline maintains state across streaming chunks:

```mermaid
graph TB
    Init["Initialize<br/>buffer = ''<br/>buffer_rows = 1<br/>columns = terminal_size"]
    Gather["gather_events(rx)<br/>Batch events for 50ms"]
    StopSpin["Stop spinner"]
    TabReplace["text.replace('\\t', '    ')"]
    GetPos["cursor::position()"]
    CalcScroll["Calculate scroll<br/>based on buffer_rows"]
    MoveCursor["queue!<br/>(cursor::MoveTo)"]
    ClearScreen["queue!<br/>(terminal::Clear)"]
    CheckNewline{{"text contains<br/>'\\n'"}}
    RenderFull["render.render(head)<br/>print_block()"]
    UpdateBuf["buffer = tail"]
    AppendBuf["buffer += text"]
    RenderLine["render.render_line<br/>(buffer)"]
    CalcRows["Calculate<br/>buffer_rows"]
    Flush["writer.flush()"]
    
    Init --> Gather
    Gather --> StopSpin
    StopSpin --> TabReplace
    TabReplace --> GetPos
    GetPos --> CalcScroll
    CalcScroll --> MoveCursor
    MoveCursor --> ClearScreen
    ClearScreen --> CheckNewline
    CheckNewline -->|"Yes"| RenderFull
    CheckNewline -->|"No"| AppendBuf
    RenderFull --> UpdateBuf
    UpdateBuf --> RenderLine
    AppendBuf --> RenderLine
    RenderLine --> CalcRows
    CalcRows --> Flush
    Flush --> Gather
    
    style RenderFull fill:#e8f5e9
    style RenderLine fill:#e8f5e9
```

**Diagram: Markdown Rendering Pipeline Flow**

Sources: [src/render/stream.rs:67-163]()

### Buffer Management

The renderer maintains a text buffer and tracks screen geometry:

| Variable | Type | Purpose |
|----------|------|---------|
| `buffer` | `String` | Accumulates incomplete lines |
| `buffer_rows` | `u16` | Number of terminal rows occupied by buffer |
| `columns` | `u16` | Terminal width from `terminal::size()` |

**Buffer Logic:**

1. **Text with newlines:** Render complete lines immediately via `render.render()`, keep tail in buffer
2. **Text without newlines:** Append to buffer, render as incomplete line via `render.render_line()`

The buffer strategy enables proper syntax highlighting - complete lines use full markdown rendering, while incomplete lines use optimized line rendering that handles partial syntax correctly.

Sources: [src/render/stream.rs:73-76](), [src/render/stream.rs:122-144]()

### Cursor and Scroll Management

The renderer performs complex cursor positioning to handle incremental updates:

**Position Calculation:**
```
1. Get current cursor position (col, row)
2. Adjust for display width edge case (Kitty terminal fix)
3. Calculate target position based on buffer_rows
4. Either MoveTo or ScrollUp based on available space
```

The Kitty terminal fix ([src/render/stream.rs:104-106]()) addresses a specific rendering issue where cursor position reporting is incorrect when text exactly fills terminal width.

**Scroll Logic:**

```mermaid
graph TB
    CheckSpace{{"row + 1 >=<br/>buffer_rows"}}
    MoveTo["cursor::MoveTo<br/>(0, row + 1 - buffer_rows)"]
    CalcScroll["scroll_rows =<br/>buffer_rows - row - 1"]
    ScrollUp["terminal::ScrollUp<br/>(scroll_rows)"]
    MoveTop["cursor::MoveTo(0, 0)"]
    
    CheckSpace -->|"Enough space"| MoveTo
    CheckSpace -->|"Need scrolling"| CalcScroll
    CalcScroll --> ScrollUp
    ScrollUp --> MoveTop
```

**Diagram: Cursor Positioning and Scroll Logic**

Sources: [src/render/stream.rs:95-117]()

### Event Batching

The `gather_events` function ([src/render/stream.rs:165-190]()) implements **50ms event batching** to reduce rendering overhead:

```
tokio::select! {
    _ = collect_all_pending_events() => {}
    _ = tokio::time::sleep(Duration::from_millis(50)) => {}
}
```

This batching:
- Collects all events available within 50ms
- Merges consecutive text events into a single string
- Reduces terminal control operations
- Maintains responsiveness (max 50ms latency)

When events arrive slower than 50ms apart, they're processed individually. When events arrive rapidly, they're batched for efficiency.

Sources: [src/render/stream.rs:165-190]()

### Tab Handling

Tabs are converted to 4 spaces before rendering ([src/render/stream.rs:92]()):

```
text = text.replace('\t', "    ");
```

This normalization is necessary because:
- Markdown syntax highlighting expects space-based indentation
- Tab width calculations in `display_width()` are unreliable
- Consistent spacing simplifies cursor position calculations

Sources: [src/render/stream.rs:92]()

## Rendering Comparison

### Functional Differences

| Feature | Raw Rendering | Markdown Rendering |
|---------|---------------|-------------------|
| **Syntax Highlighting** | None | Full markdown highlighting via `MarkdownRender` |
| **Terminal Control** | None - stdout only | Raw mode with cursor/scroll control |
| **Buffering Strategy** | None - immediate flush | Line-based buffering for proper highlighting |
| **Event Batching** | No batching | 50ms batching via `gather_events` |
| **Tab Handling** | Preserved | Converted to 4 spaces |
| **Screen Updates** | Append-only | Clear-and-rerender for each update |
| **Error Handling** | Simple termination | Raw mode cleanup guaranteed |
| **Performance** | Minimal overhead | Higher overhead for rich formatting |

### Code Paths

```mermaid
graph TB
    subgraph RawPath["Raw Rendering Path"]
        R1["raw_stream"]
        R2["rx.recv().await"]
        R3["print!(text)"]
        R4["stdout().flush()"]
        
        R1 --> R2
        R2 --> R3
        R3 --> R4
        R4 --> R2
    end
    
    subgraph MarkdownPath["Markdown Rendering Path"]
        M1["markdown_stream"]
        M2["enable_raw_mode()"]
        M3["markdown_stream_inner"]
        M4["gather_events"]
        M5["render.render() /<br/>render.render_line()"]
        M6["Terminal control:<br/>cursor, scroll, clear"]
        M7["writer.flush()"]
        M8["disable_raw_mode()"]
        
        M1 --> M2
        M2 --> M3
        M3 --> M4
        M4 --> M5
        M5 --> M6
        M6 --> M7
        M7 --> M4
        M3 --> M8
    end
    
    Entry["render_stream"] --> RawPath
    Entry --> MarkdownPath
```

**Diagram: Side-by-Side Rendering Path Comparison**

Sources: [src/render/stream.rs:17-218]()

### Use Case Selection

**Choose Raw Rendering when:**
- Output is piped to another command (`aichat "query" | grep "pattern"`)
- Output is redirected to a file (`aichat "query" > output.txt`)
- Syntax highlighting is unnecessary or undesired
- Minimal latency is required (no 50ms batching)
- Terminal control is unavailable (non-TTY environments)

**Choose Markdown Rendering when:**
- Interactive terminal session with user present
- Code snippets or formatted text expected in output
- Rich visual feedback desired
- Terminal supports ANSI escape sequences

The system automatically selects the appropriate mode, but users can force raw rendering by setting `highlight: false` in their configuration file.

Sources: [src/render/mod.rs:18-24]()

## Terminal State Cleanup

Both rendering paths properly handle abort signals and cleanup:

**Raw Rendering:**
- Stops spinner on early exit ([src/render/stream.rs:61-63]())
- No terminal state to restore

**Markdown Rendering:**
- Guarantees `disable_raw_mode()` via defer pattern ([src/render/stream.rs:27]())
- Prints newline on error to ensure clean terminal state ([src/render/stream.rs:29-31]())
- Stops spinner before exit ([src/render/stream.rs:159-161]())

The abort signal check is integrated throughout both loops, allowing graceful cancellation via Ctrl+C or other interrupt mechanisms.

Sources: [src/render/stream.rs:17-33](), [src/render/stream.rs:35-65](), [src/render/stream.rs:67-163]()

---

# Page: Macro System

# Macro System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/config/mod.rs](src/config/mod.rs)

</details>



The Macro System automates repetitive REPL command sequences through YAML-defined scripts with variable substitution. Macros execute in isolated `Config` contexts, preventing side effects on active session, role, RAG, or agent state.

Macros execute REPL commands documented in [Interactive REPL Mode](#5.2). For automation with tool access and document integration, see [AI Agents](#8).

---

## Overview and Storage

Macros are YAML files containing a sequence of REPL commands (`steps`) and optional variable definitions. Each macro executes in a cloned `Config` instance with cleared role/session/RAG/agent state.

**Macro Storage and Execution Pipeline**

```mermaid
graph TB
    subgraph Storage["File System Storage"]
        MacrosDir["Config::macros_dir()<br/>~/.config/aichat/macros/<br/>MACROS_DIR_NAME='macros'"]
        File1["translate.yaml"]
        File2["review.yaml"]
        MacrosDir --> File1
        MacrosDir --> File2
    end
    
    subgraph InMemory["In-Memory Representation"]
        MacroStruct["Macro struct"]
        Variables["variables: Vec&lt;MacroVariable&gt;"]
        Steps["steps: Vec&lt;String&gt;"]
        MacroStruct --> Variables
        MacroStruct --> Steps
    end
    
    subgraph Loading["Load & Parse"]
        LoadFunc["Config::load_macro(name)"]
        ReadYAML["read_to_string()"]
        Deserialize["serde_yaml::from_str()"]
        LoadFunc --> ReadYAML
        ReadYAML --> Deserialize
    end
    
    subgraph Execution["Execution"]
        Execute["macro_execute(config, name, args)"]
        Resolve["Macro::resolve_variables()"]
        Interpolate["Macro::interpolate_command()"]
        RunCmd["run_repl_command()"]
        Execute --> Resolve
        Resolve --> Interpolate
        Interpolate --> RunCmd
    end
    
    File1 --> LoadFunc
    Deserialize --> MacroStruct
    MacroStruct --> Execute
```

**Directory Location**

The macro directory path is determined by `Config::macros_dir()` at [src/config/mod.rs:322-327]():

- **Default**: `~/.config/aichat/macros/`
- **Environment Override**: `AICHAT_MACROS_DIR` environment variable
- **File Naming**: Each macro is stored as `<name>.yaml`

The directory name constant `MACROS_DIR_NAME` is defined at [src/config/mod.rs:54]().

Sources: [src/config/mod.rs:54](), [src/config/mod.rs:322-331](), [src/config/mod.rs:1581-1587](), [src/config/mod.rs:2460-2495]()

---

## Macro Structure

A macro consists of two main components defined in the `Macro` struct: variables (optional) and steps (required).

### Macro Struct Definition

```mermaid
classDiagram
    class Macro {
        +Vec~MacroVariable~ variables
        +Vec~String~ steps
        +resolve_variables(args) Result~IndexMap~
        +usage(name) String
        +interpolate_command(cmd, vars) String
    }
    
    class MacroVariable {
        +String name
        +bool rest
        +Option~String~ default
    }
    
    Macro "1" --> "*" MacroVariable : contains
```

The `Macro` struct is defined at [src/config/mod.rs:2497-2502]():

```rust
pub struct Macro {
    pub variables: Vec<MacroVariable>,  // default: []
    pub steps: Vec<String>,             // required
}
```

The `MacroVariable` struct at [src/config/mod.rs:2552-2558]():

```rust
pub struct MacroVariable {
    pub name: String,           // required
    pub rest: bool,             // default: false
    pub default: Option<String>, // optional
}
```

### YAML Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `variables` | Array | No | List of variable definitions with names, defaults, and rest flags |
| `steps` | Array | Yes | List of REPL commands to execute sequentially |

**Example Macro File:**

```yaml
variables:
  - name: target_lang
    default: "English"
  - name: text
    rest: true

steps:
  - ".prompt Translate the following text to {{target_lang}}"
  - "{{text}}"
```

Sources: [src/config/mod.rs:2497-2550]()

---

## Variable System

Variables enable macro parameterization through positional argument substitution. The `MacroVariable` struct at [src/config/mod.rs:2552-2558]() defines three fields: `name`, `default`, and `rest`.

### Variable Types: Required, Optional, and Rest Parameters

```mermaid
graph TD
    subgraph "MacroVariable Definition"
        VarName["name: String<br/>(identifier)"]
        VarDefault["default: Option&lt;String&gt;<br/>(makes variable optional)"]
        VarRest["rest: bool<br/>(last var consumes remaining)"]
    end
    
    subgraph "Variable Types"
        Required["Required Variable<br/>default = None"]
        Optional["Optional Variable<br/>default = Some(value)"]
        RestVar["Rest Variable<br/>rest = true<br/>(last position only)"]
    end
    
    subgraph "Argument Resolution"
        Args["User Args: ['French', 'Hello world']"]
        ResolveVars["Macro::resolve_variables()<br/>(line 2505)"]
        IndexMap["IndexMap&lt;String, String&gt;<br/>Resolved values"]
    end
    
    subgraph "Command Interpolation"
        Template["'Translate to {{target_lang}}: {{text}}'"]
        Interpolate["Macro::interpolate_command()<br/>(line 2543)"]
        Final["'Translate to French: Hello world'"]
    end
    
    VarName --> Required
    VarName --> Optional
    VarName --> RestVar
    VarDefault --> Optional
    VarRest --> RestVar
    
    Required --> ResolveVars
    Optional --> ResolveVars
    RestVar --> ResolveVars
    Args --> ResolveVars
    ResolveVars --> IndexMap
    
    IndexMap --> Interpolate
    Template --> Interpolate
    Interpolate --> Final
```

### Variable Resolution Algorithm

The `Macro::resolve_variables()` method at [src/config/mod.rs:2505-2524]() implements this algorithm:

```mermaid
flowchart TD
    Start["resolve_variables(args: &[String])"]
    Init["output = IndexMap::new()"]
    Loop["for (i, variable) in variables.iter().enumerate()"]
    
    CheckRest{"variable.rest &&<br/>i == last index?"}
    GetRest["value = args[i..].join(' ')"]
    GetPos["value = args[i]"]
    
    CheckDefault{"value found?"}
    UseDefault["value = variable.default"]
    
    CheckNone{"value is None?"}
    Error["bail!('Missing value for variable')"]
    Insert["output.insert(name, value)"]
    
    Return["Ok(output)"]
    
    Start --> Init
    Init --> Loop
    Loop --> CheckRest
    CheckRest -->|Yes| GetRest
    CheckRest -->|No| GetPos
    GetRest --> CheckDefault
    GetPos --> CheckDefault
    CheckDefault -->|No| UseDefault
    CheckDefault -->|Yes| CheckNone
    UseDefault --> CheckNone
    CheckNone -->|Yes| Error
    CheckNone -->|No| Insert
    Insert --> Loop
    Loop --> Return
```

**Resolution Precedence:**

1. **Positional Matching**: Argument at index `i` matches variable at index `i`
2. **Rest Collection**: Last variable with `rest = true` consumes `args[i..]` joined by `" "`
3. **Default Fallback**: Uses `variable.default` if no argument at position
4. **Error on Missing**: Variables with no default and no argument return `Err`

**Variable Type Determination:**

| `default` | `rest` | Type | Behavior |
|-----------|--------|------|----------|
| `None` | `false` | Required | Must receive argument or error |
| `Some(v)` | `false` | Optional | Uses `v` if no argument provided |
| `None` | `true` | Required Rest | Must receive at least one argument, consumes all remaining |
| `Some(v)` | `true` | Optional Rest | Uses `v` if no arguments, otherwise consumes all remaining |

### Command Interpolation

The `Macro::interpolate_command()` method at [src/config/mod.rs:2543-2549]() performs string replacement:

```rust
pub fn interpolate_command(command: &str, variables: &IndexMap<String, String>) -> String {
    let mut output = command.to_string();
    for (key, value) in variables {
        output = output.replace(&format!("{{{{{key}}}}}"), value);
    }
    output
}
```

- **Pattern**: `{{variable_name}}` in step strings
- **Replacement**: Resolved variable value from `resolve_variables()` output
- **Multiple Occurrences**: All instances of `{{key}}` in a step are replaced

Sources: [src/config/mod.rs:2505-2549]()

---

## Macro Execution Flow

The `macro_execute()` function at [src/config/mod.rs:2460-2495]() executes macros in an isolated configuration context to prevent state pollution.

**Macro Execution Sequence**

```mermaid
sequenceDiagram
    participant REPL as "REPL<br/>handle_command()"
    participant Split as "split_args_text()"
    participant Load as "Config::load_macro()"
    participant Exec as "macro_execute()"
    participant Clone as "config.read().clone()"
    participant Resolve as "macro.resolve_variables()"
    participant Interp as "Macro::interpolate_command()"
    participant Run as "run_repl_command()"
    
    REPL->>Split: ".macro translate French Hello"
    Split-->>REPL: name="translate"<br/>args=["French", "Hello"]
    
    REPL->>Load: load_macro("translate")
    Load-->>REPL: Macro { variables, steps }
    
    REPL->>Exec: macro_execute(config, name, args)
    
    Exec->>Clone: Clone GlobalConfig
    Clone-->>Exec: config: Config
    
    Exec->>Exec: role = config.extract_role()<br/>config.temperature = role.temperature()<br/>config.model = role.model()
    Exec->>Exec: config.role = None<br/>config.session = None<br/>config.rag = None<br/>config.agent = None
    Exec->>Exec: config.macro_flag = true
    Exec->>Exec: config = Arc::new(RwLock::new(config))
    
    Exec->>Resolve: resolve_variables(args)
    Resolve-->>Exec: variables: IndexMap<String, String>
    
    loop For each step in macro.steps
        Exec->>Interp: interpolate_command(step, variables)
        Interp-->>Exec: command: String
        Exec->>Exec: println!(">> {command}")
        Exec->>Run: run_repl_command(config, abort_signal, command)
        alt Err(e)
            Run-->>Exec: Error
            Exec-->>REPL: Propagate error
        else Ok(())
            Run-->>Exec: Continue
        end
    end
    
    Exec-->>REPL: Ok(())
```

### Isolated Execution Context

The `macro_execute()` function at [src/config/mod.rs:2460-2495]() creates isolation through these steps:

**Context Isolation Steps:**

```mermaid
flowchart LR
    Original["GlobalConfig<br/>(active state)"]
    Clone["config.read().clone()<br/>(line 2476)"]
    Extract["role = extract_role()<br/>(line 2475)"]
    Preserve["Preserve LLM params:<br/>temperature, top_p,<br/>use_tools, model<br/>(lines 2477-2481)"]
    Clear["Clear contexts:<br/>role = None<br/>session = None<br/>rag = None<br/>agent = None<br/>(lines 2482-2485)"]
    Flag["macro_flag = true<br/>(line 2488)"]
    Wrap["Arc::new(RwLock::new())<br/>(line 2487)"]
    Isolated["Isolated Config<br/>(macro execution)"]
    
    Original --> Clone
    Clone --> Extract
    Extract --> Preserve
    Preserve --> Clear
    Clear --> Flag
    Flag --> Wrap
    Wrap --> Isolated
```

**Implementation Details:**

1. **Config Cloning** [src/config/mod.rs:2476](): 
   - `config.read().clone()` creates independent `Config` instance
   - Original `GlobalConfig` remains unmodified

2. **Parameter Extraction** [src/config/mod.rs:2475-2481]():
   - Extracts current role via `extract_role()` 
   - Preserves: `temperature`, `top_p`, `use_tools`, `model`
   - Ensures LLM settings persist in macro context

3. **State Clearing** [src/config/mod.rs:2482-2485]():
   - Sets `role`, `session`, `rag`, `agent` to `None`
   - Prevents macro steps from accessing parent contexts
   - Ensures clean execution environment

4. **Macro Flag** [src/config/mod.rs:2488]():
   - Sets `config.macro_flag = true`
   - Disables interactive prompts during execution
   - Prevents nested macro creation

5. **Context Wrapping** [src/config/mod.rs:2487]():
   - Wraps in `Arc<RwLock<Config>>`
   - Creates new `GlobalConfig` for macro scope

### Macro Flag Effects

The `macro_flag` field at [src/config/mod.rs:152]() affects behavior in multiple locations:

| Location | Effect |
|----------|--------|
| [src/config/mod.rs:950-951]() | Prevents `.role` creation prompts |
| [src/config/mod.rs:1596]() | Prevents `.macro` creation prompts |
| [src/config/mod.rs:1502-1506]() | Disables automatic agent session initialization |
| [src/config/mod.rs:1613-1614]() | Skips prelude application |

This ensures macros execute non-interactively without side effects on the parent configuration.

Sources: [src/config/mod.rs:152](), [src/config/mod.rs:950-951](), [src/config/mod.rs:1502-1506](), [src/config/mod.rs:1596](), [src/config/mod.rs:1613-1614](), [src/config/mod.rs:2460-2495]()

---

## REPL Integration

Macros are invoked through the `.macro` command in REPL mode.

### Command Syntax

```
.macro <name> [arguments...]
```

**Examples:**

```
.macro translate                    # Execute with defaults
.macro translate French             # Override first variable
.macro translate Spanish Hello world  # Multiple arguments
```

### Command Handler Implementation

The `.macro` command handler at [src/repl/mod.rs:582-591]():

```rust
"macro" => {
    let Some((name, args)) = split_first_arg(args) else {
        // Print usage message
        ...
    };
    if Config::has_macro(name) {
        macro_execute(config, name, Some(args), abort_signal).await?
    } else if args.is_empty() {
        config.write().new_macro(name)?
    } else {
        macro_execute(config, name, Some(args), abort_signal).await?
    }
}
```

**Command Flow:**

```mermaid
flowchart TD
    Input["'.macro <name> [args...]'"]
    Parse["split_first_arg(args)"]
    ParseFail{"Parse result?"}
    Usage["Print usage and return"]
    
    CheckExists["Config::has_macro(name)"]
    Exists{"Macro exists?"}
    
    CheckArgs{"args.is_empty()?"}
    NewMacro["config.write().new_macro(name)"]
    Execute["macro_execute(config, name, args)"]
    
    Input --> Parse
    Parse --> ParseFail
    ParseFail -->|None| Usage
    ParseFail -->|Some| CheckExists
    CheckExists --> Exists
    Exists -->|Yes| Execute
    Exists -->|No| CheckArgs
    CheckArgs -->|Yes| NewMacro
    CheckArgs -->|No| Execute
```

**Creation Flow**: When a macro doesn't exist and no arguments provided, `new_macro()` at [src/config/mod.rs:1594-1610]() prompts for confirmation (if `macro_flag` is false) and opens the editor.

Sources: [src/repl/mod.rs:163](), [src/repl/mod.rs:582-591]()

---

## Macro Management Commands

### Listing Macros

Function: `Config::list_macros()` at [src/config/mod.rs:1577-1579]()

```rust
pub fn list_macros() -> Vec<String> {
    list_file_names(Self::macros_dir(), ".yaml")
}
```

Returns all `*.yaml` file names (without extension) from `macros_dir()`.

**Tab Completion**: At [src/config/mod.rs:1768](), the REPL completer uses `list_macros()` for `.macro` command:

```rust
".macro" => map_completion_values(Self::list_macros()),
```

### Loading Macros

Function: `Config::load_macro()` at [src/config/mod.rs:1581-1587]()

```rust
pub fn load_macro(name: &str) -> Result<Macro> {
    let path = Self::macro_file(name);  // macros_dir()/<name>.yaml
    let err = || format!("Failed to load macro '{name}' at '{}'", path.display());
    let content = read_to_string(&path).with_context(err)?;
    let value: Macro = serde_yaml::from_str(&content).with_context(err)?;
    Ok(value)
}
```

**Error Handling**: Returns `Result` with context about file path on failure.

### Checking Existence

Function: `Config::has_macro()` at [src/config/mod.rs:1589-1592]()

```rust
pub fn has_macro(name: &str) -> bool {
    let names = Self::list_macros();
    names.contains(&name.to_string())
}
```

Used by REPL handler at [src/repl/mod.rs:586]() to determine whether to execute or create a macro.

### Creating Macros

Function: `Config::new_macro()` at [src/config/mod.rs:1594-1610]()

```rust
pub fn new_macro(&mut self, name: &str) -> Result<()> {
    if self.macro_flag {
        bail!("No macro");  // Prevent nested creation
    }
    let ans = Confirm::new("Create a new macro?")
        .with_default(true)
        .prompt()?;
    if ans {
        let macro_path = Self::macro_file(name);
        ensure_parent_exists(&macro_path)?;
        let editor = self.editor()?;
        edit_file(&editor, &macro_path)?;
    } else {
        bail!("No macro");
    }
    Ok(())
}
```

**Behavior:**
- **Guard Check**: Bails if `macro_flag` is true (prevents creation during macro execution)
- **Confirmation**: Prompts user for confirmation
- **Editor Launch**: Opens macro file in configured editor
- **Error Handling**: Returns `Err` if user declines

### Deleting Macros

Command: `.delete macro`

Invokes `Config::delete()` at [src/config/mod.rs:697-764]() with `kind = "macro"`:

```rust
let (dir, file_ext) = match kind {
    ...
    "macro" => (Self::macros_dir(), Some(".yaml")),
    ...
};
```

**Deletion Flow:**
1. Lists all `*.yaml` files in `macros_dir()`
2. Presents multi-select interface (via `MultiSelect::new()`)
3. Validates at least one selection
4. Removes selected files with `remove_file()`
5. Prints confirmation message

Sources: [src/config/mod.rs:697-764](), [src/config/mod.rs:1577-1610](), [src/repl/mod.rs:582-591]()

---

## Usage Patterns and Examples

### Basic Translation Macro

**File: `~/.config/aichat/macros/translate.yaml`**

```yaml
variables:
  - name: target_lang
    default: "English"
  - name: text
    rest: true

steps:
  - ".prompt You are a translator. Translate to {{target_lang}}."
  - "{{text}}"
```

**Usage:**

```
.macro translate Spanish Hello, how are you?
.macro translate          # Uses default English
```

### Code Review Macro

**File: `~/.config/aichat/macros/review.yaml`**

```yaml
variables:
  - name: file
  - name: focus
    default: "general code quality"

steps:
  - ".role code-reviewer"
  - ".file {{file}} -- Review this code focusing on {{focus}}"
  - ".exit role"
```

**Usage:**

```
.macro review src/main.rs
.macro review src/main.rs security issues
```

### Session-Based Workflow

**File: `~/.config/aichat/macros/debug-session.yaml`**

```yaml
variables:
  - name: session_name
    default: "debug"
  - name: initial_question
    rest: true

steps:
  - ".session {{session_name}}"
  - ".role debugger"
  - "{{initial_question}}"
```

**Usage:**

```
.macro debug-session temp Why is my code crashing?
```

Sources: Inferred from [src/config/mod.rs:2497-2550]() and [src/repl/mod.rs:582-591]()

---

## Limitations and Design Constraints

### Execution Context Isolation

| Constraint | Implementation | Impact |
|------------|----------------|--------|
| **Isolated Environment** | Config cloning at [src/config/mod.rs:2476]() | Macro steps cannot affect parent `GlobalConfig` |
| **No State Persistence** | Context clearing at [src/config/mod.rs:2482-2485]() | Role/session/RAG/agent changes don't persist after macro |
| **No Nested Macros** | `macro_flag` guard at [src/config/mod.rs:1595-1597]() | Cannot create macros during execution |
| **Sequential Execution** | Loop at [src/config/mod.rs:2489-2493]() | No conditional logic, branching, or loops |
| **Error Propagation** | Early return on error | First error stops execution |

### Variable System Limitations

| Constraint | Location | Rationale |
|------------|----------|-----------|
| **Position-Based Only** | [src/config/mod.rs:2505-2524]() | No named argument parsing implemented |
| **String-Only Type** | `MacroVariable` struct [src/config/mod.rs:2552-2558]() | No type system or validation |
| **Single Rest Variable** | Resolution logic [src/config/mod.rs:2508-2512]() | Rest consumes all remaining arguments |
| **Simple Interpolation** | [src/config/mod.rs:2543-2549]() | No expressions, functions, or escaping |
| **Global Scope** | Variable map [src/config/mod.rs:2506]() | No nested scopes or shadowing |

### Interactive Feature Blocking

When `macro_flag` is `true`, these operations are disabled:

| Feature | Guard Location | Error Message |
|---------|----------------|---------------|
| Macro creation | [src/config/mod.rs:1595-1597]() | `"No macro"` |
| Role creation | [src/config/mod.rs:950-951]() | `"No role"` |
| Agent session auto-init | [src/config/mod.rs:1502-1506]() | Skipped silently |
| Prelude application | [src/config/mod.rs:1613-1614]() | Skipped silently |

**Rationale**: Prevents interactive prompts during non-interactive macro execution.

Sources: [src/config/mod.rs:950-951](), [src/config/mod.rs:1502-1506](), [src/config/mod.rs:1594-1610](), [src/config/mod.rs:2460-2495]()

---

## Code Entity Reference

### Key Functions and Types

| Entity | Location | Signature | Purpose |
|--------|----------|-----------|---------|
| `Macro` | [src/config/mod.rs:2497-2502]() | `struct { variables, steps }` | Macro definition with variables and REPL command steps |
| `MacroVariable` | [src/config/mod.rs:2552-2558]() | `struct { name, rest, default }` | Variable definition with name, default value, and rest flag |
| `macro_execute()` | [src/config/mod.rs:2460-2495]() | `async fn(config, name, args) -> Result<()>` | Executes macro in isolated context with variable resolution |
| `Config::load_macro()` | [src/config/mod.rs:1581-1587]() | `fn(name) -> Result<Macro>` | Loads and deserializes macro from YAML file |
| `Config::list_macros()` | [src/config/mod.rs:1577-1579]() | `fn() -> Vec<String>` | Returns names of all macros in `macros_dir()` |
| `Config::has_macro()` | [src/config/mod.rs:1589-1592]() | `fn(name) -> bool` | Checks if macro file exists |
| `Config::new_macro()` | [src/config/mod.rs:1594-1610]() | `fn(&mut self, name) -> Result<()>` | Creates new macro file with editor |
| `Config::macro_file()` | [src/config/mod.rs:329-331]() | `fn(name) -> PathBuf` | Returns path: `macros_dir()/<name>.yaml` |
| `Config::macros_dir()` | [src/config/mod.rs:322-327]() | `fn() -> PathBuf` | Returns macros directory path |
| `Macro::resolve_variables()` | [src/config/mod.rs:2505-2524]() | `fn(&self, args) -> Result<IndexMap>` | Maps positional arguments to variable names |
| `Macro::usage()` | [src/config/mod.rs:2526-2541]() | `fn(&self, name) -> String` | Generates usage string: `<name> [args]` |
| `Macro::interpolate_command()` | [src/config/mod.rs:2543-2549]() | `fn(cmd, vars) -> String` | Replaces `{{key}}` with variable values |
| `split_args_text()` | [src/repl/mod.rs:799-869]() | `fn(text, is_windows) -> (Vec, &str)` | Parses shell-style arguments and remaining text |

### Constants

| Constant | Location | Value |
|----------|----------|-------|
| `MACROS_DIR_NAME` | [src/config/mod.rs:54]() | `"macros"` |

Sources: [src/config/mod.rs:54](), [src/config/mod.rs:322-331](), [src/config/mod.rs:1577-1610](), [src/config/mod.rs:2460-2550](), [src/repl/mod.rs:582-591](), [src/repl/mod.rs:799-869]()

---

# Page: Recursive Tool Calling Flow

# Recursive Tool Calling Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/common.rs](src/client/common.rs)
- [src/repl/mod.rs](src/repl/mod.rs)

</details>



## Purpose and Scope

This document explains the recursive mechanism that enables multi-turn tool interactions in aichat. When an LLM response includes tool calls (function invocations), the system automatically evaluates them, merges the results back into the conversation context, and recursively calls the LLM again until no more tools are invoked. This enables agents to perform complex multi-step tasks that require iterative tool usage.

For information about tool/function declarations and execution, see [Function Calling and Tool Execution](#8.4). For details on the agent system that orchestrates tools, see [AI Agents](#8). For the input processing pipeline that prepares messages, see [Input Processing Pipeline](#6).

## High-Level Recursive Flow

The recursive tool calling flow is implemented in the `ask` function at [src/repl/mod.rs:719-759](). This function is marked with `#[async_recursion::async_recursion]` to enable asynchronous recursion, allowing the system to handle an arbitrary depth of tool invocations.

```mermaid
graph TB
    Start["User Input"] --> Ask["ask() function"]
    Ask --> UseEmbed{"use_embeddings<br/>enabled?"}
    UseEmbed -->|Yes| RAG["RAG Search"]
    UseEmbed -->|No| CreateClient["input.create_client()"]
    RAG --> CreateClient
    
    CreateClient --> StreamCheck{"input.stream()?"}
    StreamCheck -->|Yes| StreamAPI["call_chat_completions_streaming()"]
    StreamCheck -->|No| NonStreamAPI["call_chat_completions()"]
    
    StreamAPI --> Output["(output, tool_results)"]
    NonStreamAPI --> Output
    
    Output --> AfterChat["config.after_chat_completion()"]
    AfterChat --> ToolCheck{"tool_results.is_empty()?"}
    
    ToolCheck -->|Yes| Done["Session auto-naming<br/>Session compression<br/>Return Ok(())"]
    ToolCheck -->|No| Merge["input.merge_tool_results(output, tool_results)"]
    
    Merge --> Recurse["ask() - Recursive Call"]
    Recurse --> UseEmbed
    
    Done --> End["Complete"]
    
    style Ask fill:#f9f9f9
    style Recurse fill:#f9f9f9
    style ToolCheck fill:#fff4e6
```

**Sources:** [src/repl/mod.rs:719-759]()

## The `ask` Function Entry Point

The `ask` function serves as the main orchestrator for the recursive tool calling flow. It is invoked from multiple locations within the REPL command handler:

| Invocation Context | Location | Purpose |
|-------------------|----------|---------|
| Natural language input | [src/repl/mod.rs:708]() | User types text instead of a command |
| `.role` temporary switch | [src/repl/mod.rs:429]() | Apply role and send text |
| `.starter` command | [src/repl/mod.rs:495]() | Use agent conversation starter |
| `.file` command | [src/repl/mod.rs:603]() | Process files/URLs with query |
| `.continue` command | [src/repl/mod.rs:631]() | Continue previous response |
| `.regenerate` command | [src/repl/mod.rs:645]() | Regenerate last response |

**Function signature:**
```rust
async fn ask(
    config: &GlobalConfig,
    abort_signal: AbortSignal,
    mut input: Input,
    with_embeddings: bool,
) -> Result<()>
```

**Sources:** [src/repl/mod.rs:719-759]()

## Detailed Recursive Flow

### Initial Request Processing

```mermaid
sequenceDiagram
    participant U as "User/REPL"
    participant A as "ask()"
    participant I as "Input"
    participant RAG as "RAG System"
    participant C as "Client"
    
    U->>A: ask(config, abort_signal, input, with_embeddings=true)
    
    alt input.is_empty()
        A->>U: Return Ok(())
    end
    
    alt with_embeddings
        A->>I: use_embeddings(abort_signal)
        I->>RAG: Search for relevant documents
        RAG-->>I: Patched input with context
    end
    
    A->>A: Wait if session compression in progress
    
    A->>I: create_client()
    I-->>A: client
    
    A->>C: config.before_chat_completion(&input)
    Note over C: Record messages, update state
    
    alt input.stream()
        A->>C: call_chat_completions_streaming()
    else
        A->>C: call_chat_completions()
    end
    
    C-->>A: (output, tool_results)
```

**Sources:** [src/repl/mod.rs:726-742]()

### Tool Call Evaluation and Recursion

When the LLM response includes tool calls, the system evaluates them and recursively invokes the LLM with the results:

```mermaid
sequenceDiagram
    participant A as "ask()"
    participant Config as "GlobalConfig"
    participant CC as "call_chat_completions*"
    participant SH as "SseHandler"
    participant E as "eval_tool_calls()"
    participant LLM as "run_llm_function()"
    participant I as "Input"
    
    A->>CC: Request completion
    CC->>SH: chat_completions_streaming()
    SH-->>CC: ChatCompletionsOutput<br/>{text, tool_calls, ...}
    
    CC->>E: eval_tool_calls(config, tool_calls)
    
    loop For each ToolCall
        E->>LLM: Execute external command
        LLM-->>E: ToolResult
    end
    
    E-->>CC: Vec<ToolResult>
    CC-->>A: (output, tool_results)
    
    A->>Config: after_chat_completion(&input, &output, &tool_results)
    
    alt tool_results.is_empty()
        A->>Config: maybe_autoname_session()
        A->>Config: maybe_compress_session()
        A-->>A: Return Ok(())
    else tool_results not empty
        A->>I: merge_tool_results(output, tool_results)
        I-->>A: merged_input
        A->>A: ask(config, abort_signal, merged_input, with_embeddings=false)
        Note over A: Recursive call with embeddings disabled
    end
```

**Sources:** [src/repl/mod.rs:738-758](), [src/client/common.rs:406-475]()

## Key Components and Data Structures

### ChatCompletionsOutput

The `ChatCompletionsOutput` struct returned by the client contains both text and tool calls:

```rust
pub struct ChatCompletionsOutput {
    pub text: String,
    pub tool_calls: Vec<ToolCall>,
    pub id: Option<String>,
    pub input_tokens: Option<u64>,
    pub output_tokens: Option<u64>,
}
```

**Sources:** [src/client/common.rs:289-305]()

### Return Types

Both streaming and non-streaming chat completion functions return the same type:

| Function | Location | Return Type |
|----------|----------|-------------|
| `call_chat_completions` | [src/client/common.rs:406]() | `Result<(String, Vec<ToolResult>)>` |
| `call_chat_completions_streaming` | [src/client/common.rs:441]() | `Result<(String, Vec<ToolResult>)>` |

The tuple contains:
1. **String**: The text content of the LLM response
2. **Vec<ToolResult>**: Tool invocation results from `eval_tool_calls`

**Sources:** [src/client/common.rs:406-475]()

### Tool Call Evaluation Flow

```mermaid
graph LR
    Output["ChatCompletionsOutput<br/>{text, tool_calls}"] --> Extract["Extract tool_calls"]
    Extract --> Eval["eval_tool_calls()"]
    
    Eval --> Loop["For each ToolCall"]
    Loop --> Check{"Is valid<br/>function?"}
    Check -->|Yes| Execute["run_llm_function()"]
    Check -->|No| Error["ToolResult::error"]
    
    Execute --> Success["ToolResult::success"]
    Execute --> Failure["ToolResult::error"]
    
    Success --> Collect["Vec<ToolResult>"]
    Error --> Collect
    Failure --> Collect
    
    Collect --> Return["Return to ask()"]
    
    style Eval fill:#f9f9f9
    style Execute fill:#f9f9f9
```

**Sources:** [src/client/common.rs:435](), [src/client/common.rs:466]()

## Message Merging and Context Propagation

### The merge_tool_results Method

After tool execution, the `Input::merge_tool_results` method creates a new `Input` object that includes:

1. **Previous assistant message** with the original text and tool calls
2. **Tool result messages** for each executed function

This merged input becomes the context for the recursive call, allowing the LLM to see both:
- What tools it requested
- What results those tools produced

```mermaid
graph TB
    subgraph "Before Merge"
        OrigInput["Original Input<br/>User: 'What's the weather?'"]
        LLMOutput["LLM Output<br/>Text: 'Let me check'<br/>ToolCalls: [get_weather]"]
        ToolResults["Tool Results<br/>[{name: get_weather, result: '72°F'}]"]
    end
    
    subgraph "After Merge"
        NewInput["Merged Input"]
        Msgs["Messages:<br/>1. User: 'What's the weather?'<br/>2. Assistant: 'Let me check' + tool_calls<br/>3. Tool: get_weather result = '72°F'"]
    end
    
    OrigInput --> Merge["input.merge_tool_results(output, tool_results)"]
    LLMOutput --> Merge
    ToolResults --> Merge
    
    Merge --> NewInput
    NewInput --> Msgs
    
    Msgs --> RecursiveAsk["ask() - Recursive Call"]
    RecursiveAsk --> LLM2["LLM sees complete context<br/>Can now synthesize final answer"]
    
    style Merge fill:#f9f9f9
    style RecursiveAsk fill:#f9f9f9
```

**Sources:** [src/repl/mod.rs:750]()

### Embeddings Flag on Recursion

Notice that the recursive call to `ask` passes `with_embeddings=false`:

```rust
ask(
    config,
    abort_signal,
    input.merge_tool_results(output, tool_results),
    false,  // <-- Embeddings disabled on recursion
)
```

This prevents RAG search from running again during tool result processing, as the relevant context was already retrieved in the initial call.

**Sources:** [src/repl/mod.rs:747-753]()

## Termination Conditions

The recursive loop terminates when any of these conditions are met:

### 1. Empty Tool Results

```rust
if !tool_results.is_empty() {
    ask(config, abort_signal, input.merge_tool_results(output, tool_results), false).await
} else {
    Config::maybe_autoname_session(config.clone());
    Config::maybe_compress_session(config.clone());
    Ok(())
}
```

When `tool_results` is empty, the LLM has provided a final response without requesting additional tool calls. The system then performs session maintenance and returns successfully.

**Sources:** [src/repl/mod.rs:746-758]()

### 2. Abort Signal

At multiple points in the flow, the `abort_signal` is checked:

| Check Location | Purpose |
|----------------|---------|
| [src/repl/mod.rs:229]() | REPL loop checks for Ctrl+D |
| [src/repl/mod.rs:249]() | REPL loop handles Ctrl+C |
| [src/client/common.rs:101]() | Streaming checks abort during generation |
| [src/client/common.rs:454]() | After rendering, check if aborted |

When aborted, the system short-circuits and returns an error.

**Sources:** [src/repl/mod.rs:229-256](), [src/client/common.rs:87-105](), [src/client/common.rs:454-456]()

### 3. Error Conditions

The recursion terminates immediately if any error occurs during:
- Client creation
- API call
- Tool evaluation
- Session state management

Errors propagate up through the `Result<()>` return type.

**Sources:** [src/repl/mod.rs:719-759]()

## Session State Management

### Before and After Chat Completion

The `GlobalConfig` provides hooks that execute around the chat completion:

```rust
config.write().before_chat_completion(&input)?;
// ... API call ...
config.write().after_chat_completion(&input, &output, &tool_results)?;
```

These hooks manage:
- Message history recording
- Token counting
- Session state updates
- Last message tracking for `.continue` and `.regenerate`

**Sources:** [src/repl/mod.rs:737](), [src/repl/mod.rs:743-745]()

### Session Compression Check

Before each iteration, the system waits if session compression is in progress:

```rust
while config.read().is_compressing_session() {
    tokio::time::sleep(std::time::Duration::from_millis(100)).await;
}
```

This prevents concurrent modification of session messages during compression operations.

**Sources:** [src/repl/mod.rs:732-734]()

## Example Multi-Turn Tool Calling Scenario

```mermaid
sequenceDiagram
    participant U as "User"
    participant A as "ask()"
    participant L as "LLM"
    participant T as "Tools"
    
    U->>A: "Calculate sqrt(16) + sqrt(25)"
    
    rect rgb(240, 240, 240)
        note right of A: Iteration 1
        A->>L: User query
        L-->>A: "I'll calculate these"<br/>ToolCalls: [calc(sqrt(16)), calc(sqrt(25))]
        A->>T: Execute calc(sqrt(16))
        T-->>A: ToolResult: "4"
        A->>T: Execute calc(sqrt(25))
        T-->>A: ToolResult: "5"
    end
    
    rect rgb(240, 240, 240)
        note right of A: Iteration 2 (Recursive)
        A->>A: merge_tool_results()
        A->>L: Previous context + tool results
        L-->>A: "4 + 5 = 9"<br/>ToolCalls: []
    end
    
    rect rgb(240, 240, 240)
        note right of A: Termination
        A->>U: "The answer is 9"
    end
```

In this scenario:
1. **First call**: LLM decides to use tools and returns tool calls
2. **Tool execution**: Both `calc` invocations are executed
3. **Recursive call**: Results are merged, `ask` is called again
4. **Second call**: LLM synthesizes final answer, no tools needed
5. **Termination**: Empty tool results trigger exit condition

**Sources:** [src/repl/mod.rs:719-759]()

## Streaming vs Non-Streaming Behavior

Both streaming and non-streaming paths support recursive tool calling:

| Mode | Function | Tool Call Extraction |
|------|----------|---------------------|
| Streaming | `call_chat_completions_streaming` | `handler.take()` returns accumulated tool_calls |
| Non-streaming | `call_chat_completions` | `ChatCompletionsOutput.tool_calls` directly available |

The recursive flow is identical for both modes, with the only difference being how the initial response is generated and rendered.

**Sources:** [src/repl/mod.rs:738-742](), [src/client/common.rs:406-475]()

## Integration with Other Systems

### With RAG System

RAG integration occurs only on the initial call:
- `with_embeddings=true` on first call enables RAG search
- `with_embeddings=false` on recursive calls skips RAG
- This prevents redundant document searches during tool result processing

**Sources:** [src/repl/mod.rs:729-731]()

### With Agent System

Agents define available functions through their configuration:
- Agent's `use_tools` setting enables/disables tool calling
- Agent's function declarations are passed to the LLM
- The recursive flow handles agent tool calls identically to standalone function calls

For more details, see [Function Calling and Tool Execution](#8.4).

**Sources:** [src/repl/mod.rs:719-759]()

### With Session System

Session management is integrated at termination:
- `Config::maybe_autoname_session()` runs after successful completion
- `Config::maybe_compress_session()` runs if token threshold exceeded
- These operations only execute when recursion terminates (no more tool calls)

For session details, see [Session Management](#3.4).

**Sources:** [src/repl/mod.rs:755-756]()

---

# Page: Dependencies and Technology Stack

# Dependencies and Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)

</details>



This page documents the major dependencies used in AIChat and their roles in the system architecture. AIChat is built with Rust and leverages a carefully selected stack of libraries to provide its functionality.

---

## Core Technology Stack

AIChat's architecture is built on several foundational technology choices that enable its capabilities:

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Language | Rust | 2021 edition | Memory-safe systems programming |
| Async Runtime | `tokio` | 1.46.1 | Multi-threaded async execution |
| HTTP Client | `reqwest` | 0.12.22 | API communication with LLM providers |
| HTTP Server | `hyper` | 1.6.0 | Server mode HTTP endpoints |
| CLI Framework | `clap` | 4.5.40 | Command-line argument parsing |
| REPL | `reedline` | 0.40.0 | Interactive terminal interface |
| Terminal Control | `crossterm` | 0.28.1 | Cross-platform terminal manipulation |
| Serialization | `serde` | 1.0.219 | Configuration and data serialization |

**Sources:** [Cargo.toml:13-99]()

---

## Dependency Architecture Overview

The following diagram illustrates how major dependencies fit into AIChat's layered architecture:

```mermaid
graph TB
    subgraph "User Interface Layer"
        clap["clap 4.5.40<br/>CLI argument parsing"]
        reedline["reedline 0.40.0<br/>REPL interface"]
        crossterm["crossterm 0.28.1<br/>Terminal control"]
        syntect["syntect 5.2.0<br/>Syntax highlighting"]
    end
    
    subgraph "Application Logic Layer"
        serde["serde ecosystem<br/>serde, serde_json, serde_yaml"]
        anyhow["anyhow 1.0.98<br/>Error handling"]
        parking_lot["parking_lot 0.12.4<br/>GlobalConfig RwLock"]
        bitflags["bitflags 2.9.1<br/>StateFlags"]
    end
    
    subgraph "HTTP Communication Layer"
        reqwest["reqwest 0.12.22<br/>HTTP client"]
        hyper["hyper 1.6.0<br/>HTTP server"]
        hyper_util["hyper-util 0.1.14<br/>Server utilities"]
        reqwest_sse["reqwest-eventsource 0.6.0<br/>SSE streaming"]
        rustls["rustls 0.23.28<br/>TLS encryption"]
    end
    
    subgraph "Async Runtime Layer"
        tokio["tokio 1.46.1<br/>rt, time, macros, signal"]
        tokio_stream["tokio-stream 0.1.17<br/>UnboundedChannel"]
        async_trait["async-trait 0.1.88<br/>Client trait"]
        futures_util["futures-util 0.3.31<br/>Stream utilities"]
    end
    
    subgraph "RAG System Layer"
        hnsw["hnsw_rs 0.3.2<br/>Vector search (HNSW index)"]
        bm25["bm25 2.3.0<br/>Keyword search"]
        rayon["rayon 1.10.0<br/>Parallel processing"]
        bincode["bincode 2.0.1<br/>Binary serialization"]
    end
    
    subgraph "Document Processing Layer"
        scraper["scraper 0.23.1<br/>HTML parsing"]
        html_to_markdown["html_to_markdown 0.1.0<br/>HTML conversion"]
        regex["fancy-regex 0.14.0<br/>Pattern matching"]
        unicode_segmentation["unicode-segmentation 1.12.0<br/>Text splitting"]
    end
    
    clap --> serde
    reedline --> crossterm
    reedline --> serde
    
    reqwest --> rustls
    reqwest --> tokio
    hyper --> tokio
    reqwest_sse --> reqwest
    
    hnsw --> rayon
    hnsw --> bincode
    bm25 --> rayon
    
    scraper --> regex
    
    parking_lot --> tokio
    async_trait --> tokio
    tokio_stream --> tokio
```

**Sources:** [Cargo.toml:13-70](), [Cargo.lock:42-107]()

---

## Async Runtime: Tokio

Tokio is the foundational async runtime that powers all asynchronous operations in AIChat.

### Tokio Configuration

```toml
tokio = { 
    version = "1.46.1", 
    features = [
        "rt",              # Runtime
        "time",            # Timers and delays
        "macros",          # #[tokio::main] and #[tokio::test]
        "signal",          # Ctrl+C handling
        "rt-multi-thread"  # Multi-threaded scheduler
    ] 
}
```

### Tokio Usage in AIChat

```mermaid
graph TB
    main["src/main.rs<br/>tokio::main entry point"]
    
    subgraph "Async HTTP Operations"
        reqwest_client["reqwest::Client<br/>Uses tokio runtime"]
        stream_handler["SseHandler<br/>Async SSE event processing"]
        client_trait["Client::chat_completions<br/>async fn"]
    end
    
    subgraph "Server Mode"
        hyper_server["hyper::Server<br/>Tokio-based HTTP server"]
        graceful_shutdown["tokio-graceful 0.2.2<br/>Graceful shutdown"]
        signal_handler["tokio::signal<br/>Ctrl+C handling"]
    end
    
    subgraph "Concurrent Operations"
        tokio_spawn["tokio::spawn<br/>Background tasks"]
        tokio_channel["tokio_stream::UnboundedChannel<br/>SSE event streaming"]
        tokio_timeout["tokio::time::timeout<br/>Request timeouts"]
    end
    
    main --> reqwest_client
    main --> hyper_server
    
    reqwest_client --> client_trait
    client_trait --> stream_handler
    stream_handler --> tokio_channel
    
    hyper_server --> graceful_shutdown
    hyper_server --> signal_handler
    
    tokio_spawn --> tokio_timeout
```

**Key Tokio Integrations:**

| Component | Tokio Feature | Usage |
|-----------|--------------|-------|
| `reqwest::Client` | Async I/O | All LLM provider API calls |
| `hyper::Server` | Multi-threaded runtime | Server mode HTTP endpoints |
| `UnboundedChannel` | `tokio-stream` | SSE event streaming for real-time responses |
| Signal handling | `tokio::signal` | Graceful Ctrl+C shutdown |
| Timeouts | `tokio::time::timeout` | Request timeout enforcement |

**Sources:** [Cargo.toml:25](), [src/main.rs:1-50]()

---

## HTTP Stack: Reqwest and Hyper

AIChat uses a dual HTTP stack: `reqwest` for client operations and `hyper` for server operations.

### Reqwest Client Configuration

```toml
reqwest = { 
    version = "0.12.22",
    features = [
        "json",                        # JSON request/response bodies
        "multipart",                   # File uploads
        "socks",                       # SOCKS proxy support
        "rustls-tls",                  # TLS encryption
        "rustls-tls-native-roots"      # System certificate store
    ],
    default-features = false
}
```

### HTTP Client Architecture

```mermaid
graph TB
    client_trait["Client trait<br/>src/client/common.rs:38"]
    build_client["Client::build_client<br/>Creates ReqwestClient"]
    
    subgraph "Reqwest Features Used"
        reqwest_client["reqwest::Client<br/>Connection pooling"]
        json_body["JSON serialization<br/>serde_json integration"]
        tls_layer["rustls<br/>TLS encryption"]
        proxy_support["SOCKS proxy<br/>Proxy configuration"]
        timeout["Request timeout<br/>tokio::time integration"]
    end
    
    subgraph "Provider Integrations"
        openai["OpenAIClient"]
        claude["ClaudeClient"]
        gemini["GeminiClient"]
        compatible["OpenAICompatibleClient<br/>17+ providers"]
    end
    
    client_trait --> build_client
    build_client --> reqwest_client
    
    reqwest_client --> json_body
    reqwest_client --> tls_layer
    reqwest_client --> proxy_support
    reqwest_client --> timeout
    
    openai --> client_trait
    claude --> client_trait
    gemini --> client_trait
    compatible --> client_trait
```

### Hyper Server Configuration

```toml
hyper = { version = "1.6.0", features = ["full"] }
hyper-util = { version = "0.1.14", features = ["server-auto", "client-legacy"] }
```

### Server Mode Architecture

```mermaid
graph TB
    serve_rs["src/serve.rs<br/>Server entry point"]
    
    subgraph "HTTP Server Stack"
        hyper_server["hyper::Server<br/>HTTP/1.1 and HTTP/2"]
        tower["tower 0.5.2<br/>Middleware layer"]
        tower_http["tower-http 0.6.6<br/>CORS, compression"]
        http_body["http-body-util 0.1.3<br/>Body utilities"]
    end
    
    subgraph "API Endpoints"
        chat_endpoint["/v1/chat/completions<br/>OpenAI-compatible chat"]
        embed_endpoint["/v1/embeddings<br/>Embedding generation"]
        rerank_endpoint["/v1/rerank<br/>Document reranking"]
        playground["/playground<br/>Web UI"]
    end
    
    serve_rs --> hyper_server
    hyper_server --> tower
    tower --> tower_http
    
    tower_http --> chat_endpoint
    tower_http --> embed_endpoint
    tower_http --> rerank_endpoint
    tower_http --> playground
```

**Sources:** [Cargo.toml:72-75](), [Cargo.toml:45-48](), [src/client/common.rs:38-51](), [src/serve.rs:1-100]()

---

## REPL Stack: Reedline and Crossterm

The interactive REPL mode uses `reedline` for advanced line editing and `crossterm` for terminal control.

### REPL Dependencies

```toml
reedline = "0.40.0"           # Advanced REPL with history
crossterm = "0.28.1"           # Terminal manipulation
nu-ansi-term = "0.50.1"        # ANSI color support
inquire = "0.7.5"              # Interactive prompts
```

### REPL Architecture

```mermaid
graph TB
    repl_mod["src/repl/mod.rs<br/>Repl struct"]
    
    subgraph "Reedline Features"
        reedline_core["reedline::Reedline<br/>Line editor"]
        history["FileBackedHistory<br/>Command history"]
        completion["CustomCompleter<br/>Tab completion"]
        keybindings["Emacs/Vi keybindings<br/>Configurable"]
        multiline["Multiline editing<br/>Prompt continuation"]
    end
    
    subgraph "Crossterm Features"
        terminal_raw["RawMode<br/>Direct terminal control"]
        cursor_control["Cursor positioning<br/>show/hide cursor"]
        color_output["Styled output<br/>nu-ansi-term integration"]
        terminal_size["Terminal dimensions<br/>Dynamic sizing"]
    end
    
    subgraph "User Interaction"
        inquire_lib["inquire library<br/>Select/Confirm prompts"]
        fuzzy_search["fuzzy-matcher 0.3.7<br/>Fuzzy model selection"]
    end
    
    repl_mod --> reedline_core
    reedline_core --> history
    reedline_core --> completion
    reedline_core --> keybindings
    reedline_core --> multiline
    
    repl_mod --> terminal_raw
    terminal_raw --> cursor_control
    terminal_raw --> color_output
    terminal_raw --> terminal_size
    
    repl_mod --> inquire_lib
    inquire_lib --> fuzzy_search
```

**Key Features:**

| Library | Feature | Implementation |
|---------|---------|----------------|
| `reedline` | Command history | Persistent file-backed history |
| `reedline` | Tab completion | Custom completer for commands/models |
| `reedline` | Multiline input | Prompt continuation for code blocks |
| `crossterm` | Raw terminal mode | Direct character input handling |
| `crossterm` | Cursor control | Positioning for markdown rendering |
| `inquire` | Interactive selection | Model selection, confirmation prompts |

**Sources:** [Cargo.toml:21,28,34,19](), [src/repl/mod.rs:1-100]()

---

## Serialization Stack: Serde Ecosystem

AIChat heavily relies on the Serde ecosystem for configuration, API communication, and data persistence.

### Serde Dependencies

```toml
serde = { version = "1.0.219", features = ["derive"] }
serde_json = { version = "1.0.140", features = ["preserve_order"] }
serde_yaml = "0.9.34"
indexmap = { version = "2.10.0", features = ["serde"] }
```

### Serialization Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        config_yaml["config.yaml<br/>serde_yaml deserialization"]
        models_yaml["models.yaml<br/>Provider definitions"]
        roles_dir["roles/*.yaml<br/>Role definitions"]
        agents_dir["agents/*.yaml<br/>Agent definitions"]
    end
    
    subgraph "Serde Derive Macros"
        config_struct["Config struct<br/>#[derive(Deserialize)]"]
        model_data["ModelData struct<br/>#[derive(Serialize, Deserialize)]"]
        session_data["Session struct<br/>Persistence"]
    end
    
    subgraph "API Communication"
        json_requests["Request bodies<br/>serde_json::to_value"]
        json_responses["Response parsing<br/>serde_json::from_str"]
        indexmap_headers["IndexMap<String, String><br/>Preserve header order"]
    end
    
    subgraph "Data Persistence"
        session_bincode["Session binary format<br/>bincode 2.0.1"]
        rag_bincode["RAG index serialization<br/>HNSW + BM25 indices"]
    end
    
    config_yaml --> config_struct
    models_yaml --> model_data
    roles_dir --> config_struct
    agents_dir --> config_struct
    
    config_struct --> json_requests
    json_responses --> model_data
    json_requests --> indexmap_headers
    
    session_data --> session_bincode
    rag_bincode --> session_bincode
```

**Serde Usage Patterns:**

| Data Type | Format | Purpose | Implementation |
|-----------|--------|---------|----------------|
| `Config` | YAML | User configuration | `serde_yaml::from_str` |
| `ModelData` | YAML | Model definitions | `serde_yaml::from_str` |
| HTTP requests | JSON | API communication | `serde_json::to_value` |
| HTTP responses | JSON | API responses | `serde_json::from_str` |
| `Session` | Bincode | Binary persistence | `bincode::serialize` |
| RAG indices | Bincode | Index serialization | `bincode::serialize` |

**Sources:** [Cargo.toml:22-24,30,50](), [src/config/mod.rs:1-100]()

---

## RAG Stack: Vector and Keyword Search

The RAG system uses specialized libraries for hybrid search combining vector similarity and keyword matching.

### RAG Dependencies

```toml
hnsw_rs = "0.3.2"              # Vector similarity search
bm25 = { version = "2.3.0", features = ["parallelism"] }
rayon = "1.10.0"               # Parallel processing
bincode = { version = "2.0.1", features = ["serde", "std"] }
unicode-segmentation = "1.12.0" # Text chunking
```

### RAG System Architecture

```mermaid
graph TB
    rag_mod["src/rag/mod.rs<br/>Rag struct"]
    
    subgraph "Vector Search: HNSW"
        hnsw_index["hnsw_rs::Hnsw<br/>Hierarchical NSW graph"]
        embeddings["Vec<Vec<f32>><br/>Embedding vectors"]
        cosine_sim["Cosine similarity<br/>Vector distance metric"]
        hnsw_search["HNSW search<br/>Approximate nearest neighbor"]
    end
    
    subgraph "Keyword Search: BM25"
        bm25_index["bm25::BM25<br/>Inverted index"]
        tokenization["Text tokenization<br/>unicode-segmentation"]
        stemming["rust-stemmers 1.2.0<br/>Word stemming"]
        bm25_search["BM25 ranking<br/>TF-IDF scoring"]
    end
    
    subgraph "Parallel Processing"
        rayon_par["rayon::par_iter<br/>Parallel iteration"]
        embedding_gen["Parallel embedding<br/>Batch processing"]
        search_parallel["Parallel search<br/>Multiple queries"]
    end
    
    subgraph "Hybrid Search"
        rrf["Reciprocal Rank Fusion<br/>Combine vector + keyword"]
        rerank["Optional reranking<br/>Client::rerank"]
        top_k["Top-K results<br/>Final result set"]
    end
    
    rag_mod --> hnsw_index
    rag_mod --> bm25_index
    
    hnsw_index --> embeddings
    embeddings --> cosine_sim
    cosine_sim --> hnsw_search
    
    bm25_index --> tokenization
    tokenization --> stemming
    stemming --> bm25_search
    
    rayon_par --> embedding_gen
    rayon_par --> search_parallel
    
    hnsw_search --> rrf
    bm25_search --> rrf
    rrf --> rerank
    rerank --> top_k
```

**HNSW (Hierarchical Navigable Small World):**
- Library: `hnsw_rs 0.3.2`
- Purpose: Fast approximate nearest neighbor search in high-dimensional vector spaces
- Features: Multi-level graph structure, sub-linear search complexity
- Used for: Semantic similarity search using embedding vectors

**BM25 (Best Matching 25):**
- Library: `bm25 2.3.0` with parallelism
- Purpose: Probabilistic information retrieval ranking function
- Features: TF-IDF based scoring with document length normalization
- Used for: Keyword-based document ranking

**Sources:** [Cargo.toml:58-60,66](), [src/rag/mod.rs:1-300]()

---

## Rendering Stack: Syntax Highlighting

AIChat provides rich markdown rendering with syntax-highlighted code blocks.

### Rendering Dependencies

```toml
syntect = { 
    version = "5.2.0",
    default-features = false,
    features = ["parsing", "regex-onig", "plist-load"]
}
nu-ansi-term = "0.50.1"
ansi_colours = "1.2.3"
textwrap = "0.16.2"
unicode-width = "0.2.1"
```

### Rendering Architecture

```mermaid
graph TB
    render_stream["src/render/stream.rs<br/>render_stream function"]
    
    subgraph "Syntect Stack"
        syntect_core["syntect::highlighting<br/>Syntax definitions"]
        theme_set["ThemeSet<br/>Color themes"]
        syntax_set["SyntaxSet<br/>Language grammars"]
        highlighter["Highlighter<br/>Token coloring"]
    end
    
    subgraph "Terminal Output"
        markdown_render["MarkdownRender<br/>Block formatting"]
        code_blocks["Code block detection<br/>Language identification"]
        ansi_colors["nu-ansi-term<br/>ANSI escape codes"]
        ansi_to_rgb["ansi_colours<br/>ANSI to RGB conversion"]
    end
    
    subgraph "Text Processing"
        textwrap_lib["textwrap<br/>Line wrapping"]
        unicode_width_lib["unicode-width<br/>Character width calculation"]
        terminal_size["crossterm::terminal::size<br/>Terminal dimensions"]
    end
    
    render_stream --> markdown_render
    markdown_render --> code_blocks
    code_blocks --> syntect_core
    
    syntect_core --> theme_set
    syntect_core --> syntax_set
    syntect_core --> highlighter
    
    highlighter --> ansi_colors
    ansi_colors --> ansi_to_rgb
    
    markdown_render --> textwrap_lib
    textwrap_lib --> unicode_width_lib
    textwrap_lib --> terminal_size
```

**Syntax Highlighting Features:**

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Language detection | `syntect::SyntaxSet` | Identify code language from fence markers |
| Syntax parsing | `regex-onig` feature | Parse code into tokens |
| Theme support | `ThemeSet::load_defaults()` | Color schemes for different languages |
| ANSI output | `nu-ansi-term` | Terminal-compatible colored output |
| RGB conversion | `ansi_colours` | Map ANSI colors to RGB for terminals |

**Sources:** [Cargo.toml:77-80,34,37,36,43](), [src/render/stream.rs:1-200]()

---

## Concurrency and Synchronization

AIChat uses specialized concurrency primitives for managing shared state and thread-safe operations.

### Concurrency Dependencies

```toml
parking_lot = "0.12.4"         # Faster RwLock and Mutex
tokio = { features = ["rt-multi-thread"] }
tokio-stream = { version = "0.1.17", features = ["sync"] }
async-trait = "0.1.88"
futures-util = "0.3.31"
```

### Concurrency Architecture

```mermaid
graph TB
    global_config["GlobalConfig<br/>Arc<RwLock<Config>>"]
    
    subgraph "parking_lot Primitives"
        rwlock["parking_lot::RwLock<br/>Multiple readers, single writer"]
        mutex["parking_lot::Mutex<br/>Mutual exclusion"]
        once["parking_lot::Once<br/>One-time initialization"]
    end
    
    subgraph "Tokio Primitives"
        unbounded["tokio_stream::UnboundedChannel<br/>SSE event streaming"]
        mpsc["tokio::sync::mpsc<br/>Multi-producer channel"]
        oneshot["tokio::sync::oneshot<br/>Single-value channel"]
    end
    
    subgraph "Async Trait Support"
        async_trait_macro["#[async_trait]<br/>Client trait methods"]
        pin_box["Pin<Box<dyn Future>><br/>Heap-allocated futures"]
    end
    
    subgraph "Shared State Management"
        config_read["RwLock::read<br/>Concurrent config reads"]
        config_write["RwLock::write<br/>Exclusive config updates"]
        state_flags["StateFlags bitflags<br/>Atomic state tracking"]
    end
    
    global_config --> rwlock
    rwlock --> config_read
    rwlock --> config_write
    
    unbounded --> async_trait_macro
    mpsc --> async_trait_macro
    
    async_trait_macro --> pin_box
    
    config_read --> state_flags
    config_write --> state_flags
```

**parking_lot vs std::sync:**

| Feature | `parking_lot::RwLock` | `std::sync::RwLock` |
|---------|----------------------|-------------------|
| Performance | Faster (no poison) | Slower (poison checking) |
| Size | Smaller | Larger |
| Fairness | Writer-preferring | Reader-preferring |
| Usage in AIChat | `GlobalConfig` wrapper | Not used |

**Key Concurrency Patterns:**

1. **GlobalConfig:** `Arc<RwLock<Config>>` allows multiple threads to read configuration concurrently while allowing exclusive updates
2. **SSE Streaming:** `UnboundedChannel` streams LLM responses from producer (HTTP handler) to consumer (renderer)
3. **Async Traits:** `#[async_trait]` macro enables async methods in the `Client` trait

**Sources:** [Cargo.toml:31,25-27,35,18](), [src/config/mod.rs:1-50]()

---

## Cryptographic and Security Dependencies

Security-sensitive operations use specialized cryptographic libraries.

### Security Dependencies

```toml
rustls = "0.23.28"             # Modern TLS implementation
rustls-native-certs = "0.8.1"  # System certificate store
sha2 = "0.10.9"                # SHA-256 hashing
hmac = "0.12.1"                # HMAC authentication
base64 = "0.22.1"              # Base64 encoding
```

### Security Architecture

```mermaid
graph TB
    subgraph "TLS Layer"
        rustls_core["rustls 0.23.28<br/>Modern TLS 1.2/1.3"]
        native_certs["rustls-native-certs<br/>System CA certificates"]
        webpki["rustls-webpki 0.103.3<br/>Certificate validation"]
        ring["ring 0.17.14<br/>Cryptographic primitives"]
    end
    
    subgraph "Authentication"
        hmac_lib["hmac 0.12.1<br/>HMAC-SHA256"]
        sha2_lib["sha2 0.10.9<br/>SHA-256 hashing"]
        aws_signing["AWS Signature V4<br/>Bedrock authentication"]
    end
    
    subgraph "Encoding"
        base64_lib["base64 0.22.1<br/>Image encoding"]
        urlencoding["urlencoding 2.1.3<br/>URL encoding"]
    end
    
    subgraph "Provider Integration"
        reqwest_tls["reqwest with rustls<br/>HTTPS connections"]
        bedrock_auth["BedrockClient<br/>HMAC authentication"]
        vertexai_auth["VertexAIClient<br/>OAuth2 tokens"]
    end
    
    rustls_core --> native_certs
    rustls_core --> webpki
    webpki --> ring
    
    hmac_lib --> sha2_lib
    sha2_lib --> aws_signing
    
    reqwest_tls --> rustls_core
    bedrock_auth --> hmac_lib
    
    base64_lib --> reqwest_tls
```

**Security Features:**

| Component | Library | Purpose | Usage |
|-----------|---------|---------|-------|
| HTTPS | `rustls` | TLS encryption | All LLM provider API calls |
| Certificate validation | `rustls-native-certs` | System trust store | Certificate verification |
| AWS signing | `hmac` + `sha2` | Bedrock authentication | AWS Signature V4 |
| Image encoding | `base64` | Vision model input | Base64-encoded images |
| URL safety | `urlencoding` | Path encoding | File paths in URLs |

**Sources:** [Cargo.toml:72-75,42,51,33,53](), [src/client/bedrock.rs:1-100]()

---

## Utility and Helper Dependencies

Various specialized libraries provide utility functionality.

### Utility Dependencies Table

| Category | Library | Version | Purpose |
|----------|---------|---------|---------|
| **Error Handling** | `anyhow` | 1.0.98 | Flexible error types with context |
| **Logging** | `log` | 0.4.27 | Logging facade |
| | `simplelog` | 0.12.2 | Simple logging implementation |
| **Text Processing** | `fancy-regex` | 0.14.0 | Advanced regex with lookahead |
| | `unicode-segmentation` | 1.12.0 | Grapheme and word boundaries |
| | `shell-words` | 1.1.0 | Shell command parsing |
| **File System** | `dirs` | 6.0.0 | Standard directories (config, data) |
| | `path-absolutize` | 3.1.1 | Path canonicalization |
| | `walkdir` | 2.5.0 | Recursive directory traversal |
| **Time** | `chrono` | 0.4.41 | Date and time handling |
| | `time` | 0.3.41 | Time formatting macros |
| **System** | `which` | 8.0.0 | Executable path lookup |
| | `os_info` | 3.12.0 | OS detection and info |
| | `sys-locale` | 0.3.2 | System locale detection |
| **Clipboard** | `arboard` | 3.6.0 | Cross-platform clipboard |
| **Terminal** | `is-terminal` | 0.4.16 | TTY detection |
| | `terminal-colorsaurus` | 0.4.8 | Terminal color capabilities |

### Error Handling Pattern

```mermaid
graph LR
    result["Result<T>"]
    anyhow_error["anyhow::Error"]
    context["context method"]
    bail["bail! macro"]
    
    result -->|"?"| anyhow_error
    anyhow_error --> context
    anyhow_error --> bail
```

**Error Handling Example:**

```rust
use anyhow::{Context, Result, bail};

fn load_config() -> Result<Config> {
    let path = config_path()
        .context("Failed to determine config path")?;
    
    let contents = std::fs::read_to_string(&path)
        .context("Failed to read config file")?;
    
    if contents.is_empty() {
        bail!("Config file is empty");
    }
    
    serde_yaml::from_str(&contents)
        .context("Failed to parse YAML")
}
```

**Sources:** [Cargo.toml:14-70](), [src/config/mod.rs:1-50]()

---

## Build Configuration and Optimization

AIChat uses specific build settings for release optimization.

### Release Profile

```toml
[profile.release]
lto = true          # Link-time optimization
strip = true        # Strip debug symbols
opt-level = "z"     # Optimize for binary size
```

### Platform-Specific Dependencies

```toml
[target.'cfg(target_os = "macos")'.dependencies]
crossterm = { version = "0.28.1", features = ["use-dev-tty"] }

[target.'cfg(target_os = "linux")'.dependencies]
arboard = { version = "3.6.0", features = ["wayland-data-control"] }

[target.'cfg(not(any(target_os = "linux", ...)))'.dependencies]
arboard = { version = "3.6.0", default-features = false }
```

**Platform Optimizations:**

| Platform | Optimization | Reason |
|----------|-------------|--------|
| macOS | `use-dev-tty` feature | Better terminal control |
| Linux | `wayland-data-control` | Wayland clipboard support |
| Windows | Default features | Standard Windows APIs |

**Sources:** [Cargo.toml:95-99,82-89]()

---

## Dependency Update Strategy

AIChat follows semantic versioning and maintains compatibility with stable dependency versions:

1. **Major dependencies** (tokio, reqwest, serde): Updated cautiously with thorough testing
2. **Provider-specific libs** (aws-smithy-eventstream): Updated to support new provider features
3. **Utility libraries**: Updated regularly for bug fixes and improvements
4. **Security patches**: Applied immediately for all dependencies

**Dependency Audit:**
```bash
# Check for security vulnerabilities
cargo audit

# Update dependencies within semantic version constraints
cargo update

# Check outdated dependencies
cargo outdated
```

**Sources:** [Cargo.toml:1-99]()

---

## Client System Architecture

The client system is the foundation for integrating LLM providers. All providers implement a common `Client` trait that defines standard operations.

### Client Trait Overview

The `Client` trait defines the interface all provider implementations must follow:

```mermaid
graph TB
    ClientTrait["pub trait Client<br/>src/client/common.rs:38"]
    
    subgraph "Core API Methods"
        ChatComp["chat_completions<br/>Input -> ChatCompletionsOutput"]
        ChatStream["chat_completions_streaming<br/>Input, SseHandler"]
        Embeddings["embeddings<br/>EmbeddingsData -> Vec&lt;Vec&lt;f32&gt;&gt;"]
        Rerank["rerank<br/>RerankData -> RerankOutput"]
    end
    
    subgraph "Internal Implementations"
        ChatInner["chat_completions_inner<br/>ReqwestClient, ChatCompletionsData"]
        StreamInner["chat_completions_streaming_inner<br/>ReqwestClient, SseHandler, ChatCompletionsData"]
        EmbedInner["embeddings_inner<br/>ReqwestClient, EmbeddingsData"]
        RerankInner["rerank_inner<br/>ReqwestClient, RerankData"]
    end
    
    subgraph "Request Building"
        BuildClient["build_client -> ReqwestClient<br/>line 51"]
        PatchReq["patch_request_data<br/>line 160"]
        ReqBuilder["request_builder -> RequestBuilder<br/>line 151"]
    end
    
    subgraph "Metadata Accessors"
        GlobalCfg["global_config -> GlobalConfig"]
        ExtraCfg["extra_config -> ExtraConfig"]
        PatchCfg["patch_config -> RequestPatch"]
        Name["name -> &str"]
        Model["model -> &Model"]
        ModelMut["model_mut -> &mut Model"]
    end
    
    ClientTrait --> ChatComp
    ClientTrait --> ChatStream
    ClientTrait --> Embeddings
    ClientTrait --> Rerank
    
    ChatComp --> ChatInner
    ChatStream --> StreamInner
    Embeddings --> EmbedInner
    Rerank --> RerankInner
    
    ClientTrait --> BuildClient
    ClientTrait --> PatchReq
    ClientTrait --> ReqBuilder
    
    ClientTrait --> GlobalCfg
    ClientTrait --> ExtraCfg
    ClientTrait --> PatchCfg
    ClientTrait --> Name
    ClientTrait --> Model
    ClientTrait --> ModelMut
```

**Sources:** [src/client/common.rs:38-192]()

### Client Registration System

AIChat uses a macro-based registration system (`register_client!`) to register providers at compile time. The macro generates:

- `ClientConfig` enum with variants for each provider
- `create_client_config()` function to interactively create configurations
- `list_client_types()` function to enumerate available providers

```mermaid
graph TD
    RegMacro["register_client! macro<br/>src/client/macros.rs"]
    
    subgraph "Client Implementations"
        OpenAI["src/client/openai.rs<br/>OpenAIClient"]
        OpenAICompat["src/client/openai_compatible.rs<br/>OpenAICompatibleClient"]
        Gemini["src/client/gemini.rs<br/>GeminiClient"]
        Claude["src/client/claude.rs<br/>ClaudeClient"]
        Cohere["src/client/cohere.rs<br/>CohereClient"]
        Azure["src/client/azure_openai.rs<br/>AzureOpenAIClient"]
        Vertex["src/client/vertexai.rs<br/>VertexAIClient"]
        Bedrock["src/client/bedrock.rs<br/>BedrockClient"]
    end
    
    subgraph "Generated Types"
        ConfigEnum["ClientConfig enum<br/>OpenAIConfig variant<br/>GeminiConfig variant<br/>..."]
        CreateFn["create_client_config<br/>async fn"]
        ListProviders["list_client_types<br/>fn -> Vec&lt;&str&gt;"]
    end
    
    RegMacro --> OpenAI
    RegMacro --> OpenAICompat
    RegMacro --> Gemini
    RegMacro --> Claude
    RegMacro --> Cohere
    RegMacro --> Azure
    RegMacro --> Vertex
    RegMacro --> Bedrock
    
    OpenAI --> ConfigEnum
    OpenAICompat --> ConfigEnum
    Gemini --> ConfigEnum
    Claude --> ConfigEnum
    Cohere --> ConfigEnum
    Azure --> ConfigEnum
    Vertex --> ConfigEnum
    Bedrock --> ConfigEnum
    
    ConfigEnum --> CreateFn
    ConfigEnum --> ListProviders
```

Registration syntax in practice:

```rust
// src/client/mod.rs
register_client!(
    (openai, "openai", OpenAIConfig, OpenAIClient),
    (gemini, "gemini", GeminiConfig, GeminiClient),
    (claude, "claude", ClaudeConfig, ClaudeClient),
    // ... more providers
);
```

Each tuple contains:
1. **Module name** - Rust module identifier (e.g., `openai`)
2. **String identifier** - User-facing name (e.g., `"openai"`)
3. **Config struct** - Configuration type (e.g., `OpenAIConfig`)
4. **Client struct** - Implementation type (e.g., `OpenAIClient`)

**Sources:** [src/client/common.rs:1-677]()

---

## Adding a New LLM Provider

There are two approaches to adding a new provider:

### Approach 1: OpenAI-Compatible Provider

If the provider uses an OpenAI-compatible API, simply add it to the `OPENAI_COMPATIBLE_PROVIDERS` list:

```mermaid
graph TD
    AddProvider["Add to OPENAI_COMPATIBLE_PROVIDERS"]
    DefineEntry["Define tuple:<br/>(name, api_base_url)"]
    UpdateModels["Add models to models.yaml<br/>under provider name"]
    Test["Test with aichat --list-models"]
    
    AddProvider --> DefineEntry
    DefineEntry --> UpdateModels
    UpdateModels --> Test
```

Example entry in [src/client/mod.rs:36-62]():

```rust
pub const OPENAI_COMPATIBLE_PROVIDERS: [(&str, &str); 18] = [
    ("groq", "https://api.groq.com/openai/v1"),
    ("deepseek", "https://api.deepseek.com"),
    // Add your provider here
];
```

This approach requires no Rust code - just add the provider name and API base URL, then define models in `models.yaml`.

**Sources:** [src/client/mod.rs:36-62]()

### Approach 2: Native Provider Implementation

For providers with unique APIs (non-OpenAI-compatible), implement a native client:

```mermaid
graph TB
    Step1["1. Create module<br/>src/client/provider_name.rs"]
    Step2["2. Define Config struct<br/>ProviderNameConfig"]
    Step3["3. Define Client struct<br/>ProviderNameClient"]
    Step4["4. Implement Client trait"]
    Step5["5. Add to register_client! macro"]
    Step6["6. Add models to models.yaml"]
    
    subgraph "Implement Client Trait Methods"
        ImplChat["chat_completions_inner"]
        ImplStream["chat_completions_streaming_inner"]
        ImplEmbed["embeddings_inner (optional)"]
        ImplRerank["rerank_inner (optional)"]
    end
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> ImplChat
    Step4 --> ImplStream
    Step4 --> ImplEmbed
    Step4 --> ImplRerank
    ImplChat --> Step5
    ImplStream --> Step5
    ImplEmbed --> Step5
    ImplRerank --> Step5
    Step5 --> Step6
```

**Sources:** [src/client/common.rs:38-192](), [src/client/mod.rs:15-34]()

### Implementation Template

Here's the structure for a new native provider:

**1. Configuration Struct**

```rust
#[derive(Debug, Clone, Deserialize, Default)]
pub struct MyProviderConfig {
    pub name: Option<String>,
    pub api_key: Option<String>,
    pub api_base: Option<String>,
    pub models: Vec<ModelData>,
    #[serde(default)]
    pub extra: ExtraConfig,
    #[serde(default)]
    pub patch: RequestPatch,
}
```

**2. Client Struct**

```rust
#[derive(Debug, Clone)]
pub struct MyProviderClient {
    global_config: GlobalConfig,
    config: MyProviderConfig,
    model: Model,
}
```

**3. Implement Client Trait**

The core methods to implement:

```rust
#[async_trait::async_trait]
impl Client for MyProviderClient {
    fn global_config(&self) -> &GlobalConfig {
        &self.global_config
    }

    fn extra_config(&self) -> Option<&ExtraConfig> {
        Some(&self.config.extra)
    }

    fn patch_config(&self) -> Option<&RequestPatch> {
        Some(&self.config.patch)
    }

    fn name(&self) -> &str {
        self.config.name.as_deref().unwrap_or(Self::NAME)
    }

    fn model(&self) -> &Model {
        &self.model
    }

    fn model_mut(&mut self) -> &mut Model {
        &mut self.model
    }

    async fn chat_completions_inner(
        &self,
        client: &ReqwestClient,
        data: ChatCompletionsData,
    ) -> Result<ChatCompletionsOutput> {
        // Build request
        let request_data = build_request_data(self, &data)?;
        let builder = self.request_builder(client, request_data);
        
        // Send request and parse response
        chat_completions(builder, &self.model).await
    }

    async fn chat_completions_streaming_inner(
        &self,
        client: &ReqwestClient,
        handler: &mut SseHandler,
        data: ChatCompletionsData,
    ) -> Result<()> {
        // Build request
        let request_data = build_request_data(self, &data)?;
        let builder = self.request_builder(client, request_data);
        
        // Stream response
        chat_completions_streaming(builder, handler, &self.model).await
    }
}
```

**4. Helper Functions**

Implement provider-specific request/response handling:

```rust
fn build_request_data(
    client: &MyProviderClient,
    data: &ChatCompletionsData,
) -> Result<RequestData> {
    let api_key = client.config.api_key.clone()
        .or_else(|| std::env::var("MY_PROVIDER_API_KEY").ok())
        .ok_or_else(|| anyhow!("Missing API key"))?;
    
    let url = format!("{}/chat/completions", 
        client.config.api_base.as_deref().unwrap_or("https://api.myprovider.com"));
    
    let body = json!({
        "model": client.model.name(),
        "messages": data.messages,
        "temperature": data.temperature,
        "stream": data.stream,
    });
    
    let mut request_data = RequestData::new(url, body);
    request_data.bearer_auth(api_key);
    
    Ok(request_data)
}
```

**5. Register the Client**

Add to [src/client/mod.rs:15-34]():

```rust
register_client!(
    // ... existing clients
    (myprovider, "myprovider", MyProviderConfig, MyProviderClient),
);
```

**Sources:** [src/client/common.rs:38-192](), [src/client/mod.rs:15-34]()

---

## Request Pipeline and Patching System

AIChat provides a sophisticated request patching system that allows modifying API requests at runtime without changing code.

### Request Flow

The request pipeline transforms high-level `Input` into provider-specific HTTP requests through multiple stages:

```mermaid
graph TD
    Input["Input<br/>src/config/input.rs"]
    PrepareData["Input::prepare_completion_data<br/>returns ChatCompletionsData"]
    BuildReq["Provider-specific<br/>build_request_data fn"]
    CreateReqData["RequestData::new<br/>url, headers, body"]
    
    subgraph "Patching Layers"
        ModelPatch["1. Model.patch<br/>from models.yaml"]
        ConfigPatch["2. RequestPatch<br/>from config.yaml"]
        EnvPatch["3. Env var patch<br/>AICHAT_PATCH_*"]
    end
    
    ApplyPatch["Client::patch_request_data<br/>line 160"]
    ApplyMethod["RequestData::apply_patch<br/>line 261"]
    IntoBuilder["RequestData::into_builder<br/>creates reqwest::RequestBuilder"]
    SendReq["HTTP POST request"]
    
    Input --> PrepareData
    PrepareData --> BuildReq
    BuildReq --> CreateReqData
    CreateReqData --> ApplyPatch
    
    ApplyPatch --> ModelPatch
    ModelPatch --> ConfigPatch
    ConfigPatch --> EnvPatch
    EnvPatch --> ApplyMethod
    
    ApplyMethod --> IntoBuilder
    IntoBuilder --> SendReq
```

**Sources:** [src/client/common.rs:151-192](), [src/client/common.rs:215-278]()

### RequestData Structure

The `RequestData` struct ([src/client/common.rs:215-278]()) encapsulates all HTTP request components:

```rust
pub struct RequestData {
    pub url: String,                          // API endpoint
    pub headers: IndexMap<String, String>,    // HTTP headers
    pub body: Value,                          // JSON request body
}
```

**Key Methods:**

| Method | Purpose | Line |
|--------|---------|------|
| `RequestData::new(url, body)` | Create new request with URL and JSON body | 222 |
| `bearer_auth(token)` | Add `Authorization: Bearer {token}` header | 233 |
| `header(key, value)` | Add custom HTTP header | 241 |
| `apply_patch(patch)` | Apply JSON merge patch to modify request | 261 |
| `into_builder(client)` | Convert to `reqwest::RequestBuilder` | 249 |

The `apply_patch` method supports three patch operations:
- **URL override**: `{"url": "https://..."}`
- **Body merge**: `{"body": {...}}` - uses JSON merge patch
- **Header modification**: `{"headers": {"X-Custom": "value"}}` or `{"headers": {"Remove": null}}`

**Sources:** [src/client/common.rs:215-278]()

### Patching Mechanism

The patching system uses JSON merge patches and supports three levels:

**Level 1: Model-specific patches** (in `models.yaml`):

```yaml
- provider: myprovider
  models:
  - name: my-model
    patch:
      body:
        extra_param: value
```

**Level 2: Configuration patches** (in `config.yaml`):

```yaml
clients:
- type: myprovider
  patch:
    chat_completions:
      ".*":  # regex pattern matching model names
        body:
          custom_field: value
```

**Level 3: Environment variable patches**:

```bash
export AICHAT_PATCH_MYPROVIDER_CHAT_COMPLETIONS='{"body": {"field": "value"}}'
```

The `patch_request_data` method in [src/client/common.rs:160-191]() applies patches in priority order.

**Sources:** [src/client/common.rs:160-191](), [src/client/common.rs:261-277]()

---

## Creating Custom Functions

Custom functions extend agent capabilities by allowing them to execute external tools and scripts. Functions are declared in JSON files and executed as external processes.

### Function Declaration Format

Functions are defined in `~/.config/aichat/functions.json` or agent-specific JSON files:

```json
{
  "declarations": [
    {
      "name": "execute_command",
      "description": "Execute a shell command and return output",
      "parameters": {
        "type": "object",
        "properties": {
          "command": {
            "type": "string",
            "description": "The shell command to execute"
          }
        },
        "required": ["command"]
      },
      "agent": false
    }
  ]
}
```

The declaration follows OpenAI's function calling schema with an additional `agent` field:
- `agent: false` - Standalone function (executable name matches `name` field)
- `agent: true` - Agent-specific function (executable is agent name, receives function name as argument)

**Sources:** See [Function Calling and Tool Execution](#8.3) for detailed function execution details.

### Function Implementation Types

Function execution differs based on the `agent` field in the declaration:

```mermaid
graph TB
    LLMCall["LLM generates ToolCall<br/>name + JSON args"]
    EvalTool["eval_tool_calls<br/>src/function.rs"]
    CheckAgent{"agent field<br/>in declaration?"}
    
    subgraph "Standalone Functions"
        StandaloneExec["run_llm_function<br/>executable: function_name"]
        StandaloneEnv["Environment:<br/>LLM_OUTPUT=/tmp/file<br/>STDIN: JSON args"]
        StandaloneSearch["Search paths:<br/>1. ~/.config/aichat/functions/<br/>2. PATH"]
    end
    
    subgraph "Agent Functions"
        AgentExec["run_llm_function<br/>executable: agent_name<br/>arg1: function_name"]
        AgentEnv["Environment:<br/>LLM_OUTPUT=/tmp/file<br/>LLM_AGENT_VAR_*=value<br/>STDIN: JSON args"]
        AgentSearch["Search paths:<br/>1. ~/.config/aichat/functions/<br/>2. PATH"]
    end
    
    LLMCall --> EvalTool
    EvalTool --> CheckAgent
    CheckAgent -->|"agent: false"| StandaloneExec
    CheckAgent -->|"agent: true"| AgentExec
    
    StandaloneExec --> StandaloneEnv
    StandaloneExec --> StandaloneSearch
    AgentExec --> AgentEnv
    AgentExec --> AgentSearch
```

**Sources:** See [Function Calling and Tool Execution](#8.3) for the `run_llm_function` implementation.

### Function Implementation Script

A function implementation is an executable (script or binary) in your `PATH` or `~/.config/aichat/functions/` directory.

**Standalone function** (`execute_command`):

```bash
#!/usr/bin/env bash
# File: ~/.config/aichat/functions/execute_command

# Read JSON arguments from stdin
read -r json_args

# Parse command argument
command=$(echo "$json_args" | jq -r '.command')

# Execute and capture output
output=$(eval "$command" 2>&1)

# Write result to LLM_OUTPUT file
echo "$output" > "$LLM_OUTPUT"
```

**Agent-specific function** (`myagent execute_task`):

```bash
#!/usr/bin/env bash
# File: ~/.config/aichat/functions/myagent

# Agent variables available as environment variables
echo "Agent workspace: $LLM_AGENT_VAR_WORKSPACE"

# Read function name and args
function_name="$1"
shift
read -r json_args

case "$function_name" in
  execute_task)
    task=$(echo "$json_args" | jq -r '.task')
    # ... implementation ...
    echo "Result" > "$LLM_OUTPUT"
    ;;
  *)
    echo "Unknown function: $function_name" >&2
    exit 1
    ;;
esac
```

The function receives:
- **STDIN**: JSON object with function arguments
- **Environment**:
  - `LLM_OUTPUT`: Path to temporary file where function writes output
  - `LLM_AGENT_VAR_*`: Agent variables (for agent functions)
- **Arguments**: Function name (for agent functions)

**Sources:** See [Function Calling and Tool Execution](#10.1) for execution details.

---

## Custom Document Loaders for RAG

The RAG system supports extending document loading capabilities through the `DocumentLoader` trait. This allows adding support for new file formats and data sources.

### Document Loader Architecture

```mermaid
graph TB
    RagLoad["Rag::sync<br/>src/rag/mod.rs"]
    CreateLoader["create_loader<br/>src/rag/loader.rs"]
    
    subgraph "Built-in Loaders"
        FileLoader["FileSystemLoader<br/>local files"]
        URLLoader["UrlLoader<br/>HTTP/HTTPS"]
        GitLoader["GitLoader<br/>git:// protocol"]
        GlobLoader["GlobLoader<br/>glob:// patterns"]
    end
    
    subgraph "Loader Trait"
        LoaderTrait["pub trait DocumentLoader"]
        FetchMethod["fetch<br/>source -> Vec&lt;Document&gt;"]
        IsMatchMethod["is_match<br/>check if source supported"]
    end
    
    RagLoad --> CreateLoader
    CreateLoader --> FileLoader
    CreateLoader --> URLLoader
    CreateLoader --> GitLoader
    CreateLoader --> GlobLoader
    
    FileLoader -.implements.-> LoaderTrait
    URLLoader -.implements.-> LoaderTrait
    GitLoader -.implements.-> LoaderTrait
    GlobLoader -.implements.-> LoaderTrait
    
    LoaderTrait --> FetchMethod
    LoaderTrait --> IsMatchMethod
```

### Implementing a Custom Loader

To add support for a new source type (e.g., database, cloud storage):

**Step 1: Create Loader Struct**

```rust
// src/rag/loader.rs or your custom module
pub struct DatabaseLoader {
    connection_string: String,
}

impl DatabaseLoader {
    pub fn new(connection_string: String) -> Self {
        Self { connection_string }
    }
}
```

**Step 2: Implement DocumentLoader Trait**

```rust
use async_trait::async_trait;

#[async_trait]
impl DocumentLoader for DatabaseLoader {
    fn is_match(&self, source: &str) -> bool {
        // Check if source uses your protocol
        source.starts_with("db://") || source.starts_with("database://")
    }
    
    async fn fetch(&self, source: &str) -> Result<Vec<Document>> {
        // Parse connection string and query
        let query = extract_query_from_source(source)?;
        
        // Connect to database
        let client = connect_to_db(&self.connection_string).await?;
        
        // Fetch documents
        let rows = client.query(&query).await?;
        
        // Convert to Document structs
        let documents = rows.into_iter().map(|row| {
            Document {
                path: format!("db://{}", row.id),
                content: row.content,
                metadata: HashMap::new(),
            }
        }).collect();
        
        Ok(documents)
    }
}
```

**Step 3: Register Loader**

Add to the `create_loader` function in `src/rag/loader.rs`:

```rust
pub fn create_loader(source: &str) -> Box<dyn DocumentLoader> {
    if source.starts_with("db://") {
        Box::new(DatabaseLoader::new(
            std::env::var("DATABASE_URL").unwrap()
        ))
    } else if source.starts_with("http://") || source.starts_with("https://") {
        Box::new(UrlLoader)
    } else if source.starts_with("git://") {
        Box::new(GitLoader)
    } // ... other loaders
    else {
        Box::new(FileSystemLoader)
    }
}
```

### Document Structure

The `Document` type returned by loaders:

```rust
pub struct Document {
    pub path: String,          // Unique identifier
    pub content: String,       // Text content to index
    pub metadata: HashMap<String, String>,  // Optional metadata
}
```

Documents are processed through:
1. **Text splitting** - `Splitter` breaks into chunks
2. **Embedding** - LLM embedding model vectorizes chunks
3. **Indexing** - Dual indexing (HNSW vector index + BM25 keyword index)

### Supported Sources by Default

| Source Type | Protocol | Loader | Example |
|-------------|----------|--------|---------|
| Local files | File paths | `FileSystemLoader` | `/path/to/file.txt` |
| HTTP/HTTPS | `http://`, `https://` | `UrlLoader` | `https://example.com/doc.html` |
| Git repositories | `git://` | `GitLoader` | `git://github.com/user/repo` |
| Glob patterns | `glob://` | `GlobLoader` | `glob://**/*.md` |

**Sources:** See [RAG System](#9) for complete RAG architecture.

---

## Development Workflow

### Building the Project

```bash
# Clone repository
git clone https://github.com/sigoden/aichat.git
cd aichat

# Build in development mode
cargo build

# Build optimized release
cargo build --release

# Run without installing
cargo run -- --help
```

**Sources:** [Cargo.toml:1-99]()

### Key Dependencies

The project uses these major dependencies ([Cargo.toml:13-70]()):

| Crate | Version | Purpose |
|-------|---------|---------|
| `clap` | 4.4.8 | CLI argument parsing with derive macros |
| `reqwest` | 0.12.0 | Async HTTP client for API calls |
| `reqwest-eventsource` | 0.6.0 | Server-Sent Events (SSE) streaming |
| `reedline` | 0.40.0 | Advanced REPL with history and completion |
| `tokio` | 1.34.0 | Async runtime with multi-threading |
| `serde`/`serde_json`/`serde_yaml` | Latest | Serialization/deserialization |
| `syntect` | 5.0.0 | Syntax highlighting for code blocks |
| `hnsw_rs` | 0.3.0 | HNSW vector similarity search (RAG) |
| `bm25` | 2.0.1 | BM25 keyword search (RAG) |
| `hyper`/`hyper-util` | 1.0 | HTTP server foundation |
| `async-trait` | 0.1.74 | Async trait method support |

**Sources:** [Cargo.toml:13-76]()

### Adding Dependencies

When adding new functionality:

1. Add crate to `Cargo.toml`:
   ```toml
   [dependencies]
   my-crate = "1.0"
   ```

2. Use feature flags for optional dependencies:
   ```toml
   [dependencies]
   optional-crate = { version = "1.0", optional = true }
   
   [features]
   my-feature = ["optional-crate"]
   ```

### Testing

```bash
# Run all tests
cargo test

# Run specific test
cargo test test_name

# Run with logging
RUST_LOG=debug cargo test test_name -- --nocapture
```

### Debugging

Enable debug logging to trace execution:

```bash
# Set log level for entire crate
export RUST_LOG=aichat=debug

# Module-specific logging
export RUST_LOG=aichat::client=debug,aichat::rag=debug

# Trace level for verbose output
export RUST_LOG=aichat::function=trace

# Run with logging
cargo run -- [args]
```

The codebase uses the `log` crate with `debug!()` and `trace!()` macros. Key instrumented areas:

**Client Requests:**
- Request data logged at [src/client/common.rs:251]() before sending
- Response parsing and error handling

**Configuration:**
- Config file loading and validation
- State transitions (Role/Session/Agent/RAG switching)

**Function Execution:**
- Tool call evaluation and results
- External process execution

**RAG Operations:**
- Document loading and splitting
- Embedding generation
- Index queries and results

Use `RUST_BACKTRACE=1` for stack traces on errors:

```bash
RUST_BACKTRACE=1 cargo run -- [args]
```

**Sources:** [Cargo.toml:39-40](), [src/client/common.rs:251]()

---

## Contributing Guidelines

### Code Organization

Follow these patterns when adding new code:

1. **Client implementations** go in `src/client/provider_name.rs`
2. **Configuration types** are defined in provider modules
3. **Shared utilities** go in `src/utils/`
4. **Model definitions** go in `models.yaml`, not code

### Error Handling

The codebase uses `anyhow::Result` for error handling:

```rust
use anyhow::{bail, Context, Result};

fn my_function() -> Result<T> {
    let value = operation()
        .context("Failed to perform operation")?;
    
    if !value.is_valid() {
        bail!("Invalid value");
    }
    
    Ok(value)
}
```

Use `.context()` to add context to errors and `bail!()` for immediate error returns.

**Sources:** [src/client/common.rs:10]()

### Async/Await Patterns

All LLM client methods are async. Use the `async-trait` crate for trait implementations:

```rust
#[async_trait::async_trait]
impl Client for MyClient {
    async fn chat_completions_inner(
        &self,
        client: &ReqwestClient,
        data: ChatCompletionsData,
    ) -> Result<ChatCompletionsOutput> {
        // Implementation
    }
}
```

**Sources:** [src/client/common.rs:37]()

### Model Catalog Updates

When adding models to `models.yaml`, include:

```yaml
- provider: provider-name
  models:
  - name: model-name
    max_input_tokens: 128000
    max_output_tokens: 4096
    supports_vision: false  # or true
    input_price: 0.0
    output_price: 0.0
```

For vision models, set `supports_vision: true`. For embedding models, set `type: "embedding"`.

---

## Common Extension Patterns

### Adding a Configuration Option

1. Add field to relevant config struct with `#[serde(default)]`
2. Update config schema documentation
3. Add handling in the code that uses the config
4. Update `config-example.yaml` with the new option

### Adding a REPL Command

1. Add command definition in `src/repl/mod.rs`
2. Implement handler function
3. Add to command dispatcher
4. Update help text

### Adding Model Capabilities

If adding a new capability (e.g., audio support):

1. Add capability flag to `Model` struct
2. Update `models.yaml` schema
3. Add handling in input preparation
4. Update client implementations to support it

**Sources:** See [Model Selection and Management](#5.3) for model capabilities.

---

This guide covers the essential patterns for extending AIChat. For specific implementation details, refer to existing provider implementations in `src/client/` as examples.