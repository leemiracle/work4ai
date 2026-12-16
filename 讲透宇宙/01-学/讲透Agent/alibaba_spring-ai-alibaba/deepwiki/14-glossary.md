<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 14 Glossary · fetched 2026-11-13 -->

# Glossary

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
- [spring-ai-alibaba-agent-framework/README.md](spring-ai-alibaba-agent-framework/README.md)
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
- [spring-ai-alibaba-graph-core/README.md](spring-ai-alibaba-graph-core/README.md)
- [spring-ai-alibaba-graph-core/pom.xml](spring-ai-alibaba-graph-core/pom.xml)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/InterruptableAction.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/InterruptableAction.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/SubCompiledGraphNodeAction.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/SubCompiledGraphNodeAction.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/scheduling/ScheduledAgentTask.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/scheduling/ScheduledAgentTask.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/GenericMapDeserializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/GenericMapDeserializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonDeserializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonDeserializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonStateSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonStateSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/SpringAIJacksonStateSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/SpringAIJacksonStateSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/ZhiPuAIAssistantMessageHandler.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/ZhiPuAIAssistantMessageHandler.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/SpringAIStateSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/SpringAIStateSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/ZhiPuAIAssistantMessageSerializer.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/std/ZhiPuAIAssistantMessageSerializer.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/GraphFlux.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/GraphFlux.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/ParallelGraphFlux.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/ParallelGraphFlux.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/StreamingOutput.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/StreamingOutput.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/DurationAndChatResponseSerializationTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/DurationAndChatResponseSerializationTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/EdgeCaseSerializationTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/EdgeCaseSerializationTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/GraphResponseSerializationRoundTripTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/GraphResponseSerializationRoundTripTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/InnerClassSerializationTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/InnerClassSerializationTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/NormalizationSideEffectsTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/NormalizationSideEffectsTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/checkpoint/savers/PostgresSaverTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/checkpoint/savers/PostgresSaverTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/plain_text/JacksonContainerTypeRecognitionTest.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/plain_text/JacksonContainerTypeRecognitionTest.java)
- [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/stream/LLmNodeAction.java](spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/stream/LLmNodeAction.java)
- [spring-ai-alibaba-studio/README.md](spring-ai-alibaba-studio/README.md)
- [spring-ai-alibaba-studio/agent-chat-ui/README.md](spring-ai-alibaba-studio/agent-chat-ui/README.md)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/pom.xml](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/pom.xml)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosContextHolder.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosContextHolder.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosOptions.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosOptions.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/ObservationConfiguration.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/ObservationConfiguration.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/AgentVO.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/AgentVO.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/McpServersVO.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/vo/McpServersVO.java)
- [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/test/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilderInterceptorTest.java](spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/test/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilderInterceptorTest.java)

</details>



This glossary defines technical terms, architectural concepts, and domain-specific jargon used within the Spring AI Alibaba codebase. It is designed to assist onboarding engineers in navigating the relationship between high-level agentic concepts and their concrete implementations.

## Core Graph Runtime

The foundational layer for workflow orchestration, state management, and execution.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **StateGraph** | The developer-facing API used to define nodes, edges, and state transition logic. It is the blueprint of a workflow before execution. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/StateGraph.java:60-60]() |
| **CompiledGraph** | The read-only, thread-safe executable representation of a `StateGraph`. Created via the `compile()` method. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java:58-58]() |
| **OverAllState** | A thread-safe container representing the shared memory of a graph execution. It holds key-value pairs accessible by all nodes. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/OverAllState.java:18-18]() |
| **NodeExecutor** | The component responsible for invoking node actions, handling state updates, and managing the transition to subsequent nodes. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:68-68]() |
| **GraphRunnerContext** | A contextual object passed through the execution flow, containing the current state, configuration, and runtime metadata. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java:20-20]() |
| **RunnableConfig** | Configuration parameters for a graph execution, including `threadId` for state isolation and `checkpointId` for resumption. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/RunnableConfig.java:23-23]() |
| **ParallelNode** | A specialized node type that executes multiple target nodes concurrently, typically triggered by multi-target edges. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java:21-21]() |
| **NodeAggregationStrategy** | Logic used by `ParallelNode` to determine when to complete execution (e.g., `ALL_OF` or `ANY_OF` targets finished). | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java:61-61]() |
| **NodeAction** | The functional interface defining the logic executed within a graph node. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/AsyncNodeAction.java:21-21]() |
| **AsyncNodeAction** | An asynchronous version of a node action, returning a `CompletableFuture`. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/AsyncNodeAction.java:21-21]() |

**Workflow Compilation and Execution Flow**
```mermaid
graph TD
    "StateGraph[StateGraph.java]" -- "compile()" --> "CompiledGraph[CompiledGraph.java]"
    "CompiledGraph[CompiledGraph.java]" -- "invoke(State)" --> "NodeExecutor[NodeExecutor.java]"
    subgraph "Execution Runtime"
        "NodeExecutor[NodeExecutor.java]" --> "GraphRunnerContext[GraphRunnerContext.java]"
        "GraphRunnerContext[GraphRunnerContext.java]" --> "OverAllState[OverAllState.java]"
        "NodeExecutor[NodeExecutor.java]" --> "NodeAction[AsyncNodeAction.java]"
    end
    "NodeAction[AsyncNodeAction.java]" -- "Update" --> "OverAllState[OverAllState.java]"
```
Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java:98-142](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:96-126]()

## State Management & Persistence

Mechanisms for handling data consistency and long-running process recovery.

*   **KeyStrategy**: Defines how new data is merged into an existing key in the `OverAllState`. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/KeyStrategy.java:21-21]()
    *   **ReplaceStrategy**: Overwrites the existing value with the new one. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/ReplaceStrategy.java:56-56]()
    *   **AppendStrategy**: Appends the new value to the existing collection (commonly used for `messages`). [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/AppendStrategy.java:55-55]()
*   **Checkpoint**: A snapshot of the `OverAllState` at a specific point in the graph execution. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/checkpoint/Checkpoint.java:21-21]()
*   **CheckpointSaver**: Interface for persisting checkpoints to various backends. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/checkpoint/BaseCheckpointSaver.java:20-20]()
    *   **MemorySaver**: An in-memory implementation for testing or ephemeral agents. [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentTest.java:29-29]()
*   **JacksonStateSerializer**: The default serializer for converting state data to JSON using Jackson. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonStateSerializer.java:20-20]()
*   **TypeMapper**: A utility for mapping complex Java types to JSON schemas and back, used in structured output. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/JacksonDeserializer.java:20-20]()
*   **OverAllStateFactory**: A functional interface for creating new instances of `OverAllState` during deserialization. [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/serializer/plain_text/jackson/SpringAIJacksonStateSerializer.java:136-136]()

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/StateGraph.java:133-140](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java:102-116]()

## Agent Framework Concepts

High-level abstractions for building intelligent agents with reasoning and tool-calling capabilities.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ReactAgent** | An agent implementing the ReAct (Reason + Act) pattern, orchestrating an LLM node and a Tool node. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:96-96]() |
| **AgentLlmNode** | The reasoning component of a `ReactAgent`. It renders prompts and calls the `ChatModel`. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:64-64]() |
| **AgentToolNode** | The action component of a `ReactAgent`. It executes tool calls generated by the LLM. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:98-98]() |
| **Hook** | An extension point that executes at specific positions in the agent's lifecycle (e.g., `BEFORE_MODEL`). | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/Hook.java:34-34]() |
| **HookPosition** | Enum defining where a hook is injected (e.g., `BEFORE_AGENT`, `AFTER_MODEL`). | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/HookPosition.java:35-35]() |
| **Interceptor** | A wrapper around Model or Tool calls, used for cross-cutting concerns like retries or logging. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/Interceptor.java:19-19]() |
| **InterceptorChain** | Orchestrates the sequential execution of multiple interceptors. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/interceptor/InterceptorChain.java:27-27]() |
| **ToolCallback** | The Spring AI interface for a tool's executable logic and metadata. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:66-66]() |
| **InterruptableAction** | An interface for nodes that can be interrupted before or after execution for HITL workflows. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/InterruptableAction.java:26-26]() |
| **HITL** | Human-in-the-Loop; a pattern where execution is interrupted for human approval or feedback. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/hook/hip/HumanInTheLoopHook.java:43-43]() |
| **Context Engineering** | Best practices for managing agent memory and prompts to improve reliability. | [README.md:41-41]() |
| **Sandbox** | An isolated environment for executing untrusted code (e.g., Python runners) generated by agents. | [pom.xml:55-55]() |

**Agent Internal Structure**
```mermaid
graph LR
    subgraph "ReactAgent[ReactAgent.java]"
        "START" --> "AgentLlmNode[AgentLlmNode.java]"
        "AgentLlmNode[AgentLlmNode.java]" --> "AgentToolNode[AgentToolNode.java]"
        "AgentToolNode[AgentToolNode.java]" --> "AgentLlmNode[AgentLlmNode.java]"
        "AgentLlmNode[AgentLlmNode.java]" --> "END"
    end
    "AgentLlmNode[AgentLlmNode.java]" -.-> "ModelInterceptor[ModelInterceptor.java]"
    "AgentToolNode[AgentToolNode.java]" -.-> "ToolInterceptor[ToolInterceptor.java]"
    "AgentLlmNode[AgentLlmNode.java]" -- "Reasoning" --> "ChatModel[DashScopeChatModel.java]"
    "AgentToolNode[AgentToolNode.java]" -- "Execution" --> "ToolCallback[ToolCallback.java]"
```
Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:117-155](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:135-185](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentToolNode.java:154-173]()

## Multi-Agent & Communication

Terms related to orchestrating multiple agents and external protocols.

*   **FlowAgent**: Abstract base for agents that orchestrate other agents (e.g., `SequentialAgent`, `ParallelAgent`). [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:23-23]()
*   **FlowAgentBuilder**: Builder for constructing `FlowAgent` instances. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:41-41]()
*   **FlowGraphBuilder**: A builder that constructs complex `StateGraph` instances for multi-agent workflows. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java:19-19]()
*   **FlowGraphBuildingStrategy**: Strategy pattern for how different orchestration types (Loop, Sequential, etc.) build their graphs. [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/FlowGraphBuildingStrategy.java:36-36]()
*   **A2A (Agent-to-Agent)**: Protocol for remote agent invocation, often using Nacos for discovery. [pom.xml:156-156]()
*   **AgentCard**: Metadata describing an agent's name, description, and capabilities for discovery. [spring-ai-alibaba-bom/pom.xml:99-101]()
*   **MCP (Model Context Protocol)**: A protocol for agents to interact with external tools and data sources. [pom.xml:154-154]()
*   **DashScope**: Alibaba Cloud's AI platform, integrated via `DashScopeChatModel`. [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ReactAgentTest.java:19-20]()
*   **NacosOptions**: Configuration for Nacos-based dynamic agent and prompt management. [spring-boot-starters/spring-ai-alibaba-starter-config-nacos/src/main/java/com/alibaba/cloud/ai/agent/nacos/NacosReactAgentBuilder.java:18-18]()
*   **AgentScope**: A multi-agent runtime integration supported via a dedicated starter. [pom.xml:62-62]()

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/ParallelAgent.java:21-21](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LlmRoutingAgent.java:32-32](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LoopAgent.java:34-34]()

## Streaming & Output

Concepts related to the Flux-based reactive execution and data extraction.

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **GraphFlux** | A specialized `Flux` wrapper for streaming graph execution results. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/GraphFlux.java:29-29]() |
| **ParallelGraphFlux** | Handles streaming from multiple parallel nodes, aggregating their results. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/ParallelGraphFlux.java:30-30]() |
| **StreamingOutput** | Represents a single chunk of data emitted during a streaming execution. | [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/StreamingOutput.java:31-31]() |
| **OutputKey** | The key in the `OverAllState` where the final result of an agent or node is stored. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:118-118]() |
| **MergeStrategy** | Logic for merging results from multiple agents in a `ParallelAgent` flow. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/EnhancedParallelResultAggregator.java:19-19]() |
| **SaaS Template Renderer** | Component used to render prompts using variables from `OverAllState`. | [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/node/AgentLlmNode.java:85-85]() |
| **SkillRegistry** | A repository of agent capabilities or "skills" that can be dynamically injected. | [README.md:35-35]() |

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:153-168](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/streaming/GraphFlux.java:29-29]()