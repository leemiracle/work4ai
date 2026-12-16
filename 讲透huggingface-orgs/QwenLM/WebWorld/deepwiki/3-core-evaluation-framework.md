<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/WebWorld · page 3 Core Evaluation Framework · fetched 2026-11-18 -->

# Core Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/__init__.py](core/__init__.py)
- [core/pipeline.py](core/pipeline.py)
- [core/runner.py](core/runner.py)

</details>



The `core/` package provides the foundational infrastructure for running the WebWorld-Bench evaluation. It manages the lifecycle of an evaluation run, from task generation and multi-threaded model inference to metric calculation and hierarchical result aggregation. The framework is designed for reliability, utilizing an append-only logging pattern to ensure progress is saved even if a run is interrupted.

### System Architecture Overview

The framework follows a layered architecture where the `Pipeline` orchestrates high-level flow, the `TaskRunner` handles individual sample execution, and the `TaskFactory` provides specialized task logic.

**Core Framework Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space (Input/Output)"
        A["User Prompt"]
        B["Model Response (Action/State)"]
        C["Evaluation Metrics"]
    end

    subgraph "Code Entity Space (core/)"
        D["Pipeline [core/pipeline.py]"]
        E["TaskRunner [core/runner.py]"]
        F["TaskFactory [core/tasks/base_task.py]"]
        G["unified_call [core/serve/unified_api.py]"]
    end

    A --> D
    D --> E
    E --> F
    E --> G
    G --> B
    F --> C
    D -- "Aggregates" --> C
```

**Sources:** [core/pipeline.py:16-40](), [core/runner.py:7-14](), [core/tasks/base_task.py:121-140]()

---

### Key Components

#### 1. Pipeline Orchestration
The `Pipeline` class is the central controller for the evaluation process. It manages a sequence of stages:
1.  **`generate_prompts`**: Initializes the `output_file` with task metadata.
2.  **`run_inference_multithread`**: Dispatches prompts to the model backend using a `ThreadPoolExecutor`.
3.  **`evaluate_and_save`**: Processes model outputs to calculate scores.
4.  **`analyze_hierarchical_metrics`**: Aggregates results across different task categories.

It uses a "Log-and-Merge" pattern where intermediate results are written to `.infer.log` and `.eval.log` files to prevent data loss.

For details, see [Pipeline Orchestration](#3.1).

**Sources:** [core/pipeline.py:16-28](), [core/pipeline.py:43-45](), [core/pipeline.py:108-110]()

#### 2. Task System
The task system abstracts the complexity of different web environments (e.g., HTML, Playwright, Web2NAL). 
- **`BaseTask`**: An abstract base class defining the interface for prompt generation and evaluation.
- **`TaskFactory`**: A registry-based factory that instantiates specific task types based on configuration.
- **`WebWorldModelTask`**: The primary implementation used for WebWorld-Bench, handling both "Factuality" (causal correctness) and "Plausibility" (adversarial discrimination) metrics.

For details, see [Task System: BaseTask, TaskFactory, and WebWorldModelTask](#3.2).

**Sources:** [core/tasks/base_task.py:14-25](), [core/tasks/base_task.py:121-135](), [core/tasks/web_world_model_task.py:10-25]()

#### 3. TaskRunner and Utilities
The `TaskRunner` acts as the execution bridge for a single task sample. It coordinates between the `Task` instance and the model serving layer.
- **`call_api`**: Wraps `unified_call` to interact with various LLM backends (OpenAI, DashScope, etc.).
- **Evaluation Utilities**: Includes lexical matching logic in `core/evaluation.py` and reproducibility tools in `core/seed.py`.

For details, see [TaskRunner and Evaluation Utilities](#3.3).

**Sources:** [core/runner.py:7-32](), [core/evaluation.py:1-15](), [core/seed.py:1-10]()

---

### Evaluation Workflow

The following diagram illustrates the interaction between core entities during a benchmark run, specifically showing how `Pipeline` manages the state transitions of a task sample.

**Execution Sequence and Data Flow**

```mermaid
sequenceDiagram
    participant P as Pipeline [core/pipeline.py]
    participant TR as TaskRunner [core/runner.py]
    participant T as Task [core/tasks/base_task.py]
    participant API as unified_call [core/serve/unified_api.py]

    P->>TR: generate_prompt()
    TR->>T: generate_prompt()
    T-->>P: Prompt + Metadata
    
    P->>TR: call_api(prompt)
    TR->>API: unified_call(backend, model)
    API-->>P: Model Response (Answer)
    P->>P: Write to .infer.log
    
    P->>TR: evaluate_response(answer)
    TR->>T: evaluate(answer)
    T-->>P: Metrics (Score)
    P->>P: Write to .eval.log
```

**Sources:** [core/pipeline.py:160-200](), [core/runner.py:16-32](), [core/serve/unified_api.py:10-30]()

### File Structure Overview

| File | Responsibility | Key Entities |
| :--- | :--- | :--- |
| `core/pipeline.py` | High-level orchestration and persistence | `Pipeline` |
| `core/runner.py` | Execution of single task samples | `TaskRunner` |
| `core/tasks/` | Task logic and metric definitions | `BaseTask`, `TaskFactory` |
| `core/serve/` | Unified LLM API abstraction | `unified_call` |
| `core/evaluation.py` | Lexical and scoring utilities | `evaluate_response` |

**Sources:** [core/pipeline.py:1-16](), [core/runner.py:1-7](), [core/tasks/base_task.py:1-14](), [core/evaluation.py:1-5]()

---

