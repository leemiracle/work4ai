<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 2 Architecture · fetched 2026-12-07 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/heretic/evaluator.py](src/heretic/evaluator.py)
- [src/heretic/main.py](src/heretic/main.py)
- [src/heretic/modifier.py](src/heretic/modifier.py)
- [src/heretic/plugin.py](src/heretic/plugin.py)
- [tests/gemma-4e/SHA256SUMS.ci3](tests/gemma-4e/SHA256SUMS.ci3)
- [tests/test_plugin.py](tests/test_plugin.py)

</details>



This page provides a high-level architectural overview of Heretic, detailing the major subsystems, control flow, plugin interfaces, and optimization mechanisms. Heretic is structured around a modular, plugin-driven architecture that decouples model operations from scoring metrics and optimization modifiers.

For comprehensive end-to-end execution details, see [System Workflow](#2.1). For details on multi-objective optimization mechanics, see [Optimization Loop](#2.2). For details on plugin resolution and runtime contexts, see [Plugin System](#2.3).

## System Overview

Heretic coordinates its core operations through a CLI orchestrator, a robust model abstraction layer, an extensible plugin system (comprising modifiers and scorers), an evaluator, and an Optuna-driven study loop.

```mermaid
graph TB
    subgraph CLI["CLI Orchestrator"]
        Run["main.py:run()"]
        StudyManager["Optuna Study Manager"]
    end
    
    subgraph Core["Core Processing"]
        Model["Model Class<br/>model.py:Model"]
        Evaluator["Evaluator Class<br/>evaluator.py:Evaluator"]
    end
    
    subgraph Plugins["Plugin System"]
        Modifier["Modifier Plugins<br/>modifier.py:Modifier"]
        Scorer["Scorer Plugins<br/>scorer.py:Scorer"]
    end
    
    subgraph Opt["Optimization Engine"]
        Optuna["Optuna TPE<br/>JournalStorage"]
    end
    
    CLI --> Model
    CLI --> Evaluator
    Evaluator --> Scorer
    StudyManager --> Opt
    Opt --> Modifier
    Modifier --> Model
    Evaluator --> Model
```

**Subsystem Responsibilities:**

| Subsystem | Primary Module | Responsibility |
|-----------|----------------|----------------|
| **CLI Orchestrator** | `src/heretic/main.py` | CLI preprocessing, interactive user menus, study initialization, and execution coordination [src/heretic/main.py:197-200](). |
| **Model Abstraction** | `src/heretic/model.py` | Model loading with dtype fallback, quantization, memory residency, and residual extraction [src/heretic/model.py:58-300](). |
| **Plugin System** | `src/heretic/plugin.py`, `src/heretic/modifier.py`, `src/heretic/scorer.py` | Dynamic loading of file-path or import-path plugins, namespaced configurations, and runtime `Context` provisioning [src/heretic/plugin.py:33-156](). |
| **Evaluator** | `src/heretic/evaluator.py` | Managing active scorers, running baseline evaluations, and gathering paired trial scores [src/heretic/evaluator.py:24-192](). |
| **Optuna Study** | `optuna` / `main.py` | Multi-objective tree-structured Parzen estimator (TPE) optimization, trial execution, and checkpoint persistence via `JournalStorage` [src/heretic/main.py:66-78](). |

Sources: [src/heretic/main.py:66-200](), [src/heretic/evaluator.py:24-192](), [src/heretic/plugin.py:33-156](), [src/heretic/modifier.py:35-100]()

## CLI Orchestrator and Main Loop

The entry point of Heretic is managed via `run()` in `src/heretic/main.py`, which handles configuration loading, hardware acceleration info, and user interaction through `questionary` and `rich` [src/heretic/main.py:67-199](). 

For details on the full execution pipeline—including batch-size profiling, chain-of-thought prefix detection, trial loops, Pareto selection, and checkpoint resumption—see [System Workflow](#2.1).

Sources: [src/heretic/main.py:67-199]()

## Model Abstraction

The `Model` class encapsulates Hugging Face transformers, managing device residency, weight updates, and low-rank adapter (LoRA) integration. It supports diverse architectures (dense, Mixture-of-Experts, multimodal, GatedDeltaNet) and provides clean abstractions for extracting residual streams, module I/O, and logits [src/heretic/model.py:58-300]().

Sources: [src/heretic/model.py:58-300]()

## Plugin System (Modifiers & Scorers)

Heretic implements a strict plugin architecture governed by `src/heretic/plugin.py`. Plugins can be loaded dynamically either from local filesystem paths or fully-qualified Python import paths via `load_plugin()` [src/heretic/plugin.py:66-156](). 

- **Modifiers**: Implement the `Modifier` abstract base class (`src/heretic/modifier.py`), defining parameter suggestions, model modification logic, and weight resetting [src/heretic/modifier.py:35-88]().
- **Scorers**: Implement the `Scorer` interface, declaring required datasets, baseline scoring, and trial evaluation hooks [src/heretic/evaluator.py:17-114]().

For deep dives into plugin resolution, namespaced TOML settings (`get_plugin_namespace`), and dataset declarations, see [Plugin System](#2.3).

Sources: [src/heretic/plugin.py:33-156](), [src/heretic/modifier.py:35-88](), [src/heretic/evaluator.py:17-114]()

## Evaluator

The `Evaluator` class (`src/heretic/evaluator.py`) acts as the aggregation hub for all configured scorer plugins [src/heretic/evaluator.py:24-37](). During initialization, it loads all scorer plugins specified in the configuration, validates their settings, executes baseline evaluations, and exposes unified score collection routines (`get_scores()`, `get_baseline_scores()`, and `get_paired_score_records()`) to the Optuna objective loop [src/heretic/evaluator.py:34-192]().

Sources: [src/heretic/evaluator.py:24-192]()

## Optuna Study and Optimization Loop

Heretic uses Optuna to drive multi-objective optimization across trial parameters suggested by the active modifier. Trials evaluate the modified model against a suite of scorers, returning multi-objective metrics that Optuna uses to construct the Pareto front. Study state is persistently saved using Optuna's `JournalStorage` backend [src/heretic/main.py:66-78]().

For details on the objective function, parameter suggestion mechanics, study directions, pruning, and journal checkpointing, see [Optimization Loop](#2.2).

Sources: [src/heretic/main.py:66-78]()

---

