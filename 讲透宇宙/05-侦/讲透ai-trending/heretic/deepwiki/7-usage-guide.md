<!-- source: DeepWiki mcp.deepwiki.com · repo p-e-w/heretic · page 7 Usage Guide · fetched 2026-12-07 -->

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/migration_v1_to_v2.md](docs/migration_v1_to_v2.md)
- [src/heretic/main.py](src/heretic/main.py)

</details>



## Purpose and Scope

This page provides a high-level overview of practical workflows in Heretic, including standard optimization runs, model exporting, reproducibility validation, evaluation, and performance tuning. 

For detailed, step-by-step documentation, consult the child pages:
- **Basic Usage**: See [#7.1]() for running optimization, reading the Pareto front table, selecting trials, saving locally (`ExportStrategy`), chatting, and Hugging Face uploads.
- **Reproducibility and the Grimoire**: See [#7.2]() for `reproduce.json` schemas, the `reproduce/` folder artifacts (`requirements.txt`, `config.toml`, `SHA256SUMS`, study journal), verification flows (`--reproduce`), and collection commands (`--collect-reproducibles`).
- **Evaluation and Benchmarking**: See [#7.3]() for utilizing `lm-eval` integration, `--evaluate-model`, and `BenchmarkSpecification` tasks and metrics.
- **Performance Tuning**: See [#7.4]() for batch size profiling, `bnb_4bit` quantization, CPU offload, memory management utilities in `system.py`, and hardware-specific optimizations.

---

## High-Level Workflow Overview

Heretic coordinates model processing via an interactive orchestration loop executed in `main.py`. The diagram below illustrates how user commands translate into model loading, multi-objective optimization, Pareto selection, and action dispatching.

```mermaid
flowchart TD
    Start["User runs: heretic MODEL_NAME"]
    
    Start --> ParseArgs["main.py:run()<br/>Parse CLI arguments"]
    ParseArgs --> LoadSettings["config.Settings.__init__()<br/>Load configuration"]
    LoadSettings --> DetectHW["system.py:get_accelerator_info()<br/>Detect hardware"]
    
    DetectHW --> InitModel["model.Model.__init__()<br/>Load model & tokenizer"]
    InitModel --> OptimizeLoop["optuna.create_study()<br/>Run n_trials"]
    
    OptimizeLoop --> ParetoFront["Compute Pareto front<br/>min(refusals, kl_divergence)"]
    ParetoFront --> SelectTrial["utils.prompt_select()<br/>Choose trial"]
    
    SelectTrial --> ActionMenu["Action Menu"]
    
    ActionItem1["Save to local folder"] --> MergeDecision["obtain_export_strategy()"]
    ActionItem2["Upload to Hugging Face"] --> MergeDecision
    ActionItem3["Chat with model"] --> StreamChat["Model.stream_chat_response()"]
    
    ActionMenu --> ActionItem1
    ActionMenu --> ActionItem2
    ActionMenu --> ActionItem3
```

**Sources:** [src/heretic/main.py:197-902](), [src/heretic/model.py:118-175](), [src/heretic/system.py:12-78]()

---

## Core Practical Sub-Topics

### 1. Basic Usage and Model Export
Running `heretic <model>` initiates the optimization pipeline using default or custom settings. Once trials conclude, users select a trial from the Pareto front table. Models can be exported either as merged weights or as standalone LoRA adapters using `ExportStrategy`. For interactive verification, built-in chat streaming allows immediate testing.
- For detailed workflows, see [Basic Usage](#7.1).

**Sources:** [src/heretic/main.py:178-194](), [src/heretic/main.py:607-902]()

### 2. Reproducibility and the Grimoire
Heretic packages study artifacts into the `reproduce/` directory, logging exact configurations, dependency requirements via `requirements.txt`, file checksums in `SHA256SUMS`, and Optuna journal logs. This ensures complete auditability and deterministic replication of modified models across different host environments.
- For detailed verification flows, see [Reproducibility and the Grimoire](#7.2).

**Sources:** [src/heretic/reproduce.py:1-150](), [src/heretic/main.py:94-98]()

### 3. Evaluation and Benchmarking
Beyond plugin-based scoring during optimization, Heretic integrates `lm-eval` harnesses. The `--evaluate-model` flag and `BenchmarkSpecification` configurations allow quantitative comparison between base and modified models on standard academic benchmarks.
- For benchmark configurations, see [Evaluation and Benchmarking](#7.3).

**Sources:** [src/heretic/main.py:64-72](), [src/heretic/main.py:411-418]()

### 4. Performance Tuning
Resource management is automated through dynamic batch-size profiling, PyTorch allocator adjustments (`PYTORCH_ALLOC_CONF`), and optional `bnb_4bit` quantization. Performance tuning options prevent out-of-memory errors on consumer hardware.
- For profiling and memory strategies, see [Performance Tuning](#7.4).

**Sources:** [src/heretic/main.py:8-12](), [src/heretic/main.py:332-376](), [src/heretic/system.py:12-93]()

---

