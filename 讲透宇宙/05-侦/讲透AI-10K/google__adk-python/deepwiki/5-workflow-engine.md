<!-- source: DeepWiki mcp.deepwiki.com · repo google/adk-python · page 5 Workflow Engine · fetched 2026-11-19 -->

# Workflow Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/adk-agent-builder/references/advanced-patterns.md](.agents/skills/adk-agent-builder/references/advanced-patterns.md)
- [.agents/skills/adk-architecture/references/interface-workflow.md](.agents/skills/adk-architecture/references/interface-workflow.md)

</details>



The ADK 2.0 Workflow Engine introduces a graph-based execution model designed for complex, non-linear agent orchestration. While traditional agents often follow linear or simple hierarchical patterns, the Workflow Engine enables developers to build sophisticated systems involving conditional routing, parallel execution, cycles (loops), dynamic task scheduling, and direct YAML graph authoring.

The engine is model-agnostic and integrates directly with the `Runner` to manage state, events, and persistence across complex multi-agent flows [.agents/skills/adk-agent-builder/references/advanced-patterns.md:1-24]().

### High-Level Architecture

The workflow system bridges the gap between discrete Python functions, LLM agents, and a structured execution graph. The following diagram illustrates how core workflow entities map to the codebase.

**Workflow Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Goal"] --> B["Task Delegation"]
        B --> C["Conditional Logic"]
        C --> D["Parallel Processing"]
        D --> Z["Workflow-as-Tool"]
    end

    subgraph "Code Entity Space"
        E["Workflow"] -- "contains" --> F["Graph"]
        F -- "manages" --> G["Edge"]
        F -- "executes" --> H["BaseNode"]
        
        H -- "specializes into" --> I["FunctionNode"]
        H -- "specializes into" --> J["_LlmAgentWrapper"]
        H -- "specializes into" --> K["JoinNode"]
        
        L["DynamicNodeScheduler"] -- "drives" --> E
    end
```
Sources: [.agents/skills/adk-agent-builder/references/advanced-patterns.md:1-24](), [.agents/skills/adk-architecture/references/interface-workflow.md:1-10]()

---

### 5.1. Workflow Core Concepts
The foundation of the engine is the `Workflow` class, which acts as a container for edge definitions and inherits from `BaseNode`, allowing workflows to be nested hierarchically [.agents/skills/adk-agent-builder/references/advanced-patterns.md:13-24](). The engine uses `_LoopState` to manage mutable, in-memory execution data, including tracking states, runs, and graph validation mechanisms [.agents/skills/adk-architecture/references/interface-workflow.md:9-32]().

For details, see [Workflow Core Concepts](#5.1).
Sources: [.agents/skills/adk-agent-builder/references/advanced-patterns.md:13-24](), [.agents/skills/adk-architecture/references/interface-workflow.md:9-32]()

### 5.2. Node Types
Nodes are the functional units of a workflow. The ADK provides several specialized node implementations and wrappers to handle function execution, agent encapsulation, parallel workers, and synchronization joins [.agents/skills/adk-agent-builder/references/advanced-patterns.md:41-46](), [.agents/skills/adk-agent-builder/references/advanced-patterns.md:162-164]().

For details, see [Node Types](#5.2).
Sources: [.agents/skills/adk-agent-builder/references/advanced-patterns.md:41-46](), [.agents/skills/adk-agent-builder/references/advanced-patterns.md:162-164]()

### 5.3. Graph Definition and Routing
Graphs are compiled from edge definitions and validated during initialization [.agents/skills/adk-agent-builder/references/advanced-patterns.md:188-200](). The engine supports entry points (`START`), routing values, conditional branching, and YAML graph parsers.

**Routing and Graph Definition Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_START["Entry Point"] --> NL_COND["Conditional Split"]
        NL_COND --> NL_PATH1["Path A"]
        NL_COND --> NL_PATH2["Path B"]
        NL_PATH1 --> NL_JOIN["Merge / Fan-in"]
        NL_PATH2 --> NL_JOIN
    end

    subgraph "Code Entity Space"
        START_NODE["START"] --> EDGE["Edge"]
        EDGE -- "RouteValue" --> NODE_A["BaseNode_Path_A"]
        EDGE -- "RouteValue" --> NODE_B["BaseNode_Path_B"]
        NODE_A --> JOIN_NODE["JoinNode"]
        NODE_B --> JOIN_NODE
    end
```
Sources: [.agents/skills/adk-agent-builder/references/advanced-patterns.md:188-200]()

For details, see [Graph Definition and Routing](#5.3).
Sources: [.agents/skills/adk-agent-builder/references/advanced-patterns.md:188-200]()

### 5.4. Dynamic Nodes and Scheduling
Beyond static graphs, the engine supports runtime scheduling via `ctx.run_node()` [.agents/skills/adk-architecture/references/interface-workflow.md:4-5](). The `DynamicNodeScheduler` manages deduplication (cached outputs), session resumption (lazy event scanning via `_LoopState`), and fresh execution [.agents/skills/adk-architecture/references/interface-workflow.md:132-142]().

For details, see [Dynamic Nodes and Scheduling](#5.4).
Sources: [.agents/skills/adk-architecture/references/interface-workflow.md:4-5](), [.agents/skills/adk-architecture/references/interface-workflow.md:132-142]()

### 5.5. Retry, Timeout, and Resilience
To ensure production-grade reliability, the engine handles error states, recovery flags (`rerun_on_resume`), and idempotency requirements [.agents/skills/adk-agent-builder/references/advanced-patterns.md:26-58](). Resumed failed nodes re-run or use cached outputs depending on configuration and interception rules [.agents/skills/adk-architecture/references/interface-workflow.md:143-165]().

For details, see [Retry, Timeout, and Resilience](#5.5).
Sources: [.agents/skills/adk-agent-builder/references/advanced-patterns.md:26-58](), [.agents/skills/adk-architecture/references/interface-workflow.md:143-165]()

### 5.6. Workflow Execution Infrastructure
The engine features a robust execution infrastructure utilizing `NodeRunner`, `NodeState`, `NodeStatus`, and the `ReplayManager` for session rehydration and interception [.agents/skills/adk-architecture/references/interface-workflow.md:10-25](). The infrastructure ensures event indexes are up-to-date and handles event rewinds and prefix validation.

For details, see [Workflow Execution Infrastructure](#5.6).
Sources: [.agents/skills/adk-architecture/references/interface-workflow.md:10-25]()

### 5.7. Workflow HITL and Agent Transfer
Workflows support Human-in-the-Loop (HITL) patterns and interrupts via session event inspection [.agents/skills/adk-architecture/references/interface-workflow.md:87-98](). Functions track pending interruptions (`RequestInput`, tool confirmations) so that execution pauses in a waiting state and resumes cleanly once inputs are supplied [.agents/skills/adk-architecture/references/interface-workflow.md:87-98]().

For details, see [Workflow HITL and Agent Transfer](#5.7).
Sources: [.agents/skills/adk-architecture/references/interface-workflow.md:87-98]()

---

