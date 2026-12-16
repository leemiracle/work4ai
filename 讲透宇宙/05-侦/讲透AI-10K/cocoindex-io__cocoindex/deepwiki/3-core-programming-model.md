<!-- source: DeepWiki mcp.deepwiki.com · repo cocoindex-io/cocoindex · page 3 Core Programming Model · fetched 2026-11-19 -->

# Core Programming Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/advanced_topics/internal_storage.mdx](docs/src/content/docs/advanced_topics/internal_storage.mdx)
- [docs/src/content/docs/cli_commands.mdx](docs/src/content/docs/cli_commands.mdx)
- [docs/src/content/docs/faq.mdx](docs/src/content/docs/faq.mdx)
- [docs/src/content/docs/ops/sentence_transformers.mdx](docs/src/content/docs/ops/sentence_transformers.mdx)
- [docs/src/content/docs/programming_guide/app.mdx](docs/src/content/docs/programming_guide/app.mdx)
- [docs/src/content/docs/programming_guide/processing_component.mdx](docs/src/content/docs/programming_guide/processing_component.mdx)
- [python/cocoindex/_internal/api.py](python/cocoindex/_internal/api.py)
- [python/cocoindex/_internal/app.py](python/cocoindex/_internal/app.py)
- [python/cocoindex/_internal/core.pyi](python/cocoindex/_internal/core.pyi)
- [python/cocoindex/_internal/function.py](python/cocoindex/_internal/function.py)
- [python/cocoindex/_internal/setting.py](python/cocoindex/_internal/setting.py)
- [python/tests/core/test_target_sink_failure_isolation.py](python/tests/core/test_target_sink_failure_isolation.py)
- [rust/core/src/engine/function.rs](rust/core/src/engine/function.rs)
- [rust/py/src/context.rs](rust/py/src/context.rs)
- [rust/py/src/function.rs](rust/py/src/function.rs)
- [rust/py/src/lib.rs](rust/py/src/lib.rs)

</details>



The CocoIndex programming model is designed for incremental, stateful data processing in AI applications. It centers around a declarative approach where users define a desired target state as a function of source data, allowing the framework to compute the minimal set of actions (creates, updates, deletes) required to reach that state. This page provides a high-level overview of the core architectural abstractions that power pipelines: Apps, processing components, functions, context, target states, and live components.

For deep technical details, see the child pages linked under each section below.

---

## 3.1. App and Processing Components

An `App` is the top-level runnable unit in CocoIndex, binding a main entry-point function to an execution configuration, lifespan setup, and internal LMDB storage [python/cocoindex/_internal/app.py:184-214](). Within an App, work is structured into **Processing Components**, which form a hierarchical tree identified by stable paths (`StablePath`) [python/cocoindex/_internal/stable_path.py:54-59](). 

Mounting APIs such as `mount()`, `use_mount()`, `mount_each()`, and `mount_target()` define how components instantiate and communicate. Choosing between `mount()` (independent execution, live-refreshable) and `use_mount()` (consumes return values, coupled execution) determines execution granularity and isolation tradeoffs [python/cocoindex/_internal/api.py:180-238]().

For detailed documentation, see the child page [App and Processing Components](#3.1).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Pipeline["Top-Level Pipeline"]
        FileItem["Per-File Item Processor"]
        TargetSync["External Target Sink"]
    end

    subgraph "Code Entity Space"
        AppClass["App (python/cocoindex/_internal/app.py)"]
        MountAPI["mount / use_mount (python/cocoindex/_internal/api.py)"]
        ProcComp["ComponentProcessor (python/cocoindex/_internal/core.pyi)"]
    end

    Pipeline -->|"instantiates"| AppClass
    AppClass -->|"invokes root"| ProcComp
    FileItem -->|"declares via"| MountAPI
    MountAPI -->|"schedules"| ProcComp
```
**Diagram: Bridging Pipeline Abstractions to App and Component Code Entities**

**Sources:** [python/cocoindex/_internal/app.py:184-214](), [python/cocoindex/_internal/api.py:180-238](), [python/cocoindex/_internal/core.pyi:54-95]()

---

## 3.2. Functions, Memoization, and Change Detection

Transformation logic is encapsulated using the `@coco.fn` decorator [python/cocoindex/_internal/function.py:52](). CocoIndex instruments these functions to provide automatic change detection and caching:
- **Logic Fingerprinting**: AST analysis detects modifications to function code [python/cocoindex/_internal/function.py:3-11]().
- **Input Tracking**: Arguments are hashed to determine whether re-execution is necessary [python/cocoindex/_internal/function.py:52-57]().
- **Memoization**: When `memo=True` is enabled, outputs are cached in internal LMDB storage, skipping execution when inputs, logic, and context are unchanged [python/cocoindex/_internal/function.py:188-210]().

Additional features include logic propagation to callers, batching decorators, GPU runner integration, and safe serialization for memoized returns.

For detailed documentation, see the child page [Functions, Memoization, and Change Detection](#3.2).

**Sources:** [python/cocoindex/_internal/function.py:3-11](), [python/cocoindex/_internal/function.py:52-57](), [python/cocoindex/_internal/function.py:188-210]()

---

## 3.3. Context and Resource Sharing

Processing components often require shared resources such as database connection pools, LLM client instances, rate limiters, or global configuration objects. CocoIndex provides a type-safe dependency injection mechanism via `ContextKey`, `builder.provide()`, and `use_context()` [python/cocoindex/_internal/api.py:80-128]().

Change detection is automatically enforced on context values, ensuring that components depending on modified configuration or shared resources invalidate their cache and re-execute accordingly.

For detailed documentation, see the child page [Context and Resource Sharing](#3.3).

**Sources:** [python/cocoindex/_internal/api.py:80-128](), [python/cocoindex/_internal/component_ctx.py:123-128]()

---

## 3.4. Target States and Connectors

CocoIndex decouples transformation logic from data persistence by treating outputs as declarative **Target States**. Connectors implement abstractions like `DirTarget`, `TableTarget`, and `CollectionTarget` using `declare_row()` and `declare_file()` APIs [python/cocoindex/_internal/api.py:57-90]().

The engine handles ownership transfer and computes minimal create/update/delete sync actions during reconciliation, ensuring external stores remain synchronized with minimal overhead.

For detailed documentation, see the child page [Target States and Connectors](#3.4).

```mermaid
graph LR
    subgraph "Natural Language Space"
        SourceData["Source Entities"]
        TransformLogic["Transformation & Embedding"]
        ExternalStorage["External Database / Vector Store"]
    end

    subgraph "Code Entity Space"
        FnDecorator["@coco.fn (python/cocoindex/_internal/function.py)"]
        TargetStateAPI["declare_target_state (python/cocoindex/_internal/target_state.py)"]
        TargetHandlerImpl["TargetHandler (python/cocoindex/_internal/target_state.py)"]
    end

    SourceData --> FnDecorator
    FnDecorator --> TargetStateAPI
    TargetStateAPI --> TargetHandlerImpl
    TargetHandlerImpl --> ExternalStorage
```
**Diagram: Mapping Source Data and Targets to Code Entities**

**Sources:** [python/cocoindex/_internal/api.py:57-90](), [python/cocoindex/_internal/function.py:52-57]()

---

## 3.5. Live Mode and Live Components

By setting `live=True` on an app or streaming source, CocoIndex transitions from batch execution to continuous incremental processing [python/cocoindex/_internal/app.py:63-64](). 

Live components adhere to the `LiveComponent` protocol, interacting with runtime operators (`LiveComponentOperator`) and streaming feeds (`LiveMapFeed`, `LiveMapView`) to react immediately to downstream updates from streaming sources like Kafka or file watchers.

For detailed documentation, see the child page [Live Mode and Live Components](#3.5).

**Sources:** [python/cocoindex/_internal/api.py:63-73](), [python/cocoindex/_internal/app.py:63-64]()

---

