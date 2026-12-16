<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 12 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/agent-skills/target-connector/SKILL.md](dev/agent-skills/target-connector/SKILL.md)
- [docs/src/content/docs/advanced_topics/custom_target_connector.mdx](docs/src/content/docs/advanced_topics/custom_target_connector.mdx)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/_internal/target_state.py](python/cocoindex/_internal/target_state.py)
- [python/tests/common/target_states.py](python/tests/common/target_states.py)
- [python/tests/core/test_target_sink_identity.py](python/tests/core/test_target_sink_identity.py)
- [rust/core/src/engine/app.rs](rust/core/src/engine/app.rs)
- [rust/core/src/engine/component.rs](rust/core/src/engine/component.rs)
- [rust/core/src/engine/context.rs](rust/core/src/engine/context.rs)
- [rust/core/src/engine/execution.rs](rust/core/src/engine/execution.rs)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/core/src/engine/live_component.rs](rust/core/src/engine/live_component.rs)
- [rust/core/src/engine/target_state.rs](rust/core/src/engine/target_state.rs)
- [rust/core/src/state/db_schema.rs](rust/core/src/state/db_schema.rs)
- [rust/py/src/app.rs](rust/py/src/app.rs)
- [rust/py/src/component.rs](rust/py/src/component.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)
- [rust/py/src/target_state.rs](rust/py/src/target_state.rs)
- [rust/sdk/cocoindex/src/profile.rs](rust/sdk/cocoindex/src/profile.rs)
- [rust/sdk/cocoindex/src/resources/live_map.rs](rust/sdk/cocoindex/src/resources/live_map.rs)
- [rust/sdk/cocoindex/src/target_state.rs](rust/sdk/cocoindex/src/target_state.rs)
- [rust/sdk/cocoindex/tests/live_map.rs](rust/sdk/cocoindex/tests/live_map.rs)
- [rust/sdk/cocoindex/tests/target_state.rs](rust/sdk/cocoindex/tests/target_state.rs)

</details>



This glossary defines technical terms, domain concepts, abbreviations, and jargon specific to the CocoIndex codebase. It serves as a reference for onboarding engineers to understand the internal mechanics of the incremental processing engine, storage layouts, and Python-Rust integration.

## Core Concepts and Entities

### Component & Processing Component
The fundamental unit of execution and state tracking in CocoIndex. A processing component represents a specific data transformation, source ingestion, or routing node within an application graph, uniquely identified by a `StablePath`.
*   **Implementation**: Managed via `ComponentProcessor` in Rust and wrapped for user-defined Python functions.
*   **Code Pointers**: [rust/core/src/engine/component.rs:63-106](), [rust/py/src/component.rs:42-84]().

### StablePath and StableKey
*   **StablePath**: A deterministic, hierarchical identifier composed of `StableKey` segments. It remains invariant across application restarts, allowing persistent memoization and lineage tracing.
*   **StableKey**: An individual segment of a `StablePath`, which can be a symbol, string, integer, or internal metadata tag.
*   **Code Pointers**: [rust/core/src/state/stable_path.rs:20-22](), [python/cocoindex/_internal/core.pyi:53-61]().

### Memoization and Logic Fingerprinting
*   **Memo**: Cached execution output of a component or function, stored in LMDB to skip redundant work on unchanged inputs.
*   **Logic Fingerprint**: A cryptographic hash (Blake2b) capturing the Python function's AST, bytecode, and bound dependencies, enabling automatic invalidation when code logic changes.
*   **Code Pointers**: [rust/core/src/engine/execution.rs:87-116](), [python/cocoindex/_internal/function.py:52-57]().

### Target State and Reconciliation
*   **Target State**: Declarative representation of what external storage (such as vector databases, relational tables, or file systems) should contain.
*   **statediff / Reconciliation**: The engine computes the difference between declared target states and actual external store records, issuing minimal `Upsert` or `Delete` actions via target handlers.
*   **Code Pointers**: [rust/core/src/engine/target_state.rs:130-163](), [python/cocoindex/_internal/target_state.py:81-88]().

### Live Component & Live Mode
A processing component or application mode where the execution graph remains resident in memory, subscribing to streaming feeds (`LiveMapFeed`, `LiveMapView`) and reacting to incremental external events dynamically rather than exiting after a batch build.
*   **Code Pointers**: [rust/core/src/engine/context.rs:62-64](), [rust/core/src/engine/live_component.rs](), [python/cocoindex/_internal/api.py:63-73]().

---

## Architectural & Engine Internals

### Admission Pool
A concurrency control mechanism (`AdmissionPool`) that limits the number of concurrently active component processing tasks in flight, preventing resource exhaustion during large pipeline executions.
*   **Code Pointers**: [rust/core/src/engine/admission.rs](), [rust/core/src/engine/context.rs:42-45]().

### Committer and Target Action Sinks
The subsystem responsible for batching and executing external mutations (`TargetActionSink`) against data stores, ensuring idempotency and failure isolation during two-phase updates.
*   **Code Pointers**: [rust/core/src/engine/target_state.rs:126-163]().

### Build and Distribution Jargon (`maturin`, `ABI3`, `prek`)
*   **maturin**: The build tool and packaging system used to compile the Rust core engine and bundle it into Python extension wheels via PyO3.
*   **ABI3**: The stable Python C-API subset used during compilation so that a single compiled Rust wheel can support multiple Python minor versions without recompilation.
*   **prek**: The local hook/pre-commit runner utility used in development for linting, formatting, and test checks across the repository.
*   **Code Pointers**: [rust/py/src/lib.rs:26-28]().

---

## Data Flow and State Persistence Diagrams

The following diagrams illustrate the mapping between Python-space constructs and Rust-engine entities, as well as the LMDB state persistence layout.

**Diagram: Python-Rust Entity Mapping**
```mermaid
graph TD
    subgraph "Python Space"
        A["fn"] -- "fingerprint_call" --> B["Fingerprint"]
        C["App.update"] -- "triggers" --> D["UpdateHandle"]
    end

    subgraph "PyO3 Bridge"
        B -- "passed to" --> E["PyComponentProcessor"]
        E -- "implements" --> F["ComponentProcessor"]
    end

    subgraph "Rust Engine"
        F -- "scheduled by" --> G["runtime::get_runtime"]
        G -- "manages" --> H["ComponentInner"]
        H -- "persists via" --> I["AppStore"]
    end

    D -- "proxies" --> J["PyAppOpHandle"]
    J -- "watches" --> K["ProcessingStats"]
```
**Sources**: [python/cocoindex/_internal/function.py:52-58](), [rust/py/src/component.rs:42-84](), [rust/core/src/engine/component.rs:108-148](), [rust/core/src/engine/app.rs:38-85]().

**Diagram: State Persistence and Memoization**
```mermaid
graph LR
    subgraph "Input State"
        A["StablePath"]
        B["Fingerprint"]
    end

    subgraph "LMDB Storage"
        C["DbEntryKey"]
        D["ComponentMemoizationInfo"]
        E["TargetStateEntry"]
    end

    subgraph "Execution Logic"
        F["use_or_invalidate_component_memoization"]
        G["update_component_memo_states"]
    end

    A --> C
    B --> D
    C --> F
    D --> F
    F -- "Cache Hit" --> H["Reuse ReturnValue"]
    F -- "Cache Miss" --> I["Re-run Process"]
    I --> G
    G --> D
```
**Sources**: [rust/core/src/engine/execution.rs:87-162](), [rust/core/src/state/db_schema.rs:1-125](), [rust/core/src/engine/context.rs:37-65]().

---

## Terminology Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **ABI3** | Stable Python C-API version target for binary wheels. | [rust/py/src/lib.rs:26-28]() |
| **AdmissionPool** | Semaphore-based limiter for concurrent inflight component tasks. | [rust/core/src/engine/context.rs:42-45]() |
| **App Namespace** | Isolation prefix for multiple app states sharing an LMDB instance. | [python/cocoindex/_internal/app.py:178-183]() |
| **Batching** | Grouping multiple elements for vectorized operations (e.g., embeddings). | [python/cocoindex/_internal/function.py:38-42]() |
| **ContextKey** | Global key for sharing resources (connections, models) across components. | [python/cocoindex/_internal/api.py:80-81]() |
| **LiveComponent** | Component variant that remains active to process streaming events. | [rust/core/src/engine/live_component.rs]() |
| **Logic Fingerprint**| AST/bytecode hash used for automatic code change detection. | [python/cocoindex/_internal/function.py:52-57]() |
| **Maturin** | Build system compiling Rust extensions into Python packages. | [rust/py/src/lib.rs:26-28]() |
| **Prek** | Pre-commit hook execution utility for local repository checks. | [rust/py/src/lib.rs:26-28]() |
| **StableKey** | Atomic segment identifier within a hierarchical `StablePath`. | [rust/core/src/state/stable_path.rs:20-22]() |
| **StablePath** | Deterministic path identifying component instances across runs. | [rust/core/src/state/stable_path.rs:20-22]() |
| **TargetActionSink** | Interface for applying external batch mutations to target stores. | [rust/core/src/engine/target_state.rs:126-163]() |
| **Tombstone Cleanup**| Garbage collection pass removing states of deleted components. | [rust/core/src/engine/component.rs:114-118]() |
| **Two-Phase Processing**| Engine separation of build/computation phase from state commit phase. | [rust/core/src/engine/component.rs:13-16]() |

**Sources**: [rust/py/src/lib.rs:26-28](), [rust/core/src/engine/context.rs:42-45](), [python/cocoindex/_internal/app.py:178-183](), [python/cocoindex/_internal/function.py:38-57](), [python/cocoindex/_internal/api.py:80-81](), [rust/core/src/state/stable_path.rs:20-22](), [rust/core/src/engine/target_state.rs:126-163](), [rust/core/src/engine/component.rs:13-118]().