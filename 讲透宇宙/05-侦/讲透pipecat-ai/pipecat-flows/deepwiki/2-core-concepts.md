<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/pipecat-flows · page 2 Core Concepts · fetched 2026-11-25 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [src/pipecat_flows/manager.py](src/pipecat_flows/manager.py)
- [src/pipecat_flows/types.py](src/pipecat_flows/types.py)

</details>



This page introduces the four fundamental building blocks of Pipecat Flows: **nodes**, **functions**, **actions**, and **context strategies**. Understanding these concepts is essential before diving into implementation details.

For detailed implementation of each concept, see:
- NodeConfig structure: [NodeConfig](#2.1)
- Function handlers and schemas: [Functions and Handlers](#2.2)
- Pre/post action execution: [Actions](#2.3)
- Context management details: [Context Management Strategies](#2.4)

For architectural internals, see [Core Architecture](#3).

---

## System Overview

Pipecat Flows structures conversations as a graph of **nodes** connected by function calls. Each node represents a conversational state with specific objectives, available functions, and optional actions. The system coordinates these elements to create coherent, multi-turn conversations.

### Mapping Concepts to Code

The following diagram bridges the conceptual conversation model to the specific classes and types defined in the codebase.

```mermaid
graph TB
    subgraph "Conceptual Model"
        Node["Node<br/>Conversational State"]
        Functions["Functions<br/>LLM-Callable Tools"]
        Actions["Actions<br/>Pre/Post Hooks"]
        Context["Context Strategy<br/>History Management"]
    end
    
    subgraph "Code Entities (src/pipecat_flows/types.py)"
        NodeConfig["NodeConfig<br/>(lines 292-353)"]
        FuncSchema["FlowsFunctionSchema<br/>(lines 262-317)"]
        DirectFunc["FlowsDirectFunction<br/>(lines 138-162)"]
        ActionConfig["ActionConfig<br/>(lines 195-210)"]
        ContextStrategyConfig["ContextStrategyConfig<br/>(lines 241-260)"]
    end
    
    Node --> NodeConfig
    Functions --> FuncSchema
    Functions --> DirectFunc
    Actions --> ActionConfig
    Context --> ContextStrategyConfig
    
    NodeConfig -->|contains| FuncSchema
    NodeConfig -->|contains| ActionConfig
    NodeConfig -->|contains| ContextStrategyConfig
```

**Sources:** [src/pipecat_flows/types.py:1-353](), [src/pipecat_flows/manager.py:7-25]()

---

## Nodes: Conversation States

A **node** represents a single state in the conversation flow. Each node defines:

1. **Messages**: Instructions for the LLM about its role and task.
2. **Functions**: Tools available for the LLM to call.
3. **Actions**: Optional pre/post execution hooks.
4. **Context Strategy**: How conversation history is managed during transitions.

### Node Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `task_messages` | List[dict] | Yes | Messages defining the node's objective. Now uses `"role": "developer"` [CHANGELOG.md:72-77](). |
| `name` | str | No | Node identifier (auto-generated if omitted) [src/pipecat_flows/types.py:294-294](). |
| `role_message` | str | No | **Preferred** field for bot personality/role [src/pipecat_flows/types.py:302-302](). |
| `functions` | List | No | Available function definitions. |
| `pre_actions` | List[ActionConfig] | No | Execute before LLM inference. |
| `post_actions` | List[ActionConfig] | No | Execute after LLM response. |
| `context_strategy` | ContextStrategyConfig | No | Context management approach. |

> **Note**: `role_messages` (List[Dict]) is deprecated in favor of the `role_message` (str) field [CHANGELOG.md:143-145]().

**Sources:** [src/pipecat_flows/types.py:292-353](), [CHANGELOG.md:72-145]()

---

## Functions: LLM-Callable Tools

**Functions** are tools that the LLM can call to perform actions or transition between nodes. Pipecat Flows supports modern consolidated handlers where the return type is widened to `Any` to align with upstream Pipecat contracts [CHANGELOG.md:14-23]().

### Function Classification and Handlers

```mermaid
graph LR
    subgraph "Function Logic"
        EdgeFunc["Edge Function<br/>Returns (result, next_node)"]
        NodeFunc["Node Function<br/>Returns result only"]
    end
    
    subgraph "Code Definitions"
        DirectFunc["FlowsDirectFunction<br/>@flows_direct_function"]
        SchemaFunc["FlowsFunctionSchema<br/>Explicit Schema"]
    end
    
    subgraph "Handler Types (src/pipecat_flows/types.py)"
        Modern["FlowFunctionHandler<br/>(args, flow_manager)"]
        Legacy["LegacyFunctionHandler<br/>(deprecated)"]
        Zero["ZeroArgFunctionHandler<br/>(deprecated)"]
    end
    
    DirectFunc --> Modern
    SchemaFunc --> Modern
    Modern --> EdgeFunc
    Modern --> NodeFunc
    
    Legacy -.->|deprecated v1.1.0| Modern
    Zero -.->|deprecated v1.1.0| Modern
```

**Sources:** [src/pipecat_flows/types.py:81-162](), [CHANGELOG.md:40-47]()

### Edge Functions vs Node Functions

| Aspect | Edge Function | Node Function |
|--------|---------------|---------------|
| **Purpose** | Transition to a new node | Perform work within current node |
| **Returns** | `ConsolidatedFunctionResult` tuple | JSON-serializable `Any` |
| **LLM Behavior** | Waits for transition to complete | Continues current node context |

**Sources:** [src/pipecat_flows/types.py:81-92](), [src/pipecat_flows/manager.py:534-560]()

---

## Actions: Pre and Post Execution Hooks

**Actions** are operations executed before or after LLM inference. They enable side effects like playing audio via `tts_say` or terminating a call via `end_conversation` [src/pipecat_flows/actions.py:83-165]().

### Action Lifecycle

```mermaid
stateDiagram-v2
    [*] --> PreActions: "Node Entry"
    PreActions --> LLMInference: "ActionManager executes pre_actions"
    
    state LLMInference {
        [*] --> Processing
        Processing --> FunctionCalls: "FlowManager handles calls"
        FunctionCalls --> Processing
        Processing --> [*]
    }
    
    LLMInference --> PostActions: "Response Complete"
    PostActions --> [*]: "ActionManager executes post_actions"
```

**Sources:** [src/pipecat_flows/manager.py:738-885](), [src/pipecat_flows/actions.py:50-81]()

---

## Context Strategies: History Management

**Context strategies** control how conversation history is managed during node transitions.

| Strategy | Description | Status |
|----------|-------------|--------|
| `APPEND` | Append new messages to existing context (Default). | Active |
| `RESET` | Clear context and start fresh with node messages. | Active |
| `RESET_WITH_SUMMARY` | Reset context but include an LLM-generated summary. | **Deprecated** [CHANGELOG.md:89-94]() |

> **Deprecation Warning**: `RESET_WITH_SUMMARY` is deprecated in favor of Pipecat's native context summarization. Users should push an `LLMSummarizeContextFrame` in a pre-action instead [CHANGELOG.md:89-94]().

**Sources:** [src/pipecat_flows/types.py:212-241](), [src/pipecat_flows/manager.py:119-121]()

---

## Key Takeaways

1. **Nodes** (`NodeConfig`) are the primary containers for conversational state.
2. **Functions** use consolidated handlers returning `(result, next_node)` for transitions.
3. **Actions** handle non-LLM side effects like TTS or ending calls.
4. **Context Strategies** manage the memory/history of the conversation.
5. **Global Functions** can be defined in `FlowManager.__init__` to be available across all nodes [src/pipecat_flows/manager.py:107-111]().

For implementation details, see the child pages: [NodeConfig](#2.1), [Functions and Handlers](#2.2), [Actions](#2.3), and [Context Management Strategies](#2.4).

**Sources:** [src/pipecat_flows/types.py:1-353](), [src/pipecat_flows/manager.py:88-124]()

---

