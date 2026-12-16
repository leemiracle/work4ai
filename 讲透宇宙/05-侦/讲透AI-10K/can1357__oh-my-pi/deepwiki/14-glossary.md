<!-- source: DeepWiki mcp.deepwiki.com · repo can1357/oh-my-pi · page 14 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.lock](Cargo.lock)
- [Cargo.toml](Cargo.toml)
- [bun.lock](bun.lock)
- [docs/task-agent-discovery.md](docs/task-agent-discovery.md)
- [docs/tools/task.md](docs/tools/task.md)
- [packages/agent/CHANGELOG.md](packages/agent/CHANGELOG.md)
- [packages/agent/package.json](packages/agent/package.json)
- [packages/ai/CHANGELOG.md](packages/ai/CHANGELOG.md)
- [packages/ai/package.json](packages/ai/package.json)
- [packages/ai/src/registry/registry.ts](packages/ai/src/registry/registry.ts)
- [packages/catalog/CHANGELOG.md](packages/catalog/CHANGELOG.md)
- [packages/catalog/scripts/generate-models.ts](packages/catalog/scripts/generate-models.ts)
- [packages/catalog/scripts/generated-policies.ts](packages/catalog/scripts/generated-policies.ts)
- [packages/catalog/src/compat/axes.ts](packages/catalog/src/compat/axes.ts)
- [packages/catalog/src/compat/resolve.ts](packages/catalog/src/compat/resolve.ts)
- [packages/catalog/src/compat/rules.json](packages/catalog/src/compat/rules.json)
- [packages/catalog/src/compat/rules/classes/anthropic.kdl](packages/catalog/src/compat/rules/classes/anthropic.kdl)
- [packages/catalog/src/compat/rules/runtime/behavior.kdl](packages/catalog/src/compat/rules/runtime/behavior.kdl)
- [packages/catalog/src/models.json](packages/catalog/src/models.json)
- [packages/catalog/src/provider-models/descriptors.ts](packages/catalog/src/provider-models/descriptors.ts)
- [packages/catalog/src/provider-models/openai-compat.ts](packages/catalog/src/provider-models/openai-compat.ts)
- [packages/catalog/src/types.ts](packages/catalog/src/types.ts)
- [packages/catalog/test/generated-policies.test.ts](packages/catalog/test/generated-policies.test.ts)
- [packages/coding-agent/CHANGELOG.md](packages/coding-agent/CHANGELOG.md)
- [packages/coding-agent/DEVELOPMENT.md](packages/coding-agent/DEVELOPMENT.md)
- [packages/coding-agent/package.json](packages/coding-agent/package.json)
- [packages/coding-agent/src/prompts/tools/task.md](packages/coding-agent/src/prompts/tools/task.md)
- [packages/coding-agent/src/sdk.ts](packages/coding-agent/src/sdk.ts)
- [packages/coding-agent/src/session/agent-session-types.ts](packages/coding-agent/src/session/agent-session-types.ts)
- [packages/coding-agent/src/session/agent-session.ts](packages/coding-agent/src/session/agent-session.ts)
- [packages/coding-agent/src/task/executor.ts](packages/coding-agent/src/task/executor.ts)
- [packages/coding-agent/src/task/index.ts](packages/coding-agent/src/task/index.ts)
- [packages/coding-agent/src/task/model-approval.ts](packages/coding-agent/src/task/model-approval.ts)
- [packages/coding-agent/src/task/persisted-revive.ts](packages/coding-agent/src/task/persisted-revive.ts)
- [packages/coding-agent/src/task/settings.ts](packages/coding-agent/src/task/settings.ts)
- [packages/coding-agent/src/task/structured-subagent.ts](packages/coding-agent/src/task/structured-subagent.ts)
- [packages/coding-agent/src/task/types.ts](packages/coding-agent/src/task/types.ts)
- [packages/coding-agent/src/tools/index.ts](packages/coding-agent/src/tools/index.ts)
- [packages/coding-agent/test/task/executor-pass-through.test.ts](packages/coding-agent/test/task/executor-pass-through.test.ts)
- [packages/coding-agent/test/task/model-approval.test.ts](packages/coding-agent/test/task/model-approval.test.ts)
- [packages/coding-agent/test/task/persisted-revive.test.ts](packages/coding-agent/test/task/persisted-revive.test.ts)
- [packages/coding-agent/test/task/structured-subagent.test.ts](packages/coding-agent/test/task/structured-subagent.test.ts)
- [packages/coding-agent/test/task/task-batch.test.ts](packages/coding-agent/test/task/task-batch.test.ts)
- [packages/coding-agent/test/task/task-schema.test.ts](packages/coding-agent/test/task/task-schema.test.ts)
- [packages/coding-agent/test/task/wire-schema.test.ts](packages/coding-agent/test/task/wire-schema.test.ts)
- [packages/coding-agent/test/tools/index.test.ts](packages/coding-agent/test/tools/index.test.ts)
- [packages/coding-agent/test/tools/schema-validation.test.ts](packages/coding-agent/test/tools/schema-validation.test.ts)
- [packages/natives/package.json](packages/natives/package.json)
- [packages/stats/package.json](packages/stats/package.json)
- [packages/tui/CHANGELOG.md](packages/tui/CHANGELOG.md)
- [packages/tui/package.json](packages/tui/package.json)
- [packages/tui/src/terminal-multiplexer.ts](packages/tui/src/terminal-multiplexer.ts)
- [packages/tui/src/tui.ts](packages/tui/src/tui.ts)
- [packages/tui/test/helpers/terminal-multiplexer.ts](packages/tui/test/helpers/terminal-multiplexer.ts)
- [packages/tui/test/overlay-scroll.test.ts](packages/tui/test/overlay-scroll.test.ts)
- [packages/tui/test/resize-multiplexer-anchor.test.ts](packages/tui/test/resize-multiplexer-anchor.test.ts)
- [packages/tui/test/resize-preserved-clear.test.ts](packages/tui/test/resize-preserved-clear.test.ts)
- [packages/utils/package.json](packages/utils/package.json)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout the **oh-my-pi** (`omp`) project. It serves as a comprehensive technical reference for onboarding engineers to map conceptual terminology to underlying implementations spread across TypeScript and Rust packages.

Sources: [packages/coding-agent/src/session/agent-session.ts:1-178]()

---

## Core Architectural Terms

### AgentSession
The **AgentSession** is the primary state container managing the complete lifecycle of an AI coding assistant interaction. It is shared among all execution modes: interactive TUI, print, and RPC modes.

- **Responsibilities**:
  - Manages agent state, conversation history, and tool call orchestration.
  - Handles event subscriptions with automatic session persistence and replay.
  - Controls model selection, thinking levels, and context compaction.
  - Supports session branching, resumption, and manual saving.
  - Runs bash processes on behalf of the agent.
- **Implementation**:  
  Defined in TypeScript at `packages/coding-agent/src/session/agent-session.ts` [packages/coding-agent/src/session/agent-session.ts:1-178]().  
  The class encapsulates state management, compaction, model resolution, and integrates with extensibility hooks.

Sources: [packages/coding-agent/src/session/agent-session.ts:1-178]()

### hashline
**hashline** is a file editing mode that uses stable line addressing by hashing each line's content. This approach prevents accidental editing of lines whose content has changed, avoiding merge drift and enabling safer parallel editing.

- **Key features**:
  - Computes a cryptographic hash for each line.
  - Edit operations are anchored to specific hashes, not line numbers.
  - Rejects edits if the current line hash differs from the expected.
- **Implementation**:  
  Implemented primarily in Rust within the `pi-edit` crate, exposed to TypeScript as the core engine for the `edit` tool.  
  Reference: `packages/tui/src/tools/hashline-format.ts` [packages/tui/src/tui.ts:18-19]().

Sources: [packages/tui/src/tui.ts:18-19]()

### compaction
**Compaction** refers to the process of summarizing or pruning conversation history to reduce the token count when approaching model context window limits. This ensures efficient use of the token budget while preserving relevant context.

- **Mechanisms**:
  - Auto- and manual compaction triggers.
  - Native (provider-supported) compaction.
  - Remote compaction fallback.
  - Uses token threshold summary ratio (TTSR) heuristics.
- **Implementation**:  
  Core compaction logic and data structures are in `@oh-my-pi/pi-agent-core/compaction` [packages/coding-agent/src/session/agent-session.ts:50-56]().  
  Related snapshot compaction ("snapcompact") design is implemented separately.

Sources: [packages/coding-agent/src/session/agent-session.ts:50-56]()

### TTSR (Token Threshold Summary Ratio)
**TTSR** is a configurable ratio that determines when conversation context compaction or promotion should trigger automatically, relative to the model's maximum context window.

- Typical usage triggers compaction when token usage exceeds a fraction of the limit.
- Allows for tuned trade-offs between latency and context freshness.
- Implementation details are part of the agent configuration schema, for example in settings DSL [packages/coding-agent/src/config/settings.ts:1-1]().

Sources: [packages/coding-agent/src/config/settings.ts:1-1]()

### AssistantMessageEventStream
A unified asynchronous event stream that normalizes AI model output across providers. It streams text deltas, "thinking" blocks, tool call events, and is the foundation for real-time assistant message consumption.

- Supports multiple provider protocols (OpenAI, Anthropic, Google, etc.)
- Provides an event-driven model to the `AgentSession` and UI layers.
- Implementation is located in the AI package at `packages/ai/src/utils/event-stream.ts` [packages/ai/CHANGELOG.md:1-1]().

Sources: [packages/ai/CHANGELOG.md:1-1]()

### TranscriptContainer
The **TranscriptContainer** is a core TUI component responsible for rendering the terminal transcript view.

- Manages:
  - Differential rendering of chat history.
  - Overlay layers on top of the transcript.
  - Cursor synchronization and viewport management.
- Interacts with `AppendOnlyContextManager` for session persistence.
- The `TerminalFrameProvider` interface is central to how the TUI receives and renders history batches and viewports [packages/tui/src/tui.ts:1-14]().

Sources: [packages/tui/src/tui.ts:1-14]()

### SecretObfuscator
A secure pipeline component that detects, redacts, and replaces sensitive strings (API keys, credentials) in the conversation context before shared export or session sharing.

- Ensures no secret leaks during HTML exports, session sharing, or logs.
- Restores secrets securely during tool call execution.
- The `withCredentialRedaction` function is used to redact credentials from messages [packages/coding-agent/src/session/agent-session.ts:88]().

Sources: [packages/coding-agent/src/session/agent-session.ts:88]()

### AdvisorRuntime
An autonomous guidance subsystem integrated with `AgentSession` that provides:

- Background monitoring of transcript costs and resource loads.
- Watchdog event generation analyzing session health and advising behaviors.
- Injection of proactive optimization advice, retries, or steering guards.

This subsystem enhances session robustness and user efficiency. Advisor configurations are discovered and loaded [packages/coding-agent/src/sdk.ts:48-51]().

Sources: [packages/coding-agent/src/sdk.ts:48-51]()

### TurnRecovery
A robust retry and fallback mechanism for agent turns that:

- Classifies errors as retryable or not (rate limits, transient failures).
- Applies exponential backoff and fallback chain transitions.
- Guards against infinite wait loops (empty stops, thinking-loops).
- Fallback chains are used when a model's provider has no usable credential [packages/coding-agent/CHANGELOG.md:35-35]().

Sources: [packages/coding-agent/CHANGELOG.md:35-35]()

---

## Protocols & Operational Modes

### ACP (Agent Client Protocol)
ACP is a binary protocol designed to embed and control agent sessions from client editors or IDEs with low latency and strict permission bridging.

- Used for editor integrations and permission-hardened IPC.
- The `acp-agent` is the entry point for this mode.

Sources: `packages/coding-agent/src/modes/acp/acp-agent.ts`

### RPC (Remote Procedure Call)
A JSON-based protocol providing headless agent control, including request/response and streaming events.

- Used by IDE extensions, bots (e.g., robomp), and remote scripting.
- The `rpc-mode` module handles the RPC server and client interactions.

Sources: `packages/coding-agent/src/modes/rpc/rpc-mode.ts`

### MCP (Model Context Protocol)
An open protocol facilitating AI model connections to external tools and data sources via stdio, HTTP, or SSE.

- Supports tool bridging with fine-grained control and OAuth discovery.
- Managed by `MCPManager` for lifecycle and tool bridge integration [packages/coding-agent/src/sdk.ts:158-162]().

Sources: [packages/coding-agent/src/sdk.ts:158-162]()

---

## Native Performance Layer Components

### pi-iso
Rust crate providing cross-platform filesystem isolation, including:

- Worktree clones.
- FUSE overlays.
- APFS snapshot-based isolation.

Enables spawning subagents with sanitized filesystem views to prevent side-effects. Isolated tasks on `fuse-overlayfs` are managed to prevent resource leaks [packages/coding-agent/CHANGELOG.md:37-37]().

Sources: [packages/coding-agent/CHANGELOG.md:37-37]()

### pi-natives
Rust N-API library implementing native text processing, OS bindings, and VCS operations:

- grep, glob, fd, diff and similar tools.
- Git bindings, platform API integrations.
- Shared via N-API to TypeScript runtime.

Sources: `crates/pi-natives/src/lib.rs`

### pi-shell
Rust bindings and internal implementation for embedded shell execution:

- PTY management.
- Job control, process lifecycle.
- Seamless streaming output integration.

Sources: `crates/pi-shell/src/lib.rs`

### pi-edit
Rust crate implementing editing modes integrated with agent tools:

- Hashline mode with stable line hashes for incremental edits.
- Patch and replace textual editing.
- AST-aware edits via tree-sitter.

References the editing logic that enables safe source modification in interactive sessions. The `EditStore` is used for managing edits [packages/coding-agent/src/session/agent-session.ts:97]().

Sources: [packages/coding-agent/src/session/agent-session.ts:97]()

---

## Advanced Packages and Tools

### omptype
A high-performance schema validation library designed for fast and compact data validation as a substitute for heavier tools like zod.

Sources: `packages/omptype/package.json`

### mnemopi
An autonomous memory system with embedding vector stores supporting long-term session memory, recall, and consolidation. The `Hindsight` memory backend allows for global scope memories [packages/coding-agent/CHANGELOG.md:7-7]().

Sources: [packages/coding-agent/CHANGELOG.md:7-7]()

### metaharness
Benchmark orchestration and testing harness powered by SQLite and React UI for agent performance evaluation.

Sources: `packages/metaharness/package.json`

### snapcompact
Snapshot-based structural conversation compaction engine designed for concise, consistent conversation state pruning while preserving replayability. `snapcompact` handles image-omitted placeholders and context reduction [packages/coding-agent/CHANGELOG.md:27-28]().

Sources: [packages/coding-agent/CHANGELOG.md:27-28]()

---

## Internal System URL Scheme: xdev / resolve devices

The system uses a special internal protocol scheme `xd://` for virtual URLs identifying devices, embedded resources, and specialized data nodes such as:

- Browser and browser-relay nodes.
- Embedding stores (mnemopi).
- Image question answering endpoints.

This abstraction enables uniform tooling interfaces for heterogeneous resources. The `stripXdUrlPrefix` utility is used to process these URLs [packages/coding-agent/src/sdk.ts:150]().

Sources: [packages/coding-agent/src/sdk.ts:150]()

---

## Natural Language to Code Entity Mapping Diagrams

### AI Model Integration Pipeline

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserPrompt["UserPrompt"]
        ModelRole["ModelRole"]
        StreamOutput["StreamOutput"]
    end

    subgraph CodeEntitySpace
        AgentSession["AgentSession"]
        ModelRegistry["ModelRegistry"]
        AIProviderClient["AIProviderClient"]
        AssistantMessageEventStream["AssistantMessageEventStream"]
    end

    UserPrompt -->|trigger| AgentSession
    ModelRole -->|queries| AgentSession
    AgentSession -->|queries| ModelRegistry
    ModelRegistry -->|provides| AIProviderClient
    AIProviderClient -->|emits| AssistantMessageEventStream
    AssistantMessageEventStream -->|consumed by| AgentSession
    AgentSession -->|produces| StreamOutput
```

Sources: [packages/coding-agent/src/session/agent-session.ts:1-178](), [packages/coding-agent/src/config/model-registry.ts:68](), [packages/ai/CHANGELOG.md:1-1]()

---

### Advanced Subsystems and Autonomous Components

```mermaid
graph TD
    subgraph NaturalLanguageSpace
        RawTranscript["RawTranscript"]
        SensitiveCode["SensitiveCode"]
        MemoryQuery["MemoryQuery"]
    end

    subgraph CodeEntitySpace
        SecretObfuscator["SecretObfuscator"]
        SanitizedContext["SanitizedContext"]
        AgentSession["AgentSession"]
        CompactionEngine["CompactionEngine"]
        MnemopiRuntime["MnemopiRuntime"]
        AdvisorRuntime["AdvisorRuntime"]
    end

    RawTranscript -->|redacted by| SecretObfuscator
    SensitiveCode -->|masked by| SecretObfuscator
    SecretObfuscator --> SanitizedContext

    AgentSession -->|triggers| CompactionEngine
    AgentSession -->|queries| MnemopiRuntime
    AdvisorRuntime -->|injects guidance| AgentSession
```

Sources: [packages/coding-agent/src/session/agent-session.ts:88](), [packages/coding-agent/src/session/agent-session.ts:50-56](), [packages/coding-agent/src/sdk.ts:48-51]()

---

## Comprehensive Glossary Table

| Term | Definition | Code Location / Pointer |
|---|---|---|
| **ACP** | Agent Client Protocol for embedding agent communication in editors with low-latency IPC. | `packages/coding-agent/src/modes/acp/acp-agent.ts` |
| **AdvisorRuntime** | Background autonomous guidance, cost tracking, and watchdogs for sessions. | [packages/coding-agent/src/sdk.ts:48-51]() |
| **AgentSession** | Core class managing agent state, conversation, compaction, and tool orchestration. | [packages/coding-agent/src/session/agent-session.ts:1-178]() |
| **AssistantMessageEventStream** | Unified asynchronous event stream normalizing AI model output events. | [packages/ai/CHANGELOG.md:1-1]() |
| **Compaction** | Conversation summarization/pruning to respect token context limits. | [packages/coding-agent/src/session/agent-session.ts:50-56]() |
| **hashline** | Stable line addressing edit mode using line content hashes to prevent drift. | [packages/tui/src/tui.ts:18-19]() |
| **MCP** | Model Context Protocol enabling AI tool bridging over stdio/HTTP/SSE. | [packages/coding-agent/src/sdk.ts:158-162]() |
| **Metaharness** | Benchmark orchestration and agent performance evaluation framework. | `packages/metaharness/package.json` |
| **Mnemopi** | Autonomous session memory system with embedding vectors and recall capabilities. | [packages/coding-agent/CHANGELOG.md:7-7]() |
| **Model Registry** | Configuration registry mapping logical model roles to provider implementations. | [packages/coding-agent/src/config/model-registry.ts:68]() |
| **omptype** | Fast and compact schema validation library for structured data. | `packages/omptype/package.json` |
| **pi-iso** | Filesystem isolation crate for sandboxed agent subexecutions. | [packages/coding-agent/CHANGELOG.md:37-37]() |
| **pi-natives** | Rust N-API native extensions delivering shell, OS, and text processing capabilities. | `crates/pi-natives/src/lib.rs` |
| **pi-shell** | Shell execution and PTY management implementation via Rust N-API. | `crates/pi-shell/src/lib.rs` |
| **pi-edit** | Source code editing modes with hashline validation and AST integration. | [packages/coding-agent/src/session/agent-session.ts:97]() |
| **ProviderInFlightLease** | Synchronization and quota management for concurrent AI requests and credential rotation. | [packages/ai/CHANGELOG.md:42-42]() |
| **RetryFallbackChains** | Error classification, retries with backoff, and provider fallback chaining for robustness. | [packages/coding-agent/CHANGELOG.md:35-35]() |
| **RPC** | JSON-based remote procedure call protocol enabling agent control and event streaming. | `packages/coding-agent/src/modes/rpc/rpc-mode.ts` |
| **SecretObfuscator** | Security pipeline redacting secrets in shared session exports and logs. | [packages/coding-agent/src/session/agent-session.ts:88]() |
| **Snapcompact** | Snapshot-based conversation compaction engine for efficient token budget usage. | [packages/coding-agent/CHANGELOG.md:27-28]() |
| **TranscriptContainer** | Terminal UI component rendering the interactive transcript and overlays. | [packages/tui/src/tui.ts:1-14]() |
| **TTSR** | Token Threshold Summary Ratio controlling auto-compaction thresholds. | [packages/coding-agent/src/config/settings.ts:1-1]() |
| **xdev / resolve devices** | Internal virtual URL scheme `xd://` for device, embedding and resource routing. | [packages/coding-agent/src/sdk.ts:150]() |

Sources:  
[packages/coding-agent/src/session/agent-session.ts:1-178]()  
[packages/tui/src/tui.ts:18-19]()  
[packages/coding-agent/src/session/agent-session.ts:50-56]()  
[packages/coding-agent/src/config/settings.ts:1-1]()  
[packages/ai/CHANGELOG.md:1-1]()  
[packages/tui/src/tui.ts:1-14]()  
[packages/coding-agent/src/session/agent-session.ts:88]()  
[packages/coding-agent/src/sdk.ts:48-51]()  
[packages/coding-agent/CHANGELOG.md:35-35]()  
[packages/coding-agent/src/sdk.ts:158-162]()  
`packages/metaharness/package.json`  
[packages/coding-agent/CHANGELOG.md:7-7]()  
[packages/coding-agent/src/config/model-registry.ts:68]()  
`packages/omptype/package.json`  
[packages/coding-agent/CHANGELOG.md:37-37]()  
`crates/pi-natives/src/lib.rs`  
`crates/pi-shell/src/lib.rs`  
[packages/coding-agent/src/session/agent-session.ts:97]()  
[packages/ai/CHANGELOG.md:42-42]()  
[packages/coding-agent/CHANGELOG.md:27-28]()  
[packages/coding-agent/src/sdk.ts:150]()