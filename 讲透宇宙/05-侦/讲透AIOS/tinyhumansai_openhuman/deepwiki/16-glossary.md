<!-- source: DeepWiki mcp.deepwiki.com · repo tinyhumansai/openhuman · page 16 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-full.yml](.github/workflows/ci-full.yml)
- [.github/workflows/ci-lite.yml](.github/workflows/ci-lite.yml)
- [.github/workflows/e2e-reusable.yml](.github/workflows/e2e-reusable.yml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [app/package.json](app/package.json)
- [crates/openhuman-core/src/channels/controllers/README.md](crates/openhuman-core/src/channels/controllers/README.md)
- [crates/openhuman-core/src/channels/tests/mod.rs](crates/openhuman-core/src/channels/tests/mod.rs)
- [crates/openhuman-core/src/config/ops/README.md](crates/openhuman-core/src/config/ops/README.md)
- [crates/openhuman-core/src/config/schema/modules.rs](crates/openhuman-core/src/config/schema/modules.rs)
- [crates/openhuman-core/src/cron/README.md](crates/openhuman-core/src/cron/README.md)
- [crates/openhuman-core/src/inference/local/mod.rs](crates/openhuman-core/src/inference/local/mod.rs)
- [crates/openhuman-core/src/integrations/task_sources/README.md](crates/openhuman-core/src/integrations/task_sources/README.md)
- [crates/openhuman-core/src/mcp/audit/README.md](crates/openhuman-core/src/mcp/audit/README.md)
- [crates/openhuman-core/src/mcp/server/README.md](crates/openhuman-core/src/mcp/server/README.md)
- [crates/openhuman-core/src/memory/agent/README.md](crates/openhuman-core/src/memory/agent/README.md)
- [crates/openhuman-core/src/memory/conversations/README.md](crates/openhuman-core/src/memory/conversations/README.md)
- [crates/openhuman-core/src/memory/read_rpc/README.md](crates/openhuman-core/src/memory/read_rpc/README.md)
- [crates/openhuman-core/src/memory/read_rpc/mod.rs](crates/openhuman-core/src/memory/read_rpc/mod.rs)
- [crates/openhuman-core/src/modules/README.md](crates/openhuman-core/src/modules/README.md)
- [crates/openhuman-core/src/platform/service/README.md](crates/openhuman-core/src/platform/service/README.md)
- [crates/openhuman-core/src/runtime/client/mod.rs](crates/openhuman-core/src/runtime/client/mod.rs)
- [crates/openhuman-core/src/runtime/javascript/README.md](crates/openhuman-core/src/runtime/javascript/README.md)
- [crates/openhuman-core/src/runtime/node/README.md](crates/openhuman-core/src/runtime/node/README.md)
- [crates/openhuman-core/src/security/policy/README.md](crates/openhuman-core/src/security/policy/README.md)
- [crates/openhuman-core/src/security/policy/mod.rs](crates/openhuman-core/src/security/policy/mod.rs)
- [crates/openhuman-core/src/web3/README.md](crates/openhuman-core/src/web3/README.md)
- [crates/openhuman-core/src/web3/wallet/README.md](crates/openhuman-core/src/web3/wallet/README.md)
- [crates/openhuman-core/src/web_chat/schemas.rs](crates/openhuman-core/src/web_chat/schemas.rs)
- [crates/openhuman-core/src/web_chat/session.rs](crates/openhuman-core/src/web_chat/session.rs)
- [docs/README.de.md](docs/README.de.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko.md](docs/README.ko.md)
- [docs/README.ur-pk.md](docs/README.ur-pk.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)
- [package.json](package.json)
- [scripts/kernel-floor.limits](scripts/kernel-floor.limits)
- [tests/README.md](tests/README.md)

</details>



This page provides comprehensive definitions for OpenHuman's codebase-specific terms, jargon, architectural components, abbreviations, and domain-specific concepts. It bridges product-level ideas with their technical implementations in Rust and TypeScript, facilitating precise understanding and efficient navigation of the project.

---

## Core Architectural and Runtime Terms

### Memory Tree
The Memory Tree is a hierarchical data structure that organizes the user's persistent knowledge in a Markdown format, stored locally in an SQLite-backed store. It supports source trees (each representing a data source), global recaps, and topical clustering to facilitate efficient retrieval and summarization.

- **Implementation**: Located primarily in `src/openhuman/memory/tree/store.rs`. `MemoryTree` manages node insertion, sealing, flushing, and scoring.
- **Data Flow**: Data chunks are ingested from diverse sources, passed through the ingest pipeline, and appended to appropriate Memory Tree nodes.
- **Key Functions/Classes**: 
  - `MemoryTree` struct: orchestrates tree operations.
  - `MemTreeStore`: SQLite-backed persistence.
  - `seal()` and `flush()` methods manage finalized data commits [src/openhuman/memory/tree/store.rs:1-70]().

### TokenJuice
TokenJuice is a token compression and compaction library for shrinking verbose tool output before feeding it into the model context window. It ensures that output information is preserved while reducing token usage by up to 80%, enabling larger effective context sizes.

- **Implementation**: Wrapped around the vendored `tinyjuice` module in `vendor/tinyjuice`.
- **Integration**: Used in the Agent Harness to microcompact verbose tool outputs post-execution and pre-token window injection.
- **Key Components**: 
  - `tinyjuice_bus` defines wire contracts.
  - The native module is dynamically loaded via `tinybus` and invoked during turn execution for output compaction.
- **Related Files**: `src/openhuman/agent/harness/session/turn/core.rs` integrating TokenJuice calls with tool execution [src/openhuman/agent/harness/session/turn/core.rs:60-90](), [src/openhuman/agent/harness/session/turn/core.rs:130-160]().

### tinybus Module ABI
The `tinybus` is a vendor-provided ABI (Application Binary Interface) that defines how native modules are loaded and interacted with within OpenHuman. This includes memory modules, token compression (`tinyjuice`), etc.

- **Details**: It enforces strict directory ancestry validation for the loaded modules, safe calls into Rust through FFI, message dispatching, and versioning.
- **Implementation**: Mirrored in `vendor/tinybus/crates/tinybus` and loaded dynamically at runtime by the `ModuleHost`.
- **Key Concepts**:
  - `ModuleHost` type manages lifecycle and dispatch.
  - Modules are checksum-pinned and platform-specific.
- **Relevant Implementation**: Module host lifecycle in `src/openhuman-core/src/modules/registry.rs` and dynamic loading in `src/openhuman-core/src/modules/registry.rs` [src/openhuman-core/src/modules/registry.rs:50-150]().

### Medulla
Medulla is the multi-agent orchestration backend in OpenHuman. It enables splitting core agent responsibilities between a central client and distributed worker agents for scale and parallelism.

- **Client-Worker Model**: The Medulla client communicates over HTTP and SSE endpoints, managing work assignment, verification, and event consumption.
- **WorkerContract**: Defines how workers fetch tasks, report evidence, and interact with shared stores.
- **Implementation**: Located in `crates/openhuman-core/src/medulla/`.
- **Communication**: Uses SSE for events and Socket.IO for bi-directional communication.
- **Code Reference**: Client code in `medulla/client.rs`, worker contracts in `medulla/worker.rs`, and event streaming in the platform socket layer [src/openhuman-core/src/medulla/client.rs:1-80](), [src/openhuman-core/src/medulla/worker.rs:1-70]().

### Harness (Agent Harness)
The harness is the core runtime executor of agent turns. It manages session state, transcripts, system prompts, provider routing, and tool invocation for each turn cycle. It supports checkpointing and restartability.

- **Turn Execution**: In `agent/harness/session/turn/core.rs`, it resumes a transcript, injects context, executes tools, and commits results.
- **Checkpointing**: Saves step-by-step transcripts in JSONL, enabling replay and stable rebuilds.
- **Key Functions**: `Agent::turn()`, `execute_tool_call()`.
- **Steering and Results**: Supports sub-agent delegation and failure cause reporting.
- **Code Reference**: [src/openhuman/agent/harness/session/turn/core.rs:50-160]().

### RpcOutcome
A Rust result type used in JSON-RPC method handling that unifies success and error response formats.

- **Purpose**: Wraps JSON-RPC call results including data and structured error kinds.
- **Error Classification**: Classifies errors like `auth_expired`, `budget_exceeded`, and others for proper UI treatment.
- **Usage**: Returned by all controller methods in the `RegisteredController` trait.
- **Implementation**: Core RPC result and error handling in `src/core/jsonrpc.rs`.
- **Code Reference**: [src/core/jsonrpc.rs:39-110]().

### DomainGroup
DomainGroups are logical sets of business-domain modules grouped under the workspace runtime.

- **Purpose**: Organize related domain handlers and services, grouping functionality like memory, inference, tools.
- **Runtime Composition**: Domains are added into a `DomainSet` which the `CoreBuilder` uses to build the runtime.
- **Implementation**: See domain registrations in `src/openhuman-core/src/all.rs`.
- **Effect**: Enables modular expansion with clear boundaries.
- **Code Reference**: [src/openhuman-core/src/all.rs:10-60]().

### LoadPolicy
Defines how modules or assets are loaded during runtime initialization.

- **Values**: Examples include Eager, Lazy, OnDemand.
- **Application**: Modules are loaded eagerly or lazily depending on policy; affects startup time and memory use.
- **Implementation**: Encoded in `src/openhuman-core/src/modules/registry.rs` and `ModuleHost` initialization.
- **Code Reference**: [src/openhuman-core/src/modules/registry.rs:80-120]().

### ProviderRef
A reference to an inference or integration provider.

- **Purpose**: Uniquely identifies external or local runtime providers that supply LLM or embedding services.
- **Usage**: Used for routing workloads, provider authentication, and selection in inference domain.
- **Implementation**: Defined in the `inference` domain; overloads operator traits for equality checks.
- **Code Reference**: [src/openhuman-core/src/inference/provider.rs:20-50]().

### Workloads
Workloads categorize inference requests by task type, e.g., chat, reasoning, coding, vision.

- **Purpose**: To route requests to suitable inference providers based on capability and policy.
- **Implementation**: Enumerated types in the inference domain; providers declare supported workloads.
- **Routing Logic**: Present in `router` wrappers and load balancers.
- **Code Reference**: [src/openhuman-core/src/inference/router.rs:40-80]().

### Approval Gate
An authorization layer requiring human approval for certain agent actions or outgoing commands.

- **Functionality**: Pending approvals are stored and surfaced via RPC to the UI; they expire if not resolved in time.
- **Integration**: The `ApprovalGate` struct intercepts actions in the harness and rejects or queues them.
- **Code Reference**: [src/openhuman-core/src/agent/approval/mod.rs:1-50]().

### AUI Runtime (Assistant UI Runtime)
The client-side runtime environment in the React frontend that manages conversational UI state, event streams, authentication, and rendering of assistant components.

- **Structure**: Comprised of React providers (`CoreStateProvider`, `ChatRuntimeProvider`), hooks, and components.
- **Event Handling**: Subscribes to SSE events from the core RPC SSE endpoint and updates Redux state slices.
- **Code Reference**: [app/src/App.tsx:30-90](), [app/src/services/coreRpcClient.ts:80-100]().

---

## Technical Mapping Diagrams

### Diagram: Natural Language in UI to Code Entities in Core Sidecar

Title: Request Flow: React UI to Rust Core Sidecar
```mermaid
graph TD
  subgraph "React Frontend [Natural Language Space]"
    ChatSend["chatSend() in chatService.ts"]
    CoreRpc["coreRpcClient.callCoreRpc()"]
    ChatSend --> CoreRpc
  end

  subgraph "Transport [Bridge Space]"
    HTTP_RPC["Axum HTTP POST /rpc"]
    CoreRpc --> HTTP_RPC
  end

  subgraph "Rust Core Sidecar [Code Entity Space]"
    RpcHandler["rpc_handler() in jsonrpc.rs"]
    InvokeMethod["invoke_method() in jsonrpc.rs"]
    Controller["RegisteredController in all.rs"]
    AgentTurn["Agent::turn() in turn/core.rs"]

    HTTP_RPC --> RpcHandler
    RpcHandler --> InvokeMethod
    InvokeMethod --> Controller
    Controller --> AgentTurn
  end
```
*Bridges chat UI invocation through layered RPC calls down to agent turn execution in Rust.*

Sources: [app/src/services/chatService.ts:25-25](), [app/src/services/coreRpcClient.ts:82-88](), [src/core/jsonrpc.rs:39-43](), [src/openhuman/agent/harness/session/turn/core.rs:74-83]().

### Diagram: Memory Tree Ingest and Persistence Flow

Title: Neocortex Memory Ingest Pipeline
```mermaid
graph LR
  subgraph "Input Sources"
    IncomingData["WebChannelEvent or Composio Data"]
  end

  subgraph "Processing [openhuman::memory]"
    Ingest["Ingest Pipeline (ingest.rs)"]
    MemoryTree["MemoryTree Store (store.rs)"]
    WorkerLoop["Background Worker Loop (worker.rs)"]
  end

  subgraph "Persistence Layer"
    SQLite["SQLite Database"]
  end

  IncomingData --> Ingest
  Ingest --> MemoryTree
  MemoryTree --> WorkerLoop
  WorkerLoop --> SQLite
```
*Shows new knowledge ingestion from external inputs flowing through ingest pipeline, into the hierarchical MemoryTree, then persisted via background workers.*

Sources: [src/openhuman/memory/tree/ingest.rs:1-20](), [src/openhuman/memory/tree/store.rs:1-70](), [src/openhuman/memory/tree/jobs/worker.rs:1-50]().

---

## Glossary Table of Selected Terms

| Term             | Definition                                                                                     | Code Reference                                                |
|------------------|-----------------------------------------------------------------------------------------------|---------------------------------------------------------------|
| **Memory Tree**  | Hierarchical Markdown knowledge store backed by SQLite for persistent user memory representation. | [src/openhuman/memory/tree/store.rs:1-70]()                   |
| **TokenJuice**   | Token compression library to compact tool output before adding to LLM context windows.        | [src/openhuman/agent/harness/session/turn/core.rs:60-90]()    |
| **tinybus**      | Vendor-provided module ABI used to load and interface with native modules like TokenJuice.    | [src/openhuman-core/src/modules/registry.rs:50-150]()         |
| **Medulla**      | Distributed orchestration backend managing client-worker multi-agent coordination.             | [src/openhuman-core/src/medulla/client.rs:1-80]()             |
| **Harness**      | Runtime executor managing agent turn lifecycles, tool calls, and context injection.            | [src/openhuman/agent/harness/session/turn/core.rs:50-160]()   |
| **RpcOutcome**   | Unified JSON-RPC result type with integrated error classification for UI-friendly responses.   | [src/core/jsonrpc.rs:39-110]()                                 |
| **DomainGroup**  | Logical grouping of domain-specific modules to compose the runtime feature set.                 | [src/openhuman-core/src/all.rs:10-60]()                        |
| **LoadPolicy**   | Strategy defining how and when modules or assets are loaded (eagerly or lazily).               | [src/openhuman-core/src/modules/registry.rs:80-120]()         |
| **ProviderRef**  | Reference wrapper to inference or integration providers, used for routing and authentication. | [src/openhuman-core/src/inference/provider.rs:20-50]()        |
| **Workloads**    | Task categories for inference (chat, reasoning, coding, vision) used for routing providers.    | [src/openhuman-core/src/inference/router.rs:40-80]()          |
| **Approval Gate**| Human-in-the-loop approval mechanism for sensitive actions, integrated into the agent flow.   | [src/openhuman-core/src/agent/approval/mod.rs:1-50]()         |
| **AUI Runtime**  | The React frontend runtime managing assistant UI state, RPC event handling, and rendering.    | [app/src/App.tsx:30-90](), [app/src/services/coreRpcClient.ts:80-100]() |

---

## Additional Notes

- The **Memory Tree** underlies much of OpenHuman's local-first design, offering a durable, scored knowledge base that is human-readable and editable.
- **TokenJuice's** compression technology is critical to managing large context windows feasibly by removing verbosity without losing semantic value.
- The **tinybus** ABI ensures safe, versioned access to native modules, preventing runtime mismatches and crashes.
- **Medulla** enables horizontally scalable multi-agent operations that distribute workloads while maintaining coordination.
- The **Harness** encapsulates the complexity of agent execution flows, error propagation, and tool calls into a checkpointed transactional model.
- Use of **RpcOutcome** simplifies and standardizes JSON-RPC interactions, fostering UI resiliency to errors and re-authentication cycles.
- The **Approval Gate** subsystem enforces security policies requiring explicit user confirmation for agent outputs with side effects, configurable by policy.

---
Sources:  
[src/openhuman/core/jsonrpc.rs:1-160](),  
[src/openhuman/agent/harness/session/turn/core.rs:50-160](),  
[src/openhuman/memory/tree/store.rs:1-70](),  
[src/openhuman/memory/tree/ingest.rs:1-20](),  
[src/openhuman/memory/tree/jobs/worker.rs:1-50](),  
[src/openhuman-core/src/modules/registry.rs:50-150](),  
[src/openhuman-core/src/medulla/client.rs:1-80](),  
[src/openhuman-core/src/medulla/worker.rs:1-70](),  
[app/src/services/chatService.ts:25-25](),  
[app/src/services/coreRpcClient.ts:80-100](),  
[app/src/App.tsx:30-90](),  
[src/openhuman-core/src/all.rs:10-60](),  
[src/openhuman-core/src/inference/router.rs:40-80](),  
[src/openhuman-core/src/inference/provider.rs:20-50](),  
[src/openhuman-core/src/agent/approval/mod.rs:1-50]()