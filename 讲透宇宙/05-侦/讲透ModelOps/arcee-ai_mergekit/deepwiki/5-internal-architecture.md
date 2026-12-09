<!-- source: DeepWiki mcp.deepwiki.com · repo arcee-ai/mergekit · page 5 Internal Architecture · fetched 2026-11-28 -->

# Internal Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mergekit/merge.py](mergekit/merge.py)
- [mergekit/plan.py](mergekit/plan.py)

</details>



This page describes how MergeKit's internal subsystems assemble into the core merge pipeline. Each major subsystem has its own dedicated page:

| Subsystem | Page |
|---|---|
| IO System and TensorWriter | [IO System and TensorWriter](#5.1) |
| MergePlanner and Execution | [MergePlanner and Execution](#5.2) |
| Model Architecture Handling | [Model Architecture Handling](#5.3) |
| Tokenizer System | [Tokenizer System](#5.4) |
| Model Card Generation | [Model Card Generation](#5.5) |

For usage information, see [Core Concepts](#2). For details about specific merge methods, see [Merge Methods](#3).

## System Overview

MergeKit's architecture follows a layered design. The top-level entry point is `run_merge` in `mergekit/merge.py`, which orchestrates configuration handling, architecture detection, merge planning, task execution, and output finalization.

**Top-level pipeline components**

```mermaid
graph TB
    subgraph "Configuration Layer"
        MC["MergeConfiguration"]
        CR["ConfigReader"]
    end

    subgraph "Architecture Layer"
        AI["get_architecture_info()"]
        MAI["ModelArchitecture"]
    end

    subgraph "Planning Layer"
        MP["MergePlanner"]
        MM["MergeMethod"]
    end

    subgraph "Execution Layer"
        EX["Executor / MultiGPUExecutor"]
        TK["Task (graph.py)"]
    end

    subgraph "I/O Layer"
        LC["LoaderCache"]
        TW["TensorWriter"]
        LTL["LazyTensorLoader"]
    end

    subgraph "Output Layer"
        TOK["build_tokenizer()"]
        CARD["generate_card()"]
        CFG["cfg_out.save_pretrained()"]
    end

    MC --> CR
    CR --> MP
    MC --> AI
    AI --> MAI
    MAI --> MP
    MP --> MM
    MP --> EX
    EX --> TK
    TK --> LC
    TK --> TW
    LC --> LTL
    EX --> TOK
    EX --> CARD
    EX --> CFG
```

Sources: [mergekit/merge.py:30-156](), [mergekit/plan.py:37-381](), [mergekit/graph.py:26-106](), [mergekit/graph.py:107-309]()

## Package Structure

The codebase is organized into several Python packages under `mergekit/`:

| Package | Contents |
|---|---|
| `mergekit/` | Top-level: `merge.py`, `graph.py`, `plan.py`, `common.py`, `config.py`, `options.py` |
| `mergekit/io/` | `TensorWriter`, `LazyTensorLoader`, `ShardedTensorIndex`, IO task classes |
| `mergekit/merge_methods/` | `MergeMethod` base class and all method implementations |
| `mergekit/architecture/` | `ModelArchitecture`, `WeightInfo`, architecture detection |
| `mergekit/tokenizer/` | `build_tokenizer`, `TokenizerInfo`, `PermutedEmbeddings` |
| `mergekit/moe/` | MoE upcycling support |
| `mergekit/evo/` | Evolutionary optimization |
| `mergekit/scripts/` | CLI entrypoints |
| `mergekit/_data/architectures/` | JSON architecture definition files |
| `mergekit/_data/chat_templates/` | Jinja chat template files |

Sources: [pyproject.toml:54-68]()

## Core Components

### Configuration System

The configuration system defines what models to merge and how to merge them. The primary data structure is `MergeConfiguration`, which supports three specification formats:

| Format | Field | Use Case |
|---|---|---|
| Model list | `models` | Simple combination of whole models |
| Slice list | `slices` | Combining specific layer ranges from different models |
| Module map | `modules` | Complex merges with independently-configured modules |

`ConfigReader` resolves parameters at runtime, supporting hierarchical lookup across global, module, slice, and per-model scopes. Gradient parameters allow values to change progressively across layers.

See [Configuration System](#2.1) for full details.

**Configuration and model reference class relationships**

```mermaid
classDiagram
    class MergeConfiguration {
        +modules: Dict
        +slices: List
        +models: List
        +merge_method: str
        +base_model: ModelReference
        +dtype: str
        +tokenizer: TokenizerConfig
        +parameters: Dict
        +referenced_models()
        +to_yaml()
    }

    class ModelReference {
        +model: ModelPath
        +lora: ModelPath
        +override_architecture: str
        +merged()
        +config()
        +local_path()
        +tensor_index()
        +lazy_loader()
    }

    class ModelPath {
        +path: str
        +revision: str
    }

    MergeConfiguration --> ModelReference : "base_model"
    ModelReference --> ModelPath : "model"
    ModelReference --> ModelPath : "lora"
```

Sources: [mergekit/config.py:16-137](), [mergekit/common.py:61-220]()

### Model Architecture Handling

Architecture detection runs before planning. `get_architecture_info` in `mergekit/architecture/__init__.py` inspects each input model's `config.json` to identify its architecture and returns a `ModelArchitecture` object [mergekit/merge.py:42](). This drives which weight names are merged, how layers are numbered, and what the vocabulary-size config key is.

Architecture definitions are stored as JSON files under `mergekit/_data/architectures/`. See [Model Architecture Handling](#5.3) for full details.

### Merge Planning

`MergePlanner` (in `mergekit/plan.py`) translates a `MergeConfiguration` and a `ModelArchitecture` into a flat list of `Task` instances. It calls `plan_to_disk()` (writing to disk) or `plan_in_memory()` (returning tensors directly) [mergekit/plan.py:328-381]().

**MergePlanner internal call flow**

```mermaid
flowchart TB
    subgraph "MergePlanner (plan.py)"
        PTD["plan_to_disk()"]
        PIM["plan_in_memory()"]
        PM["plan_module()"]
        PS["plan_slice()"]
        PL["plan_layer()"]
        PT["plan_tensor()"]
        NC["normalize_config()"]
    end

    MC["MergeConfiguration"] --> PTD
    AI["ModelArchitecture"] --> PTD
    OPT["MergeOptions"] --> PTD
    PTD --> NC
    NC --> PM --> PS --> PL --> PT
    PT --> TL["List[Task]"]
```

`MergePlanner` is responsible for:
- Converting `models`, `slices`, and `modules` formats into a unified internal representation via `normalize_config()` [mergekit/plan.py:90-156]().
- Resolving which `WeightInfo` entries to include in output.
- Calling `MergeMethod.make_task()` for each tensor [mergekit/plan.py:228-232]().
- Setting up tokenizer tasks when `tokenizer_source` is set [mergekit/plan.py:61-74]().

See [MergePlanner and Execution](#5.2) for full details on `MergePlanner`, `LoaderCache`, and the IO task classes.

### Task Execution System

The task graph system in `mergekit/graph.py` provides the execution backbone. Tasks are pure, immutable models that declare their dependencies via `arguments()` and their computation via `execute()` [mergekit/graph.py:26-106]().

**Task class hierarchy and Executor**

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +arguments() Dict
        +execute(**kwargs) ValueT
        +priority() int
        +group_label() Optional[str]
        +uses_accelerator() bool
        +main_thread_only() bool
        +duplicate_per_gpu() bool
    }

    class LoadTensor {
        +arguments()
        +execute()
    }

    class GatherTensors {
        +arguments()
        +execute()
    }

    class SaveTensor {
        +arguments()
        +execute()
    }

    class TensorWriterTask {
        +arguments()
        +execute()
    }

    class FinalizeModel {
        +arguments()
        +execute()
    }

    class Executor {
        +math_device: device
        +storage_device: device
        +universe: TaskUniverse
        +schedule: ExecutionSchedule
        +run() Iterator
        +execute()
    }

    Task <|-- LoadTensor
    Task <|-- GatherTensors
    Task <|-- SaveTensor
    Task <|-- TensorWriterTask
    Task <|-- FinalizeModel
    Executor --> Task : "schedules and runs"
```

`Executor` builds a `TaskUniverse` from the target task list, builds an execution schedule, and then executes tasks in order — moving tensors between `storage_device` and `math_device` as needed, and evicting intermediate results once they are no longer referenced [mergekit/graph.py:107-309]().

`MultiGPUExecutor` (in `mergekit/multigpu_executor.py`) extends this pattern across multiple GPU workers [mergekit/merge.py:72-75]().

See [Task Execution Framework](#2.3) for a full description.

### Merge Methods Framework

All merge methods implement the `MergeMethod` abstract interface defined in `mergekit/merge_methods/base.py`. The interface's key method is `make_task()`, which returns a `Task` that performs the actual tensor computation.

Methods are registered in `REGISTERED_MERGE_METHODS` and selected by name from the YAML config's `merge_method` field [mergekit/plan.py:58](). See [Merge Methods](#3) for full documentation.

### IO System

The IO subsystem handles reading tensors from disk and writing merged tensors out. Key classes:

| Class | File | Role |
|---|---|---|
| `TensorWriter` | `mergekit/io/tensor_writer.py` | Sharded safetensors/pickle writing with optional async |
| `LazyTensorLoader` | `mergekit/io/` | On-demand tensor loading from sharded checkpoints |
| `ShardedTensorIndex` | `mergekit/io/` | Index of shard filenames to tensor names |
| `LoaderCache` | `mergekit/io/tasks.py` | Per-model `LazyTensorLoader` cache across tasks |

See [IO System and TensorWriter](#5.1) for full details.

## End-to-End Flow

The following sequence diagram traces a complete call to `run_merge` in `mergekit/merge.py`.

**`run_merge` end-to-end execution sequence**

```mermaid
sequenceDiagram
    participant User
    participant run_merge as "run_merge() [merge.py]"
    participant get_arch as "get_architecture_info()"
    participant LoaderCache as "LoaderCache [io/tasks.py]"
    participant MergePlanner as "MergePlanner [plan.py]"
    participant MergeMethod as "MergeMethod.make_task()"
    participant Executor as "Executor [graph.py]"
    participant TensorWriter as "TensorWriter [io/tensor_writer.py]"
    participant card as "generate_card() [card.py]"

    User->>run_merge: "MergeConfiguration, out_path, MergeOptions"
    run_merge->>get_arch: "merge_config, options"
    get_arch-->>run_merge: "ModelArchitecture"
    run_merge->>LoaderCache: "setup(options)"
    run_merge->>MergePlanner: "plan_to_disk(out_path)"
    MergePlanner->>MergeMethod: "make_task() per tensor"
    MergeMethod-->>MergePlanner: "Task instances"
    MergePlanner-->>run_merge: "List[Task] targets"
    run_merge->>Executor: "Executor(targets, math_device, storage_device)"
    loop "for each scheduled task"
        Executor->>LoaderCache: "get tensors via LoadTensor/GatherTensors"
        LoaderCache-->>Executor: "tensor data"
        Executor->>Executor: "execute merge task"
        Executor->>TensorWriter: "SaveTensor / FinalizeModel"
    end
    Executor-->>run_merge: "TokenizerInfo (if tokenizer task ran)"
    run_merge->>run_merge: "_update_config_vocab(), cfg_out.save_pretrained()"
    run_merge->>card: "generate_card(config, yaml, name)"
    card-->>run_merge: "README.md content"
    run_merge->>run_merge: "save tokenizer"
    run_merge-->>User: "merged model on disk"
```

Sources: [mergekit/merge.py:30-156]()

## Key Design Patterns

MergeKit employs several design patterns that ensure the system is maintainable, extensible, and efficient:

1. **Dependency Injection**: Components receive their dependencies explicitly, making them easier to test and reuse.

2. **Task-based Parallelism**: The task abstraction allows for efficient execution with explicit dependencies [mergekit/graph.py:26-106]().

3. **Memory Management**: The executor handles memory efficiently by freeing tensors when they're no longer needed [mergekit/graph.py:263-267]().

4. **Extensible Merge Methods**: New merge methods can be easily added by implementing the `MergeMethod` interface.

5. **Configuration Layers**: Parameters can be specified at multiple levels (global, module, slice, tensor) with inheritance [mergekit/plan.py:182-208]().

6. **Lazy Loading**: Tensors are loaded only when needed to minimize memory usage [mergekit/merge.py:44-61]().

Sources: [mergekit/graph.py:107-309](), [mergekit/plan.py:182-208]()

## Tokenizer System

MergeKit includes a sophisticated tokenizer merging system that allows for combining vocabularies and approximating embeddings for new tokens.

```mermaid
flowchart TB
    subgraph "Token Surgery"
        TS["mergekit-tokensurgeon"]
        LD["load_tokenizer()"]
        GE["get_embeddings()"]
    end

    subgraph "Regular Merge Flow"
        BTK["BuildTokenizer"]
        PE["PermutedEmbeddings"]
    end

    subgraph "Tokenizer Config"
        TC["TokenizerConfig"]
        TKS["tokens"]
        SRC["source"]
    end

    TS --> LD
    LD --> GE
    
    TC --> BTK
    TKS --> PE
    SRC --> BTK
    
    BTK --> PE
```

Key functionality:

1. **Token Surgery**: Specialized tool to replace a model's tokenizer with minimal embedding disruption.
2. **Vocabulary Union**: Option to combine vocabularies from multiple models [mergekit/plan.py:61-74]().
3. **Embedding Approximation**: Uses techniques like `PermutedEmbeddings` to align vocabularies [mergekit/plan.py:34]().
4. **Chat Template Management**: Handles copying and setting of chat templates, including auto-selection [mergekit/merge.py:155-199]().

Sources: [mergekit/merge.py:155-199](), [mergekit/plan.py:61-74]()

## Summary

MergeKit's internal architecture is designed to be flexible, extensible, and memory-efficient. The modular design allows for easy implementation of new merge methods, while the task-based execution system ensures efficient processing of potentially large models. The configuration system provides a convenient way to specify complex merge operations, and the planning system translates these specifications into concrete execution plans.

---

