# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [cmd/server/main.go](cmd/server/main.go)
- [configs/config.yaml](configs/config.yaml)
- [internal/channel/websocket/channel.go](internal/channel/websocket/channel.go)
- [internal/config/config.go](internal/config/config.go)

</details>



HarnessClaw Engine is an LLM programming assistant backend built with Go [README.md:1-7](). It provides a robust infrastructure for multi-turn dialogues, complex tool orchestration, and a hierarchical multi-agent system [README.md:36-46](). The engine is designed to bridge natural language requests with precise code execution through a structured 5-phase query loop and a three-tier agent architecture [README.md:38-39]().

### System Dependency Flow

The system follows a strict unidirectional dependency flow to prevent circular references and maintain modularity: **Channel → Router → Engine → Provider / Tool** [README.md:34]().

```mermaid
graph TD
    subgraph "Channel Layer (External Access)"
        WS["websocket.Channel"]
        HTTP["api.ConsoleHandler"]
    end

    subgraph "Routing & Middleware"
        R["router.Router"]
        M["middleware.Chain"]
    end

    subgraph "Core Execution"
        E["engine.QueryEngine"]
        S["session.Manager"]
    end

    subgraph "Provider & Tools"
        P["provider.BifrostProvider"]
        T["tool.Registry"]
        SK["skill.Loader"]
    end

    WS --> R
    HTTP --> R
    R --> M
    M --> E
    E --> S
    E --> P
    E --> T
    T --> SK
```
**Sources:** [README.md:11-34](), [cmd/server/main.go:3-14](), [internal/channel/websocket/channel.go:34-35]()

---

### Three-Tier Agent Architecture

HarnessClaw implements a hierarchical agent structure (L1, L2, and L3) to handle tasks ranging from simple user interaction to complex, multi-step engineering workflows [README.md:39]().

1.  **L1 (Emma):** The primary entry point and persona. Emma handles user communication, summarizes results, and manages the top-level session [cmd/server/main.go:141-143]().
2.  **L2 (Specialists/Orchestrators):** Middle-tier agents responsible for planning and coordinating complex workflows. They use tools like `orchestrate` to break down tasks into executable plans [cmd/server/main.go:57-58]().
3.  **L3 (Workers):** Execution-focused agents that perform specific tasks (e.g., writing code, searching the web). They operate under strict "Task Contracts" enforced by the engine [cmd/server/main.go:149-152]().

For details on how these agents are defined and managed, see [Architecture Overview](#1.2).

---

### Key Capabilities

*   **5-Phase Query Loop:** A structured execution cycle comprising Preprocessing (Context Compaction), LLM Streaming, Error Recovery, Tool Execution, and Continuation Checks [README.md:38]().
*   **Skill System:** Dynamically loads executable capabilities from `SKILL.md` files, allowing the engine to extend its functionality via parameter substitution and priority overrides [README.md:42](), [cmd/server/main.go:168-171]().
*   **Permission Pipeline:** A 6-step gating mechanism (DenyRule, ToolCheckPerm, BypassMode, etc.) that evaluates tool execution safety based on 6 configurable modes [README.md:41]().
*   **Artifact System:** A pass-by-reference model for large data payloads (e.g., `ArtifactWrite`, `ArtifactRead`), preventing context window bloat by passing unique IDs to the LLM instead of raw content [cmd/server/main.go:144-148]().

---

### Code-to-Entity Mapping

The following diagrams illustrate how high-level system concepts map directly to specific packages and files within the `harnessclaw-engine` codebase.

#### Mapping: Interaction Space to Code Entities
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserMsg["User Prompt"]
        ToolReq["'Read file X'"]
        SkillReq["'Run skill Y'"]
    end

    subgraph "Code Entity Space (internal/)"
        Loop["engine.QueryEngine.RunLoop"]
        TPool["tool.Pool"]
        CmdReg["command.Registry"]
    end

    UserMsg -->|"processed by"| Loop
    ToolReq -->|"resolved in"| TPool
    SkillReq -->|"looked up in"| CmdReg
```
**Sources:** [internal/engine/queryloop.go:61-62](), [internal/tool/pool.go:78-79](), [internal/command/registry.go:58-59]()

#### Mapping: System Initialization to Startup Logic
```mermaid
graph TD
    subgraph "Main Startup (cmd/server/main.go)"
        Step4["bus := event.NewBus()"]
        Step5["registry := tool.NewRegistry()"]
        Step6["loader := skill.NewLoader()"]
        Step11["engine := engine.New()"]
    end

    subgraph "Subsystem Implementation"
        BusImpl["internal/event/bus.go"]
        RegImpl["internal/tool/registry.go"]
        LoadImpl["internal/skill/loader.go"]
        EngImpl["internal/engine/engine.go"]
    end

    Step4 -.-> BusImpl
    Step5 -.-> RegImpl
    Step6 -.-> LoadImpl
    Step11 -.-> EngImpl
```
**Sources:** [cmd/server/main.go:121-125](), [cmd/server/main.go:169-170](), [README.md:50-87]()

---

### Child Pages

*   **[Getting Started](#1.1)**: Instructions for environment setup, building the binary via `Makefile`, and understanding the 11-step startup sequence in `main.go`. For details, see [Getting Started](#1.1).
*   **[Architecture Overview](#1.2)**: Detailed breakdown of the three-tier agent hierarchy, package relationships, and the unidirectional dependency rule. For details, see [Architecture Overview](#1.2).

**Sources:** [README.md:89-132](), [cmd/server/main.go:3-14](), [configs/config.yaml:1-150]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [cmd/server/main.go](cmd/server/main.go)
- [configs/config.yaml](configs/config.yaml)
- [go.mod](go.mod)
- [go.sum](go.sum)
- [internal/channel/websocket/channel.go](internal/channel/websocket/channel.go)
- [internal/config/config.go](internal/config/config.go)

</details>



This page provides the technical requirements and procedures for setting up, configuring, and running the `harnessclaw-engine` server. It covers the build system, configuration schema, and the internal startup sequence within `main.go`.

## Setup and Build

The project uses a standard `Makefile` to manage the build lifecycle and quality gates. The primary output is a statically linked binary.

### Makefile Targets

| Target | Description |
| :--- | :--- |
| `make build` | Compiles the server binary into `./dist/harnessclaw-engine`. [Makefile:8-10]() |
| `make run` | Runs the server using the local developer config `configs/config_self.yaml`. [Makefile:13-14]() |
| `make test` | Executes the test suite with race detection enabled. [Makefile:17-18]() |
| `make test-cover` | Runs tests and generates an HTML coverage report (`coverage.html`). [Makefile:21-23]() |
| `make lint` | Runs `golangci-lint` for static analysis. [Makefile:26-27]() |
| `make vuln` | Runs `govulncheck` to identify known vulnerabilities in dependencies. [Makefile:43-44]() |

### Local Development Assets
The `.gitignore` specifies several local-only assets used during development, including `configs/config_self.yaml` and E2E probe binaries like `ask_e2e` and `subagent_e2e`. [.gitignore:9-17, 42-42]()

**Sources:** [Makefile:1-45](), [.gitignore:1-57]()

---

## Configuration

The engine is configured via a `config.yaml` file (loaded using Viper) and environment variables.

### Configuration Structure
The `Config` struct in `internal/config/config.go` defines the hierarchical settings for the server, LLM providers, tools, and session management. [internal/config/config.go:41-52]()

| Section | Key Settings |
| :--- | :--- |
| `server` | Host and Port for the primary service. [configs/config.yaml:6-8]() |
| `llm` | `default_provider` (e.g., "anthropic"), `max_retries`, and provider-specific API keys/URLs. [configs/config.yaml:18-35]() |
| `engine` | `max_turns` (limit for agent loops) and `auto_compact_threshold` for context management. [configs/config.yaml:38-41]() |
| `channels` | Configuration for `websocket`, `http`, and `feishu` entry points. [configs/config.yaml:49-83]() |
| `tools` | Enable/disable flags and timeouts for built-in tools like `bash` and `file_read`. [configs/config.yaml:86-116]() |
| `permission` | Global `mode` (e.g., `default`, `bypass`) and tool allow/deny lists. [configs/config.yaml:134-138]() |
| `skills` | Directories scanned for `SKILL.md` or `*.md` files. [internal/config/config.go:62-67]() |

### Validation Logic
The `Config.Validate()` method ensures critical parameters are within bounds before the server starts. For example, it checks that `server.port` is valid and `llm.default_provider` is not empty. [internal/config/config.go:15-38]()

**Sources:** [configs/config.yaml:1-138](), [internal/config/config.go:1-165]()

---

## Startup Sequence

The server entry point is `cmd/server/main.go`. It follows a strictly ordered initialization sequence to establish the dependency graph.

### Initialization Flow
1.  **Configuration**: Loads and validates the YAML config via `config.Load`. [cmd/server/main.go:85-96]()
2.  **Logging**: Initializes `zap.Logger` based on configured format and level. [cmd/server/main.go:98-103]()
3.  **Storage**: Opens the SQLite database specified in `session.DBPath` using `sqlitesess.New`. [cmd/server/main.go:112-118]()
4.  **Event Bus**: Creates the internal `event.Bus` for system-wide pub/sub. [cmd/server/main.go:121]()
5.  **Tool Registration**: Populates the `tool.Registry` with enabled tools like `bash`, `fileread`, and `artifacttool`. [cmd/server/main.go:124-166]()
6.  **Skill Loading**: The `skill.Loader` scans directories for `SKILL.md` files to register as prompt-based tools. [cmd/server/main.go:169-183]()
7.  **LLM Provider**: Initializes the Bifrost SDK adapter for the configured LLM backend. [cmd/server/main.go:9]()
8.  **Engine & Router**: Initializes the `QueryEngine`, `SessionManager`, and the `router` with middleware. [cmd/server/main.go:10-12]()

### System Initialization Diagram
This diagram maps the natural language startup steps to the specific code entities and packages initialized in `main.go`.

```mermaid
sequenceDiagram
    participant M as "cmd/server/main.go"
    participant C as "internal/config.Config"
    participant S as "internal/storage/sqlite.New"
    participant R as "internal/tool.Registry"
    participant SL as "internal/skill.Loader"
    participant SM as "internal/engine/session.Manager"
    participant RE as "internal/engine.QueryEngine"

    M->>C: "Load() & Validate()"
    M->>S: "New(cfg.Session.DBPath)"
    M->>R: "NewRegistry()"
    M->>R: "Register(builtInTools...)"
    M->>SL: "LoadAll()"
    M->>SM: "NewManager(store, ...)"
    M->>RE: "New(...)"
```
**Sources:** [cmd/server/main.go:1-183](), [internal/config/config.go:15-52](), [internal/channel/websocket/channel.go:67-79]()

---

## Session and Storage

The engine uses a session management system backed by a persistent SQLite store to maintain conversation history across restarts.

### Session Management
The `session.Manager` coordinates the lifecycle of agent interactions.
*   **Storage**: Always uses SQLite as the persistent backend, initialized early in the boot sequence. [cmd/server/main.go:112-118]()
*   **Cleanup**: Periodically removes idle sessions from memory based on the `idle_timeout` configuration. [cmd/server/main.go:78-79]()

### Storage Entity Mapping
This diagram bridges the conceptual "Session" to the implementation details across the session and storage packages.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Manager["internal/engine/session.Manager"]
        Store["internal/storage/sqlite.New"]
        WS["internal/channel/websocket.Channel"]
    end

    subgraph "Data Flow"
        Manager -- "Uses" --> Store
        WS -- "Interacts with" --> Manager
    end

    subgraph "Natural Language Concepts"
        Lifecycle["Session Lifecycle"]
        Persistence["SQLite Persistence"]
    end

    Lifecycle -.-> Manager
    Persistence -.-> Store
```
**Sources:** [cmd/server/main.go:112-118](), [internal/channel/websocket/channel.go:34-61]()

---

## Running the Server

Once built and configured, the server can be started. By default, it listens for WebSocket connections and HTTP API requests as defined in the configuration.

### Startup Command
```bash
./dist/harnessclaw-engine -config ./configs/config.yaml
```

### Channel Initialization
The server starts multiple communication channels in parallel:
*   **WebSocket**: Primary channel for real-time streaming and tool interaction. [configs/config.yaml:50-72]()
*   **HTTP**: Provides the management API and Console endpoints. [configs/config.yaml:73-77]()
*   **Console**: A dedicated API for agent management and monitoring. [configs/config.yaml:128-131]()

The server implements a graceful shutdown sequence, waiting for up to 30 seconds for active operations to complete before exiting. [cmd/server/main.go:75-76]()

**Sources:** [cmd/server/main.go:75-110](), [configs/config.yaml:1-138]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [internal/engine/engine.go](internal/engine/engine.go)
- [internal/router/router.go](internal/router/router.go)
- [pkg/types/message.go](pkg/types/message.go)

</details>



The HarnessClaw Engine is built on a modular, decoupled architecture designed to support complex multi-turn LLM interactions, autonomous tool execution, and multi-agent orchestration. The system follows a strict unidirectional dependency flow to ensure maintainability and prevent circular logic.

## Unidirectional Dependency Flow

The system is organized into layers where dependencies only point "downwards" or "inwards." This structure ensures that the core engine logic remains agnostic of the delivery protocol (WebSocket, HTTP, etc.) and that LLM providers can be swapped without affecting the orchestration logic.

### Dependency Layers

1.  **Channel Layer**: Entry points for external communication. They translate protocol-specific frames into standardized internal types `IncomingMessage` [pkg/types/message.go:47-77]().
2.  **Router Layer**: Orchestrates the flow between Channels and the Engine. It applies middleware (Auth, Rate Limiting, Logging) and handles the asynchronous forwarding of engine events back to the originating channel [internal/router/router.go:19-24]().
3.  **Engine Layer**: The core "brain" of the system. It manages the 5-phase query loop, session state, and context assembly [internal/engine/engine.go:1-3]().
4.  **Provider/Tool Layer**: Leaf nodes of the dependency graph. The Engine calls out to LLM Providers (via the Bifrost adapter) and executes Tools (Bash, File systems, etc.) [README.md:34-34]().

### Data Flow and Code Entities

The following diagram maps the logical flow of a user message through the primary code entities defined in the system.

**Diagram: Request Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "ChannelSpace [internal/channel]"
        WS["WebSocketChannel"]
        HTTP["HTTPChannel"]
    end

    subgraph "RouterSpace [internal/router]"
        R["router.Router"]
        M["middleware.Chain"]
        CH["router.coreHandler"]
    end

    subgraph "EngineSpace [internal/engine]"
        E["engine.Engine"]
        QL["queryloop.go"]
        S["session.Manager"]
    end

    subgraph "ExecutionSpace [internal/provider/tool]"
        P["provider.Bifrost"]
        T["tool.Registry"]
    end

    WS -->|"Handle(IncomingMessage)"| R
    HTTP -->|"Handle(IncomingMessage)"| R
    R --> M
    M -->|"coreHandler()"| CH
    CH -->|"ProcessMessage()"| E
    E --> QL
    QL <-->|"GetOrCreate"| S
    QL -->|"Call"| P
    QL -->|"Execute"| T
    
    QL -.->|"chan types.EngineEvent"| CH
    CH -.->|"SendEvent()"| WS
```
**Sources:** [README.md:11-32](), [internal/router/router.go:19-39](), [internal/router/router.go:52-138](), [internal/engine/engine.go:11-34]()

## Three-Tier Agent Hierarchy

The engine supports a hierarchical agent model that allows for task decomposition and specialized execution. This is referred to as the L1/L2/L3 architecture.

| Tier | Role | Description |
| :--- | :--- | :--- |
| **L1 (Emma)** | **Primary Interface** | The main entry point for the user. Handles general queries and delegates complex tasks to specialists. |
| **L2 (Specialists)** | **Orchestrators** | Domain-specific agents (e.g., Researcher, Developer) that plan and manage sub-tasks using `CoordinatorMode` [pkg/types/message.go:66-71](). |
| **L3 (Workers)** | **Task Execution** | Atomic agents designed to perform specific, narrow tasks with high precision and limited context. |

### Sub-Agent Execution Logic
When an agent at a higher tier needs assistance, it utilizes specialized tools to spawn sub-agents.
*   **SpawnSync**: The parent agent waits for the sub-agent to complete its task before continuing its own loop.
*   **Event Forwarding**: Events generated by L3 workers (such as tool calls or logs) are bubbled up through the hierarchy so the L1 agent can provide real-time observability to the user via the WebSocket protocol [README.md:39-39]().

## Major Package Relations

The codebase is structured to isolate side effects and maintain a clean core.

*   **`internal/channel`**: Defines the `Channel` interface. Implementations (like WebSocket) must handle the protocol-specific communication and provide a `SendEvent` method [internal/router/router.go:112-118]().
*   **`internal/router`**: Contains the `Router` struct which holds a registry of active channels. It uses a `coreHandler` to dispatch messages to the engine and handle special payloads like `ToolResult` or `PermissionResponse` [internal/router/router.go:52-69]().
*   **`internal/engine`**: Implements the `Engine` interface. The `ProcessMessage` function is the primary entry point for the 5-phase query loop [internal/engine/engine.go:12-15]().
*   **`pkg/types`**: Contains the shared data structures (e.g., `Message`, `ContentBlock`, `IncomingMessage`, `EngineEvent`) that allow different layers to communicate without tight coupling [pkg/types/message.go:1-44]().

### The Event Forwarding Pattern
A critical architectural detail is how the `Router` handles streaming events. To prevent blocking the communication channel's read loop (which must remain open to receive interrupts, tool results, or permission responses), the `Router` spawns a background goroutine to forward events from the `Engine` back to the `Channel`.

**Diagram: Asynchronous Event Forwarding**
```mermaid
sequenceDiagram
    participant C as channel.Channel
    participant R as router.Router
    participant E as engine.Engine

    C->>R: Handle(IncomingMessage)
    R->>E: ProcessMessage(sessionID, Message)
    activate E
    E-->>R: returns <-chan types.EngineEvent
    deactivate E

    Note over R: Spawns Background Goroutine [router.go:125]
    
    rect rgb(240, 240, 240)
        loop For each EngineEvent
            R->>C: SendEvent(sessionID, event)
        end
    end

    R-->>C: returns nil (ReadPump unblocked)
```
**Sources:** [internal/router/router.go:46-52](), [internal/router/router.go:120-135](), [pkg/types/message.go:47-77]()

## Core System Capabilities

*   **5-Phase Query Loop**: The engine operates in a loop consisting of Preprocessing (compaction), LLM Streaming, Error Recovery, Tool Execution, and Continuation checks [README.md:38-38]().
*   **Permission Pipeline**: A 6-step process gates every tool execution, allowing for fine-grained control ranging from `DenyRule` to `ModeDefault` [README.md:41-41]().
*   **Context Compaction**: When the token count exceeds the `auto_compact_threshold` (default 0.8), the engine summarizes history to prevent context window overflow [README.md:146-146]().
*   **Multi-Provider Bifrost**: An adapter layer that standardizes interactions across Anthropic, OpenAI, Bedrock, and Vertex [README.md:43-43]().

**Sources:** [README.md:9-47](), [internal/router/router.go:1-138](), [internal/engine/engine.go:1-34](), [pkg/types/message.go:1-108]()

---

# Page: Core Engine

# Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/l1.go](internal/engine/l1.go)
- [internal/engine/queryloop.go](internal/engine/queryloop.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/tool/specialists/specialists.go](internal/tool/specialists/specialists.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)

</details>



The `engine` package is the central nervous system of the HarnessClaw platform. It implements the `Engine` interface, which orchestrates the lifecycle of a conversation by bridging the LLM provider, the tool registry, and the session state.

The primary implementation is the `QueryEngine` [internal/engine/queryloop.go:89-161](), which manages the transition between natural language reasoning and structured code execution. It is wrapped by the `L1Engine` [internal/engine/l1.go:32-36]() to provide the user-facing "Emma" persona.

### Engine Overview

The `QueryEngine` maintains the state required to run complex, multi-turn agentic workflows. It is responsible for:
*   **Prompt Construction**: Using a modular `prompt.Builder` to assemble system instructions [internal/engine/queryloop.go:102]().
*   **State Management**: Interacting with the `session.Manager` to persist message history [internal/engine/queryloop.go:93]().
*   **Execution Gating**: Consulting the `permission.Checker` before allowing tool execution [internal/engine/queryloop.go:95]().
*   **Resource Optimization**: Triggering context compaction via the `Compactor` when token limits are approached [internal/engine/queryloop.go:94]().
*   **Multi-Agent Coordination**: Spawning and tracking sub-agents through the `agent.AgentSpawner` interface [internal/engine/subagent.go:49-188]().

#### Engine Components and Code Entities
The following diagram maps high-level engine responsibilities to their corresponding code entities.

**Diagram: Engine Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Input"]
        SystemInst["System Instructions"]
        LLMResp["LLM Reasoning/Tool Calls"]
    end

    subgraph "Code Entity Space (internal/engine)"
        QE["QueryEngine"]
        PB["prompt.Builder"]
        SM["session.Manager"]
        PC["permission.Checker"]
        TE["ToolExecutor"]
        L1["L1Engine Wrapper"]
    end

    UserMsg --> L1
    L1 --> QE
    QE --> PB
    PB --> SystemInst
    QE --> SM
    QE --> TE
    TE --> LLMResp
    LLMResp --> PC
    PC --> QE
```
Sources: [internal/engine/queryloop.go:89-161](), [internal/engine/l1.go:32-57](), [internal/engine/executor.go:25-45]()

---

### Core Subsystems

The engine's functionality is divided into four specialized subsystems, each detailed in its own child page.

#### [Query Loop](#2.1)
The `QueryEngine` executes a 5-phase loop for every user interaction: **Preprocess**, **LLM Call**, **Error Recovery**, **Tool Execution**, and **Continuation**. It handles the complexities of streaming responses and managing `MaxTurns` [internal/engine/queryloop.go:32]() to prevent infinite loops. The `L1Engine` enforces a smaller `MainAgentMaxTurns` (default 10) for the user-facing loop [internal/engine/l1.go:126-128]().

#### [Sub-Agent Execution](#2.2)
HarnessClaw uses a three-tier architecture (L1/L2/L3). The engine supports spawning sub-agents via `SpawnSync` [internal/engine/subagent.go:49](). This 14-step flow handles session isolation, tool filtering, and event forwarding. 
*   **L1 (Emma)**: Persona and clarification [internal/engine/l1.go:12-16]().
*   **L2 (Specialists)**: Orchestrators spawned via the `Specialists` tool [internal/tool/specialists/specialists.go:34-46]().
*   **L3 (Workers)**: Task-specific agents (e.g., developer, researcher) with strict input/output schemas [internal/engine/subagent.go:151-156]().

#### [Prompt Assembly](#2.3)
System prompts are dynamically assembled by the `prompt.Builder` [internal/engine/queryloop.go:102](). The builder uses a registry of sections to construct a context-aware environment. For sub-agents, the engine injects specialized preambles for artifact availability and task contracts [internal/engine/subagent.go:158-180]().

#### [Context Compaction](#2.4)
To stay within LLM context windows, the engine monitors the `AutoCompactThreshold` [internal/engine/queryloop.go:33](). When history exceeds this threshold, the `Compactor` summarizes older turns, which are then cached in a `promptCacheEntry` [internal/engine/queryloop.go:174-183]() to avoid redundant rebuilding.

---

### Data Flow: User Request to Tool Execution

The diagram below illustrates how a request flows through the `QueryEngine` and interacts with the multi-agent tiering system.

**Diagram: Request Execution Flow**
```mermaid
sequenceDiagram
    participant C as Client (WebSocket)
    participant L1 as L1Engine (Emma)
    participant QE as QueryEngine
    participant TE as ToolExecutor
    participant L as LLM Provider
    participant ST as Specialists Tool (L2)

    C->>L1: ProcessMessage(msg)
    L1->>QE: ProcessMessage(msg)
    QE->>L: ChatCompletionStream
    L-->>QE: ToolCall: Specialists(task)
    QE->>TE: ExecuteBatch([Specialists])
    TE->>ST: Execute(task)
    Note over ST: Calls QE.SpawnSync()
    ST-->>TE: ToolResult (Summary)
    TE-->>QE: ToolResult
    QE->>L: Continue Loop with Result
    L-->>QE: Final Text Response
    QE-->>C: EngineEvent (text)
```
Sources: [internal/engine/l1.go:168-174](), [internal/engine/executor.go:90-139](), [internal/tool/specialists/specialists.go:163-170](), [internal/engine/subagent.go:49-188]()

### Configuration
The engine behavior is tuned via `QueryEngineConfig` [internal/engine/queryloop.go:31-64]() and `L1Config` [internal/engine/l1.go:40-57](). 
*   **L1 Constraints**: Emma is restricted to a specific palette including `Specialists`, `WebSearch`, and `AskUserQuestion` [internal/engine/l1.go:78-90]().
*   **Tool Execution**: The `ToolExecutor` manages parallel execution for read-only tools and serial execution for state-changing tools [internal/engine/executor.go:97-136]().
*   **Client vs Server Tools**: `ClientTools: true` redirects execution to the frontend via `EngineEventToolCall` [internal/engine/queryloop.go:40](), [pkg/types/event.go:33]().

Sources: [internal/engine/queryloop.go:31-76](), [internal/engine/l1.go:78-138](), [internal/engine/executor.go:90-139]()

---

# Page: Query Loop

# Query Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/server/main_test.go](cmd/server/main_test.go)
- [internal/engine/l1.go](internal/engine/l1.go)
- [internal/engine/queryloop.go](internal/engine/queryloop.go)
- [internal/engine/queryloop_test.go](internal/engine/queryloop_test.go)
- [internal/tool/specialists/specialists.go](internal/tool/specialists/specialists.go)

</details>



The **Query Loop** is the heart of the `harnessclaw-engine`. It implements a robust, 5-phase execution cycle that transforms natural language input into actions and structured responses. The engine manages the transition between LLM reasoning, tool execution, and session state persistence while enforcing safety via permission gating.

## 5-Phase Execution Lifecycle

The `QueryEngine` executes a message through a state machine that persists until a terminal condition is met (e.g., the LLM stops, a turn limit is reached, or a fatal error occurs).

| Phase | Description | Key Code Entities |
| :--- | :--- | :--- |
| **1. Preprocess** | Assembles the system prompt, hydrates session history, and applies context compaction if thresholds are met. | `prompt.Builder`, `compact.Compactor` |
| **2. LLM Call** | Sends the context to the provider and streams the response. Handles transient network errors with exponential backoff. | `retryLLMCall`, `provider.Provider` |
| **3. Error Recovery** | Classifies LLM or stream errors. Determines if a retry is warranted or if the session should terminate. | `isRetryableError` |
| **4. Tool Execution** | Parses tool calls, checks permissions, and executes tools (either server-side or via client-side routing). | `permission.Checker`, `tool.Registry` |
| **5. Continuation** | Appends results to history and loops back to Phase 1 for the next "turn" until completion. | `QueryEngine.runLoop` |

### Data Flow and Entity Mapping

The following diagram bridges the conceptual phases to the specific Go types and functions responsible for them.

**Diagram: Query Loop Implementation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User Message"]
        FinalAns["Final Answer"]
    end

    subgraph "Code Entity Space (internal/engine)"
        PE["QueryEngine.ProcessMessage"]
        RL["QueryEngine.runLoop"]
        PB["prompt.Builder.Build"]
        RC["retryLLMCall"]
        ETC["QueryEngine.executeToolCalls"]
        PC["permission.Checker.Check"]
    end

    UserMsg --> PE
    PE --> RL
    
    subgraph "The 5-Phase Loop"
        RL --> PB
        PB --> RC
        RC --> ETC
        ETC -- "Gated by" --> PC
        PC -- "Loop Back" --> RL
    end

    RC -- "StopReason: end_turn" --> FinalAns
```

Sources: [internal/engine/queryloop.go:89-147](), [internal/engine/queryloop.go:648-700](), [internal/engine/llm_retry.go:69-157]()

---

## L1Engine Wrapper

The `L1Engine` acts as the primary user-facing interface (the "Emma" persona). It is a thin wrapper over the `QueryEngine` that enforces the **3-Tier Architecture** constraints through configuration rather than logic duplication.

*   **Persona Gating:** It injects the `EmmaProfile` as the `MainAgentProfile` [internal/engine/l1.go:108-110]().
*   **Tool Restriction:** By default, it limits the LLM to delegation tools (`Specialists`) and context tools (`WebSearch`, `TavilySearch`, `AskUserQuestion`) [internal/engine/l1.go:119-125]().
*   **Turn Limits:** It caps the L1 interaction loop to 10 turns via `MainAgentMaxTurns` to keep the top-level agent responsive [internal/engine/l1.go:126-128](), [internal/engine/l1.go:136]().

**Entity Mapping: L1 vs L2/L3**
```mermaid
graph LR
    subgraph "L1: User Interaction"
        L1["L1Engine (Emma)"]
    end

    subgraph "L2/L3: Execution"
        QE["QueryEngine (Inner)"]
        Spec["Specialists Tool"]
        Sub["Sub-Agents"]
    end

    L1 -- "wraps" --> QE
    L1 -- "calls" --> Spec
    Spec -- "uses SpawnSync" --> QE
    QE -- "spawns" --> Sub
```

Sources: [internal/engine/l1.go:32-57](), [internal/engine/l1.go:102-144](), [internal/tool/specialists/specialists.go:163-170]()

---

## Session Management and Persistence

The `QueryEngine` relies on a `session.Manager` to maintain the state of conversations. 

1.  **State Loading:** At the start of `ProcessMessage`, the engine retrieves or creates a session [internal/engine/queryloop.go:605-615]().
2.  **History Management:** Messages (User, Assistant, Tool) are managed within the session. The `QueryEngine` tracks in-flight sessions for abort support via a map of cancel functions [internal/engine/queryloop.go:110]().
3.  **Context Compaction:** If the token count exceeds `AutoCompactThreshold` (default 0.8), the `LLMCompactor` is triggered to summarize older history into a "compacted" block [internal/engine/queryloop.go:33-35](), [internal/engine/queryloop.go:68-75]().
4.  **Prompt Caching:** To optimize performance, the engine maintains a `promptCache` per session, invalidating it when inputs change [internal/engine/queryloop.go:127-129](), [internal/engine/queryloop.go:174-183]().

Sources: [internal/engine/queryloop.go:600-630](), [internal/engine/queryloop.go:67-76](), [internal/engine/queryloop.go:174-183]()

---

## Permission Gating and Client-Routed Tools

The engine supports two modes for tool execution:
1.  **Server-Side:** The engine executes the tool directly (e.g., `Bash`, `FileRead`).
2.  **Client-Routed:** When `ClientTools` is enabled, tool calls are sent to the client via `tool_call` events instead of being executed server-side [internal/engine/queryloop.go:37-40]().

### Permission Pipeline
Before any tool execution, the engine invokes the `permission.Checker`.
*   **Session Allow List:** If a user selects "Always allow this tool in this session," the tool is added to `sessionAllowTools` to bypass future prompts [internal/engine/queryloop.go:122-124]().
*   **Interactive Wait:** For tools requiring explicit approval, the engine creates a `pendingPermission` request and blocks the loop until the user responds via `SubmitPermissionResult` [internal/engine/queryloop.go:83-86](), [internal/engine/queryloop.go:117-119]().

Sources: [internal/engine/queryloop.go:116-124](), [internal/engine/queryloop.go:188-193]()

---

## LLM Calling and Error Recovery

The `retryLLMCall` function wraps the provider interaction to handle the instabilities of LLM APIs.

*   **Transient Errors:** Errors like `529 Overloaded`, `i/o timeout`, and `connection reset` trigger exponential backoff [internal/engine/llm_retry.go:33-60]().
*   **Max Retries:** The system attempts up to 3 retries before failing the turn [internal/engine/llm_retry.go:15-19]().
*   **Streaming:** In the first attempt, events are streamed to the client in real-time. During retries, events are buffered to prevent sending partial or duplicate data to the UI [internal/engine/llm_retry.go:84-90]().

| Error Category | Retryable? | Logic |
| :--- | :--- | :--- |
| **Network** | Yes | Timeouts, Refused, EOF |
| **API Overload** | Yes | 429 (Rate Limit), 529 (Overloaded) |
| **Auth/Logic** | No | 401 (Unauthorized), 413 (Prompt Too Long) |

Sources: [internal/engine/llm_retry.go:15-60](), [internal/engine/llm_retry.go:69-122]()

---

# Page: Sub-Agent Execution

# Sub-Agent Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/engine/subagent_driver.go](internal/engine/subagent_driver.go)
- [internal/engine/subagent_driver_test.go](internal/engine/subagent_driver_test.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)

</details>



The harnessclaw-engine utilizes a tiered execution model where higher-level agents (L1/L2) can spawn ephemeral, synchronous sub-agents (L3) to perform specialized tasks. This process is managed primarily by the `QueryEngine` and the `runSubAgentDriver`, enforcing strict task contracts, permission inheritance, and isolation boundaries.

## Overview of SpawnSync

The `SpawnSync` function in `internal/engine/subagent.go` is the primary entry point for creating a sub-agent. It implements the `agent.AgentSpawner` interface and follows a synchronous execution pattern where the caller blocks until the sub-agent completes its lifecycle [internal/engine/subagent.go:31-49]().

### The 14-Step Execution Flow
When `SpawnSync` is called, it executes the following sequence:
1.  **Timeout Application**: Applies context timeouts from `SpawnConfig` [internal/engine/subagent.go:104-109]().
2.  **Turn Capping**: Hard caps `MaxTurns` to a system maximum (default 25) [internal/engine/subagent.go:27-29, 111-121]().
3.  **Session Generation**: Creates a unique sub-session ID and initializes the session object with metadata [internal/engine/subagent.go:123-136]().
4.  **Contract Resolution**: Renders the `ExpectedOutputs` and `AgentDefinition` contracts into the prompt preamble [internal/engine/subagent.go:166-179]().
5.  **Context Initialization**: Prepares the conversation history based on the context mode (Fork vs. Spawn) [internal/engine/subagent.go:39, 180-210]().
6.  **Tool Filtering**: Builds a filtered `ToolPool` ensuring sub-agents cannot call recursive dispatch tools [internal/engine/subagent.go:40, 212-218]().
7.  **Permission Setup**: Initializes an `InheritedChecker` to pass parent permissions to the child [internal/engine/subagent.go:42, 220-226]().
8.  **Driver Execution**: Hands off control to the `runSubAgentDriver` loop [internal/engine/subagent.go:45, 276-281]().

Sources: [internal/engine/subagent.go:31-281](), [internal/engine/subagent_driver.go:28-55]()

## The Sub-Agent Driver Loop

The `runSubAgentDriver` is a specialized version of the standard ReAct loop designed specifically for L3 "leaf" agents. Unlike the L1 loop, it enforces mandatory submission and strips all orchestration capabilities.

### L3 Invariants and Constraints
*   **No Further Dispatch**: The driver automatically strips tools like `Task`, `Specialists`, and `Orchestrate` from the pool using `pool.WithoutNames` [internal/engine/subagent_driver.go:19-26, 63-63]().
*   **Mandatory Termination Tools**: A sub-agent cannot terminate with a simple `end_turn`. It MUST call either `SubmitTaskResult` or `EscalateToPlanner` [internal/engine/subagent_driver.go:32-33, 95-97]().
*   **Auto-Approval**: Since L3 agents operate within a trusted parent context, the `approvalFn` for the `ToolExecutor` is set to auto-approve, as there is no UI for sub-agents to request manual intervention [internal/engine/subagent_driver.go:67-74]().
*   **Bounded Retries**: The driver tracks `submitNudges` and `submitRejects` to prevent an L3 agent from getting stuck in an infinite loop of failed submissions [internal/engine/subagent_driver.go:101-103]().

### Sub-Agent Driver Lifecycle
The following diagram illustrates the relationship between the code entities and the logical phases of sub-agent execution.

**Sub-Agent Execution Logic (Natural Language to Code Space)**

```mermaid
graph TD
    subgraph "Phase: Setup"
        A["SpawnSync (subagent.go)"] --> B["session.Session"]
        B --> C["ToolPool.WithoutNames"]
        C --> D["permission.InheritedChecker"]
    end

    subgraph "Phase: Loop (runSubAgentDriver)"
        D --> E["provider.ChatRequest"]
        E --> F["ToolExecutor.ExecuteBatch"]
        F --> G{"Terminal Call?"}
    end

    subgraph "Phase: Result"
        G -- "SubmitTaskResult" --> H["submittool.ValidateAgainstSchema"]
        G -- "EscalateToPlanner" --> I["subAgentLoopResult.NeedsPlanning"]
        H --> J["agent.SpawnResult"]
        I --> J
    end

    style A stroke-width:2px
    style E stroke-width:2px
    style H stroke-width:2px
```
Sources: [internal/engine/subagent.go:49-100](), [internal/engine/subagent_driver.go:50-107](), [internal/engine/executor.go:90-139](), [internal/tool/submittool/submit.go:152-156]()

## Task Contracts and Validation

Sub-agents operate under a strict "Task Contract" enforced by the `submittool` package. This ensures that L3 outputs match the expectations defined by L2 orchestrators.

### ExpectedOutputs and SubmitTaskResult
The `SubmitTaskResult` tool is the primary mechanism for an L3 agent to signal completion. It requires:
*   **Artifacts**: A list of `artifact_id` and `role` pairs.
*   **Summary**: A short text summary.
*   **Result**: A structured JSON payload validated against the agent's `OutputSchema` [internal/engine/subagent_driver.go:92-93, 178-178]().

### Server-Side Validation
The engine performs rigorous validation when `SubmitTaskResult` is called via the `ToolExecutor`. The `ToolExecutor` is configured with a `TaskContract` which includes `ExpectedOutputs` and the `OutputSchema` [internal/engine/executor.go:40-45, 88-93]().

### Escalation Protocol
If a sub-agent is unable to complete a task (e.g., missing input, ambiguous instructions), it uses the `EscalateToPlanner` tool. This terminates the loop and sets `NeedsPlanning: true` in the `subAgentLoopResult`, signaling the L2 orchestrator to intervene [internal/engine/subagent_driver.go:104-106, 225-245]().

Sources: [internal/engine/executor.go:40-93](), [internal/engine/subagent_driver.go:225-245](), [internal/engine/subagent_driver_test.go:31-38]()

## Context Modes and Prompting

The engine supports different modes for initializing a sub-agent's context window, controlled by the `SpawnConfig`.

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| **Spawn** | Starts with a fresh context; only includes the provided prompt and injected preambles [internal/engine/subagent.go:180-185](). | Clean-slate tasks with specific instructions. |
| **Fork** | Copies the parent's message history into the sub-agent session [internal/engine/subagent.go:202-210](). | Tasks requiring full conversation history (e.g., "Summarize our chat"). |
| **Distill** | Conceptual mode for summarized history [internal/engine/subagent.go:100-100](). | Long conversations where only key points are needed. |

### Preamble Injection
The engine injects several system blocks into the L3 prompt before the user task:
1.  **Available Artifacts**: Metadata of all artifacts in the current trace so the L3 can use `ArtifactRead` [internal/engine/subagent.go:158-164]().
2.  **Sub-Agent Contract**: The permanent capabilities and limitations of the agent type rendered from `AgentDefinition` [internal/engine/subagent.go:172-179]().
3.  **Expected Outputs**: The specific deliverables required for the current task rendered via `agent.RenderExpectedOutputs` [internal/engine/subagent.go:166-171]().

Sources: [internal/engine/subagent.go:158-210]()

## Event Forwarding

Observability for sub-agents is achieved through event forwarding. Events generated within the L3 `runSubAgentDriver` (e.g., `ToolStart`, `MessageDelta`) are piped through an `out` channel.

**Data Flow: L3 Event Propagation**

```mermaid
sequenceDiagram
    participant L3 as runSubAgentDriver
    participant TE as ToolExecutor
    participant OUT as chan types.EngineEvent
    participant WS as WebSocket Channel

    L3->>TE: ExecuteBatch()
    TE->>OUT: EngineEventToolStart
    OUT->>WS: Forwarded via QueryEngine
    TE->>TE: run tool logic
    TE->>OUT: EngineEventToolEnd (with ArtifactRefs)
    OUT->>WS: Forwarded via QueryEngine
```

The `SpawnSync` function emits `EngineEventSubAgentStart` before the loop and `EngineEventSubAgentEnd` upon completion, ensuring the L1 layer and the client can track sub-agent progress in real-time [pkg/types/event.go:40-41, internal/engine/subagent.go:243-251, 312-321](). The `ToolExecutor` also strips the `intent` field from tool inputs to emit `EngineEventAgentIntent` for real-time progress sentences [internal/engine/executor.go:147-164]().

Sources: [internal/engine/subagent.go:243-321](), [internal/engine/executor.go:142-205](), [pkg/types/event.go:25-50]()

---

# Page: Prompt Assembly

# Prompt Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [internal/engine/prompt/budget.go](internal/engine/prompt/budget.go)
- [internal/engine/prompt/builder.go](internal/engine/prompt/builder.go)
- [internal/engine/prompt/context.go](internal/engine/prompt/context.go)
- [internal/engine/prompt/helpers.go](internal/engine/prompt/helpers.go)
- [internal/engine/prompt/output.go](internal/engine/prompt/output.go)
- [internal/engine/prompt/profile.go](internal/engine/prompt/profile.go)
- [internal/engine/prompt/profile_test.go](internal/engine/prompt/profile_test.go)
- [internal/engine/prompt/registry.go](internal/engine/prompt/registry.go)
- [internal/engine/prompt/section.go](internal/engine/prompt/section.go)
- [internal/engine/prompt/sections/env.go](internal/engine/prompt/sections/env.go)
- [internal/engine/prompt/sections/identity.go](internal/engine/prompt/sections/identity.go)
- [internal/engine/prompt/sections/memory.go](internal/engine/prompt/sections/memory.go)
- [internal/engine/prompt/sections/principles.go](internal/engine/prompt/sections/principles.go)
- [internal/engine/prompt/sections/principles_test.go](internal/engine/prompt/sections/principles_test.go)
- [internal/engine/prompt/sections/role.go](internal/engine/prompt/sections/role.go)
- [internal/engine/prompt/sections/skills.go](internal/engine/prompt/sections/skills.go)
- [internal/engine/prompt/sections/task.go](internal/engine/prompt/sections/task.go)
- [internal/engine/prompt/sections/team.go](internal/engine/prompt/sections/team.go)
- [internal/engine/prompt/sections/tools.go](internal/engine/prompt/sections/tools.go)
- [internal/engine/prompt/texts/identity.go](internal/engine/prompt/texts/identity.go)
- [internal/engine/prompt/texts/principles.go](internal/engine/prompt/texts/principles.go)
- [internal/engine/prompt/texts/roles.go](internal/engine/prompt/texts/roles.go)
- [internal/engine/prompt/texts/team.go](internal/engine/prompt/texts/team.go)
- [internal/engine/subagent_test.go](internal/engine/subagent_test.go)
- [internal/tool/pool.go](internal/tool/pool.go)
- [internal/tool/skilltool/prompt.go](internal/tool/skilltool/prompt.go)

</details>



The Prompt Assembly subsystem is responsible for constructing the dynamic system instructions (system prompts) that govern agent behavior. It utilizes a modular, section-based architecture that balances rich context injection with strict token budgeting and prompt-cache optimization.

## Modular Architecture

The engine decomposes the system prompt into independent `Section` objects. This allows different agent tiers (L1, L2, L3) to share logic (e.g., how to list tools) while maintaining distinct personas and operational rules.

### The Section Interface
Every prompt component must implement the `Section` interface defined in [internal/engine/prompt/section.go]().
*   **Name()**: Unique identifier (e.g., "tools", "role", "principles").
*   **Priority()**: Determines rendering order and budget allocation priority.
*   **Cacheable()**: Indicates if the section content is static across turns, allowing the `Builder` to optimize for LLM prompt caching [internal/engine/prompt/builder.go:88]().
*   **Render(ctx, budget)**: Generates the string content based on the provided `PromptContext` and available token budget.

### Registry and Profiles
*   **Registry**: A central store where all available sections are registered [internal/engine/prompt/registry.go]().
*   **AgentProfile**: Defines which sections a specific agent type should include, any static overrides for those sections, and custom token weights [internal/engine/prompt/profile.go:7-33]().

### Prompt Assembly Data Flow

The following diagram illustrates how the `Builder` assembles the final prompt from various inputs.

**Title: Prompt Assembly Logic**
```mermaid
graph TD
    subgraph "Code Entity Space"
        PC["PromptContext (internal/engine/prompt/context.go)"]
        AP["AgentProfile (internal/engine/prompt/profile.go)"]
        B["Builder (internal/engine/prompt/builder.go)"]
        BA["BudgetAllocator (internal/engine/prompt/budget.go)"]
        R["Registry (internal/engine/prompt/registry.go)"]
        S["Section Implementation (internal/engine/prompt/sections/...)"]
    end

    subgraph "Natural Language Space"
        Identity["Identity/Persona Text"]
        ToolList["Tool Descriptions"]
        EnvData["OS/CWD/Date Info"]
        Principles["Operational Rules"]
    end

    PC --> B
    AP --> B
    R -- "GetFiltered(profile)" --> B
    B -- "AllocateDynamic" --> BA
    BA -- "Token Limits" --> S
    S -- "Render()" --> B
    B -- "Final String" --> Output["PromptOutput"]

    S -.-> Identity
    S -.-> ToolList
    S -.-> EnvData
    S -.-> Principles
```
Sources: [internal/engine/prompt/builder.go:27-74](), [internal/engine/prompt/context.go:11-43](), [internal/engine/prompt/profile.go:7-33]()

---

## Token Budgeting

To prevent system prompts from consuming the entire context window, the `BudgetAllocator` performs dynamic allocation across sections.

1.  **Base Budget**: Calculated using `ComputeSystemPromptBudget`, considering the model's window size, current history tokens, and a safety margin [internal/engine/prompt/builder.go:43-48]().
2.  **Tiered Allocation**: Sections are grouped into priority tiers. Budget is distributed based on `TierWeights` defined in the `AgentProfile` [internal/engine/prompt/builder.go:58-71]().
3.  **Graceful Degradation**: If a section's allocated budget is less than its `MinTokens()`, it is skipped [internal/engine/prompt/builder.go:116-122](). Some sections, like `PrinciplesSection`, provide a `Compact` version if the full text exceeds the budget [internal/engine/prompt/sections/principles.go:23-29]().

---

## Agent Profiles and Tiered Identity

The engine uses specific profiles to enforce the 3-tier architecture.

| Profile | Tier | Role | Key Sections |
| :--- | :--- | :--- | :--- |
| `EmmaProfile` | L1 | User-facing secretary | role, principles, memory [internal/engine/prompt/profile.go:40-51]() |
| `SpecialistsProfile`| L2 | Coordinator / Planner | role, team, tools, artifacts, env [internal/engine/prompt/profile.go:103-122]() |
| `WorkerProfile` | L3 | Leaf executor | role, principles, tools, artifacts, task, env [internal/engine/prompt/profile.go:153-168]() |

### Identity Generation
Identity is injected via the `role` section [internal/engine/prompt/sections/role.go:11-13]().
*   **L1 (Emma)**: Uses a static persona defined in `texts.EmmaIdentity` [internal/engine/prompt/texts/identity.go:6-16]().
*   **L3 (Workers)**: Identity is generated dynamically using `BuildFunctionalIdentity`. For L3 `TierSubAgent` workers, the identity is "pure functional," omitting team affiliations to prevent L1 prompt leakage [CHANGELOG.md:61-65]().

---

## Built-in Sections

### 1. Role (`role`)
Defines "who" the agent is. It supports `SystemPromptOverride` from the `PromptContext` to allow specific sub-agents (e.g., "Researcher") to use the generic `WorkerProfile` but with unique instructions [internal/engine/prompt/sections/role.go:27-30]().

### 2. Principles (`principles`)
Contains behavioral rules. L1 Emma's principles focus on clarifying user intent via `AskUserQuestion` and managing Specialists [internal/engine/prompt/texts/principles.go:83-108](). L2/L3 principles focus on task execution and delivery rules [internal/engine/prompt/texts/principles.go:215-223]().

### 3. Tools (`tools`)
Lists available tools. It prefers the `AvailableTools` list (filtered by whitelists/blacklists) over the full registry to ensure the LLM only sees what it can actually call [internal/engine/prompt/sections/tools.go:23-32](). Every tool schema is injected with a mandatory `intent` field to force the LLM to explain its actions [internal/tool/pool.go:124-130]().

### 4. Artifacts (`artifacts`)
Teaches agents the "Pass-by-Reference" model. It enforces rules such as never inventing `artifact_id`s and using `SubmitTaskResult` for final delivery [CHANGELOG.md:51-54]().

### 5. Team (`team`)
Used primarily by L2 Specialists. It renders a list of available L3 workers (DisplayName, CodeName, Description) so the coordinator knows which sub-agent to spawn for a specific task [internal/engine/prompt/context.go:47-53]().

### 6. Skills (`skills`)
Injected via `SkillListing`. It provides the LLM with documentation on how to use specific command-line skills transformed into tools [internal/engine/prompt/sections/skills.go:22-30]().

### 7. Environment & Task (`env`, `task`)
*   **Env**: Provides `OS`, `CWD`, `Shell`, and `Date` [internal/engine/prompt/context.go:66-72]().
*   **Task**: Provides the current `Goal`, `Plan`, and `CurrentStep` for agents executing multi-step tasks [internal/engine/prompt/context.go:57-63]().

---

## Prompt Cache Optimization

The `Builder` calculates a `CacheableRatio` for every prompt [internal/engine/prompt/builder.go:169-172](). To maximize hits in provider-level prompt caches:
1.  **Stable Ordering**: Sections are rendered in a deterministic order based on registry filtering [internal/engine/prompt/builder.go:31]().
2.  **Cacheable Blocks**: Sections marked as `Cacheable()` (like Role and Principles) allow the provider to reuse prefix tokens [internal/engine/prompt/builder.go:161-167]().
3.  **Tool Sorting**: `ToolPool` sorts tools alphabetically so the tool roster remains stable across turns [internal/tool/pool.go:53-59]().

**Title: Code Entity Mapping for Sub-Agent Preamble**
```mermaid
graph LR
    subgraph "Prompt Assembly Space"
        BC["PromptContext (internal/engine/prompt/context.go)"]
        TS["TaskState (internal/engine/prompt/context.go)"]
        SS["SkillsSection (internal/engine/prompt/sections/skills.go)"]
    end

    subgraph "Engine Execution Space"
        SSY["SpawnSync (internal/engine/subagent_test.go)"]
        SC["SpawnConfig (internal/agent.go)"]
    end

    SC -- "Inputs" --> SSY
    SSY -- "Populates" --> BC
    BC -- "Contains" --> TS
    BC -- "Contains" --> SS
    TS -- "Renders Task" --> FinalPrompt["System Prompt"]
    SS -- "Renders Skills" --> FinalPrompt
```
Sources: [internal/engine/prompt/context.go:40-63](), [internal/engine/subagent_test.go:197-204](), [internal/engine/prompt/sections/skills.go:22-30]()

---

# Page: Context Compaction

# Context Compaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/artifact/store.go](internal/artifact/store.go)
- [internal/engine/compact/compactor.go](internal/engine/compact/compactor.go)
- [internal/engine/compact/compactor_test.go](internal/engine/compact/compactor_test.go)
- [internal/engine/prompt/sections/artifacts.go](internal/engine/prompt/sections/artifacts.go)
- [internal/engine/prompt/sections/artifacts_test.go](internal/engine/prompt/sections/artifacts_test.go)
- [internal/tool/artifacttool/read.go](internal/tool/artifacttool/read.go)

</details>



Context Compaction is the mechanism used by the `harnessclaw-engine` to manage the LLM's token budget during long-running sessions. When a conversation history grows beyond a configurable threshold, the engine employs the `LLMCompactor` to compress older messages into a concise summary, ensuring that critical context is preserved without exceeding the model's context window.

## The LLMCompactor

The `LLMCompactor` is the primary implementation of the `Compactor` interface [internal/engine/compact/compactor.go:15-21](). It utilizes an LLM provider to intelligently summarize history rather than relying solely on naive truncation.

### Compaction Triggering
Compaction is evaluated using the `ShouldCompact` function [internal/engine/compact/compactor.go:42-52](). It triggers when the total token count of the message history exceeds a specified `threshold` (percentage) of the `maxTokens` budget.

### Circuit-Breaker Pattern
To prevent the engine from entering a failure loop if the summarization LLM call itself fails (e.g., due to rate limits or provider outages), the `LLMCompactor` implements a circuit-breaker [internal/engine/compact/compactor.go:28-29]().
- **Failure Count**: Tracked via `failureCount` (atomic for thread safety) [internal/engine/compact/compactor.go:27]().
- **Threshold**: Defaults to 3 failures [internal/engine/compact/compactor.go:36]().
- **Behavior**: If the threshold is reached, `ShouldCompact` returns `false` immediately, bypassing compaction until the system is manually reset or a successful compaction occurs [internal/engine/compact/compactor.go:43-45]().
- **Reset**: The failure count is reset to 0 upon any successful compaction [internal/engine/compact/compactor.go:77]().

**Sources:** [internal/engine/compact/compactor.go:15-52](), [internal/engine/compact/compactor.go:70-78]()

---

## Compaction Strategies

The engine switches between two strategies based on the depth of the conversation history.

### 1. Micro-Compact (Truncation)
Triggered when the history contains fewer than 10 messages [internal/engine/compact/compactor.go:62-64]().
- **Logic**: It preserves the very first message (usually the initial system prompt or user intent) and the most recent half of the conversation [internal/engine/compact/compactor.go:94-103]().
- **Purpose**: Provides a low-overhead reduction for short histories where an LLM summary might be overkill or lose too much detail relative to the total length.

### 2. Full-Compact (Summarization)
Triggered when the history contains 10 or more messages [internal/engine/compact/compactor.go:66-91]().
- **Logic**:
    1. The first 2/3 of the conversation is sent to the LLM for summarization [internal/engine/compact/compactor.go:67]().
    2. The LLM is instructed via a specific system prompt to preserve key decisions, code changes, file paths, and action items [internal/engine/compact/compactor.go:107-113]().
    3. The summarized block is injected as a single `Assistant` message [internal/engine/compact/compactor.go:81-86]().
    4. The most recent 1/3 of the conversation is appended after the summary to maintain immediate context [internal/engine/compact/compactor.go:88-90]().

### Compaction Strategy Flow
The following diagram illustrates the decision logic within `Compact` and how it relates to the `provider.Provider`.

**Compaction Strategy Logic**
```mermaid
graph TD
    subgraph "compact.LLMCompactor"
        Start["Compact(messages)"] --> Count{len(messages)}
        Count -- "< 4" --> NoOp["Return original"]
        Count -- "4 to 9" --> Micro["microCompact()"]
        Count -- ">= 10" --> Full["summarize() via provider.Chat"]
        
        Micro --> MRes["Keep msg[0] + last 50%"]
        Full --> FRes["Summary msg + last 33%"]
    end
    
    subgraph "provider.Provider"
        Full -- "provider.ChatRequest" --> LLM["LLM Summary Generation"]
        LLM -- "StreamEventText" --> Full
    end
```
**Sources:** [internal/engine/compact/compactor.go:55-130](), [internal/engine/compact/compactor_test.go:96-137]()

---

## Re-Injection and Prompt Integration

Once history is compacted, it is re-injected into the `PromptContext` for subsequent turns. However, specific architectural policies prevent the "bloat" from returning via the Artifact system.

### The Artifacts Policy
To prevent the context window from growing again immediately after compaction, the engine uses the `ArtifactsSection` [internal/engine/prompt/sections/artifacts.go:17](). This section enforces a "Pass-by-Reference" model:
- **Reference over Value**: Agents are instructed to provide an `artifact_id` rather than pasting large text blocks back into the prompt [internal/engine/prompt/sections/artifacts.go:53-55]().
- **Contract Enforcement**: The `Final-text contract` requires agents to output only a summary and a `SubmitTaskResult` call, explicitly forbidding the replication of artifact content in the assistant's message [internal/engine/prompt/sections/artifacts.go:66-72]().

### Prompt Section Interaction
The `ArtifactsSection` sits at priority 25, between the tool roster (20) and environment variables (30) [internal/engine/prompt/sections/artifacts.go:25](). This ensures the agent understands how to handle data references immediately after learning which tools (like `ArtifactRead` and `ArtifactWrite`) are available.

**Context Assembly and Artifact Reference Flow**
```mermaid
graph LR
    subgraph "prompt.sections.ArtifactsSection"
        AS["artifactsGuidance"] -- "Priority 25" --> PB["PromptBuilder"]
    end

    subgraph "artifacttool.ReadTool"
        TR["ArtifactRead"] -- "artifact_id" --> AS
    end

    subgraph "artifact.Store"
        TR -- "Get(ctx, id)" --> DB[("Store implementation")]
    end

    PB --> LLM["LLM Input"]
    LLM -- "SubmitTaskResult" --> AS
```
**Sources:** [internal/engine/prompt/sections/artifacts.go:5-25](), [internal/tool/artifacttool/read.go:16-57](), [internal/artifact/store.go:85-93]()

---

## Technical Details: Artifact Verification

To ensure compaction and referencing remain robust, the `ArtifactRead` tool performs strict validation to prevent "hallucinated" IDs from entering the history and causing errors after compaction.

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **ID Format** | `art_<24 hex>` | Exactly 24 hex characters prefixed with `art_` [internal/tool/artifacttool/read.go:51-52](). |
| **Hallucination Detection** | `looksLikeUUID` | Detects 36-char dashed UUIDs or 32-char hex strings, which are common LLM hallucinations [internal/tool/artifacttool/read.go:113-142](). |
| **Read Modes** | `metadata`, `preview`, `full` | Allows the LLM to fetch only what is needed, minimizing token usage in the next turn [internal/artifact/store.go:26-33](). |
| **Version Control** | `parent_artifact_id` | Modifications create new versions rather than overwriting, preserving history in the store even if compacted in the prompt [internal/artifact/store.go:58-61](). |

### Artifact Validation and Retrieval Flow
The following diagram bridges the Natural Language instruction ("Use an ID") to the Code Entity Space where validation and retrieval occur.

**Artifact ID Validation Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Instruction["'Only copy exact art_ ID'"]
    end

    subgraph "Code Entity Space: artifacttool.ReadTool"
        V["ValidateInput(raw)"] --> IDCheck{"artifact.IsValidID(id)"}
        IDCheck -- "False" --> HCheck{"looksLikeUUID(id)"}
        HCheck -- "True" --> ErrUUID["Return 'FABRICATED' error"]
        HCheck -- "False" --> ErrFmt["Return 'invalid format' error"]
        
        IDCheck -- "True" --> Exec["Execute(ctx, raw)"]
        Exec --> GetS["getStore(ctx)"]
        GetS --> SGet["Store.Get(ctx, id)"]
    end

    Instruction -.-> V
    SGet --> Res["types.ToolResult"]
```

**Sources:** [internal/tool/artifacttool/read.go:71-106](), [internal/tool/artifacttool/read.go:149-207](), [internal/artifact/store.go:26-61]()

---

# Page: Multi-Agent System

# Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/definition.go](internal/agent/definition.go)
- [internal/agent/result.go](internal/agent/result.go)
- [internal/agent/service.go](internal/agent/service.go)
- [internal/agent/spawner.go](internal/agent/spawner.go)
- [internal/engine/dispatch_test.go](internal/engine/dispatch_test.go)
- [internal/engine/l1_test.go](internal/engine/l1_test.go)
- [internal/tool/agenttool/agenttool.go](internal/tool/agenttool/agenttool.go)
- [internal/tool/agenttool/agenttool_test.go](internal/tool/agenttool/agenttool_test.go)
- [internal/tool/restrictions.go](internal/tool/restrictions.go)
- [internal/tool/specialists/input.go](internal/tool/specialists/input.go)
- [internal/tool/specialists/specialists_test.go](internal/tool/specialists/specialists_test.go)

</details>



The `harnessclaw-engine` employs a structured multi-agent architecture designed to decompose complex user requests into manageable, specialized tasks. This system follows a three-tier hierarchy that separates high-level interaction, tactical orchestration, and leaf-level execution.

### Three-Tier Hierarchy

The system organizes agents into three distinct tiers to ensure separation of concerns and prevent context dilution. The `Tier` type in the codebase governs which driver is used for execution [internal/agent/definition.go:11-30]().

| Tier | Role Name | Code Identifier | Responsibility |
| :--- | :--- | :--- | :--- |
| **L1** | **Emma** | `EmmaProfile` | User-facing persona. Focuses on clarification, intent detection, and final response delivery. [internal/engine/l1_test.go:18-21]() |
| **L2** | **Specialists / Orchestrators** | `TierCoordinator` | Tactical planning and task decomposition. Dispatches work to L3 workers via the `Task` tool. [internal/agent/definition.go:23-30]() |
| **L3** | **Workers** | `TierSubAgent` | Leaf executors (e.g., `writer`, `researcher`). Strict "no-dispatch" rule; must submit results via `SubmitTaskResult`. [internal/agent/definition.go:29-30]() |

#### Agent Hierarchy and Communication Flow
This diagram illustrates how the different tiers interact through specific tool calls and the `AgentSpawner` interface.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Message"]
    end

    subgraph "L1: User Interaction"
        Emma["QueryEngine (Emma)"]
    end

    subgraph "L2: Orchestration"
        Spec["Specialists Tool"]
        Planner["Planner Sub-agent"]
    end

    subgraph "L3: Execution"
        Worker["Worker (e.g. Researcher)"]
    end

    User -->|"ProcessMessage()"| Emma
    Emma -->|"Specialists(task) Tool"| Spec
    Spec -->|"Task(instruction) Tool"| Worker
    Spec -.->|"Uses"| Planner
    
    %% Code Entity Links
    Emma -.->|"[internal/engine/l1_test.go:15-45]()"| Emma
    Spec -.->|"[internal/tool/specialists/input.go:38-51]()"| Spec
    Worker -.->|"[internal/agent/definition.go:29-30]()"| Worker
```
**Sources:** [internal/agent/definition.go:11-30](), [internal/tool/specialists/input.go:38-51](), [internal/engine/l1_test.go:125-165]()

---

### Agent Definitions and Registry

Every agent in the system is backed by an `AgentDefinition`. These definitions specify the agent's identity, allowed tools, and operational constraints.

*   **AgentDefinition**: A schema-driven structure defining `Tier`, `Skills`, `AllowedTools`, and `OutputSchema` [internal/agent/definition.go:46-160]().
*   **Registry**: The `AgentDefinitionRegistry` manages the lifecycle of these definitions, supporting built-ins and dynamic loading from YAML [internal/agent/service.go:108-140]().
*   **AgentService**: Provides CRUD operations and synchronizes the persistent store with the in-memory registry [internal/agent/service.go:18-35]().
*   **Tier Enforcement**: The `TierSubAgent` (L3) requires an `OutputSchema` to drive the `SubmitTaskResult` tool's validation [internal/agent/definition.go:124-128]().

For details on schema validation and the CRUD API, see **[Agent Definitions and Registry](#3.1)**.

**Sources:** [internal/agent/definition.go:46-160](), [internal/agent/service.go:18-140]()

---

### Spawning and Coordination

Agents are instantiated via the `AgentSpawner` interface. The engine implements this interface to run sub-agent query loops [internal/agent/spawner.go:17-22]().

#### Synchronous Spawning (`SpawnSync`)
When an L1 or L2 agent calls a tool that requires a sub-agent (like the `Task` tool), the engine performs a `SpawnSync` [internal/tool/agenttool/agenttool.go:190-200]().
1.  **Configuration**: A `SpawnConfig` defines the prompt, model, `Fork` mode (context inheritance), and `ExpectedOutputs` contract [internal/agent/spawner.go:25-132]().
2.  **Contract Enforcement**: For L3 agents, `ExpectedOutputs` restricts the `SubmitTaskResult` schema, ensuring the agent delivers required artifacts before terminating [internal/agent/spawner.go:92-103]().
3.  **Result Capture**: A `SpawnResult` captures the `Summary`, `Deliverables` (files), `Usage` metrics, and any `ContractFailures` [internal/agent/result.go:6-101]().

#### Coordination Logic
The system uses specialized tools to bridge tiers:
*   **Specialists Tool**: Emma's primary way to delegate complex work to L2 coordinators [internal/tool/specialists/input.go:13-21]().
*   **Task Tool**: The L2's mechanism to spawn L3 workers. It supports both synchronous and asynchronous execution [internal/tool/agenttool/agenttool.go:29-32]().

For details on DAG execution and the Planner, see **[Orchestration and Planning](#3.2)**.

**Sources:** [internal/agent/spawner.go:17-151](), [internal/agent/result.go:6-113](), [internal/tool/agenttool/agenttool.go:29-200]()

---

### Messaging and Async Execution

The engine supports background agent execution to handle long-running tasks without blocking the main interaction.

*   **Async Spawning**: The `Task` tool can launch agents in background mode if `RunInBackground` is set, returning an `agent_id` immediately [internal/tool/agenttool/agenttool.go:157-187]().
*   **Tool Filtering**: Async agents are restricted to a specific whitelist of tools (e.g., `Read`, `WebSearch`, `Bash`) to ensure safety during unattended execution [internal/tool/restrictions.go:103-121]().
*   **Teammate Agents**: In-process teammates have expanded tool access, including task management and messaging tools like `SendMessage` [internal/tool/restrictions.go:123-132]().

For details on the MessageBroker and TeamManager, see **[Async Agents and Messaging](#3.3)**.

#### Code Entity Mapping: Agent Dispatch
This diagram maps the logical flow of a dispatch to the underlying Go types and functions.

```mermaid
graph LR
    subgraph "Engine Components"
        QE["QueryEngine"]
        Reg["AgentDefinitionRegistry"]
    end

    subgraph "Execution Flow"
        Call["SpawnSync(cfg)"]
        Res["SpawnResult"]
    end

    subgraph "Data Contracts"
        Def["AgentDefinition"]
        Cfg["SpawnConfig"]
    end

    QE -->|"implements"| Call
    Call -->|"returns"| Res
    Call -->|"uses"| Cfg
    Cfg -->|"looks up"| Reg
    Reg -->|"contains"| Def

    %% Code Entity Links
    QE -.->|"[internal/engine/dispatch_test.go:49-54]()"| QE
    Call -.->|"[internal/agent/spawner.go:21]()"| Call
    Def -.->|"[internal/agent/definition.go:46]()"| Def
    Res -.->|"[internal/agent/result.go:6]()"| Res
```
**Sources:** [internal/agent/spawner.go:17-132](), [internal/agent/result.go:6-101](), [internal/tool/agenttool/agenttool.go:97-117]()

---

# Page: Agent Definitions and Registry

# Agent Definitions and Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/definition.go](internal/agent/definition.go)
- [internal/agent/definition_test.go](internal/agent/definition_test.go)
- [internal/agent/loader.go](internal/agent/loader.go)
- [internal/agent/mention_test.go](internal/agent/mention_test.go)
- [internal/agent/prompt.go](internal/agent/prompt.go)
- [internal/agent/result.go](internal/agent/result.go)
- [internal/agent/service.go](internal/agent/service.go)
- [internal/agent/spawner.go](internal/agent/spawner.go)
- [internal/engine/dispatch_test.go](internal/engine/dispatch_test.go)
- [internal/engine/l1_test.go](internal/engine/l1_test.go)
- [internal/engine/mention_test.go](internal/engine/mention_test.go)
- [internal/tool/agenttool/agenttool.go](internal/tool/agenttool/agenttool.go)
- [internal/tool/agenttool/agenttool_test.go](internal/tool/agenttool/agenttool_test.go)
- [internal/tool/restrictions.go](internal/tool/restrictions.go)
- [internal/tool/specialists/input.go](internal/tool/specialists/input.go)
- [internal/tool/specialists/specialists_test.go](internal/tool/specialists/specialists_test.go)

</details>



The Multi-Agent System (MAS) in `harnessclaw-engine` is built upon a formal definition and registration framework. This system allows the engine to distinguish between different agent tiers (L1, L2, L3), enforce behavioral contracts, and provide a CRUD API for managing agent personas. Agent definitions encapsulate not only identity (name, description) but also technical constraints such as allowed tools, required output schemas, and skill sets.

## AgentDefinition Schema

The `AgentDefinition` struct is the core entity representing an agent's capabilities and constraints. It is defined in `internal/agent/definition.go` [internal/agent/definition.go:46-160]().

### Key Fields and Tiers
Agents are categorized into tiers which dictate their role in the hierarchy [internal/agent/definition.go:17-30]():
*   **TierCoordinator (L1/L2):** High-level agents like "Emma" or specialists that can orchestrate other agents. They run via the `runSubAgentLoop` driver [internal/agent/definition.go:23-23]().
*   **TierSubAgent (L3):** Leaf workers (e.g., writer, researcher) that perform specific tasks. They run a pure ReAct loop via `runSubAgentDriver` and are forbidden from further dispatching [internal/agent/definition.go:25-30]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `Name` | `string` | Unique identifier used for spawning and @-mentions [internal/agent/definition.go:48-48](). |
| `AgentType` | `tool.AgentType` | Controls tool filtering: `sync`, `async`, `teammate`, `coordinator`, or `custom` [internal/tool/restrictions.go:48-63](). |
| `InputSchema` | `map[string]any` | JSON Schema for validating task inputs before spawning [internal/agent/definition.go:133-133](). |
| `OutputSchema` | `map[string]any` | JSON Schema for the agent's deliverables; mandatory for L3 agents [internal/agent/definition.go:128-128](). |
| `Skills` | `[]string` | Capability tags used for tool whitelisting and planner discovery [internal/agent/definition.go:91-91](). |
| `CostTier` | `CostTier` | Indicates run cost: `cheap`, `medium`, or `expensive` [internal/agent/definition.go:35-41](). |
| `Temperature` | `*float64` | Overrides LLM sampling (e.g., 0.1 for coders, 0.8 for writers) [internal/agent/definition.go:159-159](). |

### Contract Enforcement
For **TierSubAgent (L3)**, the engine enforces strict rules:
1.  **No Dispatching:** L3 agents are forbidden from calling `Task`, `Specialists`, or `Orchestrate` [internal/tool/restrictions.go:88-97]().
2.  **Output Validation:** The agent MUST submit a payload matching its `OutputSchema` via the `SubmitTaskResult` tool before the loop terminates [internal/agent/definition.go:124-127]().
3.  **Safety Filtering:** Dangerous tools (e.g., `Bash`) are stripped from the L3 pool unless explicitly whitelisted in `AllowedTools` [internal/tool/restrictions.go:16-18]().

Sources: [internal/agent/definition.go:1-160](), [internal/tool/restrictions.go:1-171](), [internal/agent/spawner.go:25-151]()

## Agent Registry and Loading

The `AgentDefinitionRegistry` provides an in-memory store for active agent definitions. It supports loading from both built-in defaults and external YAML files.

### Discovery Logic
The registry uses a "first-wins" or "overwrite" strategy depending on the source:
*   **Built-in Agents:** System agents (writer, researcher, analyst, developer) are registered via `RegisterBuiltins()` [internal/agent/service.go:146-146]().
*   **YAML Discovery:** The `LoadFromDirectory` function scans for `.yaml` or `.yml` files, parsing them into `AgentDefinition` objects [internal/agent/loader.go:17-45]().
*   **Merge Logic:** When loading from the database, the engine merges mutable user-editable fields (like `Description`) onto built-in code constants to preserve technical schemas [internal/agent/service.go:211-218]().

### Data Flow: Definition to Registry
The following diagram illustrates how an `AgentDefinition` moves from disk or code into the active `AgentDefinitionRegistry`.

**Agent Loading and Registration Flow**
```mermaid
graph TD
    subgraph "Storage Space"
        YAML[".yaml files"]
        DB["SQLite: agent_definitions"]
    end

    subgraph "Code Entity Space"
        Loader["agent.LoadFromDirectory()"]
        Svc["agent.AgentService.LoadAllToRegistry()"]
        Reg["agent.AgentDefinitionRegistry"]
        Builtin["RegisterBuiltins()"]
    end

    YAML -->|Parse| Loader
    Loader -->|Register| Reg
    DB -->|List| Svc
    Svc -->|Merge/Register| Reg
    Builtin -->|Register| Reg

    Reg -->|Get| Spawner["agent.AgentSpawner"]
    Spawner -->|SpawnSync| Engine["engine.QueryEngine"]
```
Sources: [internal/agent/loader.go:17-45](), [internal/agent/service.go:186-220](), [internal/agent/definition.go:1-42]()

## AgentService CRUD API

The `AgentService` provides a high-level API for managing agent definitions, coordinating between the persistent `AgentStore` and the in-memory `AgentDefinitionRegistry` [internal/agent/service.go:18-25]().

### Key Operations
*   **`Create`**: Checks for name conflicts, persists to store, syncs to registry, and publishes a `TopicAgentDefCreated` event [internal/agent/service.go:37-60]().
*   **`Update`**: Updates the persistent store and refreshes the in-memory registry [internal/agent/service.go:72-89]().
*   **`Delete`**: Removes the definition from the store and unregisters it from memory [internal/agent/service.go:91-106]().
*   **`SyncBuiltins`**: Iterates through code-defined agents and ensures they are persisted/updated in the database [internal/agent/service.go:142-184]().

### Event Notification
The service utilizes an `event.Bus` to notify other subsystems of lifecycle changes [internal/agent/service.go:12-16]():
*   `agent.definition.created`
*   `agent.definition.updated`
*   `agent.definition.deleted`

Sources: [internal/agent/service.go:1-140]()

## Sub-Agent Spawning and Execution

Agents are invoked via the `AgentSpawner` interface, primarily through the `Task` tool (historically `AgentTool`) [internal/tool/agenttool/agenttool.go:29-36]().

### Execution Modes
1.  **Sync Spawning:** The parent waits for the sub-agent to complete. The `SpawnResult` includes the output, summary, usage metrics, and any `Deliverables` (files produced) [internal/agent/result.go:5-51]().
2.  **Async Spawning:** The agent is launched in the background, and the tool returns an `agent_id` immediately [internal/tool/agenttool/agenttool.go:157-187]().
3.  **Fork Mode:** The sub-agent inherits the parent's conversation history and system prompt prefix to maintain context and prompt cache stability [internal/agent/spawner.go:53-57]().

### API to Engine Bridge
The following diagram bridges the tool-based request to the internal execution entities.

**Sub-Agent Dispatch Flow**
```mermaid
graph LR
    L2["L2 Coordinator"] -- "Task Tool Use" --> Tool["agenttool.AgentTool.Execute"]
    Tool -- "Build" --> Cfg["agent.SpawnConfig"]
    Tool -- "Invoke" --> Spawner["agent.AgentSpawner.SpawnSync"]
    Spawner -- "Run Loop" --> Result["agent.SpawnResult"]
    Result -- "Extract" --> Summary["SpawnResult.Summary"]
    Summary -- "Return" --> L2
```
Sources: [internal/tool/agenttool/agenttool.go:67-200](), [internal/agent/spawner.go:24-151](), [internal/agent/result.go:5-101]()

## Built-in Agents Palette

The engine provides a standard set of specialized workers (L3) and coordinators (L2).

| Agent Name | Tier | Role | Typical Tools |
| :--- | :--- | :--- | :--- |
| `emma` | Coordinator (L1) | Primary user interface | `Specialists`, `WebSearch`, `AskUserQuestion` [internal/engine/l1_test.go:125-165](). |
| `Specialists` | Coordinator (L2) | Task decomposer and orchestrator | `Task` (AgentTool), `SendMessage` [internal/tool/restrictions.go:134-141](). |
| `writer` | SubAgent (L3) | Content generation | `FileWrite`, `ArtifactWrite` |
| `researcher` | SubAgent (L3) | Information gathering | `WebSearch`, `WebFetch`, `Grep` |
| `developer` | SubAgent (L3) | Code implementation | `FileEdit`, `Bash`, `Glob` |

Sources: [internal/engine/l1_test.go:13-45](), [internal/tool/restrictions.go:88-171](), [internal/agent/definition.go:19-30]()

---

# Page: Orchestration and Planning

# Orchestration and Planning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/service_test.go](internal/agent/service_test.go)
- [internal/engine/coordinator.go](internal/engine/coordinator.go)
- [internal/engine/coordinator_budget.go](internal/engine/coordinator_budget.go)
- [internal/engine/coordinator_budget_test.go](internal/engine/coordinator_budget_test.go)
- [internal/engine/coordinator_e2e_test.go](internal/engine/coordinator_e2e_test.go)
- [internal/engine/coordinator_escalation.go](internal/engine/coordinator_escalation.go)
- [internal/engine/coordinator_escalation_test.go](internal/engine/coordinator_escalation_test.go)
- [internal/engine/coordinator_extensibility_test.go](internal/engine/coordinator_extensibility_test.go)
- [internal/engine/coordinator_fallback.go](internal/engine/coordinator_fallback.go)
- [internal/engine/coordinator_judge.go](internal/engine/coordinator_judge.go)
- [internal/engine/coordinator_mode_select.go](internal/engine/coordinator_mode_select.go)
- [internal/engine/coordinator_plan.go](internal/engine/coordinator_plan.go)
- [internal/engine/coordinator_planner.go](internal/engine/coordinator_planner.go)
- [internal/engine/coordinator_react.go](internal/engine/coordinator_react.go)
- [internal/engine/coordinator_scheduler.go](internal/engine/coordinator_scheduler.go)
- [internal/engine/orchestrate/executor.go](internal/engine/orchestrate/executor.go)
- [internal/engine/orchestrate/executor_emit_test.go](internal/engine/orchestrate/executor_emit_test.go)
- [internal/engine/orchestrate/executor_test.go](internal/engine/orchestrate/executor_test.go)
- [internal/engine/orchestrate/plan.go](internal/engine/orchestrate/plan.go)
- [internal/engine/orchestrate/plan_test.go](internal/engine/orchestrate/plan_test.go)
- [internal/tool/orchestrate/input.go](internal/tool/orchestrate/input.go)
- [internal/tool/orchestrate/orchestrate.go](internal/tool/orchestrate/orchestrate.go)
- [internal/tool/orchestrate/orchestrate_test.go](internal/tool/orchestrate/orchestrate_test.go)

</details>



The harnessclaw-engine utilizes a Phase-2 orchestration system to handle complex, multi-step tasks that cannot be solved by a single LLM turn. This system centers around the `Orchestrate` tool, which transforms a natural language intent into a structured Directed Acyclic Graph (DAG) of sub-agent tasks.

## Overview of Phase-2 Orchestration

When the L1 agent (Emma) determines that a request requires multiple specialized steps or parallel execution, it invokes the `Orchestrate` tool [internal/tool/orchestrate/orchestrate.go:3-10](). This triggers a specialized lifecycle that moves from planning to parallel execution, with a built-in fallback to Phase-1 (serial execution) if the planning phase fails.

### The Orchestration Lifecycle

1.  **Intent Capture**: The tool receives a natural language `intent` [internal/tool/orchestrate/input.go:13]().
2.  **Planning**: A specialized `planner` sub-agent is spawned to decompose the intent into a JSON plan [internal/tool/orchestrate/orchestrate.go:35-37]().
3.  **Validation**: The engine validates the plan for cycles, step limits (max 10), and valid agent types [internal/engine/orchestrate/plan.go:17, 71-117]().
4.  **Execution**: The `PlanExecutor` runs the DAG, handling dependencies and parallelizing independent steps [internal/engine/orchestrate/executor.go:107-152]().
5.  **Aggregation**: Results and deliverables from all steps are collected and returned to the L1 agent [internal/tool/orchestrate/orchestrate.go:10]().

**Sources:** [internal/tool/orchestrate/orchestrate.go:1-10](), [internal/tool/orchestrate/input.go:9-21](), [internal/engine/orchestrate/plan.go:1-6]()

---

## The Planner Sub-agent

The Planner is a hidden L2 sub-agent (type `planner`) responsible for structural reasoning [internal/tool/orchestrate/orchestrate.go:35-37](). It maps to the `PlannerProfile` and uses the `AgentRoster` to understand available specialist capabilities [internal/tool/orchestrate/orchestrate.go:47-55]().

### Plan Structure and Constraints
The Planner must output a JSON object adhering to the `Plan` struct:
*   **Max Steps**: Plans are capped at 10 steps (`MaxSteps`) to prevent infinite loops or excessive complexity [internal/engine/orchestrate/plan.go:17]().
*   **Dependency Graph**: Each `Step` can specify `DependsOn`, identifying prerequisite `StepID`s [internal/engine/orchestrate/plan.go:24-29]().
*   **Sub-agent Types**: Each step must map to a known agent profile (e.g., `researcher`, `writer`) [internal/engine/orchestrate/plan.go:97-99]().

### Degradation Fallback
If the Planner fails to produce a valid, cycle-free plan after 3 attempts (`MaxPlannerAttempts`), the `Orchestrate` tool returns a `degraded: true` status [internal/tool/orchestrate/orchestrate.go:42-43, 153-170](). This signals the L1 agent to fall back to Phase-1 behavior, where it manually dispatches agents one-by-one [internal/tool/orchestrate/orchestrate.go:6-8]().

**Sources:** [internal/tool/orchestrate/orchestrate.go:32-55](), [internal/engine/orchestrate/plan.go:15-34](), [internal/engine/orchestrate/plan.go:71-117]()

---

## Plan Validation and DAG Analysis

Before execution, the engine ensures the plan is a valid Directed Acyclic Graph (DAG) using Kahn's algorithm [internal/engine/orchestrate/plan.go:120-156]().

### Validation Logic
| Check | Logic | File Reference |
| :--- | :--- | :--- |
| **Cycle Detection** | Uses `detectCycle` to ensure no circular dependencies exist. | [internal/engine/orchestrate/plan.go:113]() |
| **Step Limit** | Rejects plans with `len(Steps) > 10`. | [internal/engine/orchestrate/plan.go:78]() |
| **Self-Dependency** | Ensures a step does not depend on itself. | [internal/engine/orchestrate/plan.go:104-106]() |
| **Roster Check** | Validates that `SubagentType` exists in the `allowedAgents` map. | [internal/engine/orchestrate/plan.go:97-99]() |

**Sources:** [internal/engine/orchestrate/plan.go:71-156]()

---

## PlanExecutor and Step Lifecycle

The `PlanExecutor` manages the concurrent execution of the validated plan [internal/engine/orchestrate/executor.go:82-86](). It processes the DAG in "waves," where all steps with zero remaining dependencies are executed in parallel [internal/engine/orchestrate/executor.go:98-101]().

### Step Status Lifecycle
Steps progress through the following states defined in `internal/engine/orchestrate/executor.go`:
*   `pending`: Initial state [line 30]().
*   `dispatched`: The sub-agent has been called via `SpawnSync` [line 213]().
*   `completed`: Step finished successfully [line 27]().
*   `failed`: Step failed after retries [line 28]().
*   `skipped`: An upstream dependency failed, causing this step to be bypassed [line 29]().

### Execution Logic and Retries
Each step is granted a `MaxStepRetries` budget (default 2 retries) [internal/engine/orchestrate/plan.go:19-21](). If a step fails permanently, the executor performs a `cascadeSkip`, marking all transitive descendants as `skipped` [internal/engine/orchestrate/executor.go:199-202]().

### Context Propagation
The executor joins the summaries of all prerequisite steps into the `ContextSummary` field of the `SpawnConfig` [internal/engine/orchestrate/executor.go:103-106](). This ensures that a `writer` agent receives the findings from a preceding `researcher` agent without needing full raw logs [internal/engine/orchestrate/executor.go:103-106]().

**Sources:** [internal/engine/orchestrate/executor.go:19-51](), [internal/engine/orchestrate/executor.go:107-210](), [internal/engine/orchestrate/plan.go:19-21]()

---

## Budget and Escalation

For L2 tasks, the system implements a `BudgetTracker` to prevent runaway execution [internal/engine/coordinator_budget.go:57-65]().

*   **Budget Limits**: Defined in `BudgetLimit`, capping tokens, duration, failures, and LLM calls [internal/engine/coordinator_budget.go:15-34]().
*   **Escalation**: The `EscalationContext` allows the system to hand off state (prior attempts, artifacts) between different coordinator modes, such as moving from `react` to `plan` [internal/engine/coordinator_escalation.go:24-59]().
*   **Default Budget**: A plan-mode task typically has a budget of 200k tokens and 10 minutes [internal/engine/coordinator_budget.go:152-159]().

**Sources:** [internal/engine/coordinator_budget.go:1-160](), [internal/engine/coordinator_escalation.go:1-60]()

---

## System Architecture Diagrams

### Natural Language to Code Entity Mapping: Planning Phase
This diagram illustrates how the natural language intent is transformed into code structures within the `orchestrate` package.

```mermaid
graph TD
    UserIntent["Natural Language Intent"] --> OrchestrateTool["orchestrate.OrchestrateTool.Execute()"]
    OrchestrateTool --> PlannerSubagent["planner sub-agent (SpawnSync)"]
    PlannerSubagent --> RawJSON["Raw JSON Plan String"]
    RawJSON --> ParsePlan["orchestrate.ParsePlan()"]
    ParsePlan --> PlanStruct["orchestrate.Plan (struct)"]
    PlanStruct --> Validator["orchestrate.Plan.Validate()"]
    Validator --> KahnAlgo["orchestrate.detectCycle()"]
    
    subgraph "internal/tool/orchestrate"
        OrchestrateTool["OrchestrateTool"]
    end
    
    subgraph "internal/engine/orchestrate"
        ParsePlan["ParsePlan"]
        PlanStruct["Plan"]
        Validator["Validate"]
        KahnAlgo["detectCycle"]
    end
```
**Sources:** [internal/tool/orchestrate/orchestrate.go:119-152](), [internal/engine/orchestrate/plan.go:47-64](), [internal/engine/orchestrate/plan.go:120-156]()

### Execution Flow and Event Emission
This diagram shows the relationship between the `PlanExecutor`, the sub-agents, and the `EngineEvent` system.

```mermaid
graph TD
    Executor["orchestrate.PlanExecutor.Execute()"] --> WaveLogic["Wave Scheduling (Parallel)"]
    WaveLogic --> RunStep["orchestrate.PlanExecutor.runStep()"]
    RunStep --> SpawnSync["agent.AgentSpawner.SpawnSync()"]
    
    RunStep --> EmitStart["types.EngineEventStepDispatched"]
    SpawnSync --> StepResult["agent.SpawnResult"]
    StepResult --> EmitEnd["types.EngineEventStepCompleted / Failed"]
    
    subgraph "Event System (pkg/types)"
        EmitStart["EngineEventStepDispatched"]
        EmitEnd["EngineEventStepCompleted"]
    end
    
    subgraph "Execution Engine (internal/engine/orchestrate)"
        Executor["PlanExecutor"]
        WaveLogic["WaveLogic"]
        RunStep["runStep"]
    end
```
**Sources:** [internal/engine/orchestrate/executor.go:107-152](), [internal/engine/orchestrate/executor.go:212-250](), [internal/engine/orchestrate/executor_emit_test.go:75-86]()

---

## Summary of Key Implementation Details

| Component | File Path | Role |
| :--- | :--- | :--- |
| `OrchestrateTool` | [internal/tool/orchestrate/orchestrate.go]() | Entry point for L1; manages Planner retries and degradation. |
| `Plan` | [internal/engine/orchestrate/plan.go]() | Defines the DAG structure and validation logic. |
| `PlanExecutor` | [internal/engine/orchestrate/executor.go]() | Orchestrates parallel execution and context flow. |
| `BudgetTracker` | [internal/engine/coordinator_budget.go]() | Tracks token usage and time across the orchestration. |
| `EscalationContext`| [internal/engine/coordinator_escalation.go]() | Manages state hand-off during mode transitions. |

**Sources:** [internal/tool/orchestrate/orchestrate.go:67-73](), [internal/engine/orchestrate/plan.go:32-34](), [internal/engine/orchestrate/executor.go:83-86](), [internal/engine/coordinator_budget.go:57-65](), [internal/engine/coordinator_escalation.go:24-59]()

---

# Page: Async Agents and Messaging

# Async Agents and Messaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/async.go](internal/agent/async.go)
- [internal/agent/async_test.go](internal/agent/async_test.go)
- [internal/agent/broker.go](internal/agent/broker.go)
- [internal/agent/broker_test.go](internal/agent/broker_test.go)
- [internal/agent/loader_test.go](internal/agent/loader_test.go)
- [internal/agent/mailbox.go](internal/agent/mailbox.go)
- [internal/agent/mention.go](internal/agent/mention.go)
- [internal/tool/sendmessage/sendmessage.go](internal/tool/sendmessage/sendmessage.go)
- [internal/tool/tasktool/create.go](internal/tool/tasktool/create.go)
- [internal/tool/tasktool/get.go](internal/tool/tasktool/get.go)
- [internal/tool/tasktool/list.go](internal/tool/tasktool/list.go)
- [internal/tool/tasktool/update.go](internal/tool/tasktool/update.go)
- [internal/tool/teamtool/create.go](internal/tool/teamtool/create.go)
- [internal/tool/teamtool/delete.go](internal/tool/teamtool/delete.go)

</details>



This section covers the asynchronous execution model for sub-agents and the messaging infrastructure that enables coordination between them. The engine uses a **Mailbox pattern** managed by a **MessageBroker** to facilitate non-blocking communication, team coordination, and @-mention routing.

## Async Agent Execution

The `QueryEngine` supports launching sub-agents asynchronously. Unlike synchronous execution, an async spawn returns an `agentID` immediately while the sub-agent runs in a background goroutine.

### Lifecycle Management
The state of background agents is tracked by the `AgentRegistry` [internal/agent/async.go:43-46](). Each `AsyncAgent` maintains a status, start/end timestamps, and a cancellation function [internal/agent/async.go:24-34]().

| Status | Description |
| :--- | :--- |
| `running` | The agent is currently executing its query loop [internal/agent/async.go:16](). |
| `completed` | The agent finished successfully and returned a result [internal/agent/async.go:18](). |
| `failed` | The agent encountered a terminal error [internal/agent/async.go:19](). |
| `cancelled` | The agent was stopped via its `context.CancelFunc` [internal/agent/async.go:20](). |

Sources: [internal/agent/async.go:12-34](), [internal/agent/async_test.go:43-55]()

### Async Registry Operations
The `AgentRegistry` provides thread-safe methods to manage the background pool:
*   **Register**: Adds a new `AsyncAgent` to the tracking map [internal/agent/async.go:56-60]().
*   **SetResult**: Stores the final `SpawnResult` and any error once the goroutine exits [internal/agent/async.go:94-101]().
*   **Cancel**: Triggers the `context.CancelFunc` associated with the specific `agentID` [internal/agent/async.go:117-133]().

Sources: [internal/agent/async.go:43-160](), [internal/agent/async_test.go:8-137]()

## MessageBroker and Mailbox Pattern

The messaging system follows a decentralized mailbox architecture where every agent (and the parent session) has a dedicated queue.

### MessageBroker
The `MessageBroker` acts as the central router [internal/agent/broker.go:12-16](). It maintains a map of agent names to `Mailbox` instances and tracks team memberships via `teamID`.

*   **Registration**: Agents register themselves via `Register(name, teamID)` to receive a `Mailbox` [internal/agent/broker.go:27-38]().
*   **Routing**: Messages are delivered to specific recipients via `Send` [internal/agent/broker.go:62-81]() or to entire teams via `Broadcast` [internal/agent/broker.go:84-113]().

### Mailbox
A `Mailbox` is a thread-safe wrapper around a buffered Go channel [internal/agent/mailbox.go:6-11]().
*   **Buffer Size**: Defaults to 64 messages [internal/agent/broker.go:31]().
*   **Non-blocking Send**: The `Send` method returns `false` if the mailbox is full or closed, preventing the broker from hanging on slow consumers [internal/agent/broker_test.go:154-183]().

### Messaging Code Entity Mapping
The following diagram bridges the tool execution to the internal broker structures.

**Messaging System Architecture**
```mermaid
graph TD
    subgraph "Tool Space"
        SMT["SendMessage Tool (internal/tool/sendmessage/sendmessage.go)"]
    end

    subgraph "Broker Space"
        MBR["MessageBroker (internal/agent/broker.go)"]
        MBS["Mailbox (internal/agent/mailbox.go)"]
        AM["AgentMessage (struct)"]
    end

    SMT -->|Execute| MBR
    MBR -->|Broadcast/Send| AM
    AM -->|delivered to| MBS
    MBS -->|Receive()| Recipient["Target Agent"]
```
Sources: [internal/tool/sendmessage/sendmessage.go:74-142](), [internal/agent/broker.go:12-24](), [internal/agent/mailbox.go:6-11]()

## @-Mention Routing

The engine uses a `MentionParser` to allow users (or other agents) to target specific agent definitions by prefixing their message with an `@` symbol.

### Parsing Logic
The `MentionParser` performs a "longest-match" search against the `AgentDefinitionRegistry`. This ensures that if both `@code` and `@code-reviewer` agents exist, the correct one is selected based on the full string.

*   **Location**: The mention must be at the start of the message (leading whitespace is ignored).
*   **Boundary**: The character following the agent name must be whitespace or the end of the string.

Sources: [internal/agent/mention.go:7-59](), [internal/agent/loader_test.go:110-178]()

## Team and Task Management

Teams are coordinated using a combination of the `TeamManager` and specialized tools.

### Team Coordination
The `TeamManager` handles the lifecycle of agent groups.
*   **TeamCreate**: Creates a new team context and optionally assigns a leader [internal/tool/teamtool/create.go:67-93]().
*   **TeamDelete**: Removes a team and cleans up associated resources [internal/tool/teamtool/delete.go:51-71]().

### Task Tracking
Agents within a team use the `tasktool` suite to manage shared state:
*   **TaskCreate**: Adds a task with a `subject`, `description`, and `activeForm` (for progress tracking) [internal/tool/tasktool/create.go:63-90]().
*   **TaskUpdate**: Modifies status (e.g., `pending` to `completed`), owner, or dependencies (`addBlocks`) [internal/tool/tasktool/update.go:65-116]().
*   **TaskList/Get**: Provides visibility into the team's current backlog [internal/tool/tasktool/list.go:40-84](), [internal/tool/tasktool/get.go:57-75]().

Sources: [internal/tool/teamtool/create.go](), [internal/tool/tasktool/create.go](), [internal/tool/tasktool/update.go](), [internal/tool/tasktool/list.go]()

## Mailbox Waiting in Query Loop

A critical feature of the engine is its ability to wait for asynchronous background tasks before terminating a session.

### The Wait Mechanism
The `AgentRegistry` provides a helper `HasRunningForParent(parentSessionID)` [internal/agent/async.go:138-147](). The engine uses this to determine if it should block and listen to the session's mailbox for incoming notifications.

**Async Sub-agent Completion Flow**
```mermaid
sequenceDiagram
    participant QL as "Query Loop"
    participant REG as "AgentRegistry"
    participant SA as "Sub-agent Goroutine"
    participant BR as "MessageBroker"

    QL->>REG: HasRunningForParent(sessionID)
    REG-->>QL: true
    QL->>QL: Block on Mailbox.Receive()
    
    SA->>SA: Task Finished
    SA->>BR: Send(AgentMessage{Type: MessageTypeShutdownResponse})
    BR->>QL: Deliver to Session Mailbox
    QL->>QL: Resume Loop
```
Sources: [internal/agent/async.go:138-147](), [internal/tool/sendmessage/sendmessage.go:101-111](), [internal/agent/broker.go:62-81]()

## Key Classes and Functions

| Class/Function | File | Role |
| :--- | :--- | :--- |
| `MessageBroker` | [internal/agent/broker.go:12]() | Routes messages between agents and manages team membership. |
| `Mailbox` | [internal/agent/mailbox.go:6]() | Per-agent thread-safe message queue using Go channels. |
| `AsyncAgent` | [internal/agent/async.go:24]() | Struct tracking background execution state and metadata. |
| `AgentRegistry` | [internal/agent/async.go:43]() | Central registry for all active and historical async agents. |
| `SendMessage` | [internal/tool/sendmessage/sendmessage.go:16]() | Tool enabling agents to communicate via the Broker. |
| `TaskStore` | [internal/tool/tasktool/create.go:15]() | Interface for persisting team tasks and status. |

Sources: [internal/agent/broker.go](), [internal/agent/mailbox.go](), [internal/agent/async.go](), [internal/tool/sendmessage/sendmessage.go](), [internal/tool/tasktool/create.go]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tool/askuserquestion/askuserquestion.go](internal/tool/askuserquestion/askuserquestion.go)
- [internal/tool/askuserquestion/askuserquestion_test.go](internal/tool/askuserquestion/askuserquestion_test.go)
- [internal/tool/context_key.go](internal/tool/context_key.go)
- [internal/tool/registry.go](internal/tool/registry.go)
- [internal/tool/skilltool/skilltool.go](internal/tool/skilltool/skilltool.go)
- [internal/tool/tool.go](internal/tool/tool.go)
- [internal/tool/websearch/websearch.go](internal/tool/websearch/websearch.go)
- [internal/tool/websearch/websearch_test.go](internal/tool/websearch/websearch_test.go)

</details>



The Tool System is a modular framework that allows the Large Language Model (LLM) to interact with the external world. It defines how tools are described to the model, how their inputs are validated, and how they are executed either on the server or routed back to the client via the WebSocket protocol.

## Core Interface

All tools in the engine must implement the `Tool` interface. This interface ensures that the system can uniformly handle registration, schema generation, and execution. The system uses Go's type-assertion idiom to check for optional capabilities like interruptibility or result size limiting.

| Method | Purpose |
| :--- | :--- |
| `Name()` | Unique identifier for the tool (e.g., `Bash`, `WebSearch`). [internal/tool/tool.go:18]() |
| `Description()` | Human-readable instructions provided to the LLM in the system prompt. [internal/tool/tool.go:21]() |
| `InputSchema()` | Returns a JSON Schema defining the expected arguments for the tool. [internal/tool/tool.go:24]() |
| `Execute()` | The logic performed when the tool is called. [internal/tool/tool.go:27]() |
| `ValidateInput()` | Pre-execution check to ensure the LLM provided valid JSON arguments. [internal/tool/tool.go:43]() |

**Sources:** [internal/tool/tool.go:16-44]()

### Optional Capabilities
Tools can opt-in to specialized behaviors by implementing additional interfaces:
*   **`ClientRoutedTool`**: Forces execution to the UI client (e.g., `AskUserQuestion`). [internal/tool/tool.go:135-137]()
*   **`InterruptibleTool`**: Defines if a tool should cancel or block when new user input arrives. [internal/tool/tool.go:97-99]()
*   **`PermissionPreChecker`**: Allows a tool to bypass or auto-allow specific inputs (e.g., `SkillTool` auto-allowing safe properties). [internal/tool/tool.go:120-122](), [internal/tool/skilltool/skilltool.go:189-211]()

## Tool Lifecycle and Registry

The `Registry` acts as the central store for all available tools. During the initialization of a session or a sub-agent, a `ToolPool` is assembled to manage the active toolset for that specific context.

1.  **Discovery**: Tools are registered in the `Registry` [internal/tool/registry.go:12-16]().
2.  **Assembly**: A `ToolPool` is created, filtering tools based on `IsEnabled()` and any specific `denyRules` [internal/tool/registry.go:78-92]().
3.  **Ordering**: Tools are sorted alphabetically by name to ensure prompt-cache stability [internal/tool/registry.go:63-75]().
4.  **Context Injection**: Tools receive a `ToolUseContext` containing session-specific data like `Cwd`, `SessionID`, and `ArtifactStore` handles [internal/tool/context_key.go:18-26](), [internal/tool/context_key.go:105-118]().

**Tool Assembly and Execution Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        REG["tool.Registry"]
        POOL["tool.ToolPool"]
        BT["Built-in Tools (Bash, FileRead)"]
        SK["skilltool.SkillTool"]
    end

    BT -->|Register| REG
    SK -->|Register| REG
    REG -->|EnabledTools| POOL
    
    POOL -->|FilterByAgentTier| FINAL["Filtered Tool Set"]
    FINAL -->|Execute| EXEC["Tool.Execute(ctx, input)"]
    
    subgraph "Context Injection"
        TUC["types.ToolUseContext"]
        EXEC -.->|GetToolUseContext| TUC
    end
```
**Sources:** [internal/tool/registry.go:12-16](), [internal/tool/context_key.go:18-26](), [internal/tool/skilltool/skilltool.go:124-128]()

## Safety and Restrictions

The system manages risk through safety levels and agent-specific filtering.

*   **Safety Levels**: Tools are classified as `SafetySafe` (read-only), `SafetyCaution` (local mutations), or `SafetyDangerous` (shell/external access). [internal/tool/websearch/websearch.go:63]()
*   **Agent Filtering**: Sub-agents (L3 Workers) are often restricted from using high-privilege tools like `Bash` unless explicitly permitted in their `AgentDefinition`. [internal/tool/skilltool/skilltool.go:104-109]()
*   **Skill Whitelisting**: The `SkillTool` checks an `AllowedSkills` whitelist stored in the context to ensure sub-agents only use skills they are authorized for. [internal/tool/context_key.go:53-63]()

## Routing: Server vs. Client

The engine supports two primary execution paths for tools:

1.  **Server-Routed**: The tool's `Execute` method runs directly on the engine server. This is the default for filesystem and shell tools.
2.  **Client-Routed**: Execution is delegated to the connected WebSocket client. This is mandatory for tools that require human interaction.

**Tool Routing Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        USER["User Question"]
        DECISION["LLM decides to use Tool"]
    end

    subgraph "Code Entity Space"
        QE["QueryEngine"]
        WS["websocket.Conn"]
        CR["tool.ClientRoutedTool"]
        EX["tool.Tool.Execute()"]
        ASK["askuserquestion.Tool"]
    end

    USER --> QE
    QE --> DECISION
    DECISION -->|Check Interface| CR
    
    CR -->|IsClientRouted=true| WS
    CR -->|IsClientRouted=false| EX
    
    ASK ---|Implements| CR
    WS -->|tool.call event| CLIENT["WebSocket Client (UI)"]
```
**Sources:** [internal/tool/tool.go:135-137](), [internal/tool/askuserquestion/askuserquestion.go:149-154]()

---

## Specialized Tool Subsystems

For detailed documentation on specific categories of tools, refer to the following child pages:

*   **[Built-in File and Shell Tools](#4.1)**: Documents the core filesystem (Read/Write/Edit/Glob) and terminal (`Bash`) tools, including platform-specific execution logic.
*   **[Web and Search Tools](#4.2)**: Covers the two-stage retrieval design of `WebSearch` and `WebFetch`, along with the `AskUserQuestion` client-routed interaction pattern.
*   **[Agent and Orchestration Tools](#4.3)**: Details tools used for spawning sub-agents (`AgentTool`), managing tasks, and the `Orchestrate` planning tool.
*   **[Skill Tool](#4.4)**: Explains the bridge between the LLM and the command registry, including how skills are discovered and how their prompts are injected into the conversation.

---

# Page: Built-in File and Shell Tools

# Built-in File and Shell Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tool/bash/bash.go](internal/tool/bash/bash.go)
- [internal/tool/bash/proc_unix.go](internal/tool/bash/proc_unix.go)
- [internal/tool/bash/proc_windows.go](internal/tool/bash/proc_windows.go)
- [internal/tool/fileedit/fileedit.go](internal/tool/fileedit/fileedit.go)
- [internal/tool/fileread/fileread.go](internal/tool/fileread/fileread.go)
- [internal/tool/filewrite/filewrite.go](internal/tool/filewrite/filewrite.go)
- [internal/tool/filewrite/filewrite_test.go](internal/tool/filewrite/filewrite_test.go)
- [internal/tool/glob/glob.go](internal/tool/glob/glob.go)
- [internal/tool/grep/grep.go](internal/tool/grep/grep.go)
- [internal/tool/webfetch/webfetch.go](internal/tool/webfetch/webfetch.go)
- [pkg/types/tool.go](pkg/types/tool.go)

</details>



This page documents the core set of tools provided by the `harnessclaw-engine` for interacting with the local file system and executing shell commands. These tools form the foundational capabilities for agents to explore codebases, modify files, and run build or test scripts.

## Overview of Tools

The built-in tools are categorized into **Shell Execution** (Bash) and **File Operations** (Read, Write, Edit, Glob, Grep). All tools implement the `tool.Tool` interface and are governed by the engine's permission system.

### Tool Metadata Summary

| Tool Name | Class Name | Safety Level | Read-Only | Platform Support |
| :--- | :--- | :--- | :--- | :--- |
| `Bash` | `BashTool` | `SafetyDangerous` | No | Unix-like & Windows |
| `Read` | `FileReadTool` | `SafetySafe` | Yes | Cross-platform |
| `Write` | `FileWriteTool` | `SafetyCaution` | No | Cross-platform |
| `Edit` | `FileEditTool` | `SafetyCaution` | No | Cross-platform |
| `Glob` | `GlobTool` | `SafetySafe` | Yes | Cross-platform |
| `Grep` | `GrepTool` | `SafetySafe` | Yes | Requires `rg` (ripgrep) |

---

## Shell Execution: Bash Tool

The `Bash` tool allows agents to execute arbitrary shell commands. It maintains stateful context, specifically the current working directory (CWD), across multiple tool calls within a session.

### Implementation Details
The `BashTool` struct manages the execution environment and directory persistence [internal/tool/bash/bash.go:42-49]().

- **State Persistence**: The tool tracks `cwd` using a `sync.Mutex` [internal/tool/bash/bash.go:47](). It wraps user commands to update this directory by writing the result of `pwd -P` to a temporary file after the command execution [internal/tool/bash/bash.go:172-176]().
- **Timeout Management**: Commands are capped at a maximum of 10 minutes [internal/tool/bash/bash.go:27](). If a timeout occurs, the tool attempts to kill the entire process group on Unix-like systems to prevent orphaned processes [internal/tool/bash/proc_unix.go:12-17]().
- **Environment**: Child processes inherit the system environment but are injected with `CLAUDECODE=1` and `GIT_EDITOR=true` to ensure non-interactive behavior in CLI tools [internal/tool/bash/bash.go:247-251]().

### Platform Specifics
The tool uses build tags to handle process management and shell resolution:
- **Unix (`proc_unix.go`)**: Resolves to `/bin/bash` or `$SHELL`. Uses `syscall.Setpgid` to enable group killing [internal/tool/bash/proc_unix.go:12-28]().
- **Windows (`proc_windows.go`)**: Resolves to `cmd.exe` or `$COMSPEC`. Uses standard `Process.Kill` [internal/tool/bash/proc_windows.go:10-22]().

### Data Flow: Bash Command Execution
The following diagram illustrates how a natural language request to "list files" results in a stateful shell execution.

```mermaid
sequenceDiagram
    participant LLM as "LLM (Assistant)"
    participant BT as "bash.BashTool"
    participant OS as "Operating System"
    participant FS as "Filesystem (Temp CWD File)"

    LLM->>BT: "Execute(command: 'cd src && ls')"
    BT->>BT: "Lock cwdMu"
    BT->>FS: "CreateTemp('bash-cwd-*')"
    BT->>BT: "Wrap command with 'pwd -P > temp_file'"
    BT->>OS: "exec.CommandContext(wrapped_command)"
    OS-->>BT: "CombinedOutput (stdout/stderr)"
    BT->>FS: "ReadFile(temp_file)"
    BT->>BT: "Update b.cwd (src/)"
    BT->>BT: "Unlock cwdMu"
    BT-->>LLM: "ToolResult (file list + exit_code)"
```
Sources: [internal/tool/bash/bash.go:113-237](), [internal/tool/bash/proc_unix.go:12-17]()

---

## File Operations

### FileRead (`Read`)
Reads file contents with mandatory line numbering (similar to `cat -n`).
- **Input**: `file_path` (absolute), `offset` (start line), `limit` (number of lines) [internal/tool/fileread/fileread.go:21-25]().
- **Behavior**: Defaults to reading 2000 lines [internal/tool/fileread/fileread.go:94](). It uses a `bufio.Scanner` with a 1MB buffer to handle exceptionally long lines [internal/tool/fileread/fileread.go:110-112]().

### FileWrite (`Write`)
Writes or overwrites a file with complete content.
- **Safety**: Requires the target directory to exist [internal/tool/filewrite/filewrite.go:94-97]().
- **Permissions**: If the file already exists, the tool preserves existing file permissions [internal/tool/filewrite/filewrite.go:99-103]().
- **Working Directory**: If no absolute path is provided, it suggests a default directory at `~/.harnessclaw/files` [internal/tool/filewrite/filewrite.go:129-136]().

### FileEdit (`Edit`)
Performs precise string replacements within a file.
- **Validation**: The `old_string` must be unique within the file unless `replace_all` is set to `true` [internal/tool/fileedit/fileedit.go:100-113]().
- **Execution**: Reads the entire file into memory, performs the replacement, and writes it back while preserving file modes [internal/tool/fileedit/fileedit.go:124-139]().

### Search Tools: Glob & Grep
These tools allow for efficient discovery of files and patterns.

- **Glob**: Supports `**` recursive patterns. It implements a custom `walkGlob` function that traverses the directory tree and matches relative paths [internal/tool/glob/glob.go:158-182](). Results are sorted by modification time (most recent first) [internal/tool/glob/glob.go:115-117]().
- **Grep**: A wrapper around the `rg` (ripgrep) binary. It supports multiple output modes: `content`, `files_with_matches` (default), and `count` [internal/tool/grep/grep.go:191-199](). It also supports multiline matching via the `-U` flag [internal/tool/grep/grep.go:217-219]().

---

## Technical Entity Mapping

The following diagram maps the high-level tool concepts to their specific implementation structures and validation logic.

```mermaid
classDiagram
    class "ToolInterface" {
        <<interface>>
        +Name() string
        +InputSchema() map[string]any
        +Execute(ctx, input) ToolResult
    }

    class "BashTool" {
        -cwd string
        -shell string
        +Execute()
        -setProcAttr(cmd)
    }

    class "FileWriteTool" {
        -cfg ToolConfig
        +Execute()
        +ValidateInput()
    }

    class "ToolResult" {
        +Content string
        +IsError bool
        +Metadata map[string]any
    }

    class "writeInput" {
        +FilePath string
        +Content string
    }

    "ToolInterface" <|-- "BashTool"
    "ToolInterface" <|-- "FileWriteTool"
    "FileWriteTool" ..> "writeInput" : "unmarshals"
    "BashTool" ..> "ToolResult" : "returns"
    "FileWriteTool" ..> "ToolResult" : "returns"
```
Sources: [internal/tool/bash/bash.go:42-49](), [internal/tool/filewrite/filewrite.go:19-28](), [pkg/types/tool.go:11-21]()

## Input Schemas and Constraints

All tools perform JSON validation in their `ValidateInput` method before execution.

| Tool | Required Fields | Key Constraints |
| :--- | :--- | :--- |
| `Bash` | `command` | Cannot be empty [internal/tool/bash/bash.go:106-108](). |
| `Read` | `file_path` | Must be a file, not a directory [internal/tool/fileread/fileread.go:88-90](). |
| `Write` | `file_path`, `content` | `file_path` must be absolute [internal/tool/filewrite/filewrite.go:73-75](). |
| `Edit` | `file_path`, `old_string`, `new_string` | `old_string` and `new_string` must be different [internal/tool/fileedit/fileedit.go:78-80](). |
| `Glob` | `pattern` | Maximum 1000 results returned [internal/tool/glob/glob.go:20](). |
| `Grep` | `pattern` | Truncates output at 30,000 characters [internal/tool/grep/grep.go:18](). |

### Truncation Logic
To prevent LLM context overflow, tools that produce large volumes of text (Bash, Read, Glob, Grep) implement truncation. For example, the `Bash` tool uses a `truncateOutput` helper to cap results at `maxOutputLen` (30,000 characters) [internal/tool/bash/bash.go:24-31](), [internal/tool/bash/bash.go:225]().

Sources: [internal/tool/bash/bash.go:101-110](), [internal/tool/filewrite/filewrite.go:65-80](), [internal/tool/fileread/fileread.go:66-75](), [internal/tool/fileedit/fileedit.go:70-82](), [internal/tool/glob/glob.go:65-74](), [internal/tool/grep/grep.go:97-106]()

---

# Page: Web and Search Tools

# Web and Search Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tool/askuserquestion/askuserquestion.go](internal/tool/askuserquestion/askuserquestion.go)
- [internal/tool/askuserquestion/askuserquestion_test.go](internal/tool/askuserquestion/askuserquestion_test.go)
- [internal/tool/langdetect.go](internal/tool/langdetect.go)
- [internal/tool/langdetect_test.go](internal/tool/langdetect_test.go)
- [internal/tool/tavilysearch/tavilysearch.go](internal/tool/tavilysearch/tavilysearch.go)
- [internal/tool/tavilysearch/tavilysearch_test.go](internal/tool/tavilysearch/tavilysearch_test.go)
- [internal/tool/tool.go](internal/tool/tool.go)
- [internal/tool/websearch/websearch.go](internal/tool/websearch/websearch.go)
- [internal/tool/websearch/websearch_test.go](internal/tool/websearch/websearch_test.go)

</details>



The HarnessClaw Engine provides a robust suite of tools for information retrieval from the open web and direct interaction with the end-user. These tools are designed with a "two-stage retrieval" philosophy to minimize context window bloat and a "client-routed" pattern for tools that require human UI interaction.

## Two-Stage Web Retrieval

To optimize token usage and cost, the engine implements a two-stage retrieval pattern for web content. Instead of fetching full page contents for every search result, the search tools initially return only titles, URLs, and brief summaries. The LLM then selectively invokes `WebFetch` only for the URLs it deems highly relevant.

### WebSearch (iFly API)
The `WebSearchTool` uses the iFly search API with HMAC-signed requests [internal/tool/websearch/websearch.go:36-41](). It supports a "summary-only" mode that cuts injected context by approximately 10x compared to full-text injection [internal/tool/websearch/websearch.go:198-207]().

*   **Implementation**: It builds a signed URL using API keys and secrets provided in the `WebSearchConfig` [internal/tool/websearch/websearch.go:107]().
*   **Truncation Logic**: If the API does not provide a curated snippet, the tool falls back to truncating the full text to a configurable `MaxSummaryChars` [internal/tool/websearch/websearch.go:230-233]().
*   **LLM Guidance**: The tool result includes a footer hint instructing the LLM to use `WebFetch` for deeper dives if the summary is insufficient [internal/tool/websearch/websearch.go:253-255]().

### TavilySearch
The `TavilySearchTool` provides an alternative search provider via the Tavily API [internal/tool/tavilysearch/tavilysearch.go:33-38]().

*   **Search Depths**: Supports `basic` (1 credit, summary only) and `advanced` (2 credits, multiple fragments) [internal/tool/tavilysearch/tavilysearch.go:93-97]().
*   **Raw Content**: While it can include markdown-cleaned full text via `include_raw_content`, the engine's default guidance to the LLM is to prefer the two-stage approach to manage token usage [internal/tool/tavilysearch/tavilysearch.go:128-131]().

### WebFetch
The `WebFetchTool` is the second stage of the retrieval process. It performs direct HTTP GET requests to specific URLs.

*   **Processing**: It strips basic HTML tags for readability and enforces a `maxBodySize` (typically 1MB-2MB depending on implementation) [internal/tool/tavilysearch/tavilysearch.go:25]().
*   **Safety**: It ensures secure transport and appropriate headers to mimic standard browser requests.

**Web Tool Interaction Flow**
The following diagram illustrates the interaction between the LLM, the Search tools, and the Fetch tool.

```mermaid
sequenceDiagram
    participant LLM as "LLM (QueryEngine)"
    participant WS as "WebSearchTool / TavilySearchTool"
    participant WF as "WebFetchTool"
    participant API as "External Search/Web API"

    LLM->>WS: "Execute(query='latest Go features')"
    WS->>API: "POST /search (HMAC Signed)"
    API-->>WS: "JSON (Results + Snippets)"
    WS-->>LLM: "List of [Title, URL, Summary]"
    
    Note over LLM: "LLM analyzes summaries"
    
    LLM->>WF: "Execute(url='https://go.dev/doc/go1.22')"
    WF->>API: "GET (Target URL)"
    API-->>WF: "HTML Content"
    WF->>WF: "Cleaning & Truncation"
    WF-->>LLM: "Cleaned Markdown Text"
```
Sources: [internal/tool/websearch/websearch.go:95-260](), [internal/tool/tavilysearch/tavilysearch.go:153-240](), [internal/tool/websearch/websearch_test.go:42-65]()

---

## Client-Routed Tools: AskUserQuestion

`AskUserQuestion` represents a unique tool category: the `ClientRoutedTool` [internal/tool/askuserquestion/askuserquestion.go:149-154](). Unlike file or search tools that run on the server, this tool **must** be executed by the connected client (UI) to interact with the human user.

### Mechanism
When the LLM calls `AskUserQuestion`, the engine detects the `ClientRoutedTool` interface [internal/tool/tool.go:124-137](). Instead of calling a local `Execute()` method, the engine sends a `tool.call` event over the WebSocket to the client [internal/tool/askuserquestion/askuserquestion.go:6-13]().

*   **Input Schema**: Supports a `question`, a list of `options` for buttons/dropdowns, and a `multi` select flag [internal/tool/askuserquestion/askuserquestion.go:33-50]().
*   **Blocking Behavior**: The tool is marked as `IsLongRunning()`, meaning the engine's query loop will wait for the user to respond via a `tool.result` message [internal/tool/askuserquestion/askuserquestion.go:79]().
*   **Interrupt Logic**: If the user sends a new message while a question is pending, the tool returns `InterruptCancel`, as the new user input likely renders the previous question moot [internal/tool/askuserquestion/askuserquestion.go:89-91]().
*   **Server Fallback**: If `Execute` is reached on the server (e.g., in a test without a client), it returns an error explicitly stating that `client_tools=true` is required [internal/tool/askuserquestion/askuserquestion.go:160-169]().

**Tool Routing Logic**
This diagram shows how `ClientRoutedTool` impacts the `QueryEngine` flow.

```mermaid
graph TD
    subgraph "Server Space (harnessclaw-engine)"
        QE["QueryEngine.runQueryLoop"]
        TR["ToolRegistry"]
        AUQ["askuserquestion.Tool"]
        WS["websearch.WebSearchTool"]
    end

    subgraph "Client Space (WebSocket)"
        UI["Frontend UI"]
    end

    QE -->|Find Tool| TR
    TR -->|Return| AUQ
    TR -->|Return| WS

    QE -->|Check IsClientRouted| AUQ
    AUQ -.->|true| QE
    QE -->|Emit tool.call| UI
    UI -->|Emit tool.result| QE

    QE -->|Check IsClientRouted| WS
    WS -.->|false| QE
    QE -->|Execute()| WS
    WS -->|Return Result| QE
```
Sources: [internal/tool/tool.go:124-137](), [internal/tool/askuserquestion/askuserquestion.go:149-154](), [internal/tool/askuserquestion/askuserquestion.go:160-169]()

---

## Utility Logic

### Language Detection
The `tool` package includes a `ExtToLanguage` utility used to map file extensions (including the leading dot) to Markdown syntax highlighters [internal/tool/langdetect.go:8-85](). This is essential for rendering fetched web content or file reads correctly in the LLM context.

| Extension | Language Identifier |
| :--- | :--- |
| `.go` | `go` |
| `.py` | `python` |
| `.js`, `.ts` | `javascript`, `typescript` |
| `.sh`, `.bash` | `bash` |
| `.yaml`, `.yml` | `yaml` |
| `.rs` | `rust` |

### Truncation and Limits
To protect the LLM's context window, strict limits are enforced across all search tools:

| Tool | Limit Type | Value | Source |
| :--- | :--- | :--- | :--- |
| `TavilySearch` | Max Raw Content | 3000 Chars | [internal/tool/tavilysearch/tavilysearch.go:28]() |
| `TavilySearch` | Max Snippet | 1000 Chars | [internal/tool/tavilysearch/tavilysearch.go:29]() |
| `WebSearch` | Max Summary | `MaxSummaryChars` | [internal/tool/websearch/websearch.go:232]() |
| `TavilySearch` | Max Results | 20 | [internal/tool/tavilysearch/tavilysearch.go:107]() |

Sources: [internal/tool/langdetect.go:1-85](), [internal/tool/tavilysearch/tavilysearch.go:22-30](), [internal/tool/websearch/websearch.go:230-235]()

---

# Page: Agent and Orchestration Tools

# Agent and Orchestration Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/definition.go](internal/agent/definition.go)
- [internal/engine/dispatch_test.go](internal/engine/dispatch_test.go)
- [internal/engine/l1_test.go](internal/engine/l1_test.go)
- [internal/tool/agenttool/agenttool.go](internal/tool/agenttool/agenttool.go)
- [internal/tool/agenttool/agenttool_test.go](internal/tool/agenttool/agenttool_test.go)
- [internal/tool/agenttool/input.go](internal/tool/agenttool/input.go)
- [internal/tool/artifacttool/write.go](internal/tool/artifacttool/write.go)
- [internal/tool/bash/prompt.go](internal/tool/bash/prompt.go)
- [internal/tool/restrictions.go](internal/tool/restrictions.go)
- [internal/tool/sendmessage/sendmessage.go](internal/tool/sendmessage/sendmessage.go)
- [internal/tool/specialists/input.go](internal/tool/specialists/input.go)
- [internal/tool/specialists/specialists_test.go](internal/tool/specialists/specialists_test.go)
- [internal/tool/tasktool/create.go](internal/tool/tasktool/create.go)
- [internal/tool/tasktool/get.go](internal/tool/tasktool/get.go)
- [internal/tool/tasktool/list.go](internal/tool/tasktool/list.go)
- [internal/tool/tasktool/update.go](internal/tool/tasktool/update.go)
- [internal/tool/teamtool/create.go](internal/tool/teamtool/create.go)
- [internal/tool/teamtool/delete.go](internal/tool/teamtool/delete.go)

</details>



Agent and Orchestration tools provide the mechanism for the LLM to delegate work, manage multi-agent teams, and track complex task states. These tools bridge the gap between a single-agent query loop and a distributed multi-agent system by allowing agents to spawn sub-agents (L3 workers), communicate via messaging, and manage persistent task objects.

## The Task Tool (Agent Spawner)

The `AgentTool` (registered to the LLM as `Task`) is the primary mechanism for L1/L2 agents to delegate work to sub-agents [internal/tool/agenttool/agenttool.go:23-32](). It supports both synchronous execution (waiting for the sub-agent to finish) and asynchronous execution (launching in the background) [internal/tool/agenttool/agenttool.go:157-190]().

### Execution Flow and Data Mapping
When the LLM calls the `Task` tool, the engine maps the input to a `SpawnConfig` which is then processed by an `AgentSpawner` [internal/tool/agenttool/agenttool.go:97-117]().

| LLM Input Field | `SpawnConfig` Field | Description |
| :--- | :--- | :--- |
| `prompt` | `Prompt` | The instruction for the sub-agent [internal/tool/agenttool/input.go:12](). |
| `subagent_type` | `SubagentType` | Resolved to an internal `AgentType` (e.g., `sync`) [internal/tool/agenttool/agenttool.go:94-100](). |
| `expected_outputs` | `ExpectedOutputs` | A contract defining required artifacts for completion [internal/tool/agenttool/input.go:23](). |
| `run_in_background` | N/A | Determines if `SpawnSync` or `SpawnAsync` is called [internal/tool/agenttool/agenttool.go:157-190](). |

### Diagram: Agent Spawning Architecture
This diagram shows the transition from the `AgentTool` code entity to the `AgentSpawner` interface and the resulting sub-agent lifecycle.

```mermaid
graph TD
    subgraph "Tool Execution Space"
        A["AgentTool.Execute()"] -- "parseInput" --> B["agent.SpawnConfig"]
        A -- "GetToolUseContext" --> C["ParentSessionID"]
    end

    subgraph "Agent Service Space"
        D["agent.AgentSpawner (Interface)"]
        E["SpawnSync()"]
        F["SpawnAsync()"]
    end

    B --> D
    C --> D
    D -->|input.RunInBackground == false| E
    D -->|input.RunInBackground == true| F

    E --> G["L3 Query Loop (Blocking)"]
    F --> H["L3 Background Loop (Non-blocking)"]
    
    G -- "SubmitTaskResult" --> I["types.ToolResult"]
    H --> J["AgentID Returned Immediately"]
```
**Sources:** [internal/tool/agenttool/agenttool.go:67-190](), [internal/tool/agenttool/agenttool.go:97-117]()

## Specialists and Orchestrate Tools

The `Specialists` tool is the primary entry point for L1 (Emma) to delegate complex, multi-step requests to the L2 layer [internal/tool/specialists/input.go:13-17](). Unlike the generic `Task` tool, `Specialists` implies a delegation to a coordinator that will decompose the task into steps [internal/tool/specialists/input.go:41-44]().

*   **`Specialists`**: Takes a pre-clarified `task` string and an optional `description`. It is marked as `IsLongRunning` because it manages a sub-agent lifecycle [internal/tool/specialists/specialists_test.go:33-35]().
*   **Input Validation**: Rejects empty tasks to ensure the L1 has clarified ambiguity via `AskUserQuestion` before delegating [internal/tool/specialists/input.go:31-34]().
*   **Output Integration**: Captures deliverables from the sub-agent and surfaces them in the `ToolResult` metadata [internal/tool/specialists/specialists_test.go:169-189]().

**Sources:** [internal/tool/specialists/input.go:9-51](), [internal/tool/specialists/specialists_test.go:28-42]()

## Task Management Tools

The `tasktool` package provides a suite of tools for managing persistent task objects stored in a `task.Store`. These tools allow agents to maintain a shared state of work items, dependencies, and owners.

*   **`TaskCreate`**: Adds a new task to the list with a `subject`, `description`, and `activeForm` [internal/tool/tasktool/create.go:23-38]().
*   **`TaskUpdate`**: Modifies existing tasks, including status transitions (e.g., `pending` to `completed`) or assigning an `owner` [internal/tool/tasktool/update.go:1-44]().
*   **`TaskList`**: Returns a summary of all tasks in the current `scopeID`, filtering out completed blockers to show only active dependencies [internal/tool/tasktool/list.go:1-77]().
*   **`TaskGet`**: Retrieves the full details of a specific task by ID [internal/tool/tasktool/get.go:1-36]().

**Sources:** [internal/tool/tasktool/create.go:13-17](), [internal/tool/tasktool/create.go:73-84]()

## Team and Messaging Tools

Multi-agent coordination is facilitated by the `teamtool` and `sendmessage` packages. These tools allow agents to organize into teams and exchange structured or plain-text messages.

### Team Management
*   **`TeamCreate`**: Initializes a new team via the `TeamManager`. It requires a `team_name` and optional `description` [internal/tool/teamtool/create.go:32-46]().
*   **`TeamDelete`**: Removes a team. The implementation prevents deletion if the team still has active members [internal/tool/teamtool/delete.go:30-71]().

### Agent Messaging
The `SendMessage` tool uses an `agent.MessageBroker` to route communication [internal/tool/sendmessage/sendmessage.go:16-22]().
*   **Targeting**: Supports specific agent names or `*` for broadcasting to all team members [internal/tool/sendmessage/sendmessage.go:43]().
*   **Message Types**: Can handle plain text or structured messages like `shutdown_request` and `shutdown_response` [internal/tool/sendmessage/sendmessage.go:85-111]().

**Sources:** [internal/tool/teamtool/create.go:16-21](), [internal/tool/sendmessage/sendmessage.go:16-22](), [internal/tool/sendmessage/sendmessage.go:113-142]()

## Tool Restrictions per Agent Tier

The engine enforces strict security and architectural boundaries by filtering available tools based on the `AgentType` and the agent's `Tier` [internal/agent/definition.go:11-30](), [internal/tool/restrictions.go:48-63]().

### Tier Definitions
*   **`TierCoordinator`**: Can dispatch other agents (L2). Runs the `runSubAgentLoop` [internal/agent/definition.go:19-23]().
*   **`TierSubAgent`**: Leaf executor (L3). Runs a pure ReAct loop and is forbidden from further dispatch [internal/agent/definition.go:25-29]().

### Restriction Strategies
The system uses a combination of blacklists and whitelists to control tool access [internal/tool/restrictions.go:151-171]().

| Agent Type | Strategy | Key Restrictions / Allowances |
| :--- | :--- | :--- |
| **L1 (Emma)** | Unrestricted | Access to `Specialists`, `WebSearch`, and `AskUserQuestion` [internal/engine/l1_test.go:137-142](). |
| **Sync (L3)** | Blacklist | Disallows `AskUserQuestion`, `Specialists`, `Orchestrate`, and recursive `Task` calls [internal/tool/restrictions.go:88-97](). |
| **Async** | Whitelist | Only basic file, web, and shell tools allowed (`Read`, `Bash`, `Write`, etc.) [internal/tool/restrictions.go:105-121](). |
| **Teammate** | Whitelist | `AsyncAgentAllowed` + Task/Team management tools [internal/tool/restrictions.go:125-132](). |
| **Coordinator** | Whitelist | Only `Agent` (Task), `SendMessage`, and `TaskStop` [internal/tool/restrictions.go:134-141](). |

### Diagram: Tool Filtering Logic
This diagram illustrates how the `FilterToolsForAgent` function maps an internal `AgentType` to a specific tool pool.

```mermaid
graph TD
    subgraph "Input Space"
        A["AgentType (Enum)"]
        B["Full ToolPool"]
    end

    subgraph "Logic: FilterToolsForAgent"
        C{AgentType?}
        D["filterByBlacklist(AllAgentDisallowed)"]
        E["filterByWhitelist(AsyncAgentAllowed)"]
        F["filterByWhitelist(TeammateCombined)"]
        G["filterByWhitelist(CoordinatorAllowed)"]
    end

    subgraph "Output Space"
        H["Sync Tool Set"]
        I["Async Tool Set"]
        J["Teammate Tool Set"]
        K["Coordinator Tool Set"]
    end

    A --> C
    B --> D
    B --> E
    B --> F
    B --> G

    C -- "AgentTypeSync" --> D
    C -- "AgentTypeAsync" --> E
    C -- "AgentTypeTeammate" --> F
    C -- "AgentTypeCoordinator" --> G

    D --> H
    E --> I
    F --> J
    G --> K
```
**Sources:** [internal/tool/restrictions.go:151-171](), [internal/tool/restrictions.go:88-141]()

## Safety Levels
Tools declare a `SafetyLevel` to inform the engine's permission pipeline [internal/tool/restrictions.go:19-25]().
*   **`SafetySafe`**: Read-only operations (e.g., `Read`, `WebSearch`).
*   **`SafetyCaution`**: Reversible local mutations (e.g., `Write`, `Edit`, `ArtifactWrite`) [internal/tool/artifacttool/write.go:64]().
*   **`SafetyDangerous`**: External side effects (e.g., `Bash`).

Tools that do not implement the `SafetyLeveler` interface default to `SafetyCaution` to ensure a fail-safe posture [internal/tool/restrictions.go:38-46]().

**Sources:** [internal/tool/restrictions.go:3-46](), [internal/tool/artifacttool/write.go:61-64]()

---

# Page: Skill Tool

# Skill Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/prompt/context.go](internal/engine/prompt/context.go)
- [internal/engine/prompt/sections/skills.go](internal/engine/prompt/sections/skills.go)
- [internal/engine/prompt/sections/tools.go](internal/engine/prompt/sections/tools.go)
- [internal/engine/subagent_test.go](internal/engine/subagent_test.go)
- [internal/tool/context_key.go](internal/tool/context_key.go)
- [internal/tool/pool.go](internal/tool/pool.go)
- [internal/tool/skilltool/prompt.go](internal/tool/skilltool/prompt.go)
- [internal/tool/skilltool/skilltool.go](internal/tool/skilltool/skilltool.go)

</details>



The `SkillTool` serves as the bridge between the LLM and the **Command Registry**. It allows the agent to discover and execute "skills"—pre-defined prompt templates and domain-specific instructions stored in `SKILL.md` files—by treating them as tools [internal/tool/skilltool/skilltool.go:1-9](). Instead of bloating the system prompt with the full content of every available skill, the `SkillTool` provides a lightweight discovery mechanism and dynamically injects full skill instructions only when invoked [internal/tool/skilltool/skilltool.go:148-151]().

### Skill Discovery and Prompt Generation

The `SkillTool` manages how skills are presented to the LLM to ensure they fit within context window constraints. This is handled by a budget-aware listing system [internal/tool/skilltool/prompt.go:51-60]().

#### Budgeting Logic
The engine allocates approximately 1% of the context window to the skill listing [internal/tool/skilltool/prompt.go:11-14](). If the total length of skill descriptions exceeds this budget, the system automatically degrades the listing quality:
1.  **Full Descriptions**: Attempts to show the name and full `WhenToUse` description [internal/tool/skilltool/prompt.go:67-78]().
2.  **Proportional Truncation**: If over budget, it truncates descriptions to a calculated `maxDescLen` based on available characters [internal/tool/skilltool/prompt.go:80-92]().
3.  **Names-Only**: In extreme cases where even truncated descriptions don't fit (less than 20 chars per description), it falls back to a simple list of skill names [internal/tool/skilltool/prompt.go:94-102]().

#### Skill Discovery Flow
The `SkillsSection` in the prompt assembly pipeline renders this listing into the system prompt [internal/engine/prompt/sections/skills.go:22-31](). It uses the `SkillListing` field populated in the `PromptContext` [internal/engine/prompt/context.go:41]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserMsg["User: '/commit the changes'"]
        SystemPrompt["System: '# 可用技能\n- commit: Generate commit msg...'"]
    end

    subgraph "Code Entity Space"
        Registry["command.Registry"]
        ST["skilltool.SkillTool"]
        PromptSect["sections.SkillsSection"]
        PCtx["prompt.PromptContext"]
    end

    Registry -- "Provides PromptCommand" --> PromptSect
    PromptSect -- "Reads SkillListing" --> PCtx
    PromptSect -- "Renders within budget" --> SystemPrompt
    UserMsg -- "Triggers Tool Call" --> ST
    ST -- "FindCommand('commit')" --> Registry
```
Sources: [internal/tool/skilltool/prompt.go:60-114](), [internal/engine/prompt/sections/skills.go:11-31](), [internal/tool/skilltool/skilltool.go:28-33](), [internal/engine/prompt/context.go:41]()

---

### Message Injection Pattern

When a skill is executed via `Execute`, the `SkillTool` does not simply return the skill text as a tool result. Instead, it uses a **Message Injection Pattern** to improve LLM adherence [internal/tool/skilltool/skilltool.go:148-151]().

1.  **Minimal Tool Result**: The tool returns a string like `"Launching skill: <name>"` to satisfy the tool-call loop [internal/tool/skilltool/skilltool.go:167]().
2.  **User Message Injection**: The actual skill instructions are wrapped in a `<command-name>` tag and injected as a new `types.Message` with the `RoleUser` [internal/tool/skilltool/skilltool.go:176-186](). This forces the LLM to treat the skill as a fresh set of user instructions rather than passive tool output.

| Field | Value / Source | Purpose |
| :--- | :--- | :--- |
| **Role** | `types.RoleUser` | Ensures the LLM prioritizes the skill instructions [internal/tool/skilltool/skilltool.go:178](). |
| **Tag** | `constants.CommandNameTag` | Wraps the skill name (e.g., `<command-name>commit</command-name>`) [internal/tool/skilltool/skilltool.go:181](). |
| **Content** | `PromptCommand.GetPromptForCommand` | The expanded prompt template with substituted arguments [internal/tool/skilltool/skilltool.go:129](). |

Sources: [internal/tool/skilltool/skilltool.go:93-187](), [internal/constants/constants.go:20]()

---

### Permission Pre-Check (Safe Properties)

The `SkillTool` implements the `tool.PermissionPreChecker` interface to optimize the user experience by auto-allowing "safe" skills [internal/tool/skilltool/skilltool.go:189-191]().

A skill is considered safe if it does not attempt to modify the execution environment or escalate privileges. The `CheckPermission` logic determines if a skill can bypass manual approval [internal/tool/skilltool/skilltool.go:203-211]().

*   **Unsafe Criteria**:
    *   The skill is not a prompt command or is missing its prompt definition [internal/tool/skilltool/skilltool.go:198-201]().
    *   The skill contains properties that require escalation (handled by `HasOnlySafeProperties`) [internal/tool/skilltool/skilltool.go:203]().
*   **Safe Result**: Returns `Behavior: "allow"` with a message indicating safe properties [internal/tool/skilltool/skilltool.go:204-207]().

Sources: [internal/tool/skilltool/skilltool.go:189-211]()

---

### Context-Based Dependency Injection

The `SkillTool` relies on `context.Context` to receive environment information and enforce restrictions imposed by the agent's execution scope.

#### Skill Whitelisting
Sub-agents often have restricted skill sets. The `SkillTool` checks the context for an allowed skills map via `tool.GetAllowedSkills(ctx)` [internal/tool/skilltool/skilltool.go:104-109](). If a whitelist exists and the skill is not in it, execution is rejected with an error.

#### Prompt Context Injection
To allow skill templates to use variables like the current working directory or session ID, the tool extracts a `ToolUseContext` and populates a `command.PromptContext` [internal/tool/skilltool/skilltool.go:123-128]().

```mermaid
sequenceDiagram
    participant E as engine.QueryEngine
    participant ST as skilltool.SkillTool
    participant C as context.Context
    participant R as command.Registry

    Note over E: Prepares Context
    E->>C: WithToolUseContext(ctx, tuc)
    E->>C: WithAllowedSkills(ctx, whitelist)
    
    E->>ST: Execute(ctx, input)
    
    ST->>C: GetAllowedSkills(ctx)
    Note over ST: Validate name against whitelist
    
    ST->>C: GetToolUseContext(ctx)
    ST->>R: FindCommand(name)
    ST->>R: GetPromptForCommand(args, promptCtx)
    R-->>ST: []types.ContentBlock
    ST-->>E: ToolResult (with NewMessages)
```

Sources: [internal/tool/skilltool/skilltool.go:103-129](), [internal/tool/context_key.go:18-26](), [internal/tool/context_key.go:53-63]()

---

# Page: Artifact System

# Artifact System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/artifact/store.go](internal/artifact/store.go)
- [internal/engine/compact/compactor.go](internal/engine/compact/compactor.go)
- [internal/engine/compact/compactor_test.go](internal/engine/compact/compactor_test.go)
- [internal/engine/prompt/sections/artifacts.go](internal/engine/prompt/sections/artifacts.go)
- [internal/engine/prompt/sections/artifacts_test.go](internal/engine/prompt/sections/artifacts_test.go)
- [internal/tool/artifacttool/read.go](internal/tool/artifacttool/read.go)
- [pkg/types/artifact_ref.go](pkg/types/artifact_ref.go)

</details>



The Artifact System implements a pass-by-reference data model designed to solve the "context window bloat" problem in multi-agent workflows. Instead of agents passing large blocks of text or data directly in their messages (pass-by-value), they store work products in a central repository and pass lightweight **Artifact IDs** to downstream agents (pass-by-reference).

This system ensures that large files, structured data, and binary blobs remain addressable, immutable, and traceable without consuming the LLM's token budget until specifically requested.

### System Architecture: Natural Language to Code Entities

The following diagram maps the conceptual artifact workflow to the specific Go entities and tool names used in the codebase.

**Artifact Lifecycle and Tool Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Save this report'"]
        B["'Read the data'"]
        C["'Finish the task'"]
    end

    subgraph "Code Entity Space (internal/tool/artifacttool)"
        A --> T1["ArtifactWrite (tool)"]
        B --> T2["ArtifactRead (tool)"]
        C --> T3["SubmitTaskResult (tool)"]
    end

    subgraph "Storage Layer (internal/artifact)"
        T1 --> S["Store Interface"]
        S --> DB[("SQLite / Memory")]
        T2 -.-> S
        T3 -.-> S
    end

    subgraph "Wire Representation (pkg/types)"
        S --> R["ArtifactRef (struct)"]
    end
```
Sources: [internal/artifact/store.go:79-108](), [internal/tool/artifacttool/read.go:16-17](), [pkg/types/artifact_ref.go:16-53]()

---

### The Artifact Model

An `Artifact` is an addressable, immutable, and structured product of an agent's work. It is defined by the following key characteristics:

*   **Immutability**: Artifacts are never modified in place. Updating an artifact results in a new version with a unique ID, linked via `ParentArtifactID`. The store reads the parent's version and writes `version + 1` [internal/artifact/store.go:58-61](), [internal/artifact/store.go:87-89]().
*   **Unique IDs**: Real IDs follow the format `art_` followed by exactly 24 hex characters (e.g., `art_2a7f0e8b4c9d11ef0a36e613`). These are generated server-side; agents are strictly forbidden from inventing them [internal/engine/prompt/sections/artifacts.go:60-61]().
*   **Reference Shape**: The `ArtifactRef` is the lightweight wire representation. It contains metadata such as `name`, `type`, `mime_type`, and a `preview_text` snippet, but excludes the full `content` payload [pkg/types/artifact_ref.go:16-53]().
*   **Final-Text Contract**: The `ArtifactsSection` enforces a policy where agents must only output a `<summary>` and the `artifact_id` upon task completion, never the raw content [internal/engine/prompt/sections/artifacts.go:66-72]().

**Artifact Data Flow**
```mermaid
sequenceDiagram
    participant L2 as L2 Orchestrator
    participant L3 as L3 Worker
    participant AS as ArtifactStore
    
    L2->>L3: Spawn with ExpectedOutputs contract
    L3->>AS: Save(SaveInput) via ArtifactWrite
    AS-->>L3: Return Artifact (art_id)
    L3->>AS: SubmitTaskResult(artifact_id, role)
    AS-->>L2: Deliver ArtifactRef (Metadata + ID)
    Note over L2: L2 sees ID and Preview.<br/>Context window stays clean.
```
Sources: [internal/artifact/store.go:85-90](), [pkg/types/artifact_ref.go:16-53](), [internal/engine/prompt/sections/artifacts.go:66-72]()

---

### Artifact Storage and Lifecycle
The `Store` interface abstracts the underlying persistence, allowing for both ephemeral in-memory storage and persistent SQLite backends.

*   **Versioning**: Every `Save` operation produces a new ID. Versioning is maintained by linking to a `ParentArtifactID` [internal/artifact/store.go:85-90](), [internal/artifact/store.go:150-162]().
*   **TTL Janitor**: Artifacts have a default Time-To-Live (TTL), typically 1 hour. The `PurgeExpired` method is called periodically by a janitor to remove old data [internal/artifact/store.go:102-104](), [internal/artifact/store.go:111-115]().
*   **Preview Generation**: The store automatically generates a `Preview` snippet of the content based on `PreviewBytes` configuration (defaulting to a safe limit for LLM consumption) [internal/artifact/store.go:117-119](), [internal/artifact/store.go:175-175]().

For implementation details, see [Artifact Storage and Lifecycle](#5.1).

---

### Artifact Tools and Task Contracts
Agents interact with the system through specialized tools that enforce strict behavioral policies.

| Tool | Role | Key Logic |
| :--- | :--- | :--- |
| `ArtifactWrite` | Producer | Saves content and returns a 24-hex `art_` ID [internal/engine/prompt/sections/artifacts.go:60-61](). |
| `ArtifactRead` | Consumer | Supports `metadata`, `preview`, and `full` modes. Default is `preview` to minimize token usage [internal/tool/artifacttool/read.go:53-57](), [internal/tool/artifacttool/read.go:160-164](). |
| `SubmitTaskResult` | Delivery | Part of the final output contract; associates produced IDs with task roles [internal/engine/prompt/sections/artifacts.go:66-72](). |

#### Hallucination Prevention
The `ArtifactRead` tool includes a specific check for "UUID-style" IDs (8-4-4-4-12 hex with dashes). Since the engine uses a custom 24-hex format, any dash-separated ID is identified as a hallucination. The system responds with a message explicitly calling out the fabrication and instructing the agent to `EscalateToPlanner` rather than retrying with another guess [internal/tool/artifacttool/read.go:91-106]().

For details on tool schemas and contract validation, see [Artifact Tools and Task Contracts](#5.2).

---

### Preventing Context Bloat
The Artifact System is a primary defense against context window exhaustion. It works in tandem with the `LLMCompactor`, which triggers when token usage exceeds a defined threshold (e.g., 80% of `maxTokens`) [internal/engine/compact/compactor.go:42-52]().

The `LLMCompactor` employs two strategies:
1.  **Micro-compact**: Truncates early messages if the history is short [internal/engine/compact/compactor.go:61-64]().
2.  **Full compact**: Uses an LLM to summarize the first 2/3 of the conversation, replacing them with a single summary message while keeping recent context [internal/engine/compact/compactor.go:66-91]().

**Sources:**
- `internal/artifact/store.go:1-211`
- `internal/engine/prompt/sections/artifacts.go:1-73`
- `internal/tool/artifacttool/read.go:1-207`
- `internal/engine/compact/compactor.go:1-131`
- `pkg/types/artifact_ref.go:1-54`

---

### Child Pages
- [Artifact Storage and Lifecycle](#5.1)
- [Artifact Tools and Task Contracts](#5.2)

---

# Page: Artifact Storage and Lifecycle

# Artifact Storage and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/failure.go](internal/agent/failure.go)
- [internal/agent/failure_test.go](internal/agent/failure_test.go)
- [internal/artifact/artifact.go](internal/artifact/artifact.go)
- [internal/artifact/id.go](internal/artifact/id.go)
- [internal/artifact/janitor.go](internal/artifact/janitor.go)
- [internal/artifact/memory.go](internal/artifact/memory.go)
- [internal/artifact/preview.go](internal/artifact/preview.go)
- [internal/artifact/sqlite_store.go](internal/artifact/sqlite_store.go)

</details>



The Artifact System provides a "pass-by-reference" model for handling large data payloads within the `harnessclaw-engine`. By storing data as artifacts and passing only `ArtifactRef` pointers between agents, the system prevents context window bloat and allows for fine-grained lifecycle management.

## The Store Interface

The `Store` interface abstracts the persistence layer for artifacts. It defines the contract for saving, retrieving, listing, and deleting artifact metadata and content.

### Core Implementation
The engine provides two primary implementations of the `Store` interface:
1.  **`MemoryStore`**: An in-process implementation using a `sync.RWMutex` and a map. It is primarily used for testing and short-lived traces [internal/artifact/memory.go:13-18]().
2.  **`SQLiteStore`**: A persistent implementation that mirrors the metadata schema exactly [internal/artifact/sqlite_store.go:23-26](). It uses WAL mode to support concurrent readers and writers [internal/artifact/sqlite_store.go:45-48]().

### Data Flow: Saving an Artifact
When a tool or agent saves an artifact, the input is processed via `resolveSaveInput`, which generates a unique ID via `NewID()`, calculates a SHA-256 checksum, and determines the initial version [internal/artifact/id.go:15-24]().

### Store Interface Components
| Entity | Role | Source |
| :--- | :--- | :--- |
| `SaveInput` | Structure containing content and metadata for creation. | [internal/artifact/memory.go:32-32]() |
| `Artifact` | The full record including `ID`, `Checksum`, `Version`, and `Content`. | [internal/artifact/artifact.go:70-107]() |
| `ListFilter` | Criteria for querying artifacts by `TraceID`, `SessionID`, or `Tag`. | [internal/artifact/memory.go:71-95]() |

Sources: [internal/artifact/memory.go:13-29](), [internal/artifact/sqlite_store.go:23-49](), [internal/artifact/artifact.go:70-107](), [internal/artifact/id.go:15-24]()

## Artifact Versioning and Lineage

The system supports versioning through the `ParentArtifactID` field. When an agent "edits" an artifact, it creates a new record that points back to the previous version.

*   **Version Increment**: The `resolveSaveInput` logic (called during `Save`) checks for a `ParentArtifactID`. If found, the new artifact's `Version` is incremented relative to the parent [internal/artifact/artifact.go:98-99]().
*   **Immutability**: Original artifacts remain readable and unchanged; the "edit" is actually a new artifact in the store [internal/artifact/artifact.go:4-7]().
*   **Lineage Tracking**: The `parent_artifact_id` column in the `artifacts` table maintains the chain of custody [internal/artifact/sqlite_store.go:71]().

### Versioning Logic Diagram
This diagram illustrates how the `Store` interface handles versioning via `SaveInput`.

**Artifact Versioning Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["'Update the report'"]
    end

    subgraph "Code Entity Space"
        Tool["ArtifactWrite Tool"]
        Input["SaveInput (internal/artifact)"]
        SStore["SQLiteStore.Save()"]
        MStore["MemoryStore.Save()"]
        
        Tool -- "provides ParentArtifactID" --> Input
        Input -- "passed to" --> SStore
        Input -- "passed to" --> MStore
        
        SStore -- "increments Version" --> Artifact["Artifact (internal/artifact/artifact.go)"]
        MStore -- "increments Version" --> Artifact
    end

    User --> Tool
```
Sources: [internal/artifact/sqlite_store.go:88-100](), [internal/artifact/artifact.go:98-99](), [internal/artifact/memory.go:32-45]()

## Lifecycle and the TTL Janitor

Artifacts are governed by a Time-To-Live (TTL) mechanism to prevent unbounded growth in both memory and disk usage.

### TTL Mechanism
*   **Default TTL**: Configured via `Config.DefaultTTL`. If not specified, the `DefaultConfig()` provides a baseline policy [internal/artifact/memory.go:21-29]().
*   **Expiry Check**: Both `Get` and `List` operations filter out expired artifacts using `IsExpired(time.Now())` [internal/artifact/memory.go:64-67](), [internal/artifact/sqlite_store.go:157-159]().
*   **Scope Tiers**: `ScopeTrace` (intermediate), `ScopeSession` (persistent for session), and `ScopeUser` (pinned) determine the durability [internal/artifact/artifact.go:36-46]().

### The Janitor
The `Janitor` is a background worker that periodically purges expired artifacts from the store [internal/artifact/janitor.go:13-17]().
*   **Interval**: Defaults to 10 minutes, with a minimum clamp of 1 minute [internal/artifact/janitor.go:22-28]().
*   **Execution**: Runs in a goroutine, calling `store.PurgeExpired` on every tick until the context is cancelled [internal/artifact/janitor.go:42-61]().

Sources: [internal/artifact/janitor.go:1-61](), [internal/artifact/memory.go:115-128](), [internal/artifact/sqlite_store.go:157-159](), [internal/artifact/artifact.go:36-46]()

## Preview Generation and Safety

To allow agents to "peek" at content without loading the full payload, the system generates a `Preview` field during the save process.

### Preview Logic
*   **Truncation**: Content is truncated to `DefaultPreviewBytes` (512 bytes) [internal/artifact/preview.go:14-15]().
*   **UTF-8 Safety**: The `MakePreview` function ensures truncation occurs at a rune boundary using `utf8.RuneStart` to avoid generating invalid byte sequences [internal/artifact/preview.go:19-37]().
*   **Checksum**: Every artifact receives a `sha256:<hex>` checksum to detect corruption across storage backends [internal/artifact/preview.go:42-45]().

### Hallucination Prevention (UUID Check)
The system performs strict validation using `IsValidID`. This check ensures the provided ID follows the expected `art_<hex>` format (24 hex characters plus prefix) [internal/artifact/id.go:29-42]().
*   **Validation**: Used by `ArtifactRead` to reject obvious LLM hallucinations early with a clear error [internal/artifact/id.go:26-28]().
*   **Generation**: `NewID()` always generates IDs server-side using `crypto/rand` to prevent ID collisions or fabrication [internal/artifact/id.go:15-24]().

### System Architecture Diagram
This diagram bridges the conceptual "Artifact Storage" with the actual code entities responsible for the lifecycle.

**Artifact Storage & Janitor Architecture**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Storage["'Store data for 10 minutes'"]
        Cleanup["'Auto-delete old files'"]
    end

    subgraph "Code Entity Space"
        Janitor["Janitor (internal/artifact/janitor.go)"]
        Store["Store Interface (internal/artifact)"]
        SQLite["SQLiteStore (internal/artifact/sqlite_store.go)"]
        Memory["MemoryStore (internal/artifact/memory.go)"]
        Preview["MakePreview (internal/artifact/preview.go)"]
        IDGen["NewID (internal/artifact/id.go)"]
        
        Janitor -- "Run() calls PurgeExpired()" --> Store
        Store -. "implemented by" .-> SQLite
        Store -. "implemented by" .-> Memory
        
        SQLite -- "INSERT" --> Artifact["Artifact (internal/artifact/artifact.go)"]
        Artifact -- "uses" --> Preview
        Artifact -- "uses" --> IDGen
    end

    Storage --> Store
    Cleanup --> Janitor
```
Sources: [internal/artifact/janitor.go:13-42](), [internal/artifact/sqlite_store.go:23-48](), [internal/artifact/preview.go:19-37](), [internal/artifact/id.go:15-42]()

## Failure Reporting for Artifact Consumers

When sub-agents fail to produce artifacts or hit model errors, the system uses `BuildFailureContent` to report structured errors back to the parent agent [internal/agent/failure.go:50-55]().

*   **Terminal Errors**: Hard failures like `TerminalModelError` or `TerminalPromptTooLong` are flagged via `IsTerminalError` [internal/agent/failure.go:16-23]().
*   **Contract Violations**: If a sub-agent completes but fails to submit required artifacts, the `ContractFailures` are listed in the failure report so the parent can decide whether to retry [internal/agent/failure.go:65-72]().
*   **Partial Output**: If a failure occurs mid-generation, up to 1000 bytes of partial text are included to provide context to the parent agent [internal/agent/failure.go:73-83]().

Sources: [internal/agent/failure.go:10-89](), [internal/artifact/artifact.go:109-120]()

---

# Page: Artifact Tools and Task Contracts

# Artifact Tools and Task Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/artifact/store.go](internal/artifact/store.go)
- [internal/engine/compact/compactor.go](internal/engine/compact/compactor.go)
- [internal/engine/compact/compactor_test.go](internal/engine/compact/compactor_test.go)
- [internal/engine/prompt/sections/artifacts.go](internal/engine/prompt/sections/artifacts.go)
- [internal/engine/prompt/sections/artifacts_test.go](internal/engine/prompt/sections/artifacts_test.go)
- [internal/tool/artifacttool/helpers.go](internal/tool/artifacttool/helpers.go)
- [internal/tool/artifacttool/read.go](internal/tool/artifacttool/read.go)
- [internal/tool/submittool/escalate.go](internal/tool/submittool/escalate.go)
- [internal/tool/submittool/escalate_test.go](internal/tool/submittool/escalate_test.go)
- [internal/tool/submittool/schema.go](internal/tool/submittool/schema.go)
- [internal/tool/submittool/schema_test.go](internal/tool/submittool/schema_test.go)
- [internal/tool/submittool/submit.go](internal/tool/submittool/submit.go)
- [pkg/types/expected_output.go](pkg/types/expected_output.go)

</details>



This page documents the tool-based interface for interacting with the Artifact System and the formal contracts enforced when a sub-agent completes a task. These mechanisms ensure that data produced by agents is stored efficiently, validated against schemas, and passed between agents without bloating the LLM context window.

## Artifact Tools

The engine provides two primary tools for managing artifacts during a session: `ArtifactWrite` and `ArtifactRead`. These tools implement the "pass-by-reference" model where the LLM handles small identifiers (IDs) while the actual data resides in the `artifact.Store` [internal/tool/artifacttool/helpers.go:15-22]().

### ArtifactWrite

`ArtifactWrite` is used by an agent to persist a data blob. Upon success, it returns an `artifact_id` which the agent must use in subsequent steps or terminal submissions [internal/engine/prompt/sections/artifacts.go:60-62]().

*   **Producer Stamping**: The tool automatically attaches the `AgentID`, `SessionID`, and `TraceID` from the execution context to the artifact. This prevents the LLM from spoofing the origin of data [internal/artifact/store.go:164-184]().
*   **Version Control**: Modification of logical data is handled via the `parent_artifact_id` field, which produces a new version of the artifact rather than an in-place overwrite [internal/engine/prompt/sections/artifacts.go:64-65]().

### ArtifactRead

`ArtifactRead` allows an agent to retrieve data using an `artifact_id`. To prevent context window exhaustion, it supports three modes [internal/tool/artifacttool/read.go:53-57]():

| Mode | Behavior | Use Case |
| :--- | :--- | :--- |
| `metadata` | Returns name, description, and preview; no full content [internal/artifact/store.go:28-28](). | Checking if a file exists or its size. |
| `preview` | Default mode. Returns metadata plus a truncated `preview_text` [internal/artifact/store.go:29-29](). | Scanning content before committing to a full read. |
| `full` | Returns the entire `content` of the artifact [internal/artifact/store.go:31-32](). | Processing the data for analysis or editing. |

**Hallucination Prevention**: The tool validates the ID format (exactly `art_` followed by 24 hex characters) during `ValidateInput` [internal/tool/artifacttool/read.go:60-61](). If an LLM attempts to use a UUID format (common in training data), the system explicitly identifies it as a fabrication and instructs the LLM to either copy the ID verbatim or escalate [internal/tool/artifacttool/read.go:91-105]().

### Data Flow: Write and Read

The following diagram illustrates the interaction between the LLM, the tool layer, and the storage backend.

**Artifact Tool Interaction Flow**
```mermaid
sequenceDiagram
    participant LLM as "LLM (Agent)"
    participant Tool as "ArtifactTool (Write/Read)"
    participant Store as "artifact.Store (Memory/SQLite)"
    participant Resolve as "resolveSaveInput"

    Note over LLM, Store: Writing an Artifact
    LLM->>Tool: ArtifactWrite(name, content, type)
    Tool->>Resolve: resolveSaveInput(SaveInput, cfg)
    Resolve-->>Tool: Populated Artifact (ID: art_...)
    Tool->>Store: Save(Artifact)
    Store-->>Tool: Success
    Tool-->>LLM: {"artifact_id": "art_...", "size_bytes": 1024}

    Note over LLM, Store: Reading an Artifact
    LLM->>Tool: ArtifactRead(artifact_id: "art_...", mode: "preview")
    Tool->>Store: Get(ctx, "art_...")
    Store-->>Tool: Full Artifact Object
    Tool->>Tool: switch mode { case preview: a.Content = "" }
    Tool-->>LLM: {"artifact": {"artifact_id": "art_...", "preview_text": "..."}}
```
Sources: [internal/tool/artifacttool/read.go:148-207](), [internal/artifact/store.go:132-192](), [internal/tool/artifacttool/helpers.go:15-22]().

---

## Task Contracts and Terminal Tools

When a sub-agent (L3) is spawned, it is governed by a **Task Contract**. Two terminal tools manage the exit of the sub-agent loop: `SubmitTaskResult` and `EscalateToPlanner`.

### SubmitTaskResult

`SubmitTaskResult` is the L3-facing declaration that a task is complete and deliverables are ready [internal/tool/submittool/submit.go:1-8](). It enforces the following constraints:

1.  **Artifacts List**: A non-empty array of `{artifact_id, role}`. The `artifact_id` must be exactly 24 hex characters [internal/tool/submittool/submit.go:103-121]().
2.  **Summary**: Required text (max 200 chars) describing the outcome. LLMs are forbidden from pasting artifact content here [internal/tool/submittool/submit.go:54-57]().
3.  **Structured Result**: Validated against the agent's `OutputSchema` using an internal JSON Schema validator [internal/tool/submittool/submit.go:127-130]().

### EscalateToPlanner

`EscalateToPlanner` is the escape hatch used when a sub-agent realizes a task is impossible as scoped [internal/tool/submittool/escalate.go:43-49]().

*   **Usage Criteria**: Used for missing critical inputs, ambiguous instructions, or capability mismatches (e.g., writer asked to compile code) [internal/tool/submittool/escalate.go:147-152]().
*   **Loop Termination**: Execution writes a `task_escalation` render hint to the `ToolResult` metadata. The driver loop detects this hint and exits with `NeedsPlanning=true` [internal/tool/submittool/escalate.go:107-114]().

### Contract Validation (Schema Enforcement)

The system uses `validateAgainstSchema` to ensure that structured results meet the requirements defined in the `AgentDefinition` [internal/tool/submittool/schema.go:8-17]().

**Supported Keywords**:
*   `type`: Supports `object`, `string`, `integer`, `number`, `boolean` [internal/tool/submittool/schema.go:81-104]().
*   `required`: Enforces existence of specific keys [internal/tool/submittool/schema.go:53-59]().
*   `enum`: Validates that a value matches one of the allowed literals [internal/tool/submittool/schema.go:107-120]().
*   `minimum`: Enforces numeric lower bounds [internal/tool/submittool/schema.go:123-131]().

---

## Final-Text Contract (ArtifactsSection)

The `ArtifactsSection` in the prompt assembly enforces the policy that artifacts are references, not values [internal/engine/prompt/sections/artifacts.go:5-8]().

**Core Invariants**:
1.  **Mental Model**: Artifacts are containers in a store; agents pass the ID, never the content [internal/engine/prompt/sections/artifacts.go:53-54]().
2.  **ID Integrity**: IDs must be copied verbatim from tool results. Guessing or fabrication is strictly prohibited [internal/engine/prompt/sections/artifacts.go:60-61]().
3.  **Handoff**: Completed tasks must output a `<summary>` and call `SubmitTaskResult`. Pasting artifact content or previews into the assistant's final message is a contract violation [internal/engine/prompt/sections/artifacts.go:68-72]().

**Sub-Agent Handoff Logic**
```mermaid
graph TD
    subgraph L3_Agent ["L3 Worker (e.g. Writer)"]
        W_Tool["ArtifactWrite()"] --> W_ID["ID: art_abc"]
        W_Submit["SubmitTaskResult(art_abc, role='draft')"]
    end

    subgraph Loop_Driver ["internal/engine/subagent.go"]
        W_Submit --> D_Hint["Detect render_hint: task_submission"]
        D_Hint --> D_Val["Validate Artifact Lineage & Schema"]
        D_Val --> D_Event["Emit subagent_end"]
    end

    subgraph L2_Planner ["L2 Orchestrator"]
        D_Event --> P_Result["Receive Deliverables"]
        P_Result --> P_Next["Next Step: Reviewer"]
    end
```
Sources: [internal/tool/submittool/submit.go:36-53](), [internal/engine/prompt/sections/artifacts.go:66-72](), [internal/tool/submittool/escalate.go:20-26]().

### Metadata Hints Summary

| Render Hint | Source Tool | Purpose |
| :--- | :--- | :--- |
| `artifact_view` | `ArtifactRead` | Signals a read-only view; does not trigger deliverable aggregation [internal/tool/artifacttool/read.go:200-201](). |
| `task_submission` | `SubmitTaskResult` | Signals terminal success; driver loop aggregates artifacts into the task result [internal/tool/submittool/submit.go:42-47](). |
| `task_escalation` | `EscalateToPlanner` | Signals terminal impasse; driver loop flags the task as needing planning [internal/tool/submittool/escalate.go:22-26](). |

Sources: [internal/tool/artifacttool/read.go:197-206](), [internal/tool/submittool/submit.go:36-53](), [internal/tool/submittool/escalate.go:135-142]().

---

# Page: WebSocket Channel and Protocol

# WebSocket Channel and Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/channel/websocket/conn.go](internal/channel/websocket/conn.go)
- [internal/channel/websocket/recovery_test.go](internal/channel/websocket/recovery_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The WebSocket layer serves as the primary communication bridge between the HarnessClaw Engine and external clients. It provides a real-time, bidirectional, and stateful streaming interface for user interactions, tool execution feedback, and multi-agent observability.

### Overview
The system implements a custom wire protocol (v1.13+) that translates internal `EngineEvent` objects into JSON text frames [docs/protocols/websocket.md:8-10](). This layer handles connection multiplexing, session binding, and the conversion of granular engine states into a format suitable for frontend rendering. It supports advanced features like session recovery, where unanswered prompts are re-emitted upon reconnection [internal/channel/websocket/conn.go:205-214]().

### System Architecture and Code Entities

The following diagram illustrates how the WebSocket subsystem bridges the gap between raw network connections and the internal engine event system.

**WebSocket Translation Pipeline**
```mermaid
graph TD
    subgraph "Channel Layer (Network Space)"
        WS_UP["upgrade (internal/channel/websocket/channel.go)"]
        REG["ConnRegistry (internal/channel/websocket/registry.go)"]
        CONN["Conn (internal/channel/websocket/conn.go)"]
    end

    subgraph "Translation Layer (Protocol Space)"
        MAP["EventMapper (internal/channel/websocket/mapper.go)"]
        WSP["WSMessageType (internal/channel/websocket/protocol.go)"]
        EMITV2["Emitter (internal/emit/v2)"]
    end

    subgraph "Engine Layer (Core Space)"
        EE["EngineEvent (pkg/types/event.go)"]
        QE["QueryEngine (internal/engine/query.go)"]
    end

    EE -->|SendEvent| MAP
    MAP -->|Map| WSP
    WSP -->|JSON Frames| CONN
    REG -->|Lookup| CONN
    WS_UP -->|Register| REG
    CONN -->|handleUserMessage| QE
    CONN -->|New Emitter| EMITV2
```
**Sources:** [internal/channel/websocket/channel.go:179-186](), [internal/channel/websocket/conn.go:169-186](), [internal/channel/websocket/mapper.go:13-17](), [internal/channel/websocket/registry.go:5-10](), [pkg/types/event.go:113-115]()

---

### Connection Lifecycle
Connections are managed by the `Channel` struct, which implements the `channel.Channel` interface [internal/channel/websocket/channel.go:23-42]().

1.  **Upgrade**: The `upgrade` method accepts incoming HTTP requests and upgrades them to WebSocket using `nhooyr.io/websocket` [internal/channel/websocket/channel.go:179-186]().
2.  **Registration**: New connections are stored in the `ConnRegistry`, indexed by `sessionID`. Multiple connections can be registered to the same session ID [internal/channel/websocket/registry.go:5-10]().
3.  **Initialization**: Connections start in an uninitialized state. A client must send a `session.create` or `session.resume` message. Upon creation, the server allocates an `Emitter` bound to the session [internal/channel/websocket/conn.go:122-132](), [internal/channel/websocket/conn.go:169-177]().
4.  **Pump Loops**: Each `Conn` maintains a `readPump` for incoming client frames and a `writePump` for outgoing server events [internal/channel/websocket/conn.go:63-95]().

**Sources:** [internal/channel/websocket/channel.go:20-42](), [internal/channel/websocket/conn.go:63-154](), [internal/channel/websocket/registry.go:1-30]()

---

### Event Mapping and State
The `EventMapper` is the core translation component. It converts internal `EngineEvent` types into one or more WebSocket wire frames [internal/channel/websocket/mapper.go:13-17]().

*   **State Tracking**: It tracks `blockIndex` and `inTextBlock` to correctly emit `content.start`, `content.delta`, and `content.stop` frames for streaming LLM responses [internal/channel/websocket/mapper.go:18-21]().
*   **Artifacts and Contracts**: In v1.13+, the protocol supports `ArtifactRef` shapes and contract validation via `SubmitTaskResult`. The mapper aggregates artifacts from `tool.end` and `subagent.end` events [docs/protocols/websocket.md:8]().
*   **Metadata Promotion**: It promotes well-known metadata keys (like `render_hint`, `language`, and `file_path`) to top-level fields in the `tool.end` message [docs/protocols/websocket.md:12]().

For a detailed look at the mapping logic, see [Event Mapper and Emit System](#6.2).

**Sources:** [internal/channel/websocket/mapper.go:13-43](), [docs/protocols/websocket.md:8-12]()

---

### Wire Protocol v1.13+
The protocol defines a wide array of message types to support the three-tier agent architecture, complex orchestration plans, and artifact management.

| Category | Key Message Types | Purpose |
| :--- | :--- | :--- |
| **Session** | `session.create`, `session.resume` | Handshake and state recovery [internal/channel/websocket/conn.go:124, 145]() |
| **Streaming** | `content.delta`, `message.stop` | Real-time LLM token delivery [internal/channel/websocket/mapper.go:70, 84]() |
| **Tools** | `tool.start`, `tool.end`, `tool.result` | Execution lifecycle and client feedback [internal/channel/websocket/conn.go:141, 264]() |
| **Agents** | `subagent.start`, `agent.intent` | Observability for L2/L3 agents and intents [docs/protocols/websocket.md:9, 14]() |
| **Artifacts** | `ArtifactWrite`, `ArtifactRead` | Pass-by-reference data sharing [docs/protocols/websocket.md:8]() |
| **Planning** | `plan.proposed`, `plan.response` | Human-in-the-loop plan review (v1.15) [docs/protocols/websocket.md:6]() |

**Message Routing Flow**
```mermaid
graph LR
    subgraph "Client Space"
        CLI["Client"]
    end

    subgraph "WebSocket Channel"
        RP["readPump (internal/channel/websocket/conn.go)"]
        WP["writePump (internal/channel/websocket/conn.go)"]
    end

    subgraph "Router / Engine"
        MH["handler (internal/channel/websocket/channel.go)"]
        QE["QueryEngine (internal/engine/query.go)"]
    end

    CLI -->|user.message| RP
    RP -->|Dispatch| MH
    MH --> QE
    QE -->|EngineEvent| WP
    WP -->|content.delta| CLI
```
**Sources:** [internal/channel/websocket/conn.go:139-144](), [internal/channel/websocket/channel.go:111-167](), [docs/protocols/websocket.md:5-10]()

For the complete schema of every message type and field, see the [WebSocket Protocol Reference](#6.1).

### Child Pages
- **[WebSocket Protocol Reference](#6.1)**: Detailed schema definitions for all message types, including the `ArtifactRef` wire shape and the `plan.proposed` lifecycle.
- **[Event Mapper and Emit System](#6.2)**: Deep dive into how the engine's internal `emit` package generates structured envelopes and how the `EventMapper` maintains streaming state.

---

# Page: WebSocket Protocol Reference

# WebSocket Protocol Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/protocols/websocketV2.md](docs/protocols/websocketV2.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The HarnessClaw WebSocket wire protocol defines a bidirectional communication standard for streaming agentic execution events. As of **v1.16** and the **v2 UI-First Card Model** [docs/protocols/websocketV2.md:1-5](), the protocol has shifted from a flat event list to a structured "Card" and "Action" based system designed specifically for driving rich client interfaces.

## 1. Connection and Session Lifecycle

The protocol is managed by the `websocket.Channel` [internal/channel/websocket/channel.go:27-46](). It utilizes a single endpoint at `/v1/ws` [docs/protocols/websocketV2.md:24-25]().

### 1.1 Handshake and Capabilities
1.  **Upgrade**: Client upgrades HTTP to WebSocket.
2.  **Opened Event**: The server immediately pushes a `session.event(kind="opened")` frame [docs/protocols/websocketV2.md:85-85]().
3.  **Capacity Declaration**: The `opened` event contains a `capabilities` map, informing the client of supported features like `streaming`, `sub_agents`, `artifacts`, and `plan_review` [docs/protocols/websocketV2.md:55-67]().

### 1.2 Session Recovery (v2.2+)
The protocol includes a robust "Fault Recovery" mechanism for persistent prompts [docs/protocols/websocketV2.md:22-22]().
*   **Persistence**: Unanswered prompts (permissions, questions, plan reviews) are stored in a `pending_waits` table in SQLite [docs/protocols/websocketV2.md:119-121]().
*   **Auto-Resume**: Upon reconnection with the same `session_id`, the server re-emits all pending prompts with their original `request_id` [docs/protocols/websocketV2.md:110-111]().
*   **Deduplication**: Clients must use the `request_id` to ensure UI elements (like modals) are not duplicated [docs/protocols/websocketV2.md:153-153]().

**Sources:** [internal/channel/websocket/channel.go:27-46](), [docs/protocols/websocketV2.md:22-67](), [docs/protocols/websocketV2.md:110-153]()

## 2. Message Architecture

The v2 protocol consolidates dozens of historical event types into a matrix of **8 Actions** and **12 Card Kinds** [docs/protocols/websocketV2.md:41-51]().

### 2.1 The Wire Frame
Every message follows a standardized JSON structure [docs/protocols/websocketV2.md:166-174]():

```json
{
  "type": "card.add | card.set | card.append | prompt.user | session.event",
  "envelope": { "event_id": "...", "trace_id": "...", "seq": 42 },
  "hint": { "title": "...", "icon": "..." },
  "payload": { ... }
}
```

### 2.2 Entity Mapping: Code to Wire
This diagram bridges the internal `EngineEvent` entities to the WebSocket wire frames.

Title: Engine Event to WebSocket Mapping
```mermaid
sequenceDiagram
    participant E as Engine [internal/engine]
    participant EM as EventMapper [internal/channel/websocket/mapper.go]
    participant CH as WSChannel [internal/channel/websocket/channel.go]
    participant C as Client (UI)

    E->>EM: SendEvent(types.EngineEventText)
    EM->>EM: Map to card.append (channel="text")
    EM->>CH: WriteFrame()
    CH-->>C: {"type": "card.append", "payload": {"text": "..."}}

    Note over E,C: Tool Execution Flow
    E->>EM: SendEvent(types.EngineEventToolStart)
    EM->>EM: Map to card.add (kind="tool")
    CH-->>C: {"type": "card.add", "envelope": {"card_kind": "tool"}}
```
**Sources:** [internal/channel/websocket/mapper.go:17-135](), [internal/channel/websocket/channel.go:160-192](), [docs/protocols/websocketV2.md:162-196]()

## 3. Protocol Actions and Card Kinds

### 3.1 Actions (The "What")
| Action | Purpose |
| :--- | :--- |
| `card.add` | Creates a new UI component (e.g., a message bubble, a tool log) [docs/protocols/websocketV2.md:45-45](). |
| `card.append` | Streams data into an existing card (used for LLM text chunks) [docs/protocols/websocketV2.md:59-59](). |
| `card.set` | Updates static fields or metadata of an existing card. |
| `card.tick` | Updates progress indicators (e.g., "Step 2/5") [docs/protocols/websocketV2.md:47-47](). |
| `card.close` | Finalizes a card, often attaching `metrics` (tokens, cost) [docs/protocols/websocketV2.md:171-171](). |
| `prompt.user` | A blocking request for user input (Question/Permission/Plan Review) [docs/protocols/websocketV2.md:46-46](). |

### 3.2 Card Kinds (The "Who/How")
Cards represent the domain entities of the system [docs/protocols/websocketV2.md:185-185]():
*   `turn` / `message`: Dialogue structures.
*   `tool`: Execution of server-side or client-side tools.
*   `agent`: Sub-agent (L2/L3) lifecycle boundaries.
*   `plan` / `step`: Orchestration and DAG execution nodes [docs/protocols/websocket.md:5-5]().
*   `artifact`: Pass-by-reference data objects [docs/protocols/websocket.md:8-8]().

**Sources:** [docs/protocols/websocketV2.md:41-67](), [docs/protocols/websocketV2.md:162-196](), [docs/protocols/websocket.md:5-8]()

## 4. Sub-Agent and Plan Observability

### 4.1 Sub-Agent Event Forwarding
When a sub-agent is spawned, the framework maintains observability by wrapping internal events [docs/protocols/websocket.md:9-9]().
*   **Intent Injection**: The framework forces an `intent` field in sub-agent tool calls, emitted via `card.tick(kind="intent")` or as part of `card.add(tool)` [docs/protocols/websocketV2.md:47-47]().
*   **Isolation**: L2/L3 LLM text is no longer leaked to the client to avoid duplication; only tool execution and intents are forwarded [docs/protocols/websocket.md:11-11]().

### 4.2 Plan Confirmation (v1.15+)
Before executing a complex plan, the engine can emit a `prompt.user(kind="plan_review")` [docs/protocols/websocketV2.md:25-25]().
*   **Proposed Plan**: Contains a DAG of steps (`id`, `subagent_type`, `description`, `depends_on`) [docs/protocols/websocket.md:5-5]().
*   **User Response**: The client returns `prompt.user_response` with an approved or edited step list [docs/protocols/websocket.md:6-6]().

Title: Plan Execution Entity Mapping
```mermaid
classDiagram
    class PlanCoordinator {
        +EmitPlanCreated()
        +EmitStepDispatched()
    }
    note for PlanCoordinator "internal/engine/plan_coordinator.go"

    class StepCard {
        +String step_id
        +String subagent_type
        +String status
    }
    note for StepCard "Wire Kind: step"

    PlanCoordinator ..> StepCard : Triggers card.add
    StepCard --|> CardEnvelope : contains
```

**Sources:** [docs/protocols/websocket.md:5-11](), [docs/protocols/websocketV2.md:25-51](), [internal/channel/websocket/mapper.go:46-135]()

## 5. Artifact Protocol (v1.13+)

The protocol supports "Pass-by-Reference" for large data to prevent context window bloat [docs/protocols/websocket.md:8-8]().

*   **ArtifactRef**: A wire-shape object containing `artifact_id`, `name`, `mime_type`, `size_bytes`, and `preview_text` [docs/protocols/websocket.md:8-8]().
*   **Tool Association**: `card.close(kind="tool")` events include an `artifacts` array of `ArtifactRef` objects if the tool produced data [docs/protocols/websocket.md:8-8]().
*   **URI Protocol**: Artifacts are referenced via the `artifact://<id>` URI scheme [docs/protocols/websocketV2.md:25-25]().

**Sources:** [docs/protocols/websocket.md:8-8](), [docs/protocols/websocketV2.md:25-25]()

---

# Page: Event Mapper and Emit System

# Event Mapper and Emit System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/channel/websocket/translator.go](internal/channel/websocket/translator.go)
- [internal/emit/context.go](internal/emit/context.go)
- [internal/emit/emit.go](internal/emit/emit.go)
- [internal/emit/emit_test.go](internal/emit/emit_test.go)
- [internal/emit/v2/artifact_rewrite.go](internal/emit/v2/artifact_rewrite.go)
- [internal/emit/v2/artifact_rewrite_test.go](internal/emit/v2/artifact_rewrite_test.go)
- [internal/emit/v2/builder.go](internal/emit/v2/builder.go)
- [internal/emit/v2/event.go](internal/emit/v2/event.go)
- [internal/emit/v2/id.go](internal/emit/v2/id.go)
- [internal/emit/v2/lifecycle.go](internal/emit/v2/lifecycle.go)
- [internal/emit/v2/lifecycle_test.go](internal/emit/v2/lifecycle_test.go)
- [internal/emit/v2/payload.go](internal/emit/v2/payload.go)
- [internal/emit/v2/registry.go](internal/emit/v2/registry.go)
- [internal/emit/v2/sequencer.go](internal/emit/v2/sequencer.go)

</details>



The Event Mapper and Emit system forms the communication backbone of the HarnessClaw engine. It is responsible for translating internal engine state transitions and LLM streaming chunks into a structured, versioned JSON wire protocol for WebSocket clients. The system ensures that complex multi-agent execution trees, plan lifecycles, and sub-agent activities are observable in real-time with deterministic ordering and causal linking.

## Overview and Data Flow

The system operates as a transformation pipeline where raw internal events are enriched with trace metadata and mapped to protocol-specific JSON frames. The engine is currently transitioning from a v1.13 protocol to a v2.2 "Card-based" protocol.

1.  **Emit Layer**: Components (tools, sub-agents, planners) use the `emit` package to broadcast lifecycle events. This layer manages `TraceContext` propagation via Go's `context.Context` [internal/emit/context.go:5-17]().
2.  **Sequencing**: Every event within a user request (a "trace") is assigned a monotonic sequence number by a `Sequencer` [internal/emit/emit.go:155-159](). This allows clients to reorder messages that arrive out of sync [internal/emit/emit.go:111-113]().
3.  **Translation (v2.2)**: The `Translator` consumes `*types.EngineEvent` and produces v2.2 `emitv2.Event` frames [internal/channel/websocket/translator.go:14-17](). It maintains session state, including active tool cards, sub-agent emitters, and plan/step mappings [internal/channel/websocket/translator.go:58-88]().

### Natural Language to Code Entity Space: Event Flow
The following diagram bridges conceptual events with the specific code structures that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The Agent started a tool'"]
        B["'The LLM is typing...'"]
        C["'The Plan is finished'"]
    end

    subgraph "Code Entity Space"
        direction LR
        E1["types.EngineEventToolStart"]
        E2["types.EngineEventText"]
        E3["types.EngineEventPlanCompleted"]
        
        T["websocket.Translator"]
        EM["emitv2.Emitter"]
        
        E1 --> T
        E2 --> T
        E3 --> T
        
        T -->|"calls"| EM
        EM -->|"produces"| P1["emitv2.EventCardAdd(CardTool)"]
        EM -->|"produces"| P2["emitv2.EventCardAppend(ChannelText)"]
        EM -->|"produces"| P3["emitv2.EventCardClose(CardPlan)"]
    end

    A -.-> E1
    B -.-> E2
    C -.-> E3
```
**Sources:** [internal/channel/websocket/translator.go:147-210](), [internal/emit/v2/event.go:24-42](), [internal/emit/v2/builder.go:11-22]()

---

## The Emit Package (v2.2)

The `emitv2` package implements a UI-first protocol where every event belongs to a "Card" (a long-lived UI object like a message, tool, or plan) [internal/emit/v2/event.go:9-15]().

### Emitter and Identity
The `Emitter` is a per-agent producer. It binds an agent's identity (`AgentID`, `AgentRole`, `AgentRunID`) to every event it produces [internal/emit/v2/builder.go:22-35](). 

*   **Sub-Emitters**: When an agent spawns a sub-agent, it calls `Emitter.Sub()`. This creates a child emitter that shares the same `TraceID` and `Sequencer` but binds the new sub-agent's identity [internal/emit/v2/builder.go:104-128]().
*   **Parent Stack**: The `Emitter` tracks a stack of open cards. When a new card is added, it automatically sets the `ParentCardID` to the current stack top, ensuring causal linking without manual pointer threading [internal/emit/v2/builder.go:15-18]().

### Envelope and Identity
Every `emitv2.Event` contains an `Envelope` for routing and identity [internal/emit/v2/event.go:56-69]().

| Field | Purpose |
| :--- | :--- |
| `EventID` | Globally unique ID for the specific emit call [internal/emit/v2/event.go:57](). |
| `TraceID` | Groups all events for a single user-input → reply round [internal/emit/v2/event.go:59](). |
| `CardID` | Identifies the UI object (e.g., a specific tool execution) [internal/emit/v2/event.go:60](). |
| `ParentCardID` | Links to the immediate causal parent (e.g., step → plan) [internal/emit/v2/event.go:61](). |
| `Seq` | Per-trace monotonic sequence number [internal/emit/v2/event.go:63](). |

**Sources:** [internal/emit/v2/event.go:46-69](), [internal/emit/v2/builder.go:11-41]()

---

## Artifact Rewriting System

A core requirement of the protocol is that text references to artifacts (files/data) must be rewritten into `artifact://` markdown URIs [internal/emit/v2/artifact_rewrite.go:8-12]().

### ArtifactRegistry
The `ArtifactRegistry` tracks (name → ID) mappings within a trace [internal/emit/v2/artifact_rewrite.go:21-24]().
1.  **Recording**: When a tool or sub-agent produces an artifact, the `Emitter` records the reference in the registry [internal/emit/v2/artifact_rewrite.go:39-46]().
2.  **Rewriting**: During `card.append` of `ChannelText`, the `Emitter` scans the text for known artifact names [internal/emit/v2/artifact_rewrite.go:91-115]().
3.  **Boundary Logic**: The rewriter uses word-boundary detection to ensure "report.md" doesn't match inside "annual-report.md" [internal/emit/v2/artifact_rewrite.go:167-176]().

**Sources:** [internal/emit/v2/artifact_rewrite.go:1-115](), [internal/emit/v2/builder.go:283-286]()

---

## Lifecycle and Orphan Watchdog

The protocol requires that every `card.add` is eventually matched by a `card.close` [internal/emit/v2/lifecycle.go:13-16]().

### Tracker (Watchdog)
The `Tracker` acts as an orphan watchdog to prevent "zombie" cards in the UI if the engine crashes or a tool hangs [internal/emit/v2/lifecycle.go:8-11]().
*   **Open**: When `CardBuilder.Add` is called, the card is registered with a deadline [internal/emit/v2/lifecycle.go:78-100]().
*   **Sweep**: A background goroutine periodically scans for expired cards [internal/emit/v2/lifecycle.go:129-142]().
*   **Synthetic Close**: For expired cards, the tracker emits a synthetic `card.close` with a status of `failed` and an `ErrorTypeOrphanTimeout` [internal/emit/v2/lifecycle.go:164-176]().

**Sources:** [internal/emit/v2/lifecycle.go:8-177](), [internal/emit/v2/lifecycle_test.go:51-83]()

---

## Code Entity Association: Card Lifecycles

This diagram maps internal logic states to the `emitv2` card lifecycle actions.

```mermaid
graph LR
    subgraph "Engine Lifecycle States"
        START["EngineEventMessageStart"]
        DELTA["EngineEventText"]
        STOP["EngineEventMessageStop"]
        ERR["Engine Error / Timeout"]
    end

    subgraph "Translator (websocket/translator.go)"
        MAP["Translate()"]
    end

    subgraph "Emit Builder (emitv2/builder.go)"
        ADD["CardBuilder.Add()"]
        APP["CardBuilder.Append()"]
        CLS["CardBuilder.Close()"]
    end

    START --> MAP
    DELTA --> MAP
    STOP --> MAP
    ERR --> MAP
    
    MAP -->|init message| ADD
    MAP -->|chunk received| APP
    MAP -->|finish| CLS
    MAP -->|timeout| CLS
```
**Sources:** [internal/channel/websocket/translator.go:147-196](), [internal/emit/v2/builder.go:153-248]()

---

## Typed Payloads

To ensure compile-time safety and protocol compliance, every `CardKind` has a corresponding typed payload struct [internal/emit/v2/payload.go:3-9]().

| CardKind | Payload Struct | Key Data |
| :--- | :--- | :--- |
| `CardTurn` | `TurnPayload` | Turn number, channel type [internal/emit/v2/payload.go:14-17]() |
| `CardMessage` | `MessagePayload` | Role, model, stop reason [internal/emit/v2/payload.go:20-24]() |
| `CardTool` | `ToolPayload` | Name, input map, output string, artifacts [internal/emit/v2/payload.go:27-37]() |
| `CardPlan` | `PlanPayload` | Goal, strategy, rationale, step list [internal/emit/v2/payload.go:52-58]() |
| `CardStep` | `StepPayload` | StepID, subagent type, status, deliverables [internal/emit/v2/payload.go:70-79]() |

**Sources:** [internal/emit/v2/payload.go:1-149](), [internal/emit/v2/event.go:74-87]()

---

# Page: Skill System

# Skill System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The **Skill System** provides a framework for extending the engine's capabilities using Markdown-based definitions. Unlike hard-coded tools, skills are "prompt-based commands" that encapsulate system prompts, tool restrictions, and execution contexts. They allow the engine to discover and execute complex workflows defined in simple `SKILL.md` files.

### High-Level Skill Workflow

The lifecycle of a skill involves discovery from the filesystem, parsing of metadata (frontmatter), and registration into a global command registry where they can be invoked by either the user (via `/command`) or the LLM (via the `SkillTool`).

The following diagram illustrates the transition from a physical Markdown file to an executable `PromptCommand`.

**Diagram: Skill Discovery and Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space (Filesystem)"
        A["SKILL.md File"] -- "Parsed by" --> B["skill.Loader"]
        A -- "Contains" --> C["YAML Frontmatter"]
        A -- "Contains" --> D["Markdown Body"]
    end

    subgraph "Code Entity Space (Memory)"
        B -- "Creates" --> E["command.PromptCommand"]
        C -- "Maps to" --> F["skill.Frontmatter struct"]
        D -- "Becomes" --> G["Prompt Template"]
        E -- "Registered in" --> H["command.Registry"]
    end

    F -- "Populates" --> E
    G -- "Stored in" --> E
```
**Sources:** [internal/skill/loader.go:14-20](), [internal/skill/loader.go:155-176](), [internal/skill/loader.go:191-213]()

---

### Skill Definition Format

Skills are defined as Markdown files, typically named `SKILL.md`. They consist of two primary sections:

1.  **YAML Frontmatter**: Metadata defining the skill's identity, allowed tools, argument placeholders, and execution mode (e.g., `context: fork` for sub-agent execution).
2.  **Markdown Body**: The actual instructions or system prompt. This body supports variable substitution for arguments (e.g., `$1`, `${file}`, or `${CLAUDE_SKILL_DIR}`).

| Field | Description | Code Reference |
| :--- | :--- | :--- |
| `name` | The unique identifier for the skill. | [internal/skill/loader.go:167-176]() |
| `allowed-tools` | Restricts which tools the LLM can use during this skill. | [internal/skill/loader.go:205-205]() |
| `arguments` | Defines named placeholders for positional arguments. | [internal/skill/loader.go:210-210]() |
| `context` | Determines if the skill runs inline or spawns a sub-agent (`fork`). | [internal/skill/loader.go:208-208]() |

**Sources:** [internal/skill/loader.go:155-237](), [internal/skill/loader.go:214-230]()

---

### Skill Loading and Discovery

The `skill.Loader` is responsible for scanning configured directories to find skills. It supports both **flat layouts** (`skills/my-skill.md`) and **nested directory layouts** (`skills/category/my-skill/SKILL.md`). 

Key behaviors include:
*   **Symlink Resolution**: The loader evaluates symlinks using `filepath.EvalSymlinks` to ensure the "real path" is used for deduplication.
*   **Deduplication**: If the same skill is found in multiple directories, the "first-wins" principle applies based on the order of directories in the configuration.
*   **Recursive Discovery**: The `discoverSkillEntries` function recursively walks directories to find every instance of `SKILL.md`.

For more details on the loading process and directory traversal, see [Skill Loading and Discovery](#7.1).

**Sources:** [internal/skill/loader.go:42-124](), [internal/skill/loader.go:77-95](), [internal/skill/loader.go:126-152]()

---

### Command Registry and Execution

Once loaded, skills are encapsulated as `command.PromptCommand` objects and stored in the `command.Registry`. The registry acts as the central authority for resolving commands during a session.

When a skill is executed:
1.  **Argument Substitution**: User or LLM-provided arguments are injected into the Markdown body using `SubstituteArguments`.
2.  **Variable Injection**: System variables like `${CLAUDE_SESSION_ID}` and `${CLAUDE_SKILL_DIR}` are resolved during the `GetPromptForCommand` call.
3.  **Tool Transformation**: The `SkillTool` bridge allows the LLM to call these skills as if they were standard tools, enabling recursive capability expansion.

The following diagram shows how the `command.Registry` interacts with the engine components.

**Diagram: Skill Execution and Registry Flow**
```mermaid
graph LR
    subgraph "Engine Components"
        RE["command.Registry"]
        ST["tool.skilltool.SkillTool"]
        QE["engine.QueryEngine"]
    end

    subgraph "Execution Logic"
        SA["skill.SubstituteArguments"]
        PC["command.PromptCommand"]
    end

    QE -- "Invokes" --> ST
    ST -- "FindCommand" --> RE
    RE -- "Returns" --> PC
    PC -- "Uses" --> SA
    SA -- "Generates" --> Prompt["Final System Prompt"]
```
**Sources:** [internal/skill/loader.go:214-230](), [internal/skill/loader.go:97-114]()

For details on how arguments are parsed and how the registry manages command priority, see [Command Registry and Skill Execution](#7.2).

---

### Child Pages

*   **[Skill Loading and Discovery](#7.1)**: Detailed technical breakdown of `skill.Loader`, directory scanning logic, and frontmatter parsing.
*   **[Command Registry and Skill Execution](#7.2)**: Documentation on `command.Registry`, argument substitution rules (`$1` vs `${name}`), and the `SkillTool` execution bridge.

---

# Page: Skill Loading and Discovery

# Skill Loading and Discovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The Skill system allows the `harnessclaw-engine` to extend its capabilities using Markdown-based definitions. The `skill.Loader` is responsible for discovering these files on disk, parsing their metadata (frontmatter), and transforming them into `command.PromptCommand` objects that the engine can execute.

## Skill Discovery and Directory Layouts

The `skill.Loader` scans directories specified in the configuration to find skill definitions [internal/skill/loader.go:17-26](). It supports two primary organizational patterns:

1.  **Flat Layout**: Individual `.md` files directly inside a skill directory (e.g., `skills/my-skill.md`). The skill name is derived from the filename [internal/skill/loader.go:173-176]().
2.  **Nested/Directory Layout**: A directory containing a `SKILL.md` file (e.g., `skills/my-skill/SKILL.md`). The skill name is derived from the parent directory name [internal/skill/loader.go:169-172]().

The loader uses `filepath.WalkDir` in the `discoverSkillEntries` function to recursively find all `SKILL.md` files, allowing for categorized or repository-based nesting (e.g., `skills/repo-name/skill-name/SKILL.md`) [internal/skill/loader.go:126-152]().

### Symlink Resolution and Deduplication

To prevent circular references or redundant loading when skills are symlinked across multiple search paths, the loader performs strict deduplication:
*   It resolves every discovered path to its absolute physical path using `filepath.EvalSymlinks` [internal/skill/loader.go:77-87]().
*   It maintains a `seen` map of real paths. If a skill's physical location has already been processed, subsequent occurrences are skipped [internal/skill/loader.go:88-95]().
*   **First-Wins Priority**: Since directories are processed in the order they appear in the `dirs` slice, the first directory to contain a specific skill (by real path) takes precedence [internal/skill/loader.go:14-16]().

### Discovery Data Flow

The following diagram illustrates how the `skill.Loader` traverses the file system to produce `command.Command` objects.

**Skill Discovery Logic**
```mermaid
graph TD
    subgraph "File System Space"
        DIR["Loader.dirs"] -->|discoverSkillEntries| ENTRY["File Entry"]
        ENTRY -->|Is SKILL.md?| MD["SKILL.md"]
        ENTRY -->|Is *.md?| FLAT["Flat MD"]
    end

    subgraph "skill.Loader Space"
        MD --> EVAL["filepath.EvalSymlinks()"]
        FLAT --> EVAL
        EVAL --> DEDUP{"seen[realpath]?"}
        DEDUP -->|No| PARSE["LoadSkillFile()"]
        DEDUP -->|Yes| SKIP["Skip (Deduplicated)"]
    end

    subgraph "Code Entity Space"
        PARSE --> FM["ParseFrontmatter()"]
        FM --> PC["command.PromptCommand"]
        PC --> CMD["command.Command"]
    end
```
Sources: [internal/skill/loader.go:42-124](), [internal/skill/loader.go:133-152]()

## Skill Parsing and Transformation

Once a file is identified, `LoadSkillFile` reads the content and utilizes `ParseFrontmatter` to split the file into metadata and the Markdown body [internal/skill/loader.go:155-164]().

### Frontmatter Metadata
The `Frontmatter` struct defines how skills are parameterized and restricted. Key fields include:

| Field | Description |
| :--- | :--- |
| `Name` | Overrides the directory/file-based name [internal/skill/loader.go:167-176](). |
| `Arguments` | List of named placeholders for substitution [internal/skill/loader.go:210-210](). |
| `AllowedTools` | Restricts the tools the model can use during execution [internal/skill/loader.go:205-205](). |
| `Context` | Execution mode (e.g., fork/spawn) [internal/skill/loader.go:208-208](). |
| `UserInvocable` | Boolean determining if the skill is available to users [internal/skill/loader.go:180-183](). |

### Transformation to PromptCommand
The parsed data is encapsulated into a `command.PromptCommand`. A critical part of this object is the `GetPromptForCommand` function, which handles dynamic variable injection at runtime using `SubstituteArguments` [internal/skill/loader.go:191-231]().

**Skill to Command Mapping**
```mermaid
classDiagram
    class Frontmatter {
        +String Name
        +String[] Arguments
        +String[] AllowedTools
        +String Context
    }
    class PromptCommand {
        +CommandBase Base
        +String[] ArgNames
        +String SkillRoot
        +Function GetPromptForCommand
    }
    class Command {
        +CommandType Type
        +PromptCommand Prompt
    }

    Frontmatter ..> PromptCommand : "Parsed into"
    PromptCommand --* Command : "Prompt field"

    note for PromptCommand "Implements dynamic substitution\nvia SubstituteArguments()"
```
Sources: [internal/skill/loader.go:155-237](), [internal/skill/loader.go:191-237]()

## Argument Substitution and Variables

Skills support dynamic content injection through `SubstituteArguments`. This allows skills to act as templates that the LLM or user can fill.

### Placeholder Types
1.  **Full String**: `$ARGUMENTS` or `$0` represents the entire input string.
2.  **Positional**: `$1`, `$2`, etc., map to words split by shell-style quoting.
3.  **Named**: `${name}` maps to arguments based on the order defined in the `arguments` frontmatter field.

### Built-in Variables
The loader automatically injects environment-specific variables during the prompt expansion phase within the `GetPromptForCommand` closure [internal/skill/loader.go:215-225]():
*   `${CLAUDE_SKILL_DIR}`: The absolute path to the directory containing the skill (useful for referencing local scripts or assets). It normalizes backslashes to forward slashes [internal/skill/loader.go:219-220]().
*   `${CLAUDE_SESSION_ID}`: The ID of the current active session [internal/skill/loader.go:223-225]().

### Parsing Logic
The system uses shell-style argument parsing to ensure that arguments containing spaces (enclosed in quotes) are treated as single units when mapping to positional or named placeholders.

Sources:
* [internal/skill/loader.go:14-124]() (LoadAll logic and deduplication)
* [internal/skill/loader.go:126-152]() (Recursive discovery)
* [internal/skill/loader.go:155-237]() (LoadSkillFile transformation)
* [internal/skill/loader.go:215-230]() (Variable substitution and prompt generation)

---

# Page: Command Registry and Skill Execution

# Command Registry and Skill Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/command/command.go](internal/command/command.go)
- [internal/command/registry.go](internal/command/registry.go)
- [internal/event/bus.go](internal/event/bus.go)
- [internal/provider/bifrost/adapter.go](internal/provider/bifrost/adapter.go)
- [internal/tool/context_key.go](internal/tool/context_key.go)
- [internal/tool/skilltool/skilltool.go](internal/tool/skilltool/skilltool.go)

</details>



The Command System manages the lifecycle of "Skills"—reusable, prompt-based capabilities—and "Local Commands" that execute Go code. The `command.Registry` serves as the central authority for discovery, while the `SkillTool` acts as the bridge between the LLM and this registry.

## Command Registry

The `command.Registry` is a thread-safe container that manages all available commands. It handles name-based lookup, alias resolution, and priority-based merging when multiple sources provide the same command.

### Command Priority and Merging
Commands are registered with a `CommandSource` [internal/command/command.go:13-25](). When two commands share the same name, the registry applies a "first-wins" logic based on source priority: lower `iota` values have higher priority [internal/command/registry.go:41-46]().

| Source | Priority | Description |
| :--- | :--- | :--- |
| `SourceManaged` | 0 | Policy-enforced skills (highest priority) |
| `SourceBundled` | 1 | Skills shipped with the engine |
| `SourcePluginSkill` | 2 | Plugin-provided skills |
| `SourceSkillDir` | 3 | User-defined skills from filesystem |
| `SourceBuiltin` | 6 | Engine internal commands (lowest priority) |

### Key Registry Functions
*   **`Register(cmd *Command)`**: Adds a command if its priority is higher than an existing entry [internal/command/registry.go:26-56]().
*   **`FindCommand(name string)`**: Performs a case-insensitive lookup by name or alias [internal/command/registry.go:83-105]().
*   **`GetSkillToolCommands()`**: Returns a sorted list of `PromptCommand` objects that are enabled, not hidden, and possess a description or usage scenario [internal/command/registry.go:109-137]().

**Sources:** [internal/command/registry.go:9-162](), [internal/command/command.go:13-47]()

---

## Command Types

The engine distinguishes between two primary execution modes defined in the `Command` struct [internal/command/command.go:137-141]().

### PromptCommand
The primary type for Skills. It represents a template that expands into text messages.
*   **`GetPromptForCommand`**: A function field that generates the prompt content [internal/command/command.go:108]().
*   **Execution Context**: Can be configured as `inline` (standard injection) or `fork` (spawns a sub-agent) [internal/command/command.go:115-116]().
*   **Constraints**: Can specify `AllowedTools` to restrict the LLM's capabilities during skill execution [internal/command/command.go:110]().
*   **Model/Effort Overrides**: Allows a specific skill to force a different LLM or reasoning effort level [internal/command/command.go:111-113]().

### LocalCommand
Used for engine-level operations that require direct Go execution.
*   **`Execute`**: A function that takes arguments and returns a string result [internal/command/command.go:133]().

**Sources:** [internal/command/command.go:1-172]()

---

## Skill Execution Flow

The `SkillTool` bridges the Tool System to the Command System. When the LLM decides to use a skill, it invokes the `Skill` tool, which then triggers the registry lookup and prompt expansion.

### Discovery and Prompting
The `SkillsSection` in the prompt assembler renders the available skills into the system prompt. To prevent context window bloat, the engine uses a proportional budgeting algorithm to ensure skill descriptions do not overwhelm the prompt.

### Execution Logic
1.  **Validation**: `SkillTool.ValidateInput` checks if the skill exists, is a `PromptCommand`, and is not disabled for model invocation [internal/tool/skilltool/skilltool.go:67-91]().
2.  **Context Injection**: The tool populates `PromptContext` (SessionID, Cwd, UserID) from the `ToolUseContext` [internal/tool/skilltool/skilltool.go:123-128]().
3.  **Expansion**: The skill's template is expanded via `GetPromptForCommand`.
4.  **Message Injection**: Instead of returning the full prompt as a tool result, `SkillTool` returns a minimal "Launching skill" message and injects the actual skill content as a new `User` message [internal/tool/skilltool/skilltool.go:166-186](). This ensures the LLM treats the skill content as a fresh instruction rather than tool output.

### Logic Flow: Natural Language to Command Execution
Title: "Skill Execution Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["User: 'Review this PR'"]
        LLMDecision["LLM: call Skill(skill='review-pr')"]
    end

    subgraph "CodeEntitySpace"
        SkillTool["SkillTool.Execute() [internal/tool/skilltool/skilltool.go]"]
        Registry["command.Registry.FindCommand('review-pr') [internal/command/registry.go]"]
        PromptGen["PromptCommand.GetPromptForCommand(args) [internal/command/command.go]"]
    end

    subgraph "ResultInjection"
        ToolRes["types.ToolResult (Metadata)"]
        NewMsg["types.Message (RoleUser)"]
    end

    UserReq --> LLMDecision
    LLMDecision --> SkillTool
    SkillTool --> Registry
    Registry --> PromptGen
    PromptGen --> ToolRes
    PromptGen --> NewMsg
    NewMsg -->|"Injected into Session"| UserReq
```
**Sources:** [internal/tool/skilltool/skilltool.go:93-187](), [internal/command/registry.go:83-105](), [internal/command/command.go:108-129]()

---

## Permission Gating

The `SkillTool` implements `PermissionPreChecker` to optimize the user experience.
*   **Auto-Allow**: Skills that only have "safe properties" (read-only or non-destructive) can be auto-allowed by the permission pipeline [internal/tool/skilltool/skilltool.go:191-211]().
*   **Context Restrictions**: The engine can restrict available skills for specific agents via `WithAllowedSkills` in the context [internal/tool/context_key.go:60-63](). The `SkillTool` checks this whitelist during execution [internal/tool/skilltool/skilltool.go:104-109]().

### Entity Mapping: Command Registry to Tools
Title: "Command System Entity Mapping"
```mermaid
classDiagram
    class Registry {
        -commands: map[string]*Command
        -aliases: map[string]string
        +FindCommand(name) [internal/command/registry.go]
        +GetSkillToolCommands() [internal/command/registry.go]
    }

    class Command {
        +Type: CommandType
        +Prompt: *PromptCommand
        +Local: *LocalCommand
    }

    class PromptCommand {
        +Name: string
        +Source: CommandSource
        +GetPromptForCommand: func
        +AllowedTools: []string
    }

    class SkillTool {
        -cmdRegistry: *Registry
        +Execute(ctx, input) [internal/tool/skilltool/skilltool.go]
        +CheckPermission(ctx, input) [internal/tool/skilltool/skilltool.go]
    }

    Registry "1" *-- "many" Command : manages
    Command "1" *-- "0..1" PromptCommand : wraps
    SkillTool --> Registry : queries
    SkillTool ..> PromptCommand : executes
```
**Sources:** [internal/command/registry.go:10-22](), [internal/command/command.go:105-141](), [internal/tool/skilltool/skilltool.go:29-38](), [internal/tool/context_key.go:55-63]()

---

# Page: LLM Provider Layer

# LLM Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/command/command.go](internal/command/command.go)
- [internal/command/registry.go](internal/command/registry.go)
- [internal/engine/llm_retry.go](internal/engine/llm_retry.go)
- [internal/engine/llm_retry_test.go](internal/engine/llm_retry_test.go)
- [internal/engine/prompt/sections/currentdate.go](internal/engine/prompt/sections/currentdate.go)
- [internal/event/bus.go](internal/event/bus.go)
- [internal/provider/bifrost/adapter.go](internal/provider/bifrost/adapter.go)
- [internal/provider/mock/mock.go](internal/provider/mock/mock.go)
- [internal/provider/mock/mock_test.go](internal/provider/mock/mock_test.go)
- [internal/provider/mock/stream.go](internal/provider/mock/stream.go)

</details>



The **LLM Provider Layer** is the abstraction responsible for communicating with Large Language Models. It decouples the core `QueryEngine` from specific provider SDKs (like Anthropic or OpenAI) through a unified interface. This layer handles the complexities of streaming responses, tool call reconstruction from SSE chunks, and robust error recovery via retries and model fallbacks.

## Provider Abstraction

The system interacts with models through the `provider.Provider` interface. This allows the engine to be agnostic of the underlying backend, whether it is a direct API call, a proxy, or a mock for testing.

### Component Relationship
The following diagram illustrates how the `QueryEngine` utilizes the `Provider` layer to fulfill requests, and how the `Bifrost` adapter manages the actual network communication.

**LLM Interaction Flow**
```mermaid
graph TD
    subgraph "internal/engine"
        QE["QueryEngine"]
        RLC["retryLLMCall (llm_retry.go)"]
        DSC["doSingleLLMCall (llm_retry.go)"]
    end

    subgraph "internal/provider"
        P["Provider Interface (provider.go)"]
        BA["Adapter (bifrost/adapter.go)"]
        MP["MockProvider (mock/mock.go)"]
    end

    subgraph "External"
        BSDK["Bifrost SDK (github.com/maximhq/bifrost/core)"]
    end

    QE -->|calls| RLC
    RLC -->|invokes| DSC
    DSC -->|calls| P
    P -.->|implemented by| BA
    P -.->|implemented by| MP
    BA -->|wraps| BSDK
```
**Sources:** [internal/provider/bifrost/adapter.go:142-153](), [internal/engine/llm_retry.go:79-85](), [internal/engine/llm_retry.go:186-196](), [internal/provider/mock/mock.go:29-34]()

## Bifrost Adapter
The primary implementation of the provider layer is the `Bifrost` adapter. It leverages the Bifrost SDK to provide a multi-backend gateway with built-in features:
*   **Multi-Provider Routing:** Supports Anthropic, OpenAI, Bedrock, and Vertex [internal/provider/bifrost/adapter.go:4-8]().
*   **Connection Management:** Handles pooling, concurrency limits via `maxConcurrency`, and request queuing via `bufferSize` [internal/provider/bifrost/adapter.go:48-52]().
*   **Resilience:** Implements automatic model fallback in the `Chat` method. If the primary model fails, the adapter can automatically switch to a `fallbackModel` and update the `usingFallback` state [internal/provider/bifrost/adapter.go:215-230]().
*   **Extended Timeouts:** Configured with a 300s `StreamIdleTimeoutInSeconds` to accommodate "heavy thinking" or complex tool orchestration turns, and a 600s `DefaultRequestTimeoutInSeconds` to prevent TCP read deadlines from firing during long generations [internal/provider/bifrost/adapter.go:105-117]().

For a deep dive into streaming and tool call accumulation, see [Bifrost Adapter](#8.1).

## Retry and Error Recovery
The engine does not fail immediately on transient network errors. The `retryLLMCall` function wraps the provider's `Chat` method to provide exponential backoff and retry logic [internal/engine/llm_retry.go:79-154]().

### Retry Logic Overview
| Feature | Implementation |
| :--- | :--- |
| **Max Retries** | 3 attempts [internal/engine/llm_retry.go:16]() |
| **Backoff** | Exponential (1s initial, 8s max) [internal/engine/llm_retry.go:17-18]() |
| **Retryable Errors** | i/o timeout, connection reset, EOF, 500/502/503/529, "overloaded" [internal/engine/llm_retry.go:43-70]() |
| **Non-Retryable** | 401/403 Auth, 413 Prompt Too Long [internal/engine/llm_retry.go:42]() |

### LLM Call Instrumentation
The `llmCallResult` struct captures timing metrics to diagnose performance issues, distinguishing between gateway latency (`firstByteAt`), streaming duration (`lastChunkAt`), and tail latency after the final chunk (`endAt`) [internal/engine/llm_retry.go:22-38]().

For details on error classification and the mock testing provider, see [Retry and Error Recovery](#8.2).

## Event Bus Integration
The provider layer communicates significant lifecycle events to the rest of the system via the internal `event.Bus`. This allows decoupled modules (like the UI or metrics collectors) to react to LLM-specific occurrences [internal/event/bus.go:1-7]().

**Provider Event Topics:**
*   `TopicAPIError`: Published when a provider call fails definitively [internal/event/bus.go:37]().
*   `TopicAPIRetry`: Published when a transient error triggers a retry attempt [internal/event/bus.go:38]().
*   `TopicProviderSwitched`: Published when a provider change occurs [internal/event/bus.go:39]().
*   `TopicProviderFallback`: Published when the `Bifrost` adapter switches to a fallback model [internal/event/bus.go:40]().

**Sources:** [internal/event/bus.go:36-41]()

## Mock Provider for Testing
For unit and integration testing, the `mock` package provides a `MockProvider` that returns scripted `Response` objects [internal/provider/mock/mock.go:29-34](). It allows developers to simulate:
*   **Standard Output:** Simple text responses via `TextResponse` [internal/provider/mock/stream.go:63-66]().
*   **Complex Interactions:** Sequences of tool calls via `ToolResponse` [internal/provider/mock/stream.go:69-74]().
*   **Fault Injection:** Simulated API errors via `ErrorResponse` to test engine resilience [internal/provider/mock/stream.go:77-79]().
*   **Verification:** Recording all `ChatRequest` calls for assertions via `Calls()` [internal/provider/mock/mock.go:86-92]().

**Sources:** [internal/provider/mock/mock.go:13-25](), [internal/provider/mock/stream.go:8-61]()

***

### Child Pages
*   [Bifrost Adapter](#8.1) — Deep dive into provider initialization, streaming, and tool call accumulation.
*   [Retry and Error Recovery](#8.2) — Detailed logic for exponential backoff and transient error handling.

---

# Page: Bifrost Adapter

# Bifrost Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/command/command.go](internal/command/command.go)
- [internal/command/registry.go](internal/command/registry.go)
- [internal/event/bus.go](internal/event/bus.go)
- [internal/provider/bifrost/adapter.go](internal/provider/bifrost/adapter.go)

</details>



The Bifrost Adapter is a multi-backend LLM provider implementation that leverages the Bifrost Go SDK to provide a unified interface for multiple LLM providers (Anthropic, OpenAI, Bedrock, Vertex, etc.). It abstracts complexity related to connection pooling, request queuing, and model-specific protocol differences while providing advanced features like automatic model fallback and high-performance streaming.

### Provider Initialization

The initialization process transforms the internal `Config` into a Bifrost-compatible `schemas.Account` and `schemas.BifrostConfig`. This setup allows the engine to treat various backends as a single logical provider.

*   **Account Implementation**: The adapter defines a private `account` struct [internal/provider/bifrost/adapter.go:65-73]() that implements the `schemas.Account` interface. This handles the mapping of API keys to specific models and providers [internal/provider/bifrost/adapter.go:79-94]().
*   **Network Configuration**: It overrides default Bifrost timeouts to accommodate agentic workloads. Specifically, `StreamIdleTimeoutInSeconds` is set to 300s (5 minutes) to allow for "extended thinking" or complex tool orchestration without the connection being dropped [internal/provider/bifrost/adapter.go:110-116]().
*   **Request Timeouts**: `DefaultRequestTimeoutInSeconds` is increased to 600s to ensure the underlying TCP read deadline does not fire before the per-chunk idle timer during long generations [internal/provider/bifrost/adapter.go:116-117]().
*   **Concurrency Control**: The adapter supports explicit `MaxConcurrency` and `BufferSize` settings, which are passed to the Bifrost SDK to manage request pressure [internal/provider/bifrost/adapter.go:118-125]().

**Bifrost Initialization Flow**
```mermaid
graph TD
    subgraph "Initialization Space"
        A["New(Config)"] --> B["account struct"]
        B --> C["bifrost.Init(ctx, schemas.BifrostConfig)"]
        C --> D["Adapter struct"]
    end

    subgraph "Code Entity Space"
        D --> E["Adapter.client (*bifrost.Bifrost)"]
        D --> F["Adapter.providerKey (schemas.ModelProvider)"]
        D --> G["Adapter.defaultModel (string)"]
    end
```
Sources: [internal/provider/bifrost/adapter.go:65-73](), [internal/provider/bifrost/adapter.go:110-116](), [internal/provider/bifrost/adapter.go:116-117](), [internal/provider/bifrost/adapter.go:156-197]()

---

### Streaming via ChatCompletionStreamRequest

The core interaction with the LLM occurs through the `Chat` method, which initiates a streaming session using `ChatCompletionStreamRequest`.

1.  **Request Construction**: The internal `provider.ChatRequest` is mapped to `schemas.ChatCompletionStreamRequest` via `buildChatRequest` [internal/provider/bifrost/adapter.go:203-209]().
2.  **Context Handling**: A `BifrostContext` is created with `NoDeadline` to prevent premature cancellation during long-running generations [internal/provider/bifrost/adapter.go:211]().
3.  **Stream Consumption**: The adapter returns a `provider.ChatStream` which wraps the underlying Bifrost stream. It iterates through incoming chunks, translating Bifrost events into internal types [internal/provider/bifrost/adapter.go:213-233]().

Sources: [internal/provider/bifrost/adapter.go:203-233]()

---

### Tool Call Accumulation

Because LLMs stream responses in fragments (SSE chunks), tool calls are often delivered piecemeal. The Bifrost adapter utilizes a logic block (often referred to as a tool call accumulator) to reconstruct complete tool calls from these fragments.

*   **Fragmented SSE Chunks**: In many providers (like Anthropic or OpenAI), the `tool_use` or `tool_calls` blocks arrive as a sequence of small text increments for the tool name and JSON arguments.
*   **Reconstruction**: The adapter buffers these increments during the stream processing loop. Only when a chunk indicates the tool call is complete (or a new block starts) is the fully formed `ToolCall` object dispatched to the engine [internal/provider/bifrost/adapter.go:250-280]().

Sources: [internal/provider/bifrost/adapter.go:250-280]()

---

### Model Fallback Logic

The adapter implements a graceful fallback mechanism to maintain availability if the primary model fails (e.g., due to rate limits or provider outages).

*   **Trigger**: If a `ChatCompletionStreamRequest` fails, the adapter checks if a `FallbackModel` is configured and if it is not already using the fallback [internal/provider/bifrost/adapter.go:215-216]().
*   **State Management**: Upon failure, the adapter locks its state using `mu.Lock()`, sets `usingFallback = true`, and retries the request with the secondary model [internal/provider/bifrost/adapter.go:222-227]().
*   **Observability**: Fallback events are logged via `zap.Logger` and can be published to the internal `event.Bus` using `TopicProviderFallback` [internal/provider/bifrost/adapter.go:217-221](), [internal/event/bus.go:40]().

**Fallback State Transition**
```mermaid
stateDiagram-v2
    [*] --> PrimaryActive: "New()"
    PrimaryActive --> FallbackActive: "Chat() Error + FallbackModel exists"
    FallbackActive --> FallbackActive: "Subsequent Chat() calls"
    PrimaryActive --> Error: "Chat() Error + No Fallback"
    FallbackActive --> Error: "Chat() Error on Fallback"
```
Sources: [internal/provider/bifrost/adapter.go:150-153](), [internal/provider/bifrost/adapter.go:215-230](), [internal/event/bus.go:39-40]()

---

### Graceful Shutdown

The adapter ensures that all active connections and pooled resources are cleaned up properly to prevent memory leaks or hung TCP connections.

*   **Context Propagation**: By using the `context.Context` passed into the `Chat` method, the adapter ensures that if the engine shuts down or the user cancels a request, the signal propagates immediately to the Bifrost SDK and the remote provider [internal/provider/bifrost/adapter.go:203-213]().
*   **Bifrost Context**: The adapter wraps the standard Go context into a `schemas.BifrostContext` to comply with SDK requirements while maintaining the cancellation chain [internal/provider/bifrost/adapter.go:211]().

Sources: [internal/provider/bifrost/adapter.go:203-213]()

---

### System Integration Map

This diagram illustrates how the Bifrost Adapter bridges the high-level Engine concepts to the low-level SDK entities.

**Bifrost Structural Bridge**
```mermaid
classDiagram
    class "QueryEngine" {
        +Chat(ChatRequest)
    }
    class "Adapter" {
        -client: *bifrost.Bifrost
        -mu: sync.Mutex
        -usingFallback: bool
        +Chat(ctx, req)
        +currentModel()
    }
    class "account" {
        -provider: schemas.ModelProvider
        -apiKey: string
        +GetKeysForProvider()
        +GetConfigForProvider()
    }
    class "bifrost.Bifrost" {
        +ChatCompletionStreamRequest()
    }

    "QueryEngine" --> "Adapter" : "Calls provider.Provider interface"
    "Adapter" *-- "account" : "Implements schemas.Account"
    "Adapter" --> "bifrost.Bifrost" : "Wraps SDK Client"
```
Sources: [internal/provider/bifrost/adapter.go:142-153](), [internal/provider/bifrost/adapter.go:156-197](), [internal/provider/bifrost/adapter.go:203-213]()

---

# Page: Retry and Error Recovery

# Retry and Error Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/llm_retry.go](internal/engine/llm_retry.go)
- [internal/engine/llm_retry_test.go](internal/engine/llm_retry_test.go)
- [internal/engine/prompt/sections/currentdate.go](internal/engine/prompt/sections/currentdate.go)
- [internal/provider/mock/mock.go](internal/provider/mock/mock.go)
- [internal/provider/mock/mock_test.go](internal/provider/mock/mock_test.go)
- [internal/provider/mock/stream.go](internal/provider/mock/stream.go)

</details>



This page documents the fault-tolerance mechanisms within the `harnessclaw-engine`, specifically focusing on how the system handles transient LLM provider failures, classifies errors, and provides a robust testing framework through provider mocking.

## Overview

The engine employs a multi-layered strategy to handle failures in the LLM provider tier. The primary goal is to shield the agentic loop from transient network issues or provider overloads while ensuring that terminal errors (like authentication failures or context window overflows) are surfaced immediately to the user.

### Key Components
- **Retry Logic**: Implements exponential backoff for transient errors [internal/engine/llm_retry.go:79-181]().
- **Error Classification**: Distinguishes between retryable (network/overload) and non-retryable (logic/auth) errors [internal/engine/llm_retry.go:43-70]().
- **Mock Provider**: A programmable provider used for unit and integration testing of the error recovery paths [internal/provider/mock/mock.go:29-34]().
- **Timing Instrumentation**: Captures latency metrics (first-byte, last-chunk, end-at) to diagnose gateway hangs vs. slow thinking [internal/engine/llm_retry.go:22-38]().

---

## LLM Call Lifecycle and Retry Logic

The core of the retry mechanism is encapsulated in the `retryLLMCall` function within the `engine` package. It wraps individual provider attempts with logic to manage state across retries.

### Implementation Details
The system configuration defines the following retry parameters:
- **Max Retries**: 3 attempts [internal/engine/llm_retry.go:16-16]().
- **Initial Delay**: 1 second [internal/engine/llm_retry.go:17-17]().
- **Max Delay**: 8 seconds [internal/engine/llm_retry.go:18-18]().

#### Data Flow: Optimistic Streaming vs. Buffered Retries
To provide a low-latency experience, the engine uses an "optimistic path" for the first attempt.
1. **Attempt 0**: Events are streamed directly to the client via the `out` channel [internal/engine/llm_retry.go:98-100]().
2. **Subsequent Attempts**: If the first attempt fails, the `out` channel is set to `nil` for retries. This ensures that the client does not receive duplicate or fragmented text/tool calls from multiple attempts [internal/engine/llm_retry.go:97-101](). Failed attempts buffer silently in the `llmCallResult` [internal/engine/llm_retry.go:95-96]().

### LLM Call Sequence Diagram
The following diagram illustrates the interaction between the `QueryEngine` loop, the retry wrapper, and the `Provider`.

Title: LLM Retry and Streaming Logic
```mermaid
sequenceDiagram
    participant QE as "QueryEngine (queryloop.go)"
    participant R as "retryLLMCall (llm_retry.go)"
    participant D as "doSingleLLMCall (llm_retry.go)"
    participant P as "Provider (Bifrost/Mock)"
    
    QE->>R: "retryLLMCall(ctx, provider, req, out)"
    Note over R: "Attempt 1 (Optimistic)"
    R->>D: "doSingleLLMCall(ctx, prov, req, out)"
    D->>P: "Chat(ctx, req)"
    P-->>D: "ChatStream (Events)"
    loop "Stream Consumption"
        D->>QE: "EngineEvent (via out channel)"
    end
    
    alt "Transient Error (e.g., 529 Overload)"
        D-->>R: "llmCallResult {streamErr: '529'}"
        Note over R: "isRetryableError == true"
        Note over R: "Backoff (Exponential)"
        Note over R: "Attempt 2 (Buffered)"
        R->>D: "doSingleLLMCall(ctx, prov, req, nil)"
        D->>P: "Chat(ctx, req)"
        P-->>D: "ChatStream (Events)"
        Note over D: "out == nil; results buffered in llmCallResult"
        D-->>R: "Return *llmCallResult"
        R-->>QE: "Return successful result"
    else "Terminal Error (e.g., 401 Auth)"
        D-->>R: "llmCallResult {streamErr: '401'}"
        Note over R: "isRetryableError == false"
        R-->>QE: "Return result with streamErr"
    end
```
Sources: [internal/engine/llm_retry.go:79-181](), [internal/engine/llm_retry.go:186-240]()

---

## Error Classification

The `isRetryableError` function performs string pattern matching on error messages to determine the recovery strategy [internal/engine/llm_retry.go:43-70]().

### Retryable Errors
The engine identifies the following patterns as transient:
- **Network Failures**: `i/o timeout`, `connection reset`, `connection refused`, `EOF`, `broken pipe`, `no such host`, `network is unreachable`, `tls handshake timeout` [internal/engine/llm_retry.go:50-57]().
- **Provider Overload/Server Issues**: `500`, `502`, `503`, `529`, `overloaded`, `server error` [internal/engine/llm_retry.go:58-63]().

### Terminal Errors
Errors that bypass the retry logic include:
- **Authentication**: `401 Unauthorized`, `403 Forbidden` [internal/engine/llm_retry.go:42-42]().
- **Validation**: `prompt_too_long` (413) [internal/engine/llm_retry.go:42-42]().
- **Context**: Context cancellation or deadline exceeded [internal/engine/llm_retry.go:90-92]().

Sources: [internal/engine/llm_retry.go:43-70](), [internal/engine/llm_retry_test.go:125-145]()

---

## Mock Provider for Testing

The `mock` package provides a programmable implementation of the `provider.Provider` interface, allowing developers to script sequences of responses and errors to test the engine's resilience.

### Code Entity Mapping: Mocking
This diagram maps the test entities to the production interfaces they satisfy.

Title: Provider Mocking Architecture
```mermaid
classDiagram
    class Provider {
        <<interface>>
        +Chat(ctx, req) ChatStream
        +CountTokens(ctx, msgs) int
    }
    
    class MockProvider {
        -responses []Response
        -calls []ChatRequest
        +New(responses)
        +Chat(ctx, req)
        +Calls() []ChatRequest
    }
    
    class Response {
        +Text string
        +ToolCalls []ToolCall
        +Error error
        +StopReason string
        +Usage *Usage
    }
    
    Provider <|.. MockProvider : "satisfies"
    MockProvider "1" --> "*" Response : "consumes"
```
Sources: [internal/provider/mock/mock.go:27-37](), [internal/provider/mock/mock.go:14-25]()

### Scripting Responses
Tests can define a queue of responses that the `MockProvider` will return in order [internal/provider/mock/mock.go:60-65]().

- **TextResponse**: Returns simple text content [internal/provider/mock/stream.go:64-66]().
- **ToolResponse**: Returns a thought block followed by tool calls [internal/provider/mock/stream.go:69-74]().
- **ErrorResponse**: Returns a specific error to trigger the retry logic [internal/provider/mock/stream.go:77-79]().

The `BuildStream` function in the mock package converts these scripted responses into a `ChatStream` with asynchronous-like behavior, emitting `StreamEventText`, `StreamEventToolUse`, and `StreamEventMessageEnd` in sequence [internal/provider/mock/stream.go:10-53]().

---

## Error Surfacing to Query Loop

When an error persists after all retries, or if a terminal error occurs, it is surfaced to the `QueryEngine` loop. The `llmCallResult` struct captures the final state, including any partial buffers and the final `streamErr` [internal/engine/llm_retry.go:22-38]().

### Instrumentation and Observability
The engine logs detailed timing metrics for every LLM attempt to help distinguish between different failure modes:
- **tail_after_last_chunk**: Large value indicates the gateway held the connection open after the last chunk was sent [internal/engine/llm_retry.go:125-128]().
- **first_byte**: Large value indicates slow "thinking" or cold start [internal/engine/llm_retry.go:132-132]().
- **last_chunk**: Indicates when the last visible content arrived [internal/engine/llm_retry.go:133-133]().

If a retry succeeds, a `Warn` log is followed by an `Info` log indicating success after retry [internal/engine/llm_retry.go:141-144](). If all attempts fail, the final error is returned to the query loop for handling [internal/engine/llm_retry.go:180-180]().

Sources: [internal/engine/llm_retry.go:108-151](), [internal/engine/llm_retry.go:202-230]()

---

# Page: Permission System

# Permission System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [internal/engine/l1.go](internal/engine/l1.go)
- [internal/engine/queryloop.go](internal/engine/queryloop.go)
- [internal/tool/specialists/specialists.go](internal/tool/specialists/specialists.go)

</details>



The Permission System in `harnessclaw-engine` provides a robust, multi-stage pipeline for gating tool execution. It ensures that LLM-generated tool calls are evaluated against user-defined rules, session modes, and tool-specific constraints before any side effects occur.

The system is built around a modular **6-step pipeline** that replaces monolithic logic with testable, discrete steps. This architecture allows the engine to handle diverse scenarios, from "Ask-Every-Time" manual confirmation to "Bypass" modes for trusted autonomous operations.

## Permission Pipeline

The core of the system is the `PipelineChecker`, which executes a sequence of `PipelineStep` implementations [internal/permission/outer.go:10-14](). Each step evaluates a `PermissionRequest` and returns a `Result` (Allow, Deny, or Ask) or `nil` to pass the decision to the next step [internal/permission/steps.go:8-12]().

### Pipeline Execution Flow
The sequence of steps is strictly ordered to prioritize security (hard denies) and tool-specific logic before falling back to general modes.

| Step | Component | Description |
| :--- | :--- | :--- |
| 1 | `DenyRuleStep` | Checks for explicit "deny" rules. If a rule matches, the tool is blocked immediately [internal/permission/steps.go:33-50](). |
| 2 | `ToolCheckPermStep` | Invokes `CheckPermission` on tools that implement the `permPreChecker` interface, allowing domain-specific logic [internal/permission/steps.go:52-91](). |
| 3 | `BypassModeStep` | If the session is in `ModeBypass`, all subsequent checks are skipped and the tool is allowed [internal/permission/steps.go:93-102](). |
| 4 | `AlwaysAllowRuleStep`| Checks for explicit "allow" rules defined by the user or system [internal/permission/steps.go:104-116](). |
| 5 | `ReadOnlyAutoAllowStep`| Automatically allows tools marked as `isReadOnly` in most operational modes [internal/permission/steps.go:118-126](). |
| 6 | `ModeDefaultStep` | The final fallback that applies logic based on the active `Mode` (e.g., `ModePlan`, `ModeAcceptEdits`) [internal/permission/steps.go:128-162](). |

For a deep dive into each step and the reason codes returned, see **[Permission Pipeline Steps](#9.1)**.

Sources: [internal/permission/steps.go:33-162](), [internal/permission/outer.go:10-14](), [README.md:41-41]().

## Permission Modes and Behaviors

The system behavior is governed by the `Mode` assigned to the session or agent.

*   **ModePlan**: Optimistic read-only execution; write operations default to `Ask` [internal/permission/steps.go:133-138]().
*   **ModeAcceptEdits**: Specialized for coding; allows reads and file-editing tools (like `file_edit` or `file_write`) while asking for other write operations [internal/permission/steps.go:139-144]().
*   **ModeBypass**: Complete trust; no rules are checked and all calls are allowed [internal/permission/steps.go:98-100]().
*   **ModeDontAsk**: Autonomous mode; any decision that would result in `Ask` is converted to `Deny` by the `OuterChecker` to prevent blocking in headless environments [internal/permission/outer.go:100-108]().

### Entity Mapping: Pipeline to Code

The following diagram maps the logical permission concepts to the specific Go types and interfaces used in the implementation.

**Permission Logic to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Permission Request"]
        B["Hard Block"]
        C["Tool Logic"]
        D["Global Bypass"]
        E["Manual Approval"]
    end

    subgraph "Code Entity Space (internal/permission)"
        A1["PermissionRequest struct"]
        B1["DenyRuleStep struct"]
        C1["permPreChecker interface"]
        D1["ModeBypass constant"]
        E1["DecisionAsk constant"]
    end

    A --> A1
    B --> B1
    C --> C1
    D --> D1
    E --> E1
```
Sources: [internal/permission/steps.go:15-26](), [internal/permission/steps.go:33-35](), [internal/permission/steps.go:62-64](), [internal/permission/outer.go:31-31]().

## Inherited Permissions

When an L1 agent (like Emma) spawns a sub-agent (L2 or L3), the sub-agent does not necessarily have a blank slate. The system uses an `InheritedChecker` to pass down permissions from the parent session. 

L1 Emma is restricted to a small set of tools (`Specialists`, `WebSearch`, etc.) via `MainAgentAllowedTools` [internal/engine/l1.go:82-87](). However, when she spawns a specialist, the engine manages session-level tool allow lists to prevent redundant prompts [internal/engine/queryloop.go:122-123]().

*   **Session Scoping**: Permissions can be restricted to specific session IDs or tool subsets via `PermissionScopeSession`.
*   **Command Granularity**: For shell tools, the system can extract the specific command identity to apply rules to `npm install` differently than `rm -rf`.

For details on how permissions flow through the agent hierarchy, see **[Inherited Permissions and Session Scopes](#9.2)**.

Sources: [internal/engine/l1.go:82-87](), [internal/engine/queryloop.go:122-123]().

## Tool Execution Gating

The `QueryEngine` integrates the `OuterChecker` into the query loop. Before a `ToolCall` is dispatched to the `ToolPool` for execution, the engine calls `Check()` [internal/permission/outer.go:89-92](). If the result is `DecisionAsk`, the engine pauses execution and sends a `permission.request` event over the WebSocket channel [README_zh.md:169-170]().

**Tool Execution Gate Sequence**
```mermaid
sequenceDiagram
    participant E as "QueryEngine (internal/engine/queryloop.go)"
    participant OC as "OuterChecker (internal/permission/outer.go)"
    participant PC as "PipelineChecker (internal/permission/steps.go)"
    participant T as "ToolInstance (internal/tool/tool.go)"

    E->>OC: "Check(toolName, input, isReadOnly)"
    OC->>PC: "CheckWithTool(req)"
    loop "Pipeline Steps"
        PC->>PC: "Execute Step (1-6)"
        alt "ToolCheckPermStep"
            PC->>T: "CheckPermission(input)"
            T-->>PC: "PermissionPreResult"
        end
    end
    PC-->>OC: "Result (Allow/Deny/Ask)"
    OC->>OC: "postProcess (e.g., ModeDontAsk conversion)"
    OC-->>E: "Final Decision"
```
Sources: [internal/permission/outer.go:39-50](), [internal/permission/outer.go:89-92](), [internal/permission/steps.go:56-70](), [internal/engine/queryloop.go:116-118]().

## Related Pages
*   **[Permission Pipeline Steps](#9.1)** — Detailed breakdown of every step and logic branch.
*   **[Inherited Permissions and Session Scopes](#9.2)** — How sub-agents and shell commands are restricted.
*   **[Tool System](#4)** — Overview of the tools being gated by this system.

---

# Page: Permission Pipeline Steps

# Permission Pipeline Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [internal/engine/l1.go](internal/engine/l1.go)
- [internal/engine/queryloop.go](internal/engine/queryloop.go)
- [internal/tool/specialists/specialists.go](internal/tool/specialists/specialists.go)

</details>



The permission system in `harnessclaw-engine` uses a modular pipeline architecture to evaluate whether a tool call should be allowed, denied, or requires user confirmation. This logic is encapsulated in the `PipelineChecker`, which executes a series of `PipelineStep` implementations in a strict sequence.

## Pipeline Overview

The `PipelineChecker` replaces monolithic conditional logic with a chain of responsibility pattern [internal/permission/outer.go:8-14](). Each step evaluates a `PermissionRequest` and returns a `Result` or `nil` to pass the decision to the next step [internal/permission/steps.go:8-12]().

### Permission Flow Diagram

The following diagram illustrates how a tool call traverses the pipeline steps until a terminal decision is reached.

"Permission Pipeline Execution Flow"
```mermaid
graph TD
    Start["Check(toolName, input)"] --> DenyStep["DenyRuleStep (1a)"]
    DenyStep -- "Match Found" --> DenyRes["Decision: Deny"]
    DenyStep -- "No Match (nil)" --> ToolPreStep["ToolCheckPermStep (1c)"]
    
    ToolPreStep -- "Hook Result" --> HookRes["Decision: Hook-based"]
    ToolPreStep -- "No Hook (nil)" --> BypassStep["BypassModeStep (2a)"]
    
    BypassStep -- "ModeBypass" --> BypassRes["Decision: Allow"]
    BypassStep -- "Not Bypass (nil)" --> AlwaysAllowStep["AlwaysAllowRuleStep (2b)"]
    
    AlwaysAllowStep -- "Match Found" --> RuleAllowRes["Decision: Allow"]
    AlwaysAllowStep -- "No Match (nil)" --> ReadOnlyStep["ReadOnlyAutoAllowStep"]
    
    ReadOnlyStep -- "IsReadOnly=true" --> ReadOnlyRes["Decision: Allow"]
    ReadOnlyStep -- "IsReadOnly=false (nil)" --> ModeDefaultStep["ModeDefaultStep (3)"]
    
    ModeDefaultStep --> FinalRes["Decision: Mode-Specific (Allow/Ask)"]

    subgraph "Terminal Decisions"
        DenyRes
        HookRes
        BypassRes
        RuleAllowRes
        ReadOnlyRes
        FinalRes
    end
```
Sources: [internal/permission/outer.go:24-37](), [internal/permission/outer.go:59-63](), [internal/permission/steps.go:33-162]()

## Pipeline Step Details

### 1. DenyRuleStep (Step 1a)
This step checks for explicit global deny rules. It iterates through rules grouped by source priority (e.g., System rules vs. Session rules) [internal/permission/steps.go:37-48](). If a rule with `BehaviorDeny` matches the tool name or a wildcard `*`, the request is immediately denied with `ReasonRule` [internal/permission/steps.go:40-46]().

### 2. ToolCheckPermStep (Step 1c)
This step allows individual tools to provide domain-specific permission logic. It attempts to type-assert the tool instance to a `permPreChecker` interface [internal/permission/steps.go:62-65]().
*   **Interface**: `CheckPermission(ctx context.Context, input json.RawMessage) interface{}`
*   If the tool implements this, the pipeline evaluates the returned behavior (`allow`, `deny`, or `ask`) and maps it to a `Result` with `ReasonHook` [internal/permission/steps.go:70-89]().
*   **Example**: The `Specialists` tool implements this to auto-allow its own execution, as the sub-agents it spawns will be gated by their own pipelines [internal/tool/specialists/specialists.go:72-74]().

### 3. BypassModeStep (Step 2a)
If the engine is configured with `ModeBypass`, this step returns an immediate `Allow` decision with `ReasonBypass` [internal/permission/steps.go:97-101](). This is typically used for internal system agents or trusted administrative contexts.

### 4. AlwaysAllowRuleStep (Step 2b)
Similar to the DenyRuleStep, but checks for explicit `BehaviorAllow` rules [internal/permission/steps.go:107-116](). It honors rule source priority, ensuring that high-priority rules (like system-enforced allows) are evaluated first [internal/permission/steps.go:108]().

### 5. ReadOnlyAutoAllowStep
This step automatically allows any tool call where `IsReadOnly` is true, provided the mode is not `ModeBypass` (which is already handled) [internal/permission/steps.go:121-126](). This facilitates frictionless execution for discovery tools like `FileRead` or `Grep` [README.md:40]().

### 6. ModeDefaultStep (Step 3)
The final fallback step that applies logic based on the session's `Mode`. This step **always** returns a result and never passes through [internal/permission/steps.go:129-162]().

| Mode | Read-Only Behavior | Write/Mutation Behavior |
| :--- | :--- | :--- |
| `ModePlan` | `Allow` | `Ask` (Reason: "plan mode") |
| `ModeAcceptEdits` | `Allow` | `Allow` if tool is file-edit, else `Ask` |
| `ModeDontAsk` | `Allow` | `Allow` (converted to `Deny` in outer wrapper) |
| `ModeAuto` | `Allow` | `Ask` (pending future LLM classification) |
| `ModeDefault` | `Allow` | `Ask` |

Sources: [internal/permission/steps.go:131-162](), [internal/permission/checker.go:43-64]()

## Post-Processing and Outer Wrapper

The `OuterChecker` wraps the `PipelineChecker` to handle transformations that occur after the core pipeline logic [internal/permission/outer.go:75-78]().

### dontAsk Mode Conversion
A critical responsibility of the `OuterChecker` is handling `ModeDontAsk`. While the inner `ModeDefaultStep` might return `Allow` for `ModeDontAsk` [internal/permission/steps.go:146](), the `OuterChecker.postProcess` function converts any `Ask` decision into a `Deny` if the mode is `ModeDontAsk` [internal/permission/outer.go:100-108](). This ensures that if a tool is not explicitly allowed by a rule, the engine fails closed rather than prompting the user.

"Permission Logic: Code Entities to Pipeline Concepts"
```mermaid
classDiagram
    class Checker {
        <<interface>>
        +Check(ctx, toolName, input, isReadOnly) Result
    }
    class PipelineChecker {
        -mode Mode
        -rules []Rule
        -steps []PipelineStep
        +CheckWithTool(ctx, req) Result
    }
    class PipelineStep {
        <<interface>>
        +Check(ctx, req) Result
    }
    class OuterChecker {
        -inner PipelineChecker
        -mode Mode
        +postProcess(result) Result
    }

    Checker <|.. OuterChecker
    Checker <|.. DefaultChecker
    PipelineChecker o-- PipelineStep : contains
    OuterChecker --> PipelineChecker : wraps
    
    PipelineStep <|.. DenyRuleStep
    PipelineStep <|.. ToolCheckPermStep
    PipelineStep <|.. ModeDefaultStep
```
Sources: [internal/permission/outer.go:8-14](), [internal/permission/outer.go:75-78](), [internal/permission/steps.go:8-12](), [internal/permission/checker.go:10-12]()

## Decision Reasons and Codes

The system uses specific reason codes to explain why a permission decision was made, which are surfaced to the user interface via the WebSocket protocol.

*   `ReasonRule`: Decision was driven by an explicit `Rule` (Deny or Allow) [internal/permission/steps.go:43, 111]().
*   `ReasonHook`: Decision was driven by a tool's internal `CheckPermission` logic [internal/permission/steps.go:83-87]().
*   `ReasonBypass`: The system is in `ModeBypass` [internal/permission/steps.go:99]().
*   `ReasonReadOnly`: The tool is marked as read-only and auto-allowed [internal/permission/steps.go:123]().
*   `ReasonMode`: The decision was based on the specific behavior of the active `Mode` (e.g., `ModePlan`) [internal/permission/steps.go:137]().
*   `ReasonDefault`: Fallback decision when no other logic applies [internal/permission/steps.go:160]().

Sources: [internal/permission/steps.go:33-162](), [internal/permission/outer.go:105]()

---

# Page: Inherited Permissions and Session Scopes

# Inherited Permissions and Session Scopes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/l1.go](internal/engine/l1.go)
- [internal/engine/queryloop.go](internal/engine/queryloop.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/tool/specialists/specialists.go](internal/tool/specialists/specialists.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)

</details>



This page details how sub-agents within the `harnessclaw-engine` inherit permissions from their parent sessions. It covers the role of the `InheritedChecker` in enforcing these permissions, the behavior of `PermissionScopeSession` in managing tool access, the granularity provided by `extractCommandIdentity` for shell commands, and the `sessionAllowTools` map. This mechanism ensures that sub-agents operate within the security boundaries established by the user's interaction with the parent agent, preventing unauthorized actions.

## InheritedChecker: Sub-Agent Permission Enforcement

The `InheritedChecker` [internal/permission/inherited.go:9-16]() is a core component responsible for enforcing permissions for sub-agents. When a sub-agent is spawned via `SpawnSync` [internal/engine/subagent.go:49-50](), it inherits a set of approved tools from its parent session. This checker ensures that the sub-agent can only execute tools that were explicitly approved by the parent or are inherently read-only.

The key principles of `InheritedChecker` are:
*   **Read-only tools**: Always allowed [internal/permission/inherited.go:31-32](). This is a fundamental security assumption, as read-only operations generally pose less risk.
*   **Write tools approved by parent**: Allowed [internal/permission/inherited.go:33-37](). If the parent session has already approved a specific write tool, the sub-agent can use it.
*   **Write tools not approved by parent**: Denied [internal/permission/inherited.go:38-39](). Sub-agents cannot prompt the user for new approvals; any unapproved write tool is automatically denied. This prevents sub-agents from escalating privileges without explicit parent consent.

The `NewInheritedChecker` function [internal/permission/inherited.go:19-25]() initializes the checker with a list of `approvedTools`. The `Check` method [internal/permission/inherited.go:30-40]() performs the permission evaluation, returning an `Allow` or `Deny` decision with a corresponding `Reason`. The `Approve` method [internal/permission/inherited.go:43-47]() allows for dynamic approval of tools, which is thread-safe.

```mermaid
classDiagram
    direction LR
    class InheritedChecker {
        -mu sync.RWMutex
        -approved map[string]bool
        +NewInheritedChecker(approvedTools []string) *InheritedChecker
        +Check(ctx context.Context, toolName string, toolInput json.RawMessage, isReadOnly bool) *Result
        +Approve(toolName string)
    }
    class Result {
        +Decision Decision
        +Reason Reason
        +Message string
    }
    class Checker {
        <<interface>>
        +Check(ctx context.Context, toolName string, toolInput json.RawMessage, isReadOnly bool) *Result
    }

    InheritedChecker ..|> Checker : "implements"
    InheritedChecker --> Result : "returns"
```
**Diagram: `InheritedChecker` Class Diagram**

Sources:
*   [internal/permission/inherited.go:9-16]()
*   [internal/permission/inherited.go:19-25]()
*   [internal/permission/inherited.go:30-40]()
*   [internal/permission/inherited.go:31-32]()
*   [internal/permission/inherited.go:33-37]()
*   [internal/permission/inherited.go:38-39]()
*   [internal/permission/inherited.go:43-47]()
*   [internal/engine/subagent.go:49-50]()

## PermissionScopeSession and `sessionAllowTools`

The `QueryEngine` maintains a `sessionAllowTools` map [internal/engine/queryloop.go:123](), which stores tools that have been explicitly approved for use within a specific session (e.g., when a user chooses "allow always in this session"). This map is structured as `session_id -> tool_name -> true`.

When `SpawnSync` [internal/engine/subagent.go:49-50]() is called to create a sub-agent, the engine performs the following data flow:
1.  It retrieves the parent's approved tools from `qe.sessionAllowTools` [internal/engine/subagent.go:217-221]().
2.  It creates a `NewInheritedChecker` using these approved tool names [internal/engine/subagent.go:225]().
3.  This checker is injected into the `ToolExecutor` [internal/engine/executor.go:48-54]() used by the sub-agent.

This ensures that the sub-agent's permissions are a direct subset of, or equal to, the parent's permissions.

```mermaid
sequenceDiagram
    participant "QueryEngine" as QE
    participant "sessionAllowTools" as SAT
    participant "SpawnSync" as SS
    participant "InheritedChecker" as IC
    participant "ToolExecutor" as TE

    QE->>SAT: "Lookup parent_session_id"
    SAT-->>QE: "['FileWrite', 'Bash']"
    QE->>SS: "Initialize sub-agent"
    SS->>IC: "NewInheritedChecker(['FileWrite', 'Bash'])"
    IC-->>SS: "checker instance"
    SS->>TE: "NewToolExecutor(checker)"
    Note over TE: "Sub-agent attempts tool call"
    TE->>IC: "Check('FileWrite', isReadOnly=false)"
    IC-->>TE: "Allow (inherited)"
```
**Diagram: Permission Inheritance Flow in `QueryEngine`**

Sources:
*   [internal/engine/queryloop.go:123]()
*   [internal/engine/subagent.go:49-50]()
*   [internal/engine/subagent.go:217-225]()
*   [internal/engine/executor.go:48-54]()

## `extractCommandIdentity` for Granular Shell Command Permissions

For tools like `Bash` [internal/tool/bash.go](), which execute arbitrary shell commands, a simple tool name approval (`Bash` is allowed) might be too broad. The system utilizes `extractCommandIdentity` (logic typically found within the permission pipeline or tool-specific checkers) to parse the input of a shell command and extract the specific executable being called (e.g., `ls`, `rm`, `git`).

This allows for more granular permission checks. Instead of just checking if `Bash` is allowed, the permission system can evaluate specific command patterns. This level of detail is crucial for security, especially when sub-agents are involved, as it prevents a sub-agent from executing dangerous commands even if the general `Bash` tool is approved.

For example, if a parent session approves `Bash:ls`, the `InheritedChecker` tracks this specific identity. A sub-agent attempting to run `Bash:rm` would then be denied [internal/permission/inherited.go:38-39](), even though `Bash` itself is generally available, because that specific command identity was never authorized in the parent scope.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Delete the temp logs'"]
    end

    subgraph "Code Entity Space"
        TC["types.ToolCall (Name: 'Bash', Input: 'rm -rf /tmp/logs')"]
        TE["engine.ToolExecutor.executeSingle"]
        IC["permission.InheritedChecker.Check"]
        
        UserReq --> TC
        TC --> TE
        TE --> IC
        IC -- "Deny (not in approved map)" --> TE
    end
```
**Diagram: Command Identity Verification**

Sources:
*   [internal/permission/inherited.go:38-39]()
*   [internal/engine/executor.go:142-146]()
*   [pkg/types/event.go:119-120]()

---

# Page: Session and Storage

# Session and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/session/manager.go](internal/engine/session/manager.go)
- [internal/engine/session/persist.go](internal/engine/session/persist.go)
- [internal/engine/session/persist_test.go](internal/engine/session/persist_test.go)
- [internal/engine/session/session.go](internal/engine/session/session.go)
- [internal/storage/memory/memory.go](internal/storage/memory/memory.go)
- [internal/storage/sqlite/sqlite.go](internal/storage/sqlite/sqlite.go)
- [internal/storage/sqlite/sqlite_test.go](internal/storage/sqlite/sqlite_test.go)

</details>



This page provides a high-level overview of how the HarnessClaw engine manages conversation state and persistent data. The system distinguishes between **Sessions**, which track the active conversation history and LLM context, and **Tasks**, which represent structured units of work managed by agents.

## Session Lifecycle and Management

The session system is responsible for maintaining the continuity of conversations across multiple turns. Every interaction with the engine occurs within the context of a `Session` [internal/engine/session/session.go:22-44]().

### Session States
Sessions progress through a lifecycle managed by the `session.Manager` [internal/engine/session/manager.go:24-30]():
*   **Active**: The session is currently in memory and being used by an engine loop [internal/engine/session/session.go:15]().
*   **Idle**: The session has not received updates for a duration exceeding `maxIdle` [internal/engine/session/manager.go:30]().
*   **Archived**: The session has been removed from active memory and persisted to the backend [internal/engine/session/session.go:17]().
*   **Terminated**: The session is closed and marked for eventual deletion [internal/engine/session/session.go:18]().

### The Session Manager
The `Manager` acts as the central coordinator for session operations. It handles `GetOrCreate` logic, which attempts to find a session in memory, failing which it searches the persistent `Store` [internal/engine/session/manager.go:45-88](). 

A critical feature of the manager is the **Debounced Persistence** system. To prevent `SQLITE_BUSY` errors caused by rapid mutations (e.g., during LLM streaming), the manager binds each session to a `persistWorker` [internal/engine/session/persist.go:39-48](). This worker coalesces multiple changes within a `persistDebounce` window (500ms) into a single disk write [internal/engine/session/persist.go:11-16]().

For details on the manager implementation and thread-safety, see [Session Management](#10.1).

---

## Storage Backends

The engine abstracts persistence through the `Store` interface [internal/engine/session/manager.go:17-21](). This allows the system to switch between different storage implementations.

| Backend | Purpose | File Reference |
| :--- | :--- | :--- |
| **SQLite** | Primary production storage. Uses WAL mode and a single-connection pool to ensure write serialization [internal/storage/sqlite/sqlite.go:49-79](). | [internal/storage/sqlite/sqlite.go:22-24]() |
| **In-Memory** | Lightweight store used for unit testing. | [internal/storage/memory/memory.go:14-17]() |

### Code Relationship: Session Persistence
The following diagram illustrates how the `Manager` interacts with the `Store` and the debounced `persistWorker`.

**Session Persistence Flow**
```mermaid
graph TD
    subgraph "Session Logic Space"
        Manager["session.Manager"]
        Sess["session.Session"]
        Worker["session.persistWorker"]
    end

    subgraph "Persistence Space"
        StoreInterface["session.Store (Interface)"]
        SQLStore["sqlite.Store"]
    end

    Manager -- "GetOrCreate" --> Sess
    Manager -- "bindOnChange" --> Worker
    Sess -- "AddMessage()" --> Worker : "notify()"
    Worker -- "coalesces updates" --> Worker
    Worker -- "SaveSession()" --> StoreInterface
    StoreInterface -- "implemented by" --> SQLStore
    
    SQLStore -- "db.Exec(INSERT OR REPLACE)" --> DB[("sqlite.db")]
```
Sources: [internal/engine/session/manager.go:17-42](), [internal/engine/session/persist.go:39-75](), [internal/storage/sqlite/sqlite.go:108-151]()

---

## Task Store

The `TaskStore` is a specialized storage layer for the `Task` model. Unlike session history, which is largely linear, tasks represent structured data used by agents to track progress, ownership, and dependencies.

### Task Lifecycle
Tasks move through three primary statuses: `pending`, `in_progress`, and `completed`. They are isolated by `ScopeID`, allowing multiple independent projects or agent teams to operate within the same engine instance without data leakage.

### Integration with Tools
The Task Store is primarily accessed by:
*   **Task Tools**: `TaskCreate`, `TaskUpdate`, and `TaskList` allow L2/L3 agents to manage their own work queues.
*   **Team Tools**: Used by orchestrators to assign tasks to specific sub-agents.

For details on the Task model and scope-based isolation, see [Task Store](#10.2).

---

## Data Model Overview

The following table maps natural language concepts to the specific code entities used for storage and session tracking.

| Concept | Code Entity | Key Fields |
| :--- | :--- | :--- |
| **Conversation History** | `session.Session` | `ID`, `Messages`, `TotalInputTokens`, `TotalOutputTokens` [internal/engine/session/session.go:22-38]() |
| **Persistence Hook** | `onChange` | Callback function triggered on message mutation [internal/engine/session/session.go:43-51]() |
| **Storage Record** | `sessions` table | `id`, `state`, `messages` (JSON), `metadata` (JSON) [internal/storage/sqlite/sqlite.go:88-99]() |
| **Session Listing** | `session.SessionSummary` | `ID`, `MessageCount`, `UpdatedAt`, `ChannelName` [internal/engine/session/session.go:104-112]() |

**Code Entity Mapping**
```mermaid
classDiagram
    class Session {
        +String ID
        +State State
        +Message[] Messages
        +Int TotalInputTokens
        +SetOnChange(fn)
        +AddMessage(msg)
    }
    class Manager {
        +Map active
        +Map workers
        +Store store
        +GetOrCreate()
        +CleanupIdle()
    }
    class persistWorker {
        +chan dirty
        +loop()
        +flush()
    }
    Manager --> Session : "manages"
    Manager --> persistWorker : "spawns per session"
    persistWorker ..> Session : "reads state"
```
Sources: [internal/engine/session/session.go:22-44](), [internal/engine/session/manager.go:24-31](), [internal/engine/session/persist.go:39-48]()

---

## Configuration

Session behavior is governed by the global configuration:
*   **Idle Cleanup**: `CleanupIdle` uses a `maxIdle` duration to archive inactive sessions [internal/engine/session/manager.go:179-213]().
*   **SQLite Optimization**: The backend uses `PRAGMA journal_mode=WAL` and `busy_timeout=5000` to handle concurrent access [internal/storage/sqlite/sqlite.go:63-67]().
*   **Token Tracking**: Sessions track `TotalInputTokens` and `TotalOutputTokens` for usage monitoring [internal/engine/session/session.go:32-33]().

Sources: [internal/engine/session/manager.go:30-41](), [internal/storage/sqlite/sqlite.go:49-79](), [internal/engine/session/session.go:59-71]()

---

# Page: Session Management

# Session Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/prompter/live.go](internal/engine/prompter/live.go)
- [internal/engine/prompter/prompter.go](internal/engine/prompter/prompter.go)
- [internal/engine/prompter/prompter_test.go](internal/engine/prompter/prompter_test.go)
- [internal/engine/resume/resume.go](internal/engine/resume/resume.go)
- [internal/engine/session/manager.go](internal/engine/session/manager.go)
- [internal/engine/session/persist.go](internal/engine/session/persist.go)
- [internal/engine/session/persist_test.go](internal/engine/session/persist_test.go)
- [internal/engine/session/session.go](internal/engine/session/session.go)
- [internal/engine/wait/wait.go](internal/engine/wait/wait.go)
- [internal/storage/memory/memory.go](internal/storage/memory/memory.go)
- [internal/storage/sqlite/sqlite.go](internal/storage/sqlite/sqlite.go)
- [internal/storage/sqlite/sqlite_test.go](internal/storage/sqlite/sqlite_test.go)
- [internal/storage/sqlite/waits.go](internal/storage/sqlite/waits.go)
- [internal/storage/sqlite/waits_test.go](internal/storage/sqlite/waits_test.go)

</details>



The Session Management subsystem handles the lifecycle, persistence, and thread-safe manipulation of conversation histories. It ensures that interactions between users and agents are preserved across server restarts and provides concurrency controls for the engine's asynchronous operations, specifically preventing I/O bottlenecks during LLM streaming.

## Session Lifecycle and Manager

The `session.Manager` is the central authority for session operations. It maintains a registry of active sessions in memory and coordinates with a persistence backend to load or save data [internal/engine/session/manager.go:24-31]().

### Key Lifecycle Transitions

1.  **Creation/Retrieval**: The `GetOrCreate` method checks the in-memory `active` map. If missing, it attempts to load from the `Store`. If still not found, it initializes a new `Session` with a unique UUID [internal/engine/session/manager.go:45-88]().
2.  **Activation**: When a session is retrieved or created, its state is set to `StateActive` and its `UpdatedAt` timestamp is refreshed [internal/engine/session/manager.go:50-53]().
3.  **Persistence Hook**: Every session is bound to an `onChange` hook via `bindOnChange`. This wires the session to a per-session `persistWorker` [internal/engine/session/manager.go:130-137]().
4.  **Archival**: The `CleanupIdle` function periodically identifies sessions exceeding the `maxIdle` threshold, sets them to `StateArchived`, performs a final flush, and evicts them from memory [internal/engine/session/manager.go:179-213]().

### Session Data Flow and Worker Pattern

To prevent the "SQLITE_BUSY" errors caused by rapid mutations during LLM streaming, the system uses a debounced worker pattern.

**Diagram: Session Retrieval and Debounced Persistence Flow**
```mermaid
sequenceDiagram
    participant C as "Router/Engine"
    participant M as "session.Manager"
    participant W as "session.persistWorker"
    participant S as "session.Session"
    participant DB as "sqlite.Store"

    C->>M: GetOrCreate(sessionID)
    M->>DB: LoadSession(sessionID)
    DB-->>M: return Session
    M->>W: newPersistWorker(s)
    M->>S: SetOnChange(w.notify)
    M-->>C: return *Session

    Note over C,S: LLM starts streaming tokens
    C->>S: AddMessage(msg)
    S->>W: notify() (Non-blocking)
    Note over W: Start 500ms debounce timer
    C->>S: AddMessage(msg_chunk)
    S->>W: notify()
    Note over W: Reset debounce timer
    
    W->>W: timerC fires
    W->>DB: SaveSession(s)
```
**Sources:** [internal/engine/session/manager.go:45-88](), [internal/engine/session/persist.go:28-38](), [internal/engine/session/persist.go:112-167]()

---

## Debounced Persistence (persistWorker)

The `persistWorker` resolves the root cause of database contention by collapsing $N$ mutations within a debounce window into a single disk write [internal/engine/session/persist.go:28-38]().

*   **persistDebounce**: Defaulted to 500ms. Short enough for crash recovery, long enough to coalesce LLM streaming turns [internal/engine/session/persist.go:16]().
*   **Non-blocking Notify**: The `notify()` method uses a 1-capacity channel (`dirty`). If a flush is already pending, subsequent notifications are dropped to avoid blocking the engine's hot path [internal/engine/session/persist.go:70-75]().
*   **Synchronous Flush**: Methods like `PersistSession` or `PersistAll` bypass the timer by sending an acknowledgement channel to `flushNow`, forcing an immediate write and blocking until completion [internal/engine/session/persist.go:80-95]().

**Sources:** [internal/engine/session/persist.go:16-108](), [internal/engine/session/manager.go:97-122]()

---

## Storage Implementations

The engine supports storage backends via the `session.Store` interface [internal/engine/session/manager.go:17-21]().

### SQLite Store (Production)
The `sqlite.Store` is the primary implementation. It is configured for high-concurrency LLM workloads [internal/storage/sqlite/sqlite.go:22-48]().

*   **Concurrency Settings**:
    *   `PRAGMA journal_mode=WAL`: Readers and writers do not block each other [internal/storage/sqlite/sqlite.go:31-33]().
    *   `PRAGMA busy_timeout=5000`: Internal retries for locks up to 5s [internal/storage/sqlite/sqlite.go:34-38]().
    *   `SetMaxOpenConns(1)`: Serializes writes through a Go mutex to prevent `SQLITE_BUSY` at the file level [internal/storage/sqlite/sqlite.go:43-46]().
*   **Persistence**: `SaveSession` performs an `INSERT OR REPLACE` (upsert). It serializes the `Messages` slice and `Metadata` map to JSON strings [internal/storage/sqlite/sqlite.go:109-151]().

### Wait Store (Recovery)
The `sqlite.WaitStore` manages `pending_waits`. This ensures that if a server restarts while an agent is waiting for a user answer (e.g., a permission gate or `AskUserQuestion`), the state can be recovered [internal/storage/sqlite/waits.go:16-18]().

**Sources:** [internal/storage/sqlite/sqlite.go:22-151](), [internal/storage/sqlite/waits.go:13-46]()

---

## Code Entity Mapping

This diagram maps the high-level management logic to the specific Go entities responsible for session durability and thread safety.

**Diagram: Session Entity Mapping**
```mermaid
classDiagram
    class Manager {
        -active: map[string]*Session
        -workers: map[string]*persistWorker
        +GetOrCreate()
        +PersistAll()
        +CleanupIdle()
    }
    
    class Session {
        -mu: sync.RWMutex
        +ID: string
        +Messages: []Message
        +AddMessage()
        +GetMessages()
    }

    class persistWorker {
        -dirty: chan struct
        -flushNow: chan chan struct
        +notify()
        +Flush()
        -loop()
    }

    class Store {
        <<interface>>
        +SaveSession()
        +LoadSession()
    }

    class SQLiteStore {
        -db: *sql.DB
        +SaveSession()
    }

    Manager "1" *-- "many" Session : manages
    Manager "1" *-- "many" persistWorker : owns
    persistWorker "1" --> "1" Session : watches
    persistWorker "1" --> "1" Store : writes to
    Store <|-- SQLiteStore : implements
```
**Sources:** [internal/engine/session/manager.go:24-31](), [internal/engine/session/persist.go:39-48](), [internal/storage/sqlite/sqlite.go:22-24]()

---

## Recovery and Resumption

The `wait.Store` and `prompter.Prompter` provide the "Wait/Resume" primitive. When the engine emits a prompt that requires a user response, it persists a `PendingWait` [internal/engine/prompter/prompter.go:83-96]().

*   **Issue**: Persists the wait to SQLite *before* the wire frame is emitted to the user. This ensures that if the server crashes immediately after sending the prompt, the response can still be processed upon restart [internal/engine/prompter/prompter.go:61-71]().
*   **Deliver**: If the engine goroutine is still alive, `Deliver` sends the answer via an in-memory channel [internal/engine/prompter/live.go:53-65]().
*   **Resume**: If the server restarted, the `TextResumer` synthesizes a new message in the session history to "inject" the user's answer back into the LLM context [internal/engine/resume/resume.go:59-81]().

**Sources:** [internal/engine/prompter/prompter.go:83-96](), [internal/engine/wait/wait.go:53-95](), [internal/engine/resume/resume.go:59-81]()

---

# Page: Task Store

# Task Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/tool/sendmessage/sendmessage.go](internal/tool/sendmessage/sendmessage.go)
- [internal/tool/tasktool/create.go](internal/tool/tasktool/create.go)
- [internal/tool/tasktool/get.go](internal/tool/tasktool/get.go)
- [internal/tool/tasktool/list.go](internal/tool/tasktool/list.go)
- [internal/tool/tasktool/update.go](internal/tool/tasktool/update.go)
- [internal/tool/teamtool/create.go](internal/tool/teamtool/create.go)
- [internal/tool/teamtool/delete.go](internal/tool/teamtool/delete.go)

</details>



The Task Store provides a persistent or ephemeral storage mechanism for units of work, referred to as **Tasks**. It is designed to facilitate collaboration between L1, L2, and L3 agents by maintaining a shared state of work items, their owners, and their dependencies. The system enforces scope-based isolation, ensuring that tasks created within one session or team do not leak into others.

## Task Model

A `Task` represents a discrete unit of work with a defined lifecycle. It includes fields for tracking progress, ownership, and relationship dependencies (blocking/blocked by).

### Task Status Lifecycle
Tasks transition through three primary states (and a logical `deleted` state used in tool interactions):
*   `pending`: The initial state upon creation.
*   `in_progress`: The task is currently being handled by an agent.
*   `completed`: The work is finished.

### Data Structure
The `Task` struct is the central entity:

| Field | Type | Description |
| :--- | :--- | :--- |
| `ID` | `string` | Scope-unique identifier (numeric string). |
| `ScopeID` | `string` | The isolation boundary (e.g., Session ID or Team ID). |
| `Subject` | `string` | Short title of the task. |
| `Description` | `string` | Detailed requirements or context. |
| `Status` | `TaskStatus` | Current lifecycle state. |
| `Owner` | `string` | The agent currently assigned to the task. |
| `Blocks` | `[]string` | List of Task IDs that this task is preventing from starting. |
| `BlockedBy` | `[]string` | List of Task IDs that must be completed before this task starts. |
| `Metadata` | `map[string]any` | Arbitrary key-value store for tool-specific data. |

**Sources:** `Task` definition in `internal/task/task.go:15-28`. Status types in `internal/task/task.go:8-12`.

## TaskStore Interface

The `Store` interface abstracts the underlying persistence layer, allowing the engine to swap between volatile in-memory storage and persistent SQLite storage.

### Interface Definition
```go
type Store interface {
	Create(ctx context.Context, task *Task) (*Task, error)
	Get(ctx context.Context, scopeID, id string) (*Task, error)
	List(ctx context.Context, scopeID string) ([]*Task, error)
	Update(ctx context.Context, scopeID, id string, updates *TaskUpdate) (*Task, error)
	Delete(ctx context.Context, scopeID, id string) error
}
```

### Scope-Based Isolation
All operations in the `TaskStore` require a `scopeID`. This ensures that agents only see tasks relevant to their current execution context. Even when using a single SQLite database, the `PRIMARY KEY` is a composite of `(scope_id, id)`.

**Sources:** `Store` interface in `internal/task/store.go:12-18`. SQLite composite key in `internal/task/sqlite_store.go:59`.

## SQLite Implementation

The `SQLiteStore` provides durable persistence. It uses a custom sequence generator per `scope_id` to provide user-friendly numeric IDs (e.g., "1", "2") rather than UUIDs.

### Initialization and WAL Mode
When `NewSQLiteStore` is called, it ensures the directory exists and initializes the `tasks` table. It explicitly enables **Write-Ahead Logging (WAL)** mode to improve performance for concurrent reads and writes.

### Sequence Management
The store maintains an in-memory map `seq map[string]int` to track the last assigned ID for every scope. Upon startup, it scans the database to find the `MAX(id)` for every `scope_id` to populate this map.

### Task Flow: Natural Language to Code Entities
The following diagram illustrates how a user request to create a task flows into the `SQLiteStore`.

**Task Creation Flow**
```mermaid
sequenceDiagram
    participant U as "User/Agent"
    participant TT as "tasktool.CreateTool"
    participant S as "task.SQLiteStore"
    participant DB as "tasks.db (SQLite)"

    U->>TT: "TaskCreate(subject='Fix Bug')"
    TT->>S: Create(ctx, &Task{Subject: "Fix Bug", ScopeID: "team_A"})
    Note over S: mu.Lock() [sqlite_store.go:89]
    S->>S: Increment seq["team_A"] [sqlite_store.go:95]
    S->>DB: INSERT INTO tasks (id, scope_id, subject...) [sqlite_store.go:105]
    Note over S: mu.Unlock() [sqlite_store.go:90]
    S-->>TT: *Task (ID="1")
    TT-->>U: "Task 1 Created"
```
**Sources:** `NewSQLiteStore` in `internal/task/sqlite_store.go:26-64`. Sequence recovery in `internal/task/sqlite_store.go:66-78`. `Create` implementation in `internal/task/sqlite_store.go:88-118`.

## Memory Implementation

The `MemoryStore` is used for testing and transient sessions. It uses a nested map structure: `map[string]map[string]*Task` where the outer key is the `scopeID` and the inner key is the `taskID`.

### Concurrency
It utilizes a `sync.RWMutex` to allow multiple concurrent readers (`List`, `Get`) while serializing writers (`Create`, `Update`, `Delete`).

### Update Logic
The `Update` method uses a `TaskUpdate` pointer-based pattern. Only non-nil fields in the update request are applied to the stored task. For metadata, passing a `nil` value for a specific key results in the deletion of that key from the task's metadata map.

**Sources:** `MemoryStore` in `internal/task/store.go:20-151`. `Update` logic in `internal/task/store.go:99-131`.

## Data Persistence and Schema

The SQLite schema stores complex Go types (slices and maps) as JSON strings.

### Schema Mapping
| SQLite Column | Go Type | Storage Format |
| :--- | :--- | :--- |
| `blocks` | `[]string` | JSON Array |
| `blocked_by` | `[]string` | JSON Array |
| `metadata` | `map[string]any` | JSON Object |
| `created_at` | `time.Time` | RFC3339Nano String |

### Code Entity Relationship
The following diagram maps the `Task` struct fields to the SQL DDL defined in the codebase.

**Task Entity Mapping**
```mermaid
classDiagram
    class Task {
        +string ID
        +string ScopeID
        +string Subject
        +TaskStatus Status
        +[]string Blocks
        +map[string]any Metadata
    }

    class SQLite_tasks_Table {
        +TEXT id
        +TEXT scope_id
        +TEXT subject
        +TEXT status
        +TEXT blocks (JSON)
        +TEXT metadata (JSON)
    }

    Task --|> SQLite_tasks_Table : "Persisted via scanTask() & Create()"
    note for Task "Defined in internal/task/task.go:15"
    note for SQLite_tasks_Table "DDL in internal/task/sqlite_store.go:46"
```
**Sources:** `Task` struct in `internal/task/task.go:15-28`. Table schema in `internal/task/sqlite_store.go:46-60`. JSON marshaling in `internal/task/sqlite_store.go:101-103`.

## Integration with Tools

The Task Store is primarily accessed via the `tasktool` and `teamtool` packages.

### Task Management Tools
Agents interact with the store through a suite of specialized tools:
*   **`TaskCreate`**: Adds a new task to the store. It automatically assigns the `scopeID` from the tool's configuration `[internal/tool/tasktool/create.go:77]()`.
*   **`TaskUpdate`**: Modifies existing tasks. It handles the logical `deleted` status by calling `store.Delete` `[internal/tool/tasktool/update.go:82-90]()`. It also supports adding blockers (`addBlocks`/`addBlockedBy`) `[internal/tool/tasktool/update.go:97-98]()`.
*   **`TaskList`**: Retrieves all tasks for a scope. It generates a summary that filters out completed tasks from the `blockedBy` list to provide a clear view of current bottlenecks `[internal/tool/tasktool/list.go:61-77]()`.
*   **`TaskGet`**: Retrieves a single task by ID `[internal/tool/tasktool/get.go:65]()`.

### Team Integration
The `teamtool` uses the task store as part of team lifecycle management:
*   **`TeamCreate`**: Initializes a team, which can then serve as a `scopeID` for tasks `[internal/tool/teamtool/create.go:78]()`.
*   **`TeamDelete`**: Cleans up a team and its associated task resources via the `TeamManager` `[internal/tool/teamtool/delete.go:62]()`.

### Messaging and Coordination
While the Task Store tracks *state*, the `SendMessage` tool handles *transient coordination*. Agents can send messages to specific peers or broadcast to a team (`to: "*"`) `[internal/tool/sendmessage/sendmessage.go:121-131]()`. These messages can include structured types like `shutdown_request` or `shutdown_response` to coordinate task termination `[internal/tool/sendmessage/sendmessage.go:102-106]()`.

**Sources:** `tasktool` implementation in `internal/tool/tasktool/` (create.go, update.go, list.go, get.go). `teamtool` implementation in `internal/tool/teamtool/` (create.go, delete.go). `SendMessage` in `internal/tool/sendmessage/sendmessage.go`.

---

# Page: Router and Middleware

# Router and Middleware

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/engine.go](internal/engine/engine.go)
- [internal/router/router.go](internal/router/router.go)
- [internal/router/router_error_test.go](internal/router/router_error_test.go)
- [pkg/types/message.go](pkg/types/message.go)

</details>



The **Router** acts as the central traffic controller for the HarnessClaw Engine. It is responsible for receiving standardized messages from various ingestion sources (Channels), passing them through a series of cross-cutting concerns (Middleware), and dispatching them to the Core Engine for processing.

## High-Level Message Flow

The Router bridges the gap between the asynchronous nature of external communication channels and the internal stateful execution of the `QueryEngine`. It ensures that events generated by the engine are forwarded back to the correct originating channel without blocking the ingestion pipeline.

### Data Flow Diagram: Channel to Engine

The following diagram illustrates how an incoming message travels from a `channel.Channel` through the `router.Router` and into the `engine.Engine`.

```mermaid
graph TD
    subgraph "Channel Space"
        WS["websocket.Conn"] -- "JSON Frame" --> RP["readPump()"]
        RP -- "types.IncomingMessage" --> CH["channel.Channel"]
    end

    subgraph "Router Space (internal/router)"
        CH -- "Handle(ctx, msg)" --> R["router.Router"]
        R -- "handler chain" --> MW["Middleware Chain"]
        MW -- "coreHandler()" --> CHAND["router.coreHandler"]
    end

    subgraph "Engine Space (internal/engine)"
        CHAND -- "ProcessMessage()" --> ENG["engine.Engine"]
        ENG -- "chan types.EngineEvent" --> CHAND
    end

    CHAND -- "go func() Forward" --> CH
    CH -- "SendEvent()" --> WS
```

Sources: [internal/router/router.go:19-24](), [internal/router/router.go:42-44](), [internal/router/router.go:125-135]()

## The Router and Core Handler

The `Router` struct maintains a registry of active channels and a pre-compiled middleware chain [internal/router/router.go:19-24](). When `Handle` is called, the message enters the chain, eventually reaching the `coreHandler`.

### Dispatch Logic
The `coreHandler` [internal/router/router.go:52-138]() differentiates between several primary message types:
1.  **Tool Results**: If `msg.ToolResult` is set, it is routed via `r.engine.SubmitToolResult` [internal/router/router.go:54-56]().
2.  **Permission Responses**: If `msg.PermissionResponse` is set, it is routed via `r.engine.SubmitPermissionResult` [internal/router/router.go:59-61]().
3.  **Plan Responses**: User feedback on proposed plans is routed via `r.engine.SubmitPlanResponse` to unblock the `PlanCoordinator` [internal/router/router.go:67-69]().
4.  **User Messages**: Standard text inputs are converted into a `types.Message` and sent to `r.engine.ProcessMessage` [internal/router/router.go:71-102]().

### Context Overrides
The Router extracts per-turn configuration from the `IncomingMessage` and injects it into the Go `context.Context`:
*   **Coordinator Mode**: Overrides the L2 agent behavior (e.g., forcing "plan" or "react" mode) [internal/router/router.go:83-89]().
*   **Plan Confirmation**: Controls whether the agent must pause for user approval before executing a plan [internal/router/router.go:94-100]().

### Non-Blocking Event Forwarding
A critical design feature of the `coreHandler` is the use of a background goroutine for event forwarding [internal/router/router.go:125-135](). When the engine returns an event channel, the Router spawns a goroutine to drain these events and call `ch.SendEvent`. This prevents the `readPump` of the originating channel from blocking, allowing the system to process mid-query messages like `ToolResult` or `PermissionResponse` while the LLM is still generating a response [internal/router/router.go:48-51]().

Sources: [internal/router/router.go:45-51](), [internal/router/router.go:125-135](), [pkg/types/message.go:47-77]()

## Middleware Chain

The Router uses a functional middleware pattern to wrap the `coreHandler` with additional logic. This allows the system to enforce security and resource constraints before any engine resources are consumed.

| Middleware | Responsibility |
| :--- | :--- |
| **Auth** | Validates session tokens or API keys provided in the `IncomingMessage`. |
| **RateLimit** | Enforces per-user or per-session request quotas to prevent engine exhaustion. |
| **Logging** | Provides structured audit logs of every message entering the system. |

The chain is constructed during router initialization using `middleware.Chain(middlewares...)` [internal/router/router.go:35-36]().

For implementation details on the `middleware.Handler` type and chain composition, see **[Middleware Chain](#11.1)**.

Sources: [internal/router/router.go:27-39]()

## Channel Interface

The `Channel` interface abstracts the transport layer. Whether a message arrives via WebSocket, Feishu (Lark), or a standard REST API, it is normalized into a `types.IncomingMessage` [pkg/types/message.go:47-77]() before hitting the Router.

The Router uses the `ChannelName` field on incoming messages to look up the appropriate return path in its `channels` map [internal/router/router.go:112-118]().

Sources: [internal/router/router.go:21-21](), [internal/router/router.go:112-118]()

## Console API

While the Router handles the primary message-passing loop for agent interactions, the system also provides a standard HTTP API for administrative tasks. This "Console API" (located in `internal/api`) allows for the management of agent definitions, system configuration, and session monitoring.

For details on the HTTP endpoints and AgentService integration, see **[Console API](#11.2)**.

---

# Page: Middleware Chain

# Middleware Chain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/engine.go](internal/engine/engine.go)
- [internal/router/router.go](internal/router/router.go)
- [internal/router/router_coordinator_mode_e2e_test.go](internal/router/router_coordinator_mode_e2e_test.go)
- [pkg/types/message.go](pkg/types/message.go)

</details>



The **Middleware Chain** is a structural pattern within the `router` package that wraps the core message processing logic. It provides a mechanism for cross-cutting concerns—such as authentication, rate limiting, and logging—to be executed in a consistent sequence before a message reaches the `engine`.

## Overview and Handler Types

The middleware system is built on two fundamental types: `Handler` and `Middleware`.

- **`Handler`**: A function signature that defines how an incoming message is processed. It takes a `context.Context` and a `*types.IncomingMessage`.
- **`Middleware`**: A higher-order function that takes a `Handler` and returns a new `Handler`, effectively wrapping it with additional logic.

The `Router` utilizes these types to build a processing pipeline. When the `Router` is initialized via `New`, it accepts a slice of `Middleware` and applies them to the `coreHandler` using the `Chain` function. [internal/router/router.go:27-38]()

### Middleware Composition
The `Chain` function facilitates the nesting of multiple middleware functions. It iterates through the provided middleware slice in reverse order, wrapping each around the next, resulting in an execution order that matches the order of the slice.

### Chain Execution Flow
The following diagram illustrates how an `IncomingMessage` travels through the chain to the `coreHandler`.

**Middleware Execution Pipeline**
```mermaid
sequenceDiagram
    participant C as "Channel (readPump)"
    participant R as "Router.Handle"
    participant M1 as "AuthMiddleware"
    participant M2 as "RateLimitMiddleware"
    participant M3 as "LoggingMiddleware"
    participant CH as "Router.coreHandler"
    participant E as "Engine"

    C->>R: "types.IncomingMessage"
    R->>M1: "Invoke Handler"
    M1->>M2: "Invoke Next"
    M2->>M3: "Invoke Next"
    M3->>CH: "Invoke coreHandler"
    CH->>E: "ProcessMessage / SubmitToolResult"
    E-->>CH: "EngineEvents (<-chan types.EngineEvent)"
    CH-->>M3: "return error/nil"
    M3-->>M2: "return error/nil"
    M2-->>M1: "return error/nil"
    M1-->>R: "return error/nil"
    R-->>C: "result"
```
Sources: [internal/router/router.go:41-43](), [internal/router/router.go:52-138]()

---

## Built-in Middlewares

The engine provides standard middleware implementations to manage request lifecycles.

### 1. Authentication
The authentication middleware ensures that the incoming message contains valid credentials. It extracts the token from the `IncomingMessage` and validates it against the system configuration. If validation fails, the chain is aborted early.

### 2. Rate Limiting
The rate limiting middleware prevents system abuse by limiting the frequency of messages per user or session. It typically returns a rate limit exceeded error if the threshold is reached.

### 3. Logging
The logging middleware provides observability for every request entering the router. It logs the `SessionID`, `ChannelName`, and any errors returned by the subsequent handlers in the chain. [internal/router/router.go:103-109]()

| Middleware | Primary Responsibility |
| :--- | :--- |
| **Auth** | Validates `IncomingMessage` credentials against system config. |
| **RateLimit** | Throttles requests to prevent resource exhaustion. |
| **Logging** | Records request metadata and completion status/errors. |

Sources: [internal/router/router.go:27-38](), [internal/router/router.go:103-109]()

---

## Core Handler and Data Flow

The `coreHandler` is the final destination of the middleware chain within the `Router`. It is responsible for the actual dispatching of data to the `Engine`. [internal/router/router.go:52-52]()

### Routing Logic
The `coreHandler` differentiates between multiple types of incoming data payloads defined in `pkg/types/message.go`:
1.  **Tool Results**: If `msg.ToolResult` is present, it calls `engine.SubmitToolResult`. [internal/router/router.go:54-56]()
2.  **Permission Responses**: If `msg.PermissionResponse` is present, it calls `engine.SubmitPermissionResult`. [internal/router/router.go:59-61]()
3.  **Plan Responses**: If `msg.PlanResponse` is present, it calls `engine.SubmitPlanResponse` to unblock an awaiting `PlanCoordinator`. [internal/router/router.go:67-69]()
4.  **User Messages**: Standard text messages are converted into a `types.Message` with `RoleUser` and passed to `engine.ProcessMessage`. [internal/router/router.go:71-76]()

### Context Overrides
The router extracts control signals from the `IncomingMessage` and injects them into the `context.Context` before calling the engine:
*   **Coordinator Mode**: If `msg.CoordinatorMode` is set (e.g., "plan" or "react"), it is injected via `tool.WithCoordinatorMode`. [internal/router/router.go:83-89]()
*   **Plan Confirmation**: If `msg.PlanConfirmation` is set (e.g., "required"), it is injected via `tool.WithPlanConfirmation`. [internal/router/router.go:94-100]()

### Asynchronous Event Forwarding
To prevent blocking the `readPump` (which must remain available to process `session.interrupt` or `tool.result` while a query is running), the `Router` spawns a background goroutine to forward events from the `<-chan types.EngineEvent` to the originating `Channel`. [internal/router/router.go:125-135]()

**Data Flow: Router to Engine**
```mermaid
graph TD
    subgraph "Router Entity Space (internal/router)"
        R["Router.Handle"]
        CH["Router.coreHandler"]
        MW["Middleware Chain"]
    end

    subgraph "Engine Entity Space (internal/engine)"
        E["Engine (interface)"]
        PM["Engine.ProcessMessage"]
        STR["Engine.SubmitToolResult"]
        SPR["Engine.SubmitPermissionResult"]
        SPR_PLAN["Engine.SubmitPlanResponse"]
    end

    subgraph "Types (pkg/types/message.go)"
        IM["IncomingMessage"]
        TR["ToolResultPayload"]
        PR["PermissionResponse"]
        PLR["PlanResponse"]
    end

    R --> MW
    MW --> CH
    IM -- "contains" --> TR
    IM -- "contains" --> PR
    IM -- "contains" --> PLR

    CH -- "msg.ToolResult != nil" --> STR
    CH -- "msg.PermissionResponse != nil" --> SPR
    CH -- "msg.PlanResponse != nil" --> SPR_PLAN
    CH -- "msg.Text" --> PM
    
    PM -- "returns" --> EC["<-chan types.EngineEvent"]
    
    subgraph "Async Forwarding (internal/router/router.go:125)"
        GF["go func()"]
        CH_INT["channel.Channel"]
    end
    
    EC --> GF
    GF -- "SendEvent()" --> CH_INT
```
Sources: [internal/router/router.go:42-138](), [pkg/types/message.go:47-77](), [internal/engine/engine.go:12-34]()

### Interaction with WebSocket
The wire-level integration is verified by end-to-end tests ensuring that fields like `coordinator_mode` in a JSON payload correctly propagate through the `Router` into the engine's `context`. [internal/router/router_coordinator_mode_e2e_test.go:73-166]()

Sources: [internal/router/router.go:83-100](), [internal/router/router_coordinator_mode_e2e_test.go:119-124]()

---

# Page: Console API

# Console API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/agent/loader_planner_test.go](internal/agent/loader_planner_test.go)
- [internal/agent/sqlite_store.go](internal/agent/sqlite_store.go)
- [internal/agent/store.go](internal/agent/store.go)
- [internal/api/agent_handler.go](internal/api/agent_handler.go)
- [internal/api/response.go](internal/api/response.go)
- [internal/api/server.go](internal/api/server.go)

</details>



The Console API provides a management HTTP interface for administrative operations on the harnessclaw-engine, primarily focusing on the lifecycle of agent definitions. Unlike the WebSocket channel which handles real-time conversation routing, the Console API is a RESTful service used for CRUD operations, bulk importing of agent configurations, and system health monitoring.

## Overview and Implementation

The API is implemented in the `internal/api` package and runs as a separate HTTP server. It leverages the `AgentService` to bridge HTTP requests with the underlying persistent storage and the in-memory `AgentDefinitionRegistry`.

### Data Flow: API to Storage
The following diagram illustrates how a request flows from the HTTP endpoint through the handler and service layers into the persistent SQLite store.

**Console API Data Flow**
```mermaid
graph TD
    subgraph "api.Server"
        A["http.ServeMux"] --> B["api.AgentHandler"]
    end

    subgraph "agent.AgentService"
        B -- "Create/Update/Delete" --> C["AgentService"]
        C -- "Register/Unregister" --> D["AgentDefinitionRegistry (In-Memory)"]
    end

    subgraph "Persistence"
        C -- "SQL Exec" --> F["agent.SQLiteAgentStore"]
        F -- "Write" --> G[("agent_definitions Table")]
    end

    style G stroke-dasharray: 5 5
```
Sources: [internal/api/server.go:21-49](), [internal/api/agent_handler.go:26-34](), [internal/agent/sqlite_store.go:17-80]()

## Standard Response Envelope

All API responses follow a consistent JSON envelope defined by the `Response` struct in `internal/api/response.go`. This ensures that clients can predictably parse success and error states.

| Field | Type | Description |
| :--- | :--- | :--- |
| `code` | string | Machine-readable status code (e.g., "OK", "NOT_FOUND", "CONFLICT"). |
| `message` | string | Optional human-readable error message. |
| `data` | any | The actual payload (object or array). |
| `total` | int | Optional field for pagination, indicating the total count of items. |

Sources: [internal/api/response.go:10-16](), [internal/api/response.go:24-34]()

## Agent Management Endpoints

The `AgentHandler` provides the standard CRUD operations for `AgentDefinition` objects. These definitions control the behavior, tools, and models used by agents when they are spawned by the engine.

### CRUD Operations
The routes are registered in `RegisterRoutes` [internal/api/agent_handler.go:26-34]():

*   `POST /console/v1/agents`: Creates a new agent definition using the `createRequest` payload [internal/api/agent_handler.go:37-52](). It validates that the name is unique before persisting to SQLite [internal/api/agent_handler.go:55-90]().
*   `GET /console/v1/agents`: Lists agents with support for filtering via `AgentFilter`. Query parameters include `agent_type`, `source`, `limit`, and `offset` [internal/api/agent_handler.go:93-118]().
*   `GET /console/v1/agents/{name}`: Retrieves a single definition by its unique name [internal/api/agent_handler.go:121-129]().
*   `PUT /console/v1/agents/{name}`: Updates an existing definition. The `AgentUpdate` struct allows partial updates of fields like `DisplayName`, `SystemPrompt`, or `Tools` [internal/agent/store.go:24-40]().
*   `DELETE /console/v1/agents/{name}`: Deletes the agent definition from the system [internal/api/agent_handler.go:149-156]().

### YAML Import/Export
The API supports synchronizing agent definitions with local filesystem YAML files.

*   **Import (`POST /console/v1/agents/import`)**: Takes a directory path in the `importRequest` and triggers a bulk load of `.yaml` files via the service [internal/api/agent_handler.go:159-184]().
*   **Export (`GET /console/v1/agents/{name}/export`)**: Returns a YAML-formatted representation of the agent definition. The handler manually constructs a YAML-friendly map including `name`, `description`, `agent_type`, and `system_prompt` [internal/api/agent_handler.go:187-230]().

Sources: [internal/api/agent_handler.go:164-184](), [internal/agent/store.go:16-21]()

## AgentService Integration

The `AgentService` is the central coordinator for the Console API. It ensures that any change made via HTTP is reflected across both persistent and runtime domains.

1.  **Persistence**: Data is saved to the `agent_definitions` table in SQLite via `SQLiteAgentStore` [internal/agent/sqlite_store.go:88-136]().
2.  **Runtime Registry**: The in-memory `AgentDefinitionRegistry` is updated so the engine can immediately use the new configuration without a restart.
3.  **Migration Support**: The `SQLiteAgentStore` includes DDL and migration logic to ensure the schema is up-to-date (e.g., adding `triggers` or `personality` columns) [internal/agent/sqlite_store.go:41-78]().

### Service Component Relationships
The diagram below maps the Natural Language concepts to the specific Code Entities used in the implementation.

**Code Entity Mapping: Agent Management**
```mermaid
classDiagram
    class AgentHandler {
        +Create(w, r)
        +Update(w, r)
        +Import(w, r)
        +Export(w, r)
    }
    class AgentService {
        +Create(ctx, def)
        +Update(ctx, name, up)
        +ImportFromYAML(ctx, dir)
    }
    class SQLiteAgentStore {
        +db *sql.DB
        +Create(ctx, def)
        +Update(ctx, name, up)
    }
    class AgentDefinition {
        +Name string
        +SystemPrompt string
        +Tools []string
    }

    AgentHandler --> AgentService : "Calls logic"
    AgentService --> SQLiteAgentStore : "Persists to SQL"
    AgentHandler ..> AgentDefinition : "Marshals JSON/YAML"
```
Sources: [internal/api/agent_handler.go:15-23](), [internal/agent/sqlite_store.go:17-20](), [internal/agent/store.go:7-13]()

## Database Schema

The persistent store uses a SQLite table `agent_definitions` with the following key columns. Complex types like `tools` and `skills` are stored as JSON strings [internal/agent/sqlite_store.go:93-97]().

| Column | Type | Description |
| :--- | :--- | :--- |
| `name` | TEXT | Primary Key. Unique identifier for the agent [internal/agent/sqlite_store.go:42](). |
| `agent_type` | TEXT | Execution mode: `sync` or `async` [internal/agent/sqlite_store.go:46](). |
| `tools` | TEXT | JSON array of tools the agent can use [internal/agent/sqlite_store.go:50](). |
| `is_builtin` | INTEGER | Boolean flag (0/1) for core system agents [internal/agent/sqlite_store.go:59](). |
| `source` | TEXT | Indicates origin: `custom` or `yaml` [internal/agent/sqlite_store.go:58](). |
| `is_deleted` | INTEGER | Soft-delete flag [internal/agent/sqlite_store.go:61](). |

Sources: [internal/agent/sqlite_store.go:41-64](), [internal/agent/sqlite_store.go:118-128]()

---

# Page: CI/CD and Release

# CI/CD and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



This page provides a high-level overview of the automation, build processes, and release strategies used in the `harnessclaw-engine` repository. It covers the local development lifecycle managed via the `Makefile`, the automated cross-platform build pipeline in GitHub Actions, and the specialized End-to-End (E2E) probe pattern used for local verification.

## Build and Development Lifecycle

The engine utilizes a standard `Makefile` to manage the development lifecycle, ensuring consistent build environments and quality checks. The primary build target compiles the core server binary into the `dist/` directory, which is excluded from version control `[.gitignore:19-20]()`.

### Local Build Targets
The `Makefile` defines several critical targets for developers:
*   **`build`**: Compiles the `harnessclaw-engine` binary from `cmd/server` `[Makefile:8-10]()`.
*   **`test` / `test-cover`**: Executes the test suite with race detection enabled `[Makefile:17-18]()`. The coverage target generates an HTML report for visual inspection `[Makefile:21-23]()`.
*   **`lint` / `vuln`**: Runs `golangci-lint` for code quality and `govulncheck` to identify known vulnerabilities in dependencies `[Makefile:26-27, 43-44]()`.

For details on testing procedures and local binary generation, see [Build and Test](#12.1).

### Development vs. Distribution
| Entity | Location | Purpose |
| :--- | :--- | :--- |
| **Main Binary** | `dist/harnessclaw-engine` | The production-ready server. |
| **E2E Probes** | `cmd/*_e2e/` | Local-only tools for testing specific engine behaviors (e.g., L3 sub-agents). |
| **Coverage** | `coverage.html` | Temporary artifact for analyzing test depth. |

**Sources:** `[Makefile:1-45]()`, `[.gitignore:1-32]()`.

---

## Release Automation

The engine uses GitHub Actions to automate the creation of cross-platform releases. The workflow is triggered by version tags (e.g., `v*`) or manual dispatch `[.github/workflows/release.yml:3-8]()`. It produces optimized, stripped binaries for Linux, macOS, and Windows across multiple architectures including `amd64` and `arm64` `[.github/workflows/release.yml:13-40]()`.

### The Release Pipeline
The pipeline consists of two primary stages:
1.  **Cross-Platform Build**: Uses a build matrix to compile the engine. It sets `CGO_ENABLED: "0"` for static linking and uses `-trimpath` and `-ldflags="-s -w"` to minimize binary size and remove sensitive path information `[.github/workflows/release.yml:49-57]()`.
2.  **GitHub Release**: Automatically extracts release notes from the `CHANGELOG.md` for the specific tag and attaches the compiled binaries as release artifacts `[.github/workflows/release.yml:73-94]()`.

For details on versioning rules and the GHA pipeline, see [Release Workflow](#12.2).

### Build Entity Mapping
The following diagram illustrates how the source code in `cmd/` is transformed into release artifacts.

**Source to Artifact Flow**
```mermaid
graph TD
    subgraph "Source_Space"
        ["cmd/server/main.go"]
        ["cmd/*_e2e/"]
    end

    subgraph "Build_Process_(Makefile/GHA)"
        ["go_build_-ldflags='-s_-w'"]
        ["Build_Matrix_(OS/Arch)"]
    end

    subgraph "Distribution_Space_(dist/)"
        ["harnessclaw-engine-linux-amd64"]
        ["harnessclaw-engine-darwin-arm64"]
        ["harnessclaw-engine-windows-amd64.exe"]
        ["Local_E2E_Binaries_(Git_Ignored)"]
    end

    ["cmd/server/main.go"] --> ["go_build_-ldflags='-s_-w'"]
    ["go_build_-ldflags='-s_-w'"] --> ["Build_Matrix_(OS/Arch)"]
    ["Build_Matrix_(OS/Arch)"] --> ["harnessclaw-engine-linux-amd64"]
    ["Build_Matrix_(OS/Arch)"] --> ["harnessclaw-engine-darwin-arm64"]
    ["Build_Matrix_(OS/Arch)"] --> ["harnessclaw-engine-windows-amd64.exe"]
    
    ["cmd/*_e2e/"] -- "Local Only" --> ["Local_E2E_Binaries_(Git_Ignored)"]
```
**Sources:** `[.github/workflows/release.yml:13-64]()`, `[Makefile:8-10]()`, `[.gitignore:9-17]()`.

---

## E2E Probe Pattern

A unique aspect of the `harnessclaw-engine` CI/CD strategy is the use of local-only E2E probes. These are small, specialized command-line tools located in `cmd/` that are used to verify complex engine behaviors like event emission, L3 agent communication, and sub-agent spawning `[.gitignore:9-17]()`.

Unlike the main engine, these probes are:
*   **Excluded from Releases**: They are never bundled in the GitHub Release artifacts.
*   **Git Ignored**: Both the source directories (e.g., `cmd/ask_e2e/`, `cmd/l3_e2e/`) and their compiled counterparts are ignored to keep the repository clean and prevent the accidental commitment of environment-specific test code `[.gitignore:10-17]()`.

### CI/CD Component Relationship
This diagram shows the relationship between the different CI/CD components and their visibility.

**CI/CD Visibility and Scope**
```mermaid
graph LR
    subgraph "Local_Development"
        ["Makefile"]
        ["E2E_Probes_(cmd/*_e2e)"]
        ["golangci-lint"]
    end

    subgraph "GitHub_Actions_(CI)"
        ["go_test_-race"]
        ["govulncheck"]
    end

    subgraph "GitHub_Actions_(CD)"
        ["release.yml"]
        ["v*_Tag_Trigger"]
    end

    subgraph "Public_Release"
        ["dist/_Binaries"]
        ["Changelog_Notes"]
    end

    ["Makefile"] -.-> ["E2E_Probes_(cmd/*_e2e)"]
    ["Makefile"] --> ["go_test_-race"]
    ["v*_Tag_Trigger"] --> ["release.yml"]
    ["release.yml"] --> ["dist/_Binaries"]
    ["release.yml"] --> ["Changelog_Notes"]
```
**Sources:** `[Makefile:1-45]()`, `[.github/workflows/release.yml:1-94]()`, `[.gitignore:9-25]()`.

---

## Child Pages
*   **[Build and Test](#12.1)**: Detailed breakdown of Makefile targets, race detection, coverage reports, and the specific purposes of the `ask_e2e`, `emit_e2e`, `l3_e2e`, and `subagent_e2e` probes.
*   **[Release Workflow](#12.2)**: In-depth look at the `.github/workflows/release.yml` configuration, environment variables for CGO-less builds, and the `release-rules.md` documentation.

---

# Page: Build and Test

# Build and Test

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [Makefile](Makefile)
- [go.mod](go.mod)
- [go.sum](go.sum)

</details>



The `harnessclaw-engine` provides a robust Makefile-driven lifecycle for building, testing, and verifying the system. This page details the automation targets, the testing infrastructure (including race detection and coverage), and the specialized E2E probe pattern used for local validation.

## Makefile Lifecycle

The `Makefile` serves as the primary entry point for all development tasks. It encapsulates Go toolchain commands to ensure consistent builds and quality checks across different environments.

### Build Targets

| Target | Command | Description |
| :--- | :--- | :--- |
| `build` | `go build -o ./dist/harnessclaw-engine ./cmd/server` | Compiles the main server binary into the `dist/` directory. [Makefile:8-10]() |
| `run` | `go run ./cmd/server -config ./configs/config_self.yaml` | Executes the server directly using a local configuration file. [Makefile:13-14]() |
| `clean` | `rm -rf ./dist coverage.out coverage.html` | Removes build artifacts and test reports. [Makefile:39-40]() |
| `tidy` | `go mod tidy` | Synchronizes the `go.mod` and `go.sum` files. [Makefile:35-36]() |

### Verification Targets

| Target | Command | Description |
| :--- | :--- | :--- |
| `test` | `go test ./... -v -race -count=1` | Runs all tests with the Go race detector enabled. [Makefile:17-18]() |
| `test-cover` | `go test ./... -coverprofile=coverage.out` | Generates a coverage profile and exports it to an HTML report. [Makefile:21-23]() |
| `lint` | `golangci-lint run ./...` | Runs the suite of linters configured for the project. [Makefile:26-27]() |
| `vuln` | `govulncheck ./...` | Scans dependencies for known vulnerabilities. [Makefile:43-44]() |

**Sources:** [Makefile:1-45](), [.gitignore:1-25]()

---

## Testing Infrastructure

The codebase utilizes a mix of unit tests and integration tests to verify the `QueryEngine` and its surrounding components.

### Race Detection and Coverage
All tests executed via `make test` or `make test-cover` include the `-race` flag [Makefile:18-22](). This is critical for the `harnessclaw-engine` because it heavily relies on concurrent operations, such as background event forwarding in the `Router` and asynchronous sub-agent execution.

### Integration Testing with Real Providers
The system includes specialized integration tests that can communicate with real LLM providers (e.g., Anthropic via Bifrost). 

Key testing utilities include:
*   **Configuration**: Tests can be configured to use local test data like `testdata/llm.yaml` or `configs/config_self.yaml` which are ignored by version control to protect secrets [Makefile:14](), [.gitignore:41-42]().
*   **Coverage Reporting**: The `test-cover` target utilizes `go tool cover` to generate an interactive `coverage.html` report, allowing developers to visualize untested paths in the engine logic [Makefile:21-23]().

### Component Relationship in Testing
The following diagram illustrates how the build and test lifecycle interacts with the code entities to produce a verified distribution.

**Build and Verify Pipeline**
```mermaid
graph LR
    subgraph "Command Space"
        FMT_CMD["make fmt"]
        LINT_CMD["make lint"]
        VULN_CMD["make vuln"]
        TEST_CMD["make test"]
        BUILD_CMD["make build"]
    end

    subgraph "Code Entity Space"
        GO_FMT["gofmt -s -w"]
        LINT_BIN["golangci-lint"]
        VULN_BIN["govulncheck"]
        GO_TEST["go test -race"]
        GO_BUILD["go build"]
    end

    FMT_CMD --> GO_FMT
    LINT_CMD --> LINT_BIN
    VULN_CMD --> VULN_BIN
    TEST_CMD --> GO_TEST
    BUILD_CMD --> GO_BUILD

    GO_BUILD --> DIST["./dist/harnessclaw-engine"]
```
**Sources:** [Makefile:1-45](), [go.mod:1-13]()

---

## E2E Probe Pattern

The project utilizes a "Probe" pattern for local end-to-end validation. These are specialized binaries located in `cmd/` that are ignored by git to allow developers to write custom, environment-specific test scripts without polluting the main repository.

### Local-Only Binaries
The following directories and binaries are explicitly excluded from version control via `.gitignore` [/.gitignore:9-17]():
*   `ask_e2e`: Used for testing user-interaction tools and client-routed questions.
*   `emit_e2e`: Used for testing the event emission system and WebSocket message mapping.
*   `l3_e2e`: Used for testing Level-3 worker agent logic and task execution.
*   `subagent_e2e`: Used for testing the `SpawnSync` and `SpawnAsync` multi-agent lifecycles.

These probes allow developers to simulate complex multi-agent scenarios or specific tool behaviors (like shell execution or file editing) in a controlled local environment before committing changes.

**Sources:** [.gitignore:9-17]()

---

## Dependency and Vulnerability Management

The project maintains a strict dependency manifest and regularly audits for security vulnerabilities.

### Toolchain and Modules
*   **Go Version**: The project requires Go 1.26.1 or higher [go.mod:3]().
*   **Key Dependencies**:
    *   `github.com/maximhq/bifrost/core`: LLM provider abstraction [go.mod:7]().
    *   `modernc.org/sqlite`: CGO-free SQLite implementation for session storage [go.mod:11]().
    *   `nhooyr.io/websocket`: High-performance WebSocket implementation for the Channel layer [go.mod:12]().
    *   `go.uber.org/zap`: Structured logging used throughout the engine [go.mod:9]().

### Security Auditing
The `make vuln` target uses `govulncheck` to analyze the symbol use of dependencies against the Go vulnerability database [Makefile:43-44](). This ensures that even if a dependency (listed in `go.sum`) has a known CVE, the build system flags whether the `harnessclaw-engine` actually invokes the vulnerable code paths.

**Dependency and Build Structure**
```mermaid
graph TD
    subgraph "Source (cmd/server)"
        MAIN["main.go"]
    end

    subgraph "Internal Packages"
        ENG["internal/engine"]
        PROV["internal/provider"]
        TOOL["internal/tool"]
    end

    subgraph "External Dependencies (go.mod)"
        BIF["bifrost/core"]
        SQL["modernc.org/sqlite"]
        WS["nhooyr.io/websocket"]
    end

    MAIN --> ENG
    ENG --> PROV
    PROV --> BIF
    ENG --> TOOL
    MAIN --> SQL
    MAIN --> WS
```
**Sources:** [go.mod:1-13](), [Makefile:5](), [go.sum:1-56]()

---

# Page: Release Workflow

# Release Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/skill/loader.go](internal/skill/loader.go)

</details>



The **Release Workflow** defines the automated pipeline for building, packaging, and distributing the `harnessclaw-engine`. It integrates GitHub Actions for cross-platform binary generation with a strict versioning and changelog convention to ensure stability and traceability across releases.

## Release Pipeline Overview

The engine uses a GitHub Actions workflow defined in [.github/workflows/release.yml:1-94](). The pipeline is designed to produce statically linked, stripped binaries for multiple operating systems and architectures.

### Trigger Conditions
The workflow is triggered by two events:
1.  **Tag Push**: Pushing a git tag matching the pattern `v*` (e.g., `v1.13.0`) [.github/workflows/release.yml:4-6]().
2.  **Manual Dispatch**: Manual execution via the GitHub Actions UI [.github/workflows/release.yml:7-7]().

### Build Strategy
The `build` job utilizes a matrix strategy to compile the engine for six target platforms [.github/workflows/release.yml:13-40]():

| OS | Architecture | Binary Suffix |
| :--- | :--- | :--- |
| Linux | amd64, arm64 | (none) |
| macOS (Darwin) | amd64, arm64 | (none) |
| Windows | amd64, arm64 | `.exe` |

**Build Configuration:**
*   **CGO_ENABLED=0**: Ensures the binary is statically linked and does not depend on host glibc versions [.github/workflows/release.yml:52-52]().
*   **-trimpath**: Removes local file system paths from the compiled binary for privacy and reproducibility [.github/workflows/release.yml:55-55]().
*   **-ldflags="-s -w"**: Strips the symbol table and debug information to minimize binary size [.github/workflows/release.yml:55-55]().

### Workflow Data Flow

The following diagram illustrates the flow from code commit to a published GitHub Release.

**Release Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Git_Space"
        TAG["git tag vX.Y.Z"] --> PUSH["git push --tags"]
    end

    subgraph "GitHub_Actions_Build_Job"
        PUSH --> CHECKOUT["actions/checkout@v4"]
        CHECKOUT --> GO_INIT["actions/setup-go@v5"]
        GO_INIT --> GO_BUILD["go build ./cmd/server"]
        GO_BUILD --> UPLOAD_ART["actions/upload-artifact@v4"]
    end

    subgraph "GitHub_Actions_Release_Job"
        UPLOAD_ART --> DOWNLOAD_ART["actions/download-artifact@v4"]
        DOWNLOAD_ART --> EXTRACT_CHLOG["awk (Extract CHANGELOG.md section)"]
        EXTRACT_CHLOG --> GH_RELEASE["softprops/action-gh-release@v2"]
    end

    GH_RELEASE --> PUB_ASSETS["Release Binaries"]
    GH_RELEASE --> PUB_NOTES["Release Notes (from CHANGELOG.md)"]
```
Sources: [.github/workflows/release.yml:1-94](), [docs/release-rules.md:65-85]()

## Versioning and Changelog Conventions

The project adheres to a strict set of rules defined in `docs/release-rules.md` to ensure the `CHANGELOG.md` remains the "Single Source of Truth" for release notes.

### Commit Message Standards
Developers must use **Conventional Commits** [docs/release-rules.md:5-17](). This allows automated tools to categorize changes:
*   `feat`: New user-visible capabilities [docs/release-rules.md:9-9]().
*   `fix`: Bug fixes [docs/release-rules.md:10-10]().
*   `chore(release)`: Specifically used for the commit that prepares a new version [docs/release-rules.md:24-24]().
*   **Constraint**: AI-generated `Co-Authored-By` fields are strictly prohibited [docs/release-rules.md:25-25]().

### Automated Changelog Extraction
During the `release` job, the workflow uses `awk` to parse `CHANGELOG.md`. It extracts the specific section corresponding to the current tag version to populate the GitHub Release body [.github/workflows/release.yml:73-81]().

**Logic for Extraction:**
1.  Strip the `v` prefix from the tag (e.g., `v1.13` becomes `1.13`) [.github/workflows/release.yml:77-77]().
2.  Search for the header `## [1.13]` [.github/workflows/release.yml:79-79]().
3.  Capture all text until the next version header `## [` [.github/workflows/release.yml:79-79]().

## Release Verification Logic

While the release workflow handles distribution, the initialization logic in `internal/skill/loader.go` ensures that artifacts like skills are correctly discovered and validated when the released binary is executed.

**System Startup & Skill Loading**
```mermaid
graph TD
    START["main.go: main()"] --> CFG_LOAD["config.Load()"]
    CFG_LOAD --> CFG_VAL["config.Validate()"]
    
    subgraph "Resource_Initialization"
        CFG_VAL --> SKILL_LOAD["skill.Loader.LoadAll()"]
        SKILL_LOAD --> DISC_ENTRIES["discoverSkillEntries(dir)"]
        DISC_ENTRIES --> EVAL_SYM["filepath.EvalSymlinks(entry)"]
        EVAL_SYM --> LOAD_FILE["LoadSkillFile(entry)"]
    end
    
    subgraph "Registry_Integration"
        LOAD_FILE --> REG_CMD["command.Registry.Register()"]
    end

    REG_CMD --> CH_START["channel.Start()"]
```
Sources: [internal/skill/loader.go:42-124](), [internal/skill/loader.go:133-152](), [internal/skill/loader.go:155-237]()

### Skill Loading during Release
The `skill.Loader` is a critical component of the release readiness. It scans configured directories for `SKILL.md` files [internal/skill/loader.go:142-142](), resolving symlinks via `filepath.EvalSymlinks` [internal/skill/loader.go:77-77]() and deduplicating by real path to prevent double-loading in complex deployment environments [internal/skill/loader.go:88-95]().

## Release Check-list
According to the project's maintenance constraints [docs/release-rules.md:87-89]():
1.  **No Changelog, No Release**: A version cannot be published if it lacks corresponding entries in `CHANGELOG.md` [docs/release-rules.md:88-88]().
2.  **Tag Format**: Tags must follow the `vX.Y.Z` semantic versioning format [docs/release-rules.md:70-70]().
3.  **English Primary**: Release notes and changelog entries must be primarily in English [docs/release-rules.md:89-89]().

Sources:
- [.github/workflows/release.yml:1-94]()
- [docs/release-rules.md:1-89]()
- [internal/skill/loader.go:17-124]()
- [docs/protocols/websocket.md:1-15]()

---

# Page: Shared Types and Packages

# Shared Types and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/engine.go](internal/engine/engine.go)
- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/router/router.go](internal/router/router.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)
- [pkg/types/message.go](pkg/types/message.go)

</details>



The `pkg/` directory contains the foundational data structures and utility packages that define the communication contract between the engine, providers, and external channels. By centralizing these types, the system ensures consistent message handling and event propagation across the three-tier agent architecture.

## Overview of pkg/ Layer

The `pkg/` layer is designed to be a "clean" layer with minimal internal dependencies, allowing it to be imported by any subsystem without creating circular references. It defines the core domain entities such as `Message`, `EngineEvent`, and `ArtifactRef`.

### Core Data Entities
*   **Message and Content Blocks**: Define the structure of conversation history and multi-modal content [pkg/types/message.go:38-44]().
*   **Engine Events**: The "fat struct" used to stream updates from the engine to the client [pkg/types/event.go:115-135]().
*   **Tool Structures**: Definitions for `ToolCall` (LLM request) and `ToolResult` (execution output) [pkg/types/tool.go:4-21]().
*   **Contracts**: `ExpectedOutput` and `Deliverable` types that govern task completion and file production [pkg/types/expected_output.go:20-54](); [pkg/types/deliverable.go:5-17]().

### Context and Execution
The `pkg/types/context.go` file provides the `ToolUseContext`, which is a decomposed structure containing `Core`, `File`, `Permission`, and `Agent` sub-contexts [pkg/types/context.go:43-48](). This context is populated by the engine before every tool execution to provide necessary environmental data.

Sources: [pkg/types/message.go:1-44](), [pkg/types/event.go:115-135](), [pkg/types/deliverable.go:1-18](), [pkg/types/context.go:43-48]()

---

## Message and Event Flow

The system uses a unified event bus where the `EngineEvent` serves as the primary vehicle for all state changes, including LLM streaming, tool execution lifecycle, and multi-agent coordination.

### Concept to Code: Messaging
The following diagram bridges the natural language concept of "Conversation" to the specific Go structs used to represent it.

**Conversation Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Conversation History"]
        B["LLM Request"]
        C["Tool Execution"]
    end

    subgraph "Code Entity Space (pkg/types)"
        A --> Message["struct Message"]
        Message --> ContentBlock["struct ContentBlock"]
        B --> ToolCall["struct ToolCall"]
        C --> ToolResult["struct ToolResult"]
    end

    subgraph "Role Enum"
        Message -- "role" --> RoleUser["RoleUser ('user')"]
        Message -- "role" --> RoleAssistant["RoleAssistant ('assistant')"]
        Message -- "role" --> RoleSystem["RoleSystem ('system')"]
    end
```
Sources: [pkg/types/message.go:7-44](), [pkg/types/tool.go:4-21]()

For more details on message schemas and the full list of engine event types, see **[Message and Event Types](#13.1)**.

---

## Artifacts and Task Contracts

Artifacts are pass-by-reference entities that allow agents to handle large data objects without bloating the LLM context window. The `ArtifactRef` is the lightweight wire representation used to inform the client about these objects [pkg/types/artifact_ref.go:16-53]().

### Concept to Code: Task Delivery
This diagram shows how the system bridges the concept of "Task Requirements" to the structured contract types in the code.

**Task Contract Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Req["'I need a CSV report'"]
        Result["'Here is the file'"]
    end

    subgraph "Code Entity Space (pkg/types)"
        Req --> ExpectedOutput["struct ExpectedOutput"]
        Result --> Deliverable["struct Deliverable"]
        Result --> ArtifactRef["struct ArtifactRef"]
    end

    ExpectedOutput -- "validates" --> Deliverable
    Deliverable -- "references" --> ArtifactRef
```
Sources: [pkg/types/expected_output.go:20-54](), [pkg/types/deliverable.go:5-17](), [pkg/types/artifact_ref.go:16-53]()

### Key Contract Fields
| Type | Key Fields | Purpose |
| :--- | :--- | :--- |
| `ExpectedOutput` | `Role`, `Type`, `Schema`, `MinSizeBytes` | Defines what the agent *must* produce [pkg/types/expected_output.go:21-43](). |
| `Deliverable` | `FilePath`, `Language`, `ByteSize` | Metadata for a file actually produced by a tool [pkg/types/deliverable.go:7-13](). |
| `ArtifactRef` | `ArtifactID`, `URI`, `PreviewText` | The wire-format reference sent to the UI [pkg/types/artifact_ref.go:18-46](). |

For details on how these types are used in the sub-agent lifecycle and tool execution, see **[Artifact and Contract Types](#13.2)**.

---

## Shared Utilities

### Event Dispatching and Routing
The `Router` acts as the primary dispatcher, receiving `IncomingMessage` payloads and translating them into engine calls [internal/router/router.go:42-44](). For user messages, the router starts the `QueryEngine.ProcessMessage` loop and forwards the resulting `EngineEvent` stream to the originating channel in a background goroutine [internal/router/router.go:102-135]().

### Tool Execution Logic
The `ToolExecutor` in the engine layer manages the lifecycle of `ToolCall` execution [internal/engine/executor.go:25-45](). It handles:
*   **Intent Signaling**: Emitting `EngineEventAgentIntent` before a tool runs to provide user feedback [internal/engine/executor.go:158-164]().
*   **Batching**: Parallel execution of read-only tools and serial execution of write tools [internal/engine/executor.go:90-139]().
*   **Permission Gating**: Calling `PermissionApprovalFunc` when a tool requires explicit user consent [internal/engine/executor.go:18-20]().

### Sub-Agent Lifecycle
Sub-agents are managed via `SpawnSync`, which creates an ephemeral session and runs a dedicated query loop [internal/engine/subagent.go:49-188](). This process uses `ExpectedOutputs` to enforce task contracts and emits `EngineEventSubAgentStart` and `EngineEventSubAgentEnd` to maintain observability for the parent session [internal/engine/subagent.go:34-48]().

Sources: [internal/router/router.go:42-135](), [internal/engine/executor.go:25-205](), [internal/engine/subagent.go:31-188](), [pkg/types/event.go:49-113]()

---

# Page: Message and Event Types

# Message and Event Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/engine/engine.go](internal/engine/engine.go)
- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/router/router.go](internal/router/router.go)
- [internal/tool/filewrite/filewrite.go](internal/tool/filewrite/filewrite.go)
- [internal/tool/filewrite/filewrite_test.go](internal/tool/filewrite/filewrite_test.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)
- [pkg/types/message.go](pkg/types/message.go)
- [pkg/types/tool.go](pkg/types/tool.go)

</details>



This page documents the core data structures used for messages and events within the `harnessclaw-engine` codebase, primarily focusing on the `pkg/types` package. It details the `Message`, `Role`, `ContentBlock`, `ContentType`, `IncomingMessage`, `ToolCall`, `ToolResult`, `ToolResultPayload`, `EngineEvent`, and `Deliverable` types, explaining their purpose and how they flow through the system.

## Core Message Structures

The `pkg/types` package defines fundamental structures for representing conversational messages and their components.

### Role
The `Role` type [pkg/types/message.go:7-13]() enumerates the possible senders of a message in a conversation.

| Value         | Description                               |
|---------------|-------------------------------------------|
| `RoleUser`      | A message from the end-user.              |
| `RoleAssistant` | A message generated by the AI assistant.  |
| `RoleSystem`    | A message from the system (e.g., instructions). |

Sources: [pkg/types/message.go:7-13]()

### ContentType
The `ContentType` type [pkg/types/message.go:16-24]() specifies the nature of a content block within a message.

| Value               | Description                                     |
|---------------------|-------------------------------------------------|
| `ContentTypeText`     | Plain text content.                             |
| `ContentTypeToolUse`  | An instruction for the LLM to use a tool.       |
| `ContentTypeToolResult` | The result of a tool execution.                 |
| `ContentTypeImage`    | Image content.                                  |
| `ContentTypeFile`     | File content.                                   |

Sources: [pkg/types/message.go:16-24]()

### ContentBlock
A `ContentBlock` [pkg/types/message.go:27-35]() represents a single, typed piece of content within a `Message`. Messages can be composed of multiple content blocks, allowing for rich, multi-modal interactions.

```go
type ContentBlock struct {
	Type       ContentType `json:"type"`
	Text       string      `json:"text,omitempty"`
	ToolUseID  string      `json:"tool_use_id,omitempty"`
	ToolName   string      `json:"tool_name,omitempty"`
	ToolInput  string      `json:"tool_input,omitempty"`  // JSON string
	ToolResult string      `json:"tool_result,omitempty"` // JSON string
	IsError    bool        `json:"is_error,omitempty"`
}
```

- `Type`: The type of content, as defined by `ContentType`.
- `Text`: The textual content, if `Type` is `ContentTypeText`.
- `ToolUseID`: A unique identifier for a tool call, used to link `ContentTypeToolUse` and `ContentTypeToolResult` blocks.
- `ToolName`: The name of the tool being called or whose result is being reported.
- `ToolInput`: The raw JSON input provided to the tool.
- `ToolResult`: The raw JSON output from the tool.
- `IsError`: Indicates if the `ToolResult` represents an error.

Sources: [pkg/types/message.go:27-35]()

### Message
The `Message` struct [pkg/types/message.go:38-44]() encapsulates a complete conversational turn, comprising a `Role`, a list of `ContentBlock`s, a unique `ID`, creation timestamp, and token count.

```go
type Message struct {
	ID        string         `json:"id"`
	Role      Role           `json:"role"`
	Content   []ContentBlock `json:"content"`
	CreatedAt time.Time      `json:"created_at"`
	Tokens    int            `json:"tokens,omitempty"`
}
```

Sources: [pkg/types/message.go:38-44]()

### IncomingMessage
The `IncomingMessage` struct [pkg/types/message.go:47-77]() is the standardized input received from any communication channel (e.g., WebSocket, Feishu, HTTP). It normalizes channel-specific data into a common format for the engine.

```go
type IncomingMessage struct {
	ChannelName string `json:"channel_name"` // e.g. "feishu", "websocket", "http"
	SessionID   string `json:"session_id"`
	UserID      string `json:"user_id"`
	Text        string `json:"text"`
	Content []IncomingContentBlock `json:"content,omitempty"`
	ToolResult *ToolResultPayload `json:"tool_result,omitempty"`
	PermissionResponse *PermissionResponse `json:"permission_response,omitempty"`
	PlanResponse *PlanResponse `json:"plan_response,omitempty"`
	RawPayload map[string]any `json:"raw_payload,omitempty"`
	CoordinatorMode string `json:"coordinator_mode,omitempty"`
	PlanConfirmation string `json:"plan_confirmation,omitempty"`
}
```

- `CoordinatorMode`: Pins the L2 coordinator mode ("react", "plan") for the turn [pkg/types/message.go:66-71]().
- `PlanConfirmation`: Controls if plan-mode runs pause for user review [pkg/types/message.go:72-76]().
- `ToolResult`: Set when the client returns a result from a client-side tool [pkg/types/message.go:55-56]().

Sources: [pkg/types/message.go:47-77]()

## Tool-Related Types

These types are central to how the LLM requests tool execution and how the results are communicated back.

### ToolCall
A `ToolCall` [pkg/types/tool.go:4-8]() represents an instruction from the LLM to invoke a specific tool.

```go
type ToolCall struct {
	ID    string `json:"id"`
	Name  string `json:"name"`
	Input string `json:"input"` // raw JSON
}
```

Sources: [pkg/types/tool.go:4-8]()

### ToolResult
`ToolResult` [pkg/types/tool.go:11-21]() is the structured output returned after a tool has been executed.

```go
type ToolResult struct {
	Content  string         `json:"content"`
	IsError  bool           `json:"is_error"`
	Metadata map[string]any `json:"metadata,omitempty"`
	NewMessages []Message `json:"new_messages,omitempty"`
}
```

- `Metadata`: Carries structured info like `render_hint`, `file_path`, or `artifacts` [internal/engine/executor.go:192-205]().
- `NewMessages`: Injected into the conversation after the tool result (used by `SkillTool`) [pkg/types/tool.go:16-20]().

Sources: [pkg/types/tool.go:11-21](), [internal/engine/executor.go:192-205]()

### ToolResultPayload
`ToolResultPayload` [pkg/types/message.go:94-100]() is used when a client returns the result of a client-side tool execution via an `IncomingMessage`.

Sources: [pkg/types/message.go:94-100]()

## Engine Events

The `EngineEvent` struct is a comprehensive "fat struct" used by the engine to communicate internal state to channels.

### EngineEventType
The `EngineEventType` [pkg/types/event.go:26-113]() enumerates events covering message lifecycle, tools, sub-agents, and orchestration.

| Event Type | Purpose |
|------------|---------|
| `EngineEventAgentIntent` | Progress sentence before tool execution [pkg/types/event.go:49](). |
| `EngineEventToolStart` | Server-side tool execution begins [pkg/types/event.go:31](). |
| `EngineEventSubAgentStart` | Sub-agent session begins [pkg/types/event.go:40](). |
| `EngineEventTraceStarted` | Start of a request boundary [pkg/types/event.go:82](). |
| `EngineEventDeliverable` | Sub-agent wrote a file [pkg/types/event.go:68](). |

Sources: [pkg/types/event.go:26-113]()

### EngineEvent
The `EngineEvent` struct [pkg/types/event.go:116-180]() carries data for any `EngineEventType`.

```go
type EngineEvent struct {
	Type              EngineEventType    `json:"type"`
	Text              string             `json:"text,omitempty"`
	ToolName          string             `json:"tool_name,omitempty"`
	ToolInput         string             `json:"tool_input,omitempty"`
	ToolUseID         string             `json:"tool_use_id,omitempty"`
	ToolResult        *ToolResult        `json:"tool_result,omitempty"`
	PermissionRequest *PermissionRequest `json:"permission_request,omitempty"`
	Usage             *Usage             `json:"usage,omitempty"`
	Intent            string             `json:"intent,omitempty"`
	Artifacts         []ArtifactRef      `json:"artifacts,omitempty"`
    // ... subagent, task, and plan fields ...
}
```

Sources: [pkg/types/event.go:116-180]()

## Deliverable

The `Deliverable` struct [pkg/types/deliverable.go:5-17]() represents a file produced by a sub-agent. It is detected when `FileWrite` is called with `render_hint: "file_info"` [internal/tool/filewrite/filewrite.go:111-117]().

Sources: [pkg/types/deliverable.go:5-17](), [internal/tool/filewrite/filewrite.go:111-117]()

## Data Flow and Event Mapping

### Message Dispatch Flow
This diagram shows how `IncomingMessage` entities flow from a `Channel` through the `Router` to the `Engine`.

```mermaid
graph TD
    subgraph "Channel Space"
        WS["internal/channel/websocket.Channel"]
    end

    subgraph "Routing Space"
        Router["internal/router.Router"]
        Msg["pkg/types.IncomingMessage"]
    end

    subgraph "Engine Space"
        QueryEngine["internal/engine.QueryEngine"]
        Process["ProcessMessage()"]
        SubmitTool["SubmitToolResult()"]
    end

    WS -- "Receive Wire JSON" --> Msg
    Msg -- "Handle(ctx, msg)" --> Router
    Router -- "If msg.ToolResult != nil" --> SubmitTool
    Router -- "Else" --> Process
    Process -- "Returns chan EngineEvent" --> Router
    Router -- "Spawn Goroutine" --> Forward["Forward to Channel"]
    Forward -- "SendEvent()" --> WS
```
Sources: [internal/router/router.go:42-138](), [internal/engine/engine.go:12-34]()

### Tool and Deliverable Flow
This diagram maps the lifecycle of a tool call resulting in a deliverable.

```mermaid
graph TD
    subgraph "Execution Space"
        Executor["internal/engine.ToolExecutor"]
        WriteTool["internal/tool/filewrite.FileWriteTool"]
    end

    subgraph "Type Space"
        TC["pkg/types.ToolCall"]
        TR["pkg/types.ToolResult"]
        EE["pkg/types.EngineEvent"]
        DL["pkg/types.Deliverable"]
    end

    Executor -- "executeSingle(tc)" --> TC
    TC -- "Execute()" --> WriteTool
    WriteTool -- "Returns ToolResult" --> TR
    TR -- "Metadata[render_hint]=file_info" --> DL
    DL -- "Type=EngineEventDeliverable" --> EE
    EE -- "Emit to Out Chan" --> Channel["Channel.SendEvent()"]
```
Sources: [internal/engine/executor.go:142-205](), [internal/tool/filewrite/filewrite.go:82-118](), [pkg/types/event.go:68]()

---

# Page: Artifact and Contract Types

# Artifact and Contract Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pkg/types/artifact_ref.go](pkg/types/artifact_ref.go)
- [pkg/types/expected_output.go](pkg/types/expected_output.go)

</details>



This page documents the data structures and wire formats used to exchange products of work between agents. The system utilizes a pass-by-reference artifact model to prevent context window bloat and enforce strict delivery contracts between parent (L2) and child (L3) agents.

## Artifact Representation

The system distinguishes between the full internal `Artifact` record and the lightweight `ArtifactRef` used for communication.

### ArtifactRef (Wire Shape)

`ArtifactRef` is the lightweight wire representation carried by events and tool results. It allows the UI to render "cards" and allows agents to reference work without loading full content into the LLM context [pkg/types/artifact_ref.go:3-15]().

| Field | Type | Description |
| :--- | :--- | :--- |
| `artifact_id` | `string` | The canonical identifier (e.g., `art_...`). **Required** [pkg/types/artifact_ref.go:17-18](). |
| `name` | `string` | Short human-readable label (e.g., `sales-2024.md`) [pkg/types/artifact_ref.go:20-21](). |
| `type` | `string` | Classification: `structured`, `file`, or `blob` [pkg/types/artifact_ref.go:23-26](). |
| `mime_type` | `string` | Content type (e.g., `text/markdown`) [pkg/types/artifact_ref.go:28-29](). |
| `size_bytes` | `int` | Byte length of the underlying content [pkg/types/artifact_ref.go:31-33](). |
| `description`| `string` | One-line summary of the artifact's purpose [pkg/types/artifact_ref.go:35-36](). |
| `preview_text`| `string` | Truncated text-form preview for metadata views [pkg/types/artifact_ref.go:38-41](). |
| `uri` | `string` | Addressable handle (e.g., `artifact://art_xxx`) [pkg/types/artifact_ref.go:43-46](). |
| `role` | `string` | Binds the artifact to a specific `ExpectedOutput` role [pkg/types/artifact_ref.go:48-52](). |

### Internal Artifact Model

Producers fill what they have; only `ArtifactID` is strictly required. Other fields are optional so producers with only an ID (e.g. when forwarding a foreign artifact) can still emit a usable Ref [pkg/types/artifact_ref.go:13-15]().

**Artifact Types:**
*   **`structured`**: JSON-shaped data with a schema.
*   **`file`**: Text content (Markdown, CSV).
*   **`blob`**: Binary content (PDF, Image).

The `artifact` package owns the canonical Type enum, but `ArtifactRef` uses stringified types to stay import-free [pkg/types/artifact_ref.go:24-26]().

### Natural Language to Code Entity Mapping: Artifacts

The following diagram bridges the conceptual "Artifact" mentioned in prompts to the specific code entities in the engine.

**Artifact Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'The research report'"] -- "Referenced by ID" --> B["art_0123456789abcdef01234567"]
    end

    subgraph "Code Entity Space (pkg/types)"
        B --> H["ArtifactRef struct"]
        H --> I["ArtifactID (string)"]
        H --> J["PreviewText (string)"]
        H --> K["Role (string)"]
        H --> L["Type (string)"]
    end

    subgraph "Wire Space (JSON)"
        H --> M["artifact_id"]
        H --> N["preview_text"]
        H --> O["mime_type"]
    end

    style H stroke-width:2px
```
Sources: [pkg/types/artifact_ref.go:16-53]()

---

## ExpectedOutput Contract Schema

When an L2 agent (e.g., a Specialist or Orchestrator) dispatches a task to an L3 worker, it defines a contract using `ExpectedOutput`. This ensures the L3 knows exactly what to produce and allows the framework to validate results automatically [pkg/types/expected_output.go:5-19]().

### Schema Definition

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `role` | `string` | **Required**. The identifier the L3 must echo (e.g., `comparison_table`) [pkg/types/expected_output.go:21-24](). |
| `type` | `string` | Narrows artifact type (`structured`, `file`, `blob`) [pkg/types/expected_output.go:26-28](). |
| `mime_type` | `string` | Specific format requirement (e.g., `text/csv`) [pkg/types/expected_output.go:30-32](). |
| `schema` | `json.RawMessage` | For `structured` outputs: defines columns or JSON schema fragments [pkg/types/expected_output.go:34-38](). |
| `min_size_bytes`| `int` | Guards against placeholder/empty outputs. Defaults to 1 [pkg/types/expected_output.go:40-43](). |
| `required` | `bool` | If true, `SubmitTaskResult` will fail if this role is missing [pkg/types/expected_output.go:45-48](). |
| `acceptance_criteria` | `string` | Free-text description for semantic quality checks [pkg/types/expected_output.go:50-53](). |

### Contract Validation Flow

The framework enforces these contracts at several milestones:
1.  **M1 (Prompting)**: Injects the contract into the L3's task prompt as an `<expected-outputs>` block [pkg/types/expected_output.go:9-10]().
2.  **M3 (Schema Enforcement)**: Validates the `SubmitTaskResult` tool call has at least `count(required)` items [pkg/types/expected_output.go:11-12]().
3.  **M4 (Artifact Check)**: Validates that each submitted artifact matches the declared `type`, `schema`, `size`, and `role` [pkg/types/expected_output.go:13-14]().
4.  **M6 (Quality Checks)**: Runs static checks like `min_size_bytes` or schema parsing [pkg/types/expected_output.go:15]().

### Natural Language to Code Entity Mapping: Contracts

This diagram shows how a parent agent's intent becomes a hard-enforced code contract.

**Contract Enforcement Mapping**
```mermaid
graph TD
    subgraph "L2 Agent Intent"
        L2["'I need a CSV file with at least 100 bytes'"]
    end

    subgraph "Code Entity Space (pkg/types)"
        L2 --> EO["ExpectedOutput struct"]
        EO --> R["Role: 'data_export'"]
        EO --> T["Type: 'file'"]
        EO --> MS["MinSizeBytes: 100"]
        EO --> REQ["Required: true"]
    end

    subgraph "System Enforcement"
        EO --> M1["Prompt Injection (<expected-outputs>)"]
        EO --> M3["SubmitTaskResult Schema Validation"]
        EO --> M4["Artifact Match Check"]
    end

    style EO stroke-width:2px
```
Sources: [pkg/types/expected_output.go:5-54]()

---

## Event Usage: tool.end and subagent.end

Artifact and contract types are primarily surfaced to the system via `tool.end` (when an artifact is written) and `subagent.end` (when a task completes).

### subagent.end and Deliverables

When a sub-agent finishes, the `subagent.end` event carries the final result of the execution. This result is evaluated against the `ExpectedOutput` array provided at the start of the task. 

Producers are encouraged to declare the smallest set of outputs that captures "what done looks like"—over-declaration can create rejection cascades where an L3 produces equivalent but differently shaped results [pkg/types/expected_output.go:17-19]().

### SubmitTaskResult and Role Binding

The `role` field in `ArtifactRef` binds the produced artifact to a role declared in the task's `ExpectedOutputs`. The L3 agent sets this during `SubmitTaskResult` so the framework can match the delivered artifact against its contract (type, schema, min size) [pkg/types/artifact_ref.go:48-52]().

Sources: [pkg/types/artifact_ref.go:1-53](), [pkg/types/expected_output.go:1-55]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [cmd/server/main.go](cmd/server/main.go)
- [configs/config.yaml](configs/config.yaml)
- [docs/protocols/websocket.md](docs/protocols/websocket.md)
- [docs/release-rules.md](docs/release-rules.md)
- [internal/channel/websocket/channel.go](internal/channel/websocket/channel.go)
- [internal/channel/websocket/channel_test.go](internal/channel/websocket/channel_test.go)
- [internal/config/config.go](internal/config/config.go)
- [internal/engine/executor.go](internal/engine/executor.go)
- [internal/engine/prompt/helpers.go](internal/engine/prompt/helpers.go)
- [internal/engine/prompt/output.go](internal/engine/prompt/output.go)
- [internal/engine/prompt/registry.go](internal/engine/prompt/registry.go)
- [internal/engine/subagent.go](internal/engine/subagent.go)
- [internal/skill/loader.go](internal/skill/loader.go)
- [pkg/types/deliverable.go](pkg/types/deliverable.go)
- [pkg/types/event.go](pkg/types/event.go)

</details>



This glossary defines the technical terms, architectural concepts, and domain-specific jargon used within the `harnessclaw-engine` codebase.

## Core Architectural Tiers

The engine employs a three-tier agent architecture to separate concerns, manage prompt budgets, and enforce security boundaries [CHANGELOG.md:47-48]().

| Term | Tier | Description | Code Entities |
| :--- | :--- | :--- | :--- |
| **Emma** | L1 | The user-facing primary agent. Responsible for high-level reasoning, clarification, and delegation. [CHANGELOG.md:47-47]() | `L1Engine`, `MainAgentProfile` |
| **Specialist** | L2 | Domain-specific coordinators or orchestrators. They manage complex multi-step plans using ReAct or Plan modes. [CHANGELOG.md:9-12]() | `SpecialistsTool`, `OrchestrateTool`, `PlanCoordinator` |
| **Worker** | L3 | Leaf-node executors (e.g., `developer`, `researcher`). They operate in a strict ReAct loop with functional identities and specific output contracts. [CHANGELOG.md:48-50]() | `TierSubAgent`, `runSubAgentDriver` |

### System Architecture Flow
This diagram bridges the system names to the internal code packages and entities.

```mermaid
graph TD
    subgraph "ChannelSpace" [Channel Space (Natural Language / Wire)]
        A["WebSocket/Feishu"] -- "user.message" --> B["internal/router"]
    end

    subgraph "CodeEntitySpace" [Code Entity Space]
        B -- "MiddlewareChain" --> C["internal/engine.QueryEngine"]
        C -- "5-PhaseLoop" --> D["internal/provider.Provider"]
        C -- "ToolInvocation" --> E["internal/tool.Registry"]
        
        subgraph "AgentTiers" [Agent Tiers]
            L1["Emma_L1"] -- "SpawnSync" --> L2["Specialist_L2"]
            L2 -- "Orchestrate" --> L3["Worker_L3"]
        end
        
        C -.-> L1
    end

    subgraph "Persistence" [Persistence]
        F[("SQLite:artifacts.db")]
        G[("SQLite:sessions.db")]
    end

    E --> F
    C --> G
```
Sources: [README.md:9-32](), [cmd/server/main.go:122-155](), [internal/engine/subagent.go:49-51]()

---

## Engine & Execution Terms

### 5-Phase Query Loop
The lifecycle of a single request-response turn within the `QueryEngine`.
1.  **Preprocess**: Context compaction and prompt assembly.
2.  **LLM Call**: Streaming interaction with the provider via Bifrost.
3.  **Error Recovery**: Handling timeouts or model failures with exponential backoff.
4.  **Tool Execution**: Running requested tools (parallel or serial).
5.  **Continuation**: Deciding if the loop needs another turn based on tool results or `max_turns`.
Sources: [README.md:38-38](), [internal/config/config.go:116-120]()

### Context Compaction
The process of summarizing long conversation histories using an LLM to stay within token limits. It is triggered by the `auto_compact_threshold` (default 0.8) [README.md:146-146]().
*   **Code Pointer**: `internal/engine/compact` [cmd/server/main.go:40-40]()

### Nudge / Reject Cap
Safety limits in the L3 `runSubAgentDriver` to prevent infinite loops or repetitive failures.
*   **Nudge Cap**: Max 3 attempts to push an agent to provide a valid tool call if it outputs plain text when a tool is expected [CHANGELOG.md:49-49]().
*   **Reject Cap**: Max 3 attempts to recover from invalid tool inputs before failing the task [CHANGELOG.md:49-49]().

### Coordinator Mode
A per-turn setting that selects between `react` (fast, iterative) and `plan` (structured DAG execution) for L2 Specialists [CHANGELOG.md:9-12]().
*   **Plan Mode**: Emits `plan.proposed` for user review and blocks until `plan.response` is received [CHANGELOG.md:10-10]().

---

## Artifact System Terms

The Artifact system implements a "pass-by-reference" model to prevent context bloat by storing large outputs in SQLite instead of the LLM prompt [CHANGELOG.md:54-55]().

### ArtifactRef
A wire-protocol shape representing metadata about a stored object.
*   **Fields**: `artifact_id`, `name`, `type`, `mime_type`, `size_bytes`, `preview_text`, `uri`, `role` [docs/protocols/websocket.md:8-8]().
*   **Hallucination Defense**: The `ArtifactRead` tool detects UUID-shaped fabrications and instructs the LLM to escalate rather than retry [CHANGELOG.md:72-73]().

### SubmitTaskResult
A tool used by L3 agents to signal task completion. It enforces a "Task Contract" by validating that required artifacts were produced according to the `ExpectedOutputs` schema [CHANGELOG.md:51-51]().
*   **Validation**: Server-side checks for lineage, temporal windows, and `OutputSchema` [CHANGELOG.md:51-51]().
*   **Code Pointer**: `internal/tool/submittool` [cmd/server/main.go:59-59]()

---

## Tool & Skill Terms

### Skill
A "prompt command" defined in `SKILL.md` files using YAML frontmatter. Skills are discovered in directories and transformed into tools [internal/skill/loader.go:155-190]().
*   **Variable Substitution**: Supports `${CLAUDE_SKILL_DIR}` and `${CLAUDE_SESSION_ID}` injection [internal/skill/loader.go:215-225]().

### Permission Modes
The `6-Step Permission Pipeline` determines if a tool can execute based on the session's current mode.
*   **Modes**: `default`, `plan`, `bypass`, `acceptEdits`, `dontAsk` [internal/config/config.go:28-32]().
*   **InheritedChecker**: Logic that allows sub-agents to inherit permissions from their parent session [cmd/server/main.go:45-45]().

### Tool Execution Logic
The following diagram maps the flow from an LLM's `tool_use` request to the actual Go code execution.

```mermaid
sequenceDiagram
    participant LLM as "BifrostProvider"
    participant QE as "QueryEngine"
    participant TP as "ToolPool"
    participant TE as "ToolExecutor"
    participant T as "ConcreteTool(Bash/FileRead)"

    LLM->>QE: StreamEventToolUse
    QE->>TP: GetTool(name)
    QE->>TE: executeSingle(ctx, tool, input)
    TE->>QE: EngineEventAgentIntent
    TE->>T: Execute(ctx, input)
    T-->>TE: ToolResult
    TE-->>QE: EngineEventToolEnd
```
Sources: [pkg/types/event.go:29-49](), [internal/engine/subagent.go:158-164](), [internal/config/config.go:167-173]()

---

## Communication & Observability

### Emit System
A structured lifecycle event protocol (v1.11+) used to track the execution tree. Events carry `envelope`, `display`, and `metrics` metadata [CHANGELOG.md:11-11]().
*   **Trace**: A single user-request round [pkg/types/event.go:82-84]().
*   **Plan/Step**: Lifecycle events for orchestration (`plan.created`, `step.dispatched`, etc.) [pkg/types/event.go:89-107]().

### Agent Intent
A mandatory field in tool schemas (`intent`) that forces the model to describe what it is doing *before* the tool runs, providing real-time progress sentences to the user [docs/protocols/websocket.md:9-9]().
*   **Event**: `EngineEventAgentIntent` [pkg/types/event.go:49-49]().

### Render Hint
A metadata field in `ToolResult` that tells the UI how to display output (e.g., `artifact`, `artifact_view`, `task_submission`) [docs/protocols/websocket.md:8-8]().
Sources: [docs/protocols/websocket.md:12-12](), [pkg/types/event.go:116-129]()