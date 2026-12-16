<!-- source: DeepWiki mcp.deepwiki.com · repo FlowiseAI/Flowise · page 3 Execution Engines · fetched 2026-11-13 -->

# Execution Engines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/server/src/controllers/openai-realtime/index.ts](packages/server/src/controllers/openai-realtime/index.ts)
- [packages/server/src/routes/openai-realtime/index.ts](packages/server/src/routes/openai-realtime/index.ts)
- [packages/server/src/services/openai-realtime/index.ts](packages/server/src/services/openai-realtime/index.ts)
- [packages/server/src/utils/buildAgentGraph.ts](packages/server/src/utils/buildAgentGraph.ts)
- [packages/server/src/utils/buildAgentflow.ts](packages/server/src/utils/buildAgentflow.ts)
- [packages/server/src/utils/buildChatflow.ts](packages/server/src/utils/buildChatflow.ts)
- [packages/server/src/utils/updateChatMessageFeedback.ts](packages/server/src/utils/updateChatMessageFeedback.ts)
- [packages/server/src/utils/upsertVector.ts](packages/server/src/utils/upsertVector.ts)

</details>



This document provides an overview of Flowise's execution engines, which are responsible for traversing and executing chatflows, agentflows, and vector upserts. The execution engines construct directed graphs from flow definitions, resolve dependencies, initialize nodes, and orchestrate the execution of AI/ML components.

For detailed information on specific execution paths, see:
- **Chatflow execution details**: [Chatflow Execution](#3.1) — Deep dive into BFS traversal, node initialization, and SSE streaming.
- **Agentflow execution details**: [Agentflow Execution](#3.2) — Explanation of queue-based execution, stateful graphs, and loop handling.
- **Variable resolution mechanisms**: [Variable Resolution System](#3.3) — Documentation on the `{{variable}}` syntax, types, and resolution process.
- **Distributed execution**: [Queue Mode & Worker Architecture](#3.4) — Details on BullMQ integration, Redis-based job distribution, and worker scaling.

---

## Purpose and Scope

The execution engines are the core orchestration layer in Flowise that:

1. **Parses flow definitions** into executable graphs using `constructGraphs` [packages/server/src/utils/upsertVector.ts:26-26]().
2. **Resolves node dependencies** to determine execution order.
3. **Initializes component instances** by dynamically loading node classes from the `NodesPool`.
4. **Executes nodes** based on their category (e.g., Chains, Agents, Vector Stores, or Sequential Agents) [packages/server/src/utils/buildAgentGraph.ts:115-117]().
5. **Manages runtime state** including chat history, variables, and file uploads [packages/server/src/utils/buildAgentflow.ts:97-102]().
6. **Handles streaming responses** via server-sent events (`IServerSideEventStreamer`) [packages/server/src/utils/buildChatflow.ts:21-21]().
7. **Supports distributed execution** through a Redis-backed queue architecture.

Sources: [packages/server/src/utils/buildChatflow.ts:21-22](), [packages/server/src/utils/upsertVector.ts:26-34](), [packages/server/src/utils/buildAgentGraph.ts:115-117](), [packages/server/src/utils/buildAgentflow.ts:97-102]()

---

## Execution Model Overview

Flowise supports multiple execution models depending on the flow configuration and type:

Title: Execution Path Selection
```mermaid
graph TB
    IncomingRequest["IncomingInput<br/>packages/server/src/Interface.ts"]
    RouteHandler["prediction.ts<br/>Route Handler"]
    ExecuteFlow["executeFlow()<br/>buildChatflow.ts"]
    ExecuteAgentFlow["executeAgentFlow()<br/>buildAgentflow.ts"]
    ExecuteUpsert["executeUpsert()<br/>upsertVector.ts"]
    
    ChatflowCheck{"Flow Type / Mode"}
    
    BuildFlow["buildFlow()<br/>BFS Traversal"]
    BuildAgentGraph["buildAgentGraph()<br/>LangGraph Compilation"]
    ExecuteAgentFlowV2["executeAgentFlow()<br/>Queue-based Execution"]
    UpsertFlow["executeUpsert()<br/>Vector Store Upsert"]
    
    Response["Response<br/>JSON/SSE"]
    
    IncomingRequest --> RouteHandler
    RouteHandler --> ExecuteFlow
    ExecuteFlow --> ChatflowCheck
    
    ChatflowCheck -->|"CHATFLOW"| BuildFlow
    ChatflowCheck -->|"MULTIAGENT"| BuildAgentGraph
    ChatflowCheck -->|"AGENTFLOW"| ExecuteAgentFlowV2
    ChatflowCheck -->|"UPSERT"| UpsertFlow
    
    BuildFlow --> Response
    BuildAgentGraph --> Response
    ExecuteAgentFlowV2 --> Response
    UpsertFlow --> Response
```

| Model | Entry Function | Graph Model | Use Case |
|-------|----------------|-------------|----------|
| **Chatflow** | `executeFlow()` [packages/server/src/utils/buildChatflow.ts:1-196]() | BFS Traversal | Simple chains, single-agent flows, retrieval pipelines |
| **Multi-Agent** | `executeFlow()` / `buildAgentGraph()` [packages/server/src/utils/buildAgentGraph.ts:36-78]() | LangGraph `StateGraph` | Supervisor-worker multi-agent systems |
| **Agentflow** | `executeAgentFlow()` [packages/server/src/utils/buildAgentflow.ts:170-172]() | Queue-based DAG | Complex workflows with conditionals and loops |
| **Vector Upsert** | `executeUpsert()` [packages/server/src/utils/upsertVector.ts:42-56]() | Reversed Graph Traversal | Document loading and vector store embedding upserts |

Sources: [packages/server/src/utils/buildChatflow.ts:1-196](), [packages/server/src/utils/buildAgentGraph.ts:36-78](), [packages/server/src/utils/buildAgentflow.ts:170-172](), [packages/server/src/utils/upsertVector.ts:42-56]()

---

## Graph Construction and Traversal

Flowise represents flows as directed graphs using node and edge definitions parsed from JSON canvas objects.

Title: Graph Transformation from Visual to Code Entities
```mermaid
graph LR
    subgraph "Visual Space (UI)"
        Nodes["IReactFlowNode[]<br/>Visual nodes from canvas"]
        Edges["IReactFlowEdge[]<br/>Connections between nodes"]
    end
    
    subgraph "Code Entity Space (Server)"
        Parse["constructGraphs()<br/>packages/server/src/utils/index.ts"]
        Forward["INodeDirectedGraph<br/>{nodeId: [children]}"]
        Reverse["Reversed Graph<br/>{nodeId: [parents]}"]
        Deps["INodeDependencies<br/>{nodeId: incomingCount}"]
    end
    
    subgraph "Traversal Utilities"
        Start["getStartingNodes()<br/>Find nodes with 0 dependencies"]
        End["getEndingNodes()<br/>Find terminal Chain/Agent nodes"]
        Queue["IDepthQueue<br/>Topological ordering"]
    end
    
    Nodes --> Parse
    Edges --> Parse
    Parse --> Forward
    Parse --> Reverse
    Parse --> Deps
    
    Forward --> Start
    Forward --> End
    Deps --> Start
    Deps --> End
    
    Start --> Queue
    End --> Queue
```

For detailed graph algorithms and traversal mechanisms, refer to [Chatflow Execution](#3.1) and [Agentflow Execution](#3.2).

Sources: [packages/server/src/utils/upsertVector.ts:131-168](), [packages/server/src/services/openai-realtime/index.ts:35-61]()

---

## Node Lifecycle & Orchestration

Each node goes through a standardized lifecycle during execution, managed by the execution engines:

1. **Discovery & Resolution**: The engine identifies starting and ending nodes using directed or reversed graph structures [packages/server/src/utils/upsertVector.ts:137-160]().
2. **Variable Substitution**: Runtime inputs, system variables, and configuration overrides are resolved into node properties [packages/server/src/utils/buildChatflow.ts:180-193]().
3. **Initialization**: Components are instantiated dynamically via module imports [packages/server/src/services/openai-realtime/index.ts:137-149]().
4. **Execution**: Terminal nodes execute their primary logic (e.g., LLM inference, tool execution, or vector upsertion).

For deep dives into specific execution flows, check:
- [Chatflow Execution](#3.1)
- [Agentflow Execution](#3.2)
- [Variable Resolution System](#3.3)
- [Queue Mode & Worker Architecture](#3.4)

Sources: [packages/server/src/utils/buildChatflow.ts:180-193](), [packages/server/src/utils/upsertVector.ts:137-160](), [packages/server/src/services/openai-realtime/index.ts:137-149]()

---

