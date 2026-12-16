<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 5 Evaluation Features · fetched 2026-11-19 -->

# Evaluation Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/interface.md](docs/interface.md)
- [docs/model_guide.md](docs/model_guide.md)
- [docs/new_task_guide.md](docs/new_task_guide.md)
- [docs/task_guide.md](docs/task_guide.md)
- [examples/visualize-zeno.ipynb](examples/visualize-zeno.ipynb)
- [lm_eval/__main__.py](lm_eval/__main__.py)
- [lm_eval/api/__init__.py](lm_eval/api/__init__.py)
- [lm_eval/api/metrics.py](lm_eval/api/metrics.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



This page documents advanced evaluation capabilities that extend beyond the basic model-task-metric evaluation flow. These features enable sophisticated evaluation scenarios including few-shot learning, chat-based prompting, response post-processing, statistical analysis, performance optimization through caching, and distributed evaluation across multiple GPUs.

For basic evaluation flow, see [Core Architecture](#2). For task configuration syntax, see [Task Configuration](#3). For model backend details, see [Model Backends](#4). For result output and logging, see [Results and Logging](#6).

---

## Overview of Evaluation Features

The evaluation harness provides six major feature categories that enhance evaluation capabilities:

| Feature Category | Primary Purpose | Key Components | Child Page Link |
|-----------------|----------------|----------------|-----------------|
| **Few-Shot Sampling** | Select exemplars for in-context learning | `ContextSampler`, `FirstNSampler`, `fewshot_config` | [Few-Shot Sampling](#5.1) |
| **Chat Templates** | Format prompts for instruction-tuned models | `apply_chat_template`, `Message`, `fewshot_as_multiturn` | [Chat Templates and Multi-turn Prompts](#5.2) |
| **Response Filtering** | Post-process model outputs | `Filter` base class, `FilterEnsemble`, built-in filters | [Response Filtering](#5.3) |
| **Metrics & Aggregation** | Compute scores with statistical measures | `register_metric`, `register_aggregation`, `bootstrap_iters` | [Metrics and Aggregation](#5.4) |
| **Caching** | Cache requests and responses for efficiency | `CachingLM`, `cache_hook`, SQLite backend | [Caching System](#5.5) |
| **Distributed Evaluation** | Split workload across GPUs/nodes | `rank`, `world_size`, rank-based document splitting | [Distributed and Multi-GPU Evaluation](#5.6) |

These features are configured through the `simple_evaluate()` and `evaluate()` functions in [lm_eval/evaluator.py:55-160]() and task YAML configurations.

Sources: [lm_eval/evaluator.py:55-160](), [lm_eval/api/task.py:51-56]()

---

## 5.1 Few-Shot Sampling

Few-shot sampling selects exemplar documents from a training or validation set to provide in-context learning examples. The framework supports multiple sampling strategies through the `ContextSampler` abstraction. For detailed implementation, configuration options, and custom samplers, see [Few-Shot Sampling](#5.1).

### Sampler Architecture

```mermaid
graph TB
    subgraph "Natural Language Space: Task Configuration"
        ConfigInput["Task YAML fewshot_config"] --> NumFewshot["num_fewshot: int"]
        ConfigInput --> SamplerChoice["sampler: default | first_n"]
    end

    subgraph "Code Entity Space: Sampler Classes"
        ContextSampler["ContextSampler<br/>(lm_eval.api.samplers)"]
        FirstNSampler["FirstNSampler<br/>(lm_eval.api.samplers)"]
        
        ContextSampler --> FirstNSampler
    end
    
    subgraph "Execution & Randomness"
        TaskDocs["training_docs() / validation_docs()<br/>lm_eval.api.task.Task"] --> SamplerInstance["sampler.sample(n, eval_doc)"]
        FewshotSeed["fewshot_random_seed: int"] --> TaskRnd["task.fewshot_rnd<br/>(random.Random)"]
    end

    NumFewshot --> SamplerInstance
    SamplerChoice --> ContextSampler
    TaskRnd --> SamplerInstance
```

**Diagram: Bridging user few-shot configuration to sampler classes and execution flow**
Sources: [lm_eval/api/task.py:121-123]()

---

## 5.2 Chat Templates and Multi-turn Prompts

Chat templates format prompts for instruction-tuned models that expect conversation-style inputs. The framework supports both single-turn and multi-turn few-shot formatting via the `Message` dataclass [lm_eval/api/utils.py:35-41](). For details on chat template integration, message sequencing, and custom formatting, see [Chat Templates and Multi-turn Prompts](#5.2).

### Message Structure and Flow

```mermaid
graph TB
    subgraph "Natural Language Space: Conversational Prompts"
        UserPrompt["System & User Instructions"] --> ChatTurn["Multi-turn Conversation"]
    end

    subgraph "Code Entity Space: Data Structures & Methods"
        Msg["Message<br/>(lm_eval.api.utils)"] --> Role["role: 'system' | 'user' | 'assistant'"]
        Msg --> Content["content: str"]
        
        ChatHistory["List[Message]"] --> ApplyTemplate["apply_chat_template()<br/>lm_eval.models"]
    end

    ChatTurn --> ChatHistory
    ApplyTemplate --> FewshotTurn["fewshot_as_multiturn: bool"]
```

**Diagram: Bridging conversational prompt specification to Message classes and chat template application**
Sources: [lm_eval/evaluator.py:74-76](), [lm_eval/api/utils.py:35-41]()

---

## 5.3 Response Filtering

Response filtering post-processes model outputs before metric calculation, allowing extraction of answers from free-form generation. For details on built-in filters, custom filter implementation, and composition via `FilterEnsemble`, see [Response Filtering](#5.3).

* **`Filter`**: Abstract base class for all filter implementations.
* **`FilterEnsemble`**: Coordinates sequential execution of multiple filters on model outputs [lm_eval/api/task.py:44]().
* **Built-in Filters**: Includes regex extraction, token stripping, and `take_first`.

Sources: [lm_eval/api/task.py:44](), [lm_eval/api/registry.py:78-79]()

---

## 5.4 Metrics and Aggregation

The metrics system computes per-sample scores and aggregates them into task-level statistics. It provides a registry-based architecture for extensibility and built-in statistical measures including bootstrap confidence intervals via `bootstrap_iters` [lm_eval/evaluator.py:69](). For custom metric registration and aggregation functions, see [Metrics and Aggregation](#5.4).

* **`metric_registry`**: Stores functions that calculate per-instance scores [lm_eval/api/registry.py:65]().
* **`aggregation_registry`**: Stores functions like `mean`, `median`, and `perplexity` [lm_eval/api/metrics.py:22-61]().
* **`higher_is_better_registry`**: Tracks metric polarity for evaluation tables [lm_eval/api/registry.py:67]().

Sources: [lm_eval/api/metrics.py:22-191](), [lm_eval/api/registry.py:65-89](), [lm_eval/evaluator.py:69]()

---

## 5.5 Caching System

The caching system avoids redundant model inference by storing request-response pairs in a SQLite database. For instructions on cache management, clearing, and backend configuration, see [Caching System](#5.5).

* **`CachingLM`**: Wrapper class intercepting model calls for cache lookups.
* **`cache_hook`**: Interface managing state between model execution and storage.
* **SQLite Backend**: Persistent store enabled via `use_cache` [lm_eval/evaluator.py:105-106]().

Sources: [lm_eval/evaluator.py:63-66](), [lm_eval/evaluator.py:105-112](), [lm_eval/caching/cache.py:16]()

---

## 5.6 Distributed and Multi-GPU Evaluation

The distributed evaluation system splits evaluation workloads across multiple GPUs or nodes using rank-based document splitting and result gathering. For details on `accelerate` integration and synchronization, see [Distributed and Multi-GPU Evaluation](#5.6).

1. **Document Splitting**: Tasks partition their `Instance` list based on the process `rank` and `world_size`.
2. **Result Gathering**: Results are aggregated across all ranks to rank 0 for final reporting [lm_eval/evaluator.py:159-160]().
3. **Accelerate Integration**: Seamless support for multi-node PyTorch runner environments.

Sources: [lm_eval/evaluator.py:159-160](), [lm_eval/utils.py:239-240]()

---

