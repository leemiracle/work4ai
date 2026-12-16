<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 2 Core Engine · fetched 2026-11-13 -->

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

