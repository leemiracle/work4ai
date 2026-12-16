<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · page 2 Core Architecture · fetched 2026-11-19 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/coding-agent/docs/extensions.md](packages/coding-agent/docs/extensions.md)
- [packages/coding-agent/examples/extensions/README.md](packages/coding-agent/examples/extensions/README.md)
- [packages/coding-agent/src/core/agent-session.ts](packages/coding-agent/src/core/agent-session.ts)
- [packages/coding-agent/src/core/extensions/index.ts](packages/coding-agent/src/core/extensions/index.ts)
- [packages/coding-agent/src/core/extensions/loader.ts](packages/coding-agent/src/core/extensions/loader.ts)
- [packages/coding-agent/src/core/extensions/runner.ts](packages/coding-agent/src/core/extensions/runner.ts)
- [packages/coding-agent/src/core/extensions/types.ts](packages/coding-agent/src/core/extensions/types.ts)
- [packages/coding-agent/src/core/index.ts](packages/coding-agent/src/core/index.ts)
- [packages/coding-agent/src/core/sdk.ts](packages/coding-agent/src/core/sdk.ts)
- [packages/coding-agent/src/index.ts](packages/coding-agent/src/index.ts)
- [packages/coding-agent/src/modes/interactive/interactive-mode.ts](packages/coding-agent/src/modes/interactive/interactive-mode.ts)
- [packages/coding-agent/src/modes/print-mode.ts](packages/coding-agent/src/modes/print-mode.ts)
- [packages/coding-agent/src/modes/rpc/rpc-mode.ts](packages/coding-agent/src/modes/rpc/rpc-mode.ts)
- [packages/coding-agent/test/extensions-discovery.test.ts](packages/coding-agent/test/extensions-discovery.test.ts)
- [packages/coding-agent/test/extensions-runner.test.ts](packages/coding-agent/test/extensions-runner.test.ts)

</details>



## Purpose and scope

This page maps the main runtime layers that connect model streaming, the agent, coding-agent sessions, and user-facing modes. It is an architectural overview; follow the child pages for implementation details. `AgentSession` is shared across run modes, while each mode adds its own I/O layer. [packages/coding-agent/src/core/agent-session.ts:1-14]()

Sources: [packages/coding-agent/src/core/agent-session.ts:1-14]()

### Layered Architecture Overview

At a high level, `pi-agent-core` supplies the agent abstraction, `pi-ai` supplies model-streaming functionality, and `pi-coding-agent` composes those pieces with session persistence, tools, and runtime services. The SDK sets `streamSimple` as the default stream function while keeping the agent core provider-agnostic. [packages/coding-agent/src/core/sdk.ts:1-7](), [packages/coding-agent/src/core/sdk.ts:43-46]()

Interactive, print, and RPC modes provide different I/O surfaces around an `AgentSession` or its runtime. Interactive mode delegates business logic to `AgentSession`; print mode sends prompts and writes results, and RPC mode exchanges JSON commands and events. [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/modes/print-mode.ts:1-7](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11]()

Sources: [packages/coding-agent/src/core/sdk.ts:1-7,43-46](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/modes/print-mode.ts:1-7](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11]()

### System Component Diagram

The diagram connects user-facing responsibilities to code entities. The SDK composes `Agent`, `AgentSession`, `SessionManager`, tools, and model-runtime services; interactive mode provides the terminal-facing layer. [packages/coding-agent/src/core/sdk.ts:2-26](), [packages/coding-agent/src/core/sdk.ts:29-40](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4]()

System Component Overview

```mermaid
graph TD
    subgraph Interface["Interface"]
        InteractiveMode["interactive-mode.ts"]
        PrintMode["print-mode.ts"]
        RpcMode["rpc-mode.ts"]
    end

    subgraph CodingAgent["Coding Agent"]
        AgentSession["AgentSession"]
        SessionManager["SessionManager"]
        ModelRuntime["ModelRuntime"]
        ToolFactories["createCodingTools"]
    end

    subgraph AgentCore["Agent Core"]
        Agent["Agent"]
        StreamFn["StreamFn"]
    end

    subgraph AI["AI Abstraction"]
        StreamSimple["streamSimple"]
    end

    InteractiveMode --> AgentSession
    PrintMode --> AgentSession
    RpcMode --> AgentSession
    AgentSession --> Agent
    AgentSession --> SessionManager
    AgentSession --> ModelRuntime
    AgentSession --> ToolFactories
    Agent --> StreamFn
    StreamFn --> StreamSimple
```

Sources: [packages/coding-agent/src/core/sdk.ts:2-7,19-26,29-46](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/modes/print-mode.ts:1-7](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11]()

---

### Core Subsystems

#### <a id="2.1"></a>2.1 Agent Loop and Agent Core (pi-agent-core)

`@earendil-works/pi-agent-core` provides the `Agent` abstraction and `StreamFn` contract used by the coding-agent layer. The SDK installs `streamSimple` as a default, preserving the separation between agent core and the `pi-ai` compatibility streaming function. [packages/coding-agent/src/core/sdk.ts:2-4](), [packages/coding-agent/src/core/sdk.ts:43-46]()

For details, see [Agent Loop and Agent Core (pi-agent-core)](#2.1).

Sources: [packages/coding-agent/src/core/sdk.ts:2-4,43-46]()

#### <a id="2.2"></a>2.2 AgentSession and Session Lifecycle

`AgentSession` is the shared coding-agent abstraction for agent state, session persistence, model and thinking-level management, compaction, bash execution, and session navigation. Interactive mode delegates business logic to it; print mode sends prompts through it, and RPC mode exposes its runtime through a JSON protocol. [packages/coding-agent/src/core/agent-session.ts:1-14](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/modes/print-mode.ts:130-146](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11]()

For details, see [AgentSession and Session Lifecycle](#2.2).

Sources: [packages/coding-agent/src/core/agent-session.ts:1-14](), [packages/coding-agent/src/modes/interactive/interactive-mode.ts:1-4](), [packages/coding-agent/src/modes/print-mode.ts:130-146](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:1-11]()

#### <a id="2.3"></a>2.3 Session Management and Compaction

`AgentSession` composes compaction operations with `SessionManager` and session-entry types. This child page covers the persistence format, session tree operations, and compaction behavior in detail. [packages/coding-agent/src/core/agent-session.ts:69-81](), [packages/coding-agent/src/core/agent-session.ts:126-134]()

For details, see [Session Management and Compaction](#2.3).

Sources: [packages/coding-agent/src/core/agent-session.ts:69-81,126-134]()

#### <a id="2.4"></a>2.4 Built-in Tools

The SDK imports and exports tool factories for coding and read-only tool sets, including `createBashTool`, `createEditTool`, `createReadTool`, and `createWriteTool`. `AgentSession` also imports `createAllToolDefinitions` and bash-execution support. [packages/coding-agent/src/core/sdk.ts:29-40](), [packages/coding-agent/src/core/sdk.ts:135-148](), [packages/coding-agent/src/core/agent-session.ts:65-67](), [packages/coding-agent/src/core/agent-session.ts:150-152]()

For details, see [Built-in Tools](#2.4).

Sources: [packages/coding-agent/src/core/sdk.ts:29-40,135-148](), [packages/coding-agent/src/core/agent-session.ts:65-67,150-152]()

#### <a id="2.5"></a>2.5 Schema Validation (pi-schema)

Tool and extension interfaces include schema-related types: extension tool parameters use `TSchema` and `Static` typing, and the extension documentation describes schema definitions for tool parameters. This child page covers the `pi-schema` package and its validation APIs. [packages/coding-agent/src/core/extensions/types.ts:59-60](), [packages/coding-agent/docs/extensions.md:89-103]()

For details, see [Schema Validation (pi-schema)](#2.5).

Sources: [packages/coding-agent/src/core/extensions/types.ts:59-60](), [packages/coding-agent/docs/extensions.md:89-103]()

---

### Data Flow: Natural Language to Tool Execution

This diagram follows the user prompt from an I/O mode into `AgentSession` and the agent/streaming boundary. It shows the main code entities without implying provider-internal behavior. [packages/coding-agent/src/core/agent-session.ts:1-14](), [packages/coding-agent/src/core/sdk.ts:2-4,43-46](), [packages/coding-agent/src/modes/print-mode.ts:130-146]()

Data Flow: Prompt to Agent and Stream

```mermaid
sequenceDiagram
    participant User as "User prompt"
    participant Mode as "runPrintMode"
    participant Session as "AgentSession.prompt"
    participant Agent as "Agent"
    participant Stream as "StreamFn"
    participant AI as "streamSimple"

    User->>Mode: "initialMessage"
    Mode->>Session: "prompt(initialMessage)"
    Session->>Agent: "agent lifecycle"
    Agent->>Stream: "model stream request"
    Stream->>AI: "default stream function"
    AI-->>Stream: "stream result"
    Stream-->>Agent: "stream events"
    Agent-->>Session: "agent events"
    Session-->>Mode: "session state and events"
```

Sources: [packages/coding-agent/src/core/agent-session.ts:1-14](), [packages/coding-agent/src/core/sdk.ts:2-4,43-46](), [packages/coding-agent/src/modes/print-mode.ts:130-146]()

### Key Interfaces and Types

| Entity | Package or layer | Role |
| :--- | :--- | :--- |
| `Agent` | `pi-agent-core` | Agent abstraction consumed by the coding-agent SDK. [packages/coding-agent/src/core/sdk.ts:2-2]() |
| `StreamFn` | `pi-agent-core` | Streaming function contract accepted by the agent layer. [packages/coding-agent/src/core/sdk.ts:2-4]() |
| `streamSimple` | `pi-ai` | Default streaming function installed by the SDK. [packages/coding-agent/src/core/sdk.ts:43-46]() |
| `AgentSession` | `pi-coding-agent` | Shared session and lifecycle abstraction used by run modes. [packages/coding-agent/src/core/agent-session.ts:1-14]() |
| `SessionManager` | `pi-coding-agent` | Session management dependency used by `AgentSession` and the SDK. [packages/coding-agent/src/core/agent-session.ts:126-134](), [packages/coding-agent/src/core/sdk.ts:19-20]() |
| `AgentSessionRuntime` | `pi-coding-agent` | Runtime host used by print and RPC modes. [packages/coding-agent/src/modes/print-mode.ts:10-10](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:15-15]() |

Sources: [packages/coding-agent/src/core/sdk.ts:2-4,19-20,43-46](), [packages/coding-agent/src/core/agent-session.ts:1-14,126-134](), [packages/coding-agent/src/modes/print-mode.ts:10-10](), [packages/coding-agent/src/modes/rpc/rpc-mode.ts:15-15]()

---

