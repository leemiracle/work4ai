<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 2 Core Concepts · fetched 2026-11-28 -->

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/common.py](mergekit/common.py)
- [mergekit/config.py](mergekit/config.py)
- [mergekit/graph.py](mergekit/graph.py)
- [mergekit/merge_methods/base.py](mergekit/merge_methods/base.py)

</details>



This page covers the foundational building blocks of MergeKit: the **configuration system**, **model references**, and the **task execution framework**. Together these three subsystems translate a user-supplied YAML merge configuration into a merged model on disk.

Detailed documentation for each subsystem is in the child pages:

| Child Page | Subsystem | Key Symbols |
|---|---|---|
| [Configuration System](#2.1) | YAML parsing and parameter evaluation | `MergeConfiguration`, `ConfigReader`, `ParameterSetting` |
| [ModelReference and Architecture](#2.2) | Model loading, LoRA merging, architecture info | `ModelReference`, `ModelPath`, `WeightInfo` |
| [Task Execution Framework](#2.3) | DAG scheduling and device management | `Task`, `Executor`, `TaskUniverse` |

## System Architecture Overview

MergeKit processes a YAML configuration through a layered pipeline. The central orchestration point is `run_merge()` in `mergekit/merge.py`, which coordinates configuration parsing, planning, DAG execution, and tensor IO.

**Layer map — module-level view**

```mermaid
flowchart TD
    subgraph "User Input"
        YAML["YAML config file"]
        OPT["MergeOptions"]
    end

    subgraph "mergekit/config.py"
        MC["MergeConfiguration"]
        CR["ConfigReader"]
    end

    subgraph "mergekit/common.py"
        MRef["ModelReference"]
        MPath["ModelPath"]
    end

    subgraph "mergekit/plan.py"
        MP["MergePlanner\n.plan_to_disk()"]
    end

    subgraph "mergekit/merge_methods/"
        MM["MergeMethod (ABC)\n.make_task()"]
    end

    subgraph "mergekit/graph.py"
        EX["Executor\n.run()"]
        T["Task (ABC)"]
        TU["TaskUniverse"]
    end

    subgraph "mergekit/io/"
        LC["LoaderCache"]
        LTL["LazyTensorLoader"]
        TW["TensorWriter"]
    end

    YAML --> MC
    OPT --> MC
    MC --> MRef
    MPath --> MRef
    MC --> MP
    MRef --> MP
    MP --> MM
    MM --> T
    T --> TU
    TU --> EX
    EX --> LC
    LC --> LTL
    EX --> TW
    CR --> MC
```

| Layer | Primary Module | Role |
|---|---|---|
| Configuration | `mergekit/config.py` | Parses YAML into `MergeConfiguration`; evaluates per-tensor parameters via `ConfigReader` |
| Model References | `mergekit/common.py` | Identifies and loads model files via `ModelReference` / `ModelPath` |
| Planning | `mergekit/plan.py` | Translates `MergeConfiguration` into a list of `Task` handles |
| Execution | `mergekit/graph.py` | Runs the `Task` DAG via `Executor`; manages device placement and memory |
| IO | `mergekit/io/` | Loads tensors lazily via `LazyTensorLoader`; writes sharded output via `TensorWriter` |

Sources: [mergekit/merge.py:30-88](), [mergekit/config.py:85-150]()

## Model References

Models in MergeKit are represented by the `ModelReference` class, which abstracts the details of loading and accessing models from various sources. It handles both local paths and Hugging Face Hub identifiers.

**`ModelReference` and `ModelPath` class structure**

```mermaid
classDiagram
    class ModelPath {
        +path: str
        +revision: Optional~str~
        +_unique_id() str
        +__str__() str
    }

    class ModelReference {
        +model: ModelPath
        +lora: Optional~ModelPath~
        +override_architecture: Optional~str~
        +merged(cache_dir, trust_remote_code, lora_merge_dtype) ModelReference
        +config(trust_remote_code) PretrainedConfig
        +local_path(cache_dir) str
        +tensor_index(cache_dir) ShardedTensorIndex
        +lazy_loader(cache_dir, lazy_unpickle) LazyTensorLoader
        +parse(value) ModelReference
    }

    ModelReference --> ModelPath : "model"
    ModelReference --> ModelPath : "lora (optional)"
```

A `ModelReference` encapsulates:
- A `ModelPath` containing a local directory or HuggingFace Hub ID, with an optional revision (e.g. `mistralai/Mistral-7B-v0.1@v0.1`) [mergekit/common.py:61-90]()
- An optional LoRA adapter path (separated by `+` in string form: `base_model+lora_path`) [mergekit/common.py:97-97]()
- Logic for merging LoRAs on-the-fly via PEFT before tensor access using the `merged()` method [mergekit/common.py:100-140]()

For details, see [ModelReference and Architecture](#2.2).

Sources: [mergekit/common.py:61-225]()

## Merge Configuration

`MergeConfiguration` encapsulates all settings required for a merge. It is typically parsed from a YAML file and defines the merge method, input models, and specific layer slices.

Key features:
- **Input Definitions**: Supports three ways to define inputs: `models` (whole model merge), `slices` (layer-by-layer selection), or `modules` (fine-grained block selection) [mergekit/config.py:85-122]().
- **Parameter Evaluation**: Parameters like `weight` or `density` can be scalars, gradients (lists), or conditional (applying only to specific tensors) [mergekit/config.py:16-23]().
- **Resolution**: The `ConfigReader` resolves these parameters at runtime for specific tensors based on the current merge context [mergekit/config.py:152-210]().

For details, see [Configuration System](#2.1).

Sources: [mergekit/config.py:14-264]()

## Task Execution Framework

MergeKit uses a task-based Directed Acyclic Graph (DAG) execution system to efficiently manage the merging process. This approach enables dependency tracking and aggressive memory management by evicting tensors as soon as they are no longer needed.

**Key classes in `mergekit/graph.py`**

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +arguments() Dict~str, Task~
        +execute(**kwargs) ValueT
        +priority() int
        +uses_accelerator() bool
    }

    class TaskUniverse {
        +tasks: List~Task~
        +task_to_index: Dict~Task, int~
        +add_task(task, recursive) TaskHandle
    }

    class TaskHandle {
        +_universe: TaskUniverse
        +_index: int
        +task() Task
    }

    class Executor {
        +math_device: torch.device
        +storage_device: torch.device
        +universe: TaskUniverse
        +run(quiet) Iterator~Tuple~Task, Any~~
    }

    Task <|-- "LoadTensor"
    Task <|-- "GatherTensors"
    Task <|-- "SaveTensor"
    TaskUniverse "1" --> "*" Task : "manages"
    Executor --> TaskUniverse : "executes"
```

Key responsibilities:
- `Task` (ABC): The atomic unit of work (e.g., loading a tensor, performing a weighted sum) [mergekit/graph.py:23-37]().
- `TaskUniverse`: Deduplicates tasks and stores the dependency structure [mergekit/graph.py:126-153]().
- `Executor`: Schedules and runs tasks, handling movement between CPU (`storage_device`) and GPU (`math_device`) [mergekit/graph.py:388-410]().

For details, see [Task Execution Framework](#2.3).

Sources: [mergekit/graph.py:23-546]()

## Merge Planning and Execution

`MergePlanner` translates a `MergeConfiguration` into a list of `TaskHandle` targets. The execution flow coordinates architecture detection, IO setup, and graph execution.

**`run_merge()` execution flow**

```mermaid
sequenceDiagram
    participant Caller
    participant run_merge as "run_merge()\nmerge.py"
    participant plan as "MergePlanner\nplan.py"
    participant ex as "Executor\ngraph.py"
    participant io as "TensorWriter\nio/writer.py"

    Caller->>run_merge: "MergeConfiguration, MergeOptions"
    run_merge->>plan: "plan_to_disk(out_path)"
    plan-->>run_merge: "List[TaskHandle] targets"
    run_merge->>ex: "Executor(targets).run()"
    ex->>io: "SaveTensor tasks write to disk"
    ex-->>run_merge: "Complete"
    run_merge->>Caller: "Finalized Model"
```

Sources: [mergekit/merge.py:30-153](), [mergekit/graph.py:388-410]()

## Merge Methods

Merge methods define the algorithm for combining model weights. All methods implement the `MergeMethod` abstract base class [mergekit/merge_methods/base.py:44-70](). They produce a `Task` that the execution framework can run, typically involving matrix operations on input tensors.

Sources: [mergekit/merge_methods/base.py:44-70]()

## Tokenizer and IO Systems

- **Tokenizer Handling**: MergeKit can build a merged tokenizer (union of vocabularies) or use a specific model's tokenizer as a source [mergekit/config.py:93-96]().
- **IO System**: Tensors are loaded via `LazyTensorLoader` [mergekit/common.py:185-191]() and written using `TensorWriter`, which handles sharding and safe serialization.

For details on IO and tokenization, see [Internal Architecture](#5).

Sources: [mergekit/common.py:32-32](), [mergekit/config.py:140-143]()

---

