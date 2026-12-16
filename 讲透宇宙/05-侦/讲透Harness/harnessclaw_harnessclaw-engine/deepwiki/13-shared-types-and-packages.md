<!-- source: DeepWiki mcp.deepwiki.com · repo harnessclaw/harnessclaw-engine · page 13 Shared Types and Packages · fetched 2026-11-13 -->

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

