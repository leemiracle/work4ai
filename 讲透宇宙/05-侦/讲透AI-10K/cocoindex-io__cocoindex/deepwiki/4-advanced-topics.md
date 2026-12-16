<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 4 Advanced Topics · fetched 2026-11-19 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dev/plans/rust-sdk-ergonomics.md](dev/plans/rust-sdk-ergonomics.md)
- [docs/src/content/docs/advanced_topics/concurrency_control.mdx](docs/src/content/docs/advanced_topics/concurrency_control.mdx)
- [docs/src/content/docs/advanced_topics/memoization_keys.mdx](docs/src/content/docs/advanced_topics/memoization_keys.mdx)
- [python/cocoindex/_internal/batching.py](python/cocoindex/_internal/batching.py)
- [python/cocoindex/_internal/stable_path.py](python/cocoindex/_internal/stable_path.py)
- [python/cocoindex/_internal/typing.py](python/cocoindex/_internal/typing.py)
- [python/tests/core/test_concurrency_control.py](python/tests/core/test_concurrency_control.py)
- [python/tests/core/test_memo_state_validation.py](python/tests/core/test_memo_state_validation.py)
- [python/tests/ops/test_sentence_transformer_embedder.py](python/tests/ops/test_sentence_transformer_embedder.py)
- [rust/core/src/engine/admission.rs](rust/core/src/engine/admission.rs)
- [rust/core/src/engine/runtime.rs](rust/core/src/engine/runtime.rs)
- [rust/py_utils/src/convert.rs](rust/py_utils/src/convert.rs)
- [rust/py_utils/src/error.rs](rust/py_utils/src/error.rs)
- [rust/py_utils/src/future.rs](rust/py_utils/src/future.rs)
- [rust/utils/src/batching.rs](rust/utils/src/batching.rs)
- [rust/utils/src/error.rs](rust/utils/src/error.rs)

</details>



Advanced topics cover features for building production-grade data pipelines, including custom connector development, fine-grained control over change detection (memoization), error handling strategies, and managing isolated environments for multi-tenancy or testing.

## [Custom Target Connectors](#4.1)

CocoIndex allows you to extend its reach by building custom target connectors. This is done by implementing the `TargetHandler` protocol [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:32-46](). Custom connectors manage the lifecycle of data in external systems (databases, APIs, or files) by reconciling the "desired state" declared in Python with the "actual state" in the external system.

Key concepts for custom connectors:
- **TargetHandler**: Implements `reconcile()` to compare states and `attachments()` for auxiliary data [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:27-46]().
- **Tracking Records**: Minimal, serializable data (typically frozen dataclasses) used to detect changes on future runs [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:74-88]().
- **Sinks and Actions**: Connectors use `TargetActionSink` to batch and execute I/O operations against external systems [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:107-126]().
- **Child Invalidation**: Mechanisms like `"destructive"` or `"lossy"` to signal how container changes (e.g., table drops) affect children (e.g., rows) [dev/agent-skills/target-connector/SKILL.md:55-64]().

For details, see [Custom Target Connectors](#4.1).

**Sources**: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:9-165](), [dev/agent-skills/target-connector/SKILL.md:16-110]()

## [Memoization Keys and Memo States](#4.2)

CocoIndex uses a sophisticated change detection system to enable incremental processing. While basic types are handled automatically, you can customize how complex objects are fingerprinted and validated.

- **Memoization Keys**: Control fingerprints via `__coco_memo_key__` on the class, `register_memo_key_function` for third-party types [docs/src/content/docs/advanced_topics/memoization_keys.mdx:32-76](), or `memo_key=` at the call site [docs/src/content/docs/advanced_topics/memoization_keys.mdx:81-110]().
- **Memo States**: Implement state functions like `__coco_memo_state__` to perform multi-level validation, such as checking a file's `mtime` before performing a more expensive content hash [python/tests/core/test_memo_state_validation.py:41-47](), [docs/src/content/docs/advanced_topics/memoization_keys.mdx:112-130]().
- **NotMemoKeyable**: A marker type to opt out of memoization for stateful types that should never be cached [docs/src/content/docs/advanced_topics/memoization_keys.mdx:4-6]().

For details, see [Memoization Keys and Memo States](#4.2).

**Sources**: [docs/src/content/docs/advanced_topics/memoization_keys.mdx:8-130](), [python/tests/core/test_memo_state_validation.py:29-48]()

## [Exception Handling and Concurrency](#4.3)

CocoIndex provides robust mechanisms for managing concurrent execution and isolating failures within a pipeline.

- **Concurrency Control**: Limit simultaneous processing components using `max_inflight_components` in `AppConfig` or the `COCOINDEX_MAX_INFLIGHT_COMPONENTS` env var [python/tests/core/test_concurrency_control.py:115-126](), [python/tests/core/test_concurrency_control.py:200-216](), [docs/src/content/docs/advanced_topics/concurrency_control.mdx:9-33]().
- **Deadlock Prevention**: The engine automatically releases concurrency slots when a parent component mounts a child, ensuring progress even with a limit of 1 [python/tests/core/test_concurrency_control.py:167-178](), [docs/src/content/docs/advanced_topics/concurrency_control.mdx:35-38]().
- **Failure Isolation**: Failure behavior is determined by how components are mounted (e.g., `use_mount` vs `mount`), allowing for granular error boundaries, alongside runtime cancellation handling via `CancelledError` [rust/utils/src/error.rs:18-20](), [rust/py_utils/src/error.rs:66-77]().

For details, see [Exception Handling and Concurrency](#4.3).

**Sources**: [docs/src/content/docs/advanced_topics/concurrency_control.mdx:1-38](), [python/tests/core/test_concurrency_control.py:114-220](), [rust/py_utils/src/error.rs:66-86]()

## [Configuration, Environments, and Internal Storage](#4.4)

Manage how CocoIndex stores its internal state and how different apps are isolated from one another.

- **Settings**: Configure `db_path` and LMDB tuning parameters like map size and maximum databases [docs/src/content/docs/advanced_topics/multiple_environments.mdx:8-36]().
- **Environments**: Create isolated `Environment` instances to support multi-tenancy or testing without state leakage [docs/src/content/docs/advanced_topics/multiple_environments.mdx:8-36]().
- **Internal Storage**: CocoIndex persists state in LMDB. Settings can be loaded from environment variables like `COCOINDEX_DB` and related tuning options [rust/core/src/engine/runtime.rs:9-18]().

For details, see [Configuration, Environments, and Internal Storage](#4.4).

**Sources**: [docs/src/content/docs/advanced_topics/multiple_environments.mdx:1-156](), [rust/core/src/engine/runtime.rs:9-34]()

## [Structural Code Analysis (code_ast and code_match)](#4.5)

CocoIndex includes advanced crates for analyzing and matching source code structure, which underpin code-aware chunking and semantic search.

- **code_ast**: Provides a Tree-sitter language registry and source-view layer for identifying code elements and positions.
- **code_match**: A pattern matching engine using metavariables and a DP algorithm for structural search across different programming languages.

For details, see [Structural Code Analysis (code_ast and code_match)](#4.5).

## System Integration Maps

The following diagrams illustrate how advanced concepts bridge high-level Python logic and the underlying engine execution.

### Target State Reconciliation Lifecycle
This diagram shows how `TargetHandler` and `TargetActionSink` interact with the core reconciliation engine.

```mermaid
flowchart TD
    subgraph Python_Logic["Python Connector Implementation"]
        TH["TargetHandler"]
        TAS["TargetActionSink"]
        TR["TrackingRecord"]
    end

    subgraph Core_Engine["Reconciliation Engine"]
        Desired["Desired State"]
        PrevRecs["prev_possible_records"]
        RecFn["reconcile()"]
    end

    Desired --> RecFn
    PrevRecs --> RecFn
    RecFn -- "invokes" --> TH
    TH -- "returns" --> TRO["TargetReconcileOutput"]
    TRO -- "contains Action" --> TAS
    TAS -- "executes I/O" --> External["External System"]
    TRO -- "updates" --> TR
```
**Sources**: [docs/src/content/docs/advanced_topics/custom_target_connector.mdx:27-165](), [dev/agent-skills/target-connector/SKILL.md:16-110]()

### Memoization and Fingerprinting Flow
This diagram maps the Python-level memoization customization to the engine's change detection logic.

```mermaid
flowchart LR
    subgraph Object_Space["Python Object Space"]
        Obj["User Object"]
        KeyFn["__coco_memo_key__"]
        StateFn["__coco_memo_state__"]
    end

    subgraph Fingerprint_Logic["Memoization Engine"]
        MF["memo_fingerprint()"]
        SFE["State Validation"]
        Outcome["MemoStateOutcome"]
    end

    subgraph Storage["Internal Storage (LMDB)"]
        PrevState["Stored prev_state"]
    end

    Obj --> KeyFn
    KeyFn --> MF
    MF --> SFE
    SFE -- "calls with" --> PrevState
    SFE --> StateFn
    StateFn --> Outcome
    Outcome -- "memo_valid?" --> Decision{"Reuse Cache?"}
```
**Sources**: [docs/src/content/docs/advanced_topics/memoization_keys.mdx:8-130](), [python/cocoindex/_internal/typing.py:71-92]()

---

