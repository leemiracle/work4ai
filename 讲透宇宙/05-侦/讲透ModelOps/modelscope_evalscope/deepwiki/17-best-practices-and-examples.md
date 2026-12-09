<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 17 Best Practices and Examples · fetched 2026-11-28 -->

# Best Practices and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/best_practice/deepseek_r1_distill.md](docs/en/best_practice/deepseek_r1_distill.md)
- [docs/en/best_practice/eval_qwq.md](docs/en/best_practice/eval_qwq.md)
- [docs/en/best_practice/qwen3.md](docs/en/best_practice/qwen3.md)
- [docs/en/best_practice/qwen3_coder.md](docs/en/best_practice/qwen3_coder.md)
- [docs/en/best_practice/qwen3_omni.md](docs/en/best_practice/qwen3_omni.md)
- [docs/en/best_practice/qwen3_vl.md](docs/en/best_practice/qwen3_vl.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/third_party/bfcl_v3.md](docs/en/third_party/bfcl_v3.md)
- [docs/zh/best_practice/deepseek_r1_distill.md](docs/zh/best_practice/deepseek_r1_distill.md)
- [docs/zh/best_practice/eval_qwq.md](docs/zh/best_practice/eval_qwq.md)
- [docs/zh/best_practice/qwen3.md](docs/zh/best_practice/qwen3.md)
- [docs/zh/best_practice/qwen3_omni.md](docs/zh/best_practice/qwen3_omni.md)
- [docs/zh/best_practice/qwen3_vl.md](docs/zh/best_practice/qwen3_vl.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/third_party/bfcl_v3.md](docs/zh/third_party/bfcl_v3.md)
- [examples/example_deepseek_distill_collection.py](examples/example_deepseek_distill_collection.py)
- [examples/example_qwen3_collection.py](examples/example_qwen3_collection.py)

</details>



This page provides recommended patterns, common workflows, and practical examples for using EvalScope effectively. It covers general best practices that apply across different evaluation scenarios, from basic model evaluation to advanced multi-model comparisons and specialized reasoning metrics.

For specific model evaluation examples (Qwen, LLaMA, DeepSeek families), see [Evaluating Specific Models](#17.1). For performance optimization techniques, see [Performance Optimization](#17.2). For Swift framework integration, see [Swift Integration](#17.3).

## Overview of Evaluation Workflow

The standard evaluation workflow in EvalScope follows these stages, bridging the gap between high-level intent and the underlying code entities like `TaskConfig` and `run_task`.

### Workflow Diagram: Intent to Code Execution

```mermaid
graph TB
    subgraph "Stage 1: Setup & Performance"
        Install["pip install 'evalscope[app,perf]'"]
        Deploy["vllm serve / lmdeploy serve"]
        PerfTest["evalscope perf<br/>(Stress Testing)"]
    end
    
    subgraph "Stage 2: Dataset Preparation"
        CheckDataset{"Dataset Type?"}
        SelectBuiltin["Built-in Benchmarks<br/>(math_500, ceval, etc.)"]
        CreateCollection["evalscope.collections.CollectionSchema<br/>(Weighted Mixing)"]
        PrepareLocal["Local JSONL/CSV Files"]
    end
    
    subgraph "Stage 3: Configuration (Code Space)"
        TaskCfg["evalscope.TaskConfig"]
        ModelArgs["model + api_url + api_key"]
        GenConfig["generation_config<br/>(temperature, max_tokens)"]
        DatasetArgs["dataset_args<br/>(filters, few_shot_num)"]
    end
    
    subgraph "Stage 4: Execution & Analysis"
        RunTask["evalscope.run_task(task_cfg)"]
        Viz["evalscope service<br/>(Web Dashboard)"]
        ThinkEval["ThinkEval / ThinkBench<br/>(Reasoning Efficiency)"]
    end
    
    Install --> Deploy
    Deploy --> PerfTest
    PerfTest --> CheckDataset
    
    CheckDataset -->|"Built-in"| SelectBuiltin
    CheckDataset -->|"Custom Mix"| CreateCollection
    CheckDataset -->|"Local"| PrepareLocal
    
    SelectBuiltin --> TaskCfg
    CreateCollection --> TaskCfg
    PrepareLocal --> TaskCfg
    
    TaskCfg --> ModelArgs
    TaskCfg --> GenConfig
    TaskCfg --> DatasetArgs
    
    DatasetArgs --> RunTask
    RunTask --> Viz
    Viz --> ThinkEval
```

**Sources**: [docs/en/best_practice/qwen3.md:5-118](), [docs/en/best_practice/eval_qwq.md:11-148](), [docs/zh/best_practice/deepseek_r1_distill.md:13-54]()

## General Configuration Patterns

### Central Configuration: TaskConfig

The `TaskConfig` class is the primary interface for defining evaluation parameters. It encapsulates model access, dataset selection, and generation parameters.

| Configuration Field | Description | Example Usage |
|:---|:---|:---|
| `model` | Identifier for the model being evaluated. | `'Qwen/QwQ-32B'` [docs/en/best_practice/eval_qwq.md:46-46]() |
| `api_url` | Endpoint for OpenAI-compatible services. | `'http://127.0.0.1:8801/v1'` [docs/en/best_practice/qwen3.md:160-160]() |
| `eval_type` | Backend type (API or Local). | `EvalType.OPENAI_API` [examples/example_qwen3_collection.py:38-38]() |
| `datasets` | List of benchmark names or collection IDs. | `['math_500', 'live_code_bench']` [docs/en/best_practice/eval_qwq.md:48-48]() |
| `dataset_args` | Dictionary for per-dataset logic (filters, shots). | `{'math_500': {'few_shot_num': 0}}` [docs/en/best_practice/eval_qwq.md:49-49]() |
| `generation_config` | Model sampling parameters. | `{'temperature': 0.6, 'max_tokens': 30000}` [docs/en/best_practice/qwen3.md:172-178]() |

### Model Access Patterns

EvalScope supports diverse model backends, allowing users to switch between local development and cloud-scale evaluation.

```mermaid
graph LR
    subgraph "Inference Backend"
        VLLM["vLLM / lmdeploy<br/>(Local Service)"]
        MS_API["ModelScope API<br/>(Cloud Service)"]
        Transformers["Transformers<br/>(Direct Loading)"]
    end

    subgraph "EvalScope Interface"
        TC["TaskConfig(eval_type='openai_api')"]
        Perf["evalscope perf"]
    end

    VLLM --> TC
    MS_API --> TC
    VLLM --> Perf
    MS_API --> Perf
```

*   **Local High-Concurrency**: Use `vLLM` or `lmdeploy` to serve models locally. This is recommended for R1-style models with long reasoning chains to handle concurrent requests efficiently [docs/en/best_practice/eval_qwq.md:23-29](), [docs/zh/best_practice/deepseek_r1_distill.md:23-37]().
*   **Cloud Inference**: Access models via ModelScope API using `api_url="https://api-inference.modelscope.cn/v1/"` [docs/en/best_practice/qwen3.md:28-31]().

**Sources**: [docs/en/best_practice/qwen3.md:28-31](), [docs/en/best_practice/eval_qwq.md:23-29](), [docs/zh/best_practice/deepseek_r1_distill.md:23-37]()

## Dataset Preparation Strategies

### Using Data Collections
A best practice for comprehensive evaluation is to mix multiple benchmarks using `CollectionSchema`. This allows for weighted sampling across different capability domains (Math, Code, Knowledge).

```python
from evalscope.collections import CollectionSchema, DatasetInfo, WeightedSampler

# Define a weighted mix of benchmarks
schema = CollectionSchema(name='Qwen3-Mix', datasets=[
    CollectionSchema(name='English', datasets=[
        DatasetInfo(name='mmlu_pro', weight=1, args={'few_shot_num': 0}),
        DatasetInfo(name='ifeval', weight=1, args={'few_shot_num': 0}),
    ]),
    CollectionSchema(name='Math', datasets=[
        DatasetInfo(name='math_500', weight=1, args={'few_shot_num': 0}),
    ])
])

# Sample and save locally for evaluation
mixed_data = WeightedSampler(schema).sample(1000)
dump_jsonl_data(mixed_data, 'outputs/qwen3_test.jsonl')
```

**Sources**: [docs/en/best_practice/qwen3.md:121-150](), [examples/example_qwen3_collection.py:6-30]()

## Specialized Evaluation Best Practices

### 1. Performance and Stress Testing
Before running capability benchmarks, use `evalscope perf` to determine the optimal concurrency (`--parallel`) for your hardware. This ensures that the evaluation completes in a reasonable timeframe [docs/en/best_practice/qwen3.md:58-68](), [docs/zh/best_practice/deepseek_r1_distill.md:44-54]().

### 2. Handling Reasoning Models (R1/QwQ)
When evaluating models with Long Chain-of-Thought (CoT), use the following patterns:
*   **Filter Thinking Tags**: Use `dataset_args` with `filters: {'remove_until': '</think>'}` to extract the final answer from the reasoning content for metric calculation [docs/en/best_practice/eval_qwq.md:120-120](), [examples/example_qwen3_collection.py:45-45]().
*   **High Max Tokens**: Set `max_tokens` to a high value (e.g., 30,000) in `generation_config` to prevent truncation of the CoT [docs/en/best_practice/qwen3.md:173-173](), [docs/en/best_practice/eval_qwq.md:52-52]().

### 3. Thinking Efficiency (ThinkEval)
Evaluate the "quality-to-length" ratio of reasoning models. Key metrics include **Token Efficiency** (first correct token vs total tokens) and **Thought Num** (frequency of sub-thought reconsiderations) [docs/en/best_practice/eval_qwq.md:149-166](), [docs/zh/best_practice/eval_qwq.md:157-166]().

**Sources**: [docs/en/best_practice/eval_qwq.md:114-122](), [docs/en/best_practice/qwen3.md:172-182](), [docs/zh/best_practice/eval_qwq.md:168-194]()

---

## Child Pages

- [Evaluating Specific Models](#17.1) — Configuration examples for Qwen, LLaMA, DeepSeek, and QwQ model families.
- [Performance Optimization](#17.2) — Advanced techniques for caching, batch sizing, and API rate limit management.
- [Swift Integration](#17.3) — Using EvalScope with the Swift deployment framework for seamless inference and evaluation.

---

