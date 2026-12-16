<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 7 API Reference · fetched 2026-11-19 -->

# API Reference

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



This document provides a complete technical reference for all classes, methods, and parameters in the PocketFlow core. It covers the public API surface defined in the minimalist 100-line core implementation.

For deep dives into specific components, refer to the following child pages:
- [BaseNode and Node Classes](#7.1) — Detailed documentation of the Node lifecycle and retry logic.
- [Flow Classes](#7.2) — Reference for orchestration, branching, and batch flow execution.
- [Operators and Syntax](#7.3) — Guide to the `>>` and `-` operators and action-based routing.

## Core Class Hierarchy

### Class Inheritance Diagram

The following diagram maps the relationships between the core classes in the codebase.

```mermaid
classDiagram
    class BaseNode["BaseNode"] {
        +params: dict
        +successors: dict
        +prep(shared)
        +exec(prep_res)
        +post(shared, prep_res, exec_res)
        +run(shared)
        +next(node, action)
        +__rshift__(other)
        +__sub__(action)
    }
    
    class Node["Node"] {
        +max_retries: int
        +wait: float
        +cur_retry: int
        +exec_fallback(prep_res, exc)
    }
    
    class BatchNode["BatchNode"] {
        +_exec(items)
    }
    
    class Flow["Flow"] {
        +start_node: BaseNode
        +start(node)
        +get_next_node(curr, action)
        +_orch(shared, params)
    }
    
    class BatchFlow["BatchFlow"] {
        +_run(shared)
    }
    
    class AsyncNode["AsyncNode"] {
        +prep_async(shared)
        +exec_async(prep_res)
        +post_async(shared, prep_res, exec_res)
        +run_async(shared)
        +exec_fallback_async(prep_res, exc)
    }
    
    class AsyncBatchNode["AsyncBatchNode"] {
        +_exec(items)
    }
    
    class AsyncParallelBatchNode["AsyncParallelBatchNode"] {
        +_exec(items)
    }
    
    class AsyncFlow["AsyncFlow"] {
        +_orch_async(shared, params)
        +_run_async(shared)
        +post_async(shared, prep_res, exec_res)
    }
    
    class AsyncBatchFlow["AsyncBatchFlow"] {
        +_run_async(shared)
    }
    
    class AsyncParallelBatchFlow["AsyncParallelBatchFlow"] {
        +_run_async(shared)
    }
    
    BaseNode <|-- Node
    BaseNode <|-- Flow
    Node <|-- BatchNode
    Flow <|-- BatchFlow
    Node <|-- AsyncNode
    AsyncNode <|-- AsyncBatchNode
    AsyncNode <|-- AsyncParallelBatchNode
    AsyncBatchNode --|> BatchNode
    AsyncParallelBatchNode --|> BatchNode
    Flow <|-- AsyncFlow
    AsyncFlow --|> AsyncNode
    AsyncFlow <|-- AsyncBatchFlow
    AsyncBatchFlow --|> BatchFlow
    AsyncFlow <|-- AsyncParallelBatchFlow
    AsyncParallelBatchFlow --|> BatchFlow
```

Sources: [pocketflow/__init__.py:3-100](), [pocketflow/__init__.pyi:14-97]()

### Node Lifecycle and Method Execution

The execution of a node follows a strict three-phase lifecycle: `prep` -> `exec` -> `post`.

```mermaid
sequenceDiagram
    participant Client
    participant Node as "BaseNode / Node"
    participant SharedStore as "shared (dict)"
    
    Client->>Node: run(shared)
    Node->>Node: _run(shared)
    Node->>Node: prep(shared)
    Note over Node, SharedStore: Node reads/writes to shared dict
    Node->>Node: _exec(prep_res)
    loop max_retries
        Node->>Node: exec(prep_res)
        alt success
            break
        else exception
            Note over Node: time.sleep(wait)
        end
    end
    alt final retry failed
        Node->>Node: exec_fallback(prep_res, exc)
    end
    Node->>Node: post(shared, prep_res, exec_res)
    Node-->>Client: return action (str)
```

Sources: [pocketflow/__init__.py:9-16](), [pocketflow/__init__.py:26-35]()

## BaseNode Class

The foundation of all PocketFlow entities. It manages parameters and the transition table.

- **`prep(shared)`**: Prepares data for execution. [pocketflow/__init__.py:9]()
- **`exec(prep_res)`**: Performs the core logic. [pocketflow/__init__.py:10]()
- **`post(shared, prep_res, exec_res)`**: Updates state and returns an action string for the next transition. [pocketflow/__init__.py:11]()
- **`next(node, action)`**: Manually adds a successor to the `successors` dictionary. [pocketflow/__init__.py:6-8]()

For details, see [BaseNode and Node Classes](#7.1).

## Node and BatchNode Classes

`Node` adds reliability features to the base interface.

- **Retry Logic**: Configurable via `max_retries` and `wait`. [pocketflow/__init__.py:27-35]()
- **`exec_fallback`**: Handles terminal failures. [pocketflow/__init__.py:28]()
- **`BatchNode`**: Overrides `_exec` to process a list of items sequentially. [pocketflow/__init__.py:36-37]()

For details, see [BaseNode and Node Classes](#7.1).

## Flow and Orchestration Classes

`Flow` manages the traversal of a graph of nodes.

- **`_orch(shared, params)`**: The main loop that copies nodes, sets params, and follows actions. [pocketflow/__init__.py:46-49]()
- **`BatchFlow`**: Iterates through a list of parameter sets, running the flow for each. [pocketflow/__init__.py:53-57]()
- **`AsyncFlow`**: Asynchronously orchestrates both `Node` and `AsyncNode` instances. [pocketflow/__init__.py:82-89]()

For details, see [Flow Classes](#7.2).

## Async and Parallel Processing

PocketFlow provides specialized classes for I/O-bound parallel operations.

- **`AsyncParallelBatchNode`**: Uses `asyncio.gather` to run batch items concurrently. [pocketflow/__init__.py:79-80]()
- **`AsyncParallelBatchFlow`**: Executes multiple flow instances in parallel. [pocketflow/__init__.py:96-100]()

For details, see [Async and Parallel Execution](#2.5).

## Operators and Syntax

PocketFlow uses Python operator overloading to provide a domain-specific language (DSL) for graph construction.

| Operator | Method | Description |
| :--- | :--- | :--- |
| `node1 >> node2` | `__rshift__` | Sets `node2` as the "default" successor to `node1`. |
| `node1 - "action" >> node2` | `__sub__` | Sets `node2` as the successor for a specific action string. |

Sources: [pocketflow/__init__.py:17-20](), [pocketflow/__init__.py:22-24]()

For details, see [Operators and Syntax](#7.3).

## Type System

PocketFlow includes a complete type stub file (`.pyi`) for static analysis and IDE support. It defines:
- **`SharedData`**: A dictionary representing the shared state. [pocketflow/__init__.pyi:11]()
- **`Params`**: A dictionary for node-specific configuration. [pocketflow/__init__.pyi:12]()
- **Generics**: Nodes are generic over `_PrepResult`, `_ExecResult`, and `_PostResult`. [pocketflow/__init__.pyi:14]()

Sources: [pocketflow/__init__.pyi:1-97]()

---

