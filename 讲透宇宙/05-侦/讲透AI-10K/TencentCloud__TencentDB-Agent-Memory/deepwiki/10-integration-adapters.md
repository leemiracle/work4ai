<!-- source: DeepWiki mcp.deepwiki.com · repo TencentCloud/TencentDB-Agent-Memory · page 10 Integration Adapters · fetched 2026-11-19 -->

# Integration Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MemoryCore/openclaw-plugin/docs/architecture.md](MemoryCore/openclaw-plugin/docs/architecture.md)

</details>



The **TencentDB Agent Memory** system is designed to be host-neutral. The core logic, encapsulated in `TdaiCore`, does not interact with the host environment (OpenClaw, Hermes, or a standalone server) directly. Instead, it relies on the `HostAdapter` abstraction to perform environment-specific tasks such as calling LLMs, logging, and accessing persistent storage.

The codebase provides two primary adapter implementations:
1.  **OpenClawHostAdapter**: For in-process integration as an OpenClaw plugin.
2.  **StandaloneHostAdapter**: For running as a sidecar service (Hermes Gateway) accessible via HTTP.

### Host Neutrality Architecture

The following diagram illustrates how the `TdaiCore` remains decoupled from the specific runtime environment through the `HostAdapter` interface.

**TdaiCore to HostAdapter Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Memory Core Logic"]
        B["Plugin Environment"]
        C["Sidecar Environment"]
    end

    subgraph "Code Entity Space"
        T["TdaiCore [src/core/tdai-core.ts]"]
        HA["HostAdapter [src/core/types.ts]"]
        OCHA["OpenClawHostAdapter [src/adapters/openclaw/host-adapter.ts]"]
        SHA["StandaloneHostAdapter [src/adapters/standalone/host-adapter.ts]"]
        
        T -->|uses| HA
        OCHA -- implements --> HA
        SHA -- implements --> HA
    end

    A --- T
    B --- OCHA
    C --- SHA
```

Sources: [MemoryCore/src/adapters/index.ts:1-19](), [MemoryCore/src/adapters/openclaw/host-adapter.ts:40-41](), [MemoryCore/src/adapters/standalone/host-adapter.ts:38-39]()

---

### Adapter Implementations

The system currently supports two major integration paths. Each path handles LLM invocations and configuration loading differently based on whether it has direct access to the host's runtime or must communicate over a network.

| Feature | OpenClaw Plugin | Hermes Gateway (Standalone) |
| :--- | :--- | :--- |
| **Class** | `OpenClawHostAdapter` | `StandaloneHostAdapter` |
| **LLM Runner** | `OpenClawLLMRunner` | `StandaloneLLMRunner` |
| **Communication** | In-process (Function calls) | HTTP / REST API |
| **Config Source** | OpenClaw Plugin Config | `StandaloneLLMConfig` |
| **Lifecycle** | Managed by OpenClaw hooks | Managed by Node.js process / HTTP |

#### 10.1 OpenClaw Plugin Integration
The OpenClaw integration operates as a native TypeScript plugin. It uses `index.ts` as an entry point to register lifecycle hooks (e.g., `before_prompt_build`, `agent_end`) and translates OpenClaw events into `TdaiCore` actions via the `OpenClawHostAdapter` [MemoryCore/src/adapters/openclaw/host-adapter.ts:40-41](). It utilizes a `CleanContextRunner` to ensure LLM calls for memory extraction do not pollute the main conversation history. The plugin is designed to be a pure client, delegating all data operations to a remote Gateway via the `@tencentdb-agent-memory/memory-sdk-ts-v2` SDK [MemoryCore/openclaw-plugin/docs/architecture.md:26-27]().

For details, see [OpenClaw Plugin Integration](#10.1).

#### 10.2 Hermes Gateway (Standalone HTTP Server)
The Standalone mode wraps `TdaiCore` in an Express-based HTTP server. This allows non-Node.js environments (like the Hermes Python framework) to utilize the memory system. The `StandaloneHostAdapter` [MemoryCore/src/adapters/standalone/host-adapter.ts:38-39]() provides the runtime context derived from HTTP request parameters such as `userId` and `sessionId` [MemoryCore/src/adapters/standalone/host-adapter.ts:74-88]().

For details, see [Hermes Gateway (Standalone HTTP Server)](#10.2).

#### 10.3 Hermes Python Plugin
The Python-side integration acts as a client to the Hermes Gateway. It implements the `MemoryProvider` interface in Python and manages the Node.js gateway as a subprocess via a `GatewaySupervisor`.

For details, see [Hermes Python Plugin](#10.3).

#### 10.4 Pi Plugin and OpenCode Adapter
Newer host integrations include the Pi coding-agent plugin and the `adapters/opencode` configuration bundle. The Pi plugin provides an entry point and package metadata for integration with the Pi agent environment. The `opencode.json` and `validate.js` files within `adapters/opencode` are used to route OpenCode interactions through `MemoryProxy`.

For details, see [Pi Plugin and OpenCode Adapter](#10.4).

#### 10.5 Agent Onboarding Guides
The `agents/` directory contains specific setup guides and configurations for various coding agents, detailing how each agent integrates with the Memory system. This includes instructions for `claude-code`, `codebuddy`, `codex`, `dsh`, `hermes`, `openclaw`, `opencode`, and `workbuddy`. It also provides a general guide for adapter-agent development, proxy setup scripts (`setup-proxy.sh`), and asset import utilities (`asset-import.ts`).

For details, see [Agent Onboarding Guides](#10.5).

---

### LLM Runner Abstraction

A critical responsibility of the adapter is providing an `LLMRunnerFactory` [MemoryCore/src/adapters/openclaw/host-adapter.ts:97-99](). Because memory extraction (L1) and scene organization (L2) require LLM calls, the adapter must define how these calls are executed, whether through OpenClaw's internal agent runtime or an external OpenAI-compatible API.

**LLM Execution Flow**
```mermaid
sequenceDiagram
    participant C as "TdaiCore [src/core/tdai-core.ts]"
    participant A as "HostAdapter [src/core/types.ts]"
    participant RF as "LLMRunnerFactory [src/core/types.ts]"
    participant R as "ILLMRunner [src/core/types.ts]"
    participant H as "Host LLM (OpenClaw/OpenAI)"

    C->>A: getLLMRunnerFactory()
    A->>RF: createRunner(config)
    RF-->>C: return R (LLMRunner)
    C->>R: chat(messages, options)
    R->>H: Request with isolation/clean context
    H-->>R: LLM Response
    R-->>C: Parsed Result
```

Sources: [MemoryCore/src/adapters/index.ts:14-19](), [MemoryCore/src/adapters/openclaw/host-adapter.ts:53-58](), [MemoryCore/src/adapters/standalone/host-adapter.ts:53-57]()

### Summary of Adapter Responsibilities
*   **LLM Invocation**: Mapping internal requests to the host's LLM provider (e.g., `api.runtime.agent` in OpenClaw [MemoryCore/src/adapters/openclaw/host-adapter.ts:55]()).
*   **Context Isolation**: Ensuring that "internal" LLM calls for memory processing do not appear in the user's chat history.
*   **Data Resolution**: Determining where to store L0/L1/L2 data based on the host's data directory [MemoryCore/src/adapters/standalone/host-adapter.ts:48-52]().
*   **Runtime Context**: Constructing `RuntimeContext` objects that scope memory operations to specific users and sessions [MemoryCore/src/adapters/openclaw/host-adapter.ts:68-77]().

Sources: [MemoryCore/src/adapters/index.ts:1-11](), [MemoryCore/src/adapters/openclaw/host-adapter.ts:1-12](), [MemoryCore/src/adapters/standalone/host-adapter.ts:1-6]()

---

