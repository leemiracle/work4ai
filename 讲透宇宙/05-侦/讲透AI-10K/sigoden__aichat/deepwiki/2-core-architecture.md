<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 2 Core Architecture · fetched 2026-11-19 -->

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

