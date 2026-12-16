<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 7 SDK and Programmatic Usage · fetched 2026-11-19 -->

# SDK and Programmatic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/docs/json.md](packages/coding-agent/docs/json.md)
- [packages/coding-agent/docs/rpc.md](packages/coding-agent/docs/rpc.md)
- [packages/coding-agent/docs/sdk.md](packages/coding-agent/docs/sdk.md)
- [packages/coding-agent/src/modes/json-event.ts](packages/coding-agent/src/modes/json-event.ts)
- [packages/coding-agent/src/modes/rpc/rpc-client.ts](packages/coding-agent/src/modes/rpc/rpc-client.ts)
- [packages/coding-agent/src/modes/rpc/rpc-types.ts](packages/coding-agent/src/modes/rpc/rpc-types.ts)
- [packages/coding-agent/test/rpc.test.ts](packages/coding-agent/test/rpc.test.ts)
- [packages/coding-agent/test/suite/regressions/7911-json-stream-usage.test.ts](packages/coding-agent/test/suite/regressions/7911-json-stream-usage.test.ts)
- [packages/coding-agent/test/suite/regressions/7925-toolcall-start-metadata.test.ts](packages/coding-agent/test/suite/regressions/7925-toolcall-start-metadata.test.ts)
- [packages/durable/CHANGELOG.md](packages/durable/CHANGELOG.md)
- [packages/durable/README.md](packages/durable/README.md)
- [packages/durable/docs/spec.md](packages/durable/docs/spec.md)
- [packages/durable/src/harness/agent.ts](packages/durable/src/harness/agent.ts)
- [packages/durable/src/harness/compaction.ts](packages/durable/src/harness/compaction.ts)
- [packages/durable/src/harness/generation.ts](packages/durable/src/harness/generation.ts)
- [packages/durable/src/harness/harness.ts](packages/durable/src/harness/harness.ts)
- [packages/durable/src/harness/inbox.ts](packages/durable/src/harness/inbox.ts)
- [packages/durable/src/harness/live.ts](packages/durable/src/harness/live.ts)
- [packages/durable/src/harness/scheduler.ts](packages/durable/src/harness/scheduler.ts)
- [packages/durable/src/harness/tool.ts](packages/durable/src/harness/tool.ts)
- [packages/durable/src/harness/types.ts](packages/durable/src/harness/types.ts)
- [packages/durable/src/index.ts](packages/durable/src/index.ts)
- [packages/durable/src/types.ts](packages/durable/src/types.ts)
- [packages/durable/test/harness-compaction.test.ts](packages/durable/test/harness-compaction.test.ts)
- [packages/durable/test/harness-generation-recovery.test.ts](packages/durable/test/harness-generation-recovery.test.ts)
- [packages/durable/test/harness-generation.test.ts](packages/durable/test/harness-generation.test.ts)
- [packages/durable/test/harness-input-entries.test.ts](packages/durable/test/harness-input-entries.test.ts)
- [packages/durable/test/harness-live-deltas.test.ts](packages/durable/test/harness-live-deltas.test.ts)
- [packages/durable/test/harness-view-run.test.ts](packages/durable/test/harness-view-run.test.ts)

</details>



## Purpose and scope

Section 7 covers the main ways to use pi programmatically: embedding the coding agent in a Node.js or Bun application, using the lower-level durable harness, and selecting storage and execution-environment boundaries. The SDK is the in-process integration point; the durable harness provides a separate API for persistent, resumable conversations and tasks. For detailed implementation and configuration, see the child pages linked below. [packages/coding-agent/docs/sdk.md:1-5](), [packages/durable/README.md:3-7]()

Sources: [packages/coding-agent/docs/sdk.md:1-5](), [packages/durable/README.md:3-7]()

### Integration Landscape

The diagram connects integration needs to the corresponding code entities: an application can use `createAgentSession()` directly, or open a `Harness` over storage and provide model and environment dependencies. [packages/coding-agent/docs/sdk.md:3-5](), [packages/durable/README.md:46-78](), [packages/durable/src/harness/harness.ts:20-23]()

**Programmatic Integration Architecture**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Application["Node.js or Bun application"] -->|"In-process SDK"| createAgentSession["createAgentSession()"]
        DurableHost["Durable application host"] -->|"Open and configure"| HarnessOpen["Harness.open()"]
    end

    subgraph "Code Entity Space"
        createAgentSession -->|"Creates"| AgentSession["AgentSession"]
        AgentSession -->|"Persists or keeps in memory"| SessionManager["SessionManager"]
        HarnessOpen -->|"Coordinates"| Harness["Harness"]
        Harness -->|"Runs task definitions"| GenerationTask["GenerationTask"]
        Harness -->|"Uses model access"| Models["pi-ai Models"]
        Harness -->|"Uses execution boundary"| ExecutionEnv["ExecutionEnv"]
        Harness -->|"Stores session state"| Storage["Storage"]
    end
```

Sources: [packages/coding-agent/docs/sdk.md:3-5](), [packages/coding-agent/docs/sdk.md:26-40](), [packages/durable/README.md:46-78](), [packages/durable/src/harness/harness.ts:20-23](), [packages/durable/src/index.ts:35-56]()

---

## 7.1 pi-coding-agent SDK

The `@earendil-works/pi-coding-agent` SDK embeds pi in a Node.js or Bun process and exposes TypeScript access to the agent, sessions, tools, models, and resources used by the CLI. `createAgentSession()` creates an `AgentSession`; hosts can prompt it, subscribe to events, and dispose of it when finished. [packages/coding-agent/docs/sdk.md:1-5](), [packages/coding-agent/docs/sdk.md:26-30](), [packages/coding-agent/docs/sdk.md:72-94]()

The SDK factory supplies defaults for model runtime, settings, session history, resource discovery, and tools, while allowing those boundaries to be configured. `SessionManager` owns persisted or in-memory session entries and tracks the active branch. For details on the `AgentSession` API, resource configuration, provider composition and attribution, telemetry, and examples, see [pi-coding-agent SDK](#7.1). [packages/coding-agent/docs/sdk.md:36-54](), [packages/coding-agent/docs/sdk.md:96-108]()

Sources: [packages/coding-agent/docs/sdk.md:1-5](), [packages/coding-agent/docs/sdk.md:26-54](), [packages/coding-agent/docs/sdk.md:72-108]()

---

## 7.2 Durable Harness API (packages/durable)

`@earendil-works/pi-durable` is a durable agent harness built on `pi-ai` for model access and Chord for document state. Its central abstraction is `Harness`: it opens a session over a storage backend and coordinates conversations, submissions, tasks, and documents. Submissions admit work; built-in generation tasks call the model and append answers. [packages/durable/README.md:3-7](), [packages/durable/README.md:71-78]()

The harness is intended for applications that need committed state and resumable work: the README describes reopening storage to resume work after a process failure, and the specification defines atomic commits across records and documents. Its public exports include `Harness`, `GenerationTask`, `CompactionTask`, `createRegistry`, and task and tool APIs. For the registry, scheduler, inbox, task lifecycle, hooks, error patterns, and examples, see [Durable Harness API (packages/durable)](#7.2). [packages/durable/README.md:5-7](), [packages/durable/docs/spec.md:36-40](), [packages/durable/src/index.ts:28-56]()

Sources: [packages/durable/README.md:3-7](), [packages/durable/README.md:71-78](), [packages/durable/docs/spec.md:36-40](), [packages/durable/src/index.ts:28-56]()

---

## 7.4 Durable Storage and Persistence

The durable harness operates over a `Storage` abstraction. The package exports `MemoryStorage`; the specification describes the session’s committed records and documents and sets out the atomicity and visibility rules that govern persisted state. The README’s quick start uses `MemoryStorage` to open a harness. [packages/durable/src/index.ts:144-155](), [packages/durable/README.md:46-78](), [packages/durable/docs/spec.md:36-40]()

Storage is the persistence boundary for the harness, rather than the SDK’s `SessionManager` boundary. For backend implementations, commit behavior, schemas and migrations, and storage conformance details, see [Durable Storage and Persistence](#7.4). [packages/durable/docs/spec.md:36-40](), [packages/durable/src/index.ts:154-155]()

Sources: [packages/durable/src/index.ts:144-155](), [packages/durable/README.md:46-78](), [packages/durable/docs/spec.md:36-40]()

---

## 7.5 Execution Environments and Remote Env (packages/env)

The durable harness accepts an `ExecutionEnv` as a host-provided boundary. This lets an application supply the environment used by durable work, separately from model access and storage. [packages/durable/src/harness/types.ts:20-23](), [packages/durable/src/types.ts:1-7]()

For the `ExecutionEnv` abstraction, local and remote implementations, connection and abort behavior, and the Rust `pi-env` daemon, see [Execution Environments and Remote Env (packages/env)](#7.5). [packages/durable/src/harness/types.ts:20-23]()

Sources: [packages/durable/src/harness/types.ts:20-23](), [packages/durable/src/types.ts:1-7]()

---

## Summary of Programmatic Interfaces

The high-level SDK and durable harness are distinct integration paths: `createAgentSession()` provides direct session-oriented APIs, while `Harness` coordinates durable sessions, tasks, storage, and execution environments. [packages/coding-agent/docs/sdk.md:3-5](), [packages/durable/README.md:46-78](), [packages/durable/src/harness/harness.ts:20-23]()

**Programmatic Interfaces Overview**

```mermaid
graph TD
    subgraph "Natural Language Space"
        SDKHost["Application embedding pi"] -->|"Uses directly"| SDK["pi-coding-agent SDK"]
        DurableHost["Application requiring durable work"] -->|"Opens"| Harness["Harness"]
    end

    subgraph "Code Entity Space"
        SDK -->|"Factory"| Factory["createAgentSession()"]
        Factory -->|"Creates"| AgentSession["AgentSession"]
        AgentSession -->|"Uses session history"| SessionManager["SessionManager"]
        Harness -->|"Schedules"| GenerationTask["GenerationTask"]
        Harness -->|"May run"| CompactionTask["CompactionTask"]
        Harness -->|"Persists through"| Storage["Storage"]
        Harness -->|"Executes through"| ExecutionEnv["ExecutionEnv"]
        Harness -->|"Uses"| Models["pi-ai Models"]
    end
```

Sources: [packages/coding-agent/docs/sdk.md:3-5](), [packages/coding-agent/docs/sdk.md:26-40](), [packages/durable/README.md:46-78](), [packages/durable/src/harness/harness.ts:20-23](), [packages/durable/src/index.ts:28-56]()

| Interface | Primary code entities | Role |
|---|---|---|
| `@earendil-works/pi-coding-agent` | `createAgentSession()`, `AgentSession`, `SessionManager` | In-process session integration, with configurable history and resources. [packages/coding-agent/docs/sdk.md:3-5](), [packages/coding-agent/docs/sdk.md:26-54]() |
| `@earendil-works/pi-durable` | `Harness`, `GenerationTask`, `CompactionTask`, `createRegistry` | Durable conversations, tasks, and model-driven work. [packages/durable/README.md:71-78](), [packages/durable/src/index.ts:28-56]() |
| Durable storage | `Storage`, `MemoryStorage` | Persistence boundary used when opening a durable harness. [packages/durable/README.md:46-78](), [packages/durable/src/index.ts:144-155]() |
| Execution environments | `ExecutionEnv` | Host-supplied execution boundary for the durable harness. [packages/durable/src/harness/types.ts:20-23]() |

Sources: [packages/coding-agent/docs/sdk.md:3-5](), [packages/coding-agent/docs/sdk.md:26-54](), [packages/durable/README.md:46-78](), [packages/durable/src/index.ts:28-56](), [packages/durable/src/index.ts:144-155](), [packages/durable/src/harness/types.ts:20-23]()

---

## Navigation to Detailed Subpages

- [pi-coding-agent SDK](#7.1) — SDK sessions, configuration, and examples.
- [Durable Harness API (packages/durable)](#7.2) — Harness concepts, tasks, tools, hooks, and recovery.
- [Durable Storage and Persistence](#7.4) — Storage backends and persistence behavior.
- [Execution Environments and Remote Env (packages/env)](#7.5) — Local and remote execution environments.

Sources: [packages/coding-agent/docs/sdk.md:1-5](), [packages/durable/README.md:3-7](), [packages/durable/src/harness/types.ts:20-23]()

---

