<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 12 Custom Evaluation · fetched 2026-11-28 -->

# Custom Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [custom_eval/text/mcq/example_dev.jsonl](custom_eval/text/mcq/example_dev.jsonl)
- [custom_eval/text/mcq/example_val.jsonl](custom_eval/text/mcq/example_val.jsonl)
- [custom_eval/text/qa/example.jsonl](custom_eval/text/qa/example.jsonl)
- [docs/en/advanced_guides/add_benchmark.md](docs/en/advanced_guides/add_benchmark.md)
- [docs/en/advanced_guides/custom_dataset/llm.md](docs/en/advanced_guides/custom_dataset/llm.md)
- [docs/en/advanced_guides/custom_model.md](docs/en/advanced_guides/custom_model.md)
- [docs/zh/advanced_guides/add_benchmark.md](docs/zh/advanced_guides/add_benchmark.md)
- [docs/zh/advanced_guides/custom_dataset/llm.md](docs/zh/advanced_guides/custom_dataset/llm.md)
- [docs/zh/advanced_guides/custom_model.md](docs/zh/advanced_guides/custom_model.md)
- [evalscope/benchmarks/general_mcq/general_mcq_adapter.py](evalscope/benchmarks/general_mcq/general_mcq_adapter.py)
- [evalscope/benchmarks/general_qa/general_qa_adapter.py](evalscope/benchmarks/general_qa/general_qa_adapter.py)
- [evalscope/benchmarks/ifeval/ifeval_adapter.py](evalscope/benchmarks/ifeval/ifeval_adapter.py)
- [evalscope/benchmarks/ifeval/instructions.py](evalscope/benchmarks/ifeval/instructions.py)
- [examples/custom/custom_eval_model.py](examples/custom/custom_eval_model.py)

</details>



## Overview

EvalScope provides a robust extensibility framework for custom evaluation, allowing users to move beyond the 70+ built-in benchmarks. The system supports four primary mechanisms for extension:

1.  **Custom Datasets**: Evaluate models on proprietary data using standardized formats (MCQ, QA, FC) and pre-built adapters like `general_mcq`, `general_qa`, and `general_fc`. [docs/en/advanced_guides/custom_dataset/llm.md:3-7]()
2.  **Custom Benchmark Adapters**: Implement specialized evaluation logic by extending the `DataAdapter` or `MultiChoiceAdapter` classes. [docs/en/advanced_guides/add_benchmark.md:225-235]()
3.  **Custom Metrics**: Register domain-specific scoring functions and aggregation strategies into the global registry. [docs/en/advanced_guides/add_benchmark.md:46-52]()
4.  **Custom Models**: Implement the `ModelAPI` interface to evaluate models that do not follow standard API protocols or require custom inference logic. [docs/en/advanced_guides/custom_model.md:13-16]()

This page provides a high-level overview of these mechanisms. For implementation details, see:
*   **[Custom Datasets](#12.1)** — Local file formats (JSONL/CSV), multimodal datasets, and collection indices.
*   **[Custom Benchmark Adapters](#12.2)** — Extending `DataAdapter` and implementing `record_to_sample`.
*   **[Custom Metrics](#12.3)** — Metric registration and batch scoring optimization.
*   **[Evaluation Collections and Indices](#12.4)** — Building weighted multi-dataset evaluation indices.

---

## Extensibility Architecture

The architecture bridges "Natural Language Space" (user data and prompts) to "Code Entity Space" (adapters, models, and metrics) through a pipeline of standardized objects.

### Data Flow and Code Entities

The following diagram illustrates how raw data is transformed through code entities within the `DataAdapter` pipeline.

**Pipeline: From Record to Report**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Record["Raw Data Record<br/>(Dict from JSONL/CSV)"]
    end

    subgraph "Code Entity Space: DataAdapter"
        direction TB
        Adapter["DataAdapter Implementation<br/>(e.g. GeneralQAAdapter)"]
        SampleObj["Sample Object<br/>(evalscope.api.dataset.Sample)"]
        TaskStateObj["TaskState Object<br/>(evalscope.api.evaluator.TaskState)"]
        ScoreObj["Score Object<br/>(evalscope.api.metric.Score)"]
    end

    subgraph "Registry & Execution"
        Reg["@register_benchmark"]
        Eval["DefaultEvaluator"]
    end

    Record -- "record_to_sample()" --> SampleObj
    SampleObj -- "run_inference()" --> TaskStateObj
    TaskStateObj -- "match_score()" --> ScoreObj
    ScoreObj -- "aggregate_scores()" --> Report["Final Report"]
    
    Adapter -.-> Reg
    Reg -.-> Eval
```

**Sources:** [docs/en/advanced_guides/add_benchmark.md:21-62](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:58-119](), [CONTRIBUTING.md:121-129]()

### Model Integration Architecture

Custom models are integrated by implementing the `ModelAPI` abstract base class and registering it via `register_model_api`.

**Bridge: Model Interface to Registry**

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Messages<br/>(ChatMessage list)"]
    end

    subgraph "Code Entity Space"
        direction TB
        Base["ModelAPI (ABC)"]
        Impl["CustomModel (Implementation)"]
        Reg["@register_model_api"]
        TC["TaskConfig"]
    end

    UserPrompt --> Impl
    Impl -- "generate()" --> Output["ModelOutput"]
    Base <|-- Impl
    Impl -- "Decorated by" --> Reg
    Reg -- "Referenced by" --> TC
```

**Sources:** [docs/en/advanced_guides/custom_model.md:15-50](), [docs/en/advanced_guides/custom_model.md:105-109](), [evalscope/api/model/model.py:1-50]()

---

## Pre-Built Adapters for Custom Data

EvalScope includes pre-built adapters designed to handle common data formats without requiring new Python code. These adapters allow users to specify a `local_path` to their data files in the `TaskConfig`. [docs/en/advanced_guides/custom_dataset/llm.md:70-73]()

### Standard LLM Formats
*   **General-MCQ (`general_mcq`)**: Supports multiple-choice questions with 2-10 options (A-J). It handles both single-answer and multiple-correct answer modes via `extra_params.multiple_correct`. [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:15-71]()
*   **General-QA (`general_qa`)**: Handles reference-based (ROUGE/BLEU) and reference-free (LLM Judge) question-answering. [evalscope/benchmarks/general_qa/general_qa_adapter.py:18-57]()
*   **General-FC (`general_fc`)**: Supports function calling evaluation with tool definitions. [docs/en/advanced_guides/custom_dataset/llm.md:3-7]()

**Example: Running a Custom MCQ Task**
```python
from evalscope import TaskConfig, run_task

task_cfg = TaskConfig(
    model='Qwen/Qwen2-0.5B-Instruct',
    datasets=['general_mcq'],
    dataset_args={
        'general_mcq': {
            "local_path": "custom_eval/text/mcq",
            "subset_list": ["example"]
        }
    },
)
run_task(task_cfg=task_cfg)
```
**Sources:** [docs/en/advanced_guides/custom_dataset/llm.md:61-78](), [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:15-71]()

---

## Custom Benchmark Adapters

When data doesn't fit standard formats, you can implement a custom `DataAdapter`. This requires defining how a raw data row maps to a model input.

### The DataAdapter Contract
To implement a custom benchmark, you typically override these key methods:

1.  **`record_to_sample(record)`**: Converts a dictionary from your dataset into a `Sample` object. [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:94-116]()
2.  **`extract_answer(prediction, task_state)`**: Cleans model output to find the final answer. [docs/en/advanced_guides/add_benchmark.md:186-190]()
3.  **`match_score(...)`**: Defines the logic for comparing the model's answer to the reference and calculating metrics like `BLEU` or `Rouge`. [evalscope/benchmarks/general_qa/general_qa_adapter.py:91-119]()

### Custom Adapter Logic

```mermaid
graph LR
    subgraph "Input Handling"
        RTS["record_to_sample()"]
        STF["sample_to_fewshot()"]
    end
    
    subgraph "Output Processing"
        EA["extract_answer()"]
        MS["match_score()"]
    end
    
    RTS --> STF
    STF --> Inference["Model Inference"]
    Inference --> EA
    EA --> MS
```

**Sources:** [docs/en/advanced_guides/add_benchmark.md:25-62](), [evalscope/api/benchmark/benchmark.py:24-108](), [evalscope/benchmarks/ifeval/ifeval_adapter.py:89-116]()

---

## Custom Metrics

Metrics in EvalScope are pluggable. You can register a new metric function and then reference it by name in your `TaskConfig` or `BenchmarkMeta`. [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:15-16]()

*   **Registration**: Use the `@register_metric` decorator to add a function to the global registry. [docs/en/advanced_guides/add_benchmark.md:46-52]()
*   **Metric Integration**: Adapters use the `match_score` method to invoke these metrics. For example, `GeneralQAAdapter` explicitly calls `compute_rouge_score_one_sample_zh`. [evalscope/benchmarks/general_qa/general_qa_adapter.py:106-113]()

**Sources:** [docs/en/advanced_guides/add_benchmark.md:46-52](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:91-119]()

---

## Child Pages

For detailed technical guides on each extension point, please refer to the following sub-pages:

*   **[Custom Datasets](#12.1)**: Deep dive into JSONL/CSV formats for MCQ, QA, and multimodal VQA/VMCQ.
*   **[Custom Benchmark Adapters](#12.2)**: Step-by-step guide to implementing and registering a new `DataAdapter`.
*   **[Custom Metrics](#12.3)**: How to implement scoring functions and custom aggregation logic.
*   **[Evaluation Collections and Indices](#12.4)**: Guide to using `CollectionSchema` for weighted multi-dataset evaluation.

---

