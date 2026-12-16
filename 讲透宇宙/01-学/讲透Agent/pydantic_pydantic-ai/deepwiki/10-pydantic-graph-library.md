<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai · page 10 pydantic-graph Library · fetched 2026-11-13 -->

# pydantic-graph Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/graph/builder/decisions.md](docs/graph/builder/decisions.md)
- [docs/graph/builder/parallel.md](docs/graph/builder/parallel.md)
- [docs/graph/builder/steps.md](docs/graph/builder/steps.md)
- [pydantic_graph/pydantic_graph/graph_builder.py](pydantic_graph/pydantic_graph/graph_builder.py)
- [tests/graph/builder/test_broadcast_and_spread.py](tests/graph/builder/test_broadcast_and_spread.py)
- [tests/graph/builder/test_graph_execution.py](tests/graph/builder/test_graph_execution.py)
- [tests/graph/builder/test_graph_iteration.py](tests/graph/builder/test_graph_iteration.py)
- [tests/graph/builder/test_reference_cycles.py](tests/graph/builder/test_reference_cycles.py)
- [tests/test_run_reference_cycles.py](tests/test_run_reference_cycles.py)

</details>



## Purpose and Scope

`pydantic-graph` is an asynchronous graph and state machine library for Python. It is developed alongside Pydantic AI but has no dependency on `pydantic-ai`, so it can be used independently for typed workflows, whether or not they involve GenAI. Its nodes and transitions are defined using Python type hints [docs/graph.md:19-25]().

This page introduces the package’s main concepts and how its two graph APIs fit together. For details, see [Graph Nodes and Execution](#10.1), [Graph Persistence and Mermaid Visualization](#10.2), and [Beta Graph API](#10.3).

Sources: [docs/graph.md:19-25]()

## Core Architecture Overview

Graphs model workflows as connected nodes. In the class-based API, `BaseNode.run` contains a node’s logic and its return annotation describes possible transitions. `GraphRunContext` gives nodes access to graph state and dependencies; returning `End` signals that execution has finished [docs/graph.md:39-65]().

The builder-based API assembles an executable `Graph` from steps, `BaseNode` classes, and edges. Both APIs express workflow structure in code; the builder API also provides constructs for composing more complex paths [docs/graph.md:117-124](), [pydantic_graph/pydantic_graph/graph_builder.py:1-8]().

| Concept | Code entity | Role |
|---|---|---|
| Workflow graph | `Graph` | Executable graph with typed state, dependencies, inputs, and outputs [pydantic_graph/pydantic_graph/graph_builder.py:153-180]() |
| Node logic | `BaseNode` | Class-based node whose `run` method contains its logic [docs/graph.md:51-59]() |
| Run context | `GraphRunContext` | Carries graph state and dependencies to nodes [docs/graph.md:39-43]() |
| Completion | `End` | Indicates that a graph run should end, optionally with a result [docs/graph.md:45-49]() |
| Graph construction | `GraphBuilder` | Entry point for assembling graphs from steps, node classes, and edges [docs/graph.md:117-124]() |
| Builder step context | `StepContext` | Context type used by builder step functions [tests/graph/builder/test_graph_execution.py:30-38]() |

Sources: [docs/graph.md:39-65](), [docs/graph.md:117-124](), [pydantic_graph/pydantic_graph/graph_builder.py:153-180](), [tests/graph/builder/test_graph_execution.py:30-38]()

### Natural Language Concepts and Code Entities

This diagram maps common workflow terminology to the names used by the class-based API. A node’s return type indicates its possible destinations, including `End` [docs/graph.md:45-59]().

**Diagram: Class-based graph concepts**

```mermaid
graph LR
    Workflow["Workflow"] --> Graph["Graph"]
    NodeLogic["Node logic"] --> BaseNode["BaseNode"]
    Transition["Possible transition"] --> ReturnType["run return type"]
    Terminal["Terminal result"] --> End["End"]
    SharedContext["State and dependencies"] --> Context["GraphRunContext"]
```

Sources: [docs/graph.md:39-59](), [docs/graph.md:117-124]()

### Builder API Concepts and Code Entities

In the builder API, `GraphBuilder` provides the construction entry point, while `StepContext` is used by step functions. Edges connect steps and graph boundary nodes; joins can collect values from multiple paths [docs/graph.md:117-124](), [tests/graph/builder/test_graph_execution.py:30-42](), [tests/graph/builder/test_graph_execution.py:120-132]().

**Diagram: Builder workflow concepts**

```mermaid
graph LR
    Assemble["Assemble workflow"] --> GraphBuilder["GraphBuilder"]
    StepLogic["Step logic"] --> StepContext["StepContext"]
    Connect["Connect steps"] --> EdgeFrom["edge_from"]
    Branches["Multiple destinations"] --> Join["join"]
    Execute["Run workflow"] --> Graph["Graph"]
```

Sources: [pydantic_graph/pydantic_graph/graph_builder.py:1-8](), [tests/graph/builder/test_graph_execution.py:30-42](), [tests/graph/builder/test_graph_execution.py:120-132]()

## Execution Flow

In the class-based API, a node runs with `GraphRunContext` and returns another node or `End`; the return annotation documents the possible transitions. In the builder API, `GraphBuilder` assembles steps and edges into a `Graph`, which can then be run asynchronously or synchronously [docs/graph.md:45-59](), [docs/graph.md:117-124](), [tests/graph/builder/test_graph_execution.py:30-42]().

Builder graphs can also express mapped paths and joins. For example, the tests connect generated values through a mapped edge, process each value, and join results before reaching the end node [tests/graph/builder/test_graph_execution.py:52-79](), [tests/graph/builder/test_graph_execution.py:135-165]().

For details about node execution and transition semantics, see [Graph Nodes and Execution](#10.1). For builder steps, paths, branching, and joins, see [Beta Graph API](#10.3).

Sources: [docs/graph.md:45-59](), [docs/graph.md:117-124](), [tests/graph/builder/test_graph_execution.py:30-42](), [tests/graph/builder/test_graph_execution.py:52-79](), [tests/graph/builder/test_graph_execution.py:135-165]()

## Key Features

### Typed State and Dependencies

State and dependencies are represented as generic types in graph components. `GraphRunContext` carries state and dependencies to class-based nodes, while the builder API’s `Graph` is generic in state, dependencies, input, and output [docs/graph.md:39-43](), [docs/graph.md:61-65](), [pydantic_graph/pydantic_graph/graph_builder.py:153-180]().

For details on node typing and execution contexts, see [Graph Nodes and Execution](#10.1).

Sources: [docs/graph.md:39-43](), [docs/graph.md:61-65](), [pydantic_graph/pydantic_graph/graph_builder.py:153-180]()

### Parallel Paths and Joins

The builder API supports graphs with multiple destinations and joins. The tests demonstrate broadcasting a value to two branches and collecting their results with a join reducer; other tests cover mapped paths and nested joins [tests/graph/builder/test_graph_execution.py:104-132](), [tests/graph/builder/test_graph_execution.py:135-165]().

For parallel execution, decisions, joins, and reducers, see [Beta Graph API](#10.3).

Sources: [tests/graph/builder/test_graph_execution.py:104-132](), [tests/graph/builder/test_graph_execution.py:135-165]()

### Persistence and Visualization

The package documentation describes graphs as tools for modeling, executing, controlling, and visualizing workflows. The builder module identifies Mermaid rendering helpers as part of its API [docs/graph.md:19-21](), [pydantic_graph/pydantic_graph/graph_builder.py:1-8]().

For persistence backends, execution history, and Mermaid generation, see [Graph Persistence and Mermaid Visualization](#10.2).

Sources: [docs/graph.md:19-21](), [pydantic_graph/pydantic_graph/graph_builder.py:1-8]()

## Detailed Documentation by Child Pages

- **[Graph Nodes and Execution](#10.1)** — `BaseNode`, `Graph`, node transitions, end conditions, and running typed state machines [docs/graph.md:39-65](), [docs/graph.md:117-124]().
- **[Graph Persistence and Mermaid Visualization](#10.2)** — State persistence backends, history tracking, and Mermaid diagram generation [pydantic_graph/pydantic_graph/graph_builder.py:1-8]().
- **[Beta Graph API](#10.3)** — `GraphBuilder`, `StepContext`, parallel execution with spread and broadcast, decision and join nodes, and reducers [pydantic_graph/pydantic_graph/graph_builder.py:1-8](), [tests/graph/builder/test_graph_execution.py:13-17](), [tests/graph/builder/test_graph_execution.py:104-132]().

Sources: [docs/graph.md:39-65](), [docs/graph.md:117-124](), [pydantic_graph/pydantic_graph/graph_builder.py:1-8](), [tests/graph/builder/test_graph_execution.py:13-17](), [tests/graph/builder/test_graph_execution.py:104-132]()

## Summary

`pydantic-graph` provides typed graph and state machine APIs for Python workflows. Its class-based API uses `BaseNode`, `GraphRunContext`, and `End`; its builder-based API assembles steps and edges into an executable `Graph`. The package is independent of `pydantic-ai` and can be used on its own [docs/graph.md:19-25](), [docs/graph.md:39-59](), [docs/graph.md:117-124]().

Sources: [docs/graph.md:19-25](), [docs/graph.md:39-59](), [docs/graph.md:117-124]()

---

