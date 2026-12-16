<!-- source: DeepWiki mcp.deepwiki.com · repo virattt/dexter · page 11 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/agent/agent.ts](src/agent/agent.ts)
- [src/agent/types.ts](src/agent/types.ts)

</details>



This page documents the public API surface of Dexter's core components, including classes, functions, types, and interfaces. This is a technical reference for developers building on or extending Dexter.

For architectural context about how these components work together, see [Architecture](#3). For implementation guides on extending specific subsystems, see:
- Creating new tools: [Adding New Tools](#10.3)
- Implementing skills: [Creating Skills](#10.4)
- Understanding agent execution: [Agent Execution Flow](#3.2)

---

## API Surface Overview

The following diagram maps Dexter's public API surface by module:

**Diagram: API Module Organization**

```mermaid
graph TB
    subgraph "Agent_Module [src/agent/]"
        Agent["Agent class<br/>run(), create()"]
        ToolExecutor["AgentToolExecutor<br/>execute()"]
        Prompts["Prompt Functions<br/>buildSystemPrompt(), loadSoulDocument()"]
        Types["AgentConfig, AgentEvent<br/>TokenUsage, etc."]
    end
    
    subgraph "Tool_Module [src/tools/]"
        Registry["getTools()<br/>getToolConcurrencyMap()"]
        ToolTypes["StructuredToolInterface<br/>Tool implementations"]
    end
    
    subgraph "Model_Module [src/model/]"
        LLM["callLlmWithMessages()<br/>streamLlmWithMessages()"]
        Providers["resolveProvider()"]
    end
    
    subgraph "Utils_Module [src/utils/]"
        ChatHistory["InMemoryChatHistory"]
        Tokens["estimateTokens()<br/>getAutoCompactThreshold()"]
        AIMessage["extractTextContent()<br/>hasToolCalls()"]
        Storage["persistLargeResult()<br/>enforceResultBudget()"]
    end
    
    subgraph "Memory_Module [src/memory/]"
        MemoryManager["MemoryManager<br/>get(), listFiles()"]
        Flush["runMemoryFlush()<br/>shouldRunMemoryFlush()"]
    end
    
    Agent --> ToolExecutor
    Agent --> Prompts
    Agent --> LLM
    Agent --> Registry
    Agent --> Types
    Agent --> MemoryManager
```

**Sources:** [src/agent/agent.ts:40-75](), [src/agent/tool-executor.ts:18-30](), [src/agent/prompts.ts:100-120](), [src/memory/index.ts:1-20](), [src/tools/registry.ts:1-15]()

---

## Agent Class

The `Agent` class is the core orchestrator that handles the agent loop, tool execution, and context management. It is defined in [src/agent/agent.ts:40-75]().

### Constructor and Factory

The `Agent` class uses a private constructor and provides a static `create` factory method to handle asynchronous initialization of prompts, tool filtering, and memory context.

```typescript
// Factory method - preferred way to create instances
static async create(config?: AgentConfig): Promise<Agent>

// Private constructor
private constructor(
  config: AgentConfig,
  tools: StructuredToolInterface[],
  systemPrompt: string,
  concurrencyMap: Map<string, boolean>,
)
```

**Sources:** [src/agent/agent.ts:52-123]()

### AgentConfig Interface

The `AgentConfig` interface defines the behavior and constraints for an agent instance.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `model` | `string` | `'gpt-5.5'` | LLM model identifier |
| `maxIterations` | `number` | `10` | Maximum agent loop iterations |
| `signal` | `AbortSignal?` | `undefined` | Optional abort signal for cancellation |
| `memoryEnabled` | `boolean` | `true` | Enable persistent memory integration |
| `channel` | `string?` | `undefined` | Delivery channel (e.g., 'whatsapp', 'cli') |
| `toolAllowlist` | `string[]?` | `undefined` | Restrict agent to specific tools |

**Sources:** [src/agent/agent.ts:23-24](), [src/agent/types.ts:41-77]()

### Primary Method: run()

The `run()` method executes the agent loop and yields events as an async generator. It handles microcompaction, thinking stripping, streaming, and concurrent tool execution via the `AgentToolExecutor`.

```typescript
async *run(
  query: string, 
  inMemoryHistory?: InMemoryChatHistory
): AsyncGenerator<AgentEvent>
```

For details, see [Agent API](#11.1).

**Sources:** [src/agent/agent.ts:128-210]()

---

## Scratchpad & Context Management

While not a standalone class in the latest core loop, scratchpad logic and context management are handled through utility functions and the `RunContext`.

| Component | Purpose |
|-----------|---------|
| `createRunContext()` | Initializes state for a single `run()` call, including iteration tracking. |
| `microcompactMessages()` | Performs per-turn lightweight trimming of tool results to save tokens. |
| `compactContext()` | Threshold-based full compaction that summarizes tool results. |
| `persistLargeResult()` | Moves large tool outputs to disk, replacing them with a pointer in context. |

For details, see [Scratchpad API](#11.2).

**Sources:** [src/agent/run-context.ts:1-15](), [src/agent/microcompact.ts:1-10](), [src/agent/compact.ts:1-20](), [src/utils/tool-result-storage.ts:1-15]()

---

## Prompt Building Functions

Prompt functions are responsible for constructing the instructions sent to the LLM. They are defined in [src/agent/prompts.ts]().

| Function | Purpose |
|----------|---------|
| `buildSystemPrompt()` | Builds the main system instructions including tools, memory, and channel profiles. |
| `loadSoulDocument()` | Loads `SOUL.md` personality and identity guidelines. |
| `loadRulesDocument()` | Loads `RULES.md` research and formatting guidelines. |

For details, see [Prompt Functions](#11.3).

**Sources:** [src/agent/prompts.ts:98-120](), [src/agent/agent.ts:98-120]()

---

## Tool & Executor APIs

Tools are the capabilities available to the agent. The `AgentToolExecutor` manages their lifecycle, including concurrent execution and user approvals.

### AgentToolExecutor

The executor is responsible for mapping LLM `tool_calls` to actual implementation executions.

```typescript
class AgentToolExecutor {
  async *execute(
    toolCalls: ToolCall[],
    ctx: RunContext,
  ): AsyncGenerator<AgentEvent, ToolMessage[]>
}
```

For details, see [Tool APIs](#11.4) and [Tool Executor API](#11.5).

**Sources:** [src/agent/tool-executor.ts:60-70](), [src/agent/agent.ts:62-70]()

---

## Chat History & Memory

Dexter maintains short-term conversation context and long-term persistent storage.

### Chat History

| Class | Description |
|-------|-------------|
| `InMemoryChatHistory` | Manages current session turns, providing recent messages for the LLM prompt. |

**Sources:** [src/utils/in-memory-chat-history.ts:15-30]()

### Memory System

The `MemoryManager` coordinates persistent knowledge across sessions using a hybrid search system.

```typescript
const memoryManager = await MemoryManager.get();
const files = await memoryManager.listFiles();
const session = await memoryManager.loadSessionContext();
```

For details, see [Memory System API](#11.7).

**Sources:** [src/agent/agent.ts:104-110](), [src/memory/index.ts:1-10]()

---

## Type Reference

Dexter uses a comprehensive set of TypeScript interfaces for its event-driven architecture.

**Diagram: Natural Language to Code Entity Mapping**

```mermaid
graph LR
    subgraph "Natural_Language_Concept"
        Reasoning["'Thinking'"]
        Action["'Tool Call'"]
        Feedback["'Tool Result'"]
        Outcome["'Final Answer'"]
        Trimming["'Context Management'"]
    end

    subgraph "Code_Entity [src/agent/types.ts]"
        ThinkingEvent["ThinkingEvent"]
        ToolStartEvent["ToolStartEvent"]
        ToolEndEvent["ToolEndEvent"]
        DoneEvent["DoneEvent"]
        MicrocompactEvent["MicrocompactEvent"]
    end

    Reasoning -.-> ThinkingEvent
    Action -.-> ToolStartEvent
    Feedback -.-> ToolEndEvent
    Outcome -.-> DoneEvent
    Trimming -.-> MicrocompactEvent
```

**Diagram: System Components to Code Entities**

```mermaid
graph LR
    subgraph "System_Function"
        Loop["'Agent Loop'"]
        Execution["'Tool Execution'"]
        Context["'Context Trimming'"]
        History["'Short-term Memory'"]
    end

    subgraph "Code_Symbol"
        AgentClass["Agent.run()"]
        ExecutorClass["AgentToolExecutor.execute()"]
        CompactFunc["microcompactMessages()"]
        HistoryClass["InMemoryChatHistory"]
    end

    Loop --> AgentClass
    Execution --> ExecutorClass
    Context --> CompactFunc
    History --> HistoryClass
```

For a full list of types, see [Type Reference](#11.8).

**Sources:** [src/agent/types.ts:91-230](), [src/agent/agent.ts:149-160](), [src/agent/tool-executor.ts:60-65]()

---

