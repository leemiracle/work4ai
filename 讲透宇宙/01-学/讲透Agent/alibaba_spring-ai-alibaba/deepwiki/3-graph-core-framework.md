<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 3 Graph Core Framework · fetched 2026-11-13 -->

# Graph Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [spring-ai-alibaba-admin/spring-ai-alibaba-admin-server-core/src/main/java/com/alibaba/cloud/ai/studio/core/agent/BasicAgentExecutor.java](spring-ai-alibaba-admin/spring-ai-alibaba-admin-server-core/src/main/java/com/alibaba/cloud/ai/studio/core/agent/BasicAgentExecutor.java)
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



The `spring-ai-alibaba-graph-core` module provides the foundational execution engine for building stateful AI workflows through directed graph structures. It implements a `StateGraph` abstraction that compiles into an optimized `CompiledGraph` for execution, with support for parallel processing, streaming, checkpointing, and state persistence.

This page covers the core graph execution framework. For agent-specific abstractions built on top of this framework (ReactAgent, FlowAgent, etc.), see [Agent Framework](#4). For practical examples, see [Studio and Chat UI](#9).

## Core Architecture

The graph-core framework consists of three primary layers: graph definition, compilation, and execution.

**Graph Core Architecture**

```mermaid
graph TB
    subgraph "Definition Layer"
        StateGraph["StateGraph<br/>Builder API"]
        Nodes["Node Definitions<br/>NodeAction"]
        Edges["Edge Definitions<br/>EdgeAction"]
        KeyStrategyFactory["KeyStrategyFactory<br/>State Merge Rules"]
    end
    
    subgraph "Compilation Layer"
        CompiledGraph["CompiledGraph<br/>Optimized Execution Plan"]
        NodeFactories["Node Factories<br/>Thread-safe Creation"]
        EdgeMappings["Edge Mappings<br/>Routing Logic"]
        CompileConfig["CompileConfig<br/>Checkpoints, Interrupts"]
    end
    
    subgraph "Execution Layer"
        MainGraphExecutor["MainGraphExecutor<br/>Entry Point"]
        NodeExecutor["NodeExecutor<br/>Node Processing"]
        GraphRunnerContext["GraphRunnerContext<br/>Execution State"]
        OverAllState["OverAllState<br/>Shared State"]
    end
    
    subgraph "Support Systems"
        BaseCheckpointSaver["BaseCheckpointSaver<br/>State Persistence"]
        StateSerializer["StateSerializer<br/>Serialization"]
        ParallelNode["ParallelNode<br/>Concurrent Execution"]
    end
    
    StateGraph -->|"compile()"| CompiledGraph
    CompiledGraph -->|"invoke()/stream()"| MainGraphExecutor
    MainGraphExecutor -->|"delegates to"| NodeExecutor
    NodeExecutor -->|"updates"| GraphRunnerContext
    GraphRunnerContext -->|"maintains"| OverAllState
    
    CompiledGraph -->|"uses"| NodeFactories
    CompiledGraph -->|"uses"| EdgeMappings
    CompiledGraph -->|"configured by"| CompileConfig
    
    NodeExecutor -->|"persists via"| BaseCheckpointSaver
    OverAllState -->|"serialized by"| StateSerializer
    NodeExecutor -->|"executes"| ParallelNode
```

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java:58-135](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:68-139](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java:57-150]()

## StateGraph Definition and Compilation

A `StateGraph` is constructed using a builder pattern, defining nodes (computation units) and edges (routing logic) before compilation.

**StateGraph to CompiledGraph Transformation**

```mermaid
graph LR
    subgraph "Definition"
        SG["StateGraph"]
        N1["addNode('A', action)"]
        N2["addNode('B', action)"]
        E1["addEdge('A', 'B')"]
        E2["addEdge(START, 'A')"]
        E3["addEdge('B', END)"]
    end
    
    subgraph "Compilation"
        Validate["Validation<br/>- Entry point exists<br/>- No dangling edges<br/>- Node references valid"]
        ProcessNodes["Process Nodes<br/>- Create factories<br/>- Handle subgraphs"]
        ProcessEdges["Process Edges<br/>- Resolve conditionals<br/>- Create ParallelNodes"]
        OptimizeGraph["Optimize<br/>- Merge edges<br/>- Flatten structures"]
    end
    
    subgraph "Result"
        CG["CompiledGraph<br/>nodeFactories<br/>edges<br/>keyStrategyMap"]
    end
    
    SG --> Validate
    Validate --> ProcessNodes
    ProcessNodes --> ProcessEdges
    ProcessEdges --> OptimizeGraph
    OptimizeGraph --> CG
```

The compilation process validates the graph structure, converts node actions into thread-safe factories, and optimizes edge routing. Special node types like `ParallelNode` are automatically created during compilation when multiple edges fan out from a single node. For details, see [StateGraph Definition and Compilation](#3.1).

**Basic StateGraph Construction:**

```java
StateGraph workflow = new StateGraph()
    .addNode("node_1", node_async(state -> Map.of("key", "value")))
    .addNode("node_2", node_async(state -> Map.of("key", "value2")))
    .addEdge(START, "node_1")
    .addEdge("node_1", "node_2")
    .addEdge("node_2", END);

CompiledGraph app = workflow.compile();
```

Sources: [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java:147-188](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java:98-135]()

## Node Types and Node Actions

Nodes execute actions that transform the graph state. The framework provides multiple action interfaces for different execution patterns. For details, see [Node Types and Node Actions](#3.2).

**Node Action Hierarchy**

```mermaid
graph TB
    NodeAction["NodeAction<br/>apply(OverAllState): Map"]
    
    AsyncNodeAction["AsyncNodeAction<br/>apply(OverAllState): CompletableFuture"]
    
    NodeActionWithConfig["NodeActionWithConfig<br/>apply(OverAllState, RunnableConfig): Map"]
    
    AsyncNodeActionWithConfig["AsyncNodeActionWithConfig<br/>apply(OverAllState, RunnableConfig): CompletableFuture"]
    
    InterruptableAction["InterruptableAction<br/>interrupt(): Optional<br/>interruptAfter(): Optional"]
    
    CommandAction["CommandAction<br/>Returns Command<br/>(goto + update)"]
    
    MultiCommandAction["MultiCommandAction<br/>Returns MultiCommand<br/>(parallel targets)"]
    
    NodeAction -->|"async wrapper"| AsyncNodeAction
    NodeActionWithConfig -->|"async wrapper"| AsyncNodeActionWithConfig
    AsyncNodeActionWithConfig -->|"can implement"| InterruptableAction
    AsyncNodeActionWithConfig -->|"can return"| CommandAction
    AsyncNodeActionWithConfig -->|"can return"| MultiCommandAction
```

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/action/AsyncNodeActionWithConfig.java:1-30](), [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java:194-212]()

## NodeExecutor and Execution Flow

The `NodeExecutor` implements the core execution loop, processing nodes sequentially while managing state updates, checkpoint creation, and routing decisions. For details, see [NodeExecutor and Execution Flow](#3.3).

**NodeExecutor Execution Flow**

```mermaid
sequenceDiagram
    participant MG as MainGraphExecutor
    participant NE as NodeExecutor
    participant GRC as GraphRunnerContext
    participant Action as NodeAction
    participant State as OverAllState
    participant CP as CheckpointSaver
    
    MG->>NE: execute(context, resultValue)
    NE->>GRC: getCurrentNodeId()
    NE->>GRC: getNodeAction(nodeId)
    
    alt InterruptableAction
        NE->>Action: interrupt(nodeId, state, config)
        alt Should Interrupt
            Action-->>NE: InterruptionMetadata
            NE-->>MG: GraphResponse.done(metadata)
        end
    end
    
    NE->>GRC: doListeners(NODE_BEFORE, null)
    NE->>Action: apply(state, config)
    Action-->>NE: CompletableFuture<Map>
    
    alt Contains Flux
        NE->>NE: handleEmbeddedFlux()
        Note over NE: Process streaming responses
    end
    
    alt Contains ParallelGraphFlux
        NE->>NE: handleParallelGraphFlux()
        Note over NE: Process parallel branches
    end
    
    NE->>Action: interruptAfter(nodeId, state, update, config)
    alt Should Interrupt After
        Action-->>NE: InterruptionMetadata
        NE->>GRC: mergeIntoCurrentState(update)
        NE->>GRC: nextNodeId(currentNodeId, state)
        NE->>GRC: buildNodeOutputAndAddCheckpoint(update)
        NE->>GRC: doListeners(NODE_AFTER, null)
        NE-->>MG: GraphResponse.done(metadata)
    end
    
    NE->>GRC: mergeIntoCurrentState(update)
    NE->>GRC: nextNodeId(currentNodeId, state)
    NE->>GRC: buildNodeOutputAndAddCheckpoint(update)
    NE->>CP: save(checkpoint)
    NE->>GRC: doListeners(NODE_AFTER, null)
    
    NE->>MG: Continue with next node
```

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:84-212]()

## State Management with OverAllState

`OverAllState` maintains shared data throughout workflow execution, using `KeyStrategy` implementations to control how state updates are merged. For details, see [State Management with OverAllState](#3.4).

**State Merge Strategies**

```mermaid
graph TB
    subgraph "State Update Flow"
        NodeAction["Node Action<br/>Returns Map"]
        OverAllState["OverAllState<br/>Current State"]
        KeyStrategyFactory["KeyStrategyFactory<br/>Per-key Strategies"]
        
        NodeAction -->|"update map"| MergeProcess
        OverAllState -->|"existing state"| MergeProcess
        KeyStrategyFactory -->|"strategy for each key"| MergeProcess
        
        MergeProcess["Merge Process<br/>For each key in update"]
        
        MergeProcess -->|"key: 'messages'"| AppendStrategy["AppendStrategy<br/>Append to list"]
        MergeProcess -->|"key: 'result'"| ReplaceStrategy["ReplaceStrategy<br/>Replace value"]
        MergeProcess -->|"key: 'custom'"| CustomStrategy["Custom KeyStrategy<br/>User-defined logic"]
        
        AppendStrategy --> NewState["Updated State"]
        ReplaceStrategy --> NewState
        CustomStrategy --> NewState
    end
```

Sources: [spring-ai-alibaba-graph-core/src/test/java/com/alibaba/cloud/ai/graph/StateGraphTest.java:133-140](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/state/strategy/AppendStrategy.java:1-50]()

## Parallel Execution with ParallelNode

The `ParallelNode` enables concurrent execution of multiple graph branches when edges fan out from a single node. It manages thread pools, state isolation, and result aggregation. For details, see [Parallel Execution with ParallelNode](#3.5).

**ParallelNode Architecture**

```mermaid
graph TB
    subgraph "Graph Structure"
        NodeA["Node A"]
        ParallelNode["ParallelNode<br/>__PARALLEL__A"]
        NodeB1["Node B1"]
        NodeB2["Node B2"]
        NodeB3["Node B3"]
        NodeC["Node C<br/>(Target)"]
        
        NodeA -->|"multiple edges"| ParallelNode
        ParallelNode -.->|"parallel exec"| NodeB1
        ParallelNode -.->|"parallel exec"| NodeB2
        ParallelNode -.->|"parallel exec"| NodeB3
        NodeB1 -->|"aggregate"| NodeC
        NodeB2 -->|"aggregate"| NodeC
        NodeB3 -->|"aggregate"| NodeC
    end
    
    subgraph "Execution Details"
        Executor["ThreadPoolExecutor<br/>Configurable via RunnableConfig"]
        Semaphore["Semaphore<br/>maxParallelTools limit"]
        ToolStateCollector["ToolStateCollector<br/>Per-branch state isolation"]
        AggregationStrategy["NodeAggregationStrategy<br/>ALL_OF / FIRST_OF / FIRST_NON_ERROR"]
        
        Executor -->|"manages"| Semaphore
        ParallelNode -->|"uses"| Executor
        ParallelNode -->|"uses"| ToolStateCollector
        ParallelNode -->|"uses"| AggregationStrategy
    end
```

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/internal/node/ParallelNode.java:55-200]()

## Streaming Architecture

The graph-core framework supports streaming execution through `Flux<GraphResponse<NodeOutput>>`, enabling progressive output emission during long-running operations. For details, see [Streaming Architecture](#3.6).

**Streaming Data Flow**

```mermaid
graph TB
    subgraph "Node Returns Flux"
        NodeAction["Node Action"]
        FluxReturn["Returns Map with<br/>Flux<ChatResponse>"]
    end
    
    subgraph "NodeExecutor Processing"
        GetEmbedFlux["getEmbedFlux()<br/>Detects Flux in state"]
        TransformFlux["transformFluxToGraphResponse()<br/>Wraps in GraphResponse"]
        ChunkAggregation["Chunk Aggregation<br/>AssistantMessage merging"]
        FinalEmit["Emit Final<br/>GraphResponse.done()"]
    end
    
    subgraph "Output Types"
        StreamingOutput["StreamingOutput<br/>Incremental chunks"]
        NodeOutput["NodeOutput<br/>Final state snapshot"]
        InterruptionMetadata["InterruptionMetadata<br/>Pause/resume signal"]
    end
    
    NodeAction --> FluxReturn
    FluxReturn --> GetEmbedFlux
    GetEmbedFlux --> TransformFlux
    TransformFlux --> ChunkAggregation
    ChunkAggregation --> StreamingOutput
    ChunkAggregation --> FinalEmit
    FinalEmit --> NodeOutput
```

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:153-170]()

## Checkpoint System and State Persistence

The checkpoint system enables workflow persistence and resumption through pluggable `BaseCheckpointSaver` implementations. For details, see [Checkpoint System and State Persistence](#3.7).

**Checkpoint Architecture**

```mermaid
graph TB
    subgraph "Checkpoint Creation"
        NodeExecutor["NodeExecutor"]
        GRC["GraphRunnerContext"]
        Checkpoint["Checkpoint<br/>- nodeId<br/>- nextNodeId<br/>- state<br/>- serialized data"]
    end
    
    subgraph "Saver Implementations"
        BaseCheckpointSaver["BaseCheckpointSaver<br/>Abstract Interface"]
        MemorySaver["MemorySaver<br/>In-memory storage"]
        FileSystemSaver["FileSystemSaver<br/>File-based persistence"]
        PostgresSaver["PostgresSaver<br/>PostgreSQL backend"]
        RedisSaver["RedisSaver<br/>Redis backend"]
    end
    
    subgraph "Serialization"
        StateSerializer["StateSerializer<br/>Interface"]
        JacksonSerializer["SpringAIJacksonStateSerializer"]
    end
    
    NodeExecutor -->|"buildNodeOutputAndAddCheckpoint()"| GRC
    GRC -->|"addCheckpoint()"| Checkpoint
    Checkpoint -->|"save via"| BaseCheckpointSaver
    
    BaseCheckpointSaver <|-- MemorySaver
    BaseCheckpointSaver <|-- FileSystemSaver
    
    Checkpoint -->|"serializes state with"| StateSerializer
    StateSerializer <|-- JacksonSerializer
```

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/GraphRunnerContext.java:243-320]()

## State Serialization with Jackson

The `StateSerializer` interface enables pluggable serialization strategies. The default `SpringAIJacksonStateSerializer` handles Spring AI types with special normalization logic. For details, see [State Serialization with Jackson](#3.8).

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/ReactAgent.java:133-135]()

## Interruption and Resume System

The interruption system enables human-in-the-loop workflows by pausing execution at specified points and resuming with feedback. For details, see [Interruption and Resume System](#3.9).

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:105-119](), [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/executor/NodeExecutor.java:168-188]()

## Conditional Routing and Edge Actions

Conditional edges enable dynamic routing decisions based on state, supporting both single-target and multi-target routing. For details, see [Conditional Routing and Edge Actions](#3.10).

Sources: [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/CompiledGraph.java:149-186]()

---

