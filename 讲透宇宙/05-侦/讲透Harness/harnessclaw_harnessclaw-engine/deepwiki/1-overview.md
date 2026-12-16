<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 1 Overview · fetched 2026-11-13 -->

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

