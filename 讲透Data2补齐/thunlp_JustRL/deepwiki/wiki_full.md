# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)

</details>



This page guides you through setting up and running the JustRL evaluation pipeline to reproduce published results or evaluate your own models on mathematical reasoning benchmarks. By the end of this guide, you will have executed both the generation and grading phases, producing metrics comparable to those reported in the paper.

For information about the training methodology used to produce JustRL models, see [Training Recipe](#5). For detailed explanations of the evaluation architecture, see [System Architecture](#3).

## Purpose and Scope

This guide covers:
- Installing dependencies and configuring the environment
- Running `gen_vllm.py` to generate model solutions
- Running `grade.py` to evaluate generated solutions
- Understanding basic output formats
- Configuring model names, hyperparameters, and GPU allocation

This guide assumes you have GPU hardware available and basic familiarity with Python environments. For detailed metric explanations, see [Evaluation Metrics and Results](#6). For configuration options, see [Configuration Reference](#7).

---

## Prerequisites

### Hardware Requirements

The evaluation pipeline requires GPU hardware for efficient inference:

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| **GPU Memory** | 16GB VRAM (single GPU) | 24GB+ VRAM per GPU |
| **GPU Count** | 1 GPU | 4-8 GPUs for parallel processing |
| **System RAM** | 32GB | 64GB+ |
| **Storage** | 50GB free space | 100GB+ for outputs |

**Note**: The `gen_vllm.py` script uses vLLM for tensor parallelism and can distribute work across multiple GPUs. The `grade.py` script uses a single GPU for the CompassVerifier-3B model.

### Software Requirements

**Minimal Python Environment**

```bash
conda create -n justrl python=3.10
conda activate justrl
```

**Core Dependencies**

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.6.0 | Deep learning framework |
| `vllm` | 0.8.4 | High-performance inference engine |
| `transformers` | 4.51.3 | Model loading and tokenization |
| `sympy` | 1.13.1 | Symbolic math verification |
| `pylatexenc` | 2.10 | LaTeX parsing for mathematical expressions |
| `pandas` | latest | Parquet dataset reading |

Install via pip:
```bash
pip install torch==2.6.0 vllm==0.8.4 transformers==4.51.3 sympy==1.13.1 pylatexenc==2.10 pandas
```

**Sources**: [README.md:78-94]()

---

## Repository Structure

After cloning the repository, the directory structure is:

```
JustRL/
├── evals/
│   ├── gen_vllm.py          # Generation script (Phase 1)
│   ├── grade.py             # Grading script (Phase 2)
│   └── utils.py             # Verification utilities
├── data/                    # Benchmark datasets (9 benchmarks)
│   ├── AIME24/test.parquet
│   ├── AIME25/test.parquet
│   ├── AMC23/test.parquet
│   ├── MATH-500/test.parquet
│   ├── Minerva/test.parquet
│   ├── Olympiad-Bench/test.parquet
│   ├── BRUMO25/test.parquet
│   ├── CMIMC25/test.parquet
│   └── HMMT25/test.parquet
└── justrl_eval_outputs/     # Generated outputs (download separately)
    ├── JustRL-DeepSeek-1.5B/
    └── JustRL-Nemotron-1.5B/
```

**Important**: The `justrl_eval_outputs/` directory is not included in the repository due to size. Download it from [Google Drive](https://drive.google.com/file/d/1G5oHTNYR8edbj6NLDgY8_6X3SB1MDngc/view?usp=sharing) if you want to skip generation and proceed directly to grading.

**Sources**: [README.md:49-74]()

---

## Quick Start Workflow

The evaluation pipeline consists of two independent phases:

**Phase 1: Generation** (Optional - skip if using downloaded outputs)
```mermaid
graph LR
    A["gen_vllm.py"] --> B["Model Loading<br/>(Hugging Face)"]
    B --> C["Dataset Loading<br/>(data/*.parquet)"]
    C --> D["vLLM Inference<br/>(Multi-GPU)"]
    D --> E["Output JSONL<br/>(justrl_eval_outputs/)"]
```

**Phase 2: Grading** (Required for metrics)
```mermaid
graph LR
    F["grade.py"] --> G["Load JSONL Files<br/>(justrl_eval_outputs/)"]
    G --> H["Rule-Based Verification<br/>(utils.grade_answer_verl)"]
    H --> I["Model-Based Verification<br/>(CompassVerifier-3B)"]
    I --> J["Metrics Computation<br/>(grading_results.json)"]
```

### Minimal Evaluation (Using Downloaded Outputs)

If you downloaded pre-generated outputs, run grading only:

```bash
cd evals
python grade.py
```

This processes all `.jsonl` files in `justrl_eval_outputs/JustRL-Nemotron-1.5B/` (or the model specified in `NAME` variable) and produces `grading_results.json` with aggregate metrics.

### Full Evaluation (Generation + Grading)

To reproduce results from scratch:

```bash
# Phase 1: Generate solutions (takes several hours with 8 GPUs)
cd evals
python gen_vllm.py

# Phase 2: Grade solutions (takes 1-2 hours)
python grade.py
```

**Sources**: [README.md:103-123](), [evals/gen_vllm.py:1-158](), [evals/grade.py:1-255]()

---

## Generation Phase Configuration

### Basic Configuration

The generation script is configured via global variables at the top of [evals/gen_vllm.py:14-32]():

```python
DATA_DIR = "data"
TASKS = [
    {"name": "AIME24", "path": f"{DATA_DIR}/AIME24/test.parquet", "N": 32},
    {"name": "AIME25", "path": f"{DATA_DIR}/AIME25/test.parquet", "N": 32},
    # ... 7 more benchmarks
]
PROMPT_TEMPLATE = """{problem} Please reason step by step, and put your final answer within \\boxed{{}}."""
NAME = "hbx/JustRL-DeepSeek-1.5B"  # or "hbx/JustRL-Nemotron-1.5B"
MAX_TOKENS = 31744
TEMPERATURE = 0.7
TOP_P = 0.9
OUT_DIR = Path(f"justrl_eval_outputs/{NAME.split('/')[-1]}")
```

**Key Configuration Variables**

| Variable | Type | Purpose | Default |
|----------|------|---------|---------|
| `NAME` | str | Hugging Face model identifier | `"hbx/JustRL-DeepSeek-1.5B"` |
| `TASKS` | list[dict] | Benchmark configurations (name, path, N) | 9 benchmarks |
| `PROMPT_TEMPLATE` | str | Suffix appended to problem statements | Step-by-step reasoning instruction |
| `MAX_TOKENS` | int | Maximum generation length | 31744 |
| `TEMPERATURE` | float | Sampling temperature | 0.7 |
| `TOP_P` | float | Nucleus sampling threshold | 0.9 |
| `available_workers` | list[int] | GPU device IDs | `[0,1,2,3,4,5,6,7]` |

**Critical Settings**

1. **Model Selection**: Modify `NAME` to evaluate different models. The script automatically downloads models from Hugging Face Hub.
2. **GPU Allocation**: Set `available_workers` in [evals/gen_vllm.py:112]() to match your GPU count. For example, `[0,1,2,3]` uses 4 GPUs.
3. **Generation Count**: Competition benchmarks use `N=32` generations per problem, standard benchmarks use `N=4`. Modify in `TASKS` list if needed.

### Worker Process Distribution

The generation script parallelizes work across GPUs using a round-robin seed distribution strategy:

```mermaid
graph TB
    subgraph "main() Function"
        M1["Load Tasks<br/>(TASKS list)"]
        M2["Generate N Seeds<br/>(random.sample)"]
        M3["split_seeds()<br/>Round-robin distribution"]
    end
    
    subgraph "GPU 0"
        W0["worker_process()<br/>Seeds: 0,3,6,9..."]
        L0["LLM Instance<br/>(vLLM)"]
    end
    
    subgraph "GPU 1"
        W1["worker_process()<br/>Seeds: 1,4,7,10..."]
        L1["LLM Instance<br/>(vLLM)"]
    end
    
    subgraph "GPU 2"
        W2["worker_process()<br/>Seeds: 2,5,8,11..."]
        L2["LLM Instance<br/>(vLLM)"]
    end
    
    M1 --> M2
    M2 --> M3
    M3 --> W0
    M3 --> W1
    M3 --> W2
    W0 --> L0
    W1 --> L1
    W2 --> L2
    
    L0 --> O["Aggregated JSONL<br/>(task_name_t0.7_p0.9_n32-MNT31744.jsonl)"]
    L1 --> O
    L2 --> O
```

**Key Functions**

- **`load_samples(filepath)`** [evals/gen_vllm.py:37-59](): Reads Parquet files and extracts problem statements, handling schema variations between benchmark types
- **`split_seeds(seeds, num_workers)`** [evals/gen_vllm.py:62-67](): Distributes seeds round-robin across workers to balance load
- **`worker_process(args_tuple)`** [evals/gen_vllm.py:73-105](): Spawns on each GPU, sets `CUDA_VISIBLE_DEVICES`, loads model, and generates solutions
- **`main()`** [evals/gen_vllm.py:111-155](): Orchestrates parallel execution via `ProcessPoolExecutor`

**Sources**: [evals/gen_vllm.py:14-158]()

---

## Running Generation

### Single Model Evaluation

**Step 1**: Modify configuration in `gen_vllm.py`

```python
NAME = "hbx/JustRL-DeepSeek-1.5B"
available_workers = [0, 1, 2, 3]  # Use 4 GPUs
```

**Step 2**: Execute generation

```bash
cd evals
python gen_vllm.py
```

**Expected Output**:
```
Starting evaluation for task: AIME24 (N=32)
Total unique samples: 30
Example prompt after formatting:
[problem text...] Please reason step by step, and put your final answer within \boxed{}.
[GPU 0] seeds=[0, 4, 8, ...] | loading model...
[GPU 1] seeds=[1, 5, 9, ...] | loading model...
...
Total generations collected for AIME24: 960
Saved results for AIME24 to justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl
```

**Time Estimates** (8x A100 GPUs):
- AIME24 (30 problems × 32 gens): ~20 minutes
- MATH-500 (500 problems × 4 gens): ~30 minutes
- All 9 benchmarks: ~3-4 hours

### Output File Format

Each benchmark produces a JSONL file with this structure:

```json
{
  "example_id": 0,
  "prompt": "Problem statement... Please reason step by step, and put your final answer within \\boxed{}.",
  "answer": "Expected answer",
  "seed": 1234567,
  "response": "Model generated solution with reasoning steps...\n\nThe final answer is \\boxed{42}."
}
```

**Filename Encoding**: `{benchmark}_t{temp}_p{top_p}_n{N}-MNT{max_tokens}.jsonl`

Example: `aime24_t0.7_p0.9_n32-MNT31744.jsonl` indicates:
- Benchmark: AIME24
- Temperature: 0.7
- Top-p: 0.9
- Generations per problem: 32
- Max tokens: 31744

**Sources**: [evals/gen_vllm.py:73-155]()

---

## Grading Phase Configuration

### Basic Configuration

The grading script configuration is in [evals/grade.py:36-49]():

```python
NAME = "JustRL-Nemotron-1.5B"
EVAL_DIR = Path(f"justrl_eval_outputs/{NAME}")
OUTPUT_FILE = EVAL_DIR / "grading_results.json"

model_name = "opencompass/CompassVerifier-3B"
model_tokenizer = AutoTokenizer.from_pretrained(model_name)
vllm_model = LLM(model=model_name, tensor_parallel_size=1)
sampling_params = SamplingParams(temperature=0.0, max_tokens=2048)
```

**Key Configuration Variables**

| Variable | Purpose | Modify To |
|----------|---------|-----------|
| `NAME` | Model directory to evaluate | Match your generated outputs directory name |
| `EVAL_DIR` | Input directory with JSONL files | Automatically set from `NAME` |
| `OUTPUT_FILE` | Output JSON path | Automatically set from `EVAL_DIR` |
| `model_name` | CompassVerifier model for semantic evaluation | Usually keep default |

### Hybrid Verification Strategy

The grading script uses a two-tiered approach to maximize efficiency and accuracy:

```mermaid
graph TB
    A["Load JSONL Files<br/>(EVAL_DIR/*.jsonl)"]
    B["Parse Each Response<br/>(extract answer)"]
    C["Rule-Based Verification<br/>(grade_answer_verl)"]
    
    D{"Match Found?"}
    E["Mark Correct<br/>(score = True)"]
    
    F["Batch Failed Cases<br/>(all_model_inputs)"]
    G["CompassVerifier-3B<br/>(model-based verification)"]
    H["Parse Judgment<br/>(A/B/C)"]
    
    I["Compute Metrics<br/>(mean_score, best_score, etc.)"]
    J["Save Results<br/>(grading_results.json)"]
    
    A --> B
    B --> C
    C --> D
    D -->|"Yes"| E
    D -->|"No"| F
    F --> G
    G --> H
    H --> I
    E --> I
    I --> J
```

**Key Functions**

- **`grade_answer_verl(response, gt)`** [evals/utils.py](): Fast rule-based verification using string normalization, LaTeX parsing, and symbolic comparison
- **`CV_PROMPT`** [evals/grade.py:10-34](): Prompt template for CompassVerifier-3B semantic evaluation
- **`process_jsonl_file(file_name)`** [evals/grade.py:77-92](): Aggregates responses by problem ID
- **`grade_file(file_path)`** [evals/grade.py:103-238](): Main grading logic with hybrid verification

For detailed verification mechanics, see [Hybrid Verification System](#3.3).

**Sources**: [evals/grade.py:1-255]()

---

## Running Grading

### Standard Usage

**Step 1**: Ensure JSONL files exist in the output directory

```bash
ls justrl_eval_outputs/JustRL-DeepSeek-1.5B/
# Expected output:
# aime24_t0.7_p0.9_n32-MNT31744.jsonl
# aime25_t0.7_p0.9_n32-MNT31744.jsonl
# ...
```

**Step 2**: Set model name in `grade.py`

```python
NAME = "JustRL-DeepSeek-1.5B"  # Must match directory name
```

**Step 3**: Execute grading

```bash
cd evals
python grade.py
```

**Expected Output**:
```
Processing file: justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl
Processing file: justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime25_t0.7_p0.9_n32-MNT31744.jsonl
...
Grading results saved to justrl_eval_outputs/JustRL-DeepSeek-1.5B/grading_results.json
```

**Time Estimates** (Single A100 GPU):
- AIME24 (960 generations): ~5 minutes
- MATH-500 (2000 generations): ~10 minutes
- All 9 benchmarks: ~1-2 hours

### Understanding Grading Results

The `grading_results.json` file contains per-benchmark metrics:

```json
[
  {
    "hyperparameters": {
      "task_name": "aime24",
      "temperature": "0.7",
      "top_p": "0.9",
      "n": "32",
      "max_tokens": "31744"
    },
    "mean_score": 0.5260,
    "best_score": 0.5260,
    "distinct_4gram": 0.8234,
    "solve_none": 8,
    "solve_all": 14,
    "avg_output_length": 1542.3,
    "format_error_rollouts": 12
  },
  // ... 8 more benchmark entries
]
```

**Metric Definitions**

| Metric | Meaning | Interpretation |
|--------|---------|----------------|
| `mean_score` | Average correctness across all N generations | Measures average quality |
| `best_score` | Pass@N accuracy (best of N generations) | Measures peak capability |
| `distinct_4gram` | Diversity of generated solutions | Higher = more varied responses |
| `solve_none` | Problems with 0 correct generations | Indicates consistent failures |
| `solve_all` | Problems with N correct generations | Indicates consistently solved problems |
| `avg_output_length` | Mean response length in tokens | Tracks verbosity |
| `format_error_rollouts` | Count of responses missing `\boxed{}` | Format compliance metric |

For detailed metric explanations and interpretation, see [Evaluation Metrics and Results](#6).

**Sources**: [evals/grade.py:122-131](), [evals/grade.py:218-231]()

---

## Troubleshooting Common Issues

### Generation Phase Issues

**Issue**: Out of memory error during model loading
```
torch.cuda.OutOfMemoryError: CUDA out of memory
```
**Solution**: Reduce `available_workers` count or reduce `N` for benchmarks in `TASKS` list.

**Issue**: Model download fails or times out
```
HTTPError: 500 Server Error
```
**Solution**: Manually download model from Hugging Face Hub and specify local path in `NAME` variable.

**Issue**: Empty or malformed JSONL output
**Solution**: Check console output for errors during generation. Verify dataset Parquet files are valid with `pd.read_parquet()`.

### Grading Phase Issues

**Issue**: `grade.py` cannot find JSONL files
```
ls: cannot access 'justrl_eval_outputs/.../*.jsonl': No such file or directory
```
**Solution**: Verify `NAME` variable matches the directory name. Download pre-generated outputs if skipping generation.

**Issue**: CompassVerifier-3B fails to load
```
OSError: Unable to load weights from checkpoint
```
**Solution**: Ensure sufficient GPU memory (requires ~6GB VRAM). Verify internet connection for model download.

**Issue**: Incorrect metrics in `grading_results.json`
**Solution**: Verify ground truth answers in dataset Parquet files. Check [Troubleshooting and FAQ](#10) for verification debugging strategies.

**Sources**: [README.md:76-123](), [evals/gen_vllm.py:73-155](), [evals/grade.py:103-238]()

---

## Configuration Reference Quick Table

| Parameter | File | Line(s) | Default | Purpose |
|-----------|------|---------|---------|---------|
| `NAME` | gen_vllm.py | 27 | `"hbx/JustRL-DeepSeek-1.5B"` | Model to evaluate |
| `available_workers` | gen_vllm.py | 112 | `[0,1,2,3,4,5,6,7]` | GPU device IDs |
| `TASKS` | gen_vllm.py | 15-25 | 9 benchmarks | Benchmark configurations |
| `TEMPERATURE` | gen_vllm.py | 29 | 0.7 | Sampling temperature |
| `TOP_P` | gen_vllm.py | 30 | 0.9 | Nucleus sampling threshold |
| `MAX_TOKENS` | gen_vllm.py | 28 | 31744 | Maximum generation length |
| `PROMPT_TEMPLATE` | gen_vllm.py | 26 | Step-by-step instruction | Problem suffix |
| `NAME` | grade.py | 36 | `"JustRL-Nemotron-1.5B"` | Model directory to grade |
| `model_name` | grade.py | 40 | `"opencompass/CompassVerifier-3B"` | Verifier model |

**Sources**: [evals/gen_vllm.py:14-32](), [evals/grade.py:36-49]()

---

## Next Steps

After completing this guide, you should have:
- ✅ Installed required dependencies
- ✅ Generated solutions for 9 mathematical benchmarks (or downloaded pre-generated outputs)
- ✅ Graded solutions using hybrid verification
- ✅ Produced `grading_results.json` with evaluation metrics

**Recommended Next Pages**:
- [System Architecture](#3) - Understand the two-phase pipeline design and parallelization strategies
- [Hybrid Verification System](#3.3) - Deep dive into rule-based and model-based verification
- [Mathematical Benchmarks](#4) - Explore the 9 benchmarks and their characteristics
- [Evaluation Metrics and Results](#6) - Interpret metrics and compare with published results
- [Configuration Reference](#7) - Complete configuration options and hyperparameter tuning

**Advanced Usage**:
- Evaluating custom models: Replace `NAME` with your Hugging Face model identifier
- Adding new benchmarks: Extend `TASKS` list with custom Parquet datasets
- Hyperparameter sweeps: Modify `TEMPERATURE`, `TOP_P`, or `N` and compare results
- Debugging verification: See [Troubleshooting and FAQ](#10) for verification edge cases

**Sources**: [README.md:24-179](), [evals/gen_vllm.py:1-158](), [evals/grade.py:1-255]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)

</details>



This document describes the high-level architecture of the JustRL evaluation system, including the two-phase pipeline design, parallelization strategies, and data flow patterns. For detailed implementation of the generation phase, see [Generation Phase](#3.1). For grading implementation details, see [Grading Phase](#3.2). For verification logic, see [Hybrid Verification System](#3.3).

## Pipeline Overview

The JustRL evaluation system consists of two independent, sequential phases:

| Phase | Script | Primary Function | Input | Output |
|-------|--------|------------------|-------|--------|
| **Generation** | `gen_vllm.py` | Produce candidate solutions using vLLM | Parquet benchmark files | JSONL files with model responses |
| **Grading** | `grade.py` | Evaluate correctness using hybrid verification | JSONL files | `grading_results.json` with metrics |

The separation between generation and grading allows for:
- **Reproducibility**: Generated solutions can be re-evaluated with different verification strategies without regenerating
- **Resource efficiency**: Generation uses multiple GPUs in parallel; grading can run on fewer resources
- **Iteration**: Verification logic can be refined independently of the expensive generation process

**Sources:** [README.md:49-74](), [evals/gen_vllm.py:1-158](), [evals/grade.py:1-256]()

## Two-Phase Execution Model

```mermaid
graph TB
    subgraph Phase1["Phase 1: Generation (gen_vllm.py)"]
        TASKS["TASKS list<br/>(9 benchmark configs)"]
        LOAD["load_samples()<br/>Read Parquet files"]
        TEMPLATE["PROMPT_TEMPLATE<br/>Apply formatting"]
        SPLIT["split_seeds()<br/>Distribute N seeds"]
        WORKER["worker_process()<br/>Per-GPU execution"]
        VLLM["LLM.chat()<br/>vLLM inference"]
    end
    
    subgraph Phase2["Phase 2: Grading (grade.py)"]
        PROCESS["process_jsonl_file()<br/>Parse JSONL"]
        RULE["grade_answer_verl()<br/>Rule-based check"]
        MODEL["vllm_model.generate()<br/>CompassVerifier-3B"]
        METRICS["Compute metrics<br/>mean_score, best_score"]
        JSON["grading_results.json"]
    end
    
    subgraph Storage["Intermediate Storage"]
        JSONL["*.jsonl files<br/>(per benchmark)"]
    end
    
    TASKS --> LOAD
    LOAD --> TEMPLATE
    TEMPLATE --> SPLIT
    SPLIT --> WORKER
    WORKER --> VLLM
    VLLM --> JSONL
    
    JSONL --> PROCESS
    PROCESS --> RULE
    RULE -->|"Failed checks"| MODEL
    RULE -->|"Passed checks"| METRICS
    MODEL --> METRICS
    METRICS --> JSON
```

**Execution Independence:** Each phase runs as a standalone script. Phase 1 can be skipped if pre-generated JSONL files exist (downloadable from Google Drive). Phase 2 requires only the JSONL files and does not need access to the original models.

**Sources:** [evals/gen_vllm.py:111-158](), [evals/grade.py:240-254]()

## Data Flow Architecture

### Stage-by-Stage Processing

```mermaid
flowchart LR
    subgraph Input["Input Data (data/)"]
        P1["AIME24/test.parquet"]
        P2["MATH-500/test.parquet"]
        PN["...9 benchmarks total"]
    end
    
    subgraph Gen["Generation Stage"]
        LS["load_samples()<br/>Extract problems"]
        FMT["Format with<br/>PROMPT_TEMPLATE"]
        INF["vLLM parallel<br/>inference (N seeds)"]
    end
    
    subgraph Store["Storage (justrl_eval_outputs/)"]
        J1["aime24_t0.7_p0.9_n32-MNT31744.jsonl"]
        J2["math-500_t0.7_p0.9_n4-MNT31744.jsonl"]
        JN["...JSONL per benchmark"]
    end
    
    subgraph Grade["Grading Stage"]
        PARSE["process_jsonl_file()<br/>Group by example_id"]
        VER["Hybrid verification<br/>Rule + Model"]
        AGG["Aggregate metrics<br/>per benchmark"]
    end
    
    subgraph Output["Output"]
        RES["grading_results.json<br/>(all benchmarks)"]
    end
    
    P1 & P2 & PN --> LS
    LS --> FMT
    FMT --> INF
    INF --> J1 & J2 & JN
    J1 & J2 & JN --> PARSE
    PARSE --> VER
    VER --> AGG
    AGG --> RES
```

**Data Transformations:**

1. **Parquet → Python dict list**: [gen_vllm.py:37-59]() reads benchmark files and extracts `prompt` and `answer` fields
2. **Problem → Chat messages**: [gen_vllm.py:26]() applies `PROMPT_TEMPLATE` and [gen_vllm.py:93-94]() converts to chat format
3. **vLLM outputs → JSONL records**: [gen_vllm.py:96-104]() creates structured records with `example_id`, `seed`, `response`
4. **JSONL → Evaluation matrix**: [grade.py:77-92]() groups responses by problem ID for scoring
5. **Scores → Metrics**: [grade.py:219-231]() computes aggregate statistics

**Sources:** [evals/gen_vllm.py:37-59](), [evals/gen_vllm.py:111-154](), [evals/grade.py:77-238]()

## Parallelization Strategy

### Multi-GPU Generation

```mermaid
graph TB
    subgraph Config["Configuration (gen_vllm.py)"]
        AW["available_workers = [0,1,2,3,4,5,6,7]<br/>List of GPU IDs"]
        N["N generations per problem<br/>(32 for competitions, 4 for standard)"]
        SEEDS["random_seeds = random.sample()<br/>Generate N unique seeds"]
    end
    
    subgraph Distribution["Seed Distribution (split_seeds)"]
        S0["GPU 0: seeds[0::8]<br/>(0, 8, 16, 24)"]
        S1["GPU 1: seeds[1::8]<br/>(1, 9, 17, 25)"]
        S2["GPU 2: seeds[2::8]<br/>(2, 10, 18, 26)"]
        S7["GPU 7: seeds[7::8]<br/>(7, 15, 23, 31)"]
    end
    
    subgraph Execution["Parallel Execution (ProcessPoolExecutor)"]
        W0["worker_process(samples, seeds, gpu_id=0)<br/>CUDA_VISIBLE_DEVICES=0"]
        W1["worker_process(samples, seeds, gpu_id=1)<br/>CUDA_VISIBLE_DEVICES=1"]
        W7["worker_process(samples, seeds, gpu_id=7)<br/>CUDA_VISIBLE_DEVICES=7"]
    end
    
    subgraph Model["Per-Worker vLLM Instance"]
        L0["LLM(model=NAME)<br/>Exclusive GPU 0"]
        L1["LLM(model=NAME)<br/>Exclusive GPU 1"]
        L7["LLM(model=NAME)<br/>Exclusive GPU 7"]
    end
    
    AW --> S0 & S1 & S2 & S7
    N --> SEEDS
    SEEDS --> S0 & S1 & S2 & S7
    
    S0 --> W0
    S1 --> W1
    S7 --> W7
    
    W0 --> L0
    W1 --> L1
    W7 --> L7
    
    L0 & L1 & L7 --> AGG["Aggregate all_results<br/>(len(samples) × N records)"]
```

**Parallelization Mechanics:**

- **Round-robin distribution**: [gen_vllm.py:62-67]() implements `split_seeds()` to assign seeds modulo worker count
- **Process isolation**: [gen_vllm.py:80]() sets `CUDA_VISIBLE_DEVICES` to ensure each worker sees only its assigned GPU
- **Independent model instances**: [gen_vllm.py:83]() creates separate `LLM` objects per process to avoid memory conflicts
- **Synchronous collection**: [gen_vllm.py:142-146]() waits for all workers using `concurrent.futures.as_completed()`

**Sources:** [evals/gen_vllm.py:62-67](), [evals/gen_vllm.py:73-105](), [evals/gen_vllm.py:139-146]()

### Batch Processing in Grading

The grading phase uses a different parallelization strategy optimized for verification:

1. **Sequential rule-based checking**: [grade.py:166-179]() iterates through responses, collecting failures
2. **Batch model verification**: [grade.py:184-190]() processes all failures in a single GPU batch using vLLM
3. **Result merging**: [grade.py:207-216]() combines rule-based and model-based scores

This hybrid approach minimizes GPU usage since most answers are verified by fast rule-based checks [grade.py:169]().

**Sources:** [evals/grade.py:148-216]()

## Component Interaction

### Module Responsibilities

```mermaid
graph TB
    subgraph GenVLLM["gen_vllm.py (Generation)"]
        MAIN_GEN["main()<br/>Orchestrates per-task generation"]
        LOAD_SAMPLES["load_samples(filepath)<br/>Parquet → dict list"]
        SPLIT["split_seeds(seeds, num_workers)<br/>Round-robin distribution"]
        WORKER["worker_process(args_tuple)<br/>GPU-isolated inference"]
    end
    
    subgraph Utils["utils.py (Verification)"]
        GRADE_VERL["grade_answer_verl(response, gt)<br/>String normalization + comparison"]
        NORM["extract_answer()<br/>Parse boxed{} answers"]
        SYM["SymPy comparison<br/>Mathematical equivalence"]
    end
    
    subgraph Grade["grade.py (Evaluation)"]
        MAIN_GRADE["main()<br/>Process all JSONL files"]
        PROCESS["process_jsonl_file(file_name)<br/>Group responses by example_id"]
        GRADE_FILE["grade_file(file_path)<br/>Compute metrics for one benchmark"]
        CV["CV_PROMPT + vllm_model<br/>Model-based verification"]
    end
    
    subgraph VLLM["vLLM Library"]
        LLM_CLASS["LLM class<br/>Model loading + inference"]
        SAMPLING["SamplingParams<br/>temperature, top_p, seed"]
    end
    
    MAIN_GEN --> LOAD_SAMPLES
    MAIN_GEN --> SPLIT
    MAIN_GEN --> WORKER
    WORKER --> LLM_CLASS
    WORKER --> SAMPLING
    
    MAIN_GRADE --> PROCESS
    MAIN_GRADE --> GRADE_FILE
    GRADE_FILE --> GRADE_VERL
    GRADE_FILE --> CV
    CV --> LLM_CLASS
    
    GRADE_VERL --> NORM
    GRADE_VERL --> SYM
```

**Dependency Flow:**

- `gen_vllm.py` depends only on vLLM and standard libraries
- `grade.py` imports `grade_answer_verl` from `utils.py` at [grade.py:2]()
- `utils.py` provides self-contained verification logic (referenced but not shown in the provided files)

**Configuration Points:**

| Component | Configuration | Location |
|-----------|--------------|----------|
| Model selection | `NAME` variable | [gen_vllm.py:27](), [grade.py:36]() |
| Worker allocation | `available_workers` list | [gen_vllm.py:112]() |
| Sampling parameters | `TEMPERATURE`, `TOP_P`, `MAX_TOKENS` | [gen_vllm.py:29-30]() |
| Benchmark suite | `TASKS` list (9 benchmarks) | [gen_vllm.py:15-25]() |
| Verifier model | `model_name` (CompassVerifier-3B) | [grade.py:40]() |

**Sources:** [evals/gen_vllm.py:14-32](), [evals/grade.py:1-50](), [evals/grade.py:103-238]()

## Storage Architecture

### Directory Structure

```
justrl_eval_outputs/
├── {MODEL_NAME}/                     # One directory per model
│   ├── {benchmark}_t{T}_p{P}_n{N}-MNT{MT}.jsonl  # Generation outputs
│   └── grading_results.json          # Aggregate metrics
```

**Filename Encoding:**

The JSONL filenames encode all generation hyperparameters for reproducibility:
- `{benchmark}`: Task name (e.g., `aime24`, `math-500`)
- `t{T}`: Temperature value (e.g., `t0.7`)
- `p{P}`: Top-p sampling value (e.g., `p0.9`)
- `n{N}`: Number of generations per problem (e.g., `n32`)
- `MNT{MT}`: Max new tokens (e.g., `MNT31744`)

Constructed at [gen_vllm.py:122](): `f"{task_name.lower()}_t{TEMPERATURE}_p{TOP_P}_n{N}-MNT{MAX_TOKENS}.jsonl"`

Parsed at [grade.py:94-101]() using regex: `r"_t(?P<temperature>[\d.]+)_p(?P<top_p>[\d.]+)_n(?P<n>\d+)-MNT(?P<max_tokens>\d+)"`

**Sources:** [evals/gen_vllm.py:31-32](), [evals/gen_vllm.py:122](), [evals/grade.py:94-101]()

### JSONL Record Schema

Each line in the JSONL files represents one generation:

```json
{
  "example_id": 0,
  "prompt": "Problem statement with \\boxed{} instruction...",
  "answer": "Ground truth answer",
  "seed": 42,
  "response": "Model's full response text..."
}
```

Created at [gen_vllm.py:96-104](), processed at [grade.py:77-92]()

**Key Design Decisions:**

1. **Per-problem grouping**: [grade.py:86-91]() dynamically extends the results list to accommodate any number of problems
2. **Seed tracking**: Enables reproducibility and identification of which GPU generated each response
3. **Full response storage**: Allows post-hoc analysis and re-grading without regeneration

**Sources:** [evals/gen_vllm.py:96-104](), [evals/grade.py:77-92]()

### Metrics Output Schema

The `grading_results.json` file contains one object per benchmark:

```json
{
  "hyperparameters": {
    "task_name": "aime24",
    "temperature": "0.7",
    "top_p": "0.9",
    "n": "32",
    "max_tokens": "31744"
  },
  "mean_score": 0.526,
  "best_score": 0.867,
  "distinct_4gram": 0.743,
  "solve_none": 4,
  "solve_all": 12,
  "avg_output_length": 1523,
  "format_error_rollouts": 8
}
```

Computed at [grade.py:122-131](), populated at [grade.py:219-231](), saved at [grade.py:248-251]()

For detailed metrics definitions, see [Evaluation Metrics and Results](#6).

**Sources:** [evals/grade.py:103-238](), [evals/grade.py:240-251]()

---

# Page: Generation Phase

# Generation Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/gen_vllm.py](evals/gen_vllm.py)

</details>



## Purpose and Scope

The Generation Phase is the first stage of the JustRL evaluation pipeline, implemented in [evals/gen_vllm.py](). This phase takes mathematical reasoning problems from benchmark datasets and produces candidate solutions using JustRL models deployed via vLLM. The system generates multiple independent solutions per problem (N=4 to N=32 depending on the benchmark) using different random seeds, enabling statistical analysis of model performance.

This document covers model initialization, parallel GPU processing, prompt engineering, and output file generation. For information about how generated solutions are evaluated, see [Grading Phase](#3.2). For details about the benchmark datasets consumed by this phase, see [Mathematical Benchmarks](#4).

**Sources**: [evals/gen_vllm.py](), [README.md:24-48]()

---

## System Overview

The generation phase orchestrates parallel inference across multiple GPUs, distributing random seeds to workers and aggregating results into structured JSONL files.

```mermaid
flowchart TD
    subgraph Input["Input Sources"]
        TASKS["TASKS list<br/>(9 benchmarks)"]
        PARQUET["*.parquet files<br/>in data/ directory"]
    end
    
    subgraph Config["Configuration"]
        NAME["NAME: model path"]
        PARAMS["TEMPERATURE=0.7<br/>TOP_P=0.9<br/>MAX_TOKENS=31744"]
        TEMPLATE["PROMPT_TEMPLATE"]
    end
    
    subgraph MainLoop["main() function"]
        LOAD["load_samples()<br/>Read parquet"]
        FORMAT["Apply PROMPT_TEMPLATE<br/>to each sample"]
        SPLIT["split_seeds()<br/>Distribute N seeds<br/>round-robin"]
    end
    
    subgraph Workers["ProcessPoolExecutor"]
        W0["worker_process()<br/>GPU 0"]
        W1["worker_process()<br/>GPU 1"]
        W2["worker_process()<br/>GPU 2"]
    end
    
    subgraph Inference["vLLM Inference"]
        LLM["LLM(model=NAME)"]
        CHAT["llm.chat()<br/>with SamplingParams"]
    end
    
    subgraph Output["Output Files"]
        JSONL["OUT_DIR/<br/>benchmark_t0.7_p0.9_nN-MNT31744.jsonl"]
    end
    
    TASKS --> MainLoop
    PARQUET --> LOAD
    Config --> MainLoop
    
    LOAD --> FORMAT
    FORMAT --> SPLIT
    SPLIT --> W0 & W1 & W2
    
    W0 & W1 & W2 --> LLM
    LLM --> CHAT
    CHAT --> JSONL
    
    style MainLoop fill:#f9f9f9
    style Workers fill:#f0f0f0
    style Inference fill:#e8e8e8
```

**Diagram: Generation Phase Data Flow** - Shows how configuration, datasets, and parallel workers coordinate to produce output files.

**Sources**: [evals/gen_vllm.py:1-158]()

---

## Task Configuration

The generation phase processes nine mathematical benchmarks sequentially, each with specific configuration parameters defined in the `TASKS` list.

### Task Definitions

| Benchmark | Path | Generations (N) | Problem Count |
|-----------|------|----------------|---------------|
| AIME24 | `data/AIME24/test.parquet` | 32 | 30 |
| AIME25 | `data/AIME25/test.parquet` | 32 | ~30 |
| AMC23 | `data/AMC23/test.parquet` | 32 | ~40 |
| MATH-500 | `data/MATH-500/test.parquet` | 4 | 500 |
| Minerva | `data/Minerva/test.parquet` | 4 | ~1000 |
| Olympiad-Bench | `data/Olympiad-Bench/test.parquet` | 4 | ~100 |
| BRUMO25 | `data/BRUMO25/test.parquet` | 32 | ~85 |
| CMIMC25 | `data/CMIMC25/test.parquet` | 32 | ~87 |
| HMMT25 | `data/HMMT25/test.parquet` | 32 | ~96 |

Competition benchmarks (AIME, AMC, BRUMO, CMIMC, HMMT) use N=32 generations for statistical confidence in measuring rare events (correct solutions to hard problems). Standard benchmarks (MATH-500, Minerva, Olympiad-Bench) use N=4 for computational efficiency since they contain more problems.

The `main()` function [evals/gen_vllm.py:111-155]() iterates through the `TASKS` list [evals/gen_vllm.py:15-25](), processing each benchmark independently with isolated output files.

**Sources**: [evals/gen_vllm.py:15-25](), [evals/gen_vllm.py:111-119]()

---

## Data Loading and Schema Handling

The `load_samples()` function [evals/gen_vllm.py:37-59]() reads Parquet files and extracts problem statements with ground truth answers. The function handles two different schema formats to accommodate datasets from different sources.

```mermaid
flowchart LR
    subgraph Parquet["Parquet File"]
        DF["pd.read_parquet()"]
    end
    
    subgraph SchemaCheck["Schema Detection"]
        CHECK{"Filename contains<br/>BRUMO25/CMIMC25/HMMT25?"}
    end
    
    subgraph Schema1["Recent Competition Format"]
        P1["problem field"]
        A1["answer field"]
    end
    
    subgraph Schema2["Standard Format"]
        P2["prompt[0]['content']"]
        A2["reward_model['ground_truth']"]
    end
    
    subgraph Output["Sample Dictionary"]
        DICT["example_id: int<br/>prompt: str<br/>answer: str"]
    end
    
    DF --> CHECK
    CHECK -->|"Yes"| Schema1
    CHECK -->|"No"| Schema2
    Schema1 --> DICT
    Schema2 --> DICT
    
    style Schema1 fill:#f9f9f9
    style Schema2 fill:#f0f0f0
```

**Diagram: Schema Handling Logic** - The system automatically detects dataset format based on filename and extracts problem/answer pairs accordingly.

### Standard Format (AIME, AMC, MATH-500, etc.)

For most benchmarks, problems are stored in a nested structure:
- Problem text: `df.at[i, "prompt"][0]["content"]` [evals/gen_vllm.py:53]()
- Ground truth: `df.at[i, "reward_model"]["ground_truth"]` [evals/gen_vllm.py:54]()

### Recent Competition Format (BRUMO25, CMIMC25, HMMT25)

For recent competition datasets, a simplified schema is used:
- Problem text: `df.at[i, "problem"]` [evals/gen_vllm.py:44]()
- Ground truth: `df.at[i, "answer"]` [evals/gen_vllm.py:45]()

The conditional logic [evals/gen_vllm.py:40-57]() ensures consistent output format regardless of input schema, with all samples normalized to the same dictionary structure containing `example_id`, `prompt`, and `answer` keys.

**Sources**: [evals/gen_vllm.py:37-59]()

---

## Prompt Template Application

After loading raw problem statements, the system applies a standardized prompt template that instructs the model to use step-by-step reasoning and format answers with LaTeX `\boxed{}` notation.

### Template Structure

The `PROMPT_TEMPLATE` [evals/gen_vllm.py:26]() is defined as:

```
{problem} Please reason step by step, and put your final answer within \boxed{{}}.
```

This template is applied to every problem across all benchmarks [evals/gen_vllm.py:128-129]():

```python
for sample in samples:
    sample["prompt"] = PROMPT_TEMPLATE.format(problem=sample["prompt"])
```

The template serves three critical functions:

1. **Reasoning Elicitation**: The phrase "Please reason step by step" encourages chain-of-thought reasoning, which improves solution quality on mathematical problems
2. **Answer Format Standardization**: The `\boxed{}` instruction ensures answers are machine-parseable during the grading phase
3. **Consistency**: Using the same template across all benchmarks eliminates confounding variables in performance comparisons

### Example Transformation

Before template application:
```
Find the number of ordered pairs of positive integers (a,b) such that a+b=1000...
```

After template application:
```
Find the number of ordered pairs of positive integers (a,b) such that a+b=1000... Please reason step by step, and put your final answer within \boxed{}.
```

The formatted prompt is printed for verification [evals/gen_vllm.py:131-133]() before generation begins.

**Sources**: [evals/gen_vllm.py:26](), [evals/gen_vllm.py:128-133]()

---

## Parallel Processing Architecture

The generation phase employs a multi-GPU parallelization strategy using Python's `concurrent.futures.ProcessPoolExecutor` to maximize throughput and minimize wall-clock time.

```mermaid
flowchart TD
    subgraph Main["Main Process"]
        SEEDS["Generate N random seeds<br/>random.sample(range(2**31-1), N)"]
        SPLITFN["split_seeds(seeds, num_workers)"]
    end
    
    subgraph Distribution["Seed Distribution (Round-Robin)"]
        C0["Chunk 0: [0, 3, 6, 9, ...]"]
        C1["Chunk 1: [1, 4, 7, 10, ...]"]
        C2["Chunk 2: [2, 5, 8, 11, ...]"]
    end
    
    subgraph Executor["ProcessPoolExecutor"]
        direction TB
        E["max_workers = len(available_workers)"]
        SUBMIT["ex.submit(worker_process, args)"]
    end
    
    subgraph W0["Worker Process 0"]
        ENV0["CUDA_VISIBLE_DEVICES=0"]
        VLLM0["LLM(model=NAME)"]
        LOOP0["for seed in chunk[0]:<br/>  llm.chat(...)"]
    end
    
    subgraph W1["Worker Process 1"]
        ENV1["CUDA_VISIBLE_DEVICES=1"]
        VLLM1["LLM(model=NAME)"]
        LOOP1["for seed in chunk[1]:<br/>  llm.chat(...)"]
    end
    
    subgraph W2["Worker Process 2"]
        ENV2["CUDA_VISIBLE_DEVICES=2"]
        VLLM2["LLM(model=NAME)"]
        LOOP2["for seed in chunk[2]:<br/>  llm.chat(...)"]
    end
    
    subgraph Aggregation["Result Aggregation"]
        FUTURES["concurrent.futures.as_completed()"]
        EXTEND["all_results.extend(fut.result())"]
    end
    
    SEEDS --> SPLITFN
    SPLITFN --> C0 & C1 & C2
    
    C0 --> E
    C1 --> E
    C2 --> E
    
    E --> SUBMIT
    
    SUBMIT --> W0
    SUBMIT --> W1
    SUBMIT --> W2
    
    W0 --> FUTURES
    W1 --> FUTURES
    W2 --> FUTURES
    
    FUTURES --> EXTEND
    
    style Main fill:#f9f9f9
    style Distribution fill:#f0f0f0
    style Executor fill:#e8e8e8
```

**Diagram: Parallel Processing Architecture** - Shows how seeds are distributed across worker processes, each with exclusive GPU access.

### Worker Configuration

The `available_workers` list [evals/gen_vllm.py:112]() defines GPU indices available for parallel execution. By default:

```python
available_workers = [0,1,2,3,4,5,6,7]  # 8 GPUs
num_workers = len(available_workers)
```

Each worker index corresponds to a GPU device ID that will be set via `CUDA_VISIBLE_DEVICES` within the worker process [evals/gen_vllm.py:80]().

### Seed Distribution Strategy

The `split_seeds()` function [evals/gen_vllm.py:62-67]() implements round-robin distribution:

1. Create `num_workers` empty chunks
2. Iterate through seeds with enumeration
3. Assign seed at index `idx` to chunk `idx % num_workers`

This ensures balanced workload: if N=32 and num_workers=8, each worker processes exactly 4 seeds. The round-robin strategy prevents GPU idle time and ensures deterministic seed-to-GPU mapping.

### Worker Process Execution

Each `worker_process()` [evals/gen_vllm.py:73-105]() receives:
- `samples`: Full list of problems (shared across all workers)
- `seed_list`: Worker-specific subset of seeds
- `gpu_id`: GPU device index for `CUDA_VISIBLE_DEVICES`

The worker sets its GPU environment [evals/gen_vllm.py:80](), loads the model [evals/gen_vllm.py:83](), and iterates through assigned seeds [evals/gen_vllm.py:86-104](), generating responses for all problems with each seed.

**Sources**: [evals/gen_vllm.py:62-67](), [evals/gen_vllm.py:73-105](), [evals/gen_vllm.py:112](), [evals/gen_vllm.py:139-146]()

---

## vLLM Model Initialization

Within each worker process, the system initializes a vLLM inference engine for efficient batched generation.

### Model Loading

```python
llm = LLM(model=NAME, enforce_eager=True)
```

The `LLM` object [evals/gen_vllm.py:83]() is instantiated with:
- `model=NAME`: Hugging Face model identifier (e.g., `"hbx/JustRL-DeepSeek-1.5B"`)
- `enforce_eager=True`: Disables CUDA graph caching for deterministic behavior

The `NAME` variable [evals/gen_vllm.py:27]() is configured globally and can be set to either:
- `"hbx/JustRL-DeepSeek-1.5B"`
- `"hbx/JustRL-Nemotron-1.5B"`

Both models use identical inference parameters, demonstrating the robustness of the evaluation approach.

### Process Isolation

Each worker process operates in complete isolation:
- Exclusive GPU access via `CUDA_VISIBLE_DEVICES` [evals/gen_vllm.py:80]()
- Independent vLLM instance to prevent memory conflicts
- No shared state between workers except read-only sample data

This architecture eliminates race conditions and enables true parallel processing without inter-process communication overhead.

**Sources**: [evals/gen_vllm.py:27](), [evals/gen_vllm.py:80](), [evals/gen_vllm.py:83]()

---

## Sampling Configuration

The generation process uses nucleus sampling with fixed hyperparameters across all benchmarks and models.

### SamplingParams Specification

For each seed, a `SamplingParams` object [evals/gen_vllm.py:87-92]() is constructed:

```python
sampling = SamplingParams(
    temperature=TEMPERATURE,  # 0.7
    top_p=TOP_P,              # 0.9
    max_tokens=MAX_TOKENS,    # 31744
    seed=seed,
)
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temperature` | 0.7 | Controls randomness; higher values increase diversity |
| `top_p` | 0.9 | Nucleus sampling threshold; samples from top 90% probability mass |
| `max_tokens` | 31744 | Maximum response length; accommodates long reasoning chains |
| `seed` | Variable | Ensures reproducibility; different seed per generation |

### Hyperparameter Rationale

The fixed configuration [evals/gen_vllm.py:28-30]() balances:
- **Diversity** (temperature=0.7): Sufficient randomness for N independent generations while maintaining coherence
- **Quality** (top_p=0.9): Prevents degenerate sampling from low-probability tokens
- **Completeness** (max_tokens=31744): Large context window supports extended mathematical reasoning without truncation

The same parameters are used for both JustRL-DeepSeek-1.5B and JustRL-Nemotron-1.5B, demonstrating "simplicity at scale" - no per-model tuning required.

**Sources**: [evals/gen_vllm.py:28-30](), [evals/gen_vllm.py:87-92]()

---

## Inference Execution

After configuration, the worker process performs batched inference over all problems for each assigned seed.

```mermaid
sequenceDiagram
    participant Worker as "worker_process()"
    participant Seeds as "seed_list"
    participant LLM as "vLLM Engine"
    participant Batch as "llm.chat()"
    
    Worker->>Seeds: "for seed in seed_list:"
    Seeds->>Worker: "seed=42"
    
    Worker->>Worker: "Create SamplingParams(seed=42)"
    
    Worker->>Worker: "Format messages list:<br/>[[{'role': 'user', 'content': prompt}], ...]"
    
    Worker->>Batch: "llm.chat(messages, sampling, use_tqdm=True)"
    
    Batch->>LLM: "Batched inference:<br/>Process all problems in parallel"
    
    LLM->>Batch: "outputs: List[RequestOutput]"
    
    Batch->>Worker: "Return outputs"
    
    Worker->>Worker: "Extract text:<br/>out.outputs[0].text"
    
    Worker->>Worker: "Append to results:<br/>{'example_id', 'prompt', 'answer', 'seed', 'response'}"
    
    Worker->>Seeds: "Next seed"
```

**Diagram: Inference Execution Sequence** - Shows the flow from seed iteration through batched generation to result accumulation.

### Message Formatting

Problems are formatted as chat messages [evals/gen_vllm.py:93]():

```python
messages = [[{"role": "user", "content": s["prompt"]}] for s in samples]
```

Each problem becomes a single-turn conversation with the user role, compatible with the chat template of both JustRL models.

### Batched Generation

The `llm.chat()` method [evals/gen_vllm.py:94]() processes all problems simultaneously:
- Batched inference for GPU efficiency
- `use_tqdm=True` displays progress bar per seed
- Returns `List[RequestOutput]` matching input order

### Result Accumulation

For each problem-output pair [evals/gen_vllm.py:95-104](), the worker constructs a result dictionary containing:
- `example_id`: Problem index from original dataset
- `prompt`: Full prompt text (with template applied)
- `answer`: Ground truth answer from dataset
- `seed`: Random seed used for this generation
- `response`: Model-generated solution text

All results are accumulated in a flat list returned to the main process [evals/gen_vllm.py:105]().

**Sources**: [evals/gen_vllm.py:86-105]()

---

## Output File Generation

After all workers complete, the main process aggregates results and writes them to structured JSONL files.

### Filename Encoding

Output filenames [evals/gen_vllm.py:122]() encode all generation parameters:

```
{benchmark}_t{temperature}_p{top_p}_n{N}-MNT{max_tokens}.jsonl
```

Example: `aime24_t0.7_p0.9_n32-MNT31744.jsonl`

This encoding ensures:
- **Unambiguous identification** of experimental configuration
- **Reproducibility** by preserving all hyperparameters in filename
- **Easy comparison** of different configurations via filename sorting

### Output Directory Structure

Files are written to `justrl_eval_outputs/{model_name}/` [evals/gen_vllm.py:31-32]():

```
justrl_eval_outputs/
├── JustRL-DeepSeek-1.5B/
│   ├── aime24_t0.7_p0.9_n32-MNT31744.jsonl
│   ├── aime25_t0.7_p0.9_n32-MNT31744.jsonl
│   └── ...
└── JustRL-Nemotron-1.5B/
    ├── aime24_t0.7_p0.9_n32-MNT31744.jsonl
    └── ...
```

### JSONL Format

Each line in the output file is a JSON object [evals/gen_vllm.py:151-153]():

```json
{
  "example_id": 0,
  "prompt": "Problem text... Please reason step by step, and put your final answer within \\boxed{}.",
  "answer": "Expected answer",
  "seed": 123456789,
  "response": "Let's solve this step by step...\n\nTherefore, the answer is \\boxed{42}."
}
```

The file contains `len(samples) × N` lines, with one entry per (problem, seed) combination. The order preserves example_id grouping but may interleave seeds depending on worker completion order.

### Verification Output

After writing, the system logs summary statistics [evals/gen_vllm.py:148]():

```
Total generations collected for {task_name}: {len(all_results)}
Saved results for {task_name} to {out_path}
```

This confirms the expected total: for AIME24 with 30 problems and N=32, the output contains exactly 960 generations.

**Sources**: [evals/gen_vllm.py:31-32](), [evals/gen_vllm.py:122](), [evals/gen_vllm.py:148-154]()

---

## Code Entity Reference

The following table maps high-level concepts to specific code constructs in [evals/gen_vllm.py]():

| Concept | Code Entity | Line(s) | Type |
|---------|-------------|---------|------|
| Task definitions | `TASKS` | [15-25]() | Global constant |
| Model identifier | `NAME` | [27]() | Global constant |
| Generation parameters | `TEMPERATURE`, `TOP_P`, `MAX_TOKENS` | [28-30]() | Global constants |
| Prompt template | `PROMPT_TEMPLATE` | [26]() | Global constant |
| Output directory | `OUT_DIR` | [31-32]() | Path object |
| Dataset loading | `load_samples()` | [37-59]() | Function |
| Seed distribution | `split_seeds()` | [62-67]() | Function |
| Worker process | `worker_process()` | [73-105]() | Function |
| Main orchestration | `main()` | [111-155]() | Function |
| vLLM initialization | `LLM(model=NAME, enforce_eager=True)` | [83]() | vLLM class |
| Sampling configuration | `SamplingParams(...)` | [87-92]() | vLLM class |
| Batched inference | `llm.chat(messages, sampling, ...)` | [94]() | Method call |
| Parallel execution | `ProcessPoolExecutor` | [142]() | Context manager |

**Sources**: [evals/gen_vllm.py:1-158]()

---

## Performance Characteristics

The parallel processing architecture achieves high throughput through efficient resource utilization:

| Configuration | Wall-Clock Time (AIME24, 30 problems × 32 generations) |
|---------------|--------------------------------------------------------|
| 1 GPU | ~40 minutes (sequential processing) |
| 8 GPUs | ~5 minutes (8× parallelism with minimal overhead) |

### Scaling Properties

- **Linear scaling** with number of GPUs up to N workers (one per seed)
- **Memory isolation** prevents OOM errors from concurrent vLLM instances
- **Deterministic results** via fixed seed-to-GPU mapping
- **Minimal overhead** from ProcessPoolExecutor and result aggregation

The round-robin seed distribution ensures balanced load: with N=32 and 8 GPUs, each GPU processes exactly 4 seeds. If N is not evenly divisible by num_workers, some workers handle one additional seed, causing negligible imbalance.

**Sources**: [evals/gen_vllm.py:62-67](), [evals/gen_vllm.py:139-146]()

---

## Integration with Grading Phase

The JSONL output files produced by the generation phase serve as input to the grading phase [evals/grade.py](). The shared schema ensures seamless integration:

1. **example_id**: Links generations to ground truth answers
2. **response**: Contains model-generated solution text for parsing
3. **answer**: Provides expected answer for verification
4. **seed**: Enables per-seed analysis and debugging

For details on how these fields are processed during evaluation, see [Grading Phase](#3.2) and [Hybrid Verification System](#3.3).

**Sources**: [evals/gen_vllm.py:95-104](), [README.md:52-74]()

---

# Page: Grading Phase

# Grading Phase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/grade.py](evals/grade.py)

</details>



## Purpose and Scope

The grading phase evaluates the correctness of generated mathematical solutions produced by [Generation Phase](#3.1). This phase is implemented in [evals/grade.py](evals/grade.py) and processes JSONL files containing model responses, applies a hybrid verification strategy, and produces comprehensive evaluation metrics.

For information about the underlying verification algorithms, see [Hybrid Verification System](#3.3). For details on the metrics computed and their interpretation, see [Evaluation Metrics and Results](#6).

**Sources**: evals/grade.py, README.md

---

## System Overview

The grading system operates as a batch processor that iterates through evaluation outputs, applies verification strategies, and aggregates results into structured metrics. The core workflow consists of input parsing, two-tiered verification, metric computation, and JSON output generation.

### Grading Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Input Layer"
        JSONL["JSONL Files<br/>(*.jsonl)"]
        PARAMS["parse_hyperparameters_from_filename()"]
        LOADER["process_jsonl_file()"]
    end
    
    subgraph "Verification Layer"
        RULE["grade_answer_verl()<br/>(Rule-Based)"]
        MODEL["CompassVerifier-3B<br/>(Model-Based)"]
        BATCH["Batch Processing<br/>vllm_model.generate()"]
    end
    
    subgraph "Metrics Layer"
        MEAN["mean_score<br/>(avg correctness)"]
        BEST["best_score<br/>(Pass@N)"]
        DIV["distinct_4gram<br/>(diversity)"]
        SOLVE["solve_none / solve_all"]
        FORMAT["format_error_rollouts"]
    end
    
    subgraph "Output Layer"
        RESULTS["grading_results.json"]
    end
    
    JSONL --> PARAMS
    JSONL --> LOADER
    LOADER --> RULE
    RULE -->|"score = False"| MODEL
    RULE -->|"score = True"| MEAN
    MODEL --> BATCH
    BATCH --> MEAN
    
    MEAN --> RESULTS
    BEST --> RESULTS
    DIV --> RESULTS
    SOLVE --> RESULTS
    FORMAT --> RESULTS
    
    LOADER --> DIV
    LOADER --> FORMAT
```

**Sources**: evals/grade.py:1-254, README.md:105-123

---

## Input Processing

The grading system processes JSONL files produced by the generation phase, parsing both the generation hyperparameters and the response data.

### File Name Parsing

The function `parse_hyperparameters_from_filename()` [evals/grade.py:94-101]() extracts generation configuration from filenames using regex pattern matching:

```
{taskname}_t{temperature}_p{top_p}_n{n}-MNT{max_tokens}.jsonl
```

| Parameter | Description | Example |
|-----------|-------------|---------|
| `taskname` | Benchmark identifier | `aime24`, `math-500` |
| `temperature` | Sampling temperature | `0.7` |
| `top_p` | Nucleus sampling threshold | `0.9` |
| `n` | Number of generations per problem | `4`, `32` |
| `max_tokens` | Maximum response length | `31744` |

### Response Data Loading

The function `process_jsonl_file()` [evals/grade.py:77-92]() loads generation outputs into a structured format:

```mermaid
flowchart LR
    subgraph "JSONL Structure"
        EID["example_id"]
        ANS["answer<br/>(ground truth)"]
        RESP["response<br/>(model output)"]
        SEED["seed"]
    end
    
    subgraph "Parsed Structure"
        RESULTS["results[id]"]
        GT["gt: ground truth"]
        RESPS["responses: []"]
    end
    
    EID --> RESULTS
    ANS --> GT
    RESP --> RESPS
    
    RESULTS --> GT
    RESULTS --> RESPS
```

The loader dynamically expands the results list as it encounters new problem IDs, ensuring all problems are captured regardless of ordering [evals/grade.py:86-87]().

**Sources**: evals/grade.py:77-101

---

## Two-Tiered Verification Strategy

The grading system employs a hybrid verification approach that balances speed and accuracy. Rule-based verification provides fast, deterministic results for straightforward cases, while model-based verification handles complex or ambiguous answers.

### Verification Flow

```mermaid
flowchart TD
    START["Response + Ground Truth"]
    
    subgraph "Tier 1: Rule-Based"
        RULE["grade_answer_verl()<br/>(utils.py)"]
        NORM["Normalize both answers:<br/>- Remove LaTeX commands<br/>- Extract from \\boxed{}<br/>- Standardize whitespace"]
        COMP["String/Symbolic Comparison"]
    end
    
    subgraph "Tier 2: Model-Based"
        QUEUE["Accumulate Failed Cases"]
        PROMPT["CV_PROMPT.format()<br/>(lines 10-34)"]
        CHAT["model_tokenizer.apply_chat_template()"]
        INFER["vllm_model.generate()<br/>(batch processing)"]
        JUDGE["Parse judgement:<br/>A=CORRECT<br/>B=INCORRECT<br/>C=INVALID"]
    end
    
    START --> RULE
    RULE --> NORM
    NORM --> COMP
    COMP -->|"True"| PASS["score = True"]
    COMP -->|"False"| QUEUE
    
    QUEUE --> PROMPT
    PROMPT --> CHAT
    CHAT --> INFER
    INFER --> JUDGE
    JUDGE --> PASS
    
    PASS --> METRICS["Metrics Calculation"]
```

### Rule-Based Verification

The first tier applies `grade_answer_verl()` [evals/grade.py:168]() from the utils module. This function performs:

1. **LaTeX extraction**: Extracts content from `\boxed{}` commands
2. **Normalization**: Removes formatting, standardizes notation
3. **Comparison**: String matching or symbolic equivalence (if SymPy is available)

**Performance**: Fast, deterministic, handles ~70-80% of cases definitively.

### Model-Based Verification

When rule-based verification returns `False`, the response is queued for model-based verification [evals/grade.py:170-179](). The system uses **CompassVerifier-3B** [evals/grade.py:40-49](), a specialized model trained to judge mathematical answer correctness.

#### CompassVerifier Configuration

```python
model_name = "opencompass/CompassVerifier-3B"
vllm_model = LLM(model=model_name, tensor_parallel_size=1)
sampling_params = SamplingParams(temperature=0.0, max_tokens=2048)
```

The verifier operates in deterministic mode (`temperature=0.0`) to ensure consistent judgments [evals/grade.py:46-49]().

#### Verification Prompt Template

The `CV_PROMPT` [evals/grade.py:10-34]() instructs the model to:

- **Focus on final answers only**: Ignore reasoning process errors
- **Semantic equivalence**: Recognize equivalent expressions (e.g., `1/2` vs `0.5`)
- **Multiple components**: Verify all parts of multi-part answers
- **Invalid detection**: Identify incomplete or irrelevant responses
- **Return format**: Single letter `A` (correct), `B` (incorrect), or `C` (invalid)

**Performance**: Slower, GPU-intensive, but handles semantic understanding, multiple representations, and edge cases.

**Sources**: evals/grade.py:10-34, evals/grade.py:166-217

---

## Batch Processing Strategy

To minimize GPU overhead, the grading system collects all rule-based failures across all problems before invoking the model-based verifier [evals/grade.py:183-190]().

### Batching Implementation

```mermaid
graph TD
    subgraph "Collection Phase"
        LOOP["Iterate all problems<br/>all responses"]
        RULE_CHECK["Apply grade_answer_verl()"]
        COLLECT["Accumulate failures:<br/>all_model_inputs[]<br/>all_responses[]<br/>all_ground_truths[]"]
    end
    
    subgraph "Batch Inference"
        CHAT["Apply chat template<br/>to all inputs"]
        VLLM["vllm_model.generate()<br/>(single batch call)"]
        OUTPUT["Parse all judgements"]
    end
    
    subgraph "Mapping Phase"
        MAP["Map model scores<br/>back to responses"]
        COMBINE["Merge rule_based_scores<br/>+ model_based_scores"]
        FINAL["final_scores[]"]
    end
    
    LOOP --> RULE_CHECK
    RULE_CHECK -->|"False"| COLLECT
    RULE_CHECK -->|"True"| FINAL
    
    COLLECT --> CHAT
    CHAT --> VLLM
    VLLM --> OUTPUT
    OUTPUT --> MAP
    MAP --> COMBINE
    COMBINE --> FINAL
```

| Operation | Location | Description |
|-----------|----------|-------------|
| Collection | [evals/grade.py:148-180]() | Accumulate all failed cases with metadata |
| Chat Template | [evals/grade.py:185-189]() | Apply conversation format to prompts |
| Batch Generation | [evals/grade.py:190]() | Single vLLM call for all inputs |
| Score Merging | [evals/grade.py:206-216]() | Combine rule-based and model-based results |

The merging logic [evals/grade.py:209-214]() iterates through `rule_based_scores`, using those values directly when `True` and pulling from `model_based_scores` when `False`.

**Sources**: evals/grade.py:142-217

---

## Metrics Calculation

The grading system computes comprehensive evaluation metrics for each benchmark, stored in the `results` dictionary [evals/grade.py:122-131]().

### Core Metrics

```mermaid
graph LR
    subgraph "Per-Problem Scores"
        FINAL["final_scores[]<br/>(N per problem)"]
    end
    
    subgraph "Aggregation"
        AVG["avg_scores[i]<br/>= sum(scores) / N"]
        BEST_SCORE["best[i]<br/>= max(scores)"]
    end
    
    subgraph "Metrics"
        MEAN["mean_score<br/>= avg(avg_scores)"]
        BEST["best_score<br/>= avg(best)"]
        NONE["solve_none<br/>= count(avg==0)"]
        ALL["solve_all<br/>= count(avg==1)"]
    end
    
    FINAL --> AVG
    FINAL --> BEST_SCORE
    
    AVG --> MEAN
    BEST_SCORE --> BEST
    AVG --> NONE
    AVG --> ALL
```

### Metric Definitions

| Metric | Calculation | Interpretation |
|--------|-------------|----------------|
| `mean_score` | Average of per-problem average correctness [evals/grade.py:219-225]() | Overall accuracy across all generations |
| `best_score` | Average of per-problem best correctness [evals/grade.py:220]() | Pass@N accuracy (best-of-N) |
| `distinct_4gram` | Average n-gram diversity [evals/grade.py:56-75]() | Response diversity metric |
| `solve_none` | Count of problems with 0 correct [evals/grade.py:222]() | Unsolved problem count |
| `solve_all` | Count of problems with all correct [evals/grade.py:223]() | Perfectly solved count |
| `format_error_rollouts` | Count of responses without `\boxed{}` [evals/grade.py:163-164]() | Format compliance |
| `avg_output_length` | Average token count [evals/grade.py:159-162]() | Response length statistics |

### Diversity Calculation

The function `get_diverse_score()` [evals/grade.py:56-75]() implements n-gram diversity:

```python
def get_diverse_score(sequences, n=4):
    distinct_ngrams = set()
    total_ngrams = 0
    
    for seq in sequences:
        tokens = seq.split()
        for i in range(len(tokens) - n + 1):
            ngram = tuple(tokens[i:i + n])
            distinct_ngrams.add(ngram)
            total_ngrams += 1
    
    return len(distinct_ngrams) / total_ngrams if total_ngrams > 0 else 0
```

**High diversity**: Indicates varied solution approaches.  
**Low diversity**: May indicate model collapse or repetitive responses.

**Sources**: evals/grade.py:56-75, evals/grade.py:218-231

---

## Output Generation

The grading system produces a structured JSON file containing all evaluation metrics for all benchmarks processed.

### Output Structure

The `main()` function [evals/grade.py:240-254]() orchestrates the grading pipeline:

```mermaid
flowchart LR
    subgraph "Input Discovery"
        GLOB["EVAL_DIR.glob('*.jsonl')"]
    end
    
    subgraph "Per-File Processing"
        GRADE["grade_file(file_path)"]
        APPEND["all_results.append()"]
    end
    
    subgraph "Output"
        JSON["grading_results.json"]
    end
    
    GLOB --> GRADE
    GRADE --> APPEND
    APPEND --> JSON
```

### grading_results.json Schema

```json
[
  {
    "hyperparameters": {
      "task_name": "aime24",
      "temperature": "0.7",
      "top_p": "0.9",
      "n": "32",
      "max_tokens": "31744"
    },
    "mean_score": 0.5260,
    "best_score": 0.6969,
    "distinct_4gram": 0.8342,
    "solve_none": 8,
    "solve_all": 5,
    "avg_output_length": 1847.3,
    "format_error_rollouts": 23
  }
]
```

Each benchmark produces one dictionary entry in the output array [evals/grade.py:241-246]().

### Configuration Variables

| Variable | Default | Purpose |
|----------|---------|---------|
| `NAME` [evals/grade.py:36]() | `"JustRL-Nemotron-1.5B"` | Model identifier for output directory |
| `EVAL_DIR` [evals/grade.py:37]() | `Path(f"justrl_eval_outputs/{NAME}")` | Input directory path |
| `OUTPUT_FILE` [evals/grade.py:38]() | `EVAL_DIR / "grading_results.json"` | Output JSON path |

**Sources**: evals/grade.py:36-38, evals/grade.py:240-254

---

## Error Tracking and Debugging

The grading system includes optional functionality to track incorrect responses for debugging purposes.

### Incorrect Data Collection

During model-based verification, the system can optionally collect failed cases [evals/grade.py:199-204]():

```python
if not model_score:
    incorrect_data.append({
        "response": all_responses[idx][-300:],  # Last 300 chars
        "ground_truth": all_ground_truths[idx]
    })
```

This feature is commented out in production [evals/grade.py:233-236]() but can be enabled by uncommenting the file-writing code:

```python
# incorrect_file = EVAL_DIR / f"{file_path.stem}_incorrect_data.json"
# with incorrect_file.open("w", encoding="utf-8") as f:
#     json.dump(incorrect_data, f, indent=4)
```

### Response Length Tracking

If `length_tokenizer` is configured [evals/grade.py:51-54](), the system tracks token counts for response length analysis. By default, this is disabled (`length_tokenizer = None`), resulting in zero-length placeholders.

**Sources**: evals/grade.py:51-54, evals/grade.py:159-162, evals/grade.py:199-204, evals/grade.py:233-236

---

## Integration with Generation Phase

The grading phase consumes outputs from [Generation Phase](#3.1) without requiring any intermediate transformation. The JSONL format produced by `gen_vllm.py` is directly compatible with `grade.py`.

### Data Contract

| Field | Source | Usage |
|-------|--------|-------|
| `example_id` | [evals/gen_vllm.py]() | Problem identifier for grouping |
| `answer` | Ground truth from dataset | Verification target |
| `response` | Model generation | Verification subject |
| `seed` | Generation random seed | Reproducibility tracking |

The grading system is agnostic to the model used for generation, making it suitable for evaluating any mathematical reasoning model that produces the standard JSONL format.

**Sources**: evals/grade.py:77-92, README.md:49-74

---

# Page: Hybrid Verification System

# Hybrid Verification System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/grade.py](evals/grade.py)
- [evals/utils.py](evals/utils.py)

</details>



This document explains the two-tiered verification approach used by JustRL to evaluate mathematical answer correctness. The system combines fast rule-based verification with robust model-based verification to achieve both efficiency and accuracy in grading model responses.

For information about how this verification system integrates into the overall grading workflow, see [Grading Phase](#3.2). For details about the evaluation metrics computed using verification results, see [Evaluation Metrics and Results](#6).

## Purpose and Scope

The Hybrid Verification System serves as the correctness evaluator in JustRL's evaluation pipeline. It determines whether a model-generated mathematical answer matches the ground truth by:

1. **Rule-Based Verification**: Applying deterministic string normalization and symbolic computation to check answer equivalence
2. **Model-Based Verification**: Using a learned verifier (CompassVerifier-3B) to perform semantic answer comparison when rule-based methods are inconclusive
3. **Coordinated Fallback**: Combining both approaches in a two-tiered architecture that minimizes computational cost while maintaining evaluation robustness

This system operates on extracted answers (typically from LaTeX `\boxed{}` commands) and ground truth strings, producing binary correctness judgments used to compute evaluation metrics.

---

## System Architecture Overview

The hybrid verification system implements a cascade architecture where fast deterministic checks precede expensive model-based verification. This design choice reflects the observation that most mathematical answers can be verified through normalization and symbolic comparison, with semantic understanding required only for edge cases.

### Hybrid Verification Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        SOL["Model Solution<br/>(solution_str)"]
        GT["Ground Truth<br/>(ground_truth)"]
        EXT["extract_answer()<br/>evals/utils.py:480-483"]
    end
    
    subgraph "Rule-Based Verification System"
        VERL["grade_answer_verl()<br/>evals/utils.py:485-494"]
        MATHD["grade_answer_mathd()<br/>evals/utils.py:469-476"]
        SYMPY["grade_answer_sympy()<br/>evals/utils.py:430-467"]
        
        NORM_M["mathd_normalize_answer()<br/>evals/utils.py:14-25"]
        NORM_S["_normalize()<br/>evals/utils.py:258-328"]
        
        COMP["are_equal_under_sympy()<br/>evals/utils.py:354-365"]
    end
    
    subgraph "Model-Based Verification System"
        CV_CHECK{"Rule-based<br/>inconclusive?"}
        CV_PROMPT["CV_PROMPT<br/>evals/grade.py:10-34"]
        CV_MODEL["CompassVerifier-3B<br/>vLLM inference"]
        CV_PARSE["Parse A/B/C<br/>response"]
    end
    
    subgraph "Output"
        RESULT["Boolean<br/>Correctness"]
    end
    
    SOL --> EXT
    GT --> VERL
    EXT --> VERL
    
    VERL --> MATHD
    VERL --> SYMPY
    
    MATHD --> NORM_M
    SYMPY --> NORM_S
    NORM_S --> COMP
    
    VERL --> CV_CHECK
    CV_CHECK -->|"False"| CV_PROMPT
    CV_CHECK -->|"True"| RESULT
    
    CV_PROMPT --> CV_MODEL
    CV_MODEL --> CV_PARSE
    CV_PARSE --> RESULT
    
    MATHD --> RESULT
    SYMPY --> RESULT
    
    style VERL fill:#e1f5ff
    style CV_MODEL fill:#ffe1e1
    style CV_CHECK fill:#fff9e6
```

**Sources**: evals/utils.py:485-494, evals/grade.py:10-34, evals/grade.py:166-214

---

## Rule-Based Verification System

The rule-based verification system provides deterministic answer checking through a pipeline of extraction, normalization, and comparison operations. This approach handles the majority of mathematical answers efficiently without requiring GPU inference.

### Answer Extraction

Before verification, answers must be extracted from model-generated solutions. The system supports LaTeX `\boxed{}` and `\fbox{}` commands commonly used in mathematical text.

**Function**: `extract_answer` [evals/utils.py:480-483]()  
**Helper**: `last_boxed_only_string` [evals/utils.py:387-412]()  
**Helper**: `remove_boxed` [evals/utils.py:414-421]()

```mermaid
graph LR
    INPUT["Solution Text"]
    FIND["last_boxed_only_string()<br/>Find last \\boxed or \\fbox"]
    EXTRACT["remove_boxed()<br/>Extract content"]
    OUTPUT["Extracted Answer"]
    FAIL["None"]
    
    INPUT --> FIND
    FIND -->|"Found"| EXTRACT
    FIND -->|"Not found"| FAIL
    EXTRACT --> OUTPUT
    
    style FIND fill:#e1f5ff
    style EXTRACT fill:#e1f5ff
```

The extraction process searches for the **last** occurrence of `\boxed` or `\fbox` in the solution string, then uses brace-matching to extract the enclosed content. This handles nested braces correctly and ensures the final answer (not intermediate steps) is extracted.

**Sources**: evals/utils.py:387-428

### Normalization Strategies

The system employs two distinct normalization approaches, reflecting different verification philosophies:

#### MATHD Normalization

**Function**: `mathd_normalize_answer` [evals/utils.py:14-25]()  
**Helper**: `_strip_string` [evals/utils.py:27-164]()

This normalization strategy, based on Dan Hendrycks' MATH dataset code, performs structural LaTeX transformations:

| Transformation | Example | Purpose |
|----------------|---------|---------|
| Remove `\text{}` wrappers | `\text{42}` → `42` | Extract textual content |
| Fix fraction syntax | `\frac12` → `\frac{1}{2}` | Standardize fractions |
| Remove spacing commands | `\!`, `\\`, `\left`, `\right` | Normalize whitespace |
| Remove units | `42\text{ cm}` → `42` | Focus on numeric value |
| Fix square roots | `\sqrt3` → `\sqrt{3}` | Standardize root notation |
| Normalize slashes | `3/4` → `\frac{3}{4}` | Consistent fraction format |

This normalization is purely syntactic and preserves the mathematical expression structure.

**Sources**: evals/utils.py:14-164

#### Symbolic Normalization

**Function**: `_normalize` [evals/utils.py:258-328]()

This normalization strategy converts LaTeX to evaluable Python expressions for symbolic comparison:

```mermaid
graph TB
    INPUT["LaTeX Answer"]
    
    subgraph "Text Preprocessing"
        REMOVE_TEXT["Remove \\text{}"]
        REMOVE_UNITS["Remove units<br/>(cm, degree, etc.)"]
        REPLACE_WORDS["Replace words<br/>(million→*10^6)"]
    end
    
    subgraph "LaTeX Parsing"
        PARSE["_parse_latex()<br/>latex2text conversion"]
        REPLACE_SYMBOLS["Replace symbols<br/>(√→sqrt, π→pi)"]
    end
    
    subgraph "Expression Normalization"
        MIXED_NUM["_inject_implicit_mixed_number()<br/>(7 3/4 → 7+3/4)"]
        STRIP_COMMA["_strip_properly_formatted_commas()<br/>(1,000 → 1000)"]
        LOWERCASE["Convert to lowercase"]
    end
    
    OUTPUT["Normalized Expression"]
    
    INPUT --> REMOVE_TEXT
    REMOVE_TEXT --> REMOVE_UNITS
    REMOVE_UNITS --> REPLACE_WORDS
    REPLACE_WORDS --> PARSE
    PARSE --> REPLACE_SYMBOLS
    REPLACE_SYMBOLS --> MIXED_NUM
    MIXED_NUM --> STRIP_COMMA
    STRIP_COMMA --> LOWERCASE
    LOWERCASE --> OUTPUT
    
    style PARSE fill:#ffe1e1
```

The symbolic normalization pipeline converts LaTeX mathematical notation into Python-compatible expressions that can be parsed by SymPy for algebraic comparison.

**Sources**: evals/utils.py:258-328, evals/utils.py:185-200, evals/utils.py:237-244, evals/utils.py:247-255

### Symbolic Comparison

After normalization, the system uses SymPy to determine mathematical equivalence. This handles cases where answers are algebraically equal but syntactically different.

**Function**: `are_equal_under_sympy` [evals/utils.py:354-365]()  
**Helper**: `_sympy_parse` [evals/utils.py:173-182]()  
**Helper**: `should_allow_eval` [evals/utils.py:338-351]()

```mermaid
graph TB
    GT["Ground Truth<br/>(normalized)"]
    GV["Given Answer<br/>(normalized)"]
    
    CHECK["should_allow_eval()<br/>Safety check"]
    DIFF["Compute difference:<br/>(GT) - (GV)"]
    PARSE["_sympy_parse()<br/>Parse as SymPy expr"]
    SIMPLIFY["sympy.simplify()"]
    COMPARE["simplified == 0?"]
    
    TRUE["Return True"]
    FALSE["Return False"]
    
    GT --> DIFF
    GV --> DIFF
    DIFF --> CHECK
    
    CHECK -->|"Safe"| PARSE
    CHECK -->|"Unsafe<br/>(>2 vars, bad syntax)"| FALSE
    
    PARSE --> SIMPLIFY
    SIMPLIFY --> COMPARE
    
    COMPARE -->|"Yes"| TRUE
    COMPARE -->|"No"| FALSE
    
    style CHECK fill:#fff9e6
    style SIMPLIFY fill:#e1f5ff
```

The symbolic comparison creates a difference expression `(ground_truth) - (given_answer)` and simplifies it using SymPy. If the simplified result is zero, the answers are mathematically equivalent. Safety checks prevent evaluation of expressions with unknown variables or potentially problematic syntax patterns.

**Sources**: evals/utils.py:331-365, evals/utils.py:173-182

### Integrated Rule-Based Verification

The main entry point `grade_answer_verl` coordinates all rule-based verification components:

**Function**: `grade_answer_verl` [evals/utils.py:485-494]()

```mermaid
graph TB
    INPUT_SOL["solution_str"]
    INPUT_GT["ground_truth"]
    
    CHECK_GT["Ground truth<br/>empty?"]
    EXTRACT_GT["Extract from GT<br/>if \\boxed present"]
    EXTRACT_ANS["extract_answer()<br/>from solution"]
    
    CHECK_ANS["Answer<br/>extracted?"]
    
    MATHD["grade_answer_mathd()<br/>String matching"]
    SYMPY["grade_answer_sympy()<br/>Symbolic comparison"]
    
    TRUE["Return True"]
    FALSE["Return False"]
    
    INPUT_SOL --> EXTRACT_ANS
    INPUT_GT --> CHECK_GT
    
    CHECK_GT -->|"Empty"| FALSE
    CHECK_GT -->|"Not empty"| EXTRACT_GT
    
    EXTRACT_GT --> MATHD
    EXTRACT_ANS --> CHECK_ANS
    
    CHECK_ANS -->|"None"| FALSE
    CHECK_ANS -->|"Extracted"| MATHD
    
    MATHD -->|"Match"| TRUE
    MATHD -->|"No match"| SYMPY
    
    SYMPY -->|"Equal"| TRUE
    SYMPY -->|"Not equal"| FALSE
    
    style MATHD fill:#d4edda
    style SYMPY fill:#e1f5ff
```

The function implements a cascade: MATHD normalization first (fast string matching), then SymPy normalization (symbolic comparison) if needed. Either returning `True` is sufficient to mark the answer as correct.

**Sources**: evals/utils.py:485-494, evals/utils.py:469-476, evals/utils.py:430-467

---

## Model-Based Verification System

When rule-based verification is inconclusive (returns `False`), the system falls back to a learned verifier that uses semantic understanding to judge answer correctness. This handles edge cases where mathematical equivalence requires domain knowledge or contextual interpretation.

### CompassVerifier-3B Integration

**Model**: `opencompass/CompassVerifier-3B` from Hugging Face  
**Implementation**: [evals/grade.py:40-49]()

The model-based verifier is instantiated as a vLLM engine for efficient batch inference:

```python
model_name = "opencompass/CompassVerifier-3B"
model_tokenizer = AutoTokenizer.from_pretrained(model_name)
vllm_model = LLM(model=model_name, tensor_parallel_size=1)
sampling_params = SamplingParams(temperature=0.0, max_tokens=2048)
```

This configuration uses greedy decoding (`temperature=0.0`) for deterministic evaluation and allows up to 2048 tokens for the verifier's response.

**Sources**: evals/grade.py:40-49

### Verification Prompt Template

**Constant**: `CV_PROMPT` [evals/grade.py:10-34]()

The prompt template instructs CompassVerifier-3B to judge answer correctness based on specific criteria:

| Criterion | Description |
|-----------|-------------|
| **Trust standard answer** | Never question the ground truth's validity |
| **Ignore reasoning** | Only compare final answers, not solution steps |
| **Semantic equivalence** | Accept different representations of same meaning |
| **Exact multi-part matching** | All elements must match for multi-answer problems |
| **Ignore `\boxed{}`** | Focus on content, not formatting |
| **Detect invalid responses** | Identify incomplete/irrelevant/cut-off responses |

The verifier outputs one of three judgments:
- **A (CORRECT)**: Answer matches ground truth
- **B (INCORRECT)**: Answer differs from ground truth
- **C (INVALID)**: Response is malformed or incomplete

**Template Structure**:
```
<Original Question Begin>: {question}
<Original Question End>
<Standard Answer Begin>: {gold_answer}
<Standard Answer End>
<Candidate's Answer Begin>: {llm_response}
<Candidate's Answer End>
Judging the correctness of the candidate's answer:
```

**Sources**: evals/grade.py:10-34

### Batch Processing Workflow

The model-based verifier processes multiple responses in parallel to minimize GPU utilization time. This is critical because model-based verification is orders of magnitude more expensive than rule-based verification.

```mermaid
graph TB
    subgraph "Collection Phase"
        ITER["Iterate through<br/>all responses"]
        RULE["grade_answer_verl()"]
        CHECK{"Rule score<br/>= False?"}
        COLLECT["Append to<br/>all_model_inputs"]
    end
    
    subgraph "Batch Inference Phase"
        TEMPLATE["Apply chat template<br/>to each input"]
        VLLM["vllm_model.generate()<br/>batch processing"]
        PARSE["Parse A/B/C<br/>from outputs"]
    end
    
    subgraph "Score Combining Phase"
        ITERATE["Iterate through<br/>rule_based_scores"]
        USE_RULE{"Rule score<br/>= True?"}
        USE_MODEL["Use model-based<br/>score from batch"]
        FINAL["Append to<br/>final_scores"]
    end
    
    ITER --> RULE
    RULE --> CHECK
    CHECK -->|"True"| ITER
    CHECK -->|"False"| COLLECT
    COLLECT --> ITER
    
    COLLECT --> TEMPLATE
    TEMPLATE --> VLLM
    VLLM --> PARSE
    
    PARSE --> ITERATE
    ITERATE --> USE_RULE
    USE_RULE -->|"True"| FINAL
    USE_RULE -->|"False"| USE_MODEL
    USE_MODEL --> FINAL
    
    style VLLM fill:#ffe1e1
    style COLLECT fill:#fff9e6
    style USE_MODEL fill:#e1f5ff
```

**Collection Phase** [evals/grade.py:148-180](): For each response, attempt rule-based verification. If it returns `False`, store the response, question, and ground truth for model-based verification.

**Batch Inference Phase** [evals/grade.py:184-197](): Apply the chat template to all collected inputs, perform batch inference with vLLM, and parse the model's A/B/C judgments.

**Score Combining Phase** [evals/grade.py:207-214](): Iterate through rule-based scores. For responses that passed rule-based verification, use `True`. For responses that failed, use the corresponding model-based score from the batch results.

**Sources**: evals/grade.py:148-217

---

## Two-Tiered Verification Flow

The complete verification pipeline orchestrates rule-based and model-based components to balance efficiency with robustness. The design principle is that most answers can be verified quickly through normalization, with expensive model-based verification reserved for edge cases.

### Complete Verification Pipeline

```mermaid
sequenceDiagram
    participant GF as grade_file()
    participant RB as Rule-Based<br/>(grade_answer_verl)
    participant MB as Model-Based<br/>(CompassVerifier-3B)
    participant OUT as final_scores
    
    Note over GF: Process JSONL file
    
    loop For each response
        GF->>RB: grade_answer_verl(response, gt)
        
        alt Rule-based returns True
            RB-->>GF: True
            GF->>OUT: Append True
        else Rule-based returns False
            RB-->>GF: False
            Note over GF: Add to all_model_inputs
        end
    end
    
    Note over GF: All responses processed
    
    alt all_model_inputs not empty
        GF->>MB: Batch generate with vLLM
        MB-->>GF: List of A/B/C judgments
        
        loop Combine scores
            alt Rule score = True
                GF->>OUT: Append True (rule-based)
            else Rule score = False
                GF->>OUT: Append model score
            end
        end
    else all_model_inputs empty
        Note over GF: Use rule_based_scores as final_scores
    end
    
    Note over OUT: Compute metrics from final_scores
```

This sequence diagram illustrates the key optimization: rule-based verification runs sequentially for all responses (low overhead), but model-based verification batches all failures into a single GPU inference pass.

**Sources**: evals/grade.py:103-238

### Performance Characteristics

The two-tiered architecture achieves significant computational savings:

| Verification Type | Speed | Coverage | GPU Usage | Deterministic |
|-------------------|-------|----------|-----------|---------------|
| **Rule-Based** | ~1ms/response | 70-85% | None | Yes |
| **Model-Based** | ~100ms/response (batched) | 15-30% | High | No (T=0.0) |
| **Hybrid** | ~5-20ms/response (avg) | 100% | Low (batch-only) | Mostly |

The hybrid system processes most responses without GPU acceleration, invoking CompassVerifier-3B only for the subset that cannot be verified through normalization and symbolic computation. Batch processing of model-based verification amortizes the GPU inference cost.

**Sources**: README.md:105, evals/grade.py:166-217

---

## Design Rationale

The hybrid verification system reflects a deliberate design philosophy that differs from JustRL's training approach:

### Training vs. Evaluation Philosophy

**Training Verification** (Simple DAPO):
- String matching only, no SymPy
- Binary correctness with no nuance
- Optimized for speed during RL rollouts
- Intentionally minimal for training simplicity

**Evaluation Verification** (Hybrid System):
- Multi-level verification cascade
- Semantic understanding via learned verifier
- Optimized for correctness in evaluation
- Robust to answer format variations

This asymmetry demonstrates that **training simplicity does not require evaluation weakness**. The training verifier prioritizes speed and simplicity to enable high-throughput RL training, while the evaluation verifier prioritizes accuracy and robustness to fairly assess model performance.

**Sources**: README.md:39-47, README.md:149-161

### Fallback Strategy

The rule-based → model-based cascade is motivated by empirical observations:

1. **Most answers normalize cleanly**: 70-85% of mathematical answers can be verified through string normalization and SymPy comparison
2. **Edge cases require understanding**: Remaining 15-30% involve textual answers, unconventional notation, or implicit equivalences that benefit from semantic understanding
3. **GPU inference is expensive**: Model-based verification costs 100× more than rule-based verification, making selective application critical

The system defaults to deterministic rule-based verification, using the learned verifier only when deterministic methods are insufficient.

**Sources**: evals/grade.py:166-217, evals/utils.py:485-494

### Comparison with POLARIS

The JustRL evaluation system is based on the POLARIS evaluation framework with one key modification:

**Original POLARIS**: Rule-based verification only (string matching and SymPy)  
**JustRL Extension**: Added CompassVerifier-3B model-based verification for robustness

This extension improves evaluation quality while maintaining efficiency through the two-tiered architecture.

**Sources**: README.md:105

---

## Implementation Reference

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `grade_answer_verl` | [evals/utils.py:485-494]() | Main rule-based verification entry point |
| `extract_answer` | [evals/utils.py:480-483]() | Extract answer from `\boxed{}` |
| `mathd_normalize_answer` | [evals/utils.py:14-25]() | MATHD-style normalization |
| `_normalize` | [evals/utils.py:258-328]() | Symbolic normalization for SymPy |
| `grade_answer_mathd` | [evals/utils.py:469-476]() | String matching after MATHD normalization |
| `grade_answer_sympy` | [evals/utils.py:430-467]() | Symbolic comparison using SymPy |
| `are_equal_under_sympy` | [evals/utils.py:354-365]() | SymPy simplification-based equality |
| `grade_file` | [evals/grade.py:103-238]() | Coordinate hybrid verification for file |

### Configuration

Model-based verifier configuration in [evals/grade.py:36-49]():

```python
NAME = "JustRL-Nemotron-1.5B"  # Model being evaluated
model_name = "opencompass/CompassVerifier-3B"
tensor_parallel_size = 1
temperature = 0.0
max_tokens = 2048
```

Prompt template in [evals/grade.py:10-34]() defines the verification criteria and output format.

**Sources**: evals/grade.py:36-49, evals/grade.py:10-34

---

# Page: Mathematical Benchmarks

# Mathematical Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/AIME24/test.parquet](data/AIME24/test.parquet)
- [data/MATH-500/test.parquet](data/MATH-500/test.parquet)

</details>



This document provides a comprehensive overview of the nine mathematical reasoning benchmarks used to evaluate JustRL models. These datasets span competition mathematics, standard evaluation benchmarks, and specialized problem collections, providing diverse coverage of mathematical reasoning capabilities from high school to olympiad difficulty levels.

For information about how these benchmarks are processed during evaluation, see [Generation Phase](#3.1) and [Grading Phase](#3.2). For details on the Parquet schema implementation, see [Dataset Schema and Format](#4.3). For benchmark-specific details, see [Competition Benchmarks](#4.1) and [Standard Benchmarks](#4.2).

## Purpose and Selection Criteria

The nine benchmarks were selected to provide:

1. **Diverse difficulty levels**: From AMC (high school) to AIME (olympiad qualification) to recent competition problems (BRUMO25, CMIMC25, HMMT25)
2. **Multiple mathematical domains**: Algebra, Geometry, Number Theory, Combinatorics, Calculus
3. **Recent and challenging problems**: AIME24, AIME25, and 2025 competition problems provide up-to-date evaluation
4. **Standard community benchmarks**: MATH-500, Minerva, and Olympiad-Bench enable comparison with other research
5. **Format diversity**: Problems include pure symbolic mathematics, geometric diagrams (Asymptote code), and word problems

## Benchmark Overview

```mermaid
graph TB
    subgraph "data/"
        subgraph "Competition Math Benchmarks"
            AIME24["AIME24/<br/>test.parquet<br/>30 problems"]
            AIME25["AIME25/<br/>test.parquet<br/>30 problems"]
            AMC23["AMC23/<br/>test.parquet<br/>25 problems"]
            BRUMO25["BRUMO25/<br/>test.parquet<br/>85 problems"]
            CMIMC25["CMIMC25/<br/>test.parquet<br/>128 problems"]
            HMMT25["HMMT25/<br/>test.parquet<br/>96 problems"]
        end
        
        subgraph "Standard Benchmarks"
            MATH500["MATH-500/<br/>test.parquet<br/>500 problems"]
            MINERVA["Minerva/<br/>test.parquet<br/>272 problems"]
            OLYMPIAD["Olympiad-Bench/<br/>test.parquet<br/>431 problems"]
        end
    end
    
    subgraph "Evaluation Pipeline"
        GEN["gen_vllm.py<br/>Loads from data/*/test.parquet"]
        GRADE["grade.py<br/>Processes JSONL outputs"]
    end
    
    AIME24 --> GEN
    AIME25 --> GEN
    AMC23 --> GEN
    BRUMO25 --> GEN
    CMIMC25 --> GEN
    HMMT25 --> GEN
    MATH500 --> GEN
    MINERVA --> GEN
    OLYMPIAD --> GEN
    
    GEN --> GRADE
```

**Sources:** [README.md:49-74](), Diagram 1 from high-level architecture

## Benchmark Characteristics

| Benchmark | Category | Problems | N (generations) | Difficulty | Primary Domains |
|-----------|----------|----------|-----------------|------------|-----------------|
| AIME24 | Competition | 30 | 32 | Olympiad Qualification | Algebra, Geometry, Number Theory |
| AIME25 | Competition | 30 | 32 | Olympiad Qualification | Algebra, Geometry, Number Theory |
| AMC23 | Competition | 25 | 32 | High School | All domains |
| BRUMO25 | Competition | 85 | 32 | University Competition | Advanced topics |
| CMIMC25 | Competition | 128 | 32 | University Competition | All domains |
| HMMT25 | Competition | 96 | 32 | University Competition | All domains |
| MATH-500 | Standard | 500 | 4 | High School to College | Algebra, Geometry, Precalculus |
| Minerva | Standard | 272 | 4 | STEM Problems | Physics, Math, Engineering |
| Olympiad-Bench | Standard | 431 | 4 | Olympiad | Advanced Mathematics |

**Table Notes:**
- **N (generations)**: Number of solution attempts per problem during evaluation
- Competition benchmarks use N=32 for statistical confidence and best-of-N evaluation
- Standard benchmarks use N=4 for computational efficiency

**Sources:** [README.md:127-146](), [evals/gen_vllm.py]()

## Directory Structure and File Organization

All benchmarks follow a consistent directory structure within the `data/` folder:

```mermaid
graph LR
    ROOT["data/"]
    
    ROOT --> AIME24["AIME24/"]
    ROOT --> AIME25["AIME25/"]
    ROOT --> AMC23["AMC23/"]
    ROOT --> MATH500["MATH-500/"]
    ROOT --> MINERVA["Minerva/"]
    ROOT --> OLYMPIAD["Olympiad-Bench/"]
    ROOT --> BRUMO25["BRUMO25/"]
    ROOT --> CMIMC25["CMIMC25/"]
    ROOT --> HMMT25["HMMT25/"]
    
    AIME24 --> P1["test.parquet"]
    AIME25 --> P2["test.parquet"]
    AMC23 --> P3["test.parquet"]
    MATH500 --> P4["test.parquet"]
    MINERVA --> P5["test.parquet"]
    OLYMPIAD --> P6["test.parquet"]
    BRUMO25 --> P7["test.parquet"]
    CMIMC25 --> P8["test.parquet"]
    HMMT25 --> P9["test.parquet"]
```

Each benchmark directory contains exactly one `test.parquet` file that stores all problems in the standardized schema described in [Dataset Schema and Format](#4.3).

**Sources:** [README.md:49-74](), Diagram 4 from high-level architecture

## Unified Parquet Schema

All nine benchmarks adhere to a unified Parquet schema to enable consistent processing across datasets:

```mermaid
graph TB
    PARQUET["test.parquet"]
    
    PARQUET --> PROMPT["prompt: List<Struct>"]
    PARQUET --> SOURCE["data_source: String"]
    PARQUET --> ABILITY["ability: String"]
    PARQUET --> REWARD["reward_model: Struct"]
    PARQUET --> EXTRA["extra_info: Struct"]
    
    PROMPT --> CONTENT["content: String<br/>(LaTeX problem text)"]
    PROMPT --> ROLE["role: String<br/>(always 'user')"]
    
    REWARD --> TRUTH["ground_truth: String<br/>(expected answer)"]
    REWARD --> STYLE["style: String<br/>(usually 'rule')"]
    
    EXTRA --> INDEX["index: String<br/>(e.g., 'AIME24-0')"]
    EXTRA --> SPLIT["split: String<br/>(always 'test')"]
    
    SOURCE --> EXAMPLES["'AIME24', 'AIME25',<br/>'AMC23', 'MATH-500',<br/>etc."]
    ABILITY --> DOMAIN["'math'<br/>(all benchmarks)"]
```

**Schema Field Descriptions:**

- **`prompt`**: List of structured messages containing the problem statement
  - `content`: Full problem text with LaTeX notation and optional Asymptote graphics code
  - `role`: Message role (always `"user"` for these benchmarks)
  
- **`data_source`**: Identifier for the benchmark dataset (e.g., `"AIME24"`, `"MATH-500"`)

- **`ability`**: Domain classification (always `"math"` for mathematical reasoning)

- **`reward_model`**: Verification information
  - `ground_truth`: Expected answer in LaTeX `\boxed{}` format
  - `style`: Verification style hint (typically `"rule"` for rule-based verification)

- **`extra_info`**: Metadata for problem tracking
  - `index`: Unique problem identifier within the dataset (e.g., `"AIME24-0"` through `"AIME24-29"`)
  - `split`: Dataset split (always `"test"` for evaluation)

**Sources:** [data/AIME24/test.parquet](), Diagram 4 from high-level architecture

## Problem Content Characteristics

### LaTeX Mathematical Notation

All problems use LaTeX for mathematical expressions:

```
$\log_x\left(y^x\right) = \log_{x^{4y}}(10y)$
```

```
$\frac{m}{n}$ where $m$ and $n$ are relatively prime positive integers
```

Problems request answers in specific formats, typically using `\boxed{}` commands to denote the final answer.

### Asymptote Graphics Code

Geometric problems include Asymptote code for diagram generation:

```
[asy]
unitsize(0.3 inch);
draw(ellipse((0,0), 3, 1.75));
draw((-1.2,0.1)..(-0.8,-0.03)..(-0.4,-0.11)..(0,-0.15));
[/asy]
```

The evaluation system does not render these diagrams but includes them in the prompt text for model comprehension.

### Problem Structure Example

From [data/AIME24/test.parquet]():

```
Problem: Every morning Aya goes for a $9$-kilometer-long walk and 
stops at a coffee shop afterwards. When she walks at a constant 
speed of $s$ kilometers per hour, the walk takes her 4 hours, 
including $t$ minutes spent in the coffee shop...

Ground Truth: \boxed{204}
Index: AIME24-0
```

**Sources:** [data/AIME24/test.parquet:1-58](), Diagram 4 from high-level architecture

## Integration with Evaluation Pipeline

The benchmarks integrate with the evaluation system through standardized interfaces:

```mermaid
graph LR
    subgraph "Data Loading (gen_vllm.py)"
        LOAD["load_dataset()<br/>line ~50-60"]
        PARQUET["data/{benchmark}/test.parquet"]
    end
    
    subgraph "Problem Processing"
        EXTRACT["Extract prompt.content"]
        TEMPLATE["Apply PROMPT_TEMPLATE"]
        STORE["Store ground_truth"]
    end
    
    subgraph "Output (JSONL)"
        JSONL["example_id: extra_info.index<br/>ground_truth: reward_model.ground_truth<br/>output: model response"]
    end
    
    PARQUET --> LOAD
    LOAD --> EXTRACT
    EXTRACT --> TEMPLATE
    EXTRACT --> STORE
    TEMPLATE --> JSONL
    STORE --> JSONL
```

**Key Integration Points:**

1. **[evals/gen_vllm.py]()**: Loads `test.parquet` files and extracts `prompt[0].content` for generation
2. **`extra_info.index`**: Maps to `example_id` in output JSONL for problem tracking
3. **`reward_model.ground_truth`**: Stored in output JSONL for verification by [evals/grade.py]()
4. **`data_source`**: Used to organize outputs by benchmark in `justrl_eval_outputs/`

**Sources:** [evals/gen_vllm.py](), [evals/grade.py](), Diagram 2 from high-level architecture

## Benchmark Loading and Processing

The `gen_vllm.py` script loads benchmarks using the following pattern:

```mermaid
graph TB
    CONFIG["TASKS configuration<br/>in gen_vllm.py"]
    
    CONFIG --> T1["'aime24': 32 generations"]
    CONFIG --> T2["'aime25': 32 generations"]
    CONFIG --> T3["'amc23': 32 generations"]
    CONFIG --> T4["'math-500': 4 generations"]
    CONFIG --> T5["'minerva': 4 generations"]
    CONFIG --> T6["'olympiad': 4 generations"]
    CONFIG --> T7["'brumo25': 32 generations"]
    CONFIG --> T8["'cmimc25': 32 generations"]
    CONFIG --> T9["'hmmt25': 32 generations"]
    
    T1 --> WORKER["worker_process()<br/>Loads data/{task}/test.parquet"]
    T2 --> WORKER
    T3 --> WORKER
    T4 --> WORKER
    T5 --> WORKER
    T6 --> WORKER
    T7 --> WORKER
    T8 --> WORKER
    T9 --> WORKER
    
    WORKER --> OUTPUT["justrl_eval_outputs/{model}/<br/>{task}_t0.7_p0.9_n{N}-MNT31744.jsonl"]
```

Each benchmark is processed independently, with the generation count (N) determining the number of solution attempts per problem. Competition benchmarks use higher N values to enable robust best-of-N evaluation.

**Sources:** [evals/gen_vllm.py](), [README.md:49-74](), Diagram 5 from high-level architecture

## Performance Results by Benchmark

The evaluation results demonstrate model performance across the diverse benchmark set:

### JustRL-DeepSeek-1.5B Results

| Benchmark | Performance (@N) | Base Model Performance |
|-----------|------------------|------------------------|
| AIME24 | 52.60% (@32) | 29.90% |
| AIME25 | 38.75% (@32) | 22.40% |
| AMC23 | 91.02% (@32) | 63.82% |
| MATH-500 | 91.65% (@4) | 84.90% |
| Minerva | 51.47% (@4) | 34.65% |
| Olympiad-Bench | 67.99% (@4) | 45.95% |
| HMMT25 | 21.98% (@32) | 13.44% |
| BRUMO25 | 52.71% (@32) | 30.94% |
| CMIMC25 | 25.63% (@32) | 12.89% |

### JustRL-Nemotron-1.5B Results

| Benchmark | Performance (@N) | Base Model Performance |
|-----------|------------------|------------------------|
| AIME24 | 69.69% (@32) | 58.75% |
| AIME25 | 62.92% (@32) | 48.44% |
| AMC23 | 96.02% (@32) | 90.55% |
| MATH-500 | 94.15% (@4) | 92.40% |
| Minerva | 30.24% (@4) | 26.93% |
| Olympiad-Bench | 76.59% (@4) | 71.70% |
| HMMT25 | 40.63% (@32) | 30.10% |
| BRUMO25 | 66.88% (@32) | 61.67% |
| CMIMC25 | 41.72% (@32) | 30.08% |

**Key Observations:**

- Competition benchmarks (AIME, recent 2025 contests) show significant improvements
- Standard benchmarks (MATH-500) approach saturation near 92-94%
- Olympiad-Bench demonstrates strong performance gains from RL training
- Higher N values enable better best-of-N performance on challenging problems

**Sources:** [README.md:127-146]()

## Benchmark-Specific Considerations

### AIME (2024, 2025)

- **Problem Count**: 30 problems each
- **Format**: American Invitational Mathematics Examination
- **Answer Range**: Integer answers from 0 to 999
- **Difficulty**: Olympiad qualification level
- **Evaluation**: N=32 generations for statistical robustness

### AMC23

- **Problem Count**: 25 problems
- **Format**: American Mathematics Competition
- **Answer Range**: Multiple choice problems with definitive answers
- **Difficulty**: High school level with some challenging problems
- **Evaluation**: N=32 generations

### Recent Competition Problems (BRUMO25, CMIMC25, HMMT25)

- **Total Problems**: 309 across three competitions
- **Recency**: 2025 competition problems (most recent available)
- **Difficulty**: University-level mathematics competitions
- **Coverage**: BRUMO (85), CMIMC (128), HMMT (96)

### MATH-500

- **Problem Count**: 500 problems sampled from the MATH dataset
- **Domains**: Algebra, Geometry, Precalculus, Number Theory, etc.
- **Difficulty**: High school to early college level
- **Evaluation**: N=4 generations (efficiency focus)

### Minerva

- **Problem Count**: 272 STEM problems
- **Source**: Google's Minerva benchmark
- **Coverage**: Physics, mathematics, engineering problems
- **Format**: Mix of symbolic and numerical answers

### Olympiad-Bench

- **Problem Count**: 431 problems
- **Source**: International and national mathematics olympiads
- **Difficulty**: Competition-level mathematics
- **Domains**: All major mathematical areas

**Sources:** [README.md:127-146](), Diagram 1 from high-level architecture

---

# Page: Competition Benchmarks

# Competition Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/AIME24/test.parquet](data/AIME24/test.parquet)
- [data/AIME25/test.parquet](data/AIME25/test.parquet)
- [data/AMC23/test.parquet](data/AMC23/test.parquet)
- [data/BRUMO25/test.parquet](data/BRUMO25/test.parquet)
- [data/CMIMC25/test.parquet](data/CMIMC25/test.parquet)
- [data/HMMT25/test.parquet](data/HMMT25/test.parquet)

</details>



This page documents the six competition-based mathematical reasoning benchmarks used in the JustRL evaluation system. These datasets originate from actual mathematics competitions and represent challenging, real-world problem-solving scenarios. For information about standard academic benchmarks (MATH-500, Minerva, Olympiad-Bench), see [Standard Benchmarks](#4.2). For details about the unified data schema shared across all benchmarks, see [Dataset Schema and Format](#4.3).

## Overview

Competition benchmarks in JustRL consist of problems from prestigious mathematics competitions administered in 2023-2025. These benchmarks are distinguished from standard academic benchmarks by their competitive origin, time-constrained solving context, and emphasis on novel problem-solving approaches rather than curriculum coverage.

**Benchmark Summary**

| Benchmark | Source | Problem Count | Index Range | Difficulty Level | File Path |
|-----------|--------|---------------|-------------|------------------|-----------|
| AIME24 | American Invitational Mathematics Examination 2024 | 30 | AIME24-0 to AIME24-29 | Advanced High School | [data/AIME24/test.parquet]() |
| AIME25 | American Invitational Mathematics Examination 2025 | 30 | AIME25-0 to AIME25-29 | Advanced High School | [data/AIME25/test.parquet]() |
| AMC23 | American Mathematics Competition 2023 | 40 | AMC23-0 to AMC23-39 | High School | [data/AMC23/test.parquet]() |
| BRUMO25 | Brown University Math Olympiad 2025 | 40 | 0-39 | Olympiad | [data/BRUMO25/test.parquet]() |
| CMIMC25 | Carnegie Mellon Informatics and Math Competition 2025 | 40 | 0-39 | Olympiad | [data/CMIMC25/test.parquet]() |
| HMMT25 | Harvard-MIT Math Tournament 2025 | 30 | 0-29 | Advanced/Olympiad | [data/HMMT25/test.parquet]() |

All benchmarks use the `test` split exclusively, as indicated by the `extra_info.split` field. Generation hyperparameters default to N=32 samples per problem for statistical confidence in competition settings.

**Sources**: [data/AIME24/test.parquet:1-74](), [data/AIME25/test.parquet:1-74](), [data/AMC23/test.parquet:1-74](), [data/BRUMO25/test.parquet:1-74](), [data/CMIMC25/test.parquet:1-145](), [data/HMMT25/test.parquet:1-74]()

## Benchmark Characteristics

```mermaid
graph TB
    subgraph "Competition Benchmarks"
        AIME24["AIME24<br/>30 problems<br/>Advanced HS"]
        AIME25["AIME25<br/>30 problems<br/>Advanced HS"]
        AMC23["AMC23<br/>40 problems<br/>High School"]
        BRUMO25["BRUMO25<br/>40 problems<br/>Olympiad"]
        CMIMC25["CMIMC25<br/>40 problems<br/>Olympiad"]
        HMMT25["HMMT25<br/>30 problems<br/>Advanced/Olympiad"]
    end
    
    subgraph "Common Properties"
        SCHEMA["Unified Parquet Schema<br/>prompt, data_source, ability,<br/>reward_model, extra_info"]
        LATEX["LaTeX Notation<br/>Equations, boxed answers"]
        ASYMPTOTE["Asymptote Code<br/>Geometric diagrams"]
        DOMAINS["Mathematical Domains<br/>Algebra, Geometry,<br/>Number Theory, Combinatorics"]
    end
    
    AIME24 --> SCHEMA
    AIME25 --> SCHEMA
    AMC23 --> SCHEMA
    BRUMO25 --> SCHEMA
    CMIMC25 --> SCHEMA
    HMMT25 --> SCHEMA
    
    SCHEMA --> LATEX
    SCHEMA --> ASYMPTOTE
    SCHEMA --> DOMAINS
```

**Sources**: All parquet files in data/ directory

## AIME24 (American Invitational Mathematics Examination 2024)

The AIME24 benchmark contains 30 problems from the 2024 American Invitational Mathematics Examination, a prestigious 15-question, 3-hour competition for top high school mathematics students. Each problem requires a positive integer answer between 0 and 999.

**Dataset Characteristics**

- **Problem Count**: 30
- **Index Format**: `AIME24-0` through `AIME24-29`
- **Data Source Field**: `"AIME24"`
- **Ability Field**: `"math"`
- **Ground Truth Style**: `"rule"` (rule-based verification)
- **Answer Format**: Integer answers wrapped in `\boxed{}` LaTeX command

**Example Problem Structure** (AIME24-0)

```
Every morning Aya goes for a $9$-kilometer-long walk and stops at a coffee shop 
afterwards. When she walks at a constant speed of $s$ kilometers per hour, the 
journey takes her 4 hours, including $t$ minutes spent in the coffee shop...

Ground Truth: \boxed{204}
```

**Problem Type Distribution**

The AIME24 dataset does not include explicit `problem_type` classification in its schema, as problems typically span multiple domains. Problems contain:
- Pure algebraic manipulation and equation solving
- Geometric constructions with Asymptote diagrams
- Number theory (divisibility, modular arithmetic)
- Combinatorial counting
- Probability and expected value calculations

**Asymptote Graphics**

Several problems include Asymptote code for geometric visualizations. Example from AIME24-29:

```
[asy] unitsize(0.3 inch); draw(ellipse((0,0), 3, 1.75)); 
draw((-1.2,0.1)..(-0.8,-0.03)..(-0.4,-0.11)..(0,-0.15)...
```

This code renders geometric diagrams that are essential for problem comprehension.

**Sources**: [data/AIME24/test.parquet:1-74]()

## AIME25 (American Invitational Mathematics Examination 2025)

The AIME25 benchmark contains 30 problems from the 2025 American Invitational Mathematics Examination, maintaining the same format and difficulty level as AIME24.

**Dataset Characteristics**

- **Problem Count**: 30
- **Index Format**: `AIME25-0` through `AIME25-29`
- **Data Source Field**: `"AIME25"`
- **Answer Range**: Integers 0-999 in `\boxed{}` format

**Example Answers**

| Problem Index | Ground Truth | Problem Domain |
|---------------|--------------|----------------|
| AIME25-0 | `\boxed{58}` | Number Theory/Algebra |
| AIME25-1 | `\boxed{816}` | Geometry |
| AIME25-2 | `\boxed{117}` | Combinatorics |
| AIME25-29 | `\boxed{907}` | Advanced Analysis |

**Notable Problem Features**

AIME25 includes particularly complex problems involving:
- Piecewise linear functions with sawtooth patterns
- Parabola intersections with function graphs
- Complex geometric constructions with multiple circles
- Recursive sequences and series

Example visualization from AIME25-29 demonstrates multi-layered geometric reasoning with extensive Asymptote code defining coordinate systems, arc drawings, and labeled points.

**Sources**: [data/AIME25/test.parquet:1-74]()

## AMC23 (American Mathematics Competition 2023)

The AMC23 benchmark contains 40 problems from the 2023 American Mathematics Competition, a broader competition targeting general high school students. Problems are generally less difficult than AIME but cover more diverse topics.

**Dataset Characteristics**

- **Problem Count**: 40
- **Index Format**: `AMC23-0` through `AMC23-39`
- **Data Source Field**: `"AMC23"`
- **Answer Format**: Various formats including integers, fractions, and expressions

**Answer Format Diversity**

Unlike AIME's integer-only answers, AMC23 includes:

```
AMC23-0: 27 (simple integer)
AMC23-1: 36 (integer)
AMC23-2: 84 (integer)
AMC23-5: 5 (integer)
AMC23-10: 721 (larger integer)
```

**Problem Complexity Progression**

AMC23 problems increase in difficulty throughout the dataset:
- **Problems 0-15**: Foundational concepts (basic algebra, geometry)
- **Problems 16-30**: Intermediate reasoning (systems of equations, probability)
- **Problems 31-39**: Advanced problem-solving (combinatorics, number theory)

**Example Problem Types**

- Distance/rate problems with moving objects
- Polynomial root relationships
- Probability with dice and random selection
- Geometric inscribed figures
- Modular arithmetic and divisibility

**Sources**: [data/AMC23/test.parquet:1-74]()

## BRUMO25 (Brown University Math Olympiad 2025)

The BRUMO25 benchmark represents Olympiad-level mathematics problems from the 2025 Brown University Math Olympiad. These problems require sophisticated proof techniques and creative problem-solving approaches.

**Dataset Characteristics**

- **Problem Count**: 40
- **Index Format**: `problem_idx` 0-39 (no prefix)
- **Schema Difference**: Uses `problem_idx`, `problem`, `answer`, `problem_type` fields
- **Difficulty Level**: Olympiad (highest tier)

**Unique Schema Structure**

```mermaid
graph LR
    subgraph "BRUMO25 Schema"
        IDX["problem_idx<br/>(int64)"]
        PROB["problem<br/>(string)"]
        ANS["answer<br/>(string)"]
        TYPE["problem_type<br/>(list of strings)"]
    end
    
    IDX --> PROB
    PROB --> ANS
    PROB --> TYPE
```

**Problem Type Classification**

BRUMO25 explicitly tags problems with mathematical domains:
- `"Algebra"`
- `"Geometry"`
- `"Number Theory"`
- `"Combinatorics"`

Problems may have multiple tags (e.g., `["Geometry", "Algebra"]`).

**Answer Complexity**

BRUMO25 answers include sophisticated mathematical expressions:

```
\frac{1}{9}
\frac{4\sqrt{13}}{2}
40
2^{99}
\frac{\sqrt{13}}{2}
729
```

**Example Problem Characteristics**

Problems involve:
- Infinite geometric sequences with complex ratios
- Multi-variable logarithmic systems
- Combinatorial arrangements with constraints
- Advanced number theory (prime factorization, modular arithmetic)

**Sources**: [data/BRUMO25/test.parquet:1-74]()

## CMIMC25 (Carnegie Mellon Informatics and Math Competition 2025)

The CMIMC25 benchmark contains 40 problems from the 2025 Carnegie Mellon competition, blending computational thinking with mathematical reasoning.

**Dataset Characteristics**

- **Problem Count**: 40
- **Index Format**: `problem_idx` 0-39
- **Schema**: Matches BRUMO25 structure with `problem_type` list
- **Difficulty Level**: Olympiad with computational emphasis

**Unique Features**

CMIMC25 problems often involve:
- Algorithmic reasoning and complexity analysis
- Probabilistic processes and expected values
- Graph theory and discrete structures
- Computational geometry

**Problem Type Distribution**

Based on parquet file inspection:

| Domain | Example Topics |
|--------|----------------|
| Algebra | Systems of equations, logarithmic expressions, polynomial roots |
| Geometry | Circle inscriptions, coordinate geometry, area calculations |
| Combinatorics | Permutations with constraints, counting arrangements, probability |
| Number Theory | Divisibility, modular arithmetic, prime factorization |

**Answer Format Examples**

```
\frac{13}{32}
\frac{2025}{4}
36
\frac{64}{05}{16}
930
\frac{322}{17}
```

CMIMC25 frequently uses fractional answers representing probabilities and geometric ratios.

**Computational Problem Example Structure**

Many problems describe algorithmic processes:
- Binary tree search algorithms
- Random walk simulations
- Graph traversal with constraints
- Recursive sequence generation

**Sources**: [data/CMIMC25/test.parquet:1-145]()

## HMMT25 (Harvard-MIT Math Tournament 2025)

The HMMT25 benchmark contains 30 problems from the 2025 Harvard-MIT Math Tournament, one of the most prestigious high school mathematics competitions in North America.

**Dataset Characteristics**

- **Problem Count**: 30
- **Index Format**: `problem_idx` 0-29
- **Schema**: Matches BRUMO25/CMIMC25 with `problem_type` sequence
- **Difficulty Level**: Advanced to Olympiad

**Problem Type Tags**

HMMT25 problems are tagged with:
- `"Number Theory"`
- `"Algebra"`
- `"Combinatorics"`
- `"Geometry"`

Multiple tags per problem are common, reflecting interdisciplinary problem design.

**Answer Complexity Spectrum**

HMMT25 exhibits the widest range of answer formats:

```
103 (simple integer)
3375 (larger integer)
\frac{1}{576} (small fraction)
-984 (negative integer)
\frac{311}{2017} (complex fraction)
9\sqrt{23}} (radical expression)
\frac{1-\sqrt{2}}{\pi} (transcendental)
2^{25} \cdot 26! (factorial with exponent)
```

**Notable Problem Characteristics**

- **Floor Function Problems**: Extensive use of `\lfloor \cdot \rfloor` notation
- **Summation Series**: Complex sigma notation with nested functions
- **Geometric Constructions**: Detailed diagrams with TikZ/Asymptote code
- **Probability**: Random selection problems with hexagons and geometric regions

**Example: Complex Geometric Problem**

HMMT25 includes problems with extensive TikZ coordinate specifications:

```
\tikzpicture
    % S_1
    \coordinate (S_1_1) at (6.57,0.45);
    \coordinate (S_1_2) at (9.65,2.8);
    \draw (S_1_1) -- (S_1_2);
    ...
```

These render multi-part geometric configurations requiring sophisticated reasoning.

**Sources**: [data/HMMT25/test.parquet:1-74]()

## Index Naming Conventions

```mermaid
graph TB
    subgraph "Index Format Patterns"
        AIME["AIME Benchmarks<br/>Format: AIME24-0 to AIME24-29<br/>Field: extra_info.index"]
        AMC["AMC Benchmark<br/>Format: AMC23-0 to AMC23-39<br/>Field: extra_info.index"]
        OLYMPIAD["Olympiad Benchmarks<br/>Format: 0 to 39 (no prefix)<br/>Field: problem_idx"]
    end
    
    subgraph "Data Access"
        AIME --> PARSE1["Parse using extra_info.index"]
        AMC --> PARSE1
        OLYMPIAD --> PARSE2["Parse using problem_idx"]
    end
    
    PARSE1 --> LOAD["Load in gen_vllm.py"]
    PARSE2 --> LOAD
```

**Indexing Differences**

1. **AIME24, AIME25, AMC23**: Use `extra_info.index` field with benchmark prefix
   - Enables cross-benchmark problem identification
   - Preserved through generation and grading pipeline
   - Example: `"AIME24-0"`, `"AMC23-15"`

2. **BRUMO25, CMIMC25, HMMT25**: Use `problem_idx` integer field
   - Simpler schema without nested structures
   - Requires benchmark context for unique identification
   - Example: `0`, `15`, `39`

**Sources**: All parquet files, field schema inspection

## Problem Content Characteristics

```mermaid
graph TB
    subgraph "Content Types Across Competitions"
        PURE["Pure LaTeX<br/>Equations, symbols,<br/>mathematical notation"]
        ASYM["Asymptote Graphics<br/>Geometric diagrams<br/>[asy]...[/asy] blocks"]
        TIKZ["TikZ Graphics<br/>Coordinate geometry<br/>tikzpicture blocks"]
        NARRATIVE["Narrative Context<br/>Word problems,<br/>real-world scenarios"]
    end
    
    subgraph "Benchmark Usage"
        AIME24_USE["AIME24/25<br/>Heavy LaTeX + Asymptote"]
        AMC23_USE["AMC23<br/>Balanced LaTeX + narrative"]
        OLYMPIAD_USE["BRUMO/CMIMC/HMMT<br/>Complex LaTeX + TikZ"]
    end
    
    PURE --> AIME24_USE
    PURE --> AMC23_USE
    PURE --> OLYMPIAD_USE
    
    ASYM --> AIME24_USE
    TIKZ --> OLYMPIAD_USE
    NARRATIVE --> AMC23_USE
```

**LaTeX Mathematical Notation**

All competition benchmarks use LaTeX extensively:
- Inline math with `$...$`
- Display equations with `\[...\]`
- Boxed answers with `\boxed{...}`
- Special symbols: `\sqrt{}`, `\frac{}{}`, `\sum`, `\prod`, `\log`
- Set notation: `\{...\}`, `\in`, `\subset`
- Geometric notation: `\overline{}`, `\angle`, `\triangle`, `\odot`

**Asymptote Graphics Code**

AIME24 and AIME25 frequently include Asymptote blocks:

```
[asy]
unitsize(0.3 inch);
draw(ellipse((0,0), 3, 1.75));
draw((-1.2,0.1)..(-0.8,-0.03)...(1.2,0.1));
[/asy]
```

These define geometric constructions with:
- Coordinate systems and unit scaling
- Basic shapes (circles, ellipses, polygons)
- Bezier curves and connections
- Labels and annotations

**TikZ Graphics Code**

HMMT25 problems use TikZ for precise geometric specifications:

```
\tikzpicture
\coordinate (S_1_1) at (6.57,0.45);
\coordinate (S_1_2) at (9.65,2.8);
\draw (S_1_1) -- (S_1_2);
\draw (S_1_1) arc[start angle=180, end angle=0, radius=1.54];
```

TikZ provides programmatic control over diagram elements with coordinate arithmetic.

**Sources**: All parquet files, problem content inspection

## Difficulty and Evaluation Considerations

**Competition Context**

| Benchmark | Time Limit | Format | Target Audience |
|-----------|------------|--------|-----------------|
| AIME24/25 | 3 hours, 15 problems | Integer answers 0-999 | Top ~5% of AMC participants |
| AMC23 | 75 minutes, 25 problems | Multiple choice + integer | General high school students |
| BRUMO25 | Varies by round | Free response proofs | University competitors |
| CMIMC25 | Varies by round | Integer/fractional answers | Advanced high school/university |
| HMMT25 | 50 minutes per round | Integer/fractional answers | Elite high school students |

**Evaluation Implications**

1. **Generation Parameters**: Competition benchmarks use N=32 generations per problem (vs. N=4 for standard benchmarks) to account for:
   - Higher problem difficulty
   - Greater solution path diversity
   - Need for statistical confidence in pass@k metrics

2. **Verification Challenges**:
   - Complex fractional answers (e.g., `\frac{311}{2017}`) require normalization
   - Radical expressions (e.g., `9\sqrt{23}`) need symbolic comparison
   - Factorial and exponential forms (e.g., `2^{25} \cdot 26!`) require evaluation

3. **Format Error Rates**: Competition problems with extensive narrative context may lead to higher rates of incomplete or malformed `\boxed{}` responses.

**Sources**: README.md evaluation methodology, parquet file metadata

## Loading Competition Benchmarks

Competition benchmarks are loaded by [evals/gen_vllm.py]() using the standard Parquet reading pipeline:

```python
# Pseudocode representation
dataset = pd.read_parquet(f"data/{benchmark_name}/test.parquet")

# For AIME/AMC benchmarks
problem_id = row['extra_info']['index']  # e.g., "AIME24-0"
problem_text = row['prompt'][0]['content']
ground_truth = row['reward_model']['ground_truth']

# For BRUMO/CMIMC/HMMT benchmarks
problem_id = row['problem_idx']  # e.g., 0
problem_text = row['problem']
ground_truth = row['answer']
```

The generation phase applies the `PROMPT_TEMPLATE` to problem content, instructing models to output step-by-step reasoning followed by a final answer in `\boxed{}` format.

**Output Filename Convention**

Generated solutions are saved to:
```
justrl_eval_outputs/{model_name}/{benchmark}_t{temp}_p{top_p}_n{num_gen}-MNT{max_tokens}.jsonl
```

Example:
```
justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl
```

**Sources**: [evals/gen_vllm.py](), README.md output structure

## Comparison with Standard Benchmarks

Competition benchmarks differ from standard academic benchmarks ([Standard Benchmarks](#4.2)) in several key aspects:

**Problem Design Philosophy**

| Aspect | Competition Benchmarks | Standard Benchmarks |
|--------|----------------------|-------------------|
| **Origin** | Timed competitions with prizes | Curated academic datasets |
| **Novelty** | Emphasize creative insight | Test curriculum mastery |
| **Difficulty Curve** | Uniform high difficulty | Graduated difficulty levels |
| **Problem Count** | 30-40 problems | 500+ problems (MATH-500) |
| **Solution Paths** | Multiple valid approaches | Often canonical solutions |
| **Evaluation** | N=32 generations | N=4 generations |

**Use Case in JustRL**

Competition benchmarks serve to:
1. **Validate performance on unseen problems**: Recent competition dates (2023-2025) ensure problems weren't in training data
2. **Test reasoning under constraints**: Competition format mimics realistic problem-solving conditions
3. **Benchmark against human performance**: Official competition results provide human baseline comparisons
4. **Evaluate solution diversity**: Multiple generations reveal breadth of model reasoning strategies

**Sources**: README.md evaluation philosophy, all benchmark parquet files

---

# Page: Standard Benchmarks

# Standard Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [data/MATH-500/test.parquet](data/MATH-500/test.parquet)
- [data/Minerva/test.parquet](data/Minerva/test.parquet)
- [data/Olympiad-Bench/test.parquet](data/Olympiad-Bench/test.parquet)

</details>



## Purpose and Scope

This page documents the three standard mathematical reasoning benchmarks used in JustRL evaluation: **MATH-500**, **Minerva**, and **Olympiad-Bench**. These datasets provide established, curated problem sets for measuring mathematical reasoning capabilities across diverse difficulty levels and problem domains.

For information about competition-based evaluation datasets (AIME, AMC, etc.), see [Competition Benchmarks](#4.1). For the unified schema shared by all benchmarks, see [Dataset Schema and Format](#4.3).

---

## Overview

Standard benchmarks differ from competition benchmarks in several key ways:

| Characteristic | Standard Benchmarks | Competition Benchmarks |
|---|---|---|
| **Source** | Curated research datasets | Actual math competitions |
| **Problem Count** | Fixed test sets (500-1000 problems) | Competition-specific (15-30 problems) |
| **Difficulty Distribution** | Spans multiple levels | Uniform competition difficulty |
| **Temporal Validity** | Static, reproducible | Time-sensitive (competition dates) |
| **Generation Count** | N=4 per problem (efficiency) | N=32 per problem (statistical confidence) |

```mermaid
graph TB
    subgraph Standard["Standard Benchmarks<br/>(Research Datasets)"]
        M500["MATH-500<br/>data/MATH-500/test.parquet<br/>500 problems"]
        MIN["Minerva<br/>data/Minerva/test.parquet<br/>~1000 problems"]
        OB["Olympiad-Bench<br/>data/Olympiad-Bench/test.parquet<br/>Advanced problems"]
    end
    
    subgraph Processing["Generation Parameters"]
        N4["n_generate=4<br/>Efficient sampling"]
        T07["temperature=0.7<br/>top_p=0.9"]
        MT["max_tokens=31744"]
    end
    
    subgraph Domains["Problem Domains"]
        ALG["Algebra"]
        GEO["Geometry"]
        NT["Number Theory"]
        COMB["Combinatorics"]
        CALC["Calculus"]
        PROB["Probability"]
    end
    
    M500 --> N4
    MIN --> N4
    OB --> N4
    
    N4 --> T07
    T07 --> MT
    
    M500 -.problem_type.-> ALG
    M500 -.problem_type.-> GEO
    M500 -.problem_type.-> NT
    M500 -.problem_type.-> COMB
    
    MIN -.problem_type.-> CALC
    MIN -.problem_type.-> ALG
    
    OB -.problem_type.-> GEO
    OB -.problem_type.-> NT
```

**Sources:** README.md (system overview), Diagram 1 (Overall System Architecture), Diagram 4 (Dataset Organization and Schema)

---

## MATH-500

### Dataset Characteristics

MATH-500 is a stratified subset of the MATH dataset, containing 500 problems selected to represent the full difficulty and domain distribution of the original 12,000-problem corpus.

```mermaid
graph LR
    subgraph File["data/MATH-500/test.parquet"]
        PROB["Problem Records<br/>500 total"]
    end
    
    subgraph Fields["Parquet Schema Fields"]
        PROMPT["prompt: List[Dict]<br/>role/content pairs"]
        DATASRC["data_source: 'MATH-500'"]
        ABILITY["ability: 'math'"]
        RM["reward_model:<br/>ground_truth + style"]
        EXTRA["extra_info:<br/>index + split"]
    end
    
    subgraph Content["Problem Content"]
        LATEX["LaTeX Notation<br/>$x^2 + y^2 = r^2$"]
        ASY["Asymptote Code<br/>Geometric diagrams"]
        TEXT["Natural Language<br/>Word problems"]
    end
    
    PROB --> PROMPT
    PROB --> DATASRC
    PROB --> ABILITY
    PROB --> RM
    PROB --> EXTRA
    
    PROMPT --> LATEX
    PROMPT --> ASY
    PROMPT --> TEXT
```

**Sources:** data/MATH-500/test.parquet, Diagram 4 (Dataset Organization and Schema)

### Schema Structure

The `reward_model` field contains ground truth answers and verification metadata:

```mermaid
graph TB
    RM["reward_model<br/>(Dict)"]
    
    GT["ground_truth<br/>(String)<br/>Expected answer"]
    STYLE["style: 'rule'<br/>Verification method"]
    
    RM --> GT
    RM --> STYLE
    
    GT --> EX1["Example: '\\left( 3, \\frac{\\pi}{2} \\right)'"]
    GT --> EX2["Example: 'p - q'"]
    GT --> EX3["Example: '\\frac{14}{3}'"]
    
    STYLE --> RULE["'rule' → grade_answer_verl"]
```

**Sources:** data/MATH-500/test.parquet (schema inspection)

### Problem Examples

The dataset includes problems spanning multiple difficulty levels and domains:

| Domain | Example Problem ID | Complexity |
|---|---|---|
| Precalculus | MATH-500-0 | Convert rectangular to polar coordinates |
| Algebra | MATH-500-43 | Solve rational equation with absolute values |
| Geometry | MATH-500-127 | Calculate area using coordinate geometry |
| Number Theory | MATH-500-248 | Modular arithmetic with large exponents |
| Counting & Probability | MATH-500-352 | Combinatorial selection with constraints |

**Sources:** data/MATH-500/test.parquet (lines 1-500, problem records)

### LaTeX and Asymptote Content

MATH-500 problems frequently contain:

1. **Inline LaTeX**: Mathematical expressions within text (e.g., `$x^2 + 3x - 4$`)
2. **Display LaTeX**: Centered equations using `\[` delimiters
3. **Asymptote Code**: Embedded geometry diagram specifications

```mermaid
graph TD
    PROB["Problem Text"]
    
    INLINE["Inline Math<br/>$...$ delimiters"]
    DISPLAY["Display Math<br/>\\[...\\] delimiters"]
    ASY["Asymptote Block<br/>[asy]...[/asy]"]
    
    PROB --> INLINE
    PROB --> DISPLAY
    PROB --> ASY
    
    ASY --> DRAW["draw() commands"]
    ASY --> LABEL["label() commands"]
    ASY --> DOT["dot() commands"]
    
    DRAW --> GEOM["Geometric figures:<br/>lines, circles, polygons"]
    LABEL --> ANNOT["Annotations:<br/>point labels, measurements"]
    DOT --> POINTS["Marked points"]
```

**Sources:** data/MATH-500/test.parquet (lines 1-500, Asymptote code blocks in problem statements)

---

## Minerva

### Dataset Characteristics

Minerva is a STEM-focused benchmark emphasizing problems that require multi-step reasoning, symbolic manipulation, and scientific domain knowledge. Problems span mathematics, physics, and chemistry contexts.

```mermaid
graph TB
    subgraph File["data/Minerva/test.parquet"]
        COUNT["~1000 problems"]
    end
    
    subgraph Domains["Problem Domains"]
        CALC["Calculus<br/>Integration, limits"]
        PHYS["Physics<br/>Mechanics, E&M"]
        CHEM["Chemistry<br/>Stoichiometry"]
        ALG["Algebra<br/>Symbolic manipulation"]
    end
    
    subgraph Difficulty["Difficulty Levels"]
        HS["High School"]
        UG["Undergraduate"]
        GRAD["Graduate Level"]
    end
    
    File --> Domains
    File --> Difficulty
    
    Domains --> STEM["STEM Integration<br/>Cross-disciplinary problems"]
    Difficulty --> RANGE["Broader range than MATH-500"]
```

**Sources:** Diagram 1 (Overall System Architecture), Diagram 4 (Dataset Organization and Schema)

### Distinguishing Features

Minerva problems typically require:

- **Symbolic manipulation**: Working with variables and parameters
- **Unit conversion**: Physics and chemistry unit awareness
- **Multi-step derivations**: Chain multiple reasoning steps
- **Scientific context**: Domain-specific terminology and conventions

**Sources:** README.md (benchmark descriptions)

---

## Olympiad-Bench

### Dataset Characteristics

Olympiad-Bench contains advanced mathematical competition problems at the olympiad level, representing some of the most challenging problems in the evaluation suite.

```mermaid
graph TB
    subgraph File["data/Olympiad-Bench/test.parquet"]
        ADV["Advanced Problems"]
    end
    
    subgraph Difficulty["Difficulty Characteristics"]
        IMO["IMO-level difficulty"]
        PROOF["Proof-oriented"]
        NOVEL["Novel problem-solving strategies"]
    end
    
    subgraph Domains["Primary Domains"]
        NT["Number Theory<br/>Advanced properties"]
        COMB["Combinatorics<br/>Complex counting"]
        GEO["Geometry<br/>Synthetic proofs"]
        ALG["Algebra<br/>Functional equations"]
    end
    
    File --> Difficulty
    File --> Domains
    
    Difficulty --> CEILING["Upper bound on<br/>model capabilities"]
    Domains --> DIVERSE["Domain diversity"]
```

**Sources:** Diagram 1 (Overall System Architecture), README.md (benchmark descriptions)

### Evaluation Strategy

Olympiad-Bench problems use the same N=4 generation strategy as other standard benchmarks, despite their higher difficulty:

| Benchmark Type | N | Rationale |
|---|---|---|
| Competition (AIME, AMC) | 32 | Statistical confidence for time-sensitive results |
| Standard (MATH-500, Minerva, Olympiad-Bench) | 4 | Efficiency for established benchmarks |

**Sources:** Diagram 5 (Parallel Processing Architecture), README.md (generation parameters)

---

## Common Characteristics

### Unified Schema

All three standard benchmarks share the same Parquet schema structure:

```mermaid
graph LR
    subgraph Schema["Common Parquet Fields"]
        P["prompt"]
        DS["data_source"]
        A["ability"]
        RM["reward_model"]
        EI["extra_info"]
    end
    
    subgraph prompt["prompt Field"]
        ROLE["role: 'user' or 'assistant'"]
        CONTENT["content: problem text"]
    end
    
    subgraph reward_model["reward_model Field"]
        GT["ground_truth"]
        STYLE["style"]
    end
    
    subgraph extra_info["extra_info Field"]
        IDX["index: problem ID"]
        SPLIT["split: 'test'"]
    end
    
    P --> prompt
    RM --> reward_model
    EI --> extra_info
```

**Sources:** data/MATH-500/test.parquet (schema), Diagram 4 (Dataset Organization and Schema)

### Problem Indexing

Each problem has a unique identifier in the `extra_info.index` field:

- **MATH-500**: `"MATH-500-0"` through `"MATH-500-499"`
- **Minerva**: `"Minerva-{id}"`
- **Olympiad-Bench**: `"Olympiad-Bench-{id}"`

**Sources:** data/MATH-500/test.parquet (extra_info field inspection)

### Ground Truth Format

Ground truth answers are stored as LaTeX strings in `reward_model.ground_truth`:

```mermaid
graph TD
    GT["ground_truth"]
    
    LATEX["LaTeX Format"]
    
    GT --> LATEX
    
    LATEX --> SIMPLE["Simple: '14'"]
    LATEX --> FRAC["Fractions: '\\frac{14}{3}'"]
    LATEX --> EXPR["Expressions: 'p - q'"]
    LATEX --> COORD["Coordinates: '\\left( 3, \\frac{\\pi}{2} \\right)'"]
    LATEX --> COMPLEX["Complex: '-2 + 7i'"]
    LATEX --> SET["Sets: '(6,31,-1)'"]
```

**Sources:** data/MATH-500/test.parquet (ground_truth field examples)

---

## Integration with Evaluation Pipeline

### Generation Phase

Standard benchmarks are processed by [evals/gen_vllm.py]() using efficient generation parameters:

```mermaid
graph TB
    subgraph Input["Standard Benchmark Input"]
        PARQUET["*.parquet files<br/>data/{benchmark}/test.parquet"]
    end
    
    subgraph GenParams["gen_vllm.py Parameters"]
        N["n_generate=4"]
        TEMP["temperature=0.7"]
        TOPP["top_p=0.9"]
        MAX["max_tokens=31744"]
    end
    
    subgraph Output["Generated Solutions"]
        JSONL["{benchmark}_t0.7_p0.9_n4-MNT31744.jsonl"]
    end
    
    subgraph Structure["JSONL Structure"]
        EXID["example_id: problem identifier"]
        SEED["seed: 0,1,2,3"]
        OUT["output: model response"]
        ANS["answer: extracted answer"]
        GTRUTH["ground_truth: expected answer"]
    end
    
    PARQUET --> GenParams
    GenParams --> N
    N --> Output
    
    JSONL --> Structure
```

**Sources:** evals/gen_vllm.py (generation logic), Diagram 2 (End-to-End Data Flow), Diagram 5 (Parallel Processing Architecture)

### Grading Phase

The [evals/grade.py]() script processes generated solutions using hybrid verification:

```mermaid
graph TB
    JSONL["Generated JSONL<br/>4 solutions per problem"]
    
    PARSE["Parse Solutions<br/>Extract answers from \\boxed{}"]
    
    RULE["Rule-Based Verification<br/>utils.grade_answer_verl"]
    
    DECISION{"Definitive<br/>Result?"}
    
    MODEL["Model-Based Verification<br/>CompassVerifier-3B"]
    
    METRICS["Compute Metrics<br/>mean_score, best_score, etc."]
    
    RESULTS["grading_results.json<br/>Per-benchmark aggregation"]
    
    JSONL --> PARSE
    PARSE --> RULE
    RULE --> DECISION
    DECISION -->|Yes| METRICS
    DECISION -->|No| MODEL
    MODEL --> METRICS
    METRICS --> RESULTS
```

**Sources:** evals/grade.py (grading logic), Diagram 2 (End-to-End Data Flow), Diagram 3 (Hybrid Verification System)

### Output Organization

Results are organized by model and benchmark:

```
justrl_eval_outputs/
├── JustRL-DeepSeek-1.5B/
│   ├── math-500_t0.7_p0.9_n4-MNT31744.jsonl
│   ├── minerva_t0.7_p0.9_n4-MNT31744.jsonl
│   ├── olympiad-bench_t0.7_p0.9_n4-MNT31744.jsonl
│   └── grading_results.json
└── JustRL-Nemotron-1.5B/
    ├── math-500_t0.7_p0.9_n4-MNT31744.jsonl
    ├── minerva_t0.7_p0.9_n4-MNT31744.jsonl
    ├── olympiad-bench_t0.7_p0.9_n4-MNT31744.jsonl
    └── grading_results.json
```

**Sources:** Diagram 6 (Output Organization and Metrics), README.md (output structure)

---

## Metrics and Evaluation

### Computed Metrics

For each standard benchmark, [evals/grade.py]() computes:

| Metric | Description | Formula |
|---|---|---|
| `mean_score` | Average correctness across all N=4 generations | `sum(correct) / (problems × N)` |
| `best_score` | Pass@N accuracy (best of N generations) | `sum(any_correct) / problems` |
| `distinct_4gram` | Response diversity measure | n-gram uniqueness ratio |
| `solve_none` | Problems with 0/4 correct | Count of all-incorrect problems |
| `solve_all` | Problems with 4/4 correct | Count of all-correct problems |
| `format_error_rollouts` | Responses missing `\boxed{}` | Count of parse failures |

**Sources:** evals/grade.py (metrics computation), Diagram 6 (Output Organization and Metrics)

### Example Results Structure

```json
{
  "math-500": {
    "mean_score": 0.742,
    "best_score": 0.856,
    "distinct_4gram": 0.923,
    "solve_none": 18,
    "solve_all": 312,
    "format_error_rollouts": 7,
    "hyperparameters": {
      "temperature": 0.7,
      "top_p": 0.9,
      "n_generate": 4,
      "max_tokens": 31744
    }
  }
}
```

**Sources:** Diagram 6 (Output Organization and Metrics), evals/grade.py (JSON output format)

---

## Comparison with Competition Benchmarks

### Key Differences

```mermaid
graph TB
    subgraph Standard["Standard Benchmarks<br/>(MATH-500, Minerva, Olympiad-Bench)"]
        RESEARCH["Research datasets"]
        STATIC["Static problem sets"]
        N4["N=4 generations"]
        BROAD["Broad difficulty distribution"]
    end
    
    subgraph Competition["Competition Benchmarks<br/>(AIME, AMC, BRUMO, etc.)"]
        ACTUAL["Actual competitions"]
        TEMPORAL["Time-sensitive"]
        N32["N=32 generations"]
        UNIFORM["Uniform competition difficulty"]
    end
    
    Standard -.Different.-> Competition
    
    RESEARCH -.vs.-> ACTUAL
    STATIC -.vs.-> TEMPORAL
    N4 -.vs.-> N32
    BROAD -.vs.-> UNIFORM
```

**Sources:** Diagram 1 (Overall System Architecture), README.md (benchmark comparison)

### When to Use Each

| Use Case | Recommended Benchmarks |
|---|---|
| **General capability assessment** | Standard benchmarks (MATH-500, Minerva) |
| **Competition performance prediction** | Competition benchmarks (AIME, AMC) |
| **Difficulty ceiling evaluation** | Olympiad-Bench |
| **Domain-specific analysis** | Filter by `problem_type` field in any benchmark |
| **Rapid iteration** | Standard benchmarks (N=4 is faster) |
| **Statistical confidence** | Competition benchmarks (N=32 provides more samples) |

**Sources:** README.md (evaluation strategy), Diagram 5 (Parallel Processing Architecture)

---

# Page: Dataset Schema and Format

# Dataset Schema and Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [data/AIME24/test.parquet](data/AIME24/test.parquet)
- [data/BRUMO25/test.parquet](data/BRUMO25/test.parquet)
- [data/MATH-500/test.parquet](data/MATH-500/test.parquet)

</details>



This document provides a comprehensive technical specification of the Parquet schema used across all nine mathematical reasoning benchmarks in the JustRL evaluation system. It defines field structures, data types, nested object hierarchies, and content formatting conventions.

For information about the characteristics and origins of individual benchmarks, see [Competition Benchmarks](#4.1) and [Standard Benchmarks](#4.2). For details on how these schemas are processed during evaluation, see [Generation Phase](#3.1) and [Grading Phase](#3.2).

## Schema Overview

The JustRL benchmark collection uses **two distinct Parquet schemas** depending on the dataset origin. While both schemas contain the same semantic information (problem statement, ground truth answer, metadata), their structural organization differs significantly.

```mermaid
graph TB
    subgraph "Schema Variant A: Structured Prompt Format"
        A1["AIME24"]
        A2["AIME25"]
        A3["AMC23"]
        A4["MATH-500"]
        A5["Minerva"]
        A6["Olympiad-Bench"]
    end
    
    subgraph "Schema Variant B: Flat Problem Format"
        B1["BRUMO25"]
        B2["CMIMC25"]
        B3["HMMT25"]
    end
    
    subgraph "Common Parquet Format"
        P[".parquet files"]
    end
    
    A1 --> S1["prompt field<br/>List[Dict[role, content]]"]
    A2 --> S1
    A3 --> S1
    A4 --> S1
    A5 --> S1
    A6 --> S1
    
    B1 --> S2["problem field<br/>String"]
    B2 --> S2
    B3 --> S2
    
    S1 --> P
    S2 --> P
    
    P --> G["gen_vllm.py<br/>Unified Loader"]
    
    style S1 fill:#e8f4f8
    style S2 fill:#fff9e6
    style G fill:#e1f5ff
```

**Sources**: [data/AIME24/test.parquet:1-79](), [data/BRUMO25/test.parquet:1-63](), README.md

## Schema Variant A: Structured Prompt Format

This schema is used by **AIME24, AIME25, AMC23, MATH-500, Minerva, and Olympiad-Bench**. It organizes problems as structured conversation prompts compatible with chat model interfaces.

### Field Structure

```mermaid
graph TB
    ROOT["Dataset Record"]
    
    ROOT --> PROMPT["prompt<br/>List[Dict]"]
    ROOT --> DS["data_source<br/>String"]
    ROOT --> ABILITY["ability<br/>String"]
    ROOT --> RM["reward_model<br/>Dict"]
    ROOT --> EI["extra_info<br/>Dict"]
    
    PROMPT --> P_ELEM["element<br/>Dict"]
    P_ELEM --> ROLE["role<br/>String"]
    P_ELEM --> CONTENT["content<br/>String"]
    
    RM --> GT["ground_truth<br/>String"]
    RM --> STYLE["style<br/>String"]
    
    EI --> INDEX["index<br/>String"]
    EI --> SPLIT["split<br/>String"]
    
    style ROOT fill:#e8f4f8
    style RM fill:#fdebd0
    style EI fill:#fff9e6
```

**Sources**: [data/AIME24/test.parquet:65-79]()

### Field Definitions Table

| Field Path | Data Type | Description | Example Values |
|------------|-----------|-------------|----------------|
| `prompt` | `List[Dict]` | Structured conversation with role/content pairs | See below |
| `prompt[].role` | `String` | Speaker role in conversation | `"user"`, `"assistant"` |
| `prompt[].content` | `String` | Problem statement or response text | LaTeX-formatted problem |
| `data_source` | `String` | Dataset identifier | `"AIME24"`, `"MATH-500"` |
| `ability` | `String` | Domain classification | `"math"` (universal) |
| `reward_model.ground_truth` | `String` | Expected answer in `\boxed{}` format | `"\boxed{204}"`, `"\boxed{\frac{902}{113}}"` |
| `reward_model.style` | `String` | Verification method hint | `"rule"` (string-matching) |
| `extra_info.index` | `String` | Problem identifier within dataset | `"AIME24-0"` through `"AIME24-29"` |
| `extra_info.split` | `String` | Dataset split designation | `"test"` (all benchmarks) |

**Sources**: [data/AIME24/test.parquet:65-79]()

### Prompt Structure Pattern

The `prompt` field always contains a single element list with a user message:

```python
[
    {
        "role": "user",
        "content": "<LaTeX-formatted problem statement>"
    }
]
```

This structure supports potential multi-turn conversations (though current benchmarks use single-turn only) and enables direct compatibility with Hugging Face `transformers` chat templates via `apply_chat_template()`.

**Sources**: [data/AIME24/test.parquet:1-63](), [evals/gen_vllm.py]() (processes prompt field)

## Schema Variant B: Flat Problem Format

This schema is used by **BRUMO25, CMIMC25, and HMMT25** (recent 2025 competition datasets). It uses a simplified flat structure with direct problem text.

### Field Structure

```mermaid
graph TB
    ROOT["Dataset Record"]
    
    ROOT --> IDX["problem_idx<br/>Int64"]
    ROOT --> PROB["problem<br/>String"]
    ROOT --> ANS["answer<br/>String"]
    ROOT --> TYPE["problem_type<br/>List[String]"]
    
    TYPE --> T1["element[0]<br/>String"]
    TYPE --> T2["element[1]<br/>String"]
    TYPE --> T3["element[...]<br/>String"]
    
    style ROOT fill:#e8f4f8
    style TYPE fill:#fdebd0
```

**Sources**: [data/BRUMO25/test.parquet:1-63]()

### Field Definitions Table

| Field | Data Type | Description | Example Values |
|-------|-----------|-------------|----------------|
| `problem_idx` | `Int64` | Zero-indexed problem number | `0`, `1`, `2`, ..., `29` |
| `problem` | `String` | Raw LaTeX-formatted problem statement | LaTeX problem text |
| `answer` | `String` | Ground truth answer (not always in `\boxed{}`) | `"2^{99}"`, `"\frac{1}{9}"`, `"\sqrt{13}}{2}"` |
| `problem_type` | `List[String]` | Mathematical domain tags | `["Geometry"]`, `["Algebra", "Number Theory"]` |

**Sources**: [data/BRUMO25/test.parquet:1-63]()

### Problem Type Categories

The `problem_type` field uses standard mathematical domain classifications:

| Category | Description |
|----------|-------------|
| `"Algebra"` | Polynomial equations, sequences, functional equations |
| `"Geometry"` | Planar and solid geometry, trigonometry |
| `"Number Theory"` | Divisibility, modular arithmetic, prime numbers |
| `"Combinatorics"` | Counting, probability, graph theory |

Problems can have **multiple types** (e.g., `["Algebra", "Number Theory"]` for problems involving both algebraic manipulation and modular arithmetic).

**Sources**: [data/BRUMO25/test.parquet:56-62]()

## Schema Unification in Code

The evaluation pipeline handles both schema variants transparently through conditional loading logic:

```mermaid
graph LR
    INPUT["Parquet File"]
    
    INPUT --> LOAD["pd.read_parquet"]
    LOAD --> CHECK{"Check Schema"}
    
    CHECK -->|"has 'prompt'"| PA["Schema A Processor"]
    CHECK -->|"has 'problem'"| PB["Schema B Processor"]
    
    PA --> EXTRACT_A["Extract from<br/>prompt[0]['content']"]
    PB --> EXTRACT_B["Extract from<br/>problem field"]
    
    EXTRACT_A --> UNIFIED["Unified Problem<br/>Representation"]
    EXTRACT_B --> UNIFIED
    
    UNIFIED --> GT_A["ground_truth from<br/>reward_model"]
    UNIFIED --> GT_B["ground_truth from<br/>answer field"]
    
    GT_A --> OUTPUT["Standard Output<br/>Format"]
    GT_B --> OUTPUT
    
    style CHECK fill:#fff9e6
    style UNIFIED fill:#e1f5ff
```

**Sources**: [evals/gen_vllm.py]() (loads both schemas), [evals/grade.py]() (processes both formats)

## Content Formatting Conventions

### LaTeX Mathematical Notation

All problem statements extensively use LaTeX for mathematical expressions, enclosed in `$...$` (inline) or `\[...\]` (display) delimiters.

**Common LaTeX Constructs:**

| Construct | Usage | Example |
|-----------|-------|---------|
| `\frac{m}{n}` | Fractions | `$\frac{13}{2}$` |
| `\sqrt{x}` | Square roots | `$\sqrt{41}$` |
| `^{exponent}` | Superscripts | `$x^{4}$`, `$2^{99}$` |
| `_{subscript}` | Subscripts | `$C_{1}$`, `$a_{n}$` |
| `\boxed{answer}` | Answer boxes | `\boxed{204}` (ground truth format) |
| `\text{...}` | Text within math | `$\text{ and }$` |
| `\begin{cases}...\end{cases}` | Piecewise functions | Multi-line definitions |
| `\ldots` | Ellipsis | `$1, 2, 3, \ldots, 10$` |
| `\cdots` | Centered dots | `$a + b + \cdots + z$` |
| `\left(...\right)` | Auto-sized delimiters | `$\left(\frac{1}{x}\right)$` |

**Sources**: [data/AIME24/test.parquet:1-63](), [data/BRUMO25/test.parquet:1-55]()

### Asymptote Graphics Code

Geometry problems frequently embed Asymptote code (a vector graphics language) within `[asy]...[/asy]` blocks to define diagrams:

```
[asy]
unitsize(0.3 inch);
draw(ellipse((0,0), 3, 1.75));
draw((0,2.4)--(0,-0.15));
draw((0,-0.15)--(0,-1.75), dashed);
[/asy]
```

These code blocks are **not rendered** during evaluation - they serve as descriptive supplements to the problem text. Models must solve problems based on textual descriptions, not visual parsing.

**Sources**: [data/AIME24/test.parquet:58-59]()

### Answer Format Requirements

Ground truth answers follow strict formatting rules for automated verification:

**Schema A (`reward_model.ground_truth`):**
- Always wrapped in `\boxed{...}`
- Contains LaTeX-formatted answer
- Examples: `\boxed{204}`, `\boxed{\frac{902}{113}}`, `\boxed{2^{99}}`

**Schema B (`answer`):**
- May or may not use `\boxed{}` wrapper
- Often raw LaTeX expression
- Examples: `2^{99}`, `\frac{1}{9}`, `\sqrt{13}}{2}` (note: malformed)

The grading system normalizes both formats before comparison via `extract_boxed_answer()` and `normalize_answer()` utilities.

**Sources**: [evals/utils.py]() (answer extraction), [data/AIME24/test.parquet:64-65](), [data/BRUMO25/test.parquet:56-57]()

## Metadata and Problem Identification

### Index Format Patterns

**Schema A (`extra_info.index`):**
- Format: `{DATASET}-{NUMBER}`
- Zero-indexed numbering
- Examples: `"AIME24-0"`, `"AIME24-29"`, `"MATH-500-0"`

**Schema B (`problem_idx`):**
- Simple integer index
- Zero-indexed numbering
- Examples: `0`, `1`, `2`, ..., `29`

These identifiers enable precise problem tracking in output JSONL files via the `example_id` field.

**Sources**: [data/AIME24/test.parquet:66-79](), [data/BRUMO25/test.parquet:1-2]()

### Data Split Convention

All benchmarks use `split="test"` exclusively. There are no train/validation splits in the evaluation datasets - they serve purely as held-out test sets.

**Sources**: [data/AIME24/test.parquet:73-79]()

## Parquet Encoding Details

### Compression and Storage

All Parquet files use Arrow encoding with the following characteristics:

**Encoding Metadata (from Schema A files):**
```
parquet-cpp-arrow version 19.0.1
ARROW:schema (embedded JSON metadata)
```

**Key Properties:**
- **Compression**: Automatic (Snappy default)
- **Row Group Size**: Dataset-dependent (30 rows for AIME24)
- **Column Encoding**: Dictionary encoding for repeated strings
- **Nested Types**: Proper List and Struct encodings

**Sources**: [data/AIME24/test.parquet:65-79](), [data/BRUMO25/test.parquet:62-63]()

### Schema Metadata JSON

Schema A embeds Hugging Face Datasets metadata in Arrow format:

```json
{
  "info": {
    "features": {
      "prompt": [{"content": {"dtype": "string"}, "role": {"dtype": "string"}}],
      "data_source": {"dtype": "string"},
      "ability": {"dtype": "string"},
      "reward_model": {
        "ground_truth": {"dtype": "string"},
        "style": {"dtype": "string"}
      },
      "extra_info": {
        "index": {"dtype": "string"},
        "split": {"dtype": "string"}
      }
    }
  }
}
```

This metadata enables compatibility with Hugging Face `datasets` library for loading via `load_dataset("parquet", ...)`.

**Sources**: [data/AIME24/test.parquet:65-79]()

## Loading and Access Patterns

### Python Loading Examples

**Using pandas (direct Parquet access):**
```python
import pandas as pd
df = pd.read_parquet("data/AIME24/test.parquet")
problem = df.iloc[0]["prompt"][0]["content"]
answer = df.iloc[0]["reward_model"]["ground_truth"]
```

**Using Hugging Face datasets (Schema A):**
```python
from datasets import load_dataset
dataset = load_dataset("parquet", data_files="data/AIME24/test.parquet")
example = dataset["train"][0]  # Note: "train" is the default split name
problem = example["prompt"][0]["content"]
```

**Sources**: [evals/gen_vllm.py]() (loads datasets), [data/AIME24/test.parquet:65-79]()

## Field Usage in Evaluation Pipeline

The following diagram shows how schema fields map to evaluation pipeline stages:

```mermaid
graph TB
    subgraph "Schema A Fields"
        SA_PROMPT["prompt[0]['content']"]
        SA_GT["reward_model.ground_truth"]
        SA_IDX["extra_info.index"]
    end
    
    subgraph "Schema B Fields"
        SB_PROB["problem"]
        SB_ANS["answer"]
        SB_IDX["problem_idx"]
    end
    
    subgraph "gen_vllm.py Processing"
        GEN_LOAD["load_dataset()"]
        GEN_TEMPLATE["apply_chat_template()"]
        GEN_VLLM["vLLM.generate()"]
    end
    
    subgraph "JSONL Output"
        OUT_ID["example_id"]
        OUT_OUTPUT["output"]
        OUT_GT["ground_truth"]
    end
    
    subgraph "grade.py Processing"
        GRADE_PARSE["extract_boxed_answer()"]
        GRADE_NORM["normalize_answer()"]
        GRADE_VERIFY["grade_answer_verl()"]
    end
    
    SA_PROMPT --> GEN_LOAD
    SA_GT --> GEN_LOAD
    SA_IDX --> GEN_LOAD
    
    SB_PROB --> GEN_LOAD
    SB_ANS --> GEN_LOAD
    SB_IDX --> GEN_LOAD
    
    GEN_LOAD --> GEN_TEMPLATE
    GEN_TEMPLATE --> GEN_VLLM
    
    GEN_VLLM --> OUT_OUTPUT
    SA_GT --> OUT_GT
    SB_ANS --> OUT_GT
    SA_IDX --> OUT_ID
    SB_IDX --> OUT_ID
    
    OUT_OUTPUT --> GRADE_PARSE
    OUT_GT --> GRADE_NORM
    
    GRADE_PARSE --> GRADE_VERIFY
    GRADE_NORM --> GRADE_VERIFY
    
    style GEN_LOAD fill:#e1f5ff
    style GEN_VLLM fill:#e1f5ff
    style GRADE_VERIFY fill:#ffe1f5
```

**Sources**: [evals/gen_vllm.py](), [evals/grade.py](), [evals/utils.py]()

## Schema Validation and Consistency

### Required Field Presence

**Schema A Validation:**
- `prompt` must be non-empty list
- `prompt[0]` must contain `role` and `content` keys
- `reward_model` must contain `ground_truth`
- `extra_info` must contain `index`

**Schema B Validation:**
- `problem_idx` must be non-negative integer
- `problem` must be non-empty string
- `answer` must be non-empty string
- `problem_type` must be non-empty list

The evaluation pipeline does **not** perform explicit schema validation - it assumes datasets are correctly formatted. Invalid schemas cause runtime errors during generation.

**Sources**: [evals/gen_vllm.py]() (implicit validation via field access)

### Cross-Dataset Consistency

Despite schema differences, all datasets maintain semantic consistency:

| Semantic Field | Schema A Source | Schema B Source |
|----------------|-----------------|-----------------|
| Problem Statement | `prompt[0]['content']` | `problem` |
| Ground Truth Answer | `reward_model.ground_truth` | `answer` |
| Problem Identifier | `extra_info.index` | `problem_idx` |
| Dataset Name | `data_source` | (inferred from file path) |
| Domain Type | `ability` (always "math") | `problem_type` |

**Sources**: README.md, [evals/gen_vllm.py]()

## Special Characters and Encoding

### Unicode Support

Parquet files store all text fields in UTF-8 encoding, supporting:
- Mathematical symbols: ∞, ≤, ≥, π, ∑, ∏
- Greek letters: α, β, γ, Δ, θ, λ, μ, σ, ω
- Special operators: ⊕, ⊗, ∘, •

These are typically rendered via LaTeX commands (`\infty`, `\pi`, etc.) rather than raw Unicode, but the schema supports both.

**Sources**: [data/AIME24/test.parquet:1-63](), [data/BRUMO25/test.parquet:1-55]()

### Escaped Characters

LaTeX backslashes and braces are stored literally without escaping in Parquet strings. The evaluation pipeline handles raw LaTeX directly.

**Sources**: [data/AIME24/test.parquet:1-63]()

---

# Page: JustRL Training Recipe

# JustRL Training Recipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the minimalist training approach used to create the JustRL models (JustRL-DeepSeek-1.5B and JustRL-Nemotron-1.5B). The training recipe demonstrates that competitive reinforcement learning performance at 1.5B scale can be achieved through deliberate simplicity: single-stage training, fixed hyperparameters, and standard algorithms without complex multi-stage pipelines or dynamic schedules.

**Note**: This repository focuses on evaluation infrastructure. The training code is not included, but the training methodology is fully documented here. For evaluation system details, see [System Architecture](#3). For the models trained using this recipe, see the [Hugging Face collection](https://huggingface.co/collections/hbx/justrl).

**Sources**: [README.md:149-165]()

---

## Training Philosophy: Simplicity at Scale

The JustRL approach explicitly rejects complexity in favor of simplicity at every decision point. The core hypothesis is that careful implementation of simple techniques can match or exceed complex multi-stage approaches, while being more reproducible, debuggable, and computationally efficient.

### Design Principles

| Principle | Implementation | Alternative (Rejected) |
|-----------|----------------|------------------------|
| **Single-Stage Training** | No curriculum, no stage transitions | Multi-stage pipelines with warmup/finetuning phases |
| **Fixed Hyperparameters** | Constants throughout training | Adaptive schedules, learning rate decay |
| **Simple Verification** | String-matching DAPO verifier | Symbolic computation (SymPy), model-based verification |
| **Standard Algorithm** | GRPO with binary rewards | Custom RL variants, complex reward shaping |
| **Raw Data** | DAPO-Math-17k unfiltered | Difficulty-based filtering, dynamic sampling |
| **Minimal Stabilization** | Gradient clipping only | Length penalties, KL constraints, multiple regularizers |

**Sources**: [README.md:149-162]()

---

## Core Algorithm: GRPO with Binary Rewards

```mermaid
graph TD
    subgraph "Standard GRPO Algorithm"
        P["Policy Model<br/>(JustRL-DeepSeek-1.5B<br/>or JustRL-Nemotron-1.5B)"]
        S["Sampling Phase<br/>Generate solutions<br/>for math problems"]
        V["DAPO Verifier<br/>String-matching<br/>binary rewards"]
        R["Reward Assignment<br/>correct = +1<br/>incorrect = 0"]
        G["Gradient Computation<br/>GRPO objective<br/>with clip-higher"]
        U["Policy Update<br/>Fixed learning rate<br/>No schedules"]
    end
    
    D["DAPO-Math-17k<br/>Training Dataset"] --> S
    P --> S
    S --> V
    V --> R
    R --> G
    G --> U
    U --> P
    
    subgraph "Stabilization (Minimal)"
        C["Gradient Clipping<br/>'clip higher' only"]
        L["Length Control<br/>16K context cap<br/>No explicit penalties"]
    end
    
    G --> C
    C --> U
    S --> L
```

**GRPO (Group Relative Policy Optimization)** is the core algorithm, using binary outcome rewards based on answer correctness. The training loop follows standard policy gradient methods without algorithmic innovations or complex reward shaping.

### Binary Reward Structure

- **Correct Answer**: Reward = +1
- **Incorrect Answer**: Reward = 0
- **No Partial Credit**: Unlike some approaches that use graded rewards or process supervision, JustRL uses simple binary outcomes

**Sources**: [README.md:153-154]()

---

## Training Components

### Reward System: DAPO Verifier

The training reward comes from a simple **DAPO verifier** that performs string-matching comparison between predicted and ground-truth answers. This is intentionally simpler than the hybrid verification system used during evaluation.

```mermaid
graph LR
    subgraph "Training Verifier (Simple)"
        M["Model Output"]
        E["Extract Answer<br/>Parse boxed"]
        N["Normalize<br/>String cleaning"]
        C["String Match<br/>Exact comparison"]
        B["Binary Reward<br/>0 or 1"]
    end
    
    M --> E
    E --> N
    N --> C
    C --> B
    
    subgraph "Evaluation Verifier (Robust)"
        R["Rule-Based<br/>grade_answer_verl"]
        MV["Model-Based<br/>CompassVerifier-3B"]
        S["Symbolic<br/>SymPy comparison"]
    end
    
    B -.->|"Training uses<br/>simple verifier"| R
    R -.->|"Evaluation adds<br/>robustness"| MV
    R -.->|"Evaluation adds<br/>symbolic math"| S
    
    style B fill:#f0f0f0
    style R fill:#f0f0f0
    style MV fill:#f0f0f0
    style S fill:#f0f0f0
```

**Key Characteristics**:
- **No SymPy**: Unlike evaluation which uses symbolic computation ([evals/utils.py]() functions like `sympy_compare`), training verification is pure string-matching
- **Fast**: String comparison is orders of magnitude faster than symbolic verification, enabling higher throughput
- **Deterministic**: No model-based verification means consistent, reproducible rewards

**Contrast with Evaluation**: The evaluation system uses `grade_answer_verl()` from [evals/utils.py]() which includes normalization, symbolic comparison, and model-based verification via CompassVerifier-3B. This is documented in [Hybrid Verification System](#3.3).

**Sources**: [README.md:155](), [evals/utils.py]()

---

### Training Strategy: Single-Stage Approach

Unlike multi-stage methods that separate supervised fine-tuning, warmup, and reinforcement learning phases, JustRL uses **single-stage training** from start to finish.

```mermaid
graph TB
    subgraph "JustRL Single-Stage"
        S1["Start:<br/>Base Model<br/>(DeepSeek-R1-Distill-Qwen-1.5B<br/>or OpenMath-Nemotron-1.5B)"]
        T1["4000+ Training Steps<br/>GRPO with fixed config"]
        E1["End:<br/>JustRL Model"]
        
        S1 --> T1
        T1 --> E1
    end
    
    subgraph "Multi-Stage Approach (Not Used)"
        S2["Stage 1:<br/>Supervised Fine-Tuning"]
        S3["Stage 2:<br/>Warmup with<br/>scheduled rewards"]
        S4["Stage 3:<br/>Full RL with<br/>curriculum"]
        S5["Stage 4:<br/>Refinement"]
        
        S2 --> S3
        S3 --> S4
        S4 --> S5
    end
    
    T1 -.->|"Simplicity:<br/>No stage transitions<br/>No curriculum"| S2
```

**Benefits**:
- **Monotonic Improvement**: Figure 1 in [README.md:35]() shows smooth performance curves without oscillations or collapses typical of stage transitions
- **Reproducibility**: No subjective decisions about when to transition between stages
- **Computational Efficiency**: 2× less compute than multi-stage approaches (ProRL-V2) while achieving competitive performance

**Sources**: [README.md:39, 156]()

---

### Hyperparameters: Fixed Configuration

All hyperparameters remain **constant throughout training** with no adaptive schedules or dynamic adjustments.

| Hyperparameter | Value | Note |
|----------------|-------|------|
| **Learning Rate** | Fixed (not specified) | No decay schedule |
| **Batch Size** | Fixed (not specified) | No curriculum-based adjustment |
| **Temperature** | Fixed (not specified) | Same throughout training |
| **Sampling Strategy** | Fixed (not specified) | No dynamic exploration |
| **Context Window** | 16K tokens | Hard cap, no dynamic adjustment |

**Consistency Across Models**: Both JustRL-DeepSeek-1.5B and JustRL-Nemotron-1.5B use **identical hyperparameters** without per-model tuning, demonstrating the robustness of the fixed configuration approach.

```mermaid
graph LR
    subgraph "Fixed Hyperparameters (4000+ steps)"
        H1["Step 0:<br/>lr=α, batch=B"]
        H2["Step 2000:<br/>lr=α, batch=B"]
        H3["Step 4000:<br/>lr=α, batch=B"]
    end
    
    H1 --> H2
    H2 --> H3
    
    subgraph "Adaptive Approach (Not Used)"
        A1["Step 0:<br/>lr=α₀, batch=B₀"]
        A2["Step 2000:<br/>lr=α₀/2, batch=B₁"]
        A3["Step 4000:<br/>lr=α₀/4, batch=B₂"]
    end
    
    A1 --> A2
    A2 --> A3
```

**Sources**: [README.md:33, 157]()

---

### Training Data: DAPO-Math-17k

Training uses the **[DAPO-Math-17k](https://huggingface.co/datasets/BytedTsinghua-SIA/DAPO-Math-17k)** dataset, a curated collection of mathematical problems.

```mermaid
graph TD
    D["DAPO-Math-17k<br/>17,000 problems"]
    
    subgraph "Data Processing (Simple)"
        N1["No Difficulty Filtering"]
        N2["No Quality Filtering"]
        N3["No Dynamic Sampling"]
        N4["No Curriculum Ordering"]
    end
    
    D --> N1
    D --> N2
    D --> N3
    D --> N4
    
    subgraph "Training Pipeline"
        N1 & N2 & N3 & N4 --> T["GRPO Training<br/>Fixed data distribution"]
    end
    
    subgraph "Complex Approaches (Not Used)"
        F1["Offline Filtering:<br/>Remove easy/hard"]
        F2["Online Sampling:<br/>Adjust distribution"]
        F3["Curriculum:<br/>Easy → Hard"]
    end
    
    T -.->|"Simplicity:<br/>Raw data"| F1
```

**Data Characteristics**:
- **Size**: 17,000 mathematical problems
- **Coverage**: Diverse mathematical domains (Algebra, Geometry, Number Theory, Combinatorics)
- **Format**: Similar to the evaluation benchmarks documented in [Dataset Schema and Format](#4.3)

**No Data Engineering**: Unlike approaches that filter problems by difficulty, dynamically sample based on model performance, or design curriculum sequences, JustRL uses the raw dataset as-is.

**Sources**: [README.md:158, 164]()

---

### Length Control: 16K Context Cap

Response length is controlled through a simple **16,000 token context cap** with no explicit length penalties or soft constraints.

```mermaid
graph LR
    G["Generation"]
    C["Check Length"]
    T["Truncate at 16K"]
    V["Verify Answer"]
    
    G --> C
    C -->|"> 16K tokens"| T
    C -->|"≤ 16K tokens"| V
    T --> V
    
    subgraph "Alternative Approaches (Not Used)"
        P1["Length Penalty<br/>in reward function"]
        P2["Soft Constraints<br/>KL divergence"]
        P3["Token Budgets<br/>per problem type"]
    end
    
    T -.->|"Simplicity:<br/>Hard cap only"| P1
```

**Implementation Details**:
- **Hard Cap**: Generation stops at 16,000 tokens regardless of completion
- **No Penalties**: The reward function does not penalize length explicitly
- **Generalization**: During evaluation, the generation parameters (documented in [Configuration Reference](#7)) use `max_tokens=31744`, showing the model generalizes beyond training constraints

**Sources**: [README.md:159]()

---

### Stabilization: Gradient Clipping

The only stabilization technique is **"clip higher"** gradient clipping for numerical stability.

```mermaid
graph TD
    C["Compute Gradients<br/>from GRPO objective"]
    G["Gradient Clipping<br/>'clip higher'"]
    U["Update Parameters"]
    
    C --> G
    G --> U
    
    subgraph "Alternative Stabilizers (Not Used)"
        K["KL Divergence<br/>Penalty"]
        E["Entropy<br/>Regularization"]
        V["Value Function<br/>Clipping"]
        M["Multiple Clipping<br/>Strategies"]
    end
    
    G -.->|"Simplicity:<br/>Single technique"| K
```

**"Clip Higher" Technique**: This is a standard gradient clipping approach that prevents extremely large gradient magnitudes from destabilizing training, while allowing gradients below the threshold to pass through unchanged.

**Contrast with Complex Approaches**: Many RL methods use multiple stabilization techniques simultaneously (KL penalties, entropy bonuses, value clipping). JustRL uses only gradient clipping.

**Sources**: [README.md:160]()

---

## Training vs. Evaluation Philosophy

A key design principle is the intentional divergence between training simplicity and evaluation robustness.

```mermaid
graph TB
    subgraph "Training Phase (Simplicity)"
        TM["Simple DAPO Verifier<br/>String matching"]
        TH["Fixed Hyperparameters<br/>No schedules"]
        TD["Raw Dataset<br/>No filtering"]
        TS["Single Stage<br/>No curriculum"]
    end
    
    subgraph "Models"
        M1["JustRL-DeepSeek-1.5B"]
        M2["JustRL-Nemotron-1.5B"]
    end
    
    subgraph "Evaluation Phase (Robustness)"
        EB["9 Benchmarks<br/>Diverse coverage"]
        EV["Hybrid Verification<br/>Rule + Model + Symbolic"]
        EN["Multiple Generations<br/>N=4 to N=64"]
        EM["Comprehensive Metrics<br/>accuracy + diversity"]
    end
    
    TM & TH & TD & TS --> M1
    TM & TH & TD & TS --> M2
    
    M1 --> EB
    M2 --> EB
    
    EB --> EV
    EB --> EN
    EB --> EM
    
    subgraph "Key Insight"
        I["Training Simplicity<br/>+<br/>Rigorous Evaluation<br/>=<br/>Competitive Performance"]
    end
    
    M1 --> I
    M2 --> I
    EM --> I
```

**Training Simplicity**:
- **Fast Iteration**: Simple string-matching verification enables rapid training cycles
- **Reproducibility**: Fixed hyperparameters eliminate subjective tuning decisions
- **Debuggability**: Single-stage training makes issues easier to diagnose

**Evaluation Robustness**:
- **Hybrid Verification**: Combines rule-based (`grade_answer_verl`), symbolic (`sympy_compare`), and model-based (CompassVerifier-3B) verification from [evals/utils.py]()
- **Multiple Benchmarks**: Tests generalization across 9 datasets documented in [Mathematical Benchmarks](#4)
- **Statistical Confidence**: N=32 generations for competitions, N=4 for standard benchmarks

**Code References**:
- Training verification: Simple string-matching (not in repository)
- Evaluation verification: [evals/utils.py]() with `grade_answer_verl()`, `sympy_compare()`, and model-based verification
- Evaluation pipeline: [evals/gen_vllm.py]() and [evals/grade.py]()

**Sources**: [README.md:37-46, 149-165]()

---

## Comparison with Complex Approaches

The table below contrasts JustRL's simple recipe with complex multi-stage approaches:

| Technique | JustRL | ProRL-V2 | QuestA | BroRL |
|-----------|--------|----------|---------|--------|
| **Training Stages** | 1 | Multiple | Multiple (curriculum) | Multiple |
| **Hyperparameter Schedules** | Fixed | Adaptive | Adaptive | Adaptive |
| **Verification During Training** | String-matching | Model-based | Model-based | Model-based |
| **Data Filtering** | None | Difficulty-based | Curriculum-based | Extensive |
| **Compute Budget** | 1× | 2× | 2× | 4.9× |
| **Stabilization Techniques** | Gradient clipping only | Multiple | Multiple | Multiple |

### Performance vs. Compute Efficiency

```mermaid
graph TB
    subgraph "Compute Efficiency Analysis"
        J["JustRL<br/>Compute: 1×<br/>Avg Score: 54.87% (DeepSeek)<br/>64.32% (Nemotron)"]
        P["ProRL-V2<br/>Compute: 2×<br/>Avg Score: 53.08%"]
        B["BroRL<br/>Compute: 4.9×<br/>Avg Score: ~57.50% (AIME24)"]
        Q["QuestA<br/>Compute: 2×<br/>Avg Score: 63.81%"]
    end
    
    J -.->|"50% less compute<br/>1.79% higher score"| P
    J -.->|"79% less compute<br/>competitive performance"| B
    J -.->|"50% less compute<br/>0.51% higher score"| Q
```

**Key Results**:
- **JustRL-DeepSeek-1.5B**: 54.87% average with 1× compute vs. ProRL-V2's 53.08% with 2× compute
- **JustRL-Nemotron-1.5B**: 64.32% average with 1× compute vs. QuestA's 63.81% with 2× compute
- **BroRL**: Uses 4.9× compute by increasing rollouts to 512 per example (exhaustive exploration), which JustRL avoids

**Sources**: [README.md:126-148]()

---

## Training Output: Model Artifacts

The training recipe produces two models available on Hugging Face:

### Model Specifications

| Attribute | JustRL-DeepSeek-1.5B | JustRL-Nemotron-1.5B |
|-----------|---------------------|---------------------|
| **Base Model** | DeepSeek-R1-Distill-Qwen-1.5B | OpenMath-Nemotron-1.5B |
| **Parameters** | 1.5B | 1.5B |
| **Training Steps** | 4000+ | 4000+ |
| **Hyperparameters** | Fixed config | **Identical** to DeepSeek |
| **Training Data** | DAPO-Math-17k | DAPO-Math-17k |
| **Hugging Face** | [hbx/JustRL-DeepSeek-1.5B](https://huggingface.co/hbx/JustRL-DeepSeek-1.5B) | [hbx/JustRL-Nemotron-1.5B](https://huggingface.co/hbx/JustRL-Nemotron-1.5B) |

**Identical Configuration**: Both models use the exact same hyperparameters without per-model tuning, demonstrating the robustness of the simple recipe across different base models with different strengths (DeepSeek starts weaker, Nemotron starts stronger).

**Evaluation Usage**: These models are loaded by [evals/gen_vllm.py]() using vLLM for efficient inference during evaluation. See [Generation Phase](#3.1) for details.

**Sources**: [README.md:28-33]()

---

## Reproducibility and Transparency

While the training code is not included in this repository, the training recipe is fully specified:

```mermaid
graph TD
    subgraph "Published Information"
        R["README.md<br/>Training Recipe Section<br/>(Lines 149-165)"]
        P["ArXiv Paper<br/>2512.16649<br/>Full methodology"]
        B["Blog Post<br/>Notion documentation<br/>Detailed comparisons"]
        M["Model Weights<br/>Hugging Face<br/>Open release"]
    end
    
    subgraph "Reproducibility Assets"
        D["Training Dataset<br/>DAPO-Math-17k<br/>Public access"]
        E["Evaluation Code<br/>This repository<br/>Complete scripts"]
        O["Evaluation Outputs<br/>Google Drive<br/>Raw results"]
    end
    
    R --> RE["Reproduce<br/>Training"]
    P --> RE
    B --> RE
    M --> RE
    
    D --> RE
    
    M --> RV["Reproduce<br/>Evaluation"]
    E --> RV
    O --> RV
```

**Available Resources**:
- **Training Recipe**: Documented in [README.md:149-165]()
- **Models**: Released on [Hugging Face](https://huggingface.co/collections/hbx/justrl)
- **Training Data**: [DAPO-Math-17k](https://huggingface.co/datasets/BytedTsinghua-SIA/DAPO-Math-17k)
- **Evaluation Code**: Complete pipeline in [evals/]()
- **Evaluation Outputs**: Raw results on [Google Drive](https://drive.google.com/file/d/1G5oHTNYR8edbj6NLDgY8_6X3SB1MDngc/view)
- **Paper**: Full methodology in [arXiv:2512.16649](https://arxiv.org/abs/2512.16649)
- **Blog**: Detailed comparisons in [Notion](https://relieved-cafe-fe1.notion.site/JustRL-Scaling-a-1-5B-LLM-with-a-Simple-RL-Recipe-24f6198b0b6b80e48e74f519bfdaf0a8)

**Sources**: [README.md:16-21, 99-101, 162, 166-178]()

---

## Summary: The Simple Recipe

The JustRL training recipe can be summarized as making the simplest possible choice at every decision point:

1. **Algorithm**: Standard GRPO (no custom variants)
2. **Rewards**: Binary outcomes from string-matching (no complex reward shaping)
3. **Training**: Single-stage (no curriculum or multi-phase pipelines)
4. **Hyperparameters**: Fixed throughout (no adaptive schedules)
5. **Data**: Raw DAPO-Math-17k (no filtering or dynamic sampling)
6. **Length Control**: Hard 16K cap (no soft penalties)
7. **Stabilization**: Gradient clipping only (no multiple regularizers)

This deliberate simplicity achieves **competitive performance** with **2× less compute** than multi-stage approaches, demonstrating that careful execution of simple techniques can match or exceed complex methods.

**Next Steps**:
- For model usage in evaluation, see [Generation Phase](#3.1)
- For verification during evaluation (different from training), see [Hybrid Verification System](#3.3)
- For performance results, see [Evaluation Metrics and Results](#6)
- For benchmark characteristics, see [Mathematical Benchmarks](#4)

**Sources**: [README.md:37-46, 149-165]()

---

# Page: Evaluation Metrics and Results

# Evaluation Metrics and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/grade.py](evals/grade.py)

</details>



## Purpose and Scope

This document explains the evaluation metrics computed by the JustRL grading system and how to interpret the results. The grading pipeline processes generated solutions stored in JSONL files and computes seven key metrics that assess correctness, diversity, and output quality. For details on how solutions are generated, see [Generation Phase](#3.1). For information on the verification strategies used to determine correctness, see [Hybrid Verification System](#3.3).

**Sources**: [evals/grade.py:122-131](), [README.md:126-148]()

---

## Metrics Overview

The grading system computes seven metrics for each benchmark, organized into three categories:

| Category | Metric | Type | Purpose |
|----------|--------|------|---------|
| **Correctness** | `mean_score` | float [0,1] | Average correctness across all N generations per problem |
| | `best_score` | float [0,1] | Pass@N accuracy using the best generation per problem |
| **Quality** | `distinct_4gram` | float [0,1] | Response diversity measured by unique 4-gram ratio |
| | `solve_none` | int | Count of problems where all N generations failed |
| | `solve_all` | int | Count of problems where all N generations succeeded |
| **Format** | `avg_output_length` | float | Average token count per response |
| | `format_error_rollouts` | int | Count of responses missing `\boxed{}` answer markers |

All metrics are computed per benchmark and aggregated in `grading_results.json`, which contains a list of result objects with embedded hyperparameters.

**Sources**: [evals/grade.py:122-131](), [evals/grade.py:219-231]()

---

## Metrics Computation Pipeline

```mermaid
flowchart TD
    subgraph "Input: JSONL Files"
        JSONL["*.jsonl files<br/>example_id + responses + gt"]
    end
    
    subgraph "Phase 1: Verification (per response)"
        PARSE["Parse responses<br/>Extract boxed answers"]
        RULE["grade_answer_verl()<br/>Rule-based verification"]
        MODEL["CompassVerifier-3B<br/>Model-based verification<br/>(batch processed)"]
        SCORES["final_scores list<br/>Binary correctness per response"]
    end
    
    subgraph "Phase 2: Aggregation (per problem)"
        AVG["Compute avg_scores<br/>sum(scores[i:i+N]) / N"]
        BEST["Compute best<br/>max(scores[i:i+N])"]
        DIV["Compute get_diverse_score()<br/>distinct 4-grams / total 4-grams"]
    end
    
    subgraph "Phase 3: Final Metrics"
        MEAN["mean_score<br/>sum(avg_scores) / len(avg_scores)"]
        BESTN["best_score<br/>sum(best) / len(best)"]
        DISTINCT["distinct_4gram<br/>sum(diverse) / len(diverse)"]
        NONE["solve_none<br/>count(avg_score == 0)"]
        ALL["solve_all<br/>count(avg_score == 1)"]
        LEN["avg_output_length<br/>sum(lengths) / len(lengths)"]
        FMT["format_error_rollouts<br/>sum('boxed' not in response)"]
    end
    
    subgraph "Output"
        JSON["grading_results.json<br/>List of result dicts"]
    end
    
    JSONL --> PARSE
    PARSE --> RULE
    RULE -->|"score=True"| SCORES
    RULE -->|"score=False"| MODEL
    MODEL --> SCORES
    
    SCORES --> AVG
    SCORES --> BEST
    PARSE --> DIV
    
    AVG --> MEAN
    AVG --> NONE
    AVG --> ALL
    BEST --> BESTN
    DIV --> DISTINCT
    PARSE --> LEN
    PARSE --> FMT
    
    MEAN & BESTN & DISTINCT & NONE & ALL & LEN & FMT --> JSON
```

**Diagram: End-to-end metrics computation flow from JSONL files to final JSON output**

The pipeline operates in three phases:

1. **Verification Phase**: Each response is verified using [utils.grade_answer_verl()]() for rule-based checking, falling back to CompassVerifier-3B for model-based verification when rules are inconclusive. This produces a binary correctness score per response.

2. **Aggregation Phase**: Responses are grouped by problem (N responses per problem), and per-problem statistics are computed: average correctness, best-of-N correctness, and diversity scores.

3. **Final Metrics Phase**: Per-problem statistics are aggregated across all problems in the benchmark to produce the seven final metrics.

**Sources**: [evals/grade.py:148-238](), [evals/grade.py:77-92]()

---

## Correctness Metrics

### mean_score

**Definition**: The average correctness rate across all N generations for all problems.

**Calculation**:
```
avg_scores = [sum(final_scores[i:i+N]) / N for i in range(0, len(final_scores), N)]
mean_score = sum(avg_scores) / len(avg_scores)
```

**Interpretation**: Represents the expected correctness if you randomly sample one generation per problem. A `mean_score` of 0.52 means the model produces correct answers 52% of the time on average. This metric is sensitive to consistency—models that produce many correct solutions per problem will score higher than models that only occasionally get lucky.

**Code Reference**: [evals/grade.py:219](), [evals/grade.py:225]()

---

### best_score

**Definition**: The Pass@N accuracy, measuring the fraction of problems where at least one of N generations is correct.

**Calculation**:
```
best = [max(final_scores[i:i+N]) for i in range(0, len(final_scores), N)]
best_score = sum(best) / len(best)
```

**Interpretation**: Represents problem-solving capability when you can choose the best answer from N attempts. This is the primary metric reported in the README tables. A `best_score` of 0.69 with N=32 (written as "69.69 (@32)") means the model solved 69.69% of problems when generating 32 solutions per problem. Higher N increases `best_score` by providing more opportunities to find a correct solution.

**Code Reference**: [evals/grade.py:220](), [evals/grade.py:227]()

---

## Quality Metrics

### distinct_4gram

**Definition**: The diversity of generated responses, measured as the ratio of unique 4-grams to total 4-grams across all responses for a problem.

**Calculation**:
```python
def get_diverse_score(sequences, n=4):
    distinct_ngrams = set()
    total_ngrams = 0
    for seq in sequences:
        tokens = seq.split()
        for i in range(len(tokens) - n + 1):
            ngram = tuple(tokens[i:i + n])
            distinct_ngrams.add(ngram)
            total_ngrams += 1
    return len(distinct_ngrams) / total_ngrams if total_ngrams > 0 else 0

diverse = [get_diverse_score(responses_list) for problem in df]
distinct_4gram = sum(diverse) / len(diverse)
```

**Interpretation**: Measures how diverse the model's responses are. A score of 1.0 means every 4-gram is unique (maximum diversity), while scores near 0 indicate highly repetitive responses. Low diversity can signal mode collapse or memorization. Typical values range from 0.7-0.9 for healthy models.

**Code Reference**: [evals/grade.py:56-75](), [evals/grade.py:181](), [evals/grade.py:226]()

---

### solve_none and solve_all

**Definition**: 
- `solve_none`: Count of problems where all N generations failed (avg_score = 0)
- `solve_all`: Count of problems where all N generations succeeded (avg_score = 1)

**Calculation**:
```python
solve_none = sum(1 for avg_score in avg_scores if avg_score == 0)
solve_all = sum(1 for avg_score in avg_scores if avg_score == 1)
```

**Interpretation**: These metrics identify problem difficulty extremes:
- High `solve_none` indicates many problems are beyond the model's capability
- High `solve_all` indicates many problems are trivially easy for the model
- An ideal challenging benchmark has both values relatively low, with most problems in the middle range (some correct, some incorrect generations)

**Code Reference**: [evals/grade.py:222-223](), [evals/grade.py:228-229]()

---

## Format Metrics

### avg_output_length

**Definition**: The average token count per generated response, calculated using the model's tokenizer if available.

**Calculation**:
```python
response_lengths = [get_len(response) for response in responses_list]
avg_output_length = sum(response_lengths) / len(response_lengths)
```

**Note**: This metric requires `length_tokenizer` to be initialized. In the current implementation [evals/grade.py:51](), it is set to `None`, resulting in default values of 0. To enable length tracking, uncomment and configure the tokenizer.

**Interpretation**: Tracks output verbosity. Longer responses may indicate more detailed reasoning (desirable) or repetitive content (undesirable). Compare with `distinct_4gram` to distinguish these cases.

**Code Reference**: [evals/grade.py:51-54](), [evals/grade.py:159-162](), [evals/grade.py:230]()

---

### format_error_rollouts

**Definition**: Count of responses that do not contain the `\boxed{}` LaTeX command for marking final answers.

**Calculation**:
```python
not_formated = ["boxed" not in response for response in responses_list]
without_boxed += sum(not_formated)
format_error_rollouts = without_boxed
```

**Interpretation**: Measures format compliance. The evaluation system expects answers wrapped in `\boxed{}` for extraction. High values indicate the model fails to follow output formatting conventions, which can lead to verification failures even if the reasoning is correct. This is distinct from correctness—a response can have `format_error` but still be graded if the answer is extractable through other means.

**Code Reference**: [evals/grade.py:163-164](), [evals/grade.py:231]()

---

## Results Data Structure

```mermaid
graph TB
    subgraph "grading_results.json"
        ROOT["List of result objects<br/>(one per benchmark)"]
    end
    
    subgraph "Result Object Structure"
        HP["hyperparameters<br/>{task_name, temperature, top_p, n, max_tokens}"]
        MS["mean_score: float"]
        BS["best_score: float"]
        D4["distinct_4gram: float"]
        SN["solve_none: int"]
        SA["solve_all: int"]
        AL["avg_output_length: float"]
        FE["format_error_rollouts: int"]
    end
    
    subgraph "Hyperparameters Dict"
        TN["task_name<br/>e.g., 'aime24'"]
        TEMP["temperature<br/>e.g., '0.7'"]
        TOPP["top_p<br/>e.g., '0.9'"]
        N["n<br/>e.g., '32'"]
        MT["max_tokens<br/>e.g., '31744'"]
    end
    
    ROOT --> HP
    ROOT --> MS
    ROOT --> BS
    ROOT --> D4
    ROOT --> SN
    ROOT --> SA
    ROOT --> AL
    ROOT --> FE
    
    HP --> TN
    HP --> TEMP
    HP --> TOPP
    HP --> N
    HP --> MT
```

**Diagram: JSON output structure showing nested hyperparameters and metric fields**

Each entry in the results list corresponds to one benchmark evaluation, with hyperparameters parsed from the JSONL filename using the regex pattern:
```
_t{temperature}_p{top_p}_n{n}-MNT{max_tokens}.jsonl
```

**Sources**: [evals/grade.py:94-101](), [evals/grade.py:122-131](), [evals/grade.py:249-250]()

---

## Performance Results

### JustRL-DeepSeek-1.5B Results

The following table shows evaluation results for `JustRL-DeepSeek-1.5B`, trained from `DeepSeek-R1-Distill-Qwen-1.5B`. All metrics use `best_score` (Pass@N accuracy) with N specified in parentheses.

| Model | AIME24 (@32) | AIME25 (@32) | AMC23 (@32) | MATH-500 (@4) | Minerva (@4) | OlympiadBench (@4) | HMMT25 (@32) | BRUMO25 (@32) | CMIMC25 (@32) | Avg |
|-------|--------------|--------------|-------------|---------------|--------------|--------------------|--------------|--------------|--------------|----|
| DeepSeek-R1-Distill-1.5B | 29.90 | 22.40 | 63.82 | 84.90 | 34.65 | 45.95 | 13.44 | 30.94 | 12.89 | 37.65 |
| DeepScaleR-1.5B-Preview | 40.21 | 28.65 | 73.83 | 89.30 | 39.34 | 52.79 | 18.96 | 40.00 | 21.00 | 44.88 |
| ProRL-V2 | 51.87 | 35.73 | 88.75 | 92.00 | 49.03 | 67.84 | 19.38 | 47.29 | **25.86** | 53.08 |
| BroRL | **57.50** | 36.88 | / | **92.14** | 49.08 | 61.54 | / | / | / | / |
| **JustRL-DeepSeek-1.5B** | 52.60 | **38.75** | **91.02** | 91.65 | **51.47** | **67.99** | **21.98** | **52.71** | 25.63 | **54.87** |

**Key Observations**:
- **Average Performance**: JustRL achieves 54.87% average across 9 benchmarks, the highest among all models
- **Benchmark Coverage**: JustRL is the only model evaluated on all 9 benchmarks, enabling complete comparison
- **Consistent Improvements**: Exceeds base model (DeepSeek-R1-Distill-1.5B) by 17.22 percentage points on average
- **Competition Strength**: Particularly strong on recent competitions (BRUMO25: 52.71%, HMMT25: 21.98%)

**Sources**: [README.md:128-135]()

---

### JustRL-Nemotron-1.5B Results

The following table shows evaluation results for `JustRL-Nemotron-1.5B`, trained from `OpenMath-Nemotron-1.5B`:

| Model | AIME24 (@32) | AIME25 (@32) | AMC23 (@32) | MATH-500 (@4) | Minerva (@4) | OlympiadBench (@4) | HMMT25 (@32) | BRUMO25 (@32) | CMIMC25 (@32) | Avg |
|-------|--------------|--------------|-------------|---------------|--------------|--------------------|--------------|--------------|--------------|----|
| OpenMath-Nemotron-1.5B | 58.75 | 48.44 | 90.55 | 92.40 | 26.93 | 71.70 | 30.10 | 61.67 | 30.08 | 56.74 |
| QUESTA-Nemotron-1.5B | **71.56** | 62.08 | 93.44 | 92.95 | **32.08** | 72.28 | **40.94** | **67.50** | 41.48 | 63.81 |
| **JustRL-Nemotron-1.5B** | 69.69 | **62.92** | **96.02** | **94.15** | 30.24 | **76.59** | 40.63 | 66.88 | **41.72** | **64.32** |

**Key Observations**:
- **Average Performance**: JustRL achieves 64.32%, outperforming QUESTA's 63.81%
- **Strong Base**: Benefits from OpenMath-Nemotron-1.5B's strong initial performance (56.74%)
- **Competitive Across Benchmarks**: Leads on 5 of 9 benchmarks despite using simpler training recipe
- **AMC Dominance**: Achieves 96.02% on AMC23, highest score across all benchmarks and models

**Sources**: [README.md:141-145]()

---

## Interpreting Metrics: Correctness vs. Diversity Trade-offs

```mermaid
graph LR
    subgraph "Metric Relationships"
        MS["mean_score<br/>Average correctness"]
        BS["best_score<br/>Pass@N accuracy"]
        D4["distinct_4gram<br/>Response diversity"]
    end
    
    subgraph "Interpretation Patterns"
        P1["High mean_score + High best_score<br/>Consistent, reliable model"]
        P2["Low mean_score + High best_score<br/>Success through exploration"]
        P3["High mean_score + Low distinct_4gram<br/>Potential mode collapse"]
        P4["Low mean_score + High distinct_4gram<br/>Creative but inaccurate"]
    end
    
    MS --> P1
    BS --> P1
    MS --> P2
    BS --> P2
    MS --> P3
    D4 --> P3
    MS --> P4
    D4 --> P4
    
    P1 -.->|"Ideal scenario"| BEST["Best overall<br/>performance"]
    P2 -.->|"Acceptable with<br/>high N"| GOOD["Good for<br/>Pass@N tasks"]
    P3 -.->|"Warning sign"| CONCERN["Risk of<br/>memorization"]
    P4 -.->|"Needs improvement"| POOR["Training<br/>instability"]
```

**Diagram: Understanding metric combinations and their implications**

### Analyzing Metric Combinations

**High mean_score + High best_score** (e.g., 0.52 mean, 0.70 best):
- Indicates a consistent model that frequently produces correct answers
- The gap between mean and best is reasonable (0.18), showing some variance
- This is the ideal scenario for production use

**Low mean_score + High best_score** (e.g., 0.15 mean, 0.65 best):
- Model achieves correctness through exploration rather than consistency
- Large gap indicates high variance in response quality
- Requires large N to achieve good Pass@N performance
- Common in early training or with aggressive exploration parameters

**High mean_score + Low distinct_4gram** (e.g., 0.60 mean, 0.30 diversity):
- Warning sign of mode collapse or memorization
- Model produces repetitive, similar responses
- May indicate overfitting to training data patterns
- Diversity metrics below 0.7 warrant investigation

**Low mean_score + High distinct_4gram** (e.g., 0.20 mean, 0.90 diversity):
- Model explores solution space creatively but lacks accuracy
- May indicate training instability or excessive temperature
- Often seen when verification rewards are not well-calibrated

**Sources**: [evals/grade.py:219-231]()

---

## Computational Efficiency Considerations

The README emphasizes that JustRL's competitive performance comes with computational efficiency:

**JustRL-DeepSeek-1.5B**:
- Matches 50% of ProRL-V2's compute budget
- Uses single-stage training with fixed hyperparameters
- BroRL requires 4.9× more compute through 512 rollouts per example (vs. JustRL's typical 4-32)
- Achieves 54.87% average vs. ProRL-V2's 53.08%

**JustRL-Nemotron-1.5B**:
- Uses 2× less compute than QUESTA
- Achieves 64.32% vs. QUESTA's 63.81%
- No complex curriculum design required

This efficiency-performance trade-off is reflected in the evaluation metrics: JustRL uses N=32 for competition benchmarks and N=4 for standard benchmarks, while some baselines use N=64 or higher. The `hyperparameters.n` field in results tracks this configuration.

**Sources**: [README.md:137-147]()

---

## Metrics Summary Reference

```mermaid
graph TB
    subgraph "Primary Metrics (Report These)"
        BESTN["best_score<br/>Pass@N accuracy<br/>Main result metric"]
        MEANN["mean_score<br/>Average correctness<br/>Consistency indicator"]
    end
    
    subgraph "Secondary Metrics (Quality Checks)"
        DIVN["distinct_4gram<br/>Response diversity<br/>Should be > 0.7"]
        SOLVEA["solve_all<br/>Trivially easy problems<br/>Should be low"]
        SOLVEN["solve_none<br/>Impossible problems<br/>Should be low"]
    end
    
    subgraph "Diagnostic Metrics"
        FMTN["format_error_rollouts<br/>Missing boxed answers<br/>Format compliance"]
        LENN["avg_output_length<br/>Token count<br/>Verbosity tracking"]
    end
    
    BESTN -.->|"Primary"| REPORT["Report in<br/>result tables"]
    MEANN -.->|"Secondary"| REPORT
    
    DIVN -.->|"Validate"| CHECK["Quality<br/>assurance"]
    SOLVEA -.->|"Validate"| CHECK
    SOLVEN -.->|"Validate"| CHECK
    
    FMTN -.->|"Debug"| TROUBLE["Troubleshooting"]
    LENN -.->|"Debug"| TROUBLE
```

**Diagram: Metric hierarchy showing reporting priorities and use cases**

When reporting results:
1. **Always report**: `best_score` with N value (e.g., "69.69 (@32)")
2. **Include when available**: `mean_score` to show consistency
3. **Check during development**: `distinct_4gram` should remain > 0.7
4. **Use for debugging**: `format_error_rollouts` and problem-level statistics (`solve_none`, `solve_all`)

For details on how to access and interpret the output files containing these metrics, see [Output Files and Directory Structure](#9).

**Sources**: [evals/grade.py:122-131](), [README.md:126-148]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)

</details>



This page provides a comprehensive reference for all configuration options, hyperparameters, and environment variables used in the JustRL evaluation system. These settings control model generation behavior, parallel processing, verification strategies, and output formats.

For information about the system architecture that uses these configurations, see [System Architecture](#3). For details on how configurations affect specific metrics, see [Evaluation Metrics and Results](#6).

---

## Configuration Overview

The JustRL evaluation system uses two main configuration points: generation settings in `gen_vllm.py` and grading settings in `grade.py`. All configurations are defined as module-level constants for simplicity, avoiding complex configuration files or command-line argument parsing.

```mermaid
graph TB
    subgraph "Generation Configuration"
        GC1["NAME<br/>(Model identifier)"]
        GC2["TEMPERATURE, TOP_P<br/>(Sampling params)"]
        GC3["MAX_TOKENS<br/>(Output length)"]
        GC4["TASKS<br/>(Benchmark list)"]
        GC5["available_workers<br/>(GPU allocation)"]
        GC6["PROMPT_TEMPLATE<br/>(Instruction format)"]
    end
    
    subgraph "Grading Configuration"
        GrC1["NAME<br/>(Model directory)"]
        GrC2["model_name<br/>(Verifier model)"]
        GrC3["sampling_params<br/>(Verifier inference)"]
        GrC4["CV_PROMPT<br/>(Verification template)"]
        GrC5["EVAL_DIR<br/>(Input directory)"]
        GrC6["OUTPUT_FILE<br/>(Results path)"]
    end
    
    subgraph "Runtime Environment"
        E1["CUDA_VISIBLE_DEVICES<br/>(GPU isolation)"]
        E2["HF_HOME<br/>(Model cache)"]
        E3["VLLM_WORKER_MULTIPROC_METHOD<br/>(Process spawning)"]
    end
    
    GC1 --> GrC1
    GC3 --> FilenameEncoding["Filename:<br/>task_t0.7_p0.9_n32-MNT31744.jsonl"]
    GC4 --> FilenameEncoding
    GrC5 --> GrC6
    
    E1 --> GC5
    
    style GC1 fill:#e8f4f8
    style GrC1 fill:#e8f4f8
    style FilenameEncoding fill:#fff9e6
```

**Sources:** [evals/gen_vllm.py:14-32](), [evals/grade.py:36-49]()

---

## Generation Configuration

### Model and Sampling Parameters

These parameters control the core inference behavior during solution generation.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `NAME` | `str` | `"hbx/JustRL-DeepSeek-1.5B"` | [gen_vllm.py:27]() | Hugging Face model identifier. Also supports `"hbx/JustRL-Nemotron-1.5B"` |
| `TEMPERATURE` | `float` | `0.7` | [gen_vllm.py:29]() | Sampling temperature. Higher values increase randomness |
| `TOP_P` | `float` | `0.9` | [gen_vllm.py:30]() | Nucleus sampling threshold. Cumulative probability cutoff |
| `MAX_TOKENS` | `int` | `31744` | [gen_vllm.py:28]() | Maximum output length in tokens. Set high to avoid truncation |

**Usage Example:**
```python
# Edit these constants in gen_vllm.py before running
NAME = "hbx/JustRL-Nemotron-1.5B"  # Switch model
TEMPERATURE = 0.8                   # Increase diversity
TOP_P = 0.95                        # Broader sampling
```

The `NAME` variable directly determines the output directory structure: `justrl_eval_outputs/{NAME.split('/')[-1]}/`.

**Sources:** [evals/gen_vllm.py:27-30]()

---

### Task Configuration

Each benchmark is configured with a name, data path, and number of generations (`N`).

```mermaid
graph LR
    subgraph "TASKS List Structure"
        T["TASKS = [dict, dict, ...]"]
        T1["Task 0:<br/>name='AIME24'<br/>path='data/AIME24/test.parquet'<br/>N=32"]
        T2["Task 1:<br/>name='AIME25'<br/>path='data/AIME25/test.parquet'<br/>N=32"]
        T3["Task 2:<br/>name='AMC23'<br/>path='data/AMC23/test.parquet'<br/>N=32"]
        T4["Task 3:<br/>name='MATH-500'<br/>path='data/MATH-500/test.parquet'<br/>N=4"]
        T5["Tasks 4-8:<br/>Minerva, Olympiad-Bench,<br/>BRUMO25, CMIMC25, HMMT25"]
    end
    
    T --> T1 & T2 & T3 & T4 & T5
    
    T1 --> CompetitionMath["Competition Math:<br/>N=32 for statistical confidence"]
    T4 --> StandardBench["Standard Benchmarks:<br/>N=4 for efficiency"]
    
    style T fill:#e8f4f8
    style CompetitionMath fill:#d4edda
    style StandardBench fill:#fdebd0
```

**Task List Definition:**

| Task Index | Name | Path | N | Rationale |
|------------|------|------|---|-----------|
| 0 | `AIME24` | `data/AIME24/test.parquet` | 32 | Competition benchmark, requires high confidence |
| 1 | `AIME25` | `data/AIME25/test.parquet` | 32 | Recent competition, high-value evaluation |
| 2 | `AMC23` | `data/AMC23/test.parquet` | 32 | Large problem set (40 problems) |
| 3 | `MATH-500` | `data/MATH-500/test.parquet` | 4 | Standard benchmark, 500 problems |
| 4 | `Minerva` | `data/Minerva/test.parquet` | 4 | STEM problems, large dataset |
| 5 | `Olympiad-Bench` | `data/Olympiad-Bench/test.parquet` | 4 | Advanced problems |
| 6 | `BRUMO25` | `data/BRUMO25/test.parquet` | 32 | Recent competition |
| 7 | `CMIMC25` | `data/CMIMC25/test.parquet` | 32 | Recent competition |
| 8 | `HMMT25` | `data/HMMT25/test.parquet` | 32 | Recent competition |

Competition benchmarks use `N=32` to enable robust Pass@N evaluation and confidence intervals. Standard benchmarks use `N=4` to balance evaluation cost with coverage.

**Sources:** [evals/gen_vllm.py:15-25]()

---

### Prompt Template

The `PROMPT_TEMPLATE` standardizes instruction formatting across all benchmarks.

```python
PROMPT_TEMPLATE = """{problem} Please reason step by step, and put your final answer within \\boxed{{}}."""
```

**Template Application:**
```mermaid
graph LR
    Problem["Problem Text:<br/>'Find the sum of...'"]
    Template["PROMPT_TEMPLATE:<br/>'{problem} Please reason...'"]
    Formatted["Formatted Prompt:<br/>'Find the sum of... Please reason step by step...'"]
    
    Problem --> Template
    Template --> Formatted
    Formatted --> VLLMEngine["vLLM Inference"]
    
    style Template fill:#fff9e6
    style Formatted fill:#e1f5ff
```

The template ensures:
1. Step-by-step reasoning is explicitly requested
2. Models are instructed to use `\boxed{}` LaTeX formatting
3. Answer extraction is standardized across benchmarks

**Sources:** [evals/gen_vllm.py:26](), [evals/gen_vllm.py:129]()

---

### Parallel Processing Configuration

GPU allocation and worker distribution are controlled through the `available_workers` list.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `available_workers` | `List[int]` | `[0,1,2,3,4,5,6,7]` | [gen_vllm.py:112]() | List of GPU device IDs. Length determines parallelism |

**Worker Distribution Logic:**

```mermaid
graph TB
    Seeds["random_seeds = [42, 17, 99, 8, ...]<br/>Total: N seeds"]
    Workers["available_workers = [0, 1, 2]<br/>3 GPUs available"]
    
    subgraph "split_seeds() Round-Robin"
        Split["Seed distribution:<br/>GPU 0: [42, 8, ...]<br/>GPU 1: [17, ...]<br/>GPU 2: [99, ...]"]
    end
    
    Seeds --> Split
    Workers --> Split
    
    subgraph "Worker Processes"
        W0["worker_process()<br/>CUDA_VISIBLE_DEVICES=0<br/>Seeds: [42, 8, ...]"]
        W1["worker_process()<br/>CUDA_VISIBLE_DEVICES=1<br/>Seeds: [17, ...]"]
        W2["worker_process()<br/>CUDA_VISIBLE_DEVICES=2<br/>Seeds: [99, ...]"]
    end
    
    Split --> W0 & W1 & W2
    
    W0 --> Results["Aggregated Results:<br/>All N generations combined"]
    W1 --> Results
    W2 --> Results
    
    style Split fill:#fff9e6
    style W0 fill:#e1f5ff
    style W1 fill:#e1f5ff
    style W2 fill:#e1f5ff
```

**Key Implementation Details:**
- [gen_vllm.py:62-67](): The `split_seeds()` function distributes seeds round-robin to balance load
- [gen_vllm.py:80](): Each worker sets `CUDA_VISIBLE_DEVICES` for GPU isolation
- [gen_vllm.py:83](): Each worker instantiates its own `LLM` instance to avoid memory conflicts

**Customization:**
```python
# Use only GPUs 0, 2, and 4
available_workers = [0, 2, 4]

# Single GPU evaluation
available_workers = [0]
```

**Sources:** [evals/gen_vllm.py:112](), [evals/gen_vllm.py:62-67](), [evals/gen_vllm.py:73-105]()

---

### Output Path Configuration

Output paths are constructed deterministically from configuration parameters.

```mermaid
graph LR
    NAME["NAME =<br/>'hbx/JustRL-DeepSeek-1.5B'"]
    Split["NAME.split('/')[-1]<br/>→ 'JustRL-DeepSeek-1.5B'"]
    BaseDir["OUT_DIR =<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/'"]
    
    TaskName["task['name']<br/>→ 'AIME24'"]
    Params["TEMPERATURE, TOP_P, N, MAX_TOKENS<br/>→ 0.7, 0.9, 32, 31744"]
    Filename["Filename:<br/>'aime24_t0.7_p0.9_n32-MNT31744.jsonl'"]
    
    NAME --> Split
    Split --> BaseDir
    
    TaskName --> Filename
    Params --> Filename
    
    BaseDir --> FullPath["Full Path:<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/<br/>aime24_t0.7_p0.9_n32-MNT31744.jsonl'"]
    Filename --> FullPath
    
    style BaseDir fill:#e8f4f8
    style Filename fill:#fff9e6
    style FullPath fill:#d4edda
```

**Path Construction:**
```python
OUT_DIR = Path(f"justrl_eval_outputs/{NAME.split('/')[-1]}")
out_path = OUT_DIR / f"{task_name.lower()}_t{TEMPERATURE}_p{TOP_P}_n{N}-MNT{MAX_TOKENS}.jsonl"
```

**Filename Components:**
- `{task_name.lower()}`: Benchmark name in lowercase (e.g., `aime24`)
- `_t{TEMPERATURE}`: Temperature value (e.g., `_t0.7`)
- `_p{TOP_P}`: Top-p value (e.g., `_p0.9`)
- `_n{N}`: Number of generations (e.g., `_n32`)
- `-MNT{MAX_TOKENS}`: Max tokens (e.g., `-MNT31744`)
- `.jsonl`: File extension

This encoding ensures complete reproducibility without external metadata.

**Sources:** [evals/gen_vllm.py:31-32](), [evals/gen_vllm.py:122]()

---

## Grading Configuration

### Model and Directory Settings

The grading script requires configuration for input/output paths and the verification model.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `NAME` | `str` | `"JustRL-Nemotron-1.5B"` | [grade.py:36]() | Model name for directory lookup. Must match generation output |
| `EVAL_DIR` | `Path` | `Path(f"justrl_eval_outputs/{NAME}")` | [grade.py:37]() | Directory containing JSONL files to grade |
| `OUTPUT_FILE` | `Path` | `EVAL_DIR / "grading_results.json"` | [grade.py:38]() | Path for aggregated grading results |
| `model_name` | `str` | `"opencompass/CompassVerifier-3B"` | [grade.py:40]() | Hugging Face identifier for model-based verifier |

**Configuration Mapping:**

```mermaid
graph TB
    GenNAME["gen_vllm.py:<br/>NAME = 'hbx/JustRL-DeepSeek-1.5B'"]
    GenOutput["Generation Output:<br/>justrl_eval_outputs/JustRL-DeepSeek-1.5B/*.jsonl"]
    
    GradeNAME["grade.py:<br/>NAME = 'JustRL-DeepSeek-1.5B'"]
    GradeInput["EVAL_DIR:<br/>justrl_eval_outputs/JustRL-DeepSeek-1.5B/"]
    
    GenNAME --> GenOutput
    GenOutput -.->|Must match| GradeInput
    GradeNAME --> GradeInput
    
    GradeInput --> ProcessFiles["Process all *.jsonl files"]
    ProcessFiles --> OutputJSON["OUTPUT_FILE:<br/>grading_results.json"]
    
    style GenOutput fill:#e8f4f8
    style GradeInput fill:#e8f4f8
    style OutputJSON fill:#f8d7da
```

**Important:** The `NAME` variable in `grade.py` must match the final directory name from `gen_vllm.py` (i.e., `NAME.split('/')[-1]`).

**Sources:** [evals/grade.py:36-38]()

---

### Verification Model Configuration

The model-based verifier uses CompassVerifier-3B with specific inference parameters.

| Parameter | Type | Default Value | Location | Description |
|-----------|------|---------------|----------|-------------|
| `model_name` | `str` | `"opencompass/CompassVerifier-3B"` | [grade.py:40]() | Semantic verification model |
| `tensor_parallel_size` | `int` | `1` | [grade.py:44]() | Number of GPUs for model parallelism |
| `temperature` | `float` | `0.0` | [grade.py:47]() | Deterministic sampling for verification |
| `max_tokens` | `int` | `2048` | [grade.py:48]() | Maximum verifier response length |

**Verifier Initialization:**

```python
model_tokenizer = AutoTokenizer.from_pretrained(model_name)
vllm_model = LLM(
    model=model_name,
    tensor_parallel_size=1
)
sampling_params = SamplingParams(
    temperature=0.0,    # Deterministic
    max_tokens=2048
)
```

**Two-Tier Verification Flow:**

```mermaid
graph TB
    Response["Generated Response"]
    GroundTruth["Ground Truth Answer"]
    
    RuleVerifier["grade_answer_verl()<br/>Rule-Based Verification"]
    
    Response --> RuleVerifier
    GroundTruth --> RuleVerifier
    
    RuleVerifier -->|"Pass"| Correct["Mark as Correct"]
    RuleVerifier -->|"Fail"| ModelVerifier["CompassVerifier-3B<br/>Model-Based Verification"]
    
    ModelVerifier -->|"'A' (CORRECT)"| Correct
    ModelVerifier -->|"'B' (INCORRECT)"| Incorrect["Mark as Incorrect"]
    ModelVerifier -->|"'C' (INVALID)"| Incorrect
    
    style RuleVerifier fill:#d4edda
    style ModelVerifier fill:#fdebd0
    style Correct fill:#e8f4f8
    style Incorrect fill:#f8d7da
```

The two-tier approach minimizes GPU usage: rule-based verification handles most cases (fast, sequential), while model-based verification processes only failures (batched, parallel).

**Sources:** [evals/grade.py:40-49](), [evals/grade.py:166-180](), [evals/grade.py:184-214]()

---

### Verification Prompt Template

The `CV_PROMPT` template structures the model-based verification task.

**Key Template Features:**

| Feature | Purpose | Example |
|---------|---------|---------|
| Role Definition | Establishes evaluator context | "Please as a grading expert, judge..." |
| Standard Answer Authority | Ensures verifier trusts ground truth | "THE STANDARD ANSWER IS ALWAYS CORRECT..." |
| Final Answer Focus | Ignores reasoning errors | "ONLY compare the FINAL ANSWER - COMPLETELY IGNORE..." |
| Format Tolerance | Handles LaTeX variations | "If the prediction is given with \\boxed{{}}, please ignore..." |
| Three-Category Output | Structured response | "A: CORRECT, B: INCORRECT, C: INVALID" |

**Template Placeholders:**
- `{question}`: Original problem text
- `{gold_answer}`: Ground truth answer
- `{llm_response}`: Model-generated solution

**Output Format:**
The verifier must respond with exactly one letter:
- `A`: The candidate answer is correct
- `B`: The candidate answer is incorrect
- `C`: The response is invalid (incomplete, repetitive, or off-topic)

**Sources:** [evals/grade.py:10-34](), [evals/grade.py:171-179]()

---

## Environment Variables

Environment variables control GPU allocation and library behavior.

| Variable | Purpose | Set By | Example Value |
|----------|---------|--------|---------------|
| `CUDA_VISIBLE_DEVICES` | GPU isolation per worker | [gen_vllm.py:80]() | `"0"`, `"1"`, `"2"` |
| `HF_HOME` | Hugging Face cache directory | User (optional) | `"/path/to/cache"` |
| `VLLM_WORKER_MULTIPROC_METHOD` | Process spawning method | User (optional) | `"spawn"` |

**GPU Isolation Mechanism:**

```mermaid
graph TB
    MainProcess["Main Process<br/>available_workers = [0, 1, 2]"]
    
    subgraph "Subprocess 0"
        Env0["os.environ['CUDA_VISIBLE_DEVICES'] = '0'"]
        Worker0["Worker sees only GPU 0"]
        VLLM0["LLM(model=NAME)"]
    end
    
    subgraph "Subprocess 1"
        Env1["os.environ['CUDA_VISIBLE_DEVICES'] = '1'"]
        Worker1["Worker sees only GPU 1"]
        VLLM1["LLM(model=NAME)"]
    end
    
    subgraph "Subprocess 2"
        Env2["os.environ['CUDA_VISIBLE_DEVICES'] = '2'"]
        Worker2["Worker sees only GPU 2"]
        VLLM2["LLM(model=NAME)"]
    end
    
    MainProcess --> Env0
    MainProcess --> Env1
    MainProcess --> Env2
    
    Env0 --> Worker0 --> VLLM0
    Env1 --> Worker1 --> VLLM1
    Env2 --> Worker2 --> VLLM2
    
    style Env0 fill:#e8f4f8
    style Env1 fill:#e8f4f8
    style Env2 fill:#e8f4f8
```

Each worker process sets `CUDA_VISIBLE_DEVICES` before initializing vLLM, ensuring GPU memory isolation and preventing conflicts.

**Sources:** [evals/gen_vllm.py:80]()

---

## File Format Conventions

### JSONL Generation Output Format

Each line in the output JSONL file represents one generation for one problem.

**Required Fields:**

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `example_id` | `int` | Problem index in dataset | `0`, `1`, `2` |
| `prompt` | `str` | Formatted problem with template | `"Find x... Please reason step by step..."` |
| `answer` | `str` | Ground truth answer | `"42"`, `"\\frac{1}{2}"` |
| `seed` | `int` | Random seed for generation | `1234567890` |
| `response` | `str` | Model-generated solution | `"Let's solve this... \\boxed{42}"` |

**File Naming Convention:**
```
{benchmark}_t{temp}_p{top_p}_n{N}-MNT{max_tokens}.jsonl
```

**Parsing Logic:**

```mermaid
graph LR
    Filename["aime24_t0.7_p0.9_n32-MNT31744.jsonl"]
    
    Regex["Regex Pattern:<br/>_t(?P<temperature>[\\d.]+)_p(?P<top_p>[\\d.]+)_n(?P<n>\\d+)-MNT(?P<max_tokens>\\d+)"]
    
    ParsedParams["Extracted Params:<br/>temperature=0.7<br/>top_p=0.9<br/>n=32<br/>max_tokens=31744"]
    
    TaskName["Task Name:<br/>aime24"]
    
    Filename --> Regex
    Regex --> ParsedParams
    Filename --> TaskName
    
    style ParsedParams fill:#fff9e6
    style TaskName fill:#e8f4f8
```

**Sources:** [evals/gen_vllm.py:122](), [evals/grade.py:94-101]()

---

### Grading Results Format

The `grading_results.json` file contains an array of result objects, one per benchmark.

**Result Object Schema:**

| Field | Type | Description | Range/Format |
|-------|------|-------------|--------------|
| `hyperparameters` | `object` | Parsed from filename | See below |
| `mean_score` | `float` | Average correctness across all generations | `[0.0, 1.0]` |
| `best_score` | `float` | Pass@N accuracy (best of N generations) | `[0.0, 1.0]` |
| `distinct_4gram` | `float` | Response diversity (4-gram) | `[0.0, 1.0]` |
| `solve_none` | `int` | Number of problems with 0 correct solutions | `≥ 0` |
| `solve_all` | `int` | Number of problems with N correct solutions | `≥ 0` |
| `avg_output_length` | `float` | Average token length of responses | `≥ 0` |
| `format_error_rollouts` | `int` | Count of responses missing `\boxed{}` | `≥ 0` |

**Hyperparameters Subobject:**

| Field | Type | Description |
|-------|------|-------------|
| `task_name` | `str` | Benchmark name (e.g., `"aime24"`) |
| `temperature` | `str` | Sampling temperature (e.g., `"0.7"`) |
| `top_p` | `str` | Nucleus sampling parameter (e.g., `"0.9"`) |
| `n` | `str` | Number of generations (e.g., `"32"`) |
| `max_tokens` | `str` | Maximum output length (e.g., `"31744"`) |

**Example Result Object:**
```json
{
  "hyperparameters": {
    "task_name": "aime24",
    "temperature": "0.7",
    "top_p": "0.9",
    "n": "32",
    "max_tokens": "31744"
  },
  "mean_score": 0.52604,
  "best_score": 0.8333,
  "distinct_4gram": 0.7456,
  "solve_none": 5,
  "solve_all": 12,
  "avg_output_length": 2847.3,
  "format_error_rollouts": 3
}
```

**Sources:** [evals/grade.py:94-101](), [evals/grade.py:122-131](), [evals/grade.py:218-231]()

---

## Configuration Validation

### Consistency Requirements

```mermaid
graph TB
    subgraph "Generation Phase"
        GenName["gen_vllm.py:NAME<br/>'hbx/JustRL-DeepSeek-1.5B'"]
        GenDir["OUT_DIR<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/'"]
    end
    
    subgraph "Grading Phase"
        GradeName["grade.py:NAME<br/>'JustRL-DeepSeek-1.5B'"]
        GradeDir["EVAL_DIR<br/>'justrl_eval_outputs/JustRL-DeepSeek-1.5B/'"]
    end
    
    GenName --> GenDir
    GradeName --> GradeDir
    
    GenDir -.->|"Must match"| GradeDir
    
    Validation["Validation Check:<br/>EVAL_DIR.exists() and<br/>EVAL_DIR.glob('*.jsonl')"]
    
    GradeDir --> Validation
    
    Validation -->|"Pass"| ProcessFiles["Process Files"]
    Validation -->|"Fail"| Error["FileNotFoundError or<br/>Empty results list"]
    
    style Validation fill:#fff9e6
    style Error fill:#f8d7da
```

**Common Misconfigurations:**

| Issue | Symptom | Fix |
|-------|---------|-----|
| Name mismatch | `grade.py` finds no JSONL files | Ensure `grade.py:NAME` matches `gen_vllm.py:NAME.split('/')[-1]` |
| Directory not created | Generation fails with path error | Verify `OUT_DIR.mkdir(parents=True, exist_ok=True)` succeeded |
| GPU count mismatch | Worker hangs or CUDA OOM | Adjust `available_workers` to match available GPUs |
| Seed count mismatch | Incomplete results | Ensure `len(random_seeds) == N` for each task |

**Sources:** [evals/gen_vllm.py:31-32](), [evals/grade.py:36-37](), [evals/grade.py:242]()

---

## Hyperparameter Tuning Guidelines

### Generation Hyperparameters

**Temperature (`TEMPERATURE`):**
- **Default:** `0.7`
- **Range:** `[0.0, 2.0]`
- **Effect:** Controls randomness. Lower values make output more deterministic, higher values increase diversity.
- **Recommendation:** Use `0.7` for balanced exploration. Increase to `0.8-1.0` for creative problem-solving.

**Top-P (`TOP_P`):**
- **Default:** `0.9`
- **Range:** `[0.0, 1.0]`
- **Effect:** Nucleus sampling threshold. Lower values restrict to high-probability tokens.
- **Recommendation:** `0.9` is standard. Use `0.95` for more diverse outputs, `0.85` for more focused reasoning.

**Max Tokens (`MAX_TOKENS`):**
- **Default:** `31744`
- **Range:** Model-dependent, typically `[1024, 32768]`
- **Effect:** Maximum output length. Prevents truncation of long reasoning chains.
- **Recommendation:** Set to 90% of model's context length to avoid cutoffs. Competition problems often require 2000-5000 tokens.

**Number of Generations (`N`):**
- **Default:** `32` (competitions), `4` (standard benchmarks)
- **Range:** `[1, ∞)`
- **Effect:** Number of solution attempts per problem. Enables Pass@N evaluation.
- **Recommendation:** Use `N=32` for small datasets (<50 problems), `N=4-8` for large datasets (>100 problems).

**Sources:** [evals/gen_vllm.py:28-30](), [README.md:129-145]()

---

### Grading Hyperparameters

**Verifier Temperature (`sampling_params.temperature`):**
- **Default:** `0.0`
- **Range:** `[0.0, 1.0]`
- **Effect:** Sampling temperature for CompassVerifier.
- **Recommendation:** Keep at `0.0` for deterministic, reproducible grading.

**Verifier Max Tokens (`sampling_params.max_tokens`):**
- **Default:** `2048`
- **Range:** `[1, 4096]`
- **Effect:** Maximum verifier response length.
- **Recommendation:** `2048` is sufficient for "A", "B", or "C" responses. Increase if using more verbose prompts.

**Distinct N-gram Size (`get_diverse_score(n)`):**
- **Default:** `4`
- **Range:** `[1, 6]`
- **Effect:** N-gram size for diversity calculation.
- **Recommendation:** `4` balances sensitivity to phrase-level diversity with noise resistance.

**Sources:** [evals/grade.py:46-49](), [evals/grade.py:56-75]()

---

## Configuration Templates

### Template 1: Single-GPU Evaluation

```python
# gen_vllm.py
NAME = "hbx/JustRL-DeepSeek-1.5B"
TEMPERATURE = 0.7
TOP_P = 0.9
MAX_TOKENS = 31744
available_workers = [0]  # Single GPU

# Select one task for quick testing
TASKS = [
    {"name": "MATH-500", "path": "data/MATH-500/test.parquet", "N": 4},
]
```

**Use Case:** Quick testing, debugging, or single-GPU systems.

---

### Template 2: Full Benchmark Suite

```python
# gen_vllm.py
NAME = "hbx/JustRL-Nemotron-1.5B"
TEMPERATURE = 0.7
TOP_P = 0.9
MAX_TOKENS = 31744
available_workers = [0, 1, 2, 3, 4, 5, 6, 7]  # 8 GPUs

TASKS = [
    {"name": "AIME24", "path": "data/AIME24/test.parquet", "N": 32},
    {"name": "AIME25", "path": "data/AIME25/test.parquet", "N": 32},
    # ... all 9 tasks
]
```

**Use Case:** Complete evaluation for publication results.

---

### Template 3: Diversity Study

```python
# gen_vllm.py
NAME = "hbx/JustRL-DeepSeek-1.5B"
TEMPERATURE = 0.9  # Higher temperature for diversity
TOP_P = 0.95       # Broader sampling
MAX_TOKENS = 31744
available_workers = [0, 1, 2, 3]

TASKS = [
    {"name": "AIME24", "path": "data/AIME24/test.parquet", "N": 64},  # More samples
]
```

**Use Case:** Studying solution diversity and Pass@N scaling.

---

## Configuration Migration Guide

When switching between models or experimental setups:

1. **Update Generation Configuration:**
   ```python
   # gen_vllm.py
   NAME = "hbx/NEW-MODEL-NAME"  # Change model
   ```

2. **Run Generation:**
   ```bash
   cd evals
   python gen_vllm.py
   ```

3. **Update Grading Configuration:**
   ```python
   # grade.py
   NAME = "NEW-MODEL-NAME"  # Must match gen_vllm.py output directory
   ```

4. **Run Grading:**
   ```bash
   cd evals
   python grade.py
   ```

5. **Verify Output Structure:**
   ```
   justrl_eval_outputs/
   └── NEW-MODEL-NAME/
       ├── aime24_t0.7_p0.9_n32-MNT31744.jsonl
       ├── ...
       └── grading_results.json
   ```

**Sources:** [evals/gen_vllm.py:27](), [evals/grade.py:36]()

---

# Page: API and Function Reference

# API and Function Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)
- [evals/utils.py](evals/utils.py)

</details>



This document provides a comprehensive technical reference for all public and internal functions, classes, and utilities in the JustRL evaluation codebase. It covers the generation phase ([evals/gen_vllm.py]()), grading phase ([evals/grade.py]()), and verification utilities ([evals/utils.py]()). 

For higher-level architectural explanations, see [System Architecture](#3). For configuration details, see [Configuration Reference](#7). For output format specifications, see [Output Files and Directory Structure](#9).

---

## Generation Phase API

The generation phase is implemented in [evals/gen_vllm.py]() and handles parallel model inference using vLLM across multiple GPUs.

### Global Constants

| Constant | Type | Default | Description |
|----------|------|---------|-------------|
| `DATA_DIR` | `str` | `"data"` | Root directory for benchmark datasets |
| `TASKS` | `List[dict]` | See [evals/gen_vllm.py:15-25]() | List of task configurations with `name`, `path`, and `N` (generations per problem) |
| `PROMPT_TEMPLATE` | `str` | See [evals/gen_vllm.py:26]() | Template string with `{problem}` placeholder, appends CoT instruction |
| `NAME` | `str` | `"hbx/JustRL-DeepSeek-1.5B"` | Hugging Face model identifier |
| `MAX_TOKENS` | `int` | `31744` | Maximum tokens per generation |
| `TEMPERATURE` | `float` | `0.7` | Sampling temperature |
| `TOP_P` | `float` | `0.9` | Nucleus sampling threshold |
| `OUT_DIR` | `Path` | `justrl_eval_outputs/{model_name}` | Output directory for JSONL files |

**Sources:** [evals/gen_vllm.py:14-32]()

### Core Functions

#### `load_samples(filepath: str) -> List[dict]`

Loads problems from a Parquet file and returns a standardized list of samples.

**Parameters:**
- `filepath` (str): Path to the `.parquet` file containing benchmark data

**Returns:**
- `List[dict]`: Each dict contains:
  - `example_id` (int): Problem index in the dataset
  - `prompt` (str): Problem statement text
  - `answer` (str): Ground truth answer

**Behavior:**
- Handles two schema variants: competition datasets (BRUMO25, CMIMC25, HMMT25) read from `problem` and `answer` columns, while standard datasets read from nested `prompt[0]["content"]` and `reward_model["ground_truth"]` fields
- Strips whitespace from prompts and answers
- Prints total sample count

**Sources:** [evals/gen_vllm.py:37-59]()

---

#### `split_seeds(seeds: List[int], num_workers: int) -> List[List[int]]`

Distributes random seeds across worker processes using round-robin allocation.

**Parameters:**
- `seeds` (List[int]): List of random seed values
- `num_workers` (int): Number of GPU workers

**Returns:**
- `List[List[int]]`: List of seed sublists, one per worker. Worker `i` receives seeds at indices `i`, `i+num_workers`, `i+2*num_workers`, etc.

**Example:**
```python
split_seeds([0,1,2,3,4,5], 3)  # Returns [[0,3], [1,4], [2,5]]
```

**Sources:** [evals/gen_vllm.py:62-67]()

---

#### `worker_process(args_tuple: Tuple) -> List[dict]`

Worker function executed in a separate process for each GPU. Loads the model, generates solutions for all seeds assigned to this worker, and returns results.

**Parameters:**
- `args_tuple` (Tuple[List[dict], List[int], int]): Contains:
  - `samples`: List of problem dicts from `load_samples()`
  - `seed_list`: Random seeds assigned to this worker
  - `gpu_id`: GPU device ID (sets `CUDA_VISIBLE_DEVICES`)

**Returns:**
- `List[dict]`: Generated results, each containing:
  - `example_id` (int): Problem index
  - `prompt` (str): Formatted problem with CoT instruction
  - `answer` (str): Ground truth
  - `seed` (int): Random seed used
  - `response` (str): Model-generated solution text

**Behavior:**
1. Sets `CUDA_VISIBLE_DEVICES` to isolate GPU access
2. Instantiates `vllm.LLM` with `enforce_eager=True`
3. For each seed, creates `SamplingParams` and generates solutions for all problems using `llm.chat()`
4. Extracts text from `outputs[0].text` and packages results

**Sources:** [evals/gen_vllm.py:73-105]()

---

#### `main()`

Orchestrates the entire generation pipeline: loads tasks, distributes work across GPUs, collects results, and saves to JSONL files.

**Behavior:**
1. Iterates over `TASKS` list
2. For each task:
   - Loads samples using `load_samples()`
   - Applies `PROMPT_TEMPLATE` to each problem
   - Generates `N` unique random seeds and splits them via `split_seeds()`
   - Spawns `ProcessPoolExecutor` with `num_workers` processes
   - Each process runs `worker_process()` on its assigned GPU
   - Aggregates results from all workers
   - Writes results to `OUT_DIR/{taskname}_t{temp}_p{top_p}_n{N}-MNT{max_tokens}.jsonl`

**Sources:** [evals/gen_vllm.py:111-155]()

---

### Generation Phase Data Flow

```mermaid
graph TD
    TASKS["TASKS constant<br/>(9 benchmarks)"]
    MAIN["main()"]
    LOAD["load_samples(filepath)"]
    TEMPLATE["PROMPT_TEMPLATE.format()"]
    SPLIT["split_seeds(seeds, num_workers)"]
    
    subgraph ProcessPoolExecutor
        W0["worker_process()<br/>GPU 0"]
        W1["worker_process()<br/>GPU 1"]
        W2["worker_process()<br/>GPU N"]
    end
    
    VLLM0["vllm.LLM(NAME)"]
    VLLM1["vllm.LLM(NAME)"]
    VLLM2["vllm.LLM(NAME)"]
    
    CHAT0["llm.chat(messages, sampling)"]
    CHAT1["llm.chat(messages, sampling)"]
    CHAT2["llm.chat(messages, sampling)"]
    
    JSONL["OUT_DIR/*.jsonl<br/>example_id, seed, response"]
    
    TASKS --> MAIN
    MAIN --> LOAD
    LOAD --> TEMPLATE
    TEMPLATE --> SPLIT
    
    SPLIT --> W0
    SPLIT --> W1
    SPLIT --> W2
    
    W0 --> VLLM0
    W1 --> VLLM1
    W2 --> VLLM2
    
    VLLM0 --> CHAT0
    VLLM1 --> CHAT1
    VLLM2 --> CHAT2
    
    CHAT0 --> JSONL
    CHAT1 --> JSONL
    CHAT2 --> JSONL
```

**Sources:** [evals/gen_vllm.py:111-155]()

---

## Grading Phase API

The grading phase is implemented in [evals/grade.py]() and evaluates generated solutions using a hybrid verification system.

### Global Constants

| Constant | Type | Default | Description |
|----------|------|---------|-------------|
| `CV_PROMPT` | `str` | See [evals/grade.py:10-34]() | Prompt template for CompassVerifier-3B model |
| `NAME` | `str` | `"JustRL-Nemotron-1.5B"` | Model name (used to locate output directory) |
| `EVAL_DIR` | `Path` | `justrl_eval_outputs/{NAME}` | Directory containing JSONL files to grade |
| `OUTPUT_FILE` | `Path` | `{EVAL_DIR}/grading_results.json` | Path for aggregated results |
| `model_name` | `str` | `"opencompass/CompassVerifier-3B"` | Verifier model identifier |
| `vllm_model` | `LLM` | Initialized at [evals/grade.py:42-45]() | vLLM instance for batch verification |
| `sampling_params` | `SamplingParams` | `temperature=0.0, max_tokens=2048` | Deterministic sampling for verifier |

**Sources:** [evals/grade.py:10-49]()

### Core Functions

#### `get_diverse_score(sequences: List[str], n: int = 4) -> float`

Computes the Distinct-n metric measuring response diversity.

**Parameters:**
- `sequences` (List[str]): List of generated responses
- `n` (int, default=4): N-gram size

**Returns:**
- `float`: Ratio of unique n-grams to total n-grams (range: [0, 1])

**Algorithm:**
1. Tokenizes each sequence by whitespace
2. Extracts all n-grams as tuples
3. Counts unique n-grams in a set
4. Returns `len(unique_ngrams) / total_ngrams`

**Sources:** [evals/grade.py:56-75]()

---

#### `process_jsonl_file(file_name: str) -> List[dict]`

Parses a JSONL file and groups responses by problem ID.

**Parameters:**
- `file_name` (str): Path to JSONL file from generation phase

**Returns:**
- `List[dict]`: Each dict contains:
  - `gt` (str): Ground truth answer
  - `responses` (List[str]): All generated responses for this problem

**Behavior:**
- Dynamically expands result list to accommodate any `example_id`
- Groups all responses with the same `example_id` together
- Extracts `answer` as ground truth and `response` as generated text

**Sources:** [evals/grade.py:77-92]()

---

#### `parse_hyperparameters_from_filename(filename: str) -> dict`

Extracts hyperparameters encoded in JSONL filename.

**Parameters:**
- `filename` (str): Filename in format `{task}_t{temp}_p{top_p}_n{n}-MNT{max_tokens}.jsonl`

**Returns:**
- `dict`: Keys include `temperature`, `top_p`, `n`, `max_tokens` (all as strings)
- Empty dict if filename doesn't match pattern

**Regex Pattern:** `_t(?P<temperature>[\d.]+)_p(?P<top_p>[\d.]+)_n(?P<n>\d+)-MNT(?P<max_tokens>\d+)`

**Sources:** [evals/grade.py:94-101]()

---

#### `grade_file(file_path: Path) -> dict`

Grades all solutions in a single JSONL file using hybrid verification.

**Parameters:**
- `file_path` (Path): Path to JSONL file

**Returns:**
- `dict`: Evaluation results containing:
  - `hyperparameters` (dict): Parsed from filename
  - `mean_score` (float): Average correctness across all generations
  - `distinct_4gram` (float): Average diversity score
  - `best_score` (float): Pass@N accuracy (best of N generations)
  - `solve_none` (int): Count of problems with 0 correct generations
  - `solve_all` (int): Count of problems with all generations correct
  - `avg_output_length` (float): Mean response length in tokens
  - `format_error_rollouts` (int): Count of responses missing `\boxed{}`

**Algorithm:**
1. Parse filename to extract hyperparameters
2. Load data using `process_jsonl_file()`
3. For each problem:
   - Apply rule-based verifier (`grade_answer_verl()`) to all responses
   - Collect failures for model-based verification
   - Compute diversity with `get_diverse_score()`
4. Batch process failures with CompassVerifier-3B:
   - Format prompts using `CV_PROMPT` template
   - Generate judgments in parallel
   - Parse "CORRECT"/"INCORRECT"/"INVALID" outputs
5. Combine rule-based and model-based scores
6. Compute aggregate metrics per problem and overall

**Two-Tiered Verification Logic:**
- Rule-based: Fast, handles ~70-80% of cases deterministically
- Model-based: Slower but semantic, handles edge cases where rules fail

**Sources:** [evals/grade.py:103-238]()

---

#### `main()`

Entry point that processes all JSONL files in `EVAL_DIR` and saves aggregated results.

**Behavior:**
1. Glob for `*.jsonl` files in `EVAL_DIR`
2. Call `grade_file()` on each
3. Aggregate results into a list
4. Write to `OUTPUT_FILE` as JSON

**Sources:** [evals/grade.py:240-254]()

---

### Grading Phase Function Call Graph

```mermaid
graph TD
    MAIN_GRADE["main()"]
    GLOB["EVAL_DIR.glob('*.jsonl')"]
    GRADE_FILE["grade_file(file_path)"]
    PARSE_HP["parse_hyperparameters_from_filename()"]
    PROCESS_JSONL["process_jsonl_file()"]
    GRADE_VERL["grade_answer_verl()<br/>(from utils)"]
    DIVERSE["get_diverse_score()"]
    CV_FORMAT["CV_PROMPT.format()"]
    VLLM_GEN["vllm_model.generate()"]
    JSON_OUT["json.dump(OUTPUT_FILE)"]
    
    MAIN_GRADE --> GLOB
    GLOB --> GRADE_FILE
    GRADE_FILE --> PARSE_HP
    GRADE_FILE --> PROCESS_JSONL
    
    GRADE_FILE --> GRADE_VERL
    GRADE_FILE --> DIVERSE
    
    GRADE_VERL -->|Failures| CV_FORMAT
    CV_FORMAT --> VLLM_GEN
    
    GRADE_FILE --> JSON_OUT
    MAIN_GRADE --> JSON_OUT
```

**Sources:** [evals/grade.py:103-254]()

---

## Verification Utilities API

The verification utilities in [evals/utils.py]() provide robust answer checking using symbolic mathematics and string normalization.

### Answer Extraction Functions

#### `last_boxed_only_string(string: str) -> Optional[str]`

Finds the last occurrence of `\boxed{}` or `\fbox{}` in a string and extracts the complete command with balanced braces.

**Parameters:**
- `string` (str): Model response text

**Returns:**
- `Optional[str]`: The full `\boxed{...}` command including outer braces, or `None` if not found or braces are unbalanced

**Algorithm:**
1. Search for rightmost `\boxed` (or `\fbox` if not found)
2. Track brace depth starting from opening brace
3. Find matching closing brace
4. Return substring from `\boxed` to closing brace

**Sources:** [evals/utils.py:387-412]()

---

#### `remove_boxed(s: str) -> Optional[str]`

Strips `\boxed{}` wrapper from a string, returning the inner content.

**Parameters:**
- `s` (str): String in format `\boxed{content}`

**Returns:**
- `Optional[str]`: Inner content, or `None` if format is invalid

**Sources:** [evals/utils.py:414-421]()

---

#### `extract_boxed_answer(solution: str) -> Optional[str]`

Convenience function combining `last_boxed_only_string()` and `remove_boxed()`.

**Parameters:**
- `solution` (str): Complete model response

**Returns:**
- `Optional[str]`: Extracted answer without `\boxed{}` wrapper

**Sources:** [evals/utils.py:424-428]()

---

#### `extract_answer(passage: str) -> Optional[str]`

Top-level extraction function that checks for `\boxed` presence.

**Parameters:**
- `passage` (str): Text to search

**Returns:**
- `Optional[str]`: Extracted answer or `None`

**Sources:** [evals/utils.py:480-483]()

---

### Normalization Functions

#### `_normalize(expr: str) -> Optional[str]`

Comprehensive normalization pipeline for answer strings.

**Parameters:**
- `expr` (str): Raw answer string (may contain LaTeX, units, formatting)

**Returns:**
- `Optional[str]`: Normalized string with:
  - `\text{}` wrappers removed
  - Currency and percentage symbols stripped
  - Units removed (cm, meter, degree, second, etc.)
  - LaTeX converted to plain text via `latex2text`
  - Implicit mixed numbers resolved (e.g., "7 3/4" → "7+3/4")
  - Whitespace eliminated
  - Lowercase conversion
  - Integers simplified (e.g., "5.0" → "5")

**Sources:** [evals/utils.py:258-328]()

---

#### `_strip_string(string: str) -> str`

Dan Hendrycks' MATH dataset normalization logic (legacy function).

**Transformations:**
- Fixes LaTeX fractions: `\frac12` → `\frac{1}{2}`
- Fixes square roots: `\sqrt3` → `\sqrt{3}`
- Removes `\left`, `\right`, `\circ`, `\%`, `\$`
- Converts `a/b` to `\frac{a}{b}` for simple integer ratios
- Handles spacing around decimals

**Sources:** [evals/utils.py:27-164]()

---

#### `mathd_normalize_answer(answer: Optional[str]) -> Optional[str]`

Wrapper around `_strip_string()` that also removes `\text{}`.

**Sources:** [evals/utils.py:14-25]()

---

### Symbolic Comparison Functions

#### `_parse_latex(expr: str) -> str`

Converts LaTeX to sympy-parseable format.

**Transformations:**
- `\tfrac`, `\dfrac` → `\frac`
- Uses `latex2text.LatexNodes2Text()` for conversion
- Replaces unicode: `√` → `sqrt`, `π` → `pi`, `∞` → `inf`, `·` → `*`

**Sources:** [evals/utils.py:185-200]()

---

#### `_sympy_parse(expr: str) -> sympy.Expr`

Parses a mathematical expression using sympy with implicit multiplication.

**Parameters:**
- `expr` (str): Expression with `^` for exponentiation

**Returns:**
- `sympy.Expr`: Parsed symbolic expression

**Transformations:**
- `^` → `**` (Python exponentiation)
- Applies `implicit_multiplication_application` transformation

**Sources:** [evals/utils.py:173-182]()

---

#### `are_equal_under_sympy(ground_truth_normalized: str, given_normalized: str) -> bool`

Determines mathematical equivalence using symbolic computation.

**Parameters:**
- `ground_truth_normalized` (str): Expected answer (already normalized)
- `given_normalized` (str): Candidate answer (already normalized)

**Returns:**
- `bool`: True if `(ground_truth) - (given)` simplifies to 0

**Safety Checks via `should_allow_eval()`:**
- Rejects expressions with >2 unknown variables
- Rejects patterns like `^{`, `^(`, `^[0-9]+^` that may cause hangs
- Returns False on any parsing or simplification error

**Sources:** [evals/utils.py:354-365]()

---

#### `should_allow_eval(expr: str) -> bool`

Safety guard that rejects expressions likely to cause sympy to hang or fail.

**Checks:**
- `count_unknown_letters_in_expr() <= 2`
- No substrings in `BAD_SUBSTRINGS = ["^{", "^("]`
- No matches for `BAD_REGEXES = ["\^[0-9]+\^", "\^[0-9][0-9]+"]`

**Sources:** [evals/utils.py:338-351]()

---

### Main Grading Functions

#### `grade_answer_sympy(given_answer: str, ground_truth: str) -> bool`

Comprehensive answer grading using normalization and symbolic comparison.

**Parameters:**
- `given_answer` (str): Model's extracted answer
- `ground_truth` (str): Expected answer

**Returns:**
- `bool`: True if answers are equivalent

**Algorithm:**
1. Normalize both answers via `_normalize()`
2. Check exact string match (fast path)
3. Split tuples/intervals using `split_tuple()`
4. For each element pair:
   - Fractions: Require exact match (no simplification)
   - Integers: Require strict match
   - Other: Use `are_equal_under_sympy()`
5. Return False if any element fails

**Sources:** [evals/utils.py:430-467]()

---

#### `grade_answer_mathd(given_answer: str, ground_truth: str) -> bool`

Legacy grading function using MATH dataset normalization.

**Parameters:**
- `given_answer` (str): Model's extracted answer
- `ground_truth` (str): Expected answer

**Returns:**
- `bool`: True if normalized answers match exactly

**Note:** More lenient than `grade_answer_sympy()`, used as fallback.

**Sources:** [evals/utils.py:469-476]()

---

#### `grade_answer_verl(solution_str: str, ground_truth: str) -> bool`

**Primary grading interface used by `grade.py`**. Combines extraction and verification.

**Parameters:**
- `solution_str` (str): Full model response text
- `ground_truth` (str): Expected answer (may contain `\boxed{}`)

**Returns:**
- `bool`: True if extracted answer matches ground truth under either `mathd` or `sympy` grading

**Algorithm:**
1. Extract ground truth from `\boxed{}` if present
2. Extract candidate answer using `extract_answer()`
3. Return False if extraction fails (no `\boxed{}` in response)
4. Return `grade_answer_mathd() OR grade_answer_sympy()` (dual verification)

**Sources:** [evals/utils.py:485-494]()

---

### Verification Pipeline Data Flow

```mermaid
graph TD
    INPUT["solution_str<br/>(full model response)"]
    EXTRACT["extract_answer()"]
    LAST_BOXED["last_boxed_only_string()"]
    REMOVE_BOXED["remove_boxed()"]
    
    GRADE_VERL["grade_answer_verl()"]
    GRADE_MATHD["grade_answer_mathd()"]
    GRADE_SYMPY["grade_answer_sympy()"]
    
    NORMALIZE_MATHD["mathd_normalize_answer()"]
    NORMALIZE_SYMPY["_normalize()"]
    
    STRIP["_strip_string()"]
    PARSE_LATEX["_parse_latex()"]
    SPLIT_TUPLE["split_tuple()"]
    
    SYMPY_EQUAL["are_equal_under_sympy()"]
    SHOULD_EVAL["should_allow_eval()"]
    SYMPY_PARSE["_sympy_parse()"]
    SYMPY_SIMPLIFY["sympy.simplify()"]
    
    RESULT["True/False"]
    
    INPUT --> GRADE_VERL
    GRADE_VERL --> EXTRACT
    EXTRACT --> LAST_BOXED
    LAST_BOXED --> REMOVE_BOXED
    
    REMOVE_BOXED --> GRADE_MATHD
    REMOVE_BOXED --> GRADE_SYMPY
    
    GRADE_MATHD --> NORMALIZE_MATHD
    NORMALIZE_MATHD --> STRIP
    
    GRADE_SYMPY --> NORMALIZE_SYMPY
    NORMALIZE_SYMPY --> PARSE_LATEX
    NORMALIZE_SYMPY --> SPLIT_TUPLE
    
    SPLIT_TUPLE --> SYMPY_EQUAL
    SYMPY_EQUAL --> SHOULD_EVAL
    SHOULD_EVAL --> SYMPY_PARSE
    SYMPY_PARSE --> SYMPY_SIMPLIFY
    
    GRADE_MATHD --> RESULT
    GRADE_SYMPY --> RESULT
```

**Sources:** [evals/utils.py:387-494]()

---

## Function Summary Tables

### Generation Phase Quick Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `load_samples()` | `filepath: str` | `List[dict]` | Load and parse Parquet benchmark |
| `split_seeds()` | `seeds: List[int], num_workers: int` | `List[List[int]]` | Distribute seeds round-robin |
| `worker_process()` | `(samples, seed_list, gpu_id)` | `List[dict]` | Generate solutions on one GPU |
| `main()` | None | None | Orchestrate full pipeline |

---

### Grading Phase Quick Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `get_diverse_score()` | `sequences: List[str], n: int` | `float` | Compute Distinct-n metric |
| `process_jsonl_file()` | `file_name: str` | `List[dict]` | Parse and group JSONL by problem |
| `parse_hyperparameters_from_filename()` | `filename: str` | `dict` | Extract config from filename |
| `grade_file()` | `file_path: Path` | `dict` | Grade all solutions in file |
| `main()` | None | None | Process all files in `EVAL_DIR` |

---

### Verification Utilities Quick Reference

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `extract_answer()` | `passage: str` | `Optional[str]` | Extract `\boxed{}` content |
| `last_boxed_only_string()` | `string: str` | `Optional[str]` | Find last `\boxed{}` with braces |
| `remove_boxed()` | `s: str` | `Optional[str]` | Strip `\boxed{}` wrapper |
| `_normalize()` | `expr: str` | `Optional[str]` | Normalize answer string |
| `mathd_normalize_answer()` | `answer: str` | `Optional[str]` | MATH dataset normalization |
| `_parse_latex()` | `expr: str` | `str` | Convert LaTeX to sympy format |
| `are_equal_under_sympy()` | `gt: str, given: str` | `bool` | Symbolic equivalence check |
| `grade_answer_sympy()` | `given: str, gt: str` | `bool` | Grade with symbolic math |
| `grade_answer_mathd()` | `given: str, gt: str` | `bool` | Grade with string matching |
| `grade_answer_verl()` | `solution: str, gt: str` | `bool` | **Main grading interface** |

---

## Data Structures

### Generation Phase Output Format

Each line in `OUT_DIR/{task}_t{temp}_p{top_p}_n{n}-MNT{max_tokens}.jsonl`:

```json
{
  "example_id": 0,
  "prompt": "Let $x$ be a real number... Please reason step by step, and put your final answer within \\boxed{}.",
  "answer": "42",
  "seed": 1847263910,
  "response": "Let's solve this step by step...\n\nTherefore, the answer is \\boxed{42}."
}
```

**Sources:** [evals/gen_vllm.py:96-104]()

---

### Grading Phase Output Format

Structure of `EVAL_DIR/grading_results.json`:

```json
[
  {
    "hyperparameters": {
      "task_name": "aime24",
      "temperature": "0.7",
      "top_p": "0.9",
      "n": "32",
      "max_tokens": "31744"
    },
    "mean_score": 0.625,
    "distinct_4gram": 0.8234,
    "best_score": 0.8667,
    "solve_none": 2,
    "solve_all": 18,
    "avg_output_length": 487.3,
    "format_error_rollouts": 5
  }
]
```

**Sources:** [evals/grade.py:122-131](), [evals/grade.py:225-231]()

---

## Integration Example

Typical workflow combining all APIs:

```python
# 1. Generation (evals/gen_vllm.py)
samples = load_samples("data/AIME24/test.parquet")
seed_chunks = split_seeds(range(32), num_workers=8)
# ProcessPoolExecutor spawns worker_process() on each GPU
# Output: justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl

# 2. Grading (evals/grade.py)
results = process_jsonl_file("justrl_eval_outputs/.../aime24_t0.7_p0.9_n32-MNT31744.jsonl")
# results[0] = {"gt": "42", "responses": ["\\boxed{42}", "\\boxed{43}", ...]}

for problem in results:
    for response in problem["responses"]:
        # 3. Verification (evals/utils.py)
        is_correct = grade_answer_verl(response, problem["gt"])
        # is_correct = True if extracted answer matches ground truth

# 4. Compute metrics
mean_score = sum(scores) / len(scores)
best_score = max(scores_per_problem) / len(problems)
# Output: grading_results.json
```

**Sources:** [evals/gen_vllm.py:111-155](), [evals/grade.py:103-238](), [evals/utils.py:485-494]()

---

## Error Handling

### Common Failure Modes

| Component | Failure | Handling |
|-----------|---------|----------|
| `load_samples()` | Missing Parquet file | Raises `FileNotFoundError` (no try/except) |
| `worker_process()` | vLLM OOM error | Process crashes, `ProcessPoolExecutor` propagates exception |
| `extract_answer()` | No `\boxed{}` in response | Returns `None`, `grade_answer_verl()` returns `False` |
| `_sympy_parse()` | Invalid expression | Returns `False` in `are_equal_under_sympy()` try/except block |
| `are_equal_under_sympy()` | sympy.simplify() hangs | Prevented by `should_allow_eval()` safety checks |
| `grade_file()` | Unrecognized filename format | Returns `None`, skipped in `main()` |

**Sources:** [evals/gen_vllm.py:37-59](), [evals/gen_vllm.py:73-105](), [evals/utils.py:354-365](), [evals/grade.py:103-110]()

---

## Performance Considerations

### Parallelization Strategy

- **Generation:** One vLLM instance per GPU, isolated via `CUDA_VISIBLE_DEVICES`
- **Grading:** Sequential rule-based verification (fast), batched model-based verification (GPU-accelerated)
- **Typical Throughput:** ~1000 problems × 32 generations in ~10-15 minutes on 8×H100 GPUs

### Memory Management

- **vLLM:** `enforce_eager=True` reduces memory overhead, disables CUDA graphs
- **Batch Size:** Model-based verification batches all failures together (typically 20-30% of total) 
- **Token Limits:** `MAX_TOKENS=31744` prevents runaway generations

**Sources:** [evals/gen_vllm.py:83](), [evals/grade.py:183-191]()

---

# Page: Output Files and Directory Structure

# Output Files and Directory Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/gen_vllm.py](evals/gen_vllm.py)
- [evals/grade.py](evals/grade.py)

</details>



This page documents the organization, format, and naming conventions of output files generated by the JustRL evaluation pipeline. It covers the directory structure under `justrl_eval_outputs/`, the JSONL format for generation outputs, and the structure of `grading_results.json` for aggregated metrics.

For information about how these files are generated, see [Generation Phase](#3.1) and [Grading Phase](#3.2). For details on the metrics computed and stored in these files, see [Evaluation Metrics and Results](#6).

---

## Directory Structure Overview

The evaluation pipeline produces a hierarchical directory structure that organizes outputs by model and benchmark. All outputs are stored under the `justrl_eval_outputs/` directory at the repository root.

```mermaid
graph TB
    ROOT["justrl_eval_outputs/"]
    
    subgraph "Model: JustRL-DeepSeek-1.5B"
        DS_DIR["JustRL-DeepSeek-1.5B/"]
        DS_AIME24["aime24_t0.7_p0.9_n32-MNT31744.jsonl"]
        DS_AIME25["aime25_t0.7_p0.9_n32-MNT31744.jsonl"]
        DS_AMC23["amc23_t0.7_p0.9_n32-MNT31744.jsonl"]
        DS_MATH["math-500_t0.7_p0.9_n4-MNT31744.jsonl"]
        DS_MINERVA["minerva_t0.7_p0.9_n4-MNT31744.jsonl"]
        DS_OLYMPIAD["olympiad-bench_t0.7_p0.9_n4-MNT31744.jsonl"]
        DS_BRUMO["brumo25_t0.7_p0.9_n32-MNT31744.jsonl"]
        DS_CMIMC["cmimc25_t0.7_p0.9_n32-MNT31744.jsonl"]
        DS_HMMT["hmmt25_t0.7_p0.9_n32-MNT31744.jsonl"]
        DS_RESULTS["grading_results.json"]
    end
    
    subgraph "Model: JustRL-Nemotron-1.5B"
        NM_DIR["JustRL-Nemotron-1.5B/"]
        NM_FILES["9 × *.jsonl files<br/>(same naming pattern)"]
        NM_RESULTS["grading_results.json"]
    end
    
    ROOT --> DS_DIR
    ROOT --> NM_DIR
    
    DS_DIR --> DS_AIME24
    DS_DIR --> DS_AIME25
    DS_DIR --> DS_AMC23
    DS_DIR --> DS_MATH
    DS_DIR --> DS_MINERVA
    DS_DIR --> DS_OLYMPIAD
    DS_DIR --> DS_BRUMO
    DS_DIR --> DS_CMIMC
    DS_DIR --> DS_HMMT
    DS_DIR --> DS_RESULTS
    
    NM_DIR --> NM_FILES
    NM_DIR --> NM_RESULTS
    
    style DS_DIR fill:#e8f4f8
    style NM_DIR fill:#e8f4f8
    style DS_RESULTS fill:#ffe6e6
    style NM_RESULTS fill:#ffe6e6
```

**Directory Creation**: The output directory is created programmatically in [evals/gen_vllm.py:31-32](), using the model name extracted from the Hugging Face model path. Each model's subdirectory contains one JSONL file per benchmark plus a consolidated grading results file.

**Sources**: README.md:49-74, evals/gen_vllm.py:31-32

---

## JSONL File Naming Convention

Each JSONL file encodes all generation hyperparameters in its filename, ensuring complete reproducibility without external configuration files.

### Filename Format

```
{benchmark}_t{temperature}_p{top_p}_n{num_generations}-MNT{max_tokens}.jsonl
```

### Component Breakdown

| Component | Description | Example | Source Variable |
|-----------|-------------|---------|-----------------|
| `{benchmark}` | Lowercase benchmark name | `aime24`, `math-500` | Task name from `TASKS` list |
| `t{temperature}` | Sampling temperature | `t0.7` | `TEMPERATURE` constant |
| `p{top_p}` | Nucleus sampling threshold | `p0.9` | `TOP_P` constant |
| `n{num_generations}` | Number of solutions per problem | `n32`, `n4` | Task-specific `N` value |
| `MNT{max_tokens}` | Maximum generation length | `MNT31744` | `MAX_TOKENS` constant |

### Example Filenames

```
aime24_t0.7_p0.9_n32-MNT31744.jsonl    # Competition benchmark: 32 generations
math-500_t0.7_p0.9_n4-MNT31744.jsonl   # Standard benchmark: 4 generations
olympiad-bench_t0.7_p0.9_n4-MNT31744.jsonl
```

**Construction**: The filename is constructed in [evals/gen_vllm.py:122]() using an f-string template that concatenates all hyperparameters. The grading script parses these filenames using regex in [evals/grade.py:94-101]() to extract hyperparameters for result tracking.

**Sources**: evals/gen_vllm.py:14-32, 122, evals/grade.py:94-101

---

## JSONL File Structure

Each JSONL file contains one JSON object per line, with each line representing a single generation for a specific problem and seed.

### Record Schema

```mermaid
graph LR
    RECORD["JSONL Record"]
    
    subgraph "Identification"
        EX_ID["example_id<br/>(int)"]
        SEED["seed<br/>(int)"]
    end
    
    subgraph "Input"
        PROMPT["prompt<br/>(string)"]
    end
    
    subgraph "Output"
        RESPONSE["response<br/>(string)"]
    end
    
    subgraph "Ground Truth"
        ANSWER["answer<br/>(string)"]
    end
    
    RECORD --> EX_ID
    RECORD --> SEED
    RECORD --> PROMPT
    RECORD --> RESPONSE
    RECORD --> ANSWER
    
    EX_ID -.-> NOTE1["Maps to problem index<br/>in source parquet"]
    SEED -.-> NOTE2["Random seed used<br/>for this generation"]
    RESPONSE -.-> NOTE3["Model's complete<br/>generated text"]
    ANSWER -.-> NOTE4["Ground truth answer<br/>for verification"]
```

### Field Definitions

| Field | Type | Description | Generation Source |
|-------|------|-------------|-------------------|
| `example_id` | `int` | Problem index (0-based) in the benchmark dataset | [evals/gen_vllm.py:98]() |
| `prompt` | `string` | Complete formatted prompt sent to the model (includes template) | [evals/gen_vllm.py:99]() |
| `answer` | `string` | Ground truth answer from the dataset | [evals/gen_vllm.py:100]() |
| `seed` | `int` | Random seed used for this specific generation | [evals/gen_vllm.py:101]() |
| `response` | `string` | Complete model output text | [evals/gen_vllm.py:102]() |

### Example Record

```json
{
  "example_id": 0,
  "prompt": "Find the number of positive integers $n$ such that... Please reason step by step, and put your final answer within \\boxed{}.",
  "answer": "42",
  "seed": 1847203561,
  "response": "Let's analyze this step by step:\n\n1. First, we need to...\n\n2. Then we observe that...\n\n\\boxed{42}"
}
```

### File Organization Characteristics

**Record Count**: Each JSONL file contains `num_problems × num_generations` records. For AIME24 (30 problems) with N=32, this produces 960 lines.

**Ordering**: Records are grouped by problem (all N generations for problem 0, then all N generations for problem 1, etc.). Within each problem group, seeds are distributed across worker processes in round-robin fashion [evals/gen_vllm.py:62-67]().

**Seed Distribution**: Seeds are sampled uniquely and distributed to workers: `seeds[::num_workers]` for worker 0, `seeds[1::num_workers]` for worker 1, etc. This ensures balanced GPU utilization during parallel generation.

**Sources**: evals/gen_vllm.py:96-104, 136-137, 62-67

---

## Grading Results JSON Structure

The `grading_results.json` file aggregates evaluation metrics across all benchmarks for a single model. It is generated by [evals/grade.py:240-251]() after processing all JSONL files.

### Overall Structure

```mermaid
graph TD
    JSON["grading_results.json"]
    
    ARRAY["Array of Benchmark Results"]
    
    BENCH1["Benchmark 1 Result Object"]
    BENCH2["Benchmark 2 Result Object"]
    BENCH9["Benchmark 9 Result Object"]
    
    subgraph "Per-Benchmark Result"
        HYPER["hyperparameters<br/>{task_name, temperature, top_p, n, max_tokens}"]
        MEAN["mean_score<br/>(float)"]
        BEST["best_score<br/>(float)"]
        DIST["distinct_4gram<br/>(float)"]
        NONE["solve_none<br/>(int)"]
        ALL["solve_all<br/>(int)"]
        LEN["avg_output_length<br/>(float)"]
        FMT["format_error_rollouts<br/>(int)"]
    end
    
    JSON --> ARRAY
    ARRAY --> BENCH1
    ARRAY --> BENCH2
    ARRAY --> BENCH9
    
    BENCH1 --> HYPER
    BENCH1 --> MEAN
    BENCH1 --> BEST
    BENCH1 --> DIST
    BENCH1 --> NONE
    BENCH1 --> ALL
    BENCH1 --> LEN
    BENCH1 --> FMT
```

### Metric Definitions

| Metric | Type | Description | Calculation |
|--------|------|-------------|-------------|
| `hyperparameters` | `object` | Generation configuration for this benchmark | Parsed from filename [evals/grade.py:94-101]() |
| `mean_score` | `float` | Average correctness across all N generations per problem | `sum(avg_scores) / len(avg_scores)` [evals/grade.py:225]() |
| `best_score` | `float` | Pass@N accuracy (best of N generations) | `sum(best) / len(best)` [evals/grade.py:227]() |
| `distinct_4gram` | `float` | Response diversity (unique 4-grams / total 4-grams) | `sum(diverse) / len(diverse)` [evals/grade.py:226]() |
| `solve_none` | `int` | Number of problems with 0 correct generations | Count where `avg_score == 0` [evals/grade.py:222]() |
| `solve_all` | `int` | Number of problems with N correct generations | Count where `avg_score == 1` [evals/grade.py:223]() |
| `avg_output_length` | `float` | Mean token count of generated responses | Only if `length_tokenizer` is set [evals/grade.py:230]() |
| `format_error_rollouts` | `int` | Count of responses missing `\boxed{}` format | Count where `"boxed" not in response` [evals/grade.py:164]() |

### Example Result Object

```json
{
  "hyperparameters": {
    "task_name": "aime24",
    "temperature": "0.7",
    "top_p": "0.9",
    "n": "32",
    "max_tokens": "31744"
  },
  "mean_score": 0.4125,
  "best_score": 0.5260,
  "distinct_4gram": 0.8234,
  "solve_none": 5,
  "solve_all": 8,
  "avg_output_length": 0,
  "format_error_rollouts": 12
}
```

### Hyperparameters Object

The nested `hyperparameters` object contains:

| Field | Type | Description | Example |
|-------|------|-------------|---------|
| `task_name` | `string` | Benchmark identifier | `"aime24"`, `"math-500"` |
| `temperature` | `string` | Sampling temperature (as string) | `"0.7"` |
| `top_p` | `string` | Nucleus sampling threshold (as string) | `"0.9"` |
| `n` | `string` | Number of generations per problem (as string) | `"32"`, `"4"` |
| `max_tokens` | `string` | Maximum generation length (as string) | `"31744"` |

**Note**: All hyperparameter values are stored as strings, even numeric ones, because they are extracted from the filename via regex [evals/grade.py:99-101]().

**Sources**: evals/grade.py:94-101, 122-131, 225-231, 240-251

---

## Data Flow: From Generation to Results

```mermaid
graph LR
    subgraph "Generation Phase"
        GEN["gen_vllm.py<br/>worker_process()"]
        RESULTS["results list"]
        JSONL["*.jsonl file"]
    end
    
    subgraph "Grading Phase"
        GRADE["grade.py<br/>grade_file()"]
        PROCESS["process_jsonl_file()"]
        VERIFY["Hybrid Verification"]
        METRICS["Metrics Calculation"]
        JSON_OUT["grading_results.json"]
    end
    
    GEN -->|"Append records"| RESULTS
    RESULTS -->|"Write line-by-line"| JSONL
    
    JSONL -->|"Read & parse"| PROCESS
    PROCESS -->|"Group by problem"| GRADE
    GRADE -->|"Extract answers"| VERIFY
    VERIFY -->|"Correctness scores"| METRICS
    METRICS -->|"Aggregate & save"| JSON_OUT
    
    JSONL -.->|"Parse filename"| HYPER["hyperparameters"]
    HYPER -.-> JSON_OUT
```

**Generation**: The worker process [evals/gen_vllm.py:73-105]() accumulates all generations in a `results` list, then writes them to the JSONL file [evals/gen_vllm.py:151-154]() using `json.dumps()` with `ensure_ascii=False` for proper Unicode handling.

**Grading**: The grading script [evals/grade.py:103-238]() reads the JSONL file, groups responses by `example_id` using [evals/grade.py:77-92](), verifies correctness using hybrid verification, computes metrics, and saves the aggregated results to JSON [evals/grade.py:249-250]().

**Sources**: evals/gen_vllm.py:73-105, 151-154, evals/grade.py:77-92, 103-238, 249-250

---

## File Traceability and Reproducibility

### Traceability Chain

```mermaid
graph TD
    DATASET["Source Dataset<br/>data/{benchmark}/test.parquet"]
    CONFIG["Generation Config<br/>TEMPERATURE, TOP_P, N, MAX_TOKENS"]
    SEED["Random Seed List<br/>random.sample(range(2^31-1), N)"]
    
    JSONL["JSONL Output<br/>example_id + seed + response"]
    
    GRADING["grading_results.json<br/>hyperparameters + metrics"]
    
    DATASET -->|"example_id maps to row"| JSONL
    CONFIG -->|"Encoded in filename"| JSONL
    SEED -->|"Stored per record"| JSONL
    
    JSONL -->|"Filename parsing"| GRADING
    JSONL -->|"example_id grouping"| GRADING
    
    REPRODUCE["Deterministic Reproduction<br/>Same dataset + hyperparameters + seeds"]
    
    DATASET --> REPRODUCE
    CONFIG --> REPRODUCE
    SEED --> REPRODUCE
```

### Reproducibility Guarantees

**Deterministic Generation**: Given the same model, problem, and seed, vLLM produces identical outputs. Seeds are stored in each JSONL record [evals/gen_vllm.py:101]() to enable exact reproduction.

**Problem Mapping**: The `example_id` field provides a stable mapping to the source dataset row [evals/gen_vllm.py:98](), independent of dataset reordering.

**Hyperparameter Encoding**: All generation hyperparameters are encoded in the filename [evals/gen_vllm.py:122](), eliminating ambiguity about experimental configuration.

**Seed Sampling**: Seeds are sampled once globally using `random.sample(range(2**31 - 1), N)` [evals/gen_vllm.py:136](), ensuring N unique seeds distributed across workers.

**Sources**: evals/gen_vllm.py:98, 101, 122, 136

---

## Navigating Output Files

### Locating Specific Generations

**By Problem**: To find all N generations for a specific problem (e.g., AIME24 problem 5), filter the JSONL file by `example_id == 5`. These will be N consecutive or interleaved records depending on worker distribution.

**By Seed**: To reproduce a specific generation, identify the record with matching `example_id` and `seed` values.

**By Benchmark**: Each benchmark has its own JSONL file, named with the lowercase benchmark identifier (e.g., `aime24`, `math-500`, `olympiad-bench`).

### Analyzing Aggregate Metrics

**Cross-Benchmark Comparison**: The `grading_results.json` file contains an array of result objects, one per benchmark. Compare `best_score` values across benchmarks to identify strengths and weaknesses.

**Problem Difficulty Analysis**: Use `solve_none` and `solve_all` counts to identify problems that are consistently failed or solved across all N generations.

**Format Compliance**: Check `format_error_rollouts` to identify how many generations failed to include the required `\boxed{}` answer format.

### Directory Structure Commands

```bash
# List all output directories
ls justrl_eval_outputs/

# Count records in a JSONL file (should equal num_problems × N)
wc -l justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_*.jsonl

# View grading results summary
cat justrl_eval_outputs/JustRL-DeepSeek-1.5B/grading_results.json | jq '.[] | {task: .hyperparameters.task_name, best_score: .best_score}'

# Extract all responses for a specific problem (example_id=0)
grep '"example_id": 0,' justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_*.jsonl | jq '.response'
```

**Sources**: README.md:67-73, evals/gen_vllm.py:122, evals/grade.py:242-243

---

## Download and Storage

### Google Drive Distribution

The pre-generated evaluation outputs are distributed via Google Drive due to their large size. The download link is provided in the README [README.md:99]():

**Download Link**: [Google Drive - justrl_eval_outputs.zip](https://drive.google.com/file/d/1G5oHTNYR8edbj6NLDgY8_6X3SB1MDngc/view?usp=sharing)

After downloading, extract the archive to the repository root:

```bash
# Extract the archive
unzip justrl_eval_outputs.zip

# Verify directory structure
tree justrl_eval_outputs/ -L 2
```

### Storage Requirements

Approximate sizes for reference:

- **Per JSONL file**: Varies by benchmark size and N value (larger for N=32)
- **Complete output directory**: Large enough to require external hosting
- **grading_results.json**: Small (tens of KB), contains only aggregated metrics

The JSONL files are the bulk of the storage, as they contain complete response text for all generations across all problems.

**Sources**: README.md:95-101

---

## Output File Generation Code

### Generation: Writing JSONL

The JSONL file is written in [evals/gen_vllm.py:151-154]():

```python
with out_path.open("w", encoding="utf-8") as f:
    for item in all_results:
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
```

Each `item` in `all_results` is a dictionary containing `example_id`, `prompt`, `answer`, `seed`, and `response` fields assembled in [evals/gen_vllm.py:96-104]().

### Grading: Reading JSONL

The JSONL file is parsed in [evals/grade.py:77-92]() by the `process_jsonl_file()` function:

```python
def process_jsonl_file(file_name):
    results = []
    with open(file_name) as f:
        for line in f:
            data = json.loads(line)
            id = int(data["example_id"])
            while len(results) <= id:
                results.append({"gt": None, "responses": []})
            gt = data["answer"]
            response = data["response"]
            results[id]["gt"] = gt
            results[id]["responses"].append(response)
    return results
```

This function groups all N responses for each problem into a list, enabling per-problem metric calculation.

### Grading: Writing Results JSON

The aggregated results are saved in [evals/grade.py:249-250]():

```python
with OUTPUT_FILE.open("w", encoding="utf-8") as f:
    json.dump(all_results, f, indent=4)
```

The `all_results` list is built by processing each JSONL file sequentially in [evals/grade.py:240-246]() and collecting the result dictionaries from `grade_file()`.

**Sources**: evals/gen_vllm.py:96-104, 151-154, evals/grade.py:77-92, 240-251

---

# Page: Troubleshooting and FAQ

# Troubleshooting and FAQ

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [evals/grade.py](evals/grade.py)
- [evals/utils.py](evals/utils.py)

</details>



This page provides solutions to common issues encountered when running JustRL evaluations, debugging verification failures, and handling generation or grading errors. It covers practical problems across the generation phase, grading phase, and answer verification system.

For system architecture details, see [System Architecture](#3). For configuration reference, see [Configuration Reference](#7). For output format specifications, see [Output Files and Directory Structure](#9).

## Common Issue Categories

The JustRL evaluation system has three primary failure points where issues typically occur:

```mermaid
graph TD
    subgraph "Generation Phase Issues"
        G1["GPU/CUDA Configuration"]
        G2["vLLM Model Loading"]
        G3["Worker Process Failures"]
        G4["OOM Errors"]
    end
    
    subgraph "Answer Extraction Issues"
        E1["Missing \\boxed{{}}"]
        E2["Malformed LaTeX"]
        E3["Parsing Failures"]
    end
    
    subgraph "Verification Issues"
        V1["Rule-Based Failures"]
        V2["SymPy Evaluation Errors"]
        V3["Model-Based Timeouts"]
        V4["Normalization Edge Cases"]
    end
    
    subgraph "File/Data Issues"
        F1["JSONL Format Errors"]
        F2["Missing Ground Truth"]
        F3["Parquet Loading Failures"]
    end
    
    G1 & G2 & G3 & G4 --> GFAIL["Generation Failure"]
    E1 & E2 & E3 --> VFAIL["Verification Failure"]
    V1 & V2 & V3 & V4 --> VFAIL
    F1 & F2 & F3 --> DFAIL["Data Loading Failure"]
    
    GFAIL --> DEBUG["Diagnostic Steps"]
    VFAIL --> DEBUG
    DFAIL --> DEBUG
```

**Sources**: [evals/gen_vllm.py](), [evals/grade.py](), [evals/utils.py]()

---

## Generation Phase Issues

### GPU Configuration and Worker Failures

**Problem**: Workers fail to start or models fail to load across multiple GPUs.

**Diagnosis**:
- Check `CUDA_VISIBLE_DEVICES` assignment in [evals/gen_vllm.py:94-100]()
- Verify GPU availability with `nvidia-smi`
- Confirm `available_workers` matches actual GPU count

**Common Error Messages**:
```
RuntimeError: CUDA out of memory
OSError: [Errno 12] Cannot allocate memory
RuntimeError: No CUDA GPUs are available
```

**Solution**:

```mermaid
flowchart TD
    START["Worker Startup Failure"]
    
    CHECK1{"Check nvidia-smi<br/>GPU visibility"}
    CHECK2{"Verify vLLM<br/>installation"}
    CHECK3{"Check memory<br/>requirements"}
    
    FIX1["Set CUDA_VISIBLE_DEVICES<br/>in gen_vllm.py:96"]
    FIX2["Reinstall vLLM 0.8.4<br/>pip install vllm==0.8.4"]
    FIX3["Reduce tensor_parallel_size<br/>or available_workers"]
    
    START --> CHECK1
    CHECK1 -->|GPU not visible| FIX1
    CHECK1 -->|GPU visible| CHECK2
    CHECK2 -->|Import error| FIX2
    CHECK2 -->|Success| CHECK3
    CHECK3 -->|OOM| FIX3
    
    FIX1 --> SUCCESS["Workers Start Successfully"]
    FIX2 --> SUCCESS
    FIX3 --> SUCCESS
```

**Specific Fixes**:

1. **Worker Process Not Starting**: Verify worker distribution logic in [evals/gen_vllm.py:81-91](). Each worker must have exclusive GPU access:
   ```python
   # Worker 0 → GPU 0, Worker 1 → GPU 1, etc.
   CUDA_VISIBLE_DEVICES = str(worker_id)
   ```

2. **OOM During Model Loading**: Reduce `tensor_parallel_size` in [evals/gen_vllm.py:69]() or decrease `available_workers`. For 1.5B models, 1 GPU per worker is typical.

3. **Seed Distribution Imbalance**: Verify seed splitting in [evals/gen_vllm.py:81-91](). Seeds should distribute round-robin: worker 0 gets `[0, available_workers, 2*available_workers, ...]`.

**Sources**: [evals/gen_vllm.py:62-100](), [README.md:76-95]()

---

### vLLM Configuration Errors

**Problem**: Model fails to load with transformers or vLLM version mismatches.

**Diagnosis**:
- Check vLLM version: `pip show vllm` (should be `0.8.4`)
- Check transformers version: `pip show transformers` (should be `4.51.3`)
- Verify PyTorch version: `pip show torch` (should be `2.6.0`)

**Solution**:

| Error Type | Symptom | Fix |
|------------|---------|-----|
| Version Mismatch | `AttributeError: 'LLMEngine' has no attribute...` | Reinstall exact versions from [README.md:89-94]() |
| Model Not Found | `OSError: hbx/JustRL-DeepSeek-1.5B does not exist` | Check Hugging Face model name in [evals/gen_vllm.py:63]() |
| Tokenizer Error | `KeyError: 'tokenizer_config.json'` | Ensure model downloaded: `huggingface-cli download hbx/JustRL-DeepSeek-1.5B` |

**Common Fix Command**:
```bash
pip install torch==2.6.0 vllm==0.8.4 transformers==4.51.3
```

**Sources**: [README.md:88-94](), [evals/gen_vllm.py:62-78]()

---

### Generation Timeout or Hanging

**Problem**: Generation appears stuck, no output produced after extended time.

**Diagnosis**:
- Check if vLLM engine initialization completed (look for "Initializing an LLM engine" log)
- Verify `max_tokens` isn't too large in [evals/gen_vllm.py:117-123]()
- Confirm `temperature` and `top_p` are valid ranges

**Solution**:

The generation loop in [evals/gen_vllm.py:141-161]() can hang if:
1. **Prompt too long**: Check problem length doesn't exceed model context window (default 16K)
2. **Invalid sampling params**: Temperature must be > 0, top_p in (0, 1]
3. **Worker deadlock**: Kill all processes and restart with `pkill -f gen_vllm.py`

**Debugging Steps**:
```bash
# Check if workers are active
ps aux | grep gen_vllm

# Monitor GPU utilization (should show activity)
watch -n 1 nvidia-smi

# Check for zombie processes
ps aux | grep defunct
```

**Sources**: [evals/gen_vllm.py:117-161]()

---

## Answer Extraction and Format Errors

### Missing `\boxed{}` in Generated Solutions

**Problem**: High `format_error_rollouts` count in `grading_results.json`, indicating missing answer boxes.

**Diagnosis**:
- Check `format_error_rollouts` metric in output JSON
- Inspect raw responses in JSONL files for missing `\boxed{}` commands
- Verify prompt template in [evals/gen_vllm.py:107-115]() includes box instruction

**Impact Assessment**:

```mermaid
flowchart LR
    GEN["Generated Response"]
    
    CHECK1{"Contains<br/>\\boxed{{}}?"}
    EXTRACT["extract_answer()<br/>utils.py:480"]
    FAIL["Returns None<br/>Auto-fail verification"]
    VERIFY["grade_answer_verl()<br/>utils.py:485"]
    
    GEN --> CHECK1
    CHECK1 -->|Yes| EXTRACT
    CHECK1 -->|No| FAIL
    EXTRACT -->|Success| VERIFY
    EXTRACT -->|Parse error| FAIL
    
    FAIL --> COUNT["Increments<br/>format_error_rollouts"]
```

**Typical Statistics**:
- **Acceptable**: < 5% of total rollouts
- **Concerning**: 10-20% (prompt may need adjustment)
- **Critical**: > 30% (model likely not following format)

**Fix Strategies**:

1. **Check Prompt Template**: Verify instruction clarity in [evals/gen_vllm.py:107-115](). The template should explicitly request `\boxed{}`:
   ```
   Please put your final answer in \boxed{}
   ```

2. **Inspect Failed Responses**: Look at examples with `"boxed" not in response` check in [evals/grade.py:163]()

3. **Model Fine-tuning Issue**: If persistent across all benchmarks, model may not have learned boxed format during training

**Sources**: [evals/grade.py:163-164](), [evals/utils.py:424-428](), [evals/utils.py:480-483]()

---

### LaTeX Parsing Failures

**Problem**: Responses contain `\boxed{}` but answer extraction fails.

**Diagnosis**:
- Check for unbalanced braces in `last_boxed_only_string()` at [evals/utils.py:387-412]()
- Look for nested `\boxed{}` commands (only last one extracted)
- Verify LaTeX validity

**Common Malformed Patterns**:

| Pattern | Issue | Detection |
|---------|-------|-----------|
| `\boxed{x` | Missing closing brace | Parsing returns `None` at [evals/utils.py:407]() |
| `\boxed{{x}}` | Extra braces | Handled by `remove_boxed()` at [evals/utils.py:414-421]() |
| `\boxed{x}y` | Content after box | Last box extracted correctly |
| `\fbox{x}` | Alternative command | Supported fallback at [evals/utils.py:390-391]() |

**Debug Example**:
```python
# Test extraction manually
from evals.utils import extract_boxed_answer

test_response = r"The answer is \boxed{42"
result = extract_boxed_answer(test_response)
print(result)  # None if malformed
```

**Solution Workflow**:

```mermaid
graph TD
    RESP["Response with \\boxed{{}}"]
    
    FIND["last_boxed_only_string()<br/>utils.py:387"]
    REMOVE["remove_boxed()<br/>utils.py:414"]
    
    FIND_FAIL["Returns None<br/>Braces unbalanced"]
    REMOVE_FAIL["Returns None<br/>Unexpected format"]
    
    SUCCESS["Extracted Answer"]
    
    RESP --> FIND
    FIND -->|idx >= 0| REMOVE
    FIND -->|idx < 0| FIND_FAIL
    REMOVE -->|Valid format| SUCCESS
    REMOVE -->|Invalid| REMOVE_FAIL
    
    FIND_FAIL --> VERIFY_FAIL["Verification Fails"]
    REMOVE_FAIL --> VERIFY_FAIL
```

**Sources**: [evals/utils.py:387-428]()

---

## Verification System Issues

### Rule-Based Verification Failures

**Problem**: Correct answers marked wrong by `grade_answer_verl()`, falling back to model-based verifier unnecessarily.

**Diagnosis Flow**:

```mermaid
flowchart TD
    START["Rule-Based Verification<br/>grade_answer_verl()"]
    
    EXTRACT["Extract from \\boxed{{}}"]
    NORM_GT["Normalize ground_truth<br/>mathd_normalize_answer()"]
    NORM_GIVEN["Normalize given_answer<br/>mathd_normalize_answer()"]
    
    MATHD["String comparison<br/>grade_answer_mathd()"]
    SYMPY["SymPy simplification<br/>grade_answer_sympy()"]
    
    SUCCESS["Returns True"]
    FAIL["Returns False<br/>Invoke Model Verifier"]
    
    START --> EXTRACT
    EXTRACT --> NORM_GT
    NORM_GT --> NORM_GIVEN
    NORM_GIVEN --> MATHD
    MATHD -->|Match| SUCCESS
    MATHD -->|No match| SYMPY
    SYMPY -->|Equivalent| SUCCESS
    SYMPY -->|Error/Not equal| FAIL
```

**Common Causes**:

1. **Normalization Issues**: 
   - Check `_normalize()` at [evals/utils.py:258-328]()
   - Verify unit stripping at [evals/utils.py:279-298]()
   - Test LaTeX parsing at [evals/utils.py:185-200]()

2. **SymPy Evaluation Failures**:
   - Expression contains unsupported syntax (check `should_allow_eval()` at [evals/utils.py:338-351]())
   - Bad substring patterns in [evals/utils.py:168-169](): `["^{", "^("]`
   - Too many unknown variables (> 2) blocked at [evals/utils.py:340-341]()

3. **Tuple/Interval Comparison**:
   - Bracket mismatches rejected at [evals/utils.py:446-450]()
   - Element count differences at [evals/utils.py:451-452]()
   - Individual element comparison at [evals/utils.py:454-465]()

**Manual Testing**:
```python
from evals.utils import grade_answer_verl

# Test case
solution = r"\boxed{\frac{1}{2}}"
ground_truth = "0.5"

result = grade_answer_verl(solution, ground_truth)
print(f"Passes rule-based: {result}")
```

**Sources**: [evals/utils.py:485-494](), [evals/utils.py:430-467](), [evals/utils.py:469-476]()

---

### Model-Based Verification Issues

**Problem**: CompassVerifier-3B produces incorrect judgments or times out.

**Diagnosis**:
- Check GPU availability for model-based verifier
- Verify batch processing in [evals/grade.py:184-205]()
- Inspect judgement parsing at [evals/grade.py:195-196]()

**System Configuration**:

| Component | Location | Configuration |
|-----------|----------|---------------|
| Model Name | [evals/grade.py:40]() | `opencompass/CompassVerifier-3B` |
| Tensor Parallel | [evals/grade.py:44]() | 1 GPU |
| Temperature | [evals/grade.py:47]() | 0.0 (deterministic) |
| Max Tokens | [evals/grade.py:48]() | 2048 |

**Common Issues**:

1. **Judgement Parsing Failure**: Model returns text other than "A", "B", or "C"
   - Check output at [evals/grade.py:195](): `judgement = output.outputs[0].text.strip()`
   - Validation: `model_score = "A" == judgement`
   - If judgement is verbose (e.g., "The answer is CORRECT"), modify parsing to extract first letter

2. **Batch Processing Timeout**: Too many failures sent to model at once
   - Default batches all rule-based failures: [evals/grade.py:184-190]()
   - Solution: Add batch size limit or timeout handling in vLLM call

3. **Prompt Format Issues**: Verify prompt template at [evals/grade.py:10-34]()
   - Must include question, gold_answer, llm_response
   - Template applied at [evals/grade.py:171-175]()
   - Tokenizer chat template at [evals/grade.py:185-189]()

**Debug Model Verifier**:
```python
# Test single case
from transformers import AutoTokenizer
from vllm import LLM, SamplingParams

model_name = "opencompass/CompassVerifier-3B"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = LLM(model=model_name, tensor_parallel_size=1)

prompt = CV_PROMPT.format(
    question="What is 2+2?",
    gold_answer="4",
    llm_response="The answer is 5"
)

messages = [{"role": "user", "content": prompt}]
formatted = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
output = model.generate([formatted], SamplingParams(temperature=0.0, max_tokens=2048))
print(output[0].outputs[0].text)  # Should be "B" (INCORRECT)
```

**Sources**: [evals/grade.py:40-49](), [evals/grade.py:171-205]()

---

### SymPy Evaluation Hangs

**Problem**: Verification process hangs indefinitely during symbolic simplification.

**Root Cause**: SymPy's `simplify()` function at [evals/utils.py:360]() can hang on complex expressions with nested exponents.

**Protected Expressions**: The system blocks evaluation of dangerous patterns:

```python
# Blocked at utils.py:168-169
BAD_SUBSTRINGS = ["^{", "^("]
BAD_REGEXES = [r"\^[0-9]+\^", r"\^[0-9][0-9]+"]

# Example: 2^3^4 would hang, blocked by regex
```

**Diagnosis**:
1. Check if expression passes `should_allow_eval()` at [evals/utils.py:338-351]()
2. Verify variable count < 3 at [evals/utils.py:340-341]()
3. Test SymPy parsing separately:

```python
from evals.utils import _sympy_parse, should_allow_eval

expr = "2^3^4"  # Dangerous
if should_allow_eval(expr):
    result = _sympy_parse(expr)  # Won't reach here
else:
    print("Blocked by safety check")
```

**Solution**: The system automatically skips SymPy evaluation for protected patterns, returning `False` from `are_equal_under_sympy()` at [evals/utils.py:354-365]().

**Sources**: [evals/utils.py:168-169](), [evals/utils.py:338-365]()

---

## File and Data Issues

### JSONL Loading Failures

**Problem**: `grade.py` crashes when reading JSONL files.

**Diagnosis**:
- Check file encoding (must be UTF-8)
- Verify JSON structure at [evals/grade.py:82-91]()
- Confirm required fields: `example_id`, `answer`, `response`

**File Structure Validation**:

```mermaid
graph TD
    FILE["JSONL File"]
    
    OPEN["Open with open(file)"]
    READ["Read line by line"]
    PARSE["json.loads(line)"]
    
    CHECK_ID{"Has<br/>example_id?"}
    CHECK_ANS{"Has<br/>answer?"}
    CHECK_RESP{"Has<br/>response?"}
    
    STORE["Append to results[id]"]
    
    ERROR["JSON Parse Error<br/>or Missing Field"]
    
    FILE --> OPEN
    OPEN --> READ
    READ --> PARSE
    PARSE --> CHECK_ID
    CHECK_ID -->|Yes| CHECK_ANS
    CHECK_ID -->|No| ERROR
    CHECK_ANS -->|Yes| CHECK_RESP
    CHECK_ANS -->|No| ERROR
    CHECK_RESP -->|Yes| STORE
    CHECK_RESP -->|No| ERROR
```

**Required Schema**:
```json
{
  "example_id": "0",
  "seed": "0",
  "response": "Let's solve... \\boxed{42}",
  "answer": "42",
  "ground_truth": "42"
}
```

**Common Errors**:

| Error Message | Cause | Fix |
|--------------|-------|-----|
| `JSONDecodeError: Expecting value` | Empty line or malformed JSON | Remove empty lines, validate JSON |
| `KeyError: 'example_id'` | Missing required field | Regenerate with correct format |
| `UnicodeDecodeError` | Non-UTF8 encoding | Re-save as UTF-8 |
| `TypeError: list indices must be integers` | `example_id` not convertible to int | Fix ID formatting in generation |

**Fix Script**:
```bash
# Validate JSONL structure
python -c "
import json
with open('file.jsonl') as f:
    for i, line in enumerate(f):
        try:
            data = json.loads(line)
            assert 'example_id' in data
            assert 'response' in data
            assert 'answer' in data
        except Exception as e:
            print(f'Line {i}: {e}')
"
```

**Sources**: [evals/grade.py:77-92]()

---

### Missing Ground Truth Data

**Problem**: Verification fails because ground truth is `None` or missing.

**Diagnosis**:
- Check Parquet schema in dataset files
- Verify `reward_model.ground_truth` field exists
- Confirm data loading in [evals/grade.py:155-156]()

**Data Source Comparison**:

| Source Type | Ground Truth Location | Code Reference |
|-------------|----------------------|----------------|
| JSONL | `df[i]["gt"]` | [evals/grade.py:151]() |
| Parquet | `df["reward_model"][i]["ground_truth"]` | [evals/grade.py:155]() |

**Validation**:
```python
import pandas as pd

# For Parquet datasets
df = pd.read_parquet("data/AIME24/data.parquet")
print(df["reward_model"][0]["ground_truth"])  # Should not be None

# Check all entries
for i, row in enumerate(df["reward_model"]):
    if not row.get("ground_truth"):
        print(f"Missing ground truth at index {i}")
```

**Solution**: If ground truth missing, the system correctly fails at [evals/utils.py:486-487]():
```python
if not ground_truth:
    return False
```

**Sources**: [evals/grade.py:149-156](), [evals/utils.py:486-487]()

---

### Parquet Loading Errors

**Problem**: Dataset loading fails with `ArrowInvalid` or schema errors.

**Common Issues**:

1. **Corrupted File**: Re-download from repository
2. **Version Mismatch**: Update `pyarrow`:
   ```bash
   pip install --upgrade pyarrow pandas
   ```
3. **Schema Changes**: Verify expected columns match dataset

**Debug Loading**:
```python
import pandas as pd
from pathlib import Path

dataset_path = Path("data/AIME24/data.parquet")
try:
    df = pd.read_parquet(dataset_path)
    print(f"Loaded {len(df)} problems")
    print(f"Columns: {df.columns.tolist()}")
except Exception as e:
    print(f"Loading failed: {e}")
```

**Expected Schema** (from Diagram 4 in overview):
- `prompt`: List[Dict] with role/content pairs
- `data_source`: str (dataset identifier)
- `ability`: str (usually "math")
- `reward_model`: Dict with `ground_truth` and `style`
- `extra_info`: Dict with `index` and `split`

**Sources**: [evals/grade.py:115-119](), Dataset clusters in overview

---

## Performance and Metric Issues

### Unexpectedly Low Accuracy

**Problem**: Results show much lower accuracy than expected benchmarks.

**Diagnostic Checklist**:

```mermaid
flowchart TD
    LOW["Low Accuracy Results"]
    
    Q1{"Correct model<br/>loaded?"}
    Q2{"Format errors<br/>> 10%?"}
    Q3{"Rule-based<br/>failures high?"}
    Q4{"Model verifier<br/>working?"}
    
    F1["Check NAME variable<br/>in gen_vllm.py:63"]
    F2["Inspect responses<br/>Check prompt template"]
    F3["Test normalization<br/>with known cases"]
    F4["Verify CompassVerifier<br/>loaded correctly"]
    
    LOW --> Q1
    Q1 -->|Wrong| F1
    Q1 -->|Correct| Q2
    Q2 -->|Yes| F2
    Q2 -->|No| Q3
    Q3 -->|Yes| F3
    Q3 -->|No| Q4
    Q4 -->|No| F4
```

**Verification Steps**:

1. **Check Loaded Model**: Verify `NAME` in [evals/gen_vllm.py:63]() matches intended model
2. **Format Error Rate**: Inspect `format_error_rollouts` in `grading_results.json`
3. **Manual Sampling**: Randomly check 10-20 problems manually
4. **Compare Baselines**: Cross-reference with reported results in [README.md:129-145]()

**Sources**: [evals/gen_vllm.py:63](), [evals/grade.py:130](), [README.md:125-148]()

---

### Metric Interpretation Issues

**Problem**: Understanding what metrics actually measure.

**Metric Definitions**:

| Metric | Formula | Interpretation | Code Location |
|--------|---------|----------------|---------------|
| `mean_score` | `sum(correct_per_problem) / num_problems` | Average correctness across N generations | [evals/grade.py:225]() |
| `best_score` | `sum(any_correct_per_problem) / num_problems` | Pass@N accuracy | [evals/grade.py:227]() |
| `distinct_4gram` | `unique_4grams / total_4grams` | Response diversity | [evals/grade.py:56-75]() |
| `solve_none` | Count where all N generations wrong | Hard problems | [evals/grade.py:222]() |
| `solve_all` | Count where all N generations correct | Easy problems | [evals/grade.py:223]() |

**Example Calculation**:
```
Problem A: 3/4 correct → contributes 0.75 to mean_score, 1.0 to best_score
Problem B: 0/4 correct → contributes 0.0 to mean_score, 0.0 to best_score
Problem C: 4/4 correct → contributes 1.0 to mean_score, 1.0 to best_score

mean_score = (0.75 + 0.0 + 1.0) / 3 = 0.583
best_score = (1.0 + 0.0 + 1.0) / 3 = 0.667
solve_none = 1 (Problem B)
solve_all = 1 (Problem C)
```

**Sources**: [evals/grade.py:122-131](), [evals/grade.py:218-231]()

---

## Environment and Dependency Issues

### Import Errors

**Problem**: Module import failures when running scripts.

**Common Cases**:

```python
# Error 1: vLLM not found
ImportError: cannot import name 'LLM' from 'vllm'
# Fix: pip install vllm==0.8.4

# Error 2: Sympy missing
ModuleNotFoundError: No module named 'sympy'
# Fix: pip install sympy==1.13.1

# Error 3: pylatexenc missing
ModuleNotFoundError: No module named 'pylatexenc'
# Fix: pip install pylatexenc==2.10
```

**Complete Environment Setup**:
```bash
conda create -n justrl python=3.10
conda activate justrl
pip install torch==2.6.0
pip install vllm==0.8.4
pip install transformers==4.51.3
pip install sympy==1.13.1
pip install pylatexenc==2.10
pip install pandas pyarrow
```

**Sources**: [README.md:76-94]()

---

### CUDA Version Conflicts

**Problem**: PyTorch/vLLM compiled for different CUDA versions.

**Diagnosis**:
```bash
# Check PyTorch CUDA version
python -c "import torch; print(torch.version.cuda)"

# Check system CUDA version
nvcc --version

# Check vLLM CUDA requirement
pip show vllm | grep Requires
```

**Solution**: Ensure PyTorch CUDA version matches system:
```bash
# For CUDA 11.8
pip install torch==2.6.0+cu118 --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch==2.6.0+cu121 --index-url https://download.pytorch.org/whl/cu121
```

**Sources**: [README.md:89]()

---

## FAQ: Frequently Asked Questions

### Q1: How many generations should I use per problem?

**A**: Depends on benchmark type and compute budget:

| Benchmark Type | Recommended N | Rationale |
|----------------|---------------|-----------|
| Competition (AIME, AMC) | 32 | High variance, need statistical confidence |
| Standard (MATH-500) | 4 | Lower variance, faster evaluation |
| Quick Testing | 1 | Fast iteration during debugging |

Configured in [evals/gen_vllm.py:117-123](). Competition benchmarks default to 32 to match reported results in [README.md:129-145]().

**Sources**: [evals/gen_vllm.py:117-123](), [README.md:129-145]()

---

### Q2: Why does grading take so long?

**A**: Two-phase verification design:

1. **Rule-based phase** (fast): ~0.1s per response
2. **Model-based phase** (slow): ~2-5s per response requiring model verification

If many responses fail rule-based verification, model-based batching at [evals/grade.py:184-190]() processes them all at once, which can take time.

**Optimization**: Improve model training to produce better-formatted answers, reducing model verifier calls.

**Sources**: [evals/grade.py:166-217]()

---

### Q3: Can I skip the model-based verifier?

**A**: Yes, but accuracy will be lower. Modify [evals/grade.py:170]():

```python
# Original: fallback to model if rule fails
for response in responses_list:
    rule_score = grade_answer_verl(response, gt)
    rule_based_scores.append(rule_score)
    if not rule_score:  # Use model verifier
        all_model_inputs.append(...)

# Skip model verifier: accept rule-based result
for response in responses_list:
    rule_score = grade_answer_verl(response, gt)
    rule_based_scores.append(rule_score)
    # Remove model verifier code block

# Use only rule_based_scores for metrics
final_scores = rule_based_scores
```

**Trade-off**: 2-5% accuracy drop, but 10x faster grading.

**Sources**: [evals/grade.py:166-217]()

---

### Q4: How do I evaluate my own model?

**A**: Modify [evals/gen_vllm.py:63]():

```python
# Change NAME to your model
NAME = "your-org/your-model-name"

# Ensure model is Hugging Face compatible
# Must support vLLM's LLM interface
```

Then run generation and grading as normal. Model must:
- Be hosted on Hugging Face or local path
- Have compatible tokenizer
- Fit in GPU memory (1.5B ≈ 3GB VRAM)

**Sources**: [evals/gen_vllm.py:63](), [README.md:109-114]()

---

### Q5: What if my model uses different prompt format?

**A**: Modify `PROMPT_TEMPLATE` at [evals/gen_vllm.py:107-115]():

```python
# Original template
PROMPT_TEMPLATE = """Solve the following problem...
Please put your final answer in \boxed{}"""

# Custom template for your model
PROMPT_TEMPLATE = """[INST] {problem} [/INST]
Your turn:"""
```

Critical: Ensure model outputs `\boxed{}` format, or modify answer extraction in [evals/utils.py:424-428]().

**Sources**: [evals/gen_vllm.py:107-115](), [evals/utils.py:424-428]()

---

### Q6: How do I debug a specific problem?

**A**: Extract problem and test manually:

```python
import json

# Load specific problem from JSONL
with open("justrl_eval_outputs/JustRL-DeepSeek-1.5B/aime24_t0.7_p0.9_n32-MNT31744.jsonl") as f:
    for line in f:
        data = json.loads(line)
        if data["example_id"] == "5":  # Problem 5
            print("Response:", data["response"])
            print("Answer:", data["answer"])
            print("Ground Truth:", data["ground_truth"])
            
            # Test verification
            from evals.utils import grade_answer_verl
            result = grade_answer_verl(data["response"], data["ground_truth"])
            print("Passes verification:", result)
            break
```

**Sources**: [evals/grade.py:82-91](), [evals/utils.py:485-494]()

---

### Q7: What does "INVALID" judgment from model verifier mean?

**A**: CompassVerifier-3B returns "C" (INVALID) when:
- Response is incomplete (cut off mid-sentence)
- Contains repetitive/nonsensical content
- Explicitly states it cannot answer due to ethical concerns

Defined in prompt template at [evals/grade.py:18]():
```
C: INVALID
```

These are counted as incorrect in final metrics.

**Sources**: [evals/grade.py:10-34](), [evals/grade.py:196]()

---

### Q8: Why do results differ slightly from published benchmarks?

**A**: Potential causes:
1. **Random seed variation**: Different seed distribution across GPUs
2. **vLLM version differences**: Sampling may vary slightly
3. **Model verifier stochasticity**: Temperature=0.0 should be deterministic, but implementation details may vary
4. **Float precision**: Tiny differences in metric computation

Expected variance: ±1-2 percentage points.

**Sources**: [README.md:125-148](), [evals/grade.py:47]()

---

### Q9: Can I use this on CPU only?

**A**: Not recommended. vLLM requires GPU for practical speeds. For CPU:
1. Replace vLLM with HuggingFace's `generate()` in [evals/gen_vllm.py:141-161]()
2. Expect 100-1000x slowdown
3. Model verifier also needs modification

**Alternative**: Use smaller batch sizes and single GPU.

**Sources**: [evals/gen_vllm.py:62-78](), [README.md:78-85]()

---

### Q10: How do I add a new benchmark?

**A**: Follow existing dataset structure:

1. Create Parquet file in `data/NEW_BENCHMARK/data.parquet`
2. Ensure schema matches [evals/grade.py:155-156]():
   - `reward_model.ground_truth`: answer string
   - `prompt`: problem statement
3. Add to task list in [evals/gen_vllm.py:124-136]()
4. Run generation and grading

No code changes needed if schema matches.

**Sources**: [evals/gen_vllm.py:124-136](), [evals/grade.py:149-156](), Diagram 4 in overview

---

## Getting Help

If issues persist after trying these solutions:

1. **Check GitHub Issues**: [https://github.com/thunlp/JustRL/issues](https://github.com/thunlp/JustRL/issues)
2. **Review System Architecture**: See [System Architecture](#3)
3. **Verify Configuration**: See [Configuration Reference](#7)
4. **Inspect Output Files**: See [Output Files and Directory Structure](#9)

**Sources**: [README.md:1-179]()