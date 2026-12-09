<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 3 Core Architecture · fetched 2026-11-28 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [docs/developer-tutorials/add-modifier.md](docs/developer-tutorials/add-modifier.md)
- [src/llmcompressor/core/__init__.py](src/llmcompressor/core/__init__.py)
- [src/llmcompressor/core/events/event.py](src/llmcompressor/core/events/event.py)
- [src/llmcompressor/core/lifecycle.py](src/llmcompressor/core/lifecycle.py)
- [src/llmcompressor/core/session.py](src/llmcompressor/core/session.py)
- [src/llmcompressor/core/session_functions.py](src/llmcompressor/core/session_functions.py)
- [src/llmcompressor/pytorch/__init__.py](src/llmcompressor/pytorch/__init__.py)
- [src/llmcompressor/pytorch/utils/__init__.py](src/llmcompressor/pytorch/utils/__init__.py)
- [src/llmcompressor/pytorch/utils/helpers.py](src/llmcompressor/pytorch/utils/helpers.py)
- [src/llmcompressor/recipe/__init__.py](src/llmcompressor/recipe/__init__.py)
- [src/llmcompressor/recipe/recipe.py](src/llmcompressor/recipe/recipe.py)
- [src/llmcompressor/utils/pytorch/module.py](src/llmcompressor/utils/pytorch/module.py)
- [tests/llmcompressor/core/test_session_functions.py](tests/llmcompressor/core/test_session_functions.py)
- [tests/llmcompressor/recipe/test_recipe.py](tests/llmcompressor/recipe/test_recipe.py)

</details>



## Purpose and Scope

This document provides an architectural overview of `llm-compressor`'s core compression engine, explaining how the major subsystems work together to orchestrate model compression. It covers the fundamental components, design patterns, and data flows that enable calibration-based compression algorithms like GPTQ, AWQ, and SmoothQuant.

For specific implementation details:
- Compression session lifecycle and state management: see [Compression Session & State Management](#3.1)
- Modifier base classes, lifecycle hooks, and registration: see [Modifier System](#3.2)
- Observer framework and scale/zero-point computation: see [Calibration & Observer System](#3.3)
- Pipeline selection and execution patterns: see [Pipeline Processing Strategies](#3.4)
- Sequential tracing and memory optimization: see [Sequential Tracing & Subgraph Execution](#3.5)

For complete end-to-end workflows: see [Compression Workflows](#5)

Sources:
- [src/llmcompressor/core/session.py:43-213]()
- [src/llmcompressor/core/lifecycle.py:20-230]()
- [src/llmcompressor/recipe/recipe.py:28-292]()

---

## Architectural Overview

The `llm-compressor` architecture follows a plugin-based design where **modifiers** define compression algorithms, **pipelines** orchestrate data flow, and a **session** manages the overall lifecycle. The system decouples algorithm specification from execution strategy, enabling flexible composition of multiple compression techniques via **recipes**.

### Core Component Diagram

```mermaid
graph TB
    subgraph "Entry Points"
        ONESHOT["oneshot()"]
        MODEL_FREE["model_free_ptq()"]
    end
    
    subgraph "Session Management"
        SESSION["CompressionSession\nsrc/llmcompressor/core/session.py"]
        LIFECYCLE["CompressionLifecycle\nsrc/llmcompressor/core/lifecycle.py"]
        STATE["State\nsrc/llmcompressor/core/state.py"]
        CALLBACKS["LifecycleCallbacks\nsrc/llmcompressor/core/session_functions.py"]
    end
    
    subgraph "Modifier Framework"
        MODIFIER_BASE["Modifier\nsrc/llmcompressor/modifiers/modifier.py"]
    end
    
    subgraph "Recipe System"
        RECIPE["Recipe\nsrc/llmcompressor/recipe/recipe.py"]
    end
    
    subgraph "Pipeline System"
        PIPELINE_BASE["CalibrationPipeline"]
        BASIC["BasicPipeline"]
        SEQUENTIAL["SequentialPipeline"]
    end
    
    ONESHOT --> CALLBACKS
    MODEL_FREE --> CALLBACKS
    CALLBACKS --> SESSION
    SESSION --> LIFECYCLE
    LIFECYCLE --> STATE
    LIFECYCLE --> RECIPE
    RECIPE --> MODIFIER_BASE
    
    SESSION --> PIPELINE_BASE
    PIPELINE_BASE --> BASIC
    PIPELINE_BASE --> SEQUENTIAL
```

Sources:
- [src/llmcompressor/core/session.py:43-50]()
- [src/llmcompressor/core/lifecycle.py:21-35]()
- [src/llmcompressor/core/state.py:74-108]()
- [src/llmcompressor/recipe/recipe.py:27-42]()
- [src/llmcompressor/core/session_functions.py:71-178]()

---

## Core Components

### Compression Session & State

The `CompressionSession` [src/llmcompressor/core/session.py:43-50]() is the primary manager for compression workflows. It is typically accessed via the `active_session()` singleton [src/llmcompressor/core/session_functions.py:55-60](). It encapsulates the `CompressionLifecycle` [src/llmcompressor/core/lifecycle.py:21-35](), which tracks the progression of the compression process and validates event ordering [src/llmcompressor/core/lifecycle.py:41-49]().

The `State` class acts as the central data repository, holding references to the `model`, `teacher_model`, and `optimizer` [src/llmcompressor/core/session.py:103-128](). It also contains data management structures for calibration [src/llmcompressor/core/session.py:111-112]().

For details, see [Compression Session & State Management](#3.1).

Sources:
- [src/llmcompressor/core/session.py:43-146]()
- [src/llmcompressor/core/lifecycle.py:20-50]()
- [src/llmcompressor/core/session_functions.py:55-60]()

### Modifier System

Modifiers are the functional units that implement specific compression logic. They inherit from the `Modifier` base class and use lifecycle hooks like `on_initialize`, `on_start`, `on_update`, and `on_finalize` to execute logic at specific events [docs/developer-tutorials/add-modifier.md:24-118]().

Modifiers are registered and instantiated via recipes and factory patterns [src/llmcompressor/recipe/recipe.py:169-181]().

For details, see [Modifier System](#3.2).

Sources:
- [docs/developer-tutorials/add-modifier.md:24-118]()
- [src/llmcompressor/recipe/recipe.py:169-181]()

### Calibration & Pipeline System

Pipelines orchestrate how data is fed through the model to trigger modifier logic. The library supports standard forward passes via `BasicPipeline` and more advanced topological processing via `SequentialPipeline`.

During execution, modifiers use the observer system to collect statistics. These are triggered by events such as `CALIBRATION_START`, `CALIBRATION_END`, or `SEQUENTIAL_EPOCH_END` invoked via `LifecycleCallbacks` [src/llmcompressor/core/session_functions.py:147-175](). For example, `sequential_epoch_end` is specifically designed for sequential layer calibration [src/llmcompressor/core/session_functions.py:157-165]().

For details, see [Calibration & Observer System](#3.3) and [Pipeline Processing Strategies](#3.4).

Sources:
- [src/llmcompressor/core/session_functions.py:147-175]()

---

## Execution Flow

### Modifier Lifecycle State Machine

Modifiers transition through states driven by `CompressionLifecycle`. The lifecycle enforces a strict event order to ensure consistency across different compression algorithms [src/llmcompressor/core/lifecycle.py:41-49]().

```mermaid
stateDiagram-v2
    [*] --> INITIALIZED: "initialize()"
    INITIALIZED --> STARTED: "on_start()"
    STARTED --> UPDATING: "update_event()"
    UPDATING --> ENDED: "on_end()"
    ENDED --> FINALIZED: "finalize()"
    FINALIZED --> [*]
    
    note right of INITIALIZED
        Modifier.initialize()
        State update via state.update()
    end note
    
    note right of UPDATING
        Calibration data collection
        via EventType.CALIBRATION_START
        or SEQUENTIAL_EPOCH_END
    end note
    
    note right of FINALIZED
        Modifier.finalize()
        Cleanup of hooks/buffers
    end note
```

Sources:
- [src/llmcompressor/core/lifecycle.py:73-115]()
- [src/llmcompressor/core/lifecycle.py:151-196]()

---

## Recipe Orchestration

Recipes define the sequence and configuration of modifiers. The `Recipe` class [src/llmcompressor/recipe/recipe.py:28-42]() parses instructions and organizes modifiers into stages. `CompressionLifecycle` uses these recipes to initialize the session [src/llmcompressor/core/lifecycle.py:93-101](). 

Recipes can be created from YAML/JSON strings, local files, or directly from `Modifier` instances [src/llmcompressor/recipe/recipe.py:88-124](). The system ensures that all modifier entries are instantiated as `Modifier` objects during parsing [src/llmcompressor/recipe/recipe.py:169-181]().

Sources:
- [src/llmcompressor/core/lifecycle.py:93-115]()
- [src/llmcompressor/recipe/recipe.py:28-42]()
- [src/llmcompressor/recipe/recipe.py:88-165]()

---

## Distributed Calibration

In distributed environments, `llm-compressor` ensures consistency across ranks using the underlying `State` and hardware metadata structures. Lifecycle events and modifiers use this information to synchronize statistics and parameters across distributed workers during session execution.

Sources:
- [src/llmcompressor/core/lifecycle.py:88-115]()
- [src/llmcompressor/core/session.py:121-138]()

---

