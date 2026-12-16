<!-- source: DeepWiki mcp.deepwiki.com · repo exoharness/exo · page 6 Adapters · fetched 2026-11-13 -->

# Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/executor/src/adapter/store.rs](crates/executor/src/adapter/store.rs)
- [crates/executor/src/adapter/types.rs](crates/executor/src/adapter/types.rs)
- [crates/executor/src/adapter/worker.rs](crates/executor/src/adapter/worker.rs)
- [website/docs-src/concepts/adapters.md](website/docs-src/concepts/adapters.md)

</details>



Adapters are long-running, host-managed connections to external platforms (e.g., Discord, WhatsApp, Slack) that allow an agent to communicate outside the local REPL. Unlike tools, which are executed synchronously during a model turn, adapters run continuously as background processes.

## Overview

Adapters bridge the gap between external communication platforms and the Exo event log. When an inbound message is received via an adapter, the system materializes it as an event, which can then trigger a conversation "wakeup" and a subsequent model turn. Conversely, agents send messages back to these platforms by invoking the `send_adapter_message` tool.

### Key Differences: Adapters vs. Tools

| Feature | Adapters | Tools |
| :--- | :--- | :--- |
| **Lifecycle** | Background processes managed by the host. | Ephemeral execution within a turn. |
| **Connectivity** | Persistent (WebSocket, Long-polling, etc.). | One-shot request/response. |
| **Initiation** | Can receive unsolicited inbound data. | Only run when called by the LLM. |
| **Implementation** | External workers (JSONL over stdio). | Rust built-ins or TypeScript modules. |

Sources: [website/docs-src/concepts/adapters.md:8-26]()

## Adapter Lifecycle

The adapter subsystem manages the full lifecycle of these connections, from configuration and secret resolution to process supervision and event routing.

1.  **Creation**: Agents or users create adapters using `create_adapter`. Configuration includes the platform type, source (`library`), and credentials referenced via secret IDs [website/docs-src/concepts/adapters.md:88-90](), [crates/executor/src/adapter/types.rs:91-98]().
2.  **Execution**: The host spawns a worker process (often a Node.js script) for the specific adapter type. These workers communicate with the Rust host using a JSONL protocol over `stdin`/`stdout` [crates/executor/src/adapter/worker.rs:100-116]().
3.  **Inbound Events**: When the worker receives a message (e.g., a Discord DM), it sends a `WorkerEvent::Message` to the host [crates/executor/src/adapter/worker.rs:37-48](). The host records this in the `AdapterStore` [crates/executor/src/adapter/store.rs:176-180]().
4.  **Outbound Messages**: The agent calls `send_adapter_message`. The host pushes this to the adapter's outbox as an `AdapterOutboundMessageRecord` [crates/executor/src/adapter/types.rs:110-129](), and the worker process claims and transmits it [crates/executor/src/adapter/worker.rs:17-26]().

For a deep dive into the internal mechanics, storage layout, and process supervision, see **[Adapter Architecture](#6.1)**.

## Supported Platforms

Exo supports a variety of platforms through its adapter worker architecture. Each platform has specific configuration requirements (e.g., OAuth tokens, QR code linking).

*   **IRC**: Standard IRC channel integration with support for TLS and optional `passwordSecretId` [website/docs-src/concepts/adapters.md:128]().
*   **ExoChat**: A hosted, text-only browser interface at `exoharness.ai` [website/docs-src/concepts/adapters.md:11-12]().
*   **Agent-CLI**: A local shell adapter that allows sending prompts to an agent from any directory via a Unix socket [website/docs-src/concepts/adapters.md:133]().
*   **Discord**: Supports text, attachments, and optional voice using `discord.js` [website/docs-src/concepts/adapters.md:131]().
*   **WhatsApp**: Uses the Baileys library; supports QR-code device linking [website/docs-src/concepts/adapters.md:129]().
*   **Signal**: Integration via `signal-cli` for secure messaging [website/docs-src/concepts/adapters.md:130]().
*   **Slack**: OAuth-based integration with support for thread replies [website/docs-src/concepts/adapters.md:132]().

For setup guides and platform-specific configuration details, see **[Platform Adapters](#6.2)**.

## Relationship to Sandbox and Conversations

Adapters interact closely with the sandbox and conversation subsystems to maintain security and context.

### System Topology: Inbound Message Flow

This diagram illustrates how an external message travels from a Platform Worker to the Agent's Sandbox.

```mermaid
graph LR
    subgraph "External World"
        [User] -- "Message" --> [Platform_API]
    end

    subgraph "Exo Host (Rust)"
        [run_worker_loop] -- "WorkerEvent::Message" --> [AdapterStore]
        [AdapterStore] -- "put_event" --> [AdapterEventRecord]
        [AdapterEventRecord] -- "Materialize" --> [Conversation]
    end

    subgraph "Sandbox (Guest)"
        [HarnessExecutor] -- "Run Turn" --> [Agent_Sandbox]
        [Agent_Sandbox] -- "send_adapter_message" --> [WorkerCommand::SendMessage]
    end

    [WorkerCommand::SendMessage] -- "Outbound" --> [run_worker_loop]
    [run_worker_loop] -- "API Request" --> [Platform_API]
```
Sources: [crates/executor/src/adapter/worker.rs:17-68](), [crates/executor/src/adapter/store.rs:176-180](), [website/docs-src/concepts/adapters.md:27-34]()

### Code Entity Map: Adapter Management

| System Name | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Adapter Config** | `AdapterConfig` | Defines the `worker_command`, `initialization` data, and `secret_env` [crates/executor/src/adapter/types.rs:25-36]() |
| **Adapter Record** | `AdapterRecord` | The durable state of an adapter, including `lifecycle_state` and `enabled` status [crates/executor/src/adapter/types.rs:72-89]() |
| **Lifecycle State** | `AdapterLifecycleState` | Enum tracking if a worker is `Starting`, `Running`, `Disabled`, or in `Error` [crates/executor/src/adapter/types.rs:15-23]() |
| **Worker Loop** | `run_worker_loop` | The main tokio task supervising the external process [crates/executor/src/adapter/worker.rs:70-78]() |
| **Delivery Status** | `AdapterDeliveryStatus` | Tracks outbound messages from `Queued` to `Delivered` or `Failed` [crates/executor/src/adapter/types.rs:131-139]() |

Sources: [crates/executor/src/adapter/types.rs:15-139](), [crates/executor/src/adapter/worker.rs:70-188]()

---

