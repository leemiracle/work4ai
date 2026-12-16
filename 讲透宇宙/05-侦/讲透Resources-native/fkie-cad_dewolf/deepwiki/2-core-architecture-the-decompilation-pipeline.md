<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 2 Core Architecture: The Decompilation Pipeline · fetched 2026-11-16 -->

# Core Architecture: The Decompilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/controlflowanalysis/readability_based_refinement.py](decompiler/pipeline/controlflowanalysis/readability_based_refinement.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [decompiler/util/default.json](decompiler/util/default.json)
- [tests/pipeline/controlflowanalysis/test_readability_based_refinement.py](tests/pipeline/controlflowanalysis/test_readability_based_refinement.py)

</details>



The `dewolf` decompilation pipeline is a multi-stage transformation engine that converts low-level lifted IR into structured C source code. The architecture is centered around a linear execution model where a `DecompilerTask` container is passed through a sequence of `PipelineStage` implementations.

## High-Level Pipeline Flow

The transformation process follows a structured sequence from binary ingestion to code emission. The pipeline is orchestrated by the `DecompilerPipeline` class [decompiler/pipeline/pipeline.py:47-48](), which manages four distinct categories of stages.

```mermaid
graph TD
    subgraph "Frontend"
        A["BinaryninjaFrontend"]
    end

    subgraph "DecompilerPipeline"
        B["PREPROCESSING_STAGES"]
        C["CFG_STAGES (Optimizations)"]
        D["POSTPROCESSING_STAGES (Restructuring)"]
        E["AST_STAGES (Refinement)"]
    end

    subgraph "Backend"
        F["CodeGenerator"]
    end

    A -- "Lifts MLIL to CFG" --> B
    B --> C
    C -- "OutOfSsaTranslation" --> D
    D -- "PatternIndependentRestructuring" --> E
    E -- "AbstractSyntaxTree" --> F
    F -- "C Source" --> G["Output"]

    Sources["Sources: [decompiler/pipeline/pipeline.py:31-45](), [decompiler/backend/codegenerator.py:14-15]()"]
```

### 1. Frontend: Ingestion and Lifting
The `BinaryninjaFrontend` [decompiler/frontend/binaryninja/frontend.py:21-22]() is responsible for interfacing with the Binary Ninja API. It uses a `BinaryninjaParser` [decompiler/frontend/binaryninja/frontend.py:17]() to lift Medium Level IL (MLIL) SSA form into the `dewolf` internal Control Flow Graph (`CFG`) representation.
*   **For details, see [Frontend: Binary Ninja Lifting](#3).**

### 2. The DecompilerTask
All data related to a single function's decompilation is encapsulated in a `DecompilerTask` [decompiler/task.py:18-19](). This object serves as the shared state for all pipeline stages, containing:
*   `cfg`: The current Control Flow Graph [decompiler/task.py:25]().
*   `ast`: The Abstract Syntax Tree (populated during restructuring) [decompiler/task.py:26]().
*   `complex_types`: Metadata about structs, unions, and enums [decompiler/task.py:30]().
*   `options`: Configuration settings for the pipeline [decompiler/task.py:24]().

### 3. Pipeline Execution Engine
The `DecompilerPipeline` executes stages defined in `PREPROCESSING_STAGES`, `CFG_STAGES`, `POSTPROCESSING_STAGES`, and `AST_STAGES` [decompiler/pipeline/pipeline.py:58-73]().

| Category | Purpose | Key Components |
| :--- | :--- | :--- |
| **Preprocessing** | Normalize the graph after lifting. | `RemoveStackCanary`, `MemPhiConverter` [decompiler/pipeline/pipeline.py:31-42]() |
| **CFG Optimizations** | Dataflow and graph-level simplification. | `ExpressionPropagation`, `DeadCodeElimination` [decompiler/pipeline/default.py]() |
| **Postprocessing** | Structural transformation. | `OutOfSsaTranslation`, `PatternIndependentRestructuring` [decompiler/pipeline/pipeline.py:44]() |
| **AST Refinement** | Polish the structured code for readability. | `ReadabilityBasedRefinement`, `ExpressionSimplification` [decompiler/pipeline/default.py]() |

*   **For details, see [DecompilerTask and Pipeline Execution](#2.1).**

### 4. Configuration and Options
The behavior of the pipeline is highly configurable via `default.json` [decompiler/util/default.json:1](). This file defines thresholds for optimizations (e.g., `common-subexpression-elimination.threshold` [decompiler/util/default.json:27]()) and toggles for specific stages like `remove-stack-canary` [decompiler/util/default.json:103]().
*   **For details, see [Pipeline Configuration (default.json and Options)](#2.2).**

### 5. Backend: Code Generation
The final stage is the `CodeGenerator` [decompiler/backend/codegenerator.py:14](). It uses a `CodeVisitor` [decompiler/backend/codegenerator.py:7]() to traverse the `AbstractSyntaxTree` and emit formatted C code using a predefined `TEMPLATE` [decompiler/backend/codegenerator.py:17]().

## Pipeline Stage Interface

Every transformation in the pipeline implements the `PipelineStage` interface. This ensures a consistent contract where each stage can validate its dependencies and run its logic against the `DecompilerTask` [decompiler/pipeline/pipeline.py:107-111]().

```mermaid
classDiagram
    class PipelineStage {
        <<interface>>
        +name: str
        +dependencies: List[str]
        +run(task: DecompilerTask)
    }
    class DecompilerTask {
        +cfg: ControlFlowGraph
        +ast: AbstractSyntaxTree
        +options: Options
        +fail(origin: str, ex: Exception)
    }
    class DecompilerPipeline {
        +stages: List[PipelineStage]
        +run(task: DecompilerTask)
        +validate()
    }

    DecompilerPipeline --> PipelineStage : executes
    PipelineStage ..> DecompilerTask : modifies
    
    Sources: [decompiler/pipeline/stage.py](), [decompiler/pipeline/pipeline.py:47-119](), [decompiler/task.py:18-50]()
```

## Error Handling and Debugging
If a stage encounters an unrecoverable error, it calls `task.fail()` [decompiler/task.py:44](). This marks the task as failed and records the `failure_origin` [decompiler/task.py:62](). The pipeline then halts execution for that task [decompiler/pipeline/pipeline.py:115-118]().

In debug mode, the pipeline can validate that no `DataflowObject` duplicates exist across instructions [decompiler/pipeline/pipeline.py:150-159](), ensuring IR integrity between stages.

---
**Sources:**
*   Pipeline definitions and stage categories: [decompiler/pipeline/pipeline.py:31-45]()
*   DecompilerTask structure: [decompiler/task.py:18-31]()
*   Code Generation logic: [decompiler/backend/codegenerator.py:40-53]()
*   Pipeline configuration schema: [decompiler/util/default.json:1-111]()

---

