<!-- source: DeepWiki mcp.deepwiki.com · repo spiral-rl/spiral · extra page QwQ Evaluation System · fetched 2026-12-07 -->

# QwQ Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evals/benchmarks/math-evaluation-harness/README.md](evals/benchmarks/math-evaluation-harness/README.md)
- [evals/benchmarks/qwq-eval/README.md](evals/benchmarks/qwq-eval/README.md)
- [evals/benchmarks/qwq-eval/eval/eval.py](evals/benchmarks/qwq-eval/eval/eval.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5.py)
- [evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/compute_code_generation_metrics.py](evals/benchmarks/qwq-eval/eval/livecodebench_v5_utils/compute_code_generation_metrics.py)
- [evals/benchmarks/qwq-eval/eval/math_opensource.py](evals/benchmarks/qwq-eval/eval/math_opensource.py)
- [evals/benchmarks/qwq-eval/run.sh](evals/benchmarks/qwq-eval/run.sh)
- [evals/benchmarks/simple-evals/humaneval_eval.py](evals/benchmarks/simple-evals/humaneval_eval.py)

</details>



The QwQ Evaluation System is a specialized benchmarking framework designed to evaluate the QwQ reasoning model across multiple domains including mathematical problem-solving, code generation, and instruction following. This system provides automated evaluation pipelines for AIME mathematical competitions, LiveCodeBench coding challenges, and IFeval instruction-following tasks.

For general mathematical evaluation frameworks, see [Mathematical Evaluation](#3.1). For broader evaluation systems, see [Benchmarking Frameworks](#3.3).

## System Overview

The QwQ evaluation system is structured as a modular pipeline that orchestrates model inference, answer extraction, and domain-specific scoring. It supports both local vLLM server deployment and external API endpoints for model serving.

### QwQ Evaluation Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        RUN_SH["run.sh<br/>Main Script"]
        EVAL_PY["eval/eval.py<br/>Task Router"]
    end
    
    subgraph "Infrastructure Layer"
        VLLM_SERVER["vLLM Server<br/>Model Serving"]
        INFER_MULTI["infer_multithread.py<br/>Parallel Inference"]
        PROCESS_DATA["process_data.py<br/>Data Processing"]
    end
    
    subgraph "Task Evaluators"
        MATH_EVAL["math_opensource.py<br/>Math Problem Solver"]
        CODE_EVAL["livecodebench_v5.py<br/>Code Generation"]
        IFEVAL["ifeval.py<br/>Instruction Following"]
    end
    
    subgraph "Results Collection"
        COLLECT_RESULTS["collect_results.py<br/>Metrics Aggregation"]
        METRICS_CSV["metrics.csv<br/>Final Results"]
    end
    
    RUN_SH --> VLLM_SERVER
    RUN_SH --> INFER_MULTI
    RUN_SH --> PROCESS_DATA
    RUN_SH --> EVAL_PY
    RUN_SH --> COLLECT_RESULTS
    
    EVAL_PY --> MATH_EVAL
    EVAL_PY --> CODE_EVAL
    EVAL_PY --> IFEVAL
    
    INFER_MULTI --> VLLM_SERVER
    COLLECT_RESULTS --> METRICS_CSV
    
    MATH_EVAL --> COLLECT_RESULTS
    CODE_EVAL --> COLLECT_RESULTS
    IFEVAL --> COLLECT_RESULTS
```

Sources: [evals/benchmarks/qwq-eval/run.sh:1-89](), [evals/benchmarks/qwq-eval/eval/eval.py:1-64]()

## Evaluation Pipeline

The QwQ evaluation pipeline follows a standardized workflow that handles model serving, inference generation, and task-specific evaluation.

### Pipeline Execution Flow

```mermaid
graph TD
    subgraph "Model Serving"
        START["run.sh execution"]
        CHECK_URL["Check BASE_URL parameter"]
        START_VLLM["Start vLLM server<br/>Port 8050"]
        VALIDATE_SERVER["Validate server accessibility"]
    end
    
    subgraph "Inference Generation"
        INFER_AIME24["Generate AIME24 responses<br/>64 samples per task"]
        INFER_AIME25["Generate AIME25 responses<br/>64 samples per task"]
        INFER_LIVECODE["Generate LiveCodeBench responses<br/>1 sample per task"]
        INFER_IFEVAL["Generate IFeval responses<br/>1 sample per task"]
    end
    
    subgraph "Evaluation Processing"
        PROCESS_DATA_STEP["process_data.py<br/>Download test cases"]
        EVAL_LIVECODE["Evaluate LiveCodeBench<br/>Code execution"]
        EVAL_IFEVAL["Evaluate IFeval<br/>Instruction compliance"]
        COLLECT_METRICS["collect_results.py<br/>Aggregate metrics"]
    end
    
    START --> CHECK_URL
    CHECK_URL --> START_VLLM
    CHECK_URL --> VALIDATE_SERVER
    START_VLLM --> VALIDATE_SERVER
    
    VALIDATE_SERVER --> INFER_AIME24
    VALIDATE_SERVER --> INFER_AIME25
    VALIDATE_SERVER --> INFER_LIVECODE
    VALIDATE_SERVER --> INFER_IFEVAL
    
    INFER_LIVECODE --> PROCESS_DATA_STEP
    PROCESS_DATA_STEP --> EVAL_LIVECODE
    INFER_IFEVAL --> EVAL_IFEVAL
    EVAL_LIVECODE --> COLLECT_METRICS
    EVAL_IFEVAL --> COLLECT_METRICS
```

Sources: [evals/benchmarks/qwq-eval/run.sh:4-89](), [evals/benchmarks/qwq-eval/eval/eval.py:18-61]()

## Task-Specific Evaluators

The system includes specialized evaluators for different benchmark domains, each implementing domain-specific answer extraction and scoring logic.

### Mathematical Evaluation (math_opensource.py)

The mathematical evaluator handles AIME competition problems using symbolic math comparison and consensus voting mechanisms.

| Component | Function | Purpose |
|-----------|----------|---------|
| `work` | Individual problem processing | Extracts answers and compares with ground truth |
| `compute_scores` | Batch evaluation | Processes multiple problems with multiprocessing |
| `consensus` | Majority voting | Aggregates multiple samples per problem |

Key Features:
- Supports multiple choice and numerical answers
- Uses `math_equal_process` for symbolic comparison
- Implements timeout handling for complex problems
- Provides consensus scoring for repeated sampling

Sources: [evals/benchmarks/qwq-eval/eval/math_opensource.py:20-133]()

### Code Evaluation (livecodebench_v5.py)

The code evaluator executes generated code against test cases to verify functional correctness.

```mermaid
graph LR
    subgraph "Code Processing"
        EXTRACT["_extract_code()<br/>Extract code from markdown"]
        PREPROCESS["preprocess()<br/>Prepare test cases"]
    end
    
    subgraph "Execution Environment"
        CHECK_CORRECT["check_correctness()<br/>Run code against tests"]
        TEMP_RUN["_temp_run()<br/>Isolated execution"]
        TIMEOUT["Timeout handling<br/>30 seconds default"]
    end
    
    subgraph "Result Processing"
        COMPUTE_SCORES["compute_scores()<br/>Aggregate results"]
        RETRY_LOGIC["Retry timeout cases<br/>Sequential processing"]
        PASS_CALC["Calculate pass@1<br/>Success rate"]
    end
    
    EXTRACT --> PREPROCESS
    PREPROCESS --> CHECK_CORRECT
    CHECK_CORRECT --> TEMP_RUN
    TEMP_RUN --> TIMEOUT
    TIMEOUT --> COMPUTE_SCORES
    COMPUTE_SCORES --> RETRY_LOGIC
    RETRY_LOGIC --> PASS_CALC
```

Sources: [evals/benchmarks/qwq-eval/eval/livecodebench_v5.py:16-142]()

## Infrastructure Components

### vLLM Server Management

The system automatically manages vLLM server instances for model serving, with support for both local and external deployments.

Configuration Parameters:
- `tensor-parallel-size`: GPU parallelization (default: 4)
- `port`: Server port (default: 8050)
- `timeout`: Health check timeout
- `BASE_URL`: Server endpoint URL

Sources: [evals/benchmarks/qwq-eval/run.sh:6-26]()

### Multithreaded Inference

The `infer_multithread.py` module handles parallel model inference with configurable sampling parameters.

| Parameter | AIME24/25 | LiveCodeBench | IFeval |
|-----------|-----------|---------------|--------|
| `n_samples` | 64 | 1 | 1 |
| `top_p` | 0.95 | 0.95 | 0.95 |
| `temperature` | 0.6 | 0.6 | 0.6 |
| `max_tokens` | 32768 | 32768 | 32768 |

Sources: [evals/benchmarks/qwq-eval/README.md:78-81]()

## Data Flow and Processing

### Think Tag Processing

The QwQ model uses reasoning tags that are processed before evaluation.

```mermaid
graph LR
    subgraph "Response Processing"
        RAW_GEN["Raw Generation<br/>Contains ` tag delimiter.

Sources: [evals/benchmarks/qwq-eval/eval/eval.py:10-16](), [evals/benchmarks/qwq-eval/eval/eval.py:41-44]()

### Results Collection

The system aggregates evaluation results across all tasks into a unified metrics file.

```mermaid
graph TB
    subgraph "Individual Results"
        AIME24_RES["aime24_bz64_res_result.txt<br/>Math accuracy"]
        AIME25_RES["aime25_bz64_res_result.txt<br/>Math accuracy"]
        LIVECODE_RES["livecodebench_v5_bz1_res_result.txt<br/>Pass@1 rate"]
        IFEVAL_RES["ifeval_bz1_res_result.txt<br/>Strict prompt accuracy"]
    end
    
    subgraph "Aggregation"
        COLLECT_PY["collect_results.py<br/>Metrics collector"]
        METRICS_CSV["metrics.csv<br/>Final results"]
    end
    
    AIME24_RES --> COLLECT_PY
    AIME25_RES --> COLLECT_PY
    LIVECODE_RES --> COLLECT_PY
    IFEVAL_RES --> COLLECT_PY
    COLLECT_PY --> METRICS_CSV
```

Sources: [evals/benchmarks/qwq-eval/run.sh:86-89]()

## Usage and Configuration

### Command Line Interface

The system is invoked through the main shell script with model specification:

```bash
./run.sh MODEL_NAME [BASE_URL]
```

Parameters:
- `MODEL_NAME`: HuggingFace model identifier or local path
- `BASE_URL`: Optional external vLLM server URL

### Output Structure

Results are organized in the following directory structure:
- `output/${MODEL_NAME}/`: Raw model responses
- `eval_res/${MODEL_NAME}/`: Evaluation cache and results
- `metrics.csv`: Final aggregated metrics

Sources: [evals/benchmarks/qwq-eval/run.sh:28-29](), [evals/benchmarks/qwq-eval/run.sh:58]()

---

