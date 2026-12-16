<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Brain Architecture · fetched 2026-11-19 -->

# Brain Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/README.fr.md](docs/README.fr.md)
- [docs/README.ja-JP.md](docs/README.ja-JP.md)
- [docs/README.ko-KR.md](docs/README.ko-KR.md)
- [docs/README.md](docs/README.md)
- [docs/README.ru-RU.md](docs/README.ru-RU.md)
- [docs/README.vi.md](docs/README.vi.md)
- [docs/README.zh-CN.md](docs/README.zh-CN.md)

</details>



## Purpose and Scope

This page documents the **Brain** architecture within the Autonomous Minecraft Bot package of Project AIRI. It covers the core `Brain` class implementation, the prioritized event queue, the sequential processing loop, the JavaScript sandbox planner, safety mechanisms, and how the cognitive system bridges natural language space to code entity space.

---

## Core Components

The Brain architecture coordinates multiple subsystems encapsulated primarily in the `Brain` class and its dependencies:

| Component             | Code Entity                              | Responsibility                                                                                         |
|-----------------------|----------------------------------------|-----------------------------------------------------------------------------------------------------|
| **Brain Class**       | `Brain` (`brain.ts`)                    | The core orchestrator managing event processing, state, LLM calls, and JavaScript plan execution.   |
| **Event Queue**       | `queue: QueuedEvent[]`                   | Prioritized FIFO event queue holding perception, feedback, and system alert events.                 |
| **LLM Agent**         | `LLMAgent`                             | Interface layer to interact with Large Language Models generating code based on prompts.            |
| **JavaScript Planner**| `JavaScriptPlanner` (`js-planner.ts`) | Executes generated JavaScript programs safely in a sandbox virtual machine environment.             |
| **Task Executor**     | `TaskExecutor`                         | Executes Minecraft action commands and task sequences as derived from plans.                         |
| **Reflex Manager**    | `ReflexManager`                        | Provides rapid reactive snapshots of the environment inputs for immediate reflex-like responses.    |
| **Debug Service**     | `DebugService`                        | Records debug information for introspection, including REPL results and conversation broadcasts.    |

The `Brain` instance is created and managed within the `CognitiveEngine` plugin and linked to the Mineflayer bot [services/minecraft/src/cognitive/index.ts:19-27](), while the other components are either dependencies injected or internally instantiated.

### Brain Class Architecture Diagram

```mermaid
graph TB
    subgraph "BrainClass"
    Q["EventQueue"]
    LLM["LLMAgent"]
    JSPlanner["JavaScriptPlanner"]
    Executor["TaskExecutor"]
    Reflex["ReflexManager"]
    Debug["DebugService"]
    end

    EB["EventBus"]
    CBV["ContextBuilder"]
    Q -->|"processEvent()"| BrainCore["Brain"]
    EB -->|"subscribe"| Q

    BrainCore -->|Build| CBV
    CBV -->|pass context| LLM
    LLM -->|generate JS code| JSPlanner
    JSPlanner -->|call actions| Executor
    Executor -->|action results| Q
    Reflex -->|context snapshots| CBV
    Debug -->|log results| BrainCore
```

Sources:
- [services/minecraft/src/cognitive/conscious/brain.ts:39-47]()
- [services/minecraft/src/cognitive/index.ts:19-27]()
- [services/minecraft/src/cognitive/reflex/reflex-manager.ts:15-30]()

---

## Event Processing Loop

The Brain handles environment perception and internal feedback through an event-driven architecture. Incoming events are submitted into a **priority queue** and processed sequentially, ensuring responsiveness and controlled resource usage.

### Event Priority Levels

Events are assigned priorities to guarantee that urgent perception and player interactions are handled before lower priority feedback events. The priority system is as follows (lower number means higher priority):

| Priority | Constant                             | Description                                      |
|----------|------------------------------------|------------------------------------------------|
| 0        | `EVENT_PRIORITY_URGENT_PERCEPTION` | Immediate threats or player chat events.        |
| 1        | `EVENT_PRIORITY_PERCEPTION`         | Normal environmental perception signals.        |
| 2        | `EVENT_PRIORITY_FEEDBACK`           | Feedback events from previously executed actions.|
| 3        | `EVENT_PRIORITY_NO_ACTION_FOLLOWUP` | Synthetic re-evaluation events after no-action turns.|

The event priority assignment and queue insertion occur in the `Brain` class logic and ordering is guaranteed when processing [services/minecraft/src/cognitive/conscious/brain.ts:222-228]().

### Turn Lifecycle Diagram

```mermaid
sequenceDiagram
    participant EB as "EventBus"
    participant Q as "EventQueue"
    participant B as "Brain"
    participant LLM as "LLMAgent"
    participant VM as "JavaScriptPlanner"
    participant TE as "TaskExecutor"

    EB->>Q: "Perception or feedback event"
    Q->>B: "processEvent(event)"
    B->>B: "buildConsciousContextView()"
    B->>LLM: "callLLM(messages)"
    LLM-->>B: "JS code (LLMResult)"
    B->>VM: "evaluate(code)"
    VM->>TE: "executeActionWithResult()"
    TE-->>VM: "action result"
    VM-->>B: "JavaScriptRunResult"
    B->>B: "handleReplOutcome()"
    B->>Q: "enqueue feedback event"
```

This cycle is triggered continuously upon new events until the queue is empty, providing a consistent loop of perception, reasoning, action, and feedback [services/minecraft/src/cognitive/conscious/brain.ts:49-53](), [services/minecraft/src/cognitive/action/task-executor.ts:54-65]().

Sources:
- [services/minecraft/src/cognitive/conscious/brain.ts:222-228]()
- [services/minecraft/src/cognitive/conscious/brain.ts:49-53]()
- [services/minecraft/src/cognitive/action/task-executor.ts:54-65]()

---

## LLM and Prompt Engineering

The Brain constructs rich system prompts for the LLM based on internal states, available actions, and contextual environment data.

### Tool Description Generation

The function `generateBrainSystemPrompt` produces a formatted list of available actions as natural language tool descriptions, converting strict Zod schemas to readable signatures indicating parameters and JSON structures. These form the core of the system prompt's tool definitions.

### Bridging Code Entities and Natural Language Space

The Brain translates code space entities to prompt space elements interpreted by the LLM:

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        A["ActionObjectZodSchema"]
        R["ReflexContextState"]
        B["MineflayerBotState"]
    end
    subgraph "NaturalLanguageSpace"
        T["FormattedToolDescriptions"]
        P["PerceptionMessages"]
        S["SelfStatusMessages"]
    end

    A -->|"abbreviateToolDescription"| T
    R -->|"buildConsciousContextView"| P
    B -->|"bot state query"| S
```

This facilitates the LLM’s understanding of actionable commands, agent status, and environmental awareness in human-readable formats [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:107-125](), [services/minecraft/src/cognitive/conscious/context-view.ts:22-22](), [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.md:55-72]().

Sources:
- [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:107-125]()
- [services/minecraft/src/cognitive/conscious/context-view.ts:22-22]()
- [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.md:55-72]()
- [services/minecraft/src/cognitive/reflex/reflex-manager.ts:134-136]()

---

## JavaScript Planner and Sandbox Execution

The `JavaScriptPlanner` runs the LLM-generated code to yield actionable commands. It provides a sandboxed Node.js-like `vm` environment enriched with contextual globals and helper libraries, ensuring safe execution without compromising stability.

### Runtime Global Objects Available in the Sandbox

- `query`: DSL object implementing synchronous queries for environment introspection; e.g., block and inventory states.
- `mem`: Persistent mutable object holding cross-turn memory.
- `actionQueue`: Status object tracking background control actions.
- `history`: Provides access to recent conversation and chat history via methods like `history.recent(n)`.
- `patterns`: Utility container of known workable task patterns.
- `prevRun`: Access to typed results of the last executed turn.

This rich environment allows the LLM to write sophisticated asynchronous plans mixing chatbot-like queries and immediate tool invocations [services/minecraft/src/cognitive/conscious/js-planner.ts:44-222](), [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.md:20-25]().

Sources:
- [services/minecraft/src/cognitive/conscious/js-planner.ts:44-222]()
- [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.md:20-25]()
- [services/minecraft/src/cognitive/conscious/js-planner.test.ts:152-167]()

---

## Safety and Resource Management

The Brain implements multiple safeguards to prevent unproductive loops, runaway cost, or degraded bot behavior:

| Mechanism              | Description                                                        |
|------------------------|--------------------------------------------------------------------|
| **No-Action Follow-up Budget** | Restricts consecutive reasoning turns not producing world-interacting actions. Default 3, max 8 turns. If exceeded, emits a `system_alert`. |
| **Error Burst Guard**   | Tracks consecutive errors; after 3 errors within 5 turns, stops LLM calls to prevent spamming invalid logic. |
| **Exec Timeouts**       | Each LLM call times out after 60 seconds to avoid stalls.         |
| **Action Queue Capacity**| Limits the control action queue length to 5 concurrent actions total.|

These limits are enforced during the event loop to maintain reliability and responsiveness [services/minecraft/src/cognitive/conscious/brain.ts:184-197](), [services/minecraft/src/cognitive/conscious/brain.ts:229-239]().

Sources:
- [services/minecraft/src/cognitive/conscious/brain.ts:184-197]()
- [services/minecraft/src/cognitive/conscious/brain.test.ts:208-226]()
- [services/minecraft/src/cognitive/conscious/brain.ts:229-239]()

---

## Debugging and Introspection

To facilitate developer monitoring and bot introspection, the Brain publishes detailed state and execution logs:

- The `McpReplServer` enables real-time debug REPL access into the Brain’s JavaScript sandbox, exposing a Model Context Protocol interface [services/minecraft/src/cognitive/index.ts:32-35]().
- The `DebugService` broadcasts ongoing conversation state and REPL results including return values, logs, and action counts [services/minecraft/src/cognitive/index.ts:41-43]().
- Scripts executed by the Brain are normalized for consistency through `normalizeReplScript` ensuring predictable behavior [services/minecraft/src/cognitive/conscious/brain.ts:36-36]().
- The Bot can be paused/resumed via in-game chat commands (`!pause`), triggering suspension of the Brain evaluation loop [services/minecraft/src/cognitive/index.ts:110-112]().

These features allow deep insight into the Brain’s thought process and streamline troubleshooting.

Sources:
- [services/minecraft/src/cognitive/index.ts:32-43]()
- [services/minecraft/src/cognitive/conscious/brain.ts:36-79]()
- [services/minecraft/src/cognitive/index.ts:103-112]()

---

### Summary Diagram: From Natural Language Space to Code Entities in Brain

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LLM["NaturalLanguagePrompt"]
        EventBus["EventBus"]
    end

    subgraph "BrainModule"
        Brain["Brain"]
        ContextView["buildConsciousContextView"]
        LLMAgent["LLMAgent"]
        JsPlanner["JavaScriptPlanner"]
        TaskExec["TaskExecutor"]
        ReflexMgr["ReflexManager"]
    end

    subgraph "CodeEntitySpace"
        Actions["ActionObjectsZodSchemas"]
        BotState["MineflayerBotState"]
        Memory["memObject"]
        EventQueue["QueuedEventArray"]
    end

    EventBus -->|"enqueue event"| EventQueue
    EventQueue -->|"processEvent()"| Brain
    Brain --> ContextView
    ContextView --> ReflexMgr
    ContextView --> BotState
    Brain --> LLMAgent
    LLMAgent --> JsPlanner
    JsPlanner --> TaskExec
    JsPlanner --> Memory

    Actions -->|"tool signatures"| LLMAgent
    Memory --> JsPlanner
    BotState --> ContextView
```

Sources:  
- [services/minecraft/src/cognitive/conscious/brain.ts:15-223]()  
- [services/minecraft/src/cognitive/index.ts:19-43]()  
- [services/minecraft/src/cognitive/conscious/js-planner.ts:21-222]()  
- [services/minecraft/src/cognitive/conscious/prompts/brain-prompt.ts:8-125]()  
- [services/minecraft/src/cognitive/reflex/reflex-manager.ts:15-136]()  
- [services/minecraft/src/cognitive/action/task-executor.ts:15-65]()

---

