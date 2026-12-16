<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 5 Multi-Agent Orchestration · fetched 2026-11-13 -->

# Multi-Agent Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strands-py/src/strands/multiagent/__init__.py](strands-py/src/strands/multiagent/__init__.py)
- [strands-py/src/strands/multiagent/_snapshot.py](strands-py/src/strands/multiagent/_snapshot.py)
- [strands-py/src/strands/multiagent/base.py](strands-py/src/strands/multiagent/base.py)
- [strands-py/src/strands/multiagent/graph.py](strands-py/src/strands/multiagent/graph.py)
- [strands-py/src/strands/multiagent/swarm.py](strands-py/src/strands/multiagent/swarm.py)
- [strands-py/src/strands/session/__init__.py](strands-py/src/strands/session/__init__.py)
- [strands-py/src/strands/session/snapshot_session_manager.py](strands-py/src/strands/session/snapshot_session_manager.py)
- [strands-py/src/strands/types/_snapshot.py](strands-py/src/strands/types/_snapshot.py)
- [strands-py/tests/strands/agent/hooks/test_hook_registry.py](strands-py/tests/strands/agent/hooks/test_hook_registry.py)
- [strands-py/tests/strands/agent/test_snapshot.py](strands-py/tests/strands/agent/test_snapshot.py)
- [strands-py/tests/strands/multiagent/test_base.py](strands-py/tests/strands/multiagent/test_base.py)
- [strands-py/tests/strands/multiagent/test_graph.py](strands-py/tests/strands/multiagent/test_graph.py)
- [strands-py/tests/strands/multiagent/test_swarm.py](strands-py/tests/strands/multiagent/test_swarm.py)
- [strands-py/tests/strands/plugins/test_multiagent_plugin.py](strands-py/tests/strands/plugins/test_multiagent_plugin.py)
- [strands-py/tests/strands/session/test_snapshot_session_manager.py](strands-py/tests/strands/session/test_snapshot_session_manager.py)
- [strands-py/tests_integ/test_multiagent_graph.py](strands-py/tests_integ/test_multiagent_graph.py)
- [strands-py/tests_integ/test_multiagent_swarm.py](strands-py/tests_integ/test_multiagent_swarm.py)
- [strands-ts/src/__tests__/queue.test.ts](strands-ts/src/__tests__/queue.test.ts)
- [strands-ts/src/agent/__tests__/snapshot.test.ts](strands-ts/src/agent/__tests__/snapshot.test.ts)
- [strands-ts/src/agent/snapshot.ts](strands-ts/src/agent/snapshot.ts)
- [strands-ts/src/multiagent/__tests__/graph.test.ts](strands-ts/src/multiagent/__tests__/graph.test.ts)
- [strands-ts/src/multiagent/__tests__/nodes.test.ts](strands-ts/src/multiagent/__tests__/nodes.test.ts)
- [strands-ts/src/multiagent/graph.ts](strands-ts/src/multiagent/graph.ts)
- [strands-ts/src/multiagent/nodes.ts](strands-ts/src/multiagent/nodes.ts)
- [strands-ts/src/queue.ts](strands-ts/src/queue.ts)

</details>



The Strands Agents SDK provides first-class support for multi-agent systems, allowing developers to compose individual agents into complex collaborative workflows. As a parent overview page, this document outlines the core multi-agent patterns supported by the SDK: **Graph** (dependency-based), **Swarm** (LLM-driven handoffs), and **Agent-to-Agent (A2A)** (service-oriented communication). 

For deep technical details, implementations, and usage examples, refer to the child pages:
* TypeScript Multi-Agent: Graph & Swarm ([TypeScript Multi-Agent: Graph & Swarm](#5.1))
* Python Multi-Agent: Graph & Swarm ([Python Multi-Agent: Graph & Swarm](#5.2))
* Agent-to-Agent (A2A) Protocol ([Agent-to-Agent (A2A) Protocol](#5.3))

---

## Orchestration Patterns

The SDK abstracts multi-agent logic into a common architecture shared across both languages: `MultiAgentBase` in Python [strands-py/src/strands/multiagent/base.py:1-9]() and `MultiAgent` in TypeScript [strands-ts/src/multiagent/graph.ts:139-142](). These orchestrators manage execution lifecycles, state propagation, and telemetry across multiple participating agents or nested sub-orchestrators.

### Graph (Dependency-Based)
The Graph pattern organizes agents and sub-orchestrators as nodes in a directed graph [strands-py/src/strands/multiagent/graph.py:1-15](). Execution follows deterministic dependency resolution where downstream nodes run only once their prerequisites are met [strands-ts/src/multiagent/graph.ts:108-112]().
* **TypeScript Implementation**: Uses the `Graph` class with declarative options [strands-ts/src/multiagent/graph.ts:88-103](), supporting concurrency limits via `maxConcurrency` [strands-ts/src/multiagent/graph.ts:58-61]() and individual node timeouts [strands-ts/src/multiagent/graph.ts:81-83]().
* **Python Implementation**: Uses `GraphBuilder` and `Graph` [strands-py/src/strands/multiagent/graph.py:1-15](), supporting cyclic execution loops and output propagation along edges [strands-py/src/strands/multiagent/graph.py:10-15]().

For details, see [TypeScript Multi-Agent: Graph & Swarm](#5.1) and [Python Multi-Agent: Graph & Swarm](#5.2).

### Swarm (Autonomous Collaboration)
The Swarm pattern coordinates a self-organizing team of agents sharing a common working memory and context [strands-py/src/strands/multiagent/swarm.py:1-14](). Agents interact and coordinate autonomously without rigid pre-defined paths.
* **TypeScript Implementation**: Manages handoffs and shared state through dedicated swarm orchestrators [strands-ts/src/multiagent/graph.ts:27-28]().
* **Python Implementation**: Implements the `Swarm` class [strands-py/src/strands/multiagent/swarm.py:1-14]() with shared context management and user interrupts triggered via hooks [strands-py/src/strands/multiagent/swarm.py:12-14]().

For details, see [TypeScript Multi-Agent: Graph & Swarm](#5.1) and [Python Multi-Agent: Graph & Swarm](#5.2).

### Agent-to-Agent (A2A) Protocol
A2A defines a service-oriented communication protocol enabling agents to discover and invoke other agents as remote services over HTTP [strands-py/src/strands/multiagent/__init__.py:1-10]().

For details, see [Agent-to-Agent (A2A) Protocol](#5.3).

> Sources: [strands-py/src/strands/multiagent/base.py:1-9](), [strands-py/src/strands/multiagent/graph.py:1-15](), [strands-py/src/strands/multiagent/swarm.py:1-14](), [strands-ts/src/multiagent/graph.ts:88-103](), [strands-ts/src/multiagent/graph.ts:139-142]()

---

## Core Concepts & Code Entities

The following diagram bridges the conceptual orchestration space to specific classes and interfaces found in the codebase.

### Orchestration Entity Map
```mermaid
graph TD
    subgraph "Orchestration Space"
        Orchestrator["Multi-Agent Orchestrator"]
        NodeEntity["Node"]
        EdgeEntity["Edge/Dependency"]
    end

    subgraph "TypeScript (strands-ts)"
        TS_MultiAgent["MultiAgent"]
        TS_Node["Node"]
        TS_AgentNode["AgentNode"]
        TS_MultiAgentNode["MultiAgentNode"]
        TS_Graph["Graph"]
        TS_Swarm["Swarm"]
    end

    subgraph "Python (strands-py)"
        PY_Base["MultiAgentBase"]
        PY_Graph["Graph"]
        PY_Swarm["Swarm"]
        PY_GraphNode["GraphNode"]
        PY_SwarmNode["SwarmNode"]
    end

    Orchestrator --> TS_MultiAgent
    Orchestrator --> PY_Base
    NodeEntity --> TS_Node
    NodeEntity --> PY_GraphNode
    NodeEntity --> PY_SwarmNode
    TS_Node --> TS_AgentNode
    TS_Node --> TS_MultiAgentNode
    TS_MultiAgent --> TS_Graph
    TS_MultiAgent --> TS_Swarm
    PY_Base --> PY_Graph
    PY_Base --> PY_Swarm
```
> Sources: [strands-ts/src/multiagent/nodes.ts:67-68](), [strands-ts/src/multiagent/nodes.ts:170-171](), [strands-ts/src/multiagent/graph.ts:139-142](), [strands-py/src/strands/multiagent/base.py:9-14](), [strands-py/src/strands/multiagent/graph.py:1-15](), [strands-py/src/strands/multiagent/swarm.py:74-80]()

---

## Execution State and Results

Multi-agent execution tracks states and aggregates usage metrics (tokens, latency) across participating nodes.

| Feature | TypeScript Entity | Python Entity |
| :--- | :--- | :--- |
| **Global State** | `MultiAgentState` [strands-ts/src/multiagent/state.ts:106]() | `GraphState` [strands-py/src/strands/multiagent/graph.py:116](), `SwarmState` [strands-py/src/strands/multiagent/swarm.py:178]() |
| **Node Result** | `NodeResult` [strands-ts/src/multiagent/state.ts:39]() | `NodeResult` [strands-py/src/strands/multiagent/base.py:44-50]() |
| **Final Result** | `MultiAgentResult` [strands-ts/src/multiagent/state.ts:182]() | `MultiAgentResult` [strands-py/src/strands/multiagent/base.py:143-153]() |
| **Status Codes** | `Status` [strands-ts/src/multiagent/state.ts:14]() | `Status` [strands-py/src/strands/multiagent/base.py:26-42]() |

### Multi-Agent Data Flow
This sequence diagram illustrates how `MultiAgentInput` flows through an orchestrator to individual node executors.

```mermaid
sequenceDiagram
    participant U as User/Caller
    participant O as Graph/Swarm
    participant N as Node (AgentNode/MultiAgentNode)
    participant A as Underlying Agent

    U->>O: invoke_async(task)
    O->>O: Initialize State
    loop Execution Steps
        O->>N: stream(input, state)
        N->>N: Snapshot Agent State
        N->>A: invoke_async/stream_async
        A-->>N: AgentResult
        N->>N: Restore Agent State
        N-->>O: NodeResult
    end
    O-->>U: MultiAgentResult
```
> Sources: [strands-ts/src/multiagent/nodes.ts:92-153](), [strands-py/src/strands/multiagent/graph.py:116-158](), [strands-py/src/strands/multiagent/base.py:44-153]()

---

## Key Features

* **Nested Orchestration**: A `Graph` can contain another `Graph` or a `Swarm` as a node, supporting complex hierarchical agent networks [strands-py/src/strands/multiagent/graph.py:10-15]().
* **State Persistence**: Sessions and graph execution states can be serialized and restored using versioned snapshot managers [strands-py/src/strands/session/snapshot_session_manager.py:1-19]().
* **Interrupt Handling**: Orchestrators capture `INTERRUPTED` states to support human-in-the-loop oversight, allowing execution to pause and resume seamlessly [strands-py/src/strands/multiagent/graph.py:40-53]().

> Sources: [strands-py/src/strands/multiagent/graph.py:10-53](), [strands-py/src/strands/session/snapshot_session_manager.py:1-19]()

---

## Child Pages

* [TypeScript Multi-Agent: Graph & Swarm](#5.1)
* [Python Multi-Agent: Graph & Swarm](#5.2)
* [Agent-to-Agent (A2A) Protocol](#5.3)

---

