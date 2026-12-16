<!-- source: DeepWiki mcp.deepwiki.com · repo Agent-RL/ReCall · page 6 Evaluation System · fetched 2026-12-07 -->

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/evaluation/llm_judge.py](scripts/evaluation/llm_judge.py)
- [scripts/evaluation/utils.py](scripts/evaluation/utils.py)

</details>



The evaluation system provides automated assessment capabilities for ReCall's tool-augmented language model outputs. It implements an LLM-based judging framework that evaluates the correctness of generated answers through parallel execution and integrates with the FlashRAG benchmarking infrastructure.

For information about the specific evaluation pipeline implementations, see [Evaluation Pipelines](#6.2). For details about the training framework that produces the models being evaluated, see [Training Framework](#4).

## System Overview

The evaluation system operates as a post-processing layer that takes model predictions and assesses their correctness against ground truth answers. The core architecture centers around an LLM judge that uses external language models to evaluate semantic correctness rather than exact string matching.

```mermaid
graph TB
    subgraph "Input Data"
        ID1[intermediate_data.json]
        ID2["question"]
        ID3["golden_answers"]  
        ID4["output.pred"]
    end
    
    subgraph "LLM Judge System"
        LJS1[llm_judge.py]
        LJS2[llm_judge_prompt]
        LJS3[OpenAI.chat.completions.create]
        LJS4[run_judge]
    end
    
    subgraph "Parallel Execution"
        PE1[utils.execute]
        PE2[ThreadPoolExecutor]
        PE3[retry]
        PE4[max_workers]
    end
    
    subgraph "Output Generation"
        OG1[llm_judge.jsonl]
        OG2[llm_judge_metric.txt]
        OG3[cal_llm_judge_metric]
    end
    
    ID1 --> LJS1
    ID2 --> LJS2
    ID3 --> LJS2
    ID4 --> LJS2
    
    LJS1 --> LJS4
    LJS2 --> LJS3
    LJS3 --> LJS4
    
    LJS4 --> PE1
    PE1 --> PE2
    PE1 --> PE3
    PE2 --> PE4
    
    PE1 --> OG1
    OG1 --> OG3
    OG3 --> OG2
```

**Sources:** [scripts/evaluation/llm_judge.py:1-142](), [scripts/evaluation/utils.py:1-54]()

## LLM Judge Implementation

The LLM judge system uses external language models to evaluate answer correctness through structured prompting. The implementation in `llm_judge.py` provides a robust framework for semantic evaluation that goes beyond exact string matching.

### Judge Prompt Structure

The evaluation uses a carefully crafted prompt template that instructs the judge model to assess semantic equivalence between predicted and ground truth answers:

```mermaid
graph LR
    subgraph "Prompt Components"
        PC1["llm_judge_prompt"]
        PC2["question"]
        PC3["gt_answer"]
        PC4["pred_answer"]
    end
    
    subgraph "Evaluation Criteria"
        EC1["Semantic Equivalence"]
        EC2["Multiple Ground Truth Support"]
        EC3["Rationale Generation"]
    end
    
    subgraph "Output Format"
        OF1["JSON Response"]
        OF2["rationale"]
        OF3["judgement"]
    end
    
    PC1 --> EC1
    PC2 --> PC1
    PC3 --> PC1
    PC4 --> PC1
    
    EC1 --> OF1
    EC2 --> OF1
    EC3 --> OF2
    
    OF1 --> OF2
    OF1 --> OF3
```

The prompt template at [scripts/evaluation/llm_judge.py:12-32]() defines specific criteria for evaluation:
- Semantic equivalence rather than exact matching
- Support for multiple ground truth answers
- Requirement for rationale explanation
- Structured JSON output format

### Judge Execution Pipeline

The `run_judge` function implements the core evaluation logic with robust error handling and retry mechanisms:

| Component | Function | Purpose |
|-----------|----------|---------|
| `run_judge` | [scripts/evaluation/llm_judge.py:64-90]() | Main evaluation function with prompt formatting |
| `@retry` decorator | [scripts/evaluation/utils.py:28-42]() | Fault tolerance with configurable retry logic |
| `client.chat.completions.create` | [scripts/evaluation/llm_judge.py:71-79]() | OpenAI API integration for judge model |
| Response validation | [scripts/evaluation/llm_judge.py:81-87]() | JSON parsing and structure validation |

**Sources:** [scripts/evaluation/llm_judge.py:53-95]()

## Parallel Execution Framework

The evaluation system implements efficient parallel processing to handle large-scale evaluation tasks. The `execute` function in `utils.py` provides a thread-based parallelization framework with progress tracking and error handling.

```mermaid
graph TB
    subgraph "Execution Control"
        EC1[execute]
        EC2[input_list_or_num_samples]
        EC3[max_workers]
        EC4[output_path]
    end
    
    subgraph "Thread Management"
        TM1[ThreadPoolExecutor]
        TM2[executor.submit]
        TM3[as_completed]
        TM4[tqdm]
    end
    
    subgraph "Error Handling"
        EH1[try_except]
        EH2[logger.info]
        EH3[continue]
    end
    
    subgraph "Output Processing"
        OP1[future.result]
        OP2[json.dumps]
        OP3[out.write]
        OP4[out.flush]
    end
    
    EC1 --> TM1
    EC2 --> TM2
    EC3 --> TM1
    EC4 --> OP3
    
    TM1 --> TM2
    TM2 --> TM3
    TM3 --> TM4
    
    TM3 --> EH1
    EH1 --> EH2
    EH2 --> EH3
    
    TM3 --> OP1
    OP1 --> OP2
    OP2 --> OP3
    OP3 --> OP4
```

The parallel execution framework supports both list-based and count-based task distribution, as implemented in [scripts/evaluation/utils.py:10-26](). Key features include:

- **Thread Pool Management**: Configurable worker threads via `max_workers` parameter
- **Progress Tracking**: Integration with `tqdm` for real-time progress monitoring  
- **Fault Tolerance**: Exception handling that logs errors but continues processing
- **Streaming Output**: Results written immediately with buffer flushing for real-time monitoring

**Sources:** [scripts/evaluation/utils.py:10-26]()

## Data Flow and Output Formats

The evaluation system processes structured data through a well-defined pipeline that transforms model predictions into evaluation metrics.

### Input Data Structure

The system expects input data in the format produced by FlashRAG evaluation runs:

| Field | Source | Purpose |
|-------|--------|---------|
| `question` | Dataset query | Question to be answered |
| `golden_answers` | Ground truth labels | List of acceptable answers |
| `output.pred` | Model prediction | Generated answer to evaluate |

### Output Data Structure

The evaluation produces two primary outputs:

**Detailed Results** (`llm_judge.jsonl`):
- Original input data plus `llm_judge` field containing rationale and judgement
- Line-by-line JSON format for streaming processing
- Preserves all input context for analysis

**Aggregate Metrics** (`llm_judge_metric.txt`):
- Calculated by `cal_llm_judge_metric` function at [scripts/evaluation/llm_judge.py:39-51]()
- Simple accuracy score: `num_correct / num_total`
- Human-readable text format for monitoring

```mermaid
graph LR
    subgraph "Input Processing"
        IP1[read_lines]
        IP2[intermediate_data.json]
        IP3[json.load]
    end
    
    subgraph "Evaluation Processing"  
        EP1[run_judge]
        EP2[execute]
        EP3[ThreadPoolExecutor]
    end
    
    subgraph "Output Generation"
        OG1[llm_judge.jsonl]
        OG2[cal_llm_judge_metric]
        OG3[llm_judge_metric.txt]
    end
    
    IP2 --> IP1
    IP1 --> IP3
    IP3 --> EP1
    
    EP1 --> EP2
    EP2 --> EP3
    EP3 --> OG1
    
    OG1 --> OG2
    OG2 --> OG3
```

**Sources:** [scripts/evaluation/llm_judge.py:34-37](), [scripts/evaluation/llm_judge.py:39-51](), [scripts/evaluation/llm_judge.py:134-136]()

## Configuration and Deployment

The evaluation system provides flexible configuration through command-line arguments that support different deployment scenarios:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--model_name` | `gpt-4o-mini` | Judge model specification |
| `--base_url` | `base-url-of-judge-llm` | API endpoint configuration |
| `--api_key` | `api-key-of-judge-llm` | Authentication credential |
| `--max_workers` | `10` | Parallelization control |
| `--log_path` | `llm_judge.log` | Logging configuration |

The system integrates with external LLM providers through the OpenAI API interface, enabling the use of various judge models including GPT-4, Claude, or locally hosted models that implement OpenAI-compatible APIs.

**Sources:** [scripts/evaluation/llm_judge.py:96-142]()

---

