<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnlp/dspy · page 5 Advanced Features · fetched 2026-11-19 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/docs/tutorials/cache/index.md](docs/docs/tutorials/cache/index.md)
- [docs/docs/tutorials/deployment/index.md](docs/docs/tutorials/deployment/index.md)
- [dspy/clients/__init__.py](dspy/clients/__init__.py)
- [dspy/clients/cache.py](dspy/clients/cache.py)
- [dspy/clients/disk_serialization.py](dspy/clients/disk_serialization.py)
- [dspy/clients/engines/lifecycle.py](dspy/clients/engines/lifecycle.py)
- [dspy/streaming/messages.py](dspy/streaming/messages.py)
- [dspy/streaming/streamify.py](dspy/streaming/streamify.py)
- [dspy/streaming/streaming_listener.py](dspy/streaming/streaming_listener.py)
- [tests/clients/test_cache.py](tests/clients/test_cache.py)
- [tests/clients/test_disk_serialization.py](tests/clients/test_disk_serialization.py)
- [tests/streaming/test_streaming.py](tests/streaming/test_streaming.py)

</details>



This page provides a high-level overview of DSPy's advanced runtime capabilities: caching, asynchronous and parallel execution, streaming responses, program state serialization, output validation, and sandboxed code execution. These features are layered on top of the core `LM`, `Predict`, and `Module` abstractions and apply across most program patterns.

For foundational module construction, see [Building DSPy Programs](#3). For configuration of LM providers, see [Language Model Integration](#2.2). 

For detailed information, refer to the following child pages:
- [Caching & Performance Optimization](#5.1)
- [Parallel & Async Execution](#5.2)
- [Streaming Output](#5.3)
- [State Management & Serialization](#5.4)
- [Assertions & Output Validation](#5.5)
- [Code Execution & Sandboxing](#5.6)

---

## Feature Areas at a Glance

| Feature | Primary Code Entities | Child Page Reference |
|---|---|---|
| Caching | `request_cache`, `DSPY_CACHE`, `configure_cache`, `Cache` | [Caching & Performance Optimization](#5.1) |
| Async Execution | `LM.aforward`, `BaseLM.acall`, `asyncify`, `syncify`, `ParallelExecutor` | [Parallel & Async Execution](#5.2) |
| Streaming Output | `streamify`, `StreamListener`, `StatusMessageProvider`, `StreamResponse` | [Streaming Output](#5.3) |
| State Management | `Predict.dump_state`, `Predict.load_state`, `Module.save`, `dspy.load` | [State Management & Serialization](#5.4) |
| Assertions & Validation | `dspy.Assert`, `dspy.Suggest`, `Retry` | [Assertions & Output Validation](#5.5) |
| Code Execution | `PythonInterpreter`, `ProgramOfSolution`, `InterpreterPool`, `dspy.RLM` | [Code Execution & Sandboxing](#5.6) |

Sources: [dspy/clients/__init__.py:19-51](), [dspy/clients/cache.py:33-98](), [dspy/streaming/streamify.py:52-85](), [dspy/streaming/streaming_listener.py:28-47]()

---

## Caching & Performance Optimization

By default, every `LM` instance caches its responses. The cache is a two-tier system—memory first (`cachetools.LRUCache`), then disk (`diskcache.FanoutCache`)—implemented in `dspy/clients/cache.py` and exposed as `dspy.cache` (`DSPY_CACHE`).

### How Caching Fits Into the LM Call

Diagram: LM Call with Cache Layers (Natural Language Space to Code Entity Space)
```mermaid
flowchart TD
    NL_Req[""Natural Language Request""] --> Code_LM[""LM.forward / LM.aforward""]
    Code_LM --> Code_Cache[""Cache.get(request)""]
    Code_Cache --> CheckHit{""Cache Hit?""}
    CheckHit -- ""Yes"" --> ReturnCached[""Return Cached Response (cache_hit=True)""]
    CheckHit -- ""No"" --> CodeExec[""litellm.completion / acompletion""]
    CodeExec --> CodePut[""Cache.put(request, response)""]
    CodePut --> ReturnNew[""Return Fresh Response""]
```
Sources: [dspy/clients/cache.py:40-46](), [dspy/clients/cache.py:115-147](), [dspy/clients/lm.py:133-169]()

For details on disk serialization, safe type allowlists, and rollout control, see [Caching & Performance Optimization](#5.1).

---

## Parallel & Async Execution

Every entry point in DSPy has a sync and an async variant. Async variants use Python `asyncio` and delegate to `litellm.acompletion` or `litellm.aembedding`.

### Code Entity Map for Execution Layers

Diagram: Sync vs Async Execution Paths
```mermaid
graph LR
    subgraph "User-Facing Layer"
        A1["Module.__call__"]
        A2["Module.acall"]
    end
    subgraph "Predict Layer"
        B1["Predict.forward"]
        B2["Predict.aforward"]
    end
    subgraph "Engine Layer"
        C1["LM.forward"]
        C2["LM.aforward"]
    end
    subgraph "Provider SDK"
        D1["litellm.completion"]
        D2["litellm.acompletion"]
    end

    A1 --> B1 --> C1 --> D1
    A2 --> B2 --> C2 --> D2
```
Sources: [dspy/clients/lm.py:133-207](), [dspy/predict/predict.py:211-236]()

For details on `asyncify`, `syncify`, and `ParallelExecutor`, see [Parallel & Async Execution](#5.2).

---

## Streaming Output

Streaming allows partial tokens and status updates to be emitted while the program is running using the `streamify` wrapper.

### Streaming and Status Flow

Diagram: Streaming and Status Flow (Natural Language to Code Entities)
```mermaid
sequenceDiagram
    participant User as ""User Code""
    participant Streamify as ""streamify(Module)""
    participant Listener as ""StreamListener""
    participant Callback as ""StatusStreamingCallback""
    participant LM as ""LM (litellm)""

    User->>Streamify: ""async for value in program(...)""
    Streamify->>Callback: ""on_module_start / on_tool_start""
    Callback-->>User: ""StatusMessage(...)""
    Streamify->>LM: ""stream=True""
    LM-->>Listener: ""Receive(chunk)""
    Listener-->>User: ""StreamResponse(chunk, field_name)""
    LM-->>Streamify: ""Final Prediction""
    Streamify-->>User: ""Prediction Object""
```
Sources: [dspy/streaming/streamify.py:31-63](), [dspy/streaming/streaming_listener.py:26-50](), [dspy/streaming/messages.py:98-129]()

For details on `StreamListener`, adapters support, and `status_message_provider`, see [Streaming Output](#5.3).

---

## State Management & Serialization

DSPy programs can be saved and loaded to persist configurations, few-shot demonstrations, and parameters via module serialization routines.

- **Unsafe LM State Keys**: `UNSAFE_LM_STATE_KEYS` are automatically stripped during state loading to prevent security vulnerabilities.

For details on `dump_state`, `load_state`, and pickling behaviors, see [State Management & Serialization](#5.4).

---

## Assertions & Output Validation

DSPy supports programmatic assertions and soft suggestions (`dspy.Assert`, `dspy.Suggest`) to enforce constraints on model outputs, leveraging automated retry loops when validation fails.

For details on assertion mechanics, exceptions, and the `Retry` module, see [Assertions & Output Validation](#5.5).

---

## Code Execution & Sandboxing

DSPy executes LLM-generated code safely within isolated interpreters (e.g., Pyodide via Deno, local interpreters, and recursive language models).

Diagram: Sandboxed Execution Flow
```mermaid
graph LR
    subgraph "Host Python"
        A["ProgramOfThought"]
        B["PythonInterpreter"]
    end
    subgraph "Deno Sandbox (WASM)"
        C["runner.js"]
        D["Pyodide Instance"]
    end
    
    A -- "execute(code)" --> B
    B -- "JSON-RPC Request" --> C
    C -- "pyodide.runPython()" --> D
    D -- "SUBMIT(result)" --> C
    C -- "JSON-RPC Result" --> B
    B -- "FinalOutput" --> A
```
Sources: [dspy/primitives/python_interpreter.py:97-120](), [dspy/primitives/runner.js:141-151](), [dspy/predict/program_of_thought.py:140-156]()

For details on sandboxing, JSON-RPC communication, interpreter pools, and `dspy.RLM`, see [Code Execution & Sandboxing](#5.6).

---

