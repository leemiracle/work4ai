<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 3 Agent Sessions · fetched 2026-11-16 -->

# Agent Sessions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/client/src/session.rs](crates/client/src/session.rs)
- [crates/client/tests/common/mod.rs](crates/client/tests/common/mod.rs)
- [crates/client/tests/cron_grammar_e2e.rs](crates/client/tests/cron_grammar_e2e.rs)
- [crates/client/tests/fetch_e2e.rs](crates/client/tests/fetch_e2e.rs)
- [crates/client/tests/fs_e2e.rs](crates/client/tests/fs_e2e.rs)
- [crates/client/tests/helpers/llmock-server.mjs](crates/client/tests/helpers/llmock-server.mjs)
- [crates/client/tests/os_instructions_e2e.rs](crates/client/tests/os_instructions_e2e.rs)
- [crates/client/tests/pi_session_e2e.rs](crates/client/tests/pi_session_e2e.rs)
- [crates/client/tests/process_e2e.rs](crates/client/tests/process_e2e.rs)
- [packages/core/tests/generated-protocol.test.ts](packages/core/tests/generated-protocol.test.ts)
- [website/public/docs/docs/debugging.md](website/public/docs/docs/debugging.md)
- [website/src/content/docs/docs/architecture.mdx](website/src/content/docs/docs/architecture.mdx)
- [website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx](website/src/content/docs/docs/architecture/agent-sdk-snapshots.mdx)
- [website/src/content/docs/docs/architecture/agent-sessions.mdx](website/src/content/docs/docs/architecture/agent-sessions.mdx)
- [website/src/content/docs/docs/architecture/filesystem.mdx](website/src/content/docs/docs/architecture/filesystem.mdx)
- [website/src/content/docs/docs/bindings.mdx](website/src/content/docs/docs/bindings.mdx)
- [website/src/content/docs/docs/debugging.mdx](website/src/content/docs/docs/debugging.mdx)
- [website/src/content/docs/docs/sessions.mdx](website/src/content/docs/docs/sessions.mdx)
- [website/src/content/docs/docs/workflows.mdx](website/src/content/docs/docs/workflows.mdx)

</details>



Agent sessions represent long-lived, stateful interactions between a user (or host system) and an autonomous agent running within the AgentOS virtual machine. A session is a durable record backed by the VM's SQLite database [website/src/content/docs/docs/sessions.mdx:7-7](). It encapsulates the agent's memory, active configuration, and the communication channel used for prompting and events.

AgentOS provides a unified interface for managing these sessions across both TypeScript and Rust clients, abstracting away the underlying **Agent Control Protocol (ACP)** [crates/client/src/session.rs:3-9]().

### Session Architecture

The sidecar owns the ACP JSON-RPC lifecycle, adapter restoration, and SQLite history [crates/client/src/session.rs:7-9](). When a session is opened, the sidecar negotiates with the agent's adapter (e.g., Pi or Claude), which runs as a separate process inside the VM [website/src/content/docs/docs/debugging.mdx:10-13]().

#### Code Entity Mapping
The following diagram illustrates how natural language concepts map to specific code entities in the AgentOS codebase.

```mermaid
graph TD
    subgraph "Client Space (TS/Rust)"
        A["AgentOs"] -- "open_session()" --> B["OpenSessionInput"]
        A -- "prompt()" --> C["PromptInput"]
    end

    subgraph "Sidecar Space (Rust)"
        D["AcpExtension"] -- "manages" --> E["AcpDurableSessionInfo"]
        E -- "persists to" --> F["VmSqliteDescriptor"]
        D -- "spawns" --> G["ACP Adapter Process"]
    end

    A -- "JSON-RPC" --> D
    G -- "implements" --> H["Agent Control Protocol"]
```
Sources: [crates/client/src/session.rs:104-126](), [crates/client/src/session.rs:28-35](), [crates/client/tests/pi_session_e2e.rs:163-182]()

### The Session Lifecycle

The session lifecycle is durable: the public `sessionId` is stable across VM sleep and adapter restarts [website/src/content/docs/docs/sessions.mdx:9-9](). Both the TypeScript `AgentOs` class and the Rust `AgentOs` struct provide methods to drive this state machine.

| Phase | Description | Key Functions/Types |
| :--- | :--- | :--- |
| **Creation** | `open_session` creates or restores a session record in SQLite. Omitted ID defaults to `main`. | `open_session`, `OpenSessionInput` |
| **Restoration** | Transparently restarts an unloaded adapter via native `session/resume`, `session/load`, or transcript fallback. | `AcpReadHistoryRequest`, `limits.acp.maxFallbackContinuationBytes` |
| **Execution** | The core loop of sending native ACP `ContentBlock` prompts and receiving a `SessionUpdate` stream. | `prompt`, `DurableSessionEventStream` |
| **Teardown** | `unload_session` stops the adapter but keeps history; `delete_session` removes everything. | `AcpUnloadSessionRequest`, `AcpDeleteSessionRequest` |

For a deep dive into state transitions and message accumulation, see **[Session Lifecycle & State Management](#3.1)**.

Sources: [crates/client/src/session.rs:104-126](), [crates/client/src/session.rs:157-170](), [website/src/content/docs/docs/sessions.mdx:94-109]()

### Interaction Model

Interaction with an agent is primarily handled through the `prompt` method. AgentOS atomically marks the session as `Running`, records the prompt, and dispatches it to the adapter exactly once to avoid accidental replays of tool side effects [website/src/content/docs/docs/architecture/agent-sessions.mdx:25-31]().

```mermaid
sequenceDiagram
    participant C as Client (TS/Rust)
    participant S as Sidecar (AcpExtension)
    participant A as Agent Adapter (Process)
    participant DB as SQLite (History)

    C->>S: prompt(sessionId, ContentBlock[])
    S->>DB: Record User Message (Atomic)
    S->>A: AcpPromptRequest
    loop Event Stream
        A-->>S: ContentChunk / ToolCall
        S->>DB: Commit Coalesced Update
        S-->>C: SessionUpdate (Durable/Ephemeral)
    end
    A->>S: StopReason
    S->>DB: Mark Session Idle
    S->>C: Prompt Result
```
Sources: [crates/client/src/session.rs:21-35](), [website/src/content/docs/docs/sessions.mdx:68-81](), [website/src/content/docs/docs/architecture/agent-sessions.mdx:23-31]()

### Permission & Safety

The `permissionPolicy` (`reject_all`, `ask`, or `allow_all`) controls how AgentOS answers native ACP permission requests [website/src/content/docs/docs/sessions.mdx:112-113]().

- **Request Routing**: If set to `ask`, requests are durably recorded as `permission_request` events in history [website/src/content/docs/docs/sessions.mdx:119-119]().
- **Responders**: The client responds via `respondPermission` using the adapter-supplied `optionId` [website/src/content/docs/docs/sessions.mdx:123-129]().
- **Auto-Rejection**: If the policy is `reject_all` or no subscriber handles the request, it is terminated with a failure reason [crates/client/src/session.rs:130-134]().

For details on the permission loop and timeout handling, see **[Permission System](#3.2)**.

Sources: [crates/client/src/session.rs:130-134](), [website/src/content/docs/docs/sessions.mdx:112-134]()

### Agent Adapters

AgentOS resolves agent types dynamically from projected package manifests in `/opt/agentos`; the client has no hardcoded registry [crates/client/src/session.rs:4-5](). Adapters are responsible for mapping their native SDKs to the standard ACP.

Common adapters include:
- **Pi**: The primary coding agent, often used in E2E tests against an `LLMock` server [crates/client/tests/pi_session_e2e.rs:127-148]().
- **Claude**: Integration with Anthropic's agent SDK.
- **Mock Adapters**: Used for testing system-prompt injection and ACP negotiation [crates/client/tests/os_instructions_e2e.rs:26-61]().

For details on adapter configuration and the registry, see **[Built-in Agent Adapters](#3.3)**.

Sources: [crates/client/src/session.rs:89-98](), [crates/client/tests/pi_session_e2e.rs:3-6](), [crates/client/tests/os_instructions_e2e.rs:80-103]()

---

