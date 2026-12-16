<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 4 Core Components · fetched 2026-11-13 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/index.ts](src/agent/index.ts)
- [src/agent/scratchpad.ts](src/agent/scratchpad.ts)
- [src/utils/index.ts](src/utils/index.ts)

</details>



This document provides a technical overview of the key classes and modules that implement Dexter's core functionality. Each component is described with its primary responsibilities, relationships to other components, and implementation details.

For detailed API documentation of these components, see [API Reference](#11). For architectural patterns and design decisions, see [Architecture](#3).

## Component Catalog

Dexter's core functionality is implemented by the following primary components:

| Component | File Path | Primary Responsibility |
|-----------|-----------|------------------------|
| `Agent` | [src/agent/agent.ts:40-75]() | Orchestrates the execution loop, tool calls, and answer generation |
| `Scratchpad` | [src/agent/scratchpad.ts:66-101]() | Maintains working memory, tracks tool usage, persists execution logs |
| `AgentToolExecutor` | [src/agent/tool-executor.ts:43-63]() | Executes tool calls with concurrency and approval gates |
| Prompt Functions | [src/agent/prompts.ts:5-121]() | Generates system, iteration, and final answer prompts |
| Tool Registry | [src/tools/registry.ts:4-91]() | Discovers and provides access to available tools |
| `InMemoryChatHistory` | [src/utils/in-memory-chat-history.ts:8-8]() | Manages ephemeral conversation context with summarization |
| `LongTermChatHistory` | [src/utils/long-term-chat-history.ts:12-12]() | Persists conversation history to disk |
| `MemoryManager` | [src/memory/index.ts:18-18]() | Manages long-term persistent memory and hybrid search |

---

## Core Class Architecture

The following diagram shows the primary classes, their key methods, and their relationships:

**Core Classes and Their Interactions**

```mermaid
classDiagram
    class Agent["Agent (src/agent/agent.ts)"] {
        -string model
        -int maxIterations
        -StructuredToolInterface[] tools
        -AgentToolExecutor toolExecutor
        -string systemPrompt
        +create(AgentConfig) Agent$
        +run(query, history) AsyncGenerator~AgentEvent~
        -callModelWithStreaming(messages) object
        -stripOldThinking(messages, keep) void
    }
    
    class Scratchpad["Scratchpad (src/agent/scratchpad.ts)"] {
        -string filepath
        -Map~string,number~ toolCallCounts
        -Map~string,string[]~ toolQueries
        -Set~number~ clearedToolIndices
        +addToolResult(name, args, result) void
        +canCallTool(name, query) object
        +recordToolCall(name, query) void
        +getToolUsageStatus() ToolUsageStatus[]
    }
    
    class AgentToolExecutor["AgentToolExecutor (src/agent/tool-executor.ts)"] {
        -Map~string,StructuredToolInterface~ toolMap
        -Map~string,boolean~ concurrencyMap
        -Set~string~ sessionApprovedTools
        +executeAll(response, ctx) AsyncGenerator
        -executeBatchConcurrently(calls, ctx) AsyncGenerator
        -executeSingleWithId(call, ctx) AsyncGenerator
    }
    
    class PromptFunctions["PromptFunctions (src/agent/prompts.ts)"] {
        +buildSystemPrompt(model, soul, channel, ...) string$
        +loadSoulDocument() string$
        +loadRulesDocument() string$
        +getCurrentDate() string$
    }
    
    class InMemoryChatHistory["InMemoryChatHistory (src/utils/in-memory-chat-history.ts)"] {
        -Message[] messages
        -string model
        +saveUserQuery(query) void
        +saveAnswer(answer) void
        +getRecentTurnsAsMessages(limit) BaseMessage[]
    }
    
    Agent --> Scratchpad : "uses via RunContext"
    Agent --> AgentToolExecutor : "delegates execution"
    Agent --> PromptFunctions : "uses for setup"
    Agent --> InMemoryChatHistory : "reads history"
    AgentToolExecutor --> Scratchpad : "records results"
```

**Sources:** [src/agent/agent.ts:40-75](), [src/agent/scratchpad.ts:66-121](), [src/agent/tool-executor.ts:43-63](), [src/utils/index.ts:1-26]()

---

## Agent Execution Flow

The `Agent` class handles the main loop of reasoning, tool execution, and context management. It uses `AgentToolExecutor` to handle the actual invocation of tools, including parallel execution for read-only tools.

**Agent Execution Loop**

```mermaid
sequenceDiagram
    participant runner as "AgentRunnerController"
    participant agent as "Agent"
    participant executor as "AgentToolExecutor"
    participant llm as "LLM Provider"
    participant scratch as "Scratchpad"
    
    runner->>agent: run(query, history)
    agent->>scratch: new Scratchpad(query)
    
    loop "iteration < maxIterations"
        agent->>agent: microcompactMessages()
        agent->>agent: stripOldThinking()
        agent->>llm: streamLlmWithMessages(messages)
        llm-->>agent: response (AIMessage)
        
        alt "has tool_calls"
            agent->>executor: executeAll(response, ctx)
            loop "per tool batch"
                executor->>scratch: canCallTool()
                executor->>runner: yield tool_start
                executor->>scratch: recordToolCall()
                executor->>scratch: addToolResult()
                executor->>runner: yield tool_end
            end
        else "no tool_calls"
            agent->>runner: yield done (final answer)
            break
        end
    end
```

**Sources:** [src/agent/agent.ts:128-245](), [src/agent/scratchpad.ts:131-191](), [src/agent/run-context.ts:1-20](), [src/controllers/agent-runner.ts:149-217]()

---

## Context Management System

Dexter employs a multi-layered strategy to manage the LLM's context window, ensuring it remains efficient even during long research sessions.

| Strategy | Component | Description | Trigger |
|----------|-----------|-------------|---------|
| **Microcompact** | `microcompactMessages` | Replaces old `ToolMessage` content with a marker. | Turn-based check in loop [src/agent/agent.ts:153-157]() |
| **Thinking Stripping** | `stripOldThinking` | Removes `<thought>` blocks from older `AIMessage` entries. | Every turn (keeps last 2) [src/agent/agent.ts:160-160]() |
| **Full Compaction** | `compactContext` | Uses an LLM to summarize the entire research session into a structured report. | Near model context limit [src/agent/agent.ts:233-241]() |
| **Context Clearing** | `truncateMessages` | Truncates old message rounds if a context overflow error occurs. | API Error (400/429) [src/agent/agent.ts:173-180]() |

**Sources:** [src/agent/agent.ts:153-160](), [src/agent/agent.ts:233-241](), [src/agent/compact.ts:14-14](), [src/agent/microcompact.ts:15-15]()

---

## Prompt Generation System

The prompt system builds the agent's persona and provides the necessary context for each iteration.

**Prompt Component Architecture**

```mermaid
graph TD
    subgraph "System Prompt Construction"
        sys["buildSystemPrompt (src/agent/prompts.ts)"]
        soul["loadSoulDocument (src/agent/prompts.ts)"]
        rules["loadRulesDocument (src/agent/prompts.ts)"]
        memory["MemoryManager (src/memory/index.ts)"]
    end

    subgraph "Execution Context"
        query["User Query (HumanMessage)"]
        history["InMemoryChatHistory (src/utils/in-memory-chat-history.ts)"]
        scratch["Scratchpad (src/agent/scratchpad.ts)"]
    end

    sys --> soul
    sys --> rules
    sys --> memory

    query --> Agent["Agent Class (src/agent/agent.ts)"]
    history --> Agent
    sys --> Agent
    Agent --> llm["streamLlmWithMessages (src/model/llm.js)"]
```

**Key Prompt Sections:**
- **Soul:** Defines the agent's core personality and tone [src/agent/agent.ts:98-98]().
- **Rules:** User-defined research constraints and preferences [src/agent/agent.ts:99-99]().
- **Memory:** Context loaded from persistent storage via `MemoryManager` [src/agent/agent.ts:104-110]().

**Sources:** [src/agent/prompts.ts:5-121](), [src/agent/agent.ts:93-121]()

---

## Tool Execution & Concurrency

The `AgentToolExecutor` manages the lifecycle of tool calls. It partitions tool calls into batches based on whether they are "concurrent-safe" (read-only tools like `web_search` or `get_financials`).

- **Sequential:** Tools that modify state or require approval run one by one [src/agent/tool-executor.ts:79-81]().
- **Parallel:** Consecutive read-only tools are batched and executed using `Promise.all` via the `all` utility [src/agent/tool-executor.ts:116-122]().
- **Approval Gates:** Sensitive tools like `write_file` trigger a `tool_approval` event and wait for user input [src/agent/tool-executor.ts:137-149]().

**Sources:** [src/agent/tool-executor.ts:28-29](), [src/agent/tool-executor.ts:69-84](), [src/agent/tool-executor.ts:137-149]()

---

## Chat History Management

Dexter uses `InMemoryChatHistory` to provide context for multi-turn conversations while preventing token bloat.

- **Query Tracking:** Saves every user query to maintain turn continuity [src/controllers/agent-runner.ts:163-163]().
- **Turn Retrieval:** Provides the last few turns to the agent to maintain context [src/agent/agent.ts:140-140]().
- **Persistence:** `LongTermChatHistory` is used for disk-based storage across sessions [src/utils/index.ts:12-12]().

**Sources:** [src/utils/index.ts:8-13](), [src/agent/agent.ts:140-145](), [src/controllers/agent-runner.ts:163-163]()

---

## Scratchpad & Persistence

The `Scratchpad` is the single source of truth for a single query execution. It persists every action to a `.jsonl` file in `.dexter/scratchpad/` [src/agent/scratchpad.ts:66-101]().

- **Tool Tracking:** Records the number of times each tool is called and the specific queries used [src/agent/scratchpad.ts:180-191]().
- **Loop Prevention:** Provides warnings to the LLM if it repeats a similar query or approaches the suggested tool call limit (default 3 per tool) [src/agent/scratchpad.ts:131-175]().
- **Persistence:** Files are named with a timestamp and a hash of the query for easy debugging [src/agent/scratchpad.ts:91-97]().

**Sources:** [src/agent/scratchpad.ts:50-53](), [src/agent/scratchpad.ts:131-163](), [src/agent/scratchpad.ts:180-191]()

---

