<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/minimax-code · page 2 Agent Core Architecture · fetched 2026-12-14 -->

# Agent Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/agent-core/src/pi-turn-runner/hooks.ts](packages/agent-core/src/pi-turn-runner/hooks.ts)
- [packages/agent-core/src/pi-turn-runner/llm.ts](packages/agent-core/src/pi-turn-runner/llm.ts)
- [packages/agent-core/src/pi-turn-runner/turn.ts](packages/agent-core/src/pi-turn-runner/turn.ts)
- [packages/agent-core/test/unit/pi-turn-runner/llm-retry.test.ts](packages/agent-core/test/unit/pi-turn-runner/llm-retry.test.ts)
- [packages/shared/src/llm-error-classifier.ts](packages/shared/src/llm-error-classifier.ts)

</details>



This page provides a high-level overview of the core components within the `packages/agent-core` package, which forms the heart of the MiniMax coding agent's execution engine. It covers the agent's turn runner, protocol types, tool management, and the event bridging mechanism. Each section briefly introduces the concept and links to a dedicated child page for in-depth technical details.

The `packages/agent-core` package is designed as a pure TypeScript core, intentionally avoiding side effects like direct filesystem access, process spawning, or HTTP serving. These host-dependent I/O capabilities are delegated to runtime packages such as `local-runtime` or `cloud-runtime` `[packages/agent-core/src/index.ts:1-15]()`. This clear separation ensures that agent logic remains portable and highly testable.

Sources:
- `[packages/agent-core/src/index.ts:1-15]()`

## Pi Turn Runner

The Pi Turn Runner orchestrates the execution loop for a single agent "turn." It manages state initialization via `turnState` `[packages/agent-core/src/pi-turn-runner/turn.ts:122-168]`, coordinates hooks (`PiBeforeLlmCallHook`, etc.) `[packages/agent-core/src/pi-turn-runner/hooks.ts:155-157]`, handles model request configuration through `composeStreamFn` `[packages/agent-core/src/pi-turn-runner/llm.ts:22-53]`, and oversees recovery and retry behavior. 

For details, see [Pi Turn Runner](#2.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        AT["Agent Turn Execution"] --> TH["Turn State & Hooks"]
        AT --> LC["LLM Streaming & Retry"]
    end
    subgraph "Code Entity Space"
        TH --> T["turnState (packages/agent-core/src/pi-turn-runner/turn.ts)"]
        TH --> H["PiBeforeLlmCallHook (packages/agent-core/src/pi-turn-runner/hooks.ts)"]
        LC --> L["composeStreamFn (packages/agent-core/src/pi-turn-runner/llm.ts)"]
        LC --> R["withLLMRetry (packages/agent-core/src/pi-turn-runner/llm-retry.ts)"]
    end
```
Sources:
- `[packages/agent-core/src/pi-turn-runner/agent.ts:1-117]()`
- `[packages/agent-core/src/pi-turn-runner/turn.ts:122-168]()`
- `[packages/agent-core/src/pi-turn-runner/llm.ts:22-53]()`
- `[packages/agent-core/src/pi-turn-runner/hooks.ts:155-157]()`

## Protocol and Event Model

The protocol and event model defines shared contracts for agent communication, runtime messages, error reasons (`LLM_ERROR_REASONS`) `[packages/shared/src/llm-error-classifier.ts:32-51]`, and context usage accounting. These types ensure consistent telemetry and state exchange across the core and upper runtime layers.

For details, see [Protocol and Event Model](#2.2).

```mermaid
graph TD
    subgraph "Natural Language Space"
        PEM["Protocol and Event Model"] --> AMS["Agent Message Schemas"]
        PEM --> RES["Runtime Event Schemas"]
        PEM --> CUA["Context Usage Accounting"]
    end
    subgraph "Code Entity Space"
        PEM --> PL["packages/protocol/src/local.ts"]
        PEM --> EC["LLM_ERROR_REASONS (packages/shared/src/llm-error-classifier.ts)"]
    end
```
Sources:
- `[packages/agent-core/package.json:13-22]()`
- `[packages/protocol/src/local.ts:1-100]()`
- `[packages/shared/src/llm-error-classifier.ts:32-51]()`

## Event Bridge

The Event Bridge translates low-level internal runtime events into structured UI-facing events. It handles runtime warnings, display sanitization, and maps hook actions to readable transcript updates, bridging the gap between agent core operations and user interfaces.

For details, see [Event Bridge](#2.3).

```mermaid
graph TD
    subgraph "Natural Language Space"
        IRE["Internal Runtime Events"] --> EB["Event Bridge Transformation"]
        EB --> CON["Converters"]
        EB --> SAN["Display Sanitization"]
        EB --> UIE["UI-Facing Events"]
    end
    subgraph "Code Entity Space"
        EB --> EBI["packages/agent-core/src/event-bridge/index.ts"]
    end
```
Sources:
- `[packages/agent-core/package.json:24-27]()`
- `[packages/agent-core/src/event-bridge/index.ts:1-50]()`

## Tool Definition and Binding

Tools are declared, validated, and bound for agent usage within `packages/agent-core/src/tools`. This layer manages tool schemas, execution environments (such as bash subprocess bindings), and input parameters.

For details, see [Tool Definition and Binding](#2.4).

```mermaid
graph TD
    subgraph "Natural Language Space"
        TD["Tool Definition & Binding"] --> DEF["Schema Definition"]
        TD --> BIN["Runtime Binding"]
        TD --> BASH["Subprocess Environment"]
    end
    subgraph "Code Entity Space"
        TD --> TIDX["packages/agent-core/src/tools/index.ts"]
        TD --> BSE["packages/agent-core/src/bash-subprocess-env.ts"]
        TD --> PR["packages/agent-core/src/prompt-read.ts"]
    end
```
Sources:
- `[packages/agent-core/package.json:32-43]()`
- `[packages/agent-core/src/tools/index.ts:1-40]()`

---

