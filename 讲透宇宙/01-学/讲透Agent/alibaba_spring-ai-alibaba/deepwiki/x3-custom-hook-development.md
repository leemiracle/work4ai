<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · extra page Custom Hook Development · fetched 2026-11-13 -->

# Custom Hook Development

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



Hooks enable developers to inject custom logic at specific points in the `ReactAgent` execution lifecycle without modifying the core agent implementation. Custom hooks can modify messages, implement guardrails, add logging, control execution flow, and integrate with external systems.

## Hook Interface Contract

All hooks must implement the `Hook` interface and specify their execution positions through the `@HookPositions` annotation or `getHookPositions()` method. The framework integrates hooks as nodes in the underlying `StateGraph`.

### Hook Type Hierarchy

The framework provides four core hook interfaces, with convenience message-focused variants:

```mermaid
graph TB
    Hook["Hook Interface<br/>(getName, getHookPositions)"]
    
    AgentHook["AgentHook<br/>beforeAgent(state, config)<br/>afterAgent(state, config)"]
    ModelHook["ModelHook<br/>beforeModel(state, config)<br/>afterModel(state, config)"]
    
    MessagesAgentHook["MessagesAgentHook<br/>beforeAgent(messages, config)<br/>afterAgent(messages, config)"]
    MessagesModelHook["MessagesModelHook<br/>beforeModel(messages, config)<br/>afterModel(messages, config)"]
    
    Hook --> AgentHook
    Hook --> ModelHook
    Hook --> MessagesAgentHook
    Hook --> MessagesModelHook
    
    AgentHook -.convenience.-> MessagesAgentHook
    ModelHook -.convenience.-> MessagesModelHook
```

**Diagram: Hook Type Hierarchy**

| Interface | State Type | Use Case |
|-----------|------------|----------|
| `AgentHook` | `OverAllState` | Full state access for complex state transformations at agent boundaries. |
| `ModelHook` | `OverAllState` | Full state access for model call interception and reasoning loop control. |
| `MessagesAgentHook` | `List<Message>` | Simplified message-only manipulation at agent start/end. |
| `MessagesModelHook` | `List<Message>` | Simplified message-only manipulation around LLM calls. |

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:32-42](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesAgentHook.java:23-26]()

## Implementing Custom Hooks

### Using MessagesModelHook
For most use cases involving message manipulation (e.g., summarization, PII detection), extending `MessagesModelHook` is recommended. It provides a simplified interface focused on the message list.

```java
@HookPositions({HookPosition.BEFORE_MODEL})
public class MyCustomHook extends MessagesModelHook {
    @Override
    public AgentCommand beforeModel(List<Message> previousMessages, RunnableConfig config) {
        // Logic to inspect or modify messages
        List<Message> newMessages = new ArrayList<>(previousMessages);
        newMessages.add(new SystemMessage("Custom context added by hook"));
        
        // Return AgentCommand with UpdatePolicy.REPLACE to overwrite the state
        return new AgentCommand(newMessages, UpdatePolicy.REPLACE);
    }
}
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:32-42](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/AgentCommand.java:23-45](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java:16-25]()

### Advanced Control with ModelHook
Implement `ModelHook` directly when you need access to the full `OverAllState` or need to control graph jumps via `JumpTo`.

```java
public class ExecutionLimitHook extends ModelHook {
    @Override
    public CompletableFuture<Map<String, Object>> beforeModel(OverAllState state, RunnableConfig config) {
        int callCount = (int) config.context().getOrDefault("__model_call_limit_thread_count__", 0);
        if (callCount > 5) {
            // Jump directly to the end of the agent execution
            return CompletableFuture.completedFuture(Map.of("jump_to", JumpTo.end));
        }
        return CompletableFuture.completedFuture(Map.of());
    }
}
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:41-101](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/JumpTo.java:16-25]()

## Advanced Hook Features

### Execution Ordering
Hooks can implement the `Prioritized` interface to define their relative execution order within the same `HookPosition`. Smaller values indicate higher priority.

```java
public class HighPriorityHook extends ModelHook implements Prioritized {
    @Override
    public int getOrder() {
        return HIGHEST_PRECEDENCE; // Execute before other hooks
    }
}
```

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Prioritized.java:29-53](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:63-66]()

### Flow Control with JumpTo
Hooks can return a `jump_to` key in their result map to redirect the `ReactAgent` graph execution. This is commonly used for early termination or bypassing the tool loop.

| Jump Target | Behavior |
|-------------|----------|
| `JumpTo.end` | Terminates the agent execution immediately. |
| `JumpTo.tool` | Forces the agent to enter the tool execution phase. |
| `JumpTo.model` | Re-runs the LLM reasoning phase. |

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/JumpTo.java:16-25](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:95-96](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/toolcalllimit/ToolCallLimitHook.java:102-103]()

### Interruption and Human-in-the-Loop (HITL)
Custom hooks can implement `InterruptableAction` to pause execution for human intervention. The `HumanInTheLoopHook` is a prime example, which interrupts execution `AFTER_MODEL` if tool calls require approval.

```mermaid
sequenceDiagram
    participant Agent as ReactAgent
    participant Hook as HumanInTheLoopHook
    participant Graph as CompiledGraph
    
    Agent->>Graph: execute()
    Graph->>Hook: interrupt(nodeId, state, config)
    Note over Hook: Check if tool calls<br/>require approval
    Hook-->>Graph: return InterruptionMetadata
    Graph-->>Agent: Suspend execution (Checkpoint saved)
    Note over Agent: Wait for human feedback
```

**Diagram: Interruption Flow in Hooks**

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:48-116](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:148-169]()

## Integration with ReactAgent

Hooks are integrated into the `ReactAgent` via its builder. The framework automatically wraps `MessagesModelHook` into `BeforeModelAction` and `AfterModelAction` to make them compatible with the graph engine.

```java
ReactAgent agent = ReactAgent.builder()
    .model(chatModel)
    .hooks(List.of(
        PIIDetectionHook.builder().build(),
        SummarizationHook.builder().model(chatModel).maxTokensBeforeSummary(4000).build(),
        ModelCallLimitHook.builder().threadLimit(10).build()
    ))
    .build();
```

### Data Flow: Natural Language to Code Entity

This diagram illustrates how a user request flows through the hook-enhanced agent system.

```mermaid
graph TD
    UserReq["User Input (Natural Language)"]
    State["OverAllState (messages: List&lt;Message&gt;)"]
    
    subgraph "ReactAgent Loop"
        BH["BEFORE_MODEL Hooks<br/>(e.g., PIIDetectionHook)"]
        Model["AgentLlmNode<br/>(ChatModel.call)"]
        AH["AFTER_MODEL Hooks<br/>(e.g., HumanInTheLoopHook)"]
        Tool["AgentToolNode<br/>(ToolCallback.execute)"]
    end
    
    UserReq -->|ReactAgent.invoke| State
    State --> BH
    BH -->|Modified Messages| Model
    Model -->|AssistantMessage| AH
    AH -->|Interruption/Jump| Tool
    Tool -->|ToolResponse| State
```

**Diagram: Data Flow through Hook Positions**

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:89-152](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/pii/PIIDetectionHook.java:49-90](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:58-112]()

## Best Practices

1.  **State Immutability**: When using `MessagesModelHook`, always use `UpdatePolicy.REPLACE` if you are modifying the message list to ensure the graph state is updated correctly using `ReplaceAllWith`.
2.  **Context Storage**: Use `RunnableConfig.context()` to store transient execution data (like call counters) that shouldn't persist in the main `OverAllState`.
3.  **Thread Safety**: Hooks are executed within the graph runtime; ensure any external service calls are thread-safe.
4.  **Token Management**: If your hook modifies messages, consider using a `TokenCounter` to ensure you stay within model limits, similar to `SummarizationHook`.

**Sources:** [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/MessagesModelHook.java:105-110](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/modelcalllimit/ModelCallLimitHook.java:112-113](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/summarization/SummarizationHook.java:108-112](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/messages/UpdatePolicy.java:21-23]()

---

