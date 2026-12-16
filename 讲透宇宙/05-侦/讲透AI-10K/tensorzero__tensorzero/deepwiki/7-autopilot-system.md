<!-- source: DeepWiki mcp.deepwiki.com · repo tensorzero/tensorzero · page 7 Autopilot System · fetched 2026-11-19 -->

# Autopilot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/autopilot-client/src/client.rs](crates/autopilot-client/src/client.rs)
- [crates/autopilot-client/src/types/mod.rs](crates/autopilot-client/src/types/mod.rs)
- [crates/autopilot-tools/src/lib.rs](crates/autopilot-tools/src/lib.rs)
- [crates/autopilot-tools/src/visitor.rs](crates/autopilot-tools/src/visitor.rs)
- [crates/autopilot-tools/tests/launch_optimization_workflow_tool.rs](crates/autopilot-tools/tests/launch_optimization_workflow_tool.rs)
- [crates/autopilot-worker/src/worker.rs](crates/autopilot-worker/src/worker.rs)
- [crates/durable-tools/README.md](crates/durable-tools/README.md)
- [crates/durable-tools/src/executor.rs](crates/durable-tools/src/executor.rs)
- [crates/tensorzero-core/src/endpoints/internal/autopilot.rs](crates/tensorzero-core/src/endpoints/internal/autopilot.rs)
- [crates/tensorzero-node/lib/bindings/AutopilotStatus.ts](crates/tensorzero-node/lib/bindings/AutopilotStatus.ts)
- [crates/tensorzero-node/lib/bindings/SessionStatusDetail.ts](crates/tensorzero-node/lib/bindings/SessionStatusDetail.ts)
- [crates/tensorzero-node/lib/bindings/ToolCallAuthorizationStatus.ts](crates/tensorzero-node/lib/bindings/ToolCallAuthorizationStatus.ts)
- [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts](crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts)

</details>



The Autopilot System is TensorZero's durable workflow execution engine designed for autonomous LLM-driven operations. It provides fault-tolerant task execution with checkpointing, recovery, and a rich set of built-in tools for inference, data management, optimization, and evaluation.

This document covers the autopilot architecture, tool system, durable execution model, and API. For information about the gateway that hosts the autopilot worker, see [Gateway Service](#3). For client SDK usage, see [Client Libraries](#6).

## Architecture Overview

The Autopilot System consists of components that work together to provide durable, autonomous workflow execution, bridging the gap between high-level agent logic and low-level platform operations.

```mermaid
graph TB
    subgraph "Client Layer"
        APClient["autopilot-client<br/>Sessions & Events API"]
    end

    subgraph "Tool Framework"
        DurableTools["durable-tools<br/>Tool Traits & Context"]
        DurableSpawn["durable-tools-spawn<br/>Task Spawning"]
        APTools["autopilot-tools<br/>50+ Built-in Tools"]
    end

    subgraph "Worker Runtime"
        APWorker["autopilot-worker<br/>Tool Execution"]
        Wrapper["ClientToolWrapper<br/>Result Publishing"]
        ToolExecutor["ToolExecutor<br/>Registration & Dispatch"]
    end

    subgraph "Durable Execution"
        DurableQueue["PostgreSQL-backed Queue"]
        Checkpoint["Checkpointing<br/>State Persistence"]
        Recovery["Fault Recovery<br/>Resume from Checkpoint"]
    end

    subgraph "Data Layer"
        Postgres[(PostgreSQL<br/>Task Queue & State)]
        ClickHouse[(ClickHouse<br/>Event History)]
    end

    subgraph "Integration"
        Gateway["Gateway App State<br/>Config & Clients"]
        TZClient["TensorZero Client<br/>Inference & Data Ops"]
    end

    APClient --> APWorker
    APTools --> DurableTools
    DurableTools --> DurableSpawn

    APWorker --> Wrapper
    APWorker --> ToolExecutor
    Wrapper --> APTools
    ToolExecutor --> DurableQueue

    DurableQueue --> Postgres
    DurableQueue --> Checkpoint
    Checkpoint --> Recovery

    ToolExecutor --> TZClient
    TZClient --> Gateway
    APClient --> ClickHouse
```

**Sources**: [crates/autopilot-client/src/client.rs:1-36](), [crates/autopilot-tools/src/lib.rs:1-45](), [crates/autopilot-worker/src/worker.rs:1-50]()

### Component Roles

| Component | Purpose | Key Types |
|-----------|---------|-----------|
| **autopilot-client** | HTTP client for sessions/events API | `AutopilotClient`, `GatewayEvent`, `AutopilotStatus` |
| **autopilot-tools** | Built-in tool definitions | `InferenceTool`, `FeedbackTool`, `ToolVisitor` |
| **autopilot-worker** | Tool execution with result publishing | `ClientTaskToolWrapper`, `ClientSimpleToolWrapper` |
| **durable-tools** | Tool framework and executor | `ToolMetadata`, `ToolExecutor`, `ToolContext` |

**Sources**: [crates/autopilot-client/src/client.rs:55-69](), [crates/autopilot-client/src/types/mod.rs:109-114](), [crates/autopilot-tools/src/lib.rs:46-72]()

## Durable Execution Engine

The durable execution engine provides fault-tolerant task execution with checkpointing and recovery. It ensures that long-running agent workflows can survive worker crashes or network interruptions.

For details, see [Durable Execution Engine](#7.1).

### Key Execution Traits
- **SimpleTool**: Synchronous, idempotent operations (e.g., fetching a config).
- **TaskTool**: Durable, long-running workflows that can be checkpointed and resumed.
- **ToolContext**: Provides tools with access to the database, TensorZero client, and the ability to spawn sub-tasks.

**Sources**: [crates/autopilot-tools/src/lib.rs:113-169](), [crates/durable-tools/src/executor.rs:12-15]()

## Tool System and Registry

The Autopilot includes 50+ built-in tools that allow an LLM agent to manage the entire TensorZero platform, from running evaluations to launching fine-tuning jobs.

For details, see [Tool System and Registry](#7.2).

### Built-in Tool Catalog (Selection)
- **Inference & Feedback**: `InferenceTool`, `FeedbackTool`, `GetFeedbackByVariantTool`.
- **Data Ops**: `CreateDatapointsTool`, `ListDatasetsTool`, `UploadDatasetTool`.
- **Optimization**: `LaunchOptimizationWorkflowTool`, `RunEvaluationTool`, `GepaTool`.
- **Platform**: `GetConfigTool`, `WriteConfigTool`, `ListInferencesTool`.

**Sources**: [crates/autopilot-tools/src/lib.rs:14-28](), [crates/autopilot-tools/src/lib.rs:78-104]()

## Sessions and Events API

The Autopilot API provides a conversation-based interface using sessions and events. This allows users or other agents to interact with the Autopilot, monitor its progress, and authorize sensitive tool calls.

For details, see [Sessions and Events API](#7.3).

### Session Status Lifecycle
The system tracks the state of an agent's progress through `AutopilotStatus`:

```mermaid
stateDiagram-v2
    [*] --> "Idle" : Session Created
    "Idle" --> "ServerSideProcessing" : User Message Received
    "ServerSideProcessing" --> "WaitingForToolCallAuthorization" : Sensitive Tool Triggered
    "WaitingForToolCallAuthorization" --> "ServerSideProcessing" : Approved
    "ServerSideProcessing" --> "WaitingForToolExecution" : Running Durable Task
    "WaitingForToolExecution" --> "ServerSideProcessing" : Task Finished
    "ServerSideProcessing" --> "Idle" : Final Response Sent
    "ServerSideProcessing" --> "Failed" : Error Occurred
```

**Sources**: [crates/autopilot-client/src/types/mod.rs:130-143](), [crates/tensorzero-node/lib/bindings/AutopilotStatus.ts:6-15]()

### Event Streaming and Authorization
- **SSE Stream**: The UI consumes events via Server-Sent Events (SSE) for real-time updates.
- **Manual Authorization**: Certain tools (e.g., `delete_datapoints`) are not whitelisted and require manual approval via the `Approve` button in the UI. The `ToolCallDecisionSource` enum indicates how a tool call was authorized [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts:3-7]().
- **Yolo Mode**: A toggle that allows automatic approval of all tool calls for faster iteration.

**Sources**: [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:12-15](), [crates/autopilot-client/src/types/mod.rs:200-203](), [crates/tensorzero-node/lib/bindings/ToolCallDecisionSource.ts:3-7]()

## UI Integration

The TensorZero UI provides a specialized interface for interacting with Autopilot sessions, featuring an event stream that visualizes tool calls, results, and LLM thoughts.

```mermaid
graph TD
    subgraph "React UI Entities"
        SessionRoute["/autopilot/sessions/$session_id"]
        EventStream["EventStream.tsx"]
        ChatInput["ChatInput.tsx"]
        ToolCard["PendingToolCallCard.tsx"]
    end

    subgraph "Autopilot API (Rust)"
        ListEvents["GET /autopilot/sessions/{session_id}/events"]
        StreamEvents["GET /autopilot/sessions/{session_id}/events/stream"]
        CreateEvent["POST /autopilot/sessions/{session_id}/events"]
        Authorize["POST /autopilot/sessions/{session_id}/tool_calls/approve_all"]
    end

    SessionRoute --> ListEvents
    SessionRoute --> EventStream
    EventStream --> ToolCard
    ChatInput --> CreateEvent
    ToolCard --> Authorize
    SessionRoute --> StreamEvents
```

**Sources**: [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:159-198](), [crates/autopilot-client/src/client.rs:269-274](), [crates/autopilot-client/src/client.rs:300-305]()

### Interaction Components
- **EventStream**: Renders the history of the session, including `ToolResult` and `UserMessage` blocks.
- **ChatInput**: Handles user message submission with idempotency support via `previous_user_message_event_id`.
- **PendingToolCallCard**: Displays tools awaiting authorization, showing arguments and providing `Approve`/`Reject` buttons.

**Sources**: [crates/autopilot-client/src/types/mod.rs:38-48](), [crates/autopilot-client/src/types/mod.rs:191-203](), [crates/tensorzero-core/src/endpoints/internal/autopilot.rs:46-54]()

---

