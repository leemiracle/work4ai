<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 17 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/references/terminology.md](.agents/references/terminology.md)
- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [pyproject.toml](pyproject.toml)
- [site/src/config/tags.yml](site/src/config/tags.yml)
- [strands-ts/package.json](strands-ts/package.json)
- [strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts](strands-ts/src/context-manager/__tests__/retrieval-tool.test.ts)
- [strands-ts/src/context-manager/__tests__/stash-integration.test.ts](strands-ts/src/context-manager/__tests__/stash-integration.test.ts)
- [strands-ts/src/context-manager/__tests__/stash.test.ts](strands-ts/src/context-manager/__tests__/stash.test.ts)
- [strands-ts/src/context-manager/retrieval-tool.ts](strands-ts/src/context-manager/retrieval-tool.ts)
- [strands-ts/src/context-manager/stash.ts](strands-ts/src/context-manager/stash.ts)
- [strands-ts/src/context-manager/strategies/offload/drop.ts](strands-ts/src/context-manager/strategies/offload/drop.ts)
- [team/DECISIONS.md](team/DECISIONS.md)

</details>



This page defines key terms, jargon, abbreviations, and domain-specific concepts used within the Strands Agents SDK codebase. It provides technical definitions and code pointers for onboarding engineers.

## Agent

The core abstraction for an AI entity that can reason, use tools, and manage a conversation. Agents are designed to be flexible and extensible, supporting various model providers and interaction patterns.

*   **TypeScript:** The `Agent` class [`strands-ts/src/agent/agent.ts:126-150`]() is the primary entry point, managing conversation history, tool execution via `ToolRegistry` [`strands-ts/src/agent/agent.ts:36-36`](), and model interactions.
*   **Python:** The `Agent` class [`strands-py/src/strands/agent/agent.py:145-145`]() orchestrates the ReAct loop and handles model interactions via the `Model` abstraction [`strands-py/src/strands/agent/agent.py:64-64`].

Sources:
* [`strands-ts/src/agent/agent.ts:36-150`]()
* [`strands-py/src/strands/agent/agent.py:64-145`]()

## Agent Loop & ReAct Cycle

The core iterative loop executed by the agent to process inputs, invoke models, evaluate tool calls, and generate responses using the ReAct (Reason+Act) pattern.

*   **TypeScript:** Implemented within the execution methods of the `Agent` class [`strands-ts/src/agent/agent.ts:126-200`].
*   **Python:** Implemented in the agent event loop cycle [`strands-py/src/strands/agent/agent.py:200-280`].

Sources:
* [`strands-ts/src/agent/agent.ts:126-200`]()
* [`strands-py/src/strands/agent/agent.py:200-280`]()

## Agent-to-Agent (A2A) Protocol

A communication protocol enabling agents to interact with each other as services, allowing complex multi-agent architectures where agents expose capabilities and consume services.

*   **TypeScript:** Exports A2A utilities, including Express server bindings [`strands-ts/src/index.ts:83-90`].
*   **Dependency:** Powered by the `@a2a-js/sdk` package [`package-lock.json:21-30`].

Sources:
* [`strands-ts/src/index.ts:83-90`]()
* [`package-lock.json:21-30`]()

## Checkpoint

An experimental system for pausing and resuming agent execution at specific boundaries (e.g., after model calls or tool execution).

*   **TypeScript:** Managed via the `Checkpoint` class [`strands-ts/src/agent/agent.ts:112-112`]() and `CheckpointError` [`strands-ts/src/agent/agent.ts:107-107`].
*   **Python:** Integrated into the execution loop for fine-grained pausing and resumption.

Sources:
* [`strands-ts/src/agent/agent.ts:107-112`]()

## Conversation Manager

A component responsible for managing conversation history, enforcing context window limits, and handling token budgeting through strategies like sliding windows or summarization.

*   **TypeScript:** Base class `ConversationManager` [`strands-ts/src/agent/agent.ts:48-48`]() extended by `SlidingWindowConversationManager` [`strands-ts/src/agent/agent.ts:45-45`], `SummarizingConversationManager` [`strands-ts/src/agent/agent.ts:46-46`], and `NullConversationManager` [`strands-ts/src/agent/agent.ts:47-47`].
*   **Python:** Implements comparable conversation pruning and summarization strategies.

Sources:
* [`strands-ts/src/agent/agent.ts:45-48`]()

## Effort

A configuration parameter that adjusts the agent's reasoning depth or model computation budget during harness assembly and prompt construction.

Sources:
* [`README.md:39-45`]()

## Harness

A batteries-included factory pattern (`create_harness` / `createHarness`) that assembles a fully configured agent with optimized defaults for models, tools, memory, sessions, and context management.

*   **Python:** Assembled via `create_harness` [`README.md:75-77`].
*   **TypeScript:** Assembled via `createHarness` [`README.md:88-90`].

Sources:
* [`README.md:75-90`]()

## HookableEvent / TypedEvent

Base classes for events intercepted and modified by hooks within the agent lifecycle, supporting custom logic injection at execution points.

*   **TypeScript:** `HookableEvent` [`strands-ts/src/hooks/events.ts:80-80`]() serves as base for events like `BeforeInvocationEvent` [`strands-ts/src/hooks/events.ts:77-77`]() and `AfterToolCallEvent` [`strands-ts/src/hooks/events.ts:75-75`].
*   **Python:** Uses equivalent typed event hierarchies for plugin dispatch and telemetry.

Sources:
* [`strands-ts/src/hooks/events.ts:75-80`]()

## Intervention System & Actions

A policy enforcement and human oversight framework that can intercept agent actions. Intervention handlers evaluate executions and return specific **Intervention Actions**: `proceed`, `deny`, `guide`, `confirm`, or `transform`.

*   **TypeScript:** Managed by `InterventionHandler` [`strands-ts/src/agent/agent.ts:41-41`]() and `InterventionRegistry` [`strands-ts/src/agent/agent.ts:42-42`], with vended implementations like `hitl` [`strands-ts/src/index.ts:123-126`]() and `steering` [`strands-ts/src/index.ts:127-130`].
*   **Python:** Registers interceptors across tool calls and model responses.

Sources:
* [`strands-ts/src/agent/agent.ts:41-42`]()
* [`strands-ts/src/index.ts:123-130`]()

## InvocationState

Ephemeral, per-invocation state threaded through hooks and tools, shared by reference for a single `invoke()` or turn execution.

*   **TypeScript:** Defined in agent types [`strands-ts/src/types/agent.ts:4-4`]() and passed through invocation flows [`strands-ts/src/agent/agent.ts:6-6`].
*   **Python:** Maintained in execution contexts during agent turns.

Sources:
* [`strands-ts/src/types/agent.ts:4-4`]()
* [`strands-ts/src/agent/agent.ts:6-6`]()

## MCP (Model Context Protocol) & MRTR

A standard protocol for agents to discover and interact with external tools and services. **MRTR** (MCP Router) refers to a vended tool that fans out tool discovery and execution requests across multiple registered MCP servers.

*   **TypeScript:** `McpClient` [`strands-ts/src/agent/agent.ts:27-27`]() connects to MCP servers to ingest tools into the agent's `ToolList` [`strands-ts/src/agent/agent.ts:134-134`].
*   **Python:** Supported via `MCPClient` [`strands-py/src/strands/tools/mcp/mcp_client.py:1-1`].

### MCP Client Connection State

```mermaid
stateDiagram
    direction LR
    [*] --> Disconnected : "Initial state"
    Disconnected --> Connecting : "connect() called"
    Connecting --> Connected : "Connection successful"
    Connecting --> Failed : "Connection failed"
    Connected --> Disconnected : "disconnect() called or connection lost"
    Failed --> Disconnected : "reset() called"
    Connected --> RefreshingTools : "Tools changed notification"
    RefreshingTools --> Connected : "Tools refreshed"
    RefreshingTools --> Failed : "Tool refresh failed"
```

Sources:
* [`strands-ts/src/agent/agent.ts:27-134`]()
* [`strands-py/src/strands/tools/mcp/mcp_client.py:1-1`]()

## Model

An abstraction representing a large language model (LLM) across multiple provider backends.

*   **TypeScript:** `Model` base class [`strands-ts/src/models/model.ts:32-32`]() implemented by `BedrockModel` [`strands-ts/src/models/bedrock.ts:11-11`], `AnthropicModel` [`strands-ts/src/models/anthropic.ts:1-1`], and `GoogleModel` [`strands-ts/src/models/google/model.ts:1-1`].
*   **Python:** `Model` base class [`strands-py/src/strands/models/model.py:37-37`]() implemented by `BedrockModel` [`strands-py/src/strands/models/bedrock.py:87-87`]() and `AnthropicModel` [`strands-py/src/strands/models/anthropic.py:1-1`].

Sources:
* [`strands-ts/src/models/model.ts:32-32`]()
* [`strands-py/src/strands/models/model.py:37-37`]()

## Sandbox

An isolated execution environment used by containerized or sandboxed tools like `bash` or `file-editor`.

*   **TypeScript:** Provides `DockerSandbox` [`strands-ts/src/index.ts:151-154`]() and `SshSandbox` [`strands-ts/src/index.ts:155-158`].
*   **Python:** Implements equivalent container and remote execution sandboxing for code safety.

Sources:
* [`strands-ts/src/index.ts:151-158`]()

## Session Manager & Snapshot

A **Session Manager** persists and restores an agent's state across invocations using storage backends like S3 storage [`strands-ts/src/index.ts:91-94`]. A **Snapshot** is the serialized representation of this complete state at a given timestamp (`SNAPSHOT_SCHEMA_VERSION` [`strands-ts/src/index.ts:23-23`], `Snapshot` type [`strands-ts/src/index.ts:24-24`]).

Sources:
* [`strands-ts/src/index.ts:23-94`]()

## Stash

L1 durable storage for content offloaded from the context window by the context manager, allowing agents to retrieve original payloads on demand via retrieval tools.

*   **TypeScript:** Implemented via the `Stash` class [`strands-ts/src/context-manager/stash.ts:41-41`].

### Stash Data Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        "AgentContext"["Agent Context Window"]
        "ContextManager"["Context Manager Offloader"]
        "RetrievalTool"["Retrieval Tool Search"]
    end

    subgraph "Code Entity Space"
        "StashClass"["strands-ts/src/context-manager/stash.ts::Stash"]
        "StorageBackend"["strands-ts/src/storage/storage.ts::Storage"]
    end

    "AgentContext" -->|"Offloads block"| "ContextManager"
    "ContextManager" -->|"Calls store()"| "StashClass"
    "StashClass" -->|"Persists bytes"| "StorageBackend"
    "RetrievalTool" -->|"Calls retrieve()"| "StashClass"
```

Sources:
* [`strands-ts/src/context-manager/stash.ts:41-41`]()

## Tool, Vended Tools & Vended Plugins

A **Tool** is an executable function capability [`strands-ts/src/tools/tool.ts:28-28`](). **Vended Tools** and **Vended Plugins** are pre-built, production-ready components bundled with the SDKs (e.g., `notebook`, `file-editor`, `bash`, `skills`, `goal`, `context-offloader`).

Sources:
* [`strands-ts/src/tools/tool.ts:28-28`]()
* [`strands-ts/package.json:59-138`]()

## Architectural Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        "AgentLoop"["Agent Execution Loop"]
        "ModelInference"["Model Provider Call"]
        "ContextOffload"["Context Offload & Stash"]
    end

    subgraph "Code Entity Space"
        "AgentImpl"["strands-ts/src/agent/agent.ts::Agent"]
        "ModelImpl"["strands-ts/src/models/model.ts::Model"]
        "StashImpl"["strands-ts/src/context-manager/stash.ts::Stash"]
    end

    "AgentLoop" --> "AgentImpl"
    "ModelInference" --> "ModelImpl"
    "ContextOffload" --> "StashImpl"
```

Sources:
* [`strands-ts/src/agent/agent.ts:126-150`]()
* [`strands-ts/src/models/model.ts:32-32`]()
* [`strands-ts/src/context-manager/stash.ts:41-41`]()