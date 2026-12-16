<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 4 Agent Framework · fetched 2026-11-19 -->

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/secret-check.yml](.github/workflows/secret-check.yml)
- [README.md](README.md)
- [examples/chatbot/pom.xml](examples/chatbot/pom.xml)
- [examples/deepresearch/pom.xml](examples/deepresearch/pom.xml)
- [examples/documentation/pom.xml](examples/documentation/pom.xml)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/advanced/MultiAgentExample.java)
- [examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java](examples/documentation/src/main/java/com/alibaba/cloud/ai/examples/documentation/framework/tutorials/AgentsExample.java)
- [pom.xml](pom.xml)
- [spring-ai-alibaba-admin/spring-ai-alibaba-admin-server-core/src/main/java/com/alibaba/cloud/ai/studio/core/agent/BasicAgentExecutor.java](spring-ai-alibaba-admin/spring-ai-alibaba-admin-server-core/src/main/java/com/alibaba/cloud/ai/studio/core/agent/BasicAgentExecutor.java)
- [spring-ai-alibaba-agent-framework/pom.xml](spring-ai-alibaba-agent-framework/pom.xml)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallExecutionContext.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallExecutionContext.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallRequest.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallResponse.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolCallResponse.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentResolverBugReproductionTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentResolverBugReproductionTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/StreamAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/StreamAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ToolExecutionContextPropagationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/interceptors/ToolExecutionContextPropagationTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/model/ReactAgentOpenAiTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/model/ReactAgentOpenAiTest.java)
- [spring-ai-alibaba-bom/pom.xml](spring-ai-alibaba-bom/pom.xml)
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
- [spring-ai-alibaba-studio/README.md](spring-ai-alibaba-studio/README.md)
- [spring-ai-alibaba-studio/agent-chat-ui/README.md](spring-ai-alibaba-studio/agent-chat-ui/README.md)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/test/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilderInterceptorTest.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/test/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilderInterceptorTest.java)

</details>



The `spring-ai-alibaba-agent-framework` module provides high-level abstractions for building AI agents on top of the graph-core execution engine. This framework implements the ReAct (Reasoning and Acting) pattern, enabling agents to interact with Large Language Models (LLMs) and execute tools in an iterative loop until task completion.

This document covers the architecture of the agent framework, including `ReactAgent`, node types (`AgentLlmNode`, `AgentToolNode`), extension mechanisms (hooks and interceptors), and tool execution patterns. For information about the underlying graph execution engine, see [Graph Core Framework](#3). For multi-agent orchestration patterns, see [Multi-Agent Orchestration](#5).

## Agent Framework Architecture

The agent framework is built as a layer on top of `spring-ai-alibaba-graph-core`, translating agent-level concepts into `StateGraph` workflows. The core abstraction is the `Agent` interface, with `ReactAgent` as the primary implementation.

### Core Class Hierarchy

```mermaid
graph TB
    Agent["Agent<br/>(abstract base class)"]
    BaseAgent["BaseAgent<br/>(extends Agent)"]
    ReactAgent["ReactAgent<br/>(extends BaseAgent)"]
    FlowAgent["FlowAgent<br/>(extends BaseAgent)"]
    
    Builder["Builder<br/>(abstract builder)"]
    DefaultBuilder["DefaultBuilder<br/>(extends Builder)"]
    
    StateGraph["StateGraph<br/>(graph-core)"]
    CompiledGraph["CompiledGraph<br/>(graph-core)"]
    
    AgentLlmNode["AgentLlmNode<br/>(LLM interaction)"]
    AgentToolNode["AgentToolNode<br/>(tool execution)"]
    
    Agent -->|"implements"| BaseAgent
    BaseAgent -->|"implements"| ReactAgent
    BaseAgent -->|"implements"| FlowAgent
    
    Builder -->|"creates"| ReactAgent
    DefaultBuilder -->|"extends"| Builder
    
    ReactAgent -->|"compiles to"| StateGraph
    StateGraph -->|"produces"| CompiledGraph
    
    ReactAgent -->|"contains"| AgentLlmNode
    ReactAgent -->|"contains"| AgentToolNode
    
    AgentLlmNode -->|"uses"| ChatClient["ChatClient<br/>(Spring AI)"]
    AgentToolNode -->|"executes"| ToolCallback["ToolCallback<br/>(Spring AI)"]
```

**Agent Type Hierarchy**

The `Agent` abstract base class defines the common interface for all agents, with key methods:
- `invoke()` / `stream()`: Execute the agent with input [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java:51-128]()
- `call()`: Convenience methods for message-based invocation [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java:100-115]()
- `asNode()`: Convert the agent into a graph node for composition [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Agent.java:125-127]()

`BaseAgent` provides common functionality including state management, output key handling, and graph compilation. `ReactAgent` implements the ReAct pattern with LLM reasoning and tool execution loops [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:96-154]().

### ReactAgent Compilation to StateGraph

A `ReactAgent` compiles into a `StateGraph` with specific nodes and edges implementing the ReAct loop:

```mermaid
graph LR
    START["START"]
    BeforeAgentHooks["beforeAgent Hooks<br/>(optional)"]
    BeforeModelHooks["beforeModel Hooks<br/>(optional)"]
    AgentModel["_AGENT_MODEL_<br/>(AgentLlmNode)"]
    AfterModelHooks["afterModel Hooks<br/>(optional)"]
    AgentTool["_AGENT_TOOL_<br/>(AgentToolNode)"]
    AfterAgentHooks["afterAgent Hooks<br/>(optional)"]
    END["END"]
    
    START --> BeforeAgentHooks
    BeforeAgentHooks --> BeforeModelHooks
    BeforeModelHooks --> AgentModel
    AgentModel --> AfterModelHooks
    AfterModelHooks -->|"has tool calls"| AgentTool
    AfterModelHooks -->|"no tool calls"| AfterAgentHooks
    AgentTool --> BeforeModelHooks
    AfterAgentHooks --> END
```

**Graph Node Constants**

The framework uses reserved node identifiers defined in `RunnableConfig`:
- `_AGENT_MODEL_` (`RunnableConfig.AGENT_MODEL_NAME`): The LLM reasoning node [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:42]()
- `_AGENT_TOOL_` (`RunnableConfig.AGENT_TOOL_NAME`): The tool execution node [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:43]()
- `_AGENT_HOOK_*`: Hook node name prefix [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:44]()

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:303-393](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:42-44]()

## ReactAgent and the ReAct Pattern

`ReactAgent` implements the ReAct (Reasoning and Acting) pattern, which alternates between:
1. **Reasoning**: The agent calls the LLM to decide what to do next.
2. **Acting**: The agent executes tools based on the LLM's decision.
3. **Observing**: Tool results are fed back to the LLM for the next reasoning step.

### Building a ReactAgent

```mermaid
graph TB
    BuilderAPI["ReactAgent.builder()"]
    DefaultBuilder["DefaultBuilder"]
    Configuration["Configuration<br/>- name: agent name<br/>- model: ChatModel<br/>- tools: List&lt;ToolCallback&gt;<br/>- systemPrompt: String<br/>- hooks: List&lt;Hook&gt;<br/>- interceptors: List&lt;Interceptor&gt;"]
    
    AgentLlmNode["AgentLlmNode<br/>(created internally)"]
    AgentToolNode["AgentToolNode<br/>(created internally)"]
    CompileConfig["CompileConfig<br/>(checkpoint, executor)"]
    ReactAgent["ReactAgent instance"]
    
    BuilderAPI --> DefaultBuilder
    DefaultBuilder --> Configuration
    Configuration --> AgentLlmNode
    Configuration --> AgentToolNode
    Configuration --> CompileConfig
    AgentLlmNode --> ReactAgent
    AgentToolNode --> ReactAgent
    CompileConfig --> ReactAgent
```

**Builder Pattern**

The `ReactAgent.Builder` class provides a fluent API for configuration:

| Method | Purpose |
|--------|---------|
| `name(String)` | Set agent name (required) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:55]() |
| `model(ChatModel)` | Set the LLM model (required) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:101]() |
| `tools(List<ToolCallback>)` | Register tool callbacks [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:140]() |
| `systemPrompt(String)` | Set the system prompt [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:106]() |
| `instruction(String)` | Set instruction message prepended to user input [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:111]() |
| `hooks(List<Hook>)` | Add execution hooks [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:181]() |
| `interceptors(List<Interceptor>)` | Add interceptors [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:186]() |
| `saver(BaseCheckpointSaver)` | Configure state persistence [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:166]() |
| `outputKey(String)` | Specify output key for state [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:70]() |
| `outputSchema(String)` | Set JSON schema for output validation [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:75]() |
| `outputType(Class<?>)` | Auto-generate schema from type [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java:80]() |

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:157-161](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/DefaultBuilder.java:56-168]()

### ReactAgent Execution Flow

The execution flow demonstrates how `ReactAgent` compiles to a graph and executes the ReAct loop:

```mermaid
sequenceDiagram
    participant User
    participant ReactAgent
    participant StateGraph
    participant NodeExecutor
    participant AgentLlmNode
    participant ChatClient
    participant AgentToolNode
    participant ToolCallback
    participant State as OverAllState
    
    User->>ReactAgent: call(message)
    ReactAgent->>ReactAgent: initGraph()
    ReactAgent->>StateGraph: compile()
    StateGraph->>ReactAgent: CompiledGraph
    
    ReactAgent->>NodeExecutor: execute(START)
    
    loop ReAct Loop
        NodeExecutor->>AgentLlmNode: apply(state, config)
        AgentLlmNode->>ChatClient: prompt(messages).call()
        ChatClient-->>AgentLlmNode: ChatResponse with tool calls
        AgentLlmNode->>State: update("messages", AssistantMessage)
        AgentLlmNode-->>NodeExecutor: Map("messages", AssistantMessage)
        
        NodeExecutor->>NodeExecutor: makeModelToTools(state)
        
        alt Has Tool Calls
            NodeExecutor->>AgentToolNode: apply(state, config)
            AgentToolNode->>ToolCallback: execute(args)
            ToolCallback-->>AgentToolNode: tool result
            AgentToolNode->>State: update("messages", ToolResponseMessage)
            AgentToolNode-->>NodeExecutor: Map("messages", ToolResponseMessage)
            NodeExecutor->>NodeExecutor: makeToolsToModelEdge(state)
        else No Tool Calls
            NodeExecutor->>NodeExecutor: route to END
        end
    end
    
    NodeExecutor-->>ReactAgent: OverAllState (final)
    ReactAgent->>ReactAgent: extractAssistantMessage()
    ReactAgent-->>User: AssistantMessage
```

**Routing Logic**

The `ReactAgent` uses conditional edges to route between nodes:

1. **`makeModelToTools`**: Routes from `_AGENT_MODEL_` based on whether the LLM returned tool calls. It checks for `AssistantMessage.hasToolCalls()` and routes to `_AGENT_TOOL_` if tool calls exist, otherwise to `END` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:749-775]().
   
2. **`makeToolsToModelEdge`**: Routes from `_AGENT_TOOL_` back to model or `END`. It validates all requested tools were executed and routes back to `_AGENT_MODEL_` to continue the loop [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:783-820]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:749-842](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:86-139]()

## AgentLlmNode: LLM Interaction

`AgentLlmNode` is responsible for all interactions with the Large Language Model. It wraps Spring AI's `ChatClient` and manages message preparation, tool configuration, and response handling. For details, see [AgentLlmNode and AgentToolNode](#4.2).

### AgentLlmNode Architecture

```mermaid
graph TB
    AgentLlmNode["AgentLlmNode"]
    ChatClient["ChatClient<br/>(Spring AI)"]
    ChatModel["ChatModel<br/>(DashScope/OpenAI/etc)"]
    ModelInterceptor["ModelInterceptor[]<br/>(interceptor chain)"]
    ToolCallback["ToolCallback[]<br/>(available tools)"]
    
    State["OverAllState<br/>(input: messages)"]
    RunnableConfig["RunnableConfig<br/>(threadId, metadata)"]
    
    SystemPrompt["systemPrompt<br/>(agent instructions)"]
    OutputSchema["outputSchema<br/>(JSON schema)"]
    TemplateRenderer["TemplateRenderer<br/>(prompt templating)"]
    
    AgentLlmNode -->|"uses"| ChatClient
    ChatClient -->|"delegates to"| ChatModel
    AgentLlmNode -->|"applies"| ModelInterceptor
    AgentLlmNode -->|"registers"| ToolCallback
    
    State -->|"input"| AgentLlmNode
    RunnableConfig -->|"config"| AgentLlmNode
    
    SystemPrompt -->|"configures"| AgentLlmNode
    OutputSchema -->|"validates"| AgentLlmNode
    TemplateRenderer -->|"renders"| AgentLlmNode
    
    AgentLlmNode -->|"output"| Result["Map&lt;String, Object&gt;<br/>messages: AssistantMessage<br/>or Flux&lt;ChatResponse&gt;"]
```

**Key Responsibilities**

1. **Message Preparation**: Augments user messages with output schema requirements and renders templated messages with state variables [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:164-165]().
2. **Model Configuration**: Sets up `ChatOptions` with tool callbacks, system prompts, and advisors [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:173-200]().
3. **Interceptor Execution**: Chains `ModelInterceptor` instances for request/response modification [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:239-240]().
4. **Streaming Support**: Returns either blocking `AssistantMessage` or streaming `Flux<ChatResponse>` based on `_stream_` metadata [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:202-213]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:64-294]()

## AgentToolNode: Tool Execution

`AgentToolNode` executes tool calls returned by the LLM, managing both sequential and parallel execution with proper error handling and state updates. For details, see [AgentLlmNode and AgentToolNode](#4.2).

### AgentToolNode Architecture

```mermaid
graph TB
    AgentToolNode["AgentToolNode<br/>(NodeActionWithConfig)"]
    ToolCallback["ToolCallback[]<br/>(registered tools)"]
    ToolInterceptor["ToolInterceptor[]<br/>(interceptor chain)"]
    
    ExecutionMode{"Execution Mode"}
    Sequential["executeToolCallsSequential<br/>(sequential execution)"]
    Parallel["executeToolCallsParallel<br/>(parallel with semaphore)"]
    
    ToolStateCollector["ToolStateCollector<br/>(per-tool state isolation)"]
    InterceptorChain["InterceptorChain.chainToolInterceptors"]
    ToolExecutionExceptionProcessor["ToolExecutionExceptionProcessor<br/>(error handling)"]
    
    State["OverAllState<br/>(input: messages with tool calls)"]
    Output["Map&lt;String, Object&gt;<br/>(messages: ToolResponseMessage)"]
    
    AgentToolNode -->|"contains"| ToolCallback
    AgentToolNode -->|"applies"| ToolInterceptor
    AgentToolNode --> ExecutionMode
    
    ExecutionMode -->|"parallelToolExecution=false"| Sequential
    ExecutionMode -->|"parallelToolExecution=true"| Parallel
    
    Parallel -->|"uses"| ToolStateCollector
    Sequential -->|"direct Map.putAll"| Output
    Parallel -->|"merges via KeyStrategy"| Output
    
    AgentToolNode -->|"chains"| InterceptorChain
    AgentToolNode -->|"handles errors"| ToolExecutionExceptionProcessor
    
    State -->|"input"| AgentToolNode
    AgentToolNode -->|"output"| Output
```

**Execution Modes**

`AgentToolNode` supports two execution modes configured via `parallelToolExecution` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:167-173]():

1. **Sequential Execution** (default): Tools execute one at a time in the order they appear. Updates are merged immediately [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:176-215]().
2. **Parallel Execution**: Multiple tools execute concurrently, controlled by `maxParallelTools` semaphore (default: CPU cores * 2) [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:290-358](). It uses `ToolStateCollector` for state isolation.

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:98-253]()

## Hooks System

Hooks provide interception points in the agent execution lifecycle. For detailed information, see [Hooks System](#4.3).

### Hook Positions

The framework defines hook positions via `HookPosition` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/HookPosition.java:16-33]():

| Position | Execution Point |
|----------|----------------|
| `BEFORE_AGENT` | Before agent starts (once per invocation) |
| `BEFORE_MODEL` | Before each LLM call (in ReAct loop) |
| `AFTER_MODEL` | After each LLM response (in ReAct loop) |
| `AFTER_AGENT` | After agent completes (once per invocation) |

### Hook Integration in ReactAgent

Hooks are added as graph nodes during `ReactAgent.initGraph()` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:333-392](). Each hook gets a unique node ID and hooks at the same position are chained sequentially [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:471-499]().

## Interceptors System

Interceptors provide request/response interception at the model and tool boundaries. For detailed information, see [Interceptors System](#4.4).

### Interceptor Interfaces

Interceptors follow the chain-of-responsibility pattern:
- `ModelInterceptor`: Intercepts LLM requests/responses [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ModelInterceptor.java:16-30]().
- `ToolInterceptor`: Intercepts tool calls [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/ToolInterceptor.java:16-30]().

The `InterceptorChain` class handles the recursive wrapping of interceptors [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java:28-68]().

## Tool Execution and ToolCallbacks

`AgentToolNode` executes tools through Spring AI's `ToolCallback` interface. For detailed information, see [Tool Execution and ToolCallbacks](#4.5).

### Async Tool Support

The framework automatically detects and executes async tools. If a tool implements `AsyncToolCallback`, it is executed asynchronously via `CompletableFuture.runAsync()` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:725-740](). For `CancellableAsyncToolCallback`, a `CancellationToken` is provided for graceful cancellation on timeout [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:742-798]().

## RunnableConfig and Execution Metadata

`RunnableConfig` carries runtime configuration and metadata. For more details, see [RunnableConfig and Execution Metadata](#4.6).

### RunnableConfig Structure

`RunnableConfig` provides immutable configuration like `threadId`, `checkPointId`, and `metadata`, while providing a mutable `context` for inter-node communication [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:68-85]().

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:40-96]()

## Message Types and State Flow

The agent framework uses Spring AI's message types to represent conversation history. For more details, see [Message Types and State Flow](#4.7).

### Message Flow in ReAct Loop

Conversation history is maintained under the `"messages"` key in `OverAllState` using an `AppendStrategy` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:731](). `AgentLlmNode` appends `AssistantMessage` results, while `AgentToolNode` appends `ToolResponseMessage` results [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:211]().

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:749-820](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:407-443]()

---

