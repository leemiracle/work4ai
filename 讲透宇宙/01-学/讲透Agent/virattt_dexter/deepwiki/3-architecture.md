<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 3 Architecture · fetched 2026-11-13 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)

</details>



This document provides a comprehensive overview of Dexter's system architecture, design patterns, and component interactions. It explains how the autonomous financial research agent is structured to support iterative reasoning, tool execution, and multi-interface interaction.

For detailed information on specific subsystems, see:
- High-level component interaction: [System Overview](#3.1)
- Agent execution mechanics: [Agent Execution Flow](#3.2)
- Prompt construction: [Prompt System](#3.3)
- State tracking: [Scratchpad & Memory](#3.4)
- Tool invocation: [Tool Execution Architecture](#3.5)
- Context window management: [Context Management System](#3.6)
- Tool organization: [Tool System Architecture](#3.7)
- Multi-step workflows: [Skills System](#3.8)
- Model integration: [LLM Integration Architecture](#3.9)
- Real-time feedback: [Event System & Observability](#3.10)

## System Layers

Dexter implements a layered architecture that separates concerns between user interaction, agent logic, LLM abstraction, tool execution, and external services. The system is designed around the `Agent` class as the central orchestrator.

### Natural Language to Code Entity Mapping

The following diagram bridges the conceptual "Agent Loop" with the specific code entities that implement it.

**Diagram: Agent Logic Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["User Query"]
        Thinking["Thinking/Reasoning"]
        Action["Taking Action"]
        Observation["Observing Results"]
        Memory["Long-term Memory"]
    end

    subgraph "Code Entity Space"
        AgentClass["agent.ts<br/>Agent.run()"]
        PromptBuilder["prompts.ts<br/>buildSystemPrompt()"]
        ToolExec["tool-executor.ts<br/>AgentToolExecutor"]
        Scratch["scratchpad.ts<br/>Scratchpad"]
        MemMgr["memory/index.ts<br/>MemoryManager"]
    end

    UserQuery --> AgentClass
    Thinking --> PromptBuilder
    Action --> ToolExec
    Observation --> Scratch
    Memory --> MemMgr

    AgentClass -- "orchestrates" --> ToolExec
    AgentClass -- "manages" --> Scratch
    ToolExec -- "updates" --> Scratch
```
**Sources:** [src/agent/agent.ts:40-123](), [src/agent/tool-executor.ts:17-45](), [src/agent/scratchpad.ts:66-101]()

## Core Components

### Agent Class
The `Agent` class ([src/agent/agent.ts:40-233]()) is the core orchestrator. It manages the lifecycle of a request, from initial prompt construction to the iterative loop of tool calls and reasoning. It handles configuration for models, max iterations, and memory integration.

| Component | Code Identifier | Responsibility |
|-----------|-----------------|----------------|
| **Orchestrator** | `Agent` | Manages the main `while` loop, state transitions, and context overflow retries. |
| **Executor** | `AgentToolExecutor` | Handles concurrent and serial tool execution with approval gates. |
| **State** | `RunContext` | Holds mutable state (tokens, iteration count, scratchpad) for a single execution run. |
| **History** | `InMemoryChatHistory` | Manages multi-turn conversation context for prompt injection. |

**Sources:** [src/agent/agent.ts:52-75](), [src/agent/run-context.ts:1-20](), [src/utils/in-memory-chat-history.ts:1-35]()

### The Agent Iteration Loop
Dexter uses an iterative execution pattern. In each turn, the agent analyzes the current context, decides on tool calls, and processes observations. The loop includes micro-compaction and reasoning stripping to maintain context efficiency.

**Diagram: System Component Interaction**
```mermaid
graph LR
    subgraph "Input"
        CLI["CLI / WhatsApp"]
        History["InMemoryChatHistory"]
    end

    subgraph "Agent Core"
        Agent["Agent.run()"]
        Scratchpad["Scratchpad"]
        Micro["microcompact.ts"]
    end

    subgraph "LLM Layer"
        LLM["llm.ts<br/>callLlmWithMessages"]
        Model["Providers (OpenAI/Anthropic)"]
    end

    subgraph "Tools"
        Registry["Tool Registry"]
        Executor["AgentToolExecutor"]
    end

    CLI --> Agent
    History --> Agent
    Agent --> Micro
    Micro --> LLM
    LLM --> Model
    Model --> Agent
    Agent -- "if tool_calls" --> Executor
    Executor --> Registry
    Executor -- "record" --> Scratchpad
    Scratchpad -- "context" --> Agent
```
**Sources:** [src/agent/agent.ts:149-233](), [src/agent/microcompact.ts:1-15](), [src/agent/tool-executor.ts:17-45]()

## Context and Memory Management

Dexter manages large amounts of financial data by employing a multi-tiered context strategy:

1.  **Micro-compaction**: A per-turn lightweight trimming of old `ToolMessage` content to keep the immediate context window lean ([src/agent/microcompact.ts:1-15]()).
2.  **Full Compaction**: When token limits are approached, an LLM is used to summarize the entire history into a structured summary to prevent context overflow ([src/agent/compact.ts:1-14]()).
3.  **Long-term Memory**: Persistent storage using `MemoryManager` to load session context and past facts from the filesystem ([src/agent/agent.ts:103-110]()).

**Sources:** [src/agent/agent.ts:153-157](), [src/agent/compact.ts:14-15](), [src/utils/tokens.ts:8-10]()

## Tool Execution Architecture

The `AgentToolExecutor` ([src/agent/agent.ts:62-70]()) is responsible for invoking tools. It uses a `concurrencyMap` derived from the tool registry ([src/agent/agent.ts:91-91]()) to distinguish between:
- **Concurrent Tools**: Read-only tools that can run in parallel.
- **Sensitive Tools**: Tools requiring explicit user approval ([src/agent/types.ts:55-59]()).
- **Interactive Tools**: Tools like `ask_user_question` which are restricted to CLI channels ([src/agent/agent.ts:29-30]()).

**Sources:** [src/agent/agent.ts:62-70](), [src/agent/types.ts:30-36](), [src/agent/scratchpad.ts:131-175]()

## Event System

The system is entirely event-driven. The `Agent.run()` method is an `AsyncGenerator` that yields `AgentEvent` objects ([src/agent/agent.ts:128-128]()). This allows the UI to stream states like "thinking", tool starts, and progress updates in real-time.

| Event Type | Code Interface | Description |
|------------|-----------------|-------------|
| `thinking` | `ThinkingEvent` | Emitted when the LLM is generating reasoning ([src/agent/types.ts:94-97]()). |
| `tool_start` | `ToolStartEvent` | Emitted when a tool begins execution ([src/agent/types.ts:102-108]()). |
| `microcompact`| `MicrocompactEvent` | Emitted when per-turn context trimming occurs ([src/agent/types.ts:227-233]()). |
| `stream_progress` | `StreamProgressEvent` | Emitted during LLM streaming to indicate character arrival ([src/agent/types.ts:216-220]()). |
| `done` | `DoneEvent` | Final event containing the answer and usage stats ([src/agent/types.ts:238-248]()). |

**Sources:** [src/agent/agent.ts:156-157](), [src/agent/types.ts:88-250]()

---

