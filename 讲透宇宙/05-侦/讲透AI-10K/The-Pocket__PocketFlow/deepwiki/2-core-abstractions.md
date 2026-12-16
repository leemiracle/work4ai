<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 2 Core Abstractions · fetched 2026-11-19 -->

# Core Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)
- [tests/test_async_batch_flow.py](tests/test_async_batch_flow.py)
- [tests/test_async_flow.py](tests/test_async_flow.py)
- [tests/test_batch_flow.py](tests/test_batch_flow.py)
- [tests/test_batch_node.py](tests/test_batch_node.py)
- [tests/test_flow_basic.py](tests/test_flow_basic.py)
- [tests/test_flow_composition.py](tests/test_flow_composition.py)

</details>



This document covers the three fundamental building blocks that comprise PocketFlow's 100-line architecture: **Node**, **Flow**, and **Shared Store**. These abstractions provide the foundation for implementing AI workflows including agents, RAG systems, and multi-step processing pipelines.

## The Three Core Abstractions

PocketFlow models AI workflows as a **Graph + Shared Store** architecture where:

- **Node**: Encapsulates individual processing steps with a standardized `prep->exec->post` lifecycle.
- **Flow**: Orchestrates Node execution through action-based transitions.
- **Shared Store**: Enables inter-node communication via a global data structure (typically a Python dictionary).

### Core Architecture Overview

```mermaid
graph TB
    subgraph "Core Architecture"
        Node["Node [pocketflow/__init__.py:26]"]
        Flow["Flow [pocketflow/__init__.py:39]"]
        SharedStore["Shared Store (shared: dict)"]
    end
    
    subgraph "Node Lifecycle [pocketflow/__init__.py:9-11]"
        prep["prep(shared)"]
        exec["exec(prep_res)"]
        post["post(shared, prep_res, exec_res)"]
        
        prep --> exec
        exec --> post
    end
    
    subgraph "Flow Control [pocketflow/__init__.py:42-49]"
        Action["Action strings from post()"]
        Transition["Transitions (>> and - operators)"]
        
        Action --> Transition
    end
    
    Flow --> Node
    Node --> SharedStore
    post --> Action
    Flow --> Transition
```

**Sources:** [pocketflow/__init__.py:3-20](), [pocketflow/__init__.py:26-34](), [pocketflow/__init__.py:39-51]()

## Node: The Basic Processing Unit

The `Node` class implements a three-phase execution model that separates data access, computation, and result storage. This design enforces separation of concerns and enables robust error handling.

### Node Lifecycle

| Phase | Method | Purpose | Access to Shared Store |
|-------|--------|---------|------------------------|
| **Preparation** | `prep(shared)` | Read and preprocess data | ✅ Read access |
| **Execution** | `exec(prep_res)` | Execute compute logic | ❌ No access (idempotent) |
| **Post-processing** | `post(shared, prep_res, exec_res)` | Write results, determine next action | ✅ Write access |

For details, see [Node Lifecycle and Execution](#2.2).

### Error Handling and Retries

The `Node` class includes built-in retry mechanisms for the `exec()` phase:

- `max_retries`: Maximum execution attempts (default: 1) [pocketflow/__init__.py:27]()
- `wait`: Seconds to wait between retries [pocketflow/__init__.py:34]()
- `exec_fallback()`: Graceful error handling after all retries exhausted [pocketflow/__init__.py:28]()

**Sources:** [pocketflow/__init__.py:26-35](), [tests/test_flow_basic.py:15-52]()

## Flow: Node Orchestration Engine

The `Flow` class manages Node execution sequences through action-based transitions. Flows are themselves Nodes, enabling composition and nesting.

### Action-Based Transitions

Flows use string actions returned by Node `post()` methods to determine execution paths:

| Transition Type | Syntax | Description |
|----------------|--------|-------------|
| **Default** | `node_a >> node_b` | Execute `node_b` when `node_a.post()` returns `None` or `"default"` [pocketflow/__init__.py:17]() |
| **Conditional** | `node_a - "action" >> node_b` | Execute `node_b` when `node_a.post()` returns `"action"` [pocketflow/__init__.py:18-24]() |

### Flow Execution Model

The `Flow._orch` method iterates through nodes, calling `_run()` on each and using the return value to look up the next node in the `successors` dictionary [pocketflow/__init__.py:46-49]().

For details, see [Flow Orchestration and Routing](#2.3).

**Sources:** [pocketflow/__init__.py:39-51](), [tests/test_flow_basic.py:63-164]()

## Shared Store: Inter-Node Communication

The Shared Store is the primary communication mechanism between Nodes, implemented as a global dictionary passed to all Node methods during the `_run` sequence [pocketflow/__init__.py:13]().

### Data Access Patterns

- **`prep(shared)`**: Nodes read from `shared` to prepare inputs for `exec`.
- **`post(shared, ...)`**: Nodes write results back to `shared`.

**Sources:** [pocketflow/__init__.py:9-11](), [tests/test_flow_basic.py:67-102]()

## Specialized Processing Models

### Batch Processing
- **BatchNode**: Processes collections where `_exec()` iterates over items [pocketflow/__init__.py:36-37]().
- **BatchFlow**: Runs a Flow multiple times with different parameter sets derived from `prep()` [pocketflow/__init__.py:53-57]().

For details, see [Batch Processing](#2.4).

### Asynchronous Processing
- **AsyncNode**: Implements `prep_async()`, `exec_async()`, and `post_async()` [pocketflow/__init__.py:59-74]().
- **AsyncParallelBatchNode**: Processes collections concurrently using `asyncio.gather()` [pocketflow/__init__.py:79-80]().

For details, see [Async and Parallel Execution](#2.5).

## Code Entity Mapping

The following diagram maps conceptual abstractions to concrete code entities:

```mermaid
graph TB
    subgraph "Core Classes [pocketflow/__init__.py]"
        BaseNode_class["BaseNode [line 3]"]
        Node_class["Node [line 26]"] 
        Flow_class["Flow [line 39]"]
        BatchNode_class["BatchNode [line 36]"]
        AsyncNode_class["AsyncNode [line 59]"]
        BatchFlow_class["BatchFlow [line 53]"]
    end
    
    subgraph "Execution Methods"
        prep_method["prep(shared) [line 9]"]
        exec_method["exec(prep_res) [line 10]"]
        post_method["post(shared, prep_res, exec_res) [line 11]"]
        run_method["run(shared) [line 14]"]
        orch_method["_orch(shared, params) [line 46]"]
    end
    
    subgraph "State & Routing"
        successors_dict["successors: dict [line 4]"]
        params_dict["params: dict [line 4]"]
        rshift_op["__rshift__ (>>) [line 17]"]
        sub_op["__sub__ (-) [line 18]"]
    end
    
    BaseNode_class --> Node_class
    BaseNode_class --> Flow_class
    Node_class --> BatchNode_class
    Node_class --> AsyncNode_class
    Flow_class --> BatchFlow_class
    
    BaseNode_class --> prep_method
    BaseNode_class --> exec_method  
    BaseNode_class --> post_method
    BaseNode_class --> run_method
    Flow_class --> orch_method
    
    BaseNode_class --> successors_dict
    BaseNode_class --> params_dict
    BaseNode_class --> rshift_op
    BaseNode_class --> sub_op
```

**Sources:** [pocketflow/__init__.py:3-100](), [pocketflow/__init__.pyi:14-97]()

---

