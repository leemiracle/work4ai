<!-- source: DeepWiki mcp.deepwiki.com · repo neuml/txtai · page 6 Workflow System · fetched 2026-11-19 -->

# Workflow System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/images.py](examples/images.py)
- [examples/similarity.py](examples/similarity.py)
- [examples/wiki.py](examples/wiki.py)
- [examples/workflows.py](examples/workflows.py)
- [src/python/txtai/workflow/__init__.py](src/python/txtai/workflow/__init__.py)
- [src/python/txtai/workflow/base.py](src/python/txtai/workflow/base.py)
- [src/python/txtai/workflow/task/__init__.py](src/python/txtai/workflow/task/__init__.py)
- [src/python/txtai/workflow/task/base.py](src/python/txtai/workflow/task/base.py)
- [src/python/txtai/workflow/task/image.py](src/python/txtai/workflow/task/image.py)
- [src/python/txtai/workflow/task/retrieve.py](src/python/txtai/workflow/task/retrieve.py)
- [src/python/txtai/workflow/task/service.py](src/python/txtai/workflow/task/service.py)
- [src/python/txtai/workflow/task/template.py](src/python/txtai/workflow/task/template.py)
- [test/python/testworkflow.py](test/python/testworkflow.py)

</details>



The Workflow System provides a generator-based, streaming architecture for orchestrating batch data processing tasks. Workflows chain together callable actions (such as pipelines) to transform data efficiently, processing large volumes in configurable batches with support for sequential, multi-threaded, or multi-process execution.

For information about individual pipeline components used within workflows, see [Pipeline Framework](#5). For autonomous task orchestration with planning capabilities, see [Agent System](#7).

---

## Overview

The Workflow System enables deterministic data processing pipelines through a task-oriented architecture. Workflows are callable objects that accept an iterable of input elements and yield transformed output elements through a generator pattern.

Key characteristics:

| Feature | Description |
|---------|-------------|
| **Streaming execution** | Generator-based processing handles datasets larger than memory |
| **Batch processing** | Configurable batch sizes optimize throughput |
| **Concurrency support** | Thread-based (I/O-bound) and process-based (CPU-bound) execution |
| **Task composition** | Chain multiple actions with flexible merge strategies |
| **Scheduling** | Cron-based execution for periodic workflows |
| **YAML configuration** | Define workflows declaratively |

Sources: [src/python/txtai/workflow/base.py:25-77](), [src/python/txtai/workflow/task/base.py:16-33]()

---

## Workflow Engine Architecture

The Workflow Engine manages the lifecycle of data transformation. It coordinates how data is sliced into batches, how tasks are initialized, and how concurrent execution is handled via the `Execute` manager.

For details, see [Workflow Engine](#6.1).

### Engine Components and Code Entities

```mermaid
graph TB
    subgraph "Workflow Engine [base.py]"
        WF["Workflow Class"]
        WF_Init["__init__(tasks, batch, workers)"]
        WF_Call["__call__(elements)"]
        WF_Process["process(batch, executor)"]
        WF_Chunk["chunk(elements)"]
        
        WF --> WF_Init
        WF --> WF_Call
        WF_Call --> WF_Chunk
        WF_Call --> WF_Process
    end
    
    subgraph "Concurrency Manager [execute.py]"
        EX["Execute Class"]
        EX_Run["run(method, function, args)"]
        TP["ThreadPool"]
        PP["Pool (multiprocessing)"]
        
        EX --> EX_Run
        EX_Run --> TP
        EX_Run --> PP
    end
    
    subgraph "Task Entities [task/base.py]"
        T["Task Class"]
        T_Call["__call__(elements, executor)"]
        T_Exec["execute(elements, executor)"]
        
        T --> T_Call
        T_Call --> T_Exec
    end
    
    WF_Process --> T_Call
    T_Exec -- "if concurrency set" --> EX_Run
```

**Workflow Engine: Generator-based streaming with batch processing and concurrent execution**

The `Workflow` class [src/python/txtai/workflow/base.py:25-77]() orchestrates task execution. It uses a `chunk` method [src/python/txtai/workflow/base.py:125-154]() to handle both fixed-size collections and dynamically-generated iterators. Concurrent execution is delegated to the `Execute` class [src/python/txtai/workflow/base.py:64-64](), which provides thread-based and process-based pools [src/python/txtai/workflow/execute.py:10-39]().

Sources: [src/python/txtai/workflow/base.py:25-185](), [src/python/txtai/workflow/execute.py:1-100]()

---

## Task System

The Task System defines the individual units of work within a workflow. Each task wraps one or more actions and provides logic for filtering, unpacking data from tuples, and merging results from multiple actions.

For details, see [Task Types](#6.2).

### Task Hierarchy and Code Entities

```mermaid
graph LR
    subgraph "Base Logic [task/base.py]"
        BT["Task"]
    end

    subgraph "Content & Files"
        FT["FileTask [file.py]"]
        IT["ImageTask [image.py]"]
        RT["RetrieveTask [retrieve.py]"]
        UT["UrlTask [url.py]"]
    end

    subgraph "Logic & Templates"
        TT["TemplateTask [template.py]"]
        RAGT["RagTask [template.py]"]
        WT["WorkflowTask [workflow.py]"]
    end

    subgraph "Integration"
        ST["ServiceTask [service.py]"]
        ET["ExportTask [export.py]"]
    end

    BT --> FT
    BT --> UT
    BT --> TT
    BT --> ST
    BT --> ET
    BT --> WT
    
    FT --> IT
    UT --> RT
    TT --> RAGT
```

**Task Architecture: Specialized tasks extending the base Task class**

The `Task` base class [src/python/txtai/workflow/task/base.py:16-491]() handles the core `__call__` logic. Specialized implementations like `FileTask` [src/python/txtai/workflow/task/file.py:1-37]() and `TemplateTask` [src/python/txtai/workflow/task/template.py:11-97]() override `prepare` or `accept` to handle specific data types. `ServiceTask` [src/python/txtai/workflow/task/service.py:17-103]() enables external integration via HTTP.

Sources: [src/python/txtai/workflow/task/__init__.py:1-19](), [src/python/txtai/workflow/task/base.py:16-74]()

---

## Execution and Scheduling

Workflows support complex execution patterns, including result merging (hstack, vstack, concat) and one-to-many data expansions (e.g., segmenting a document into multiple sentences). Additionally, workflows can be scheduled for periodic execution using cron expressions.

For details, see [Execution and Scheduling](#6.3).

### Key Execution Concepts

| Concept | Implementation | Description |
|-----------|------|-------------|
| **Merge Strategies** | `hstack`, `vstack`, `concat` | Controls how outputs from multiple actions are joined [src/python/txtai/workflow/task/base.py:336-472]() |
| **One-to-Many** | `OneToMany` class | Allows a single input to expand into multiple outputs (e.g. segmentation) [src/python/txtai/workflow/task/base.py:474-491]() |
| **Scheduling** | `schedule()` method | Uses `croniter` to run workflows at specific intervals [src/python/txtai/workflow/base.py:78-113]() |
| **Concurrency** | `thread`, `process` | Managed by the `Execute` instance passed to tasks [src/python/txtai/workflow/base.py:64-73]() |

**Scheduling Implementation**:
The `schedule` method [src/python/txtai/workflow/base.py:78-113]() runs a loop that calculates the next execution time using `croniter` [src/python/txtai/workflow/base.py:97-99](), sleeps until that time, and then executes the workflow generator [src/python/txtai/workflow/base.py:104-105]().

Sources: [src/python/txtai/workflow/base.py:78-113](), [src/python/txtai/workflow/task/base.py:336-491](), [test/python/testworkflow.py:142-159]()

---

