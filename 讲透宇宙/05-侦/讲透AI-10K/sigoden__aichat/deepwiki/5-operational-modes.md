<!-- source: DeepWiki mcp.deepwiki.com · repo sigoden/aichat · page 5 Operational Modes · fetched 2026-11-19 -->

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

