<!-- source: DeepWiki mcp.deepwiki.com · repo The-Pocket/PocketFlow · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursorrules](.cursorrules)
- [README.md](README.md)
- [cookbook/pocketflow_demo.ipynb](cookbook/pocketflow_demo.ipynb)
- [docs/core_abstraction/node.md](docs/core_abstraction/node.md)
- [docs/design_pattern/agent.md](docs/design_pattern/agent.md)
- [docs/design_pattern/mapreduce.md](docs/design_pattern/mapreduce.md)
- [docs/design_pattern/multi_agent.md](docs/design_pattern/multi_agent.md)
- [docs/design_pattern/rag.md](docs/design_pattern/rag.md)
- [docs/design_pattern/structure.md](docs/design_pattern/structure.md)
- [docs/design_pattern/workflow.md](docs/design_pattern/workflow.md)
- [docs/guide.md](docs/guide.md)
- [docs/index.md](docs/index.md)
- [docs/utility_function/llm.md](docs/utility_function/llm.md)
- [pocketflow/__init__.py](pocketflow/__init__.py)
- [pocketflow/__init__.pyi](pocketflow/__init__.pyi)

</details>



This page defines the core terminology, technical jargon, and domain-specific concepts used throughout the PocketFlow framework. PocketFlow is built on a minimalist [100-line core](https://github.com/The-Pocket/PocketFlow/blob/main/pocketflow/__init__.py), making these definitions critical for understanding the underlying architecture.

## Core Framework Terms

### Shared Store
The **Shared Store** is the central state management mechanism in PocketFlow. It is typically a dictionary passed between nodes that allows them to communicate without direct data piping [docs/index.md:22-26](). In the implementation, it is referred to as `shared` and is passed to the `prep`, `post`, and `_run` methods [pocketflow/__init__.py:9-14]().

### Action
An **Action** is a string label returned by a Node's `post()` method [docs/core_abstraction/node.md:29-32](). It serves as the routing key that the `Flow` uses to determine which successor node to execute next [pocketflow/__init__.py:42-45](). If no action is returned, it defaults to `"default"` [pocketflow/__init__.py:43]().

### Successor
A **Successor** is a Node that is linked to another Node via a specific **Action** [pocketflow/__init__.py:6-8](). Successors are stored in the `successors` dictionary of a `BaseNode` [pocketflow/__init__.py:4]().

### Node Lifecycle (Prep-Exec-Post)
The fundamental execution pattern for every unit of work in PocketFlow.
*   **Prep**: Reading and serializing data from the **Shared Store** [docs/core_abstraction/node.md:16-19]().
*   **Exec**: Performing the actual computation (e.g., LLM call). This step is isolated from the `shared` store to ensure portability and easier retries [docs/core_abstraction/node.md:21-27]().
*   **Post**: Writing results back to the **Shared Store** and returning an **Action** for routing [docs/core_abstraction/node.md:29-33]().

### Flow Orchestration
The process where a `Flow` class manages the transition between nodes [pocketflow/__init__.py:39-41](). It uses an internal `_orch` (orchestrator) method to loop through nodes, calling their `_run` methods and looking up the next node based on the returned action [pocketflow/__init__.py:46-49]().

### Diagram: Core Entity Mapping
The following diagram maps the conceptual framework components to their specific Python class implementations.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Workflow Logic"]
        B["Task Unit"]
        C["State / Memory"]
        D["Conditional Routing"]
    end

    subgraph "Code Entity Space (pocketflow/__init__.py)"
        A_C["Flow / AsyncFlow"]
        B_C["Node / AsyncNode"]
        C_C["shared (dict)"]
        D_C["_ConditionalTransition"]
    end

    A --- A_C
    B --- B_C
    C --- C_C
    D --- D_C

    style A_C stroke-width:2px
    style B_C stroke-width:2px
```
**Sources:** [pocketflow/__init__.py:3-100](), [docs/index.md:20-30]()

---

## Technical Abbreviations & Jargon

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **RAG** | Retrieval-Augmented Generation. A pattern using retrieval nodes to provide context to generation nodes. | [docs/design_pattern/rag.md:8-10]() |
| **CoT** | Chain-of-Thought. Orchestrating LLM reasoning via self-looping nodes. | [README.md:19-21]() |
| **HITL** | Human-in-the-Loop. Patterns where a flow pauses for human approval/input. | [README.md:76-78]() |
| **Map-Reduce** | A pattern where a `BatchNode` (Map) processes items in parallel/sequence, followed by a `Node` (Reduce) that aggregates them. | [docs/design_pattern/mapreduce.md:8-20]() |
| **Idempotency** | The property where `exec()` can be called multiple times with the same input without side effects, required for safe retries. | [docs/core_abstraction/node.md:25-25]() |

---

## Specialized Node Types

### BatchNode
A node designed to process a list of items. Its `_exec` method iterates over the input list and runs the standard `exec` logic for each element [pocketflow/__init__.py:36-37]().

### AsyncParallelBatchNode
A specialized node that uses `asyncio.gather` to execute multiple `exec_async` calls concurrently [pocketflow/__init__.py:79-80](). This is the primary tool for optimizing I/O-bound tasks like multiple simultaneous LLM requests [docs/index.md:28-29]().

### Diagram: Node Hierarchy and Data Flow
This diagram illustrates how data flows through the different types of nodes and how they relate to the `BaseNode` interface.

```mermaid
classDiagram
    class BaseNode {
        +prep(shared)
        +exec(prep_res)
        +post(shared, prep_res, exec_res)
        +run(shared)
    }
    class Node {
        +max_retries: int
        +exec_fallback(prep_res, exc)
    }
    class BatchNode {
        +exec(item)
    }
    class AsyncNode {
        +exec_async(prep_res)
    }

    BaseNode <|-- Node
    Node <|-- BatchNode
    Node <|-- AsyncNode
    AsyncNode <|-- AsyncParallelBatchNode
    BatchNode <|-- AsyncParallelBatchNode

    note for BaseNode "prep() reads from shared\npost() writes to shared"
    note for Node "Implements retry logic\nin _exec()"
```
**Sources:** [pocketflow/__init__.py:3-81](), [pocketflow/__init__.pyi:14-83]()

---

## Domain Concepts

### Agentic Coding
A methodology where the developer designs the high-level **Flow** (often via Mermaid) and the **Shared Store** schema, while an AI agent (like Cursor) implements the specific **Node** logic and **Utility Functions** [docs/guide.md:6-13]().

### Utility Functions
External functions (e.g., `call_llm`, `search_web`, `get_embedding`) that provide the "body" for the AI "brain." These are kept outside the core framework to avoid vendor lock-in [docs/index.md:50-65]().

### Action Space
In the **Agent Pattern**, this refers to the set of available nodes and the parameters they accept, which the LLM must choose from [docs/design_pattern/agent.md:29-41]().

### Context Management
The strategy of selecting and formatting the data in the `shared` store before passing it to an LLM, often involving RAG to avoid "lost in the middle" issues [docs/design_pattern/agent.md:53-56]().

**Sources:**
*   [pocketflow/__init__.py:1-100]()
*   [docs/index.md:1-70]()
*   [docs/core_abstraction/node.md:1-106]()
*   [docs/guide.md:1-112]()
*   [docs/design_pattern/agent.md:1-150]()
*   [docs/design_pattern/rag.md:1-161]()
*   [docs/design_pattern/mapreduce.md:1-73]()