<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · extra page Hook Types and Execution Order · fetched 2026-11-19 -->

# Hook Types and Execution Order

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Prioritized.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Prioritized.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/JumpTo.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/JumpTo.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/AgentCommand.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/AgentCommand.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesAgentHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesAgentHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/pii/PIIDetectionHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/pii/PIIDetectionHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/contextediting/ContextEditingInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/messages/MessagesModelHookTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/messages/MessagesModelHookTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/modelcalllimit/ModelCallLimitTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/modelcalllimit/ModelCallLimitTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/pii/PIIDectionHookTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/pii/PIIDectionHookTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/shelltool/ShellToolAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/shelltool/ShellToolAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/summarization/SummarizationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/summarization/SummarizationTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/toolcalllimit/ToolCallLimitTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/hooks/toolcalllimit/ToolCallLimitTest.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/AppendStrategy.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/AppendStrategy.java)

</details>



This page documents the hook position types available in the ReactAgent framework, their execution order, and the mechanisms for controlling hook sequencing. For information about implementing custom hooks, see [Custom Hook Development](#4.3.3). For details about the built-in hook implementations provided by the framework, see [Built-in Hooks](#4.3.2).

## Purpose and Scope

The ReactAgent framework provides four distinct hook positions where custom logic can be injected into the agent execution lifecycle. This page explains the `HookPosition` enum values, how hooks are registered at each position, the execution order within each position, and how the framework chains hooks together during graph compilation. Understanding hook positions is essential for designing effective agent behaviors that require intervention at specific points in the reasoning-action loop.

---

## Hook Position Types

The `HookPosition` enum defines four lifecycle points where hooks can execute:

| Position | Description | Execution Timing |
|----------|-------------|------------------|
| `BEFORE_AGENT` | Executes before the agent loop begins | Once per agent invocation, before any reasoning |
| `AFTER_AGENT` | Executes after the agent loop completes | Once per agent invocation, after all iterations |
| `BEFORE_MODEL` | Executes before each model call | Multiple times per invocation (once per reasoning step) |
| `AFTER_MODEL` | Executes after each model call | Multiple times per invocation (once per reasoning step) |

A single hook implementation can declare multiple positions by implementing `getHookPositions()` to return an array of `HookPosition` values. The framework automatically registers the hook at each declared position using the `@HookPositions` annotation or interface defaults.

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/HookPosition.java:16-35](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/HookPositions.java:28-35]()

---

## Hook Execution Flow in ReactAgent

The following diagram illustrates how hooks integrate into the ReactAgent execution graph:

```mermaid
graph TB
    START["START"]
    
    BeforeAgentHooks["Before Agent Hooks<br/>(BEFORE_AGENT position)<br/>Sequential execution"]
    
    LoopEntry["Reasoning Loop Entry"]
    
    BeforeModelHooks["Before Model Hooks<br/>(BEFORE_MODEL position)<br/>Sequential execution"]
    
    ModelNode["AgentLlmNode<br/>(AGENT_MODEL_NAME)<br/>LLM reasoning"]
    
    AfterModelHooks["After Model Hooks<br/>(AFTER_MODEL position)<br/>Reverse execution order"]
    
    ToolRouting{"Tool calls<br/>present?"}
    
    ToolNode["AgentToolNode<br/>(AGENT_TOOL_NAME)<br/>Tool execution"]
    
    AfterAgentHooks["After Agent Hooks<br/>(AFTER_AGENT position)<br/>Reverse execution order"]
    
    END["END"]
    
    START --> BeforeAgentHooks
    BeforeAgentHooks --> LoopEntry
    LoopEntry --> BeforeModelHooks
    BeforeModelHooks --> ModelNode
    ModelNode --> AfterModelHooks
    AfterModelHooks --> ToolRouting
    ToolRouting -->|"Yes"| ToolNode
    ToolRouting -->|"No"| AfterAgentHooks
    ToolNode --> LoopEntry
    AfterAgentHooks --> END
```

**Key Characteristics:**

1. **BEFORE_AGENT and BEFORE_MODEL**: Execute in **forward order** (first registered hook executes first).
2. **AFTER_MODEL and AFTER_AGENT**: Execute in **reverse order** (last registered hook executes first).
3. **Loop Boundaries**: BEFORE_AGENT/AFTER_AGENT execute once per invocation; BEFORE_MODEL/AFTER_MODEL execute once per reasoning iteration.
4. **State Modification**: Hooks return a `Map<String, Object>` which is merged into the `OverAllState`. For example, `MessagesModelHook` uses `UpdatePolicy` to determine if messages should be appended or replaced in the state.

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:101-115](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java:16-25]()

---

## Hook Type Interfaces

The framework provides two categories of hook interfaces based on whether they operate on the full agent state or specifically on messages:

### State-Based Hooks

```mermaid
classDiagram
    class Hook {
        <<interface>>
        +getHookPositions() HookPosition[]
        +getName() String
        +canJumpTo() List~JumpTo~
    }
    
    class AgentHook {
        <<abstract>>
        +beforeAgent(OverAllState, RunnableConfig) CompletableFuture
        +afterAgent(OverAllState, RunnableConfig) CompletableFuture
    }
    
    class ModelHook {
        <<abstract>>
        +beforeModel(OverAllState, RunnableConfig) CompletableFuture
        +afterModel(OverAllState, RunnableConfig) CompletableFuture
    }
    
    Hook <|-- AgentHook
    Hook <|-- ModelHook
    
    note for Hook "Base interface for all hooks<br/>Defines position and metadata"
    note for AgentHook "Operates on full OverAllState<br/>For BEFORE_AGENT / AFTER_AGENT"
    note for ModelHook "Operates on full OverAllState<br/>For BEFORE_MODEL / AFTER_MODEL"
```

### Message-Based Hooks

```mermaid
classDiagram
    class Hook {
        <<interface>>
    }
    
    class MessagesAgentHook {
        <<abstract>>
        +beforeAgent(List~Message~, RunnableConfig) AgentCommand
        +afterAgent(List~Message~, RunnableConfig) AgentCommand
    }
    
    class MessagesModelHook {
        <<abstract>>
        +beforeModel(List~Message~, RunnableConfig) AgentCommand
        +afterModel(List~Message~, RunnableConfig) AgentCommand
    }
    
    Hook <|-- MessagesAgentHook
    Hook <|-- MessagesModelHook
    
    note for MessagesAgentHook "Operates on message list only<br/>Returns AgentCommand with UpdatePolicy"
    note for MessagesModelHook "Operates on message list only<br/>Common for PII/Summarization"
```

The message-based interfaces (`MessagesAgentHook` and `MessagesModelHook`) return an `AgentCommand`. This command encapsulates the new message list and an `UpdatePolicy` (APPEND or REPLACE), allowing the hook to specify how the state should be updated.

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/AgentCommand.java:27-45](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:32-42]()

---

## Hook Ordering with Prioritized Interface

Hooks can implement the `Prioritized` interface to specify their execution order within a position. Smaller values indicate higher priority (execution happens earlier in forward chains).

```java
public interface Prioritized {
    int HIGHEST_PRECEDENCE = Integer.MIN_VALUE;
    int LOWEST_PRECEDENCE = Integer.MAX_VALUE;
    int getOrder();
}
```

The framework uses these values to sort hooks before compiling the graph. For example, `MessagesModelHook` defaults to an order of 0.

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Prioritized.java:29-53](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:63-66]()

---

## Built-in Hook Position Examples

The following table lists several built-in hooks and their registered positions:

| Hook Class | Position(s) | Role |
|------------|-------------|------|
| `HumanInTheLoopHook` | `AFTER_MODEL` | Interrupts execution for human approval of tool calls. |
| `SummarizationHook` | `BEFORE_MODEL` | Summarizes history when token limits are reached. |
| `ModelCallLimitHook` | `BEFORE_MODEL`, `AFTER_MODEL` | Tracks and limits the number of LLM calls. |
| `ToolCallLimitHook` | `BEFORE_MODEL`, `AFTER_MODEL` | Tracks and limits the number of tool invocations. |
| `PIIDetectionHook` | `BEFORE_MODEL`, `AFTER_MODEL` | Redacts or blocks PII in inputs/outputs. |

### Human-In-The-Loop (HITL) Flow
The `HumanInTheLoopHook` is a specialized `ModelHook` that also implements `InterruptableAction`. It checks for tool calls in the `AssistantMessage` and triggers an interruption if approval is required.

```mermaid
graph TD
    ModelOutput["Model Output (AssistantMessage)"]
    HITL["HumanInTheLoopHook.afterModel"]
    CheckFeedback["Check RunnableConfig for Feedback"]
    ProcessFeedback["Apply Feedback (Approve/Edit/Reject)"]
    Interrupt["Interrupt Graph Execution"]
    
    ModelOutput --> HITL
    HITL --> CheckFeedback
    CheckFeedback -->|"No Feedback"| Interrupt
    CheckFeedback -->|"Feedback Present"| ProcessFeedback
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:47-48](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:67-139]()

---

## Hook Chaining and State Flow

When a hook executes, it receives the current `OverAllState` and `RunnableConfig`.
1. **Input**: The hook reads the current state (e.g., `messages`).
2. **Logic**: The hook performs its logic (e.g., `PIIDetectionHook` redacting text).
3. **Output**: The hook returns a `Map` of updates.
4. **State Merge**: The framework merges these updates back into the `OverAllState`. If a `MessagesModelHook` returns an `AgentCommand` with `UpdatePolicy.REPLACE`, the framework uses `ReplaceAllWith` to clear previous messages.

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:97-116](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/pii/PIIDetectionHook.java:73-90]()

---

## Summary of Hook Types

| Interface | Method | Position Mapping |
|-----------|--------|------------------|
| `AgentHook` | `beforeAgent` | `BEFORE_AGENT` |
| `AgentHook` | `afterAgent` | `AFTER_AGENT` |
| `ModelHook` | `beforeModel` | `BEFORE_MODEL` |
| `ModelHook` | `afterModel` | `AFTER_MODEL` |
| `MessagesAgentHook` | `beforeAgent` | `BEFORE_AGENT` (Message-only) |
| `MessagesModelHook` | `beforeModel` | `BEFORE_MODEL` (Message-only) |

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/AgentHook.java:24-34](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/ModelHook.java:24-34](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:32-42]()

---

