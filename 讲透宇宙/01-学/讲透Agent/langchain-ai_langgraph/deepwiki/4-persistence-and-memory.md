<!-- source: DeepWiki mcp.deepwiki.com · repo langchain-ai/langgraph · page 4 Persistence and Memory · fetched 2026-11-13 -->

# Persistence and Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/_delta_fixtures.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/_delta_fixtures.py)
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py](libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py)
- [libs/checkpoint-postgres/README.md](libs/checkpoint-postgres/README.md)
- [libs/checkpoint-postgres/tests/test_delta_plain_value_seed.py](libs/checkpoint-postgres/tests/test_delta_plain_value_seed.py)
- [libs/checkpoint-sqlite/README.md](libs/checkpoint-sqlite/README.md)
- [libs/checkpoint/README.md](libs/checkpoint/README.md)
- [libs/checkpoint/langgraph/checkpoint/base/__init__.py](libs/checkpoint/langgraph/checkpoint/base/__init__.py)
- [libs/checkpoint/langgraph/checkpoint/memory/__init__.py](libs/checkpoint/langgraph/checkpoint/memory/__init__.py)
- [libs/checkpoint/tests/test_memory.py](libs/checkpoint/tests/test_memory.py)
- [libs/cli/js-examples/README.md](libs/cli/js-examples/README.md)
- [libs/langgraph/tests/test_delta_channel_migration.py](libs/langgraph/tests/test_delta_channel_migration.py)
- [libs/prebuilt/README.md](libs/prebuilt/README.md)

</details>



## Purpose and Scope
This page provides an overview of LangGraph's persistence and memory architecture, which is split into two distinct layers serving complementary purposes for stateful applications: checkpointers for per-thread execution state and durable workflows, and stores for cross-thread long-term memory. 

As a PARENT page, this section covers high-level concepts and links to child pages for implementation details.

| Layer | Interface | Scope | Primary Purpose |
|-------|-----------|-------|-----------------|
| **Checkpointer** | `BaseCheckpointSaver` | Per-thread | Durable execution, error recovery, and "Time Travel" (state replay) [libs/checkpoint/langgraph/checkpoint/base/__init__.py:182-192]() |
| **Store** | `BaseStore` | Cross-thread | Long-term memory, shared knowledge, user profiles, and global state |

Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-46](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-180]()

### System Architecture

The following diagram illustrates how these two systems interact with graph execution threads.

**Persistence Architecture Overview**
```mermaid
graph TD
    subgraph "Execution_Contexts"
        [T1]Thread_A["Thread_A_(thread_id='A')"]
        [T2]Thread_B["Thread_B_(thread_id='B')"]
    end

    subgraph "Checkpointer_Layer_(Per-Thread)"
        [CP_A]CP_History_A["Checkpoint_History_for_A"]
        [CP_B]CP_History_B["Checkpoint_History_for_B"]
    end

    subgraph "Store_Layer_(Cross-Thread)"
        [NS_USER]NS_User_123["Namespace:_('users',_'123')"]
        [NS_GLOBAL]NS_Memories["Namespace:_('memories',)"]
    end

    [T1]Thread_A -->|"read/write"| [CP_A]CP_History_A
    [T2]Thread_B -->|"read/write"| [CP_B]CP_History_B
    
    [T1]Thread_A -->|"InjectedStore"| [NS_USER]NS_User_123
    [T2]Thread_B -->|"InjectedStore"| [NS_USER]NS_User_123
    [T1]Thread_A -->|"InjectedStore"| [NS_GLOBAL]NS_Memories

    [CP_A]CP_History_A -.["BaseCheckpointSaver"]-> [BACKEND_CP]Checkpointer_Impls["PostgresSaver\nSqliteSaver\nInMemorySaver"]
    [NS_USER]NS_User_123 -.["BaseStore"]-> [BACKEND_STORE]Store_Impls["PostgresStore\nSqliteStore"]
```
Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-46](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-180]()

---

## 4.1. Checkpointing Architecture
The checkpointer subsystem revolves around the `BaseCheckpointSaver` interface, which defines methods for saving, retrieving, and listing checkpoints and pending writes. Key data models include `Checkpoint` (state snapshots), `CheckpointTuple` (bundles config, checkpoint, metadata, and pending writes), and `CheckpointMetadata` (source, step, parents, run_id).

For details on the interface contract, data models, and the checkpoint lifecycle, see [Checkpointing Architecture](#4.1).

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:39-148]()

---

## 4.2. Checkpoint Implementations
LangGraph provides concrete checkpointer implementations across different backends:
- **`PostgresSaver` / `AsyncPostgresSaver`**: Production-ready storage backed by Postgres (`psycopg`).
- **`SqliteSaver` / `AsyncSqliteSaver`**: Lightweight and local development storage backed by SQLite and `aiosqlite`.
- **`InMemorySaver`**: Ephemeral storage using `defaultdict` for testing and debugging [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:34-85]().
- **Shallow Savers & Delta Channels**: Optimized history tracking via `DeltaChannel` and delta-channel pruning [libs/checkpoint/langgraph/checkpoint/base/__init__.py:150-183]().

For details on database schemas, migrations, delta channel history, and pruning, see [Checkpoint Implementations](#4.2).

Sources: [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-85](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:150-183]()

---

## 4.3. Store System
The `BaseStore` interface provides cross-thread persistent document storage. Unlike thread-scoped checkpointers, stores use hierarchical namespaces to let nodes read and write shared user state, memory profiles, or global knowledge bases across multiple independent threads.

For details on interface design, batching, embeddings, namespace scoping, and backend implementations, see [Store System](#4.3).

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-180]()

---

## 4.4. Serialization
Serialization converts complex Python state objects into storable payloads. LangGraph provides:
- **`JsonPlusSerializer`**: The default high-performance serializer supporting Pydantic models, datetimes, and custom types via `ormsgpack` [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:82-106]().
- **`EncryptedSerializer`**: An encryption wrapper providing at-rest data security using a `CipherProtocol` [libs/checkpoint/langgraph/checkpoint/base/__init__.py:20-20]().
- **Security Allow-lists**: Restricting deserialization via `LANGGRAPH_STRICT_MSGPACK=true` or explicit module allow-lists.

For details on serializers, encryption protocols, and security settings, see [Serialization](#4.4).

Sources: [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:82-106](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:20-22]()

---

## 4.5. Time Travel and State Forking
Because every superstep produces an immutable checkpoint, LangGraph natively supports time-travel operations:
- **Replay**: Resuming graph execution from any prior `checkpoint_id`.
- **Forking**: Branching a new execution path by updating past state.
- **Migration**: Schema version migrations across checkpointer updates.

For details on replay, forking, `ReplayState`, and schema migrations, see [Time Travel and State Forking](#4.5).

Sources: [libs/checkpoint/langgraph/checkpoint/base/__init__.py:39-125]()

---

## 4.6. Checkpointer Conformance Test Suite
The `langgraph-checkpoint-conformance` package provides spec tests, capability declarations, and validation tooling to verify that third-party checkpointer implementations fully comply with the LangGraph runtime contract.

For details on conformance testing and spec requirements, see [Checkpointer Conformance Test Suite](#4.6).

Sources: [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py:1-35]()

---

## Summary of Core Entities

The following diagram maps the conceptual persistence entities to their specific code implementations.

**Entity to Code Mapping**
```mermaid
classDiagram
    class BaseCheckpointSaver {
        <<interface>>
        +get_tuple(config)
        +put(config, checkpoint, metadata, new_versions)
        +list(config, filter, before, limit)
    }
    class AsyncPostgresSaver {
        +conn AsyncConnection
        +pipe AsyncPipeline
        +setup()
        +aget_tuple(config)
    }
    class InMemorySaver {
        +storage defaultdict
        +writes defaultdict
        +blobs dict
    }
    class SerializerProtocol {
        <<interface>>
        +loads_typed(data)
        +dumps_typed(obj)
    }
    class JsonPlusSerializer {
        +pickle_fallback bool
        +allowed_msgpack_modules list
        +loads_typed(data)
        +dumps_typed(obj)
    }
    
    BaseCheckpointSaver <|-- AsyncPostgresSaver : libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py
    BaseCheckpointSaver <|-- InMemorySaver : libs/checkpoint/langgraph/checkpoint/memory/__init__.py
    AsyncPostgresSaver o-- SerializerProtocol : uses_for_serde
    InMemorySaver o-- SerializerProtocol : uses_for_serde
    SerializerProtocol <|-- JsonPlusSerializer : libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py
```
Sources: [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py:40-50](), [libs/checkpoint/langgraph/checkpoint/memory/__init__.py:33-46](), [libs/checkpoint/langgraph/checkpoint/base/__init__.py:176-200](), [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py:82-95]()

**Sources**:
- [libs/checkpoint/langgraph/checkpoint/base/__init__.py]()
- [libs/checkpoint/langgraph/checkpoint/memory/__init__.py]()
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py]()
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/base.py]()
- [libs/checkpoint-postgres/langgraph/checkpoint/postgres/shallow.py]()
- [libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py]()
- [libs/checkpoint/langgraph/checkpoint/serde/jsonplus.py]()
- [libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/test_delta_channel_history.py]()

---

