<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 6 Results and Logging · fetched 2026-11-18 -->

# Results and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/plugins.md](docs/plugins.md)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_plugins.py](tests/test_plugins.py)

</details>



## Overview

This page provides a high-level overview of how evaluation results are generated, structured, and persisted within the `lm-evaluation-harness`. After evaluation completes, results are consolidated into structured dictionaries and can be exported to local files or external tracking platforms.

For detailed documentation on specific logging backends and storage mechanisms, see the following child pages:
- [Result Storage and EvaluationTracker](#6.1) — Details on result structure, `output_path`, and the `EvaluationTracker` interface.
- [Hugging Face Hub Integration](#6.2) — Documentation for `hf_hub_log_args` and automatic result publishing.
- [Weights & Biases and Trackio Integration](#6.3) — Details on `WandbLogger` and the local-first `TrackioLogger`.
- [Zeno Visualization](#6.4) — Using `zeno_visualize.py` for interactive result analysis.

Sources: `[lm_eval/config/evaluate_config.py:35-206]()`, `[lm_eval/loggers/__init__.py:1-3]()`

---

## Result Dictionary Structure

The evaluation pipeline produces a structured result dictionary containing aggregated metrics, metadata, and optionally per-sample results. This dictionary is configured centrally via `EvaluatorConfig` [lm_eval/config/evaluate_config.py:35-206]() and assembled upon evaluation completion.

### Core Components

| Key | Description |
|-----|-------------|
| `results` | Task-level metrics aggregated by filter (e.g., `acc,none`). |
| `configs` | Full YAML configurations for every task evaluated. |
| `versions` | Version strings for each task dataset. |
| `samples` | List of model inputs/outputs (if `log_samples=True`). |
| `config` | Global evaluation settings (model name, batch size, seeds). |

For details on how these structures are managed and stored locally, see [Result Storage and EvaluationTracker](#6.1).

Sources: `[lm_eval/config/evaluate_config.py:35-206]()`, `[lm_eval/loggers/evaluation_tracker.py:1-150]()`

---

## Logging and Persistence Architecture

The framework uses a modular logging system centered around the `EvaluationTracker` [lm_eval/loggers/evaluation_tracker.py:1-150]() and specific `Logger` implementations like `WandbLogger` [lm_eval/loggers/wandb_logger.py:24-65]() and `TrackioLogger` [lm_eval/loggers/trackio_logger.py:1-50](). The `EvaluatorConfig` class [lm_eval/config/evaluate_config.py:35-206]() acts as the central container for logging parameters passed via CLI or Python API.

### Result Flow Diagram (Natural Language to Code Entities)

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Evaluation Execution"] --> B["Task Metric Aggregation"]
        B --> C["Local Persistence & External Sync"]
    end

    subgraph "CodeEntitySpace"
        D["simple_evaluate() <br/> lm_eval/evaluator.py"] --> E["EvaluationTracker <br/> lm_eval/loggers/evaluation_tracker.py"]
        E --> F["WandbLogger <br/> lm_eval/loggers/wandb_logger.py"]
        E --> G["TrackioLogger <br/> lm_eval/loggers/trackio_logger.py"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
    C -.-> G
```

Sources: `[lm_eval/config/evaluate_config.py:35-206]`, `[lm_eval/loggers/wandb_logger.py:24-65]`, `[lm_eval/loggers/evaluation_tracker.py:1-150]()`

---

## EvaluationTracker

The `EvaluationTracker` [lm_eval/loggers/evaluation_tracker.py:1-150]() is the primary interface for managing evaluation artifacts. It coordinates saving aggregated results to `.json` and samples to `.jsonl` via the `output_path` parameter [lm_eval/config/evaluate_config.py:121-123](). It also captures environment info, git hashes, and timing metrics.

For details, see [Result Storage and EvaluationTracker](#6.1).

Sources: `[lm_eval/loggers/evaluation_tracker.py:1-150]()`, `[lm_eval/config/evaluate_config.py:121-123]()`

---

## External Integrations

### Weights & Biases and Trackio
The harness supports experiment tracking through `WandbLogger` [lm_eval/loggers/wandb_logger.py:24-65]() which logs metrics as summary statistics and uploads samples as tables. The `TrackioLogger` [lm_eval/loggers/trackio_logger.py:1-50]() provides an alternative for trace-based tracking using `trackio_args` [lm_eval/config/evaluate_config.py:184-186]().

For details, see [Weights & Biases and Trackio Integration](#6.3).

### Hugging Face Hub
Results can be published automatically to the Hugging Face Hub using `hf_hub_log_args` [lm_eval/config/evaluate_config.py:181-183](), generating a model card with the evaluation results table.

For details, see [Hugging Face Hub Integration](#6.2).

### Zeno
For deep analysis of model behavior across slices, the `zeno_visualize.py` script uploads evaluation samples to Zeno.

For details, see [Zeno Visualization](#6.4).

Sources: `[lm_eval/loggers/wandb_logger.py:24-65]()`, `[lm_eval/loggers/trackio_logger.py:1-50]()`, `[lm_eval/config/evaluate_config.py:181-186]()`

---

## Distributed Result Gathering Flow

In multi-GPU settings, results are gathered across ranks before logging via the tracker.

### Multi-GPU Gathering Architecture

```mermaid
graph LR
    subgraph "ComputeRanks"
        R0["Rank0Master <br/> lm_eval/evaluator.py"]
        R1["Rank1Worker <br/> lm_eval/evaluator.py"]
    end

    subgraph "AggregationAndLogging"
        G["gather_object()"] --> P["EvaluationTracker <br/> lm_eval/loggers/evaluation_tracker.py"]
    end

    R1 --> G
    R0 --> G
    G --> P
```

Sources: `[lm_eval/loggers/evaluation_tracker.py:1-150]()`, `[lm_eval/config/evaluate_config.py:35-206]()`

---

