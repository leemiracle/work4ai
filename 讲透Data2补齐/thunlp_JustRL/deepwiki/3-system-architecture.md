<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/JustRL · page 3 System Architecture · fetched 2026-11-22 -->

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

