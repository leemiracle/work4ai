<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 3 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heretic/evaluator.py](src/heretic/evaluator.py)
- [src/heretic/main.py](src/heretic/main.py)
- [src/heretic/model.py](src/heretic/model.py)

</details>



This page provides an overview of the main modules that comprise the Heretic codebase, including the `main.py` orchestrator [src/heretic/main.py:1-25](), the `Model` manager [src/heretic/model.py:134-143](), the `Evaluator` [src/heretic/evaluator.py:24-30](), and various utility modules [src/heretic/main.py:97-113](). As a parent page, it summarizes high-level responsibilities and relationships, delegating deep technical implementation details to its child pages.

## Module Overview

The Heretic system is structured around several primary modules located within `src/heretic/`:

```mermaid
graph TB
    Main["main.py<br/>src/heretic/main.py"]
    Model["model.py<br/>src/heretic/model.py"]
    Evaluator["evaluator.py<br/>src/heretic/evaluator.py"]
    Utils["utils.py / system.py<br/>src/heretic/utils.py"]
    
    Main --> Model
    Main --> Evaluator
    Main --> Utils
    Evaluator --> Model
    Model --> Utils
    
    Config["config.py<br/>src/heretic/config.py"]
    Main -.-> Config
    Model -.-> Config
    Evaluator -.-> Config
```

**Module Relationship Mapping**

Sources: [src/heretic/main.py:1-114](), [src/heretic/model.py:1-45](), [src/heretic/evaluator.py:10-15]()

## Component Summaries

### Main Orchestrator
The orchestrator in `src/heretic/main.py` coordinates CLI startup, hardware checks, environment configuration, study management, and the optimization loop. It handles user interactions such as choosing export strategies and managing post-optimization actions [src/heretic/main.py:116-204]().

For details, see [Main Orchestrator](#3.1).

Sources: [src/heretic/main.py:116-204]()

### Model Manager
The `Model` class in `src/heretic/model.py` encapsulates model loading with dtype fallbacks, quantization configuration, device residency checks, LoRA integration, and internal tensor extraction like residuals and module I/O [src/heretic/model.py:36-181]().

For details, see [Model Manager](#3.2).

Sources: [src/heretic/model.py:36-181]()

### Evaluator
The `Evaluator` class in `src/heretic/evaluator.py` manages scorer plugins, establishes baseline scores, pairs trial records, and aligns objective names and directions with Optuna [src/heretic/evaluator.py:24-196]().

For details, see [Evaluator](#3.3).

Sources: [src/heretic/evaluator.py:24-196]()

### Utilities
Utility modules such as `src/heretic/utils.py`, `src/heretic/system.py`, `src/heretic/progress.py`, and `src/heretic/reproduce.py` handle prompt loading, batching, hardware detection, progress bars, and reproducibility artifact collection [src/heretic/main.py:97-113]().

For details, see [Utilities](#3.4).

Sources: [src/heretic/main.py:97-113]()

## Natural Language Space to Code Entity Space

To bridge natural language descriptions with actual code entities, the following diagram maps core system operations to their corresponding functions and classes across the codebase:

```mermaid
graph LR
    subgraph "Orchestration"
        CLI["CLI Entry / Run loop<br/>run()"]
    end
    
    subgraph "Model Management"
        MGR["Model Class<br/>Model"]
        RES["Residual Extraction<br/>get_residuals()"]
    end
    
    subgraph "Evaluation and Scoring"
        EVAL["Evaluator Class<br/>Evaluator"]
        SCORE["Baseline Scores<br/>get_baseline_scores()"]
    end

    CLI --> MGR
    CLI --> EVAL
    MGR --> RES
    EVAL --> SCORE
```

**Entity Reference Mapping**

Sources: [src/heretic/main.py:197-200](), [src/heretic/model.py:134-143](), [src/heretic/evaluator.py:24-30](), [src/heretic/evaluator.py:153-164]()

---

