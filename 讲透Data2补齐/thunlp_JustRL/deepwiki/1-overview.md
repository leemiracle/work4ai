<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the JustRL evaluation system, a lightweight framework for reproducing evaluation results of reinforcement learning-trained language models on mathematical reasoning benchmarks. This page covers the system's philosophy, architecture, and key components. For detailed setup instructions, see [Getting Started](#2). For in-depth technical documentation of the evaluation pipeline, see [System Architecture](#3) and its subsections.

**Sources**: [README.md:1-49]()

---

## What is JustRL?

JustRL demonstrates that competitive reinforcement learning performance for small language models (1.5B parameters) does not require complex multi-stage pipelines, dynamic hyperparameter schedules, or sophisticated verification systems during training. The core contribution is a **minimal training recipe** that achieves state-of-the-art results using:

- **Single-stage training**: No curriculum learning or stage transitions
- **Fixed hyperparameters**: No adaptive schedules throughout training
- **Simple DAPO verifier**: String-matching verification without symbolic computation
- **Standard GRPO algorithm**: Binary outcome rewards without algorithmic innovations
- **Raw dataset usage**: DAPO-Math-17k without filtering or dynamic sampling strategies

This repository contains the **evaluation infrastructure** used to validate these claims across nine challenging mathematical benchmarks.

**Sources**: [README.md:24-34](), [README.md:149-165]()

---

## Repository Purpose

The primary purpose of this repository is to provide a **reproducible evaluation pipeline** for two JustRL models:

| Model | Base Model | Hugging Face Link |
|-------|-----------|-------------------|
| `JustRL-DeepSeek-1.5B` | DeepSeek-R1-Distill-Qwen-1.5B | [hbx/JustRL-DeepSeek-1.5B](https://huggingface.co/hbx/JustRL-DeepSeek-1.5B) |
| `JustRL-Nemotron-1.5B` | OpenMath-Nemotron-1.5B | [hbx/JustRL-Nemotron-1.5B](https://huggingface.co/hbx/JustRL-Nemotron-1.5B) |

Both models use **identical hyperparameters** without per-model tuning, demonstrating the robustness of the minimal training approach. The evaluation system generates solutions using vLLM for efficient inference, then grades them using a hybrid verification system that combines rule-based and model-based verification.

**Sources**: [README.md:28-33]()

---

## Evaluation Benchmarks

The evaluation pipeline processes nine mathematical reasoning benchmarks spanning competition problems, standard benchmarks, and specialized datasets:

### Competition Mathematics
| Benchmark | Problem Count | Difficulty | Domain |
|-----------|---------------|------------|---------|
| `AIME24` | 30 | High school olympiad | Mixed math |
| `AIME25` | 30 | High school olympiad | Mixed math |
| `AMC23` | Multiple | High school competition | Mixed math |
| `BRUMO25` | Recent competition | Competition level | Mixed math |
| `CMIMC25` | Recent competition | Competition level | Mixed math |
| `HMMT25` | Recent competition | Competition level | Mixed math |

### Standard Benchmarks
| Benchmark | Problem Count | Difficulty | Domain |
|-----------|---------------|------------|---------|
| `MATH-500` | 500 | High school | Algebra, Geometry, Number Theory, etc. |
| `Minerva` | STEM problems | Varied | Mixed STEM |
| `Olympiad-Bench` | Advanced problems | Olympiad level | Advanced mathematics |

All benchmarks are stored in Parquet format under the `data/` directory with a unified schema. For detailed information about dataset structure and schema, see [Dataset Schema and Format](#4.3).

**Sources**: [README.md:58-66]()

---

## System Architecture Overview

The evaluation system follows a two-phase pipeline architecture:

```mermaid
graph LR
    subgraph "Phase 1: Generation"
        DS["data/*.parquet<br/>Benchmark Datasets"]
        GENVLLM["gen_vllm.py<br/>vLLM Inference"]
        JSONL["justrl_eval_outputs/<br/>*.jsonl files"]
    end
    
    subgraph "Phase 2: Grading"
        GRADE["grade.py<br/>Hybrid Verification"]
        UTILS["utils.py<br/>Verification Logic"]
        RESULTS["grading_results.json<br/>Metrics"]
    end
    
    DS --> GENVLLM
    GENVLLM --> JSONL
    JSONL --> GRADE
    UTILS --> GRADE
    GRADE --> RESULTS
```

**Diagram: Two-Phase Evaluation Pipeline**

### Phase 1: Generation (`gen_vllm.py`)
The generation phase loads pretrained models from Hugging Face, distributes problems across available GPUs using vLLM for parallel inference, applies a standardized prompt template, and generates multiple candidate solutions per problem (N=4 for standard benchmarks, N=32 for competition benchmarks). Each generation is seeded deterministically for reproducibility.

### Phase 2: Grading (`grade.py`)
The grading phase parses generated solutions to extract final answers (typically from LaTeX `\boxed{}` commands), applies a two-tiered verification strategy coordinated by `utils.py`, and computes comprehensive metrics including accuracy, diversity, and format compliance statistics.

For detailed architecture documentation, see [System Architecture](#3), [Generation Phase](#3.1), and [Grading Phase](#3.2).

**Sources**: [README.md:49-74](), [README.md:103-123]()

---

## Hybrid Verification System

A key innovation in the evaluation pipeline is the **hybrid verification system** that balances speed and semantic understanding:

```mermaid
graph TD
    SOL["Generated Solution<br/>(from JSONL)"]
    EXTRACT["Extract Answer<br/>from boxed{}"]
    RULE["utils.grade_answer_verl<br/>Rule-Based Verification"]
    MODEL["CompassVerifier-3B<br/>Model-Based Verification"]
    CORRECT["Correct Answer"]
    INCORRECT["Incorrect Answer"]
    
    SOL --> EXTRACT
    EXTRACT --> RULE
    RULE -->|"Match"| CORRECT
    RULE -->|"Mismatch"| INCORRECT
    RULE -->|"Inconclusive"| MODEL
    MODEL -->|"Verified Correct"| CORRECT
    MODEL -->|"Verified Incorrect"| INCORRECT
```

**Diagram: Hybrid Verification Flow**

The rule-based verifier (`utils.grade_answer_verl`) uses string normalization and symbolic comparison to handle straightforward cases efficiently. When rule-based verification cannot make a definitive determination (e.g., equivalent mathematical expressions in different forms), the system falls back to **CompassVerifier-3B**, a model-based verifier that provides semantic understanding of mathematical equivalence.

This design minimizes GPU usage while maintaining evaluation quality—most answers can be verified by simple rules, and only complex cases require expensive model-based verification. For detailed verification strategies, see [Hybrid Verification System](#3.3).

**Sources**: [README.md:104-105]()

---

## File Organization

The repository is organized into three main directories:

### Core Evaluation Scripts (`evals/`)
| File | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| `gen_vllm.py` | Generation phase coordinator | `worker_process()`, `split_seeds()`, `main()` |
| `grade.py` | Grading phase coordinator | `main()`, metrics computation |
| `utils.py` | Verification utilities | `grade_answer_verl()`, answer normalization |

### Benchmark Data (`data/`)
```
data/
├── AIME24/              # Competition: 30 problems
├── AIME25/              # Competition: 30 problems
├── AMC23/               # Competition: multiple problems
├── MATH-500/            # Standard: 500 problems
├── Minerva/             # Standard: STEM problems
├── Olympiad-Bench/      # Standard: advanced problems
├── BRUMO25/             # Competition: recent
├── CMIMC25/             # Competition: recent
└── HMMT25/              # Competition: recent
```

Each benchmark directory contains Parquet files with a unified schema including `prompt`, `data_source`, `ability`, `reward_model`, and `extra_info` fields.

### Evaluation Outputs (`justrl_eval_outputs/`)
```
justrl_eval_outputs/
├── JustRL-DeepSeek-1.5B/
│   ├── aime24_t0.7_p0.9_n32-MNT31744.jsonl
│   ├── aime25_t0.7_p0.9_n32-MNT31744.jsonl
│   ├── ... (7 more benchmark files)
│   └── grading_results.json
└── JustRL-Nemotron-1.5B/
    ├── aime24_t0.7_p0.9_n32-MNT31744.jsonl
    ├── ... (8 more benchmark files)
    └── grading_results.json
```

Filenames encode generation hyperparameters: `{benchmark}_t{temp}_p{top_p}_n{generations}-MNT{max_tokens}.jsonl`. For complete output file documentation, see [Output Files and Directory Structure](#9).

**Sources**: [README.md:49-74]()

---

## Training Philosophy vs. Evaluation Rigor

The JustRL project embodies a deliberate contrast between training simplicity and evaluation robustness:

### Training: Simplicity at Scale
- **Algorithm**: Standard GRPO with binary rewards
- **Verification**: Simple DAPO string-matching verifier (no SymPy symbolic computation)
- **Stages**: Single-stage training without curriculum
- **Hyperparameters**: Fixed throughout (no adaptive schedules or dynamic learning rates)
- **Data**: Raw DAPO-Math-17k without filtering or sampling strategies
- **Length Control**: 16K context cap without explicit penalties
- **Stabilization**: Only "clip higher" gradient technique

### Evaluation: Comprehensive and Robust
- **Benchmarks**: Nine diverse datasets covering competition and standard problems
- **Sampling**: Multiple generations per problem (N=4 to N=64) for statistical confidence
- **Verification**: Hybrid system combining rule-based (fast) and model-based (robust) verification
- **Metrics**: Comprehensive statistics including `mean_score`, `best_score`, `distinct_4gram`, `solve_none`, `solve_all`, and `format_error_rollouts`

This asymmetry is intentional: the minimal training recipe produces models competitive with complex multi-stage approaches, validated by rigorous evaluation. The training recipe achieves **54.87% average on DeepSeek base** and **64.32% average on Nemotron base** across nine benchmarks, matching or exceeding methods that use 2× to 4.9× more compute.

For training recipe details, see [JustRL Training Recipe](#5). For evaluation metrics, see [Evaluation Metrics and Results](#6).

**Sources**: [README.md:37-47](), [README.md:149-165](), [README.md:125-148]()

---

## Key Performance Results

### JustRL-DeepSeek-1.5B Performance

| Metric | AIME24 | AIME25 | AMC23 | MATH-500 | Minerva | OlympiadBench | HMMT25 | BRUMO25 | CMIMC25 | Avg |
|--------|--------|--------|-------|----------|---------|---------------|--------|---------|---------|-----|
| JustRL-DeepSeek-1.5B | 52.60 | **38.75** | **91.02** | 91.65 | **51.47** | **67.99** | **21.98** | **52.71** | 25.63 | **54.87** |
| ProRL-V2 (competitor) | 51.87 | 35.73 | 88.75 | 92.00 | 49.03 | 67.84 | 19.38 | 47.29 | **25.86** | 53.08 |

JustRL achieves competitive performance using **2× less compute** than ProRL-V2's multi-stage approach.

### JustRL-Nemotron-1.5B Performance

| Metric | AIME24 | AIME25 | AMC23 | MATH-500 | Minerva | OlympiadBench | HMMT25 | BRUMO25 | CMIMC25 | Avg |
|--------|--------|--------|-------|----------|---------|---------------|--------|---------|---------|-----|
| JustRL-Nemotron-1.5B | 69.69 | **62.92** | **96.02** | **94.15** | 30.24 | **76.59** | 40.63 | 66.88 | **41.72** | **64.32** |
| QUESTA-Nemotron-1.5B | **71.56** | 62.08 | 93.44 | 92.95 | **32.08** | 72.28 | **40.94** | **67.50** | 41.48 | 63.81 |

JustRL slightly outperforms QUESTA (64.32% vs 63.81%) while using **2× less compute** and avoiding complex curriculum design.

**Sources**: [README.md:125-148]()

---

## Component Interaction Map

```mermaid
graph TB
    subgraph "Input Layer"
        HF["Hugging Face Models<br/>JustRL-DeepSeek-1.5B<br/>JustRL-Nemotron-1.5B"]
        DATA["data/ directory<br/>9 x *.parquet files"]
    end
    
    subgraph "Generation Layer (evals/gen_vllm.py)"
        MAIN["main()<br/>Entry point"]
        SPLIT["split_seeds()<br/>Distribute across GPUs"]
        WORKER["worker_process()<br/>Per-GPU inference"]
        VLLM["vLLM LLM class<br/>Model loading"]
        PROMPT["PROMPT_TEMPLATE<br/>System + problem"]
    end
    
    subgraph "Storage Layer"
        OUTPUT["justrl_eval_outputs/<br/>model_name/<br/>benchmark_*.jsonl"]
    end
    
    subgraph "Grading Layer (evals/)"
        GRADEMAIN["grade.py main()<br/>Orchestrator"]
        EXTRACT["Answer extraction<br/>from boxed{}"]
        UTILGRADE["utils.grade_answer_verl()<br/>Rule-based verifier"]
        COMPASS["CompassVerifier-3B<br/>Model-based verifier"]
    end
    
    subgraph "Output Layer"
        METRICS["grading_results.json<br/>mean_score<br/>best_score<br/>distinct_4gram<br/>solve_none/all"]
    end
    
    HF --> MAIN
    DATA --> MAIN
    MAIN --> SPLIT
    SPLIT --> WORKER
    WORKER --> VLLM
    WORKER --> PROMPT
    VLLM --> OUTPUT
    
    OUTPUT --> GRADEMAIN
    GRADEMAIN --> EXTRACT
    EXTRACT --> UTILGRADE
    UTILGRADE -->|"Inconclusive"| COMPASS
    UTILGRADE --> METRICS
    COMPASS --> METRICS
```

**Diagram: Component Interaction and Code Entity Mapping**

This diagram maps high-level system concepts to concrete code entities in the repository. Key entry points include `main()` functions in both `gen_vllm.py` and `grade.py`, the `worker_process()` function for parallel generation, and the `grade_answer_verl()` utility for verification. The vLLM library provides the `LLM` class for efficient model inference, while CompassVerifier-3B is loaded as a separate model for semantic verification.

**Sources**: [README.md:49-123]()

---

## Next Steps

To begin using the JustRL evaluation system:

1. **Setup**: Install dependencies and download pre-generated outputs from Google Drive. See [Getting Started](#2).
2. **Run Grading**: Execute `grade.py` to reproduce evaluation metrics. See [Grading Phase](#3.2).
3. **Generate Solutions**: (Optional) Run `gen_vllm.py` to generate new solutions. See [Generation Phase](#3.1).
4. **Understand Metrics**: Review the metrics computed by the system. See [Evaluation Metrics and Results](#6).
5. **Explore Datasets**: Examine the benchmark datasets and their structure. See [Mathematical Benchmarks](#4).

For troubleshooting common issues, see [Troubleshooting and FAQ](#10).

**Sources**: [README.md:76-123]()

---

