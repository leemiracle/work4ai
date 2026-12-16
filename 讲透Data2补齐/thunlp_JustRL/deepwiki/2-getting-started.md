<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 2 Getting Started · fetched 2026-11-22 -->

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

