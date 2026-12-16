<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langchain · extra page Streaming, Events and Chat History Runnables · fetched 2026-11-19 -->

# Streaming, Events and Chat History Runnables

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [libs/core/langchain_core/agents.py](libs/core/langchain_core/agents.py)
- [libs/core/langchain_core/caches.py](libs/core/langchain_core/caches.py)
- [libs/core/langchain_core/chat_history.py](libs/core/langchain_core/chat_history.py)
- [libs/core/langchain_core/chat_loaders.py](libs/core/langchain_core/chat_loaders.py)
- [libs/core/langchain_core/chat_sessions.py](libs/core/langchain_core/chat_sessions.py)
- [libs/core/langchain_core/exceptions.py](libs/core/langchain_core/exceptions.py)
- [libs/core/langchain_core/globals.py](libs/core/langchain_core/globals.py)
- [libs/core/langchain_core/prompt_values.py](libs/core/langchain_core/prompt_values.py)
- [libs/core/langchain_core/runnables/base.py](libs/core/langchain_core/runnables/base.py)
- [libs/core/langchain_core/runnables/branch.py](libs/core/langchain_core/runnables/branch.py)
- [libs/core/langchain_core/runnables/config.py](libs/core/langchain_core/runnables/config.py)
- [libs/core/langchain_core/runnables/configurable.py](libs/core/langchain_core/runnables/configurable.py)
- [libs/core/langchain_core/runnables/fallbacks.py](libs/core/langchain_core/runnables/fallbacks.py)
- [libs/core/langchain_core/runnables/history.py](libs/core/langchain_core/runnables/history.py)
- [libs/core/langchain_core/runnables/passthrough.py](libs/core/langchain_core/runnables/passthrough.py)
- [libs/core/langchain_core/runnables/retry.py](libs/core/langchain_core/runnables/retry.py)
- [libs/core/langchain_core/runnables/utils.py](libs/core/langchain_core/runnables/utils.py)
- [libs/core/langchain_core/stores.py](libs/core/langchain_core/stores.py)
- [libs/core/langchain_core/tracers/event_stream.py](libs/core/langchain_core/tracers/event_stream.py)
- [libs/core/langchain_core/tracers/log_stream.py](libs/core/langchain_core/tracers/log_stream.py)
- [libs/core/langchain_core/tracers/memory_stream.py](libs/core/langchain_core/tracers/memory_stream.py)
- [libs/core/langchain_core/utils/aiter.py](libs/core/langchain_core/utils/aiter.py)
- [libs/core/langchain_core/utils/iter.py](libs/core/langchain_core/utils/iter.py)
- [libs/core/tests/unit_tests/chat_history/__init__.py](libs/core/tests/unit_tests/chat_history/__init__.py)
- [libs/core/tests/unit_tests/chat_history/test_chat_history.py](libs/core/tests/unit_tests/chat_history/test_chat_history.py)
- [libs/core/tests/unit_tests/runnables/test_config.py](libs/core/tests/unit_tests/runnables/test_config.py)
- [libs/core/tests/unit_tests/runnables/test_configurable.py](libs/core/tests/unit_tests/runnables/test_configurable.py)
- [libs/core/tests/unit_tests/runnables/test_history.py](libs/core/tests/unit_tests/runnables/test_history.py)
- [libs/core/tests/unit_tests/runnables/test_runnable.py](libs/core/tests/unit_tests/runnables/test_runnable.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v1.py)
- [libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py](libs/core/tests/unit_tests/runnables/test_runnable_events_v2.py)
- [libs/core/tests/unit_tests/tracers/test_memory_stream.py](libs/core/tests/unit_tests/tracers/test_memory_stream.py)
- [libs/core/tests/unit_tests/utils/test_aiter.py](libs/core/tests/unit_tests/utils/test_aiter.py)
- [libs/core/tests/unit_tests/utils/test_iter.py](libs/core/tests/unit_tests/utils/test_iter.py)
- [libs/langchain/langchain_classic/evaluation/schema.py](libs/langchain/langchain_classic/evaluation/schema.py)
- [libs/langchain/langchain_classic/storage/file_system.py](libs/langchain/langchain_classic/storage/file_system.py)
- [libs/langchain/tests/integration_tests/conftest.py](libs/langchain/tests/integration_tests/conftest.py)
- [libs/langchain/tests/unit_tests/embeddings/test_caching.py](libs/langchain/tests/unit_tests/embeddings/test_caching.py)
- [libs/langchain/tests/unit_tests/storage/test_filesystem.py](libs/langchain/tests/unit_tests/storage/test_filesystem.py)

</details>



## Purpose and Scope

This page documents the advanced primitives in `langchain-core` for asynchronous streaming of events (including fine-grained run state changes), event logs, and chat conversation history management. It covers:

- Low-level streaming event APIs (`astream_events`) with versions v1 and v2 [libs/core/langchain_core/tracers/event_stream.py:101-204](),
- Log streaming using patch-based event logs (`astream_log` and `LogStreamCallbackHandler`) [libs/core/langchain_core/tracers/log_stream.py:40-222](),
- Thread-safe asynchronous event queues with `_MemoryStream` [libs/core/langchain_core/tracers/memory_stream.py](),
- Chat history management as a runnable wrapper via `RunnableWithMessageHistory` [libs/core/langchain_core/runnables/history.py]().

These enable developers to build reactive pipelines with detailed observability and state persistence.

Sources: 
- `libs/core/langchain_core/tracers/event_stream.py:101-204`
- `libs/core/langchain_core/tracers/log_stream.py:40-222`
- `libs/core/langchain_core/tracers/memory_stream.py`
- `libs/core/langchain_core/runnables/history.py`

---

## 1. Unified Event Streaming: `astream_events` v1 and v2

LangChain exposes a unified streaming interface through the method `astream_events()` on a `Runnable` [libs/core/langchain_core/runnables/base.py](), enabling an asynchronous stream of all lifecycle events across the entire runnable graph (e.g., chains, tools, prompts, and language models).

### Core Implementation

At its core is the `_AstreamEventsCallbackHandler` class [libs/core/langchain_core/tracers/event_stream.py:101-145](), a callback handler that combines asynchronous callback handling and a streaming callback interface. It collects events emitted during a runnable's execution and pushes them into a `_MemoryStream` queue [libs/core/langchain_core/tracers/event_stream.py:142-145]().

Key responsibilities:
- Maintains a mapping of active run IDs to metadata (`run_map`) [libs/core/langchain_core/tracers/event_stream.py:122-122](),
- Manages parent-child run relationships (`parent_map`) for hierarchical event structure [libs/core/langchain_core/tracers/event_stream.py:128-128](),
- Filters events via `_RootEventFilter` to include/exclude based on names, types, or tags [libs/core/langchain_core/tracers/event_stream.py:133-140](),
- Emits filtered standardized `StreamEvent` dicts asynchronously via the internal queue [libs/core/langchain_core/tracers/event_stream.py:165-168]().

### Differences Between Versions

- **Version v1**: The initial version supported flat event streams without explicit parent-child linkage refinements.
- **Version v2**: Introduces enhanced parent ID tracking, better event metadata, and structured output chunks to improve downstream tooling compatibility and traceability.

Title: "Event Streaming Flow via astream_events"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        EndUser["User Request: Stream Execution Events"] --> callRun["Runnable.astream_events()"]
    end

    subgraph "CodeEntitySpace"
        callRun --> evHandler["_AstreamEventsCallbackHandler"]
        evHandler --> filter["_RootEventFilter"]
        filter --> memStream["_MemoryStream"]
        memStream --> asyncIter["AsyncIterator[StreamEvent]"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `libs/core/langchain_core/tracers/event_stream.py:101-204`
- `libs/core/langchain_core/runnables/base.py`

---

## 2. Run Log Streaming: `astream_log` and `LogStreamCallbackHandler`

LangChain also supports capturing runnable executions as incremental logs via `astream_log` streaming. This uses `LogStreamCallbackHandler`, a callback handler emitting patches that can re-create the entire execution run tree [libs/core/langchain_core/tracers/log_stream.py:1-42]().

### Key Data Structures

- **LogEntry**: Represents an individual sub-run with execution details such as ID, name, run type, tags, metadata, timestamps, streamed chunks, final output, and inputs [libs/core/langchain_core/tracers/log_stream.py:40-81]().
- **RunState**: Maintains the full current state of the run, including all accumulated logs as a dictionary of named sub-runs, as well as streamed outputs and final outputs for the root run [libs/core/langchain_core/tracers/log_stream.py:83-114]().
- **RunLogPatch**: Contains a JSONPatch operation list that describes how to transform an empty initial state to the current partial state [libs/core/langchain_core/tracers/log_stream.py:115-167]().
- **RunLog**: Combines `RunLogPatch` with a concrete `RunState` snapshot for stateful manipulation and addition of patches [libs/core/langchain_core/tracers/log_stream.py:168-222]().

Sources:
- `libs/core/langchain_core/tracers/log_stream.py:40-222`

---

## 3. Asynchronous Memory and Queue Primitives: `_MemoryStream`

The `_MemoryStream` class underpins the asynchronous communication between synchronous execution contexts and asynchronous event consumers [libs/core/langchain_core/tracers/memory_stream.py]().

### Purpose and Behavior
- Provides a thread-safe, event loop-aware asynchronous queue [libs/core/langchain_core/tracers/memory_stream.py]().
- Separates send and receive interfaces to allow multiple readers and one writer pattern [libs/core/langchain_core/tracers/event_stream.py:142-145]().

Title: "Cross-thread Asynchronous Streaming via _MemoryStream Queue"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SyncThread["Synchronous Execution & Callbacks"] --> sendStream["_MemoryStream.get_send_stream()"]
    end

    subgraph "CodeEntitySpace"
        sendStream --> internalQueue["Internal Async Queue / _MemoryStream"]
        internalQueue --> receiveStream["_MemoryStream.get_receive_stream()"]
        receiveStream --> asyncConsumer["Async Event Consumer Iterator"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `libs/core/langchain_core/tracers/memory_stream.py`
- `libs/core/langchain_core/tracers/event_stream.py:142-145`

---

## 4. Chat History Management: `RunnableWithMessageHistory`

The `RunnableWithMessageHistory` class is a wrapper runnable that transparently manages the chat session history for the wrapped runnable [libs/core/langchain_core/runnables/history.py]() [libs/core/langchain_core/chat_history.py:31-100]().

### Overview
- Wraps any inner `Runnable` that consumes chat messages or prompt parameters [libs/core/langchain_core/runnables/history.py]().
- Requires configuration indicating the session (e.g., `session_id`) to look up or create the relevant message history [libs/core/langchain_core/runnables/history.py]().
- Calls a user-provided session factory callback to get a `BaseChatMessageHistory` instance corresponding to the session [libs/core/langchain_core/chat_history.py:31-100]().
- Reads historical messages and injects them into the input before invocation, appending input/output messages back after invocation [libs/core/langchain_core/runnables/history.py]().

Title: "Message History Management with RunnableWithMessageHistory"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserInput["User Input Messages"] --> RWMH["RunnableWithMessageHistory"]
    end

    subgraph "CodeEntitySpace"
        RWMH --> SessionFactory["GetSessionHistoryCallable()"]
        SessionFactory --> ChatHistory["BaseChatMessageHistory"]
        ChatHistory --> LoadMsgs["Load Prior Messages"]
        LoadMsgs --> RWMH
        RWMH --> InnerRunnable["Wrapped Runnable"]
        InnerRunnable --> OutputMsgs["AIMessage / Output"]
        OutputMsgs --> SaveMsgs["add_messages() / add_message()"]
        SaveMsgs --> ChatHistory
        RWMH --> UserOutput["Return Response"]
    end

    NaturalLanguageSpace --> CodeEntitySpace
```

Sources:
- `libs/core/langchain_core/runnables/history.py`
- `libs/core/langchain_core/chat_history.py:31-185`

---

## Summary Table of Relevant Classes and Modules

| Concept                         | Core Classes / Functions                        | File Location and Lines       |
|--------------------------------|------------------------------------------------|------------------------------|
| Event Streaming Handler        | `_AstreamEventsCallbackHandler`                | `tracers/event_stream.py:101-204`   |
| Event Filter                   | `_RootEventFilter`                              | `tracers/event_stream.py:133-140`   |
| Log Stream Handler             | `LogStreamCallbackHandler`, `RunLog`, `RunLogPatch` | `tracers/log_stream.py:40-222`      |
| Thread-Safe Async Queue        | `_MemoryStream`, `_get_or_create_loop`          | `tracers/memory_stream.py`   |
| Chat History Base              | `BaseChatMessageHistory`                        | `chat_history.py:31-185`             |
| Chat History Runnable Wrapper | `RunnableWithMessageHistory`                    | `runnables/history.py`         |

Sources:
- `libs/core/langchain_core/tracers/event_stream.py:101-204`
- `libs/core/langchain_core/tracers/log_stream.py:40-222`
- `libs/core/langchain_core/tracers/memory_stream.py`
- `libs/core/langchain_core/chat_history.py:31-185`
- `libs/core/langchain_core/runnables/history.py`

---

