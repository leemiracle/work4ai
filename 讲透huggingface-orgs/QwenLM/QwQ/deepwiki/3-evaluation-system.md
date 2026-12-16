<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/QwQ · page 3 Evaluation System · fetched 2026-11-18 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eval/README.md](eval/README.md)

</details>



This document provides a comprehensive overview of the evaluation system used to benchmark the QwQ-32B model's performance across various reasoning tasks. For information about the QwQ-32B model itself, see [QwQ-32B Model](#2).

## Purpose and Scope

The QwQ evaluation system is designed to measure the model's capabilities in three key areas:
- Mathematical reasoning (AIME problems)
- Code generation (LiveCodeBench)
- Instruction following (IFEval)

Current benchmark results for QwQ-32B:

| Benchmark | Description | QwQ-32B Score |
|-----------|-------------|---------------|
| AIME24 | American Invitational Mathematics Examination (2024) | 79.5 |
| AIME25 | American Invitational Mathematics Examination (2025) | 69.5 |
| LiveCodeBench 2408-2502 | Code generation benchmark | 63.4 |
| IFEval | Instruction following (Strict Prompt Accuracy) | 83.9 |

Sources: [eval/README.md:3-11]()

## Evaluation System Architecture

The evaluation system follows a two-stage pipeline architecture: inference and scoring.

```mermaid
flowchart TD
    Data["Benchmark Datasets"] --> InferProcess["Inference Process"]
    QwQ["QwQ-32B Model"] --> InferProcess
    InferProcess --> ModelResponses["Model Responses"]
    ModelResponses --> EvalProcess["Evaluation Process"]
    EvalProcess --> Results["Performance Metrics"]
    
    subgraph "Benchmark Datasets"
        AIME24["aime24.jsonl"]
        AIME25["aime25.jsonl"]
        LiveCodeBench["livecodebench_v5.jsonl"]
        IFEval["ifeval.jsonl"]
    end
    
    subgraph "Inference Components"
        vLLM["vLLM Server"]
        SGLang["SGLang Server (Optional)"]
        InferScript["infer_multithread.py"]
    end
    
    subgraph "Evaluation Components"
        EvalScript["eval.py"]
        DataProcessor["process_data.py"]
        TaskEvals["Task-specific Evaluators"]
    end
    
    Data --> AIME24
    Data --> AIME25
    Data --> LiveCodeBench
    Data --> IFEval
    
    InferProcess --> vLLM
    InferProcess --> SGLang
    InferProcess --> InferScript
    
    EvalProcess --> EvalScript
    EvalProcess --> DataProcessor
    EvalProcess --> TaskEvals
```

Sources: [eval/README.md:12-125]()

## System Requirements

The evaluation system has the following requirements:

- Python >= 3.9
- GPU devices with at least 100GB of memory (for bf16 inference with sufficient context length)
- Dependencies installed via requirements.txt

Source: [eval/README.md:14-22]()

## Evaluation Pipeline

The evaluation process consists of three main steps:

### 1. Starting a Model Server

Two options are available for serving the QwQ-32B model:

#### Option A: vLLM Server

```mermaid
sequenceDiagram
    participant User
    participant vLLM as "vLLM Server"
    participant QwQ as "QwQ-32B Model"
    
    User->>vLLM: Start server with tensor parallelism
    vLLM->>QwQ: Load model weights
    vLLM->>User: Server ready (port 8030)
    User->>vLLM: Send inference requests
    vLLM->>QwQ: Process prompt
    QwQ->>vLLM: Generate response
    vLLM->>User: Return response
```

Command to start the vLLM server:

```bash
model_path="Qwen/QwQ-32B" # or path to your local checkpoint
model_name="Qwen/QwQ-32B"
num_gpus=4

python -m vllm.entrypoints.openai.api_server \
    --model $model_path \
    --trust-remote-code \
    --served-model-name $model_name \
    --tensor-parallel-size $num_gpus \
    --enforce-eager \
    --port 8030
```

#### Option B: SGLang Server (Optional)

For faster evaluation with data parallelism:

```bash
python -m sglang_router.launch_server --model-path Qwen/QwQ-32B --dp-size 4 --host=0.0.0.0 --port=30000
```

Sources: [eval/README.md:24-50]()

### 2. Running Inference

The `infer_multithread.py` script generates model responses for each benchmark dataset:

```mermaid
flowchart LR
    Server["Model Server\n(vLLM/SGLang)"] --- InferScript["infer_multithread.py"]
    
    subgraph "Input Datasets"
        AIME24In["aime24.jsonl"]
        AIME25In["aime25.jsonl"]
        CodeIn["livecodebench_v5.jsonl"]
        IFEvalIn["ifeval.jsonl"]
    end
    
    subgraph "Output Responses"
        AIME24Out["aime24_bz64.jsonl"]
        AIME25Out["aime25_bz64.jsonl"]
        CodeOut["livecodebench_v5_bz8.jsonl"]
        IFEvalOut["ifeval_bz1.jsonl"]
    end
    
    AIME24In --> InferScript
    AIME25In --> InferScript
    CodeIn --> InferScript
    IFEvalIn --> InferScript
    
    InferScript --> AIME24Out
    InferScript --> AIME25Out
    InferScript --> CodeOut
    InferScript --> IFEvalOut
```

Example commands:

```bash
# AIME24 (repeated sampling 64 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime24.jsonl" --output_file "./output/aime24_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"

# AIME25 (repeated sampling 64 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/aime25.jsonl" --output_file "./output/aime25_bz64.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B"

# LiveCodeBench (repeated sampling 8 times)
python ./generate_api_answers/infer_multithread.py --input_file "./data/livecodebench_v5.jsonl" --output_file "./output/livecodebench_v5_bz8.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 8

# IFEval (single sample)
python ./generate_api_answers/infer_multithread.py --input_file "./data/ifeval.jsonl" --output_file "./output/ifeval_bz1.jsonl" --base_url "http://127.0.0.1:8030/v1" --model_name "Qwen/QwQ-32B" --n_samples 1
```

#### Key Parameters

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `--base_url` | Base URL of the model server | Example: "http://127.0.0.1:8030/v1" |
| `--model_name` | Model name | Must match server configuration |
| `--n_samples` | Samples per prompt | AIME: 64, LiveCodeBench: 8, IFEval: 1 |
| `--input_file` | Input dataset path | JSONL format |
| `--output_file` | Output file path | Responses stored in `gen` field |
| `--max_workers` | Maximum concurrent threads | Controls resource usage |

#### Sampling Parameters

All evaluations use: `top_p=0.95`, `temperature=0.6`, `top_k=40`, `max_tokens=32768`

Sources: [eval/README.md:52-93]()

### 3. Scoring Results

The `eval.py` script evaluates model responses against benchmark-specific criteria:

```mermaid
flowchart LR
    InferResults["Inference Results"] --> EvalScript["eval.py"]
    EvalScript --> TaskEvals["Task-specific Evaluators"]
    TaskEvals --> Results["Evaluation Results (.txt)"]
    
    subgraph "Input Files"
        AIME24In["aime24_bz64.jsonl"]
        AIME25In["aime25_bz64.jsonl"]
        CodeIn["livecodebench_v5_bz8.jsonl"]
        IFEvalIn["ifeval_bz1.jsonl"]
    end
    
    subgraph "Tasks"
        AIME24Task["math_opensource/aime24"]
        AIME25Task["math_opensource/aime25"]
        CodeTask["livecodebench"]
        IFEvalTask["ifeval"]
    end
    
    AIME24In --> EvalScript
    AIME25In --> EvalScript
    CodeIn --> EvalScript
    IFEvalIn --> EvalScript
    
    EvalScript --> AIME24Task
    EvalScript --> AIME25Task
    EvalScript --> CodeTask
    EvalScript --> IFEvalTask
```

Example commands:

```bash
# Score AIME24
python ./eval/eval.py --input_path ./output/aime24_bz64.jsonl --cache_path ./eval_res/aime24_bz64.jsonl --task_name "math_opensource/aime24" > ./eval_res/aime24_bz64_res_result.txt

# Score AIME25
python ./eval/eval.py --input_path ./output/aime25_bz64.jsonl --cache_path ./eval_res/aime25_bz64.jsonl --task_name "math_opensource/aime25" > ./eval_res/aime25_bz64_res_result.txt

# Prepare LiveCodeBench test cases
python ./data/process_data.py

# Score LiveCodeBench (note: can take >4 hours)
python ./eval/eval.py --input_path ./output/livecodebench_v5_bz8.jsonl --cache_path ./eval_res/livecodebench_v5_bz8.jsonl --task_name "livecodebench" > ./eval_res/livecodebench_v5_bz8_res_result.txt

# Score IFEval
python ./eval/eval.py --input_path ./output/ifeval_bz1.jsonl --cache_path ./eval_res/ifeval_bz1.jsonl --task_name "ifeval" > ./eval_res/ifeval_bz1_res_result.txt
```

#### Key Parameters

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `--input_path` | Path to inference results | JSONL with model responses in `gen` field |
| `--cache_path` | Cache directory path | For storing temporary evaluation files |
| `--task_name` | Task identifier | Must be one of the supported task names |

Sources: [eval/README.md:94-125]()

## Benchmark Details

### Mathematical Reasoning (AIME)

The American Invitational Mathematics Examination (AIME) benchmarks test the model's ability to solve complex mathematical problems requiring multi-step reasoning.

- **AIME24**: 15 problems from the 2024 examination
- **AIME25**: 15 problems from the 2025 examination
- **Evaluation method**: Exact answer matching
- **Score interpretation**: Number of correctly solved problems (out of 15)

### Code Generation (LiveCodeBench)

LiveCodeBench evaluates the model's ability to generate functional code based on problem descriptions.

- **Version**: LiveCodeBench 2408-2502
- **Evaluation method**: Automated execution against test cases
- **Score interpretation**: Percentage of passed test cases across problems

### Instruction Following (IFEval)

IFEval measures how precisely the model follows specific instructions.

- **Metric**: Strict Prompt Accuracy
- **Evaluation method**: Checks whether the model's response precisely matches expected format/content
- **Score interpretation**: Percentage of instructions correctly followed

Sources: [eval/README.md:3-11](), [eval/README.md:94-125]()

## Practical Considerations

### Time Requirements

- **AIME evaluations**: With 64 samples per problem, can take several hours
- **LiveCodeBench**: With 8 samples per problem, can take 8+ hours
- **Code evaluation**: Running all test cases can take 4+ hours
- **IFEval**: With 1 sample per problem, runs relatively quickly

### Resuming Interrupted Processes

If an inference run is interrupted, simply rerun the same command. The script automatically reads the previous output file and processes any prompts that haven't completed the required number of samples.

### Resource Management

- Adjust `tensor_parallel_size` (vLLM) or `dp_size` (SGLang) based on available GPU resources
- Use `--max_workers` parameter in `infer_multithread.py` to control concurrent threads
- For large evaluations, consider using SGLang with data parallelism for faster processing

Sources: [eval/README.md:52-93]()

---

