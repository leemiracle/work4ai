<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/spring-ai-alibaba · page 5 Multi-Agent Orchestration · fetched 2026-11-13 -->

# Multi-Agent Orchestration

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
- [spring-ai-alibaba-agent-framework/pom.xml](spring-ai-alibaba-agent-framework/pom.xml)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/BaseAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/BaseAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/Builder.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LlmRoutingAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LlmRoutingAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LoopAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LoopAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/ParallelAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/ParallelAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/SequentialAgent.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/SequentialAgent.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/EnhancedParallelResultAggregator.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/EnhancedParallelResultAggregator.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/RoutingNode.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/RoutingNode.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/AbstractFlowGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/AbstractFlowGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/ConditionalGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/ConditionalGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/FlowGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/FlowGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/FlowGraphBuildingStrategyRegistry.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/FlowGraphBuildingStrategyRegistry.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/LoopGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/LoopGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/ParallelGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/ParallelGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/RoutingGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/RoutingGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/SequentialGraphBuildingStrategy.java](spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/SequentialGraphBuildingStrategy.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentToolTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/AgentToolTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/FlowAgentHookTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/FlowAgentHookTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/LlmRoutingAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/LlmRoutingAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ParallelAgentIntegrationTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/ParallelAgentIntegrationTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/SequentialAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/SequentialAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/flow/LoopAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/flow/LoopAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/flow/ParallelAgentTest.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/flow/ParallelAgentTest.java)
- [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/utils/HookFactory.java](spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/utils/HookFactory.java)
- [spring-ai-alibaba-bom/pom.xml](spring-ai-alibaba-bom/pom.xml)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/SubGraphNode.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/SubGraphNode.java)
- [spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/skills/SpringAiSkillAdvisor.java](spring-ai-alibaba-graph-core/src/main/java/com/alibaba/cloud/ai/graph/skills/SpringAiSkillAdvisor.java)
- [spring-ai-alibaba-studio/README.md](spring-ai-alibaba-studio/README.md)
- [spring-ai-alibaba-studio/agent-chat-ui/README.md](spring-ai-alibaba-studio/agent-chat-ui/README.md)

</details>



Multi-Agent Orchestration provides patterns and abstractions for coordinating multiple agents in complex workflows. This page covers the `FlowAgent` abstraction and its concrete implementations: `SequentialAgent`, `ParallelAgent`, `LoopAgent`, `LlmRoutingAgent`, and `SupervisorAgent`. These patterns enable building sophisticated agent systems where multiple specialized agents work together to accomplish complex tasks.

For information about single-agent patterns and tool usage, see [ReactAgent and the ReAct Pattern](#4.1). For distributed multi-agent communication across services, see [Agent-to-Agent Communication](#6).

## FlowAgent Architecture

`FlowAgent` is the abstract base class for all composite agent patterns. Unlike `ReactAgent`, which executes a single agent's logic, `FlowAgent` implementations orchestrate multiple sub-agents by compiling them into a `StateGraph` that defines execution flow, branching logic, and data dependencies.

**Architecture Diagram: FlowAgent System**

```mermaid
graph TB
    subgraph "FlowAgent Hierarchy"
        FlowAgent["FlowAgent<br/>(Abstract Base)"]
        SequentialAgent["SequentialAgent<br/>Linear Execution"]
        ParallelAgent["ParallelAgent<br/>Concurrent Execution"]
        LoopAgent["LoopAgent<br/>Iterative Execution"]
        LlmRoutingAgent["LlmRoutingAgent<br/>LLM-Driven Routing"]
        SupervisorAgent["SupervisorAgent<br/>Supervisor Pattern"]
        
        FlowAgent --> SequentialAgent
        FlowAgent --> ParallelAgent
        FlowAgent --> LoopAgent
        FlowAgent --> LlmRoutingAgent
        FlowAgent --> SupervisorAgent
    end
    
    subgraph "Graph Building"
        FlowGraphBuilder["FlowGraphBuilder"]
        SequentialStrategy["SequentialGraphBuildingStrategy"]
        ParallelStrategy["ParallelGraphBuildingStrategy"]
        LoopStrategy["LoopGraphBuildingStrategy"]
        LlmRoutingStrategy["LlmRoutingGraphBuildingStrategy"]
        SupervisorStrategy["SupervisorGraphBuildingStrategy"]
        
        FlowGraphBuilder --> SequentialStrategy
        FlowGraphBuilder --> ParallelStrategy
        FlowGraphBuilder --> LoopStrategy
        FlowGraphBuilder --> LlmRoutingStrategy
        FlowGraphBuilder --> SupervisorStrategy
    end
    
    subgraph "Compilation"
        StateGraph["StateGraph"]
        CompiledGraph["CompiledGraph"]
    end
    
    SequentialAgent -.builds via.-> SequentialStrategy
    ParallelAgent -.builds via.-> ParallelStrategy
    LoopAgent -.builds via.-> LoopStrategy
    LlmRoutingAgent -.builds via.-> LlmRoutingStrategy
    SupervisorAgent -.builds via.-> SupervisorStrategy
    
    SequentialStrategy --> StateGraph
    ParallelStrategy --> StateGraph
    LoopStrategy --> StateGraph
    LlmRoutingStrategy --> StateGraph
    SupervisorStrategy --> StateGraph
    
    StateGraph --> CompiledGraph
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:32-113](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java:37-50](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/FlowGraphBuildingStrategy.java:1-117]()

### Core Components

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **FlowAgent** | Abstract base for composite agents | `FlowAgent` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:32-32]() |
| **FlowAgentBuilder** | Fluent builder for FlowAgent configuration | `FlowAgentBuilder<T, B>` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java:39-39]() |
| **FlowGraphBuilder** | Centralized graph construction | `FlowGraphBuilder`, `FlowGraphConfig` [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java:37-55]() |
| **Strategy Registry** | Strategy pattern for graph building | `FlowGraphBuildingStrategyRegistry` |
| **Strategies** | Pattern-specific graph builders | `SequentialGraphBuildingStrategy`, `ParallelGraphBuildingStrategy`, etc. |

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:32-113](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java:39-202](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java:37-227]()

### FlowAgent Lifecycle

All `FlowAgent` implementations follow this lifecycle:

1. **Configuration**: Builder pattern collects sub-agents, strategies, and options [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java:39-161]()
2. **Validation**: Strategy validates configuration requirements [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java:175-182]()
3. **Graph Building**: Strategy constructs `StateGraph` from sub-agents [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:76-95]()
4. **Compilation**: `StateGraph` compiles to `CompiledGraph` with optimizations [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:99-100]()
5. **Execution**: `CompiledGraph` executes via `NodeExecutor`

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:76-95](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java:189-199]()

## SequentialAgent

`SequentialAgent` executes sub-agents in a predefined linear order, where each agent's output becomes available to subsequent agents through state placeholders.

For details, see [SequentialAgent](#5.2).

**Sequential Execution Pattern**

```mermaid
graph LR
    START["START"] --> Agent1["writer_agent<br/>outputKey: article"]
    Agent1 --> Agent2["reviewer_agent<br/>instruction uses {article}"]
    Agent2 --> Agent3["translator_agent<br/>instruction uses {article}"]
    Agent3 --> END["END"]
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/SequentialAgent.java:1-67](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/FlowAgentHookTest.java:63-91]()

## ParallelAgent

`ParallelAgent` executes multiple sub-agents concurrently with the same input, then merges their results using a configurable `MergeStrategy`.

For details, see [ParallelAgent](#5.3).

**Parallel Execution and Merge Pattern**

```mermaid
graph TB
    START["START"] --> Distribute["Distribute Input"]
    
    Distribute --> Agent1["prose_writer_agent<br/>outputKey: prose_result"]
    Distribute --> Agent2["poem_writer_agent<br/>outputKey: poem_result"]
    Distribute --> Agent3["summary_agent<br/>outputKey: summary_result"]
    
    Agent1 --> ParallelNode["ParallelNode<br/>Concurrent Execution"]
    Agent2 --> ParallelNode
    Agent3 --> ParallelNode
    
    ParallelNode --> Merge["MergeStrategy.merge()<br/>Combine Results"]
    Merge --> END["END<br/>mergeOutputKey: merged_results"]
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/ParallelAgent.java:38-55](), [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/flow/ParallelAgentTest.java:150-165]()

## LoopAgent

`LoopAgent` executes a single sub-agent repeatedly based on a `LoopStrategy`. The strategy determines when to continue or terminate the loop based on conditions like iteration count or state predicates.

For details, see [LoopAgent](#5.4).

**Loop Execution Pattern**

```mermaid
graph TB
    START["START"] --> LoopInit["LoopStrategy.loopInitNodeName()<br/>Initialize loop state"]
    LoopInit --> LoopDispatch["LoopStrategy.loopDispatchNodeName()<br/>Check continue condition"]
    
    LoopDispatch -->|"shouldContinue = true"| SubAgent["sub_agent<br/>(Repeated Execution)"]
    SubAgent --> LoopDispatch
    
    LoopDispatch -->|"shouldContinue = false"| END["END"]
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LoopAgent.java:30-57](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/LoopGraphBuildingStrategy.java:41-94]()

## LlmRoutingAgent

`LlmRoutingAgent` uses an LLM to dynamically determine which sub-agent should handle a request based on agent descriptions and the input.

For details, see [LlmRoutingAgent](#5.5).

**LLM Routing Decision Flow**

```mermaid
graph TB
    START["START"] --> RoutingLLM["RoutingNode<br/>LLM Decision"]
    
    RoutingLLM -->|"Decision: writer_agent"| WriterAgent["writer_agent"]
    RoutingLLM -->|"Decision: reviewer_agent"| ReviewerAgent["reviewer_agent"]
    RoutingLLM -->|"No match"| FallbackAgent["fallback_agent<br/>(if configured)"]
    
    WriterAgent --> END["END"]
    ReviewerAgent --> END
    FallbackAgent --> END
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LlmRoutingAgent.java:26-39](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/RoutingNode.java:44-96]()

## SupervisorAgent

`SupervisorAgent` implements a central coordination pattern where a `mainAgent` (a `ReactAgent`) acts as a manager, deciding which worker agents to invoke and in what order.

For details, see [SupervisorAgent](#5.6).

**Supervisor Pattern Architecture**

```mermaid
graph TB
    START["START"] --> MainAgent["MainAgentNodeAction<br/>Supervisor Decision"]
    
    MainAgent -->|"JSON Routing Decision"| SupervisorNode["SupervisorNodeFromState<br/>Delegation"]
    
    SupervisorNode -->|"Worker A"| WorkerA["Worker Agent A"]
    SupervisorNode -->|"Worker B"| WorkerB["Worker Agent B"]
    SupervisorNode -->|"FINISH"| END["END"]
    
    WorkerA --> MainAgent
    WorkerB --> MainAgent
```

Sources: [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/SupervisorAgent.java:1-128](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/SupervisorGraphBuildingStrategy.java:43-99]()

## Nested Agent Composition

FlowAgents can be nested within other FlowAgents, enabling hierarchical workflows. Any `Agent` (including `ReactAgent` and other `FlowAgent` types) can be a sub-agent. Composition is facilitated by the `asNode()` method which allows embedding an agent's logic as a subgraph node.

For details, see [Nested Agent Composition](#5.7).

**Nested Composition Example**

```mermaid
graph TB
    subgraph "SupervisorAgent (Outer)"
        MainAgent["MainAgent<br/>(Routing Decisions)"]
        
        subgraph "SequentialAgent (Nested)"
            SeqAgent1["article_writer"]
            SeqAgent2["reviewer"]
            SeqAgent1 --> SeqAgent2
        end
        
        MainAgent --> SequentialAgent
        SequentialAgent --> MainAgent
    end
```

Sources: [spring-ai-alibaba-agent-framework/src/test/java/com/alibaba/cloud/ai/graph/agent/SupervisorAgentTest.java:138-266](), [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:103-105]()

## Agent Routing Patterns and Best Practices

Choosing the right orchestration pattern is critical for system performance and accuracy. This section covers best practices for state management, error handling, and performance optimization in multi-agent flows.

For details, see [Agent Routing Patterns and Best Practices](#5.8).

---

**Page Sources:**
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/FlowAgent.java:1-131]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowAgentBuilder.java:1-202]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/builder/FlowGraphBuilder.java:1-227]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/ParallelAgent.java:1-242]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LoopAgent.java:1-117]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/agent/LlmRoutingAgent.java:1-120]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/strategy/LoopGraphBuildingStrategy.java:1-172]()
- [spring-ai-alibaba-agent-framework/src/main/java/com/alibaba/cloud/ai/graph/agent/flow/node/RoutingNode.java:1-151]()

---

