<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 8 Incremental Processing and State Management · fetched 2026-11-19 -->

# Incremental Processing and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/tests/core/test_component_target_states.py](python/tests/core/test_component_target_states.py)
- [python/tests/core/test_provider_generation.py](python/tests/core/test_provider_generation.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/environment.rs](rust/core/src/engine/environment.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/id_sequencer.rs](rust/core/src/engine/id_sequencer.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/inspect/db_inspect.rs](rust/core/src/inspect/db_inspect.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/core/src/state_store/app_store.rs](rust/core/src/state_store/app_store.rs)
- [rust/core/src/state_store/mod.rs](rust/core/src/state_store/mod.rs)
- [rust/core/src/state_store/storage.rs](rust/core/src/state_store/storage.rs)
- [rust/core/src/state_store/submit_session.rs](rust/core/src/state_store/submit_session.rs)
- [rust/core/src/state_store/txn.rs](rust/core/src/state_store/txn.rs)
- [rust/core/tests/target_owner_cleanup.rs](rust/core/tests/target_owner_cleanup.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/environment.rs](rust/py/src/environment.rs)

</details>



CocoIndex maintains persistent state in embedded **LMDB** storage to support incremental updates, data lineage tracking, and target state reconciliation. By caching intermediate results and tracking dependencies through stable identifiers, the engine reprocesses only modified data and affected computation subtrees.

This is a parent page providing a high-level overview. For detailed information on progress monitoring, see [UpdateHandle and Progress Monitoring](#8.1). For resource initialization and teardown, see [Setup, Drop, and Resource Lifecycle](#8.2).

---

## Internal State Database (LMDB)

The Rust core manages an embedded database via `Storage` [rust/state_store/storage.rs:116-118]() and `AppStore` [rust/state_store/app_store.rs:50-54](). This database persists:
- **Component Metadata**: Stable paths, processor fingerprints, and execution tracking via `StablePathEntryKey` [rust/state/db_schema.rs:64-91]().
- **Memoization Caches**: Return values and memo states for `@coco.fn` calls and component processing units [rust/state/db_schema.rs:68-71]().
- **Data Lineage**: Parent-child structural relationships using `StablePath` and `ChildStablePathSet` [rust/core/src/engine/component.rs:138-140]().
- **ID Sequencing**: Monotonic counters managed by `IdSequencerManager` [rust/core/src/engine/context.rs:41]().

Database settings such as `lmdb_max_dbs` and `lmdb_map_size` are configured through `StorageSettings` [rust/state_store/storage.rs:107-113]().

Sources: [rust/core/src/engine/component.rs:138-140](), [rust/core/src/engine/context.rs:41](), [rust/state/db_schema.rs:64-91](), [rust/state_store/storage.rs:107-118](), [rust/state_store/app_store.rs:50-54]()

---

## State Persistence Architecture

```mermaid
graph TB
    subgraph "Python Layer"
        PyApp["App [python/cocoindex/app.py]"]
        PyUpdate["UpdateHandle [rust/py/src/app.rs]"]
    end
    
    subgraph "Rust PyO3 FFI Layer"
        PyBinding["PyAppOpHandle [rust/py/src/app.rs]"]
    end
    
    subgraph "Rust Engine Core"
        EngineApp["App[Prof] [rust/core/src/engine/app.rs]"]
        Comp["Component[Prof] [rust/core/src/engine/component.rs]"]
        AppStore["AppStore [rust/state_store/app_store.rs]"]
    end
    
    subgraph "Storage Subsystem"
        Storage["Storage [rust/state_store/storage.rs]"]
        Env["EnvSlot [rust/state_store/txn.rs]"]
        LMDB["heed::Database [rust/state_store/app_store.rs]"]
    end
    
    PyApp --> PyBinding
    PyBinding --> EngineApp
    EngineApp --> Comp
    Comp --> AppStore
    AppStore --> Storage
    Storage --> Env
    Env --> LMDB
    
    PyUpdate -.-> PyBinding
```
**Diagram: State Persistence Architecture**

Sources: [rust/core/src/engine/app.rs:87-106](), [rust/core/src/engine/component.rs:108-115](), [rust/core/src/state_store/storage.rs:116-123](), [rust/state_store/app_store.rs:42-54](), [rust/py/src/app.rs:50-70]()

---

## Two-Phase Processing and Submit Model

Execution follows a two-phase model implemented across the engine and storage layers:

1. **Phase 1: Processing (Change Detection)**
   The engine traverses the `Component` tree [rust/core/src/engine/component.rs:108-148]() to detect modifications. It compares logic fingerprints [rust/core/src/engine/component.rs:75-77](), validates input memoization entries [rust/core/src/engine/execution.rs:87-97](), and invokes `handle_memo_states` for custom state checks (such as file modification times) [rust/core/src/engine/component.rs:96-105]().

2. **Phase 2: Submit (Effect Application)**
   Once a component finishes processing, `AppStore` submit methods (`precommit`, `commit`) record transaction boundaries, persist memoization payloads, update target states, and clean up orphaned records [rust/state_store/submit_session.rs:36-64]().

Sources: [rust/core/src/engine/component.rs:75-105](), [rust/core/src/engine/execution.rs:87-97](), [rust/state_store/submit_session.rs:36-64]()

---

## Component Lifecycle and Memoization

Every processing unit is uniquely identified by a `StablePath`, serving as the primary key for state lookups [rust/state/db_schema.rs:158-161](). Memoization records (`ComponentMemoizationInfo`) store serialized return values and associated fingerprint dependencies [rust/core/src/engine/execution.rs:104-137]().

```mermaid
graph LR
    subgraph "Change Detection [rust/core/src/engine/execution.rs]"
        FpCheck["logic_deps Check [line 107]"]
        StateCheck["handle_memo_states [line 111]"]
        CacheHit["Reuse Cached Data [line 129]"]
        ReExec["Execute Component [line 147]"]
    end
    
    Input["Component Execution"] --> FpCheck
    FpCheck -- "Match" --> StateCheck
    FpCheck -- "Mismatch" --> ReExec
    StateCheck -- "Valid" --> CacheHit
    StateCheck -- "Invalid" --> ReExec
```
**Diagram: Memoization Decision Flow**

Sources: [rust/core/src/engine/component.rs:96-105](), [rust/core/src/engine/execution.rs:104-147](), [rust/state/db_schema.rs:158-161]()

---

## Incremental Processing Algorithm

The engine optimizes workloads across multiple layers:

| Level | Mechanism | Code Reference | Impact |
| :--- | :--- | :--- | :--- |
| **Logic** | AST Fingerprinting | `Environment::register_logic` [rust/core/src/engine/environment.rs:101-103]() | Skips execution if function code is unchanged |
| **Data** | Memoization & Mtime Check | `ComponentProcessor::handle_memo_states` [rust/core/src/engine/component.rs:96-105]() | Avoids reprocessing unmodified inputs |
| **Structure** | `StablePath` Lineage | `StablePathEntryKey` [rust/state/db_schema.rs:64-91]() | Automatically cleans up deleted subtrees |
| **Concurrency** | `AdmissionPool` | `AppContext::new` [rust/core/src/engine/context.rs:73-85]() | Limits concurrent in-flight components |

Sources: [rust/core/src/engine/component.rs:96-105](), [rust/core/src/engine/context.rs:73-85](), [rust/core/src/engine/environment.rs:101-103](), [rust/state/db_schema.rs:64-91]()

---

## Child Pages & Detailed Topics

- **[UpdateHandle and Progress Monitoring](#8.1)**: Details on `UpdateHandle`, `watch()` streams, `UpdateSnapshot`, progress displays, and runtime channels.
- **[Setup, Drop, and Resource Lifecycle](#8.2)**: Explains `app.setup()`, `app.drop()`, backend resource allocation, tombstone garbage collection, and cleanup semantics.

Sources: [rust/core/src/engine/app.rs:38-85](), [rust/py/src/app.rs:50-128]()

---

