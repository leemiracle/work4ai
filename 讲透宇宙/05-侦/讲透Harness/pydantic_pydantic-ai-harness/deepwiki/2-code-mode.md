<!-- source: DeepWiki mcp.deepwiki.com · repo pydantic/pydantic-ai-harness · page 2 Code Mode · fetched 2026-11-13 -->

# Code Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/code-mode.md](docs/code-mode.md)
- [pydantic_ai_harness/code_mode/README.md](pydantic_ai_harness/code_mode/README.md)
- [pydantic_ai_harness/code_mode/_capability.py](pydantic_ai_harness/code_mode/_capability.py)
- [pydantic_ai_harness/code_mode/_toolset.py](pydantic_ai_harness/code_mode/_toolset.py)
- [tests/code_mode/test_code_mode.py](tests/code_mode/test_code_mode.py)

</details>



The `CodeMode` capability is a core feature of `pydantic-ai-harness` that addresses the efficiency limitations of standard LLM tool usage. Instead of requiring the agent to perform $N$ round-trips for $N$ dependent tool calls, `CodeMode` allows the model to write a single Python script that orchestrates multiple tools inside a sandboxed [Monty](https://github.com/pydantic/monty) runtime [pydantic_ai_harness/code_mode/README.md:15-18]().

## Overview and Problem-Solution Model

Standard tool calling architectures require one model round-trip per tool execution batch. Fetching 10 items and processing them sequentially or in dependent steps leads to high latency, increased token usage, and bloated conversation histories [docs/code-mode.md:14-17](). 

`CodeMode` wraps eligible tools into a single `run_code` meta-tool. The model writes orchestration logic featuring loops, conditionals, local variables, and `asyncio.gather` inside the sandbox [pydantic_ai_harness/code_mode/README.md:15-18]().

Title: CodeMode Execution Bridge
```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        A["User Prompt"] -- "Generates Python code" --> B["run_code(code=...)"]
    end

    subgraph "Code Entity Space"
        B -- "Dispatched to" --> C["CodeModeToolset"]
        C -- "Executes via" --> D["Monty"]
        
        subgraph "Monty Sandbox"
            D -- "Runs" --> E["Sandboxed Functions"]
            D -- "Captures" --> F["PrintCapture"]
        end
        
        subgraph "Host Environment"
            G["Native Tools"] -- "Filtered by" --> H["ToolSelector"]
        end
    end

    E -- "Defined in" --> I["pydantic_ai_harness/code_mode/_toolset.py"]
    H -- "Managed by" --> J["pydantic_ai_harness/code_mode/_capability.py"]
    D -- "Runtime" --> K["pydantic_monty"]
```
Sources: [pydantic_ai_harness/code_mode/_capability.py:37-82](), [pydantic_ai_harness/code_mode/_toolset.py:1-65]()

## 2.1. CodeMode Implementation

The implementation details of `CodeMode` reside across `_capability.py` and `_toolset.py`. This subsystem manages the definition of the `run_code` meta-tool, partitioning native versus sandboxed tools, generating TypedDict preludes for the model, sanitizing tool names for Python compatibility, tracking REPL state, handling resets, rendering dynamic catalogs via `InstructionPart`, and translating sandbox resource limit failures into `ModelRetry` exceptions.

For details, see [CodeMode Implementation](#2.1).

Sources: [pydantic_ai_harness/code_mode/_capability.py:37-152](), [pydantic_ai_harness/code_mode/_toolset.py:1-125]()

## 2.2. Tool Selection and Sandboxing

Control over which tools are sandboxed inside `run_code` is managed through Pydantic AI's `ToolSelector`. Selectors support `'all'`, name lists, custom predicates, and metadata filtering. This module also handles OS access mounts, deferred and external tool fallbacks, collision handling, nesting prevention for other code-execution tools (such as `Shell`), and integration with Tool Search.

For details, see [Tool Selection and Sandboxing](#2.2).

Sources: [pydantic_ai_harness/code_mode/README.md:86-135](), [pydantic_ai_harness/code_mode/_capability.py:82-120]()

## 2.3. Monty Sandbox and Execution Loop

The underlying `pydantic-monty` runtime enforces safe execution of model-generated Python code. It handles the subset of Python supported by the sandbox, worker pools, snapshot-based execution loops, parallel versus sequential tool dispatch, `max_tool_calls` budgeting, JSON-ability enforcement via `to_jsonable_python`, and rules for print capture and return values.

For details, see [Monty Sandbox and Execution Loop](#2.3).

Sources: [pydantic_ai_harness/code_mode/_toolset.py:40-85](), [pydantic_ai_harness/code_mode/_capability.py:96-117]()

## 2.4. Eager Execution and Streaming

The eager statement pump located in `_eager.py` and `_streaming.py` allows agents to execute completed streamed statements before the full `run_code` payload arrives. This section covers its integration with runtime retries, side-effect management, and observability hooks.

For details, see [Eager Execution and Streaming](#2.4).

Sources: [pydantic_ai_harness/code_mode/_capability.py:119-125](), [pydantic_ai_harness/code_mode/_eager.py:1-30]()

## 2.5. Durable Execution and Observability for Code Mode

Running `CodeMode` under durable runtimes such as Temporal and DBOS requires snapshot-based loops that avoid event-loop crossing and disable timeouts inside workflows. It also governs how nested tool calls surface in distributed traces via `ToolReturnPart` metadata (`code_mode`, `tool_calls`, `tool_returns`).

For details, see [Durable Execution and Observability for Code Mode](#2.5).

Sources: [pydantic_ai_harness/code_mode/_toolset.py:88-103](), [pydantic_ai_harness/code_mode/README.md:27-28]()

---

