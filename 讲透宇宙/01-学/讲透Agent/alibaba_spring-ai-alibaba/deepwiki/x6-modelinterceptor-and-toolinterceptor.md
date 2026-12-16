<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · extra page ModelInterceptor and ToolInterceptor · fetched 2026-11-13 -->

# ModelInterceptor and ToolInterceptor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/deepresearch/src/main/java/com/alibaba/cloud/ai/examples/deepresearch/DeepResearchAgent.java](examples/deepresearch/src/main/java/com/alibaba/cloud/ai/examples/deepresearch/DeepResearchAgent.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/ContextEngineeringExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/ContextEngineeringExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/RAGExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/RAGExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AAgentConfig.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AAgentConfig.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/A2AExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/README.md](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/a2a/README.md)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsApplication.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsApplication.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExampleController.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/mcp/RemoteMcpToolsExampleController.java)
- [examples/documentation/src/main/resources/application.yml](examples/documentation/src/main/resources/application.yml)
- [spring-ai-alibaba-admin/spring-ai-alibaba-admin-server-core/src/main/java/com/alibaba/cloud/ai/studio/core/agent/BasicAgentExecutor.java](spring-ai-alibaba-admin/spring-ai-alibaba-admin-server-core/src/main/java/com/alibaba/cloud/ai/studio/core/agent/BasicAgentExecutor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfig.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/Interceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/Interceptor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallExecutionContext.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallExecutionContext.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallResponse.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallResponse.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentResolverBugReproductionTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentResolverBugReproductionTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/StreamAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/StreamAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfigTests.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aNodeActionWithConfigTests.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgentTests.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/A2aRemoteAgentTests.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/Issue3608ReproductionTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/a2a/Issue3608ReproductionTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ToolExecutionContextPropagationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ToolExecutionContextPropagationTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/model/ReactAgentOpenAiTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/model/ReactAgentOpenAiTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNodeParallelCancellationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNodeParallelCancellationTest.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/SubCompiledGraphNodeAction.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/SubCompiledGraphNodeAction.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/scheduling/ScheduledAgentTask.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/scheduling/ScheduledAgentTask.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/GraphFlux.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/GraphFlux.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/ParallelGraphFlux.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/ParallelGraphFlux.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/StreamingOutput.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/StreamingOutput.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/stream/LLmNodeAction.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/stream/LLmNodeAction.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/test/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilderInterceptorTest.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/test/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilderInterceptorTest.java)

</details>



This page documents the interceptor system in the Agent Framework, which provides inline request/response modification capabilities for model calls and tool executions. Interceptors follow the Chain of Responsibility pattern, wrapping execution points to modify behavior without changing graph structure.

**Scope**: This page covers `ModelInterceptor` and `ToolInterceptor` base classes, the `InterceptorChain` composition mechanism, request/response objects, and usage patterns. For lifecycle-based extensibility using graph nodes, see [Hook Types and Execution Order](#4.3.1). For built-in interceptor implementations, see [Built-in Interceptors](#4.4.2). For custom implementation guidance, see [Custom Interceptor Development](#4.4.3).

---

## Interceptors vs Hooks

Interceptors and Hooks are the two primary extensibility mechanisms in the Agent Framework, but they operate at different levels:

| Aspect | Interceptors | Hooks |
|--------|-------------|-------|
| **Execution Model** | Inline wrappers (Chain of Responsibility) | Graph nodes (inserted into `StateGraph`) |
| **Modification Scope** | Modify requests/responses in-place | Modify `OverAllState` between nodes |
| **Invocation** | Every model/tool call | Specific `HookPosition` points |
| **Transparency** | Invisible to graph structure | Visible as graph nodes |
| **Use Cases** | Dynamic prompt injection, retry logic, guardrails | Message history manipulation, human-in-the-loop |

**Diagram: Interceptors vs Hooks in Execution Flow**

```mermaid
graph TB
    subgraph "Hook-based_Extension_(Graph_Level)"
        Start["START"]
        BeforeAgentHook["BeforeAgentHook Node"]
        BeforeModelHook["BeforeModelHook Node"]
        AgentLlmNode["AgentLlmNode"]
        AfterModelHook["AfterModelHook Node"]
        AgentToolNode["AgentToolNode"]
        End["END"]
        
        Start --> BeforeAgentHook
        BeforeAgentHook --> BeforeModelHook
        BeforeModelHook --> AgentLlmNode
        AgentLlmNode --> AfterModelHook
        AfterModelHook --> AgentToolNode
        AgentToolNode --> End
    end
    
    subgraph "Interceptor-based_Extension_(Call_Level)"
        ModelCall["chatModel.call()"]
        MI1["ModelInterceptor 1"]
        MI2["ModelInterceptor 2"]
        BaseLlm["Base LLM Call"]
        
        ModelCall --> MI1
        MI1 --> MI2
        MI2 --> BaseLlm
        BaseLlm -.-> MI2
        MI2 -.-> MI1
        MI1 -.-> ModelCall
        
        ToolExec["toolCallback.call()"]
        TI1["ToolInterceptor 1"]
        TI2["ToolInterceptor 2"]
        BaseTool["Base Tool Execution"]
        
        ToolExec --> TI1
        TI1 --> TI2
        TI2 --> BaseTool
        BaseTool -.-> TI2
        TI2 -.-> TI1
        TI1 -.-> ToolExec
    end
    
    AgentLlmNode -.-> ModelCall
    AgentToolNode -.-> ToolExec
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:105-151](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:75-124](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:118-143]()

---

## ModelInterceptor

`ModelInterceptor` wraps LLM calls inside `AgentLlmNode`, allowing modification of prompts, messages, model options, and responses.

### API Structure

**Base Class Definition**

```mermaid
classDiagram
    class Interceptor {
        <<interface>>
        +getName() String
    }
    
    class ModelInterceptor {
        <<abstract>>
        +interceptModel(request, handler) ModelResponse
        +getTools() List~ToolCallback~
    }
    
    class ModelRequest {
        -messages: List~Message~
        -toolCallbacks: List~ToolCallback~
        -chatOptions: ChatOptions
        -context: Map~String, Object~
        +getMessages() List~Message~
        +getOptions() ChatOptions
        +builder(request) Builder
    }
    
    class ModelResponse {
        -message: Object
        -chatResponse: ChatResponse
        +getMessage() Object
        +getChatResponse() ChatResponse
        +of(message) ModelResponse
        +of(flux) ModelResponse
    }
    
    class ModelCallHandler {
        <<interface>>
        +call(request) ModelResponse
    }
    
    Interceptor <|-- ModelInterceptor
    ModelInterceptor ..> ModelRequest : uses
    ModelInterceptor ..> ModelResponse : returns
    ModelInterceptor ..> ModelCallHandler : delegates to
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:23-27](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:44-45](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java:1-63](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java:1-30]()

### ModelRequest and ModelResponse

**ModelRequest Structure**:
Inside `AgentLlmNode`, a `ModelRequest` is constructed from the current state and configuration. It includes:
- `messages`: The conversation history, augmented with output schemas and rendered templates [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:152-166]().
- `options`: The `ChatOptions` (including tool definitions) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:175]().
- `context`: A combined map of state data and configuration metadata [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:168-176]().

**ModelResponse Structure**:
`ModelResponse` encapsulates the result of the LLM call, which can be synchronous or streaming.
- `getMessage()`: Returns the `AssistantMessage` for blocking calls or `Flux<ChatResponse>` for streaming [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java:43-50]().
- `getChatResponse()`: Provides access to the underlying `ChatResponse` metadata for non-streaming calls [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelResponse.java:52-54]().

---

## ToolInterceptor

`ToolInterceptor` wraps tool executions inside `AgentToolNode`, allowing modification of tool call arguments and responses.

### API Structure

**Base Class Definition**:

```mermaid
classDiagram
    class Interceptor {
        <<interface>>
        +getName() String
    }
    
    class ToolInterceptor {
        <<abstract>>
        +interceptToolCall(request, handler) ToolCallResponse
    }
    
    class ToolCallRequest {
        -toolName: String
        -arguments: String
        -toolCallId: String
        -toolContext: ToolContext
        -executionContext: ToolCallExecutionContext
        +getToolName() String
        +getArguments() String
    }
    
    class ToolCallResponse {
        -result: String
        -error: String
        +getResult() String
        +of(result) ToolCallResponse
    }
    
    class ToolCallHandler {
        <<interface>>
        +call(request) ToolCallResponse
    }
    
    Interceptor <|-- ToolInterceptor
    ToolInterceptor ..> ToolCallRequest : uses
    ToolInterceptor ..> ToolCallResponse : returns
    ToolInterceptor ..> ToolCallHandler : delegates to
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:24-28](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java:1-30](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolInterceptor.java:1-25]()

### ToolCallRequest and ToolCallResponse

`ToolCallRequest` contains the specifics of a single tool invocation extracted from an `AssistantMessage.ToolCall`.
- `toolName`: The identifier of the tool to be executed [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java:24-26]().
- `arguments`: The JSON string of arguments provided by the LLM [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java:24-26]().
- `executionContext`: Provides access to the `OverAllState` and `RunnableConfig` during the tool's execution [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallExecutionContext.java:1-40]().

---

## InterceptorChain - Composing Interceptors

The `InterceptorChain` class implements the Chain of Responsibility pattern, composing multiple interceptors into a single handler.

### Chain Composition Algorithm

**Execution Order Diagram**

```mermaid
graph LR
    subgraph "Given:_interceptors_=_Auth,_Retry,_Cache"
        Input["Request"]
        Auth["Auth Interceptor"]
        Retry["Retry Interceptor"]
        Cache["Cache Interceptor"]
        Base["Base Handler<br/>(Actual Call)"]
        Output["Response"]
        
        Input --> Auth
        Auth --> Retry
        Retry --> Cache
        Cache --> Base
        Base --> Cache
        Cache --> Retry
        Retry --> Auth
        Auth --> Output
    end
```

**Implementation in InterceptorChain**

The chaining algorithm wraps interceptors from last to first (right-to-left composition) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java:45-55]().

```java
// Logic simplified from InterceptorChain.java
ModelCallHandler current = baseHandler;
for (int i = interceptors.size() - 1; i >= 0; i--) {
    ModelInterceptor interceptor = interceptors.get(i);
    ModelCallHandler next = current;
    current = request -> interceptor.interceptModel(request, next);
}
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java:26-94]()

---

## Usage in ReactAgent

Interceptors are registered via the `ReactAgent.Builder` and injected into the internal `AgentLlmNode` and `AgentToolNode`.

### Registration and Merging

When `ReactAgent` is instantiated, it collects interceptors from two sources:
1. Direct registration via `builder.interceptors()` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java:173-187]().
2. Interceptors provided by `Hook` implementations [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:142-151]().

```java
// Inside ReactAgent constructor
List<ModelInterceptor> mergedModelInterceptors = collectAndMergeModelInterceptors();
List<ToolInterceptor> mergedToolInterceptors = collectAndMergeToolInterceptors();

if (mergedModelInterceptors != null && !mergedModelInterceptors.isEmpty()) {
    this.llmNode.setModelInterceptors(mergedModelInterceptors);
}
if (mergedToolInterceptors != null && !mergedToolInterceptors.isEmpty()) {
    this.toolNode.setToolInterceptors(mergedToolInterceptors);
}
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:142-151](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java:173-187]()

### Interceptor Execution Context

**Where Interceptors Execute**

```mermaid
graph TB
    subgraph "ReactAgent_Graph_Structure"
        START["START"]
        AgentLlmNode["AgentLlmNode"]
        AgentToolNode["AgentToolNode"]
        END["END"]
        
        START --> AgentLlmNode
        AgentLlmNode --> AgentToolNode
        AgentToolNode --> AgentLlmNode
        AgentLlmNode --> END
    end
    
    subgraph "AgentLlmNode_Internals"
        MIChain["ModelInterceptor Chain"]
        ChatModelCall["ChatClient/ChatModel"]
        
        MIChain --> ChatModelCall
    end
    
    subgraph "AgentToolNode_Internals"
        TIChain["ToolInterceptor Chain"]
        ToolExecution["ToolCallback Execution"]
        
        TIChain --> ToolExecution
    end
    
    AgentLlmNode -.-> MIChain
    AgentToolNode -.-> TIChain
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:203-220](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:235-250]()

---

## Key Differences: ModelInterceptor vs ToolInterceptor

| Aspect | ModelInterceptor | ToolInterceptor |
|--------|------------------|-----------------|
| **Wraps** | `chatModel.call()` in `AgentLlmNode` | `toolCallback.call()` in `AgentToolNode` |
| **Request Object** | `ModelRequest` (messages, context, options) | `ToolCallRequest` (name, args, contexts) |
| **Response Object** | `ModelResponse` (AssistantMessage/Flux) | `ToolCallResponse` (result/error) |
| **Handler Interface** | `ModelCallHandler` | `ToolCallHandler` |
| **Execution Point** | Before/after LLM inference | Before/after tool execution |
| **Tool Injection** | Can provide tools via `getTools()` | N/A |

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java:1-112](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:23-27](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:24-28]()

---

