<!-- source: DeepWiki mcp.deepwiki.com · repo EleutherAI/lm-evaluation-harness · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/README.md](docs/README.md)
- [docs/interface.md](docs/interface.md)
- [docs/model_guide.md](docs/model_guide.md)
- [docs/new_task_guide.md](docs/new_task_guide.md)
- [docs/plugins.md](docs/plugins.md)
- [docs/task_guide.md](docs/task_guide.md)
- [examples/visualize-zeno.ipynb](examples/visualize-zeno.ipynb)
- [lm_eval/__main__.py](lm_eval/__main__.py)
- [lm_eval/_cli/run.py](lm_eval/_cli/run.py)
- [lm_eval/_cli/utils.py](lm_eval/_cli/utils.py)
- [lm_eval/api/__init__.py](lm_eval/api/__init__.py)
- [lm_eval/api/metrics.py](lm_eval/api/metrics.py)
- [lm_eval/api/model.py](lm_eval/api/model.py)
- [lm_eval/api/registry.py](lm_eval/api/registry.py)
- [lm_eval/api/samplers.py](lm_eval/api/samplers.py)
- [lm_eval/api/task.py](lm_eval/api/task.py)
- [lm_eval/api/utils.py](lm_eval/api/utils.py)
- [lm_eval/config/__init__.py](lm_eval/config/__init__.py)
- [lm_eval/config/evaluate_config.py](lm_eval/config/evaluate_config.py)
- [lm_eval/evaluator.py](lm_eval/evaluator.py)
- [lm_eval/evaluator_utils.py](lm_eval/evaluator_utils.py)
- [lm_eval/filters/__init__.py](lm_eval/filters/__init__.py)
- [lm_eval/filters/decontamination.py](lm_eval/filters/decontamination.py)
- [lm_eval/filters/extraction.py](lm_eval/filters/extraction.py)
- [lm_eval/filters/selection.py](lm_eval/filters/selection.py)
- [lm_eval/filters/transformation.py](lm_eval/filters/transformation.py)
- [lm_eval/loggers/__init__.py](lm_eval/loggers/__init__.py)
- [lm_eval/loggers/evaluation_tracker.py](lm_eval/loggers/evaluation_tracker.py)
- [lm_eval/loggers/trackio_logger.py](lm_eval/loggers/trackio_logger.py)
- [lm_eval/loggers/wandb_logger.py](lm_eval/loggers/wandb_logger.py)
- [lm_eval/models/hf_audiolm.py](lm_eval/models/hf_audiolm.py)
- [lm_eval/models/hf_vlms.py](lm_eval/models/hf_vlms.py)
- [lm_eval/models/huggingface.py](lm_eval/models/huggingface.py)
- [lm_eval/models/mamba_lm.py](lm_eval/models/mamba_lm.py)
- [lm_eval/models/mistral3.py](lm_eval/models/mistral3.py)
- [lm_eval/models/nemo_lm.py](lm_eval/models/nemo_lm.py)
- [lm_eval/models/neuron_optimum.py](lm_eval/models/neuron_optimum.py)
- [lm_eval/models/optimum_ipex.py](lm_eval/models/optimum_ipex.py)
- [lm_eval/models/optimum_lm.py](lm_eval/models/optimum_lm.py)
- [lm_eval/models/utils.py](lm_eval/models/utils.py)
- [lm_eval/models/utils_hf.py](lm_eval/models/utils_hf.py)
- [lm_eval/models/vllm_causallms.py](lm_eval/models/vllm_causallms.py)
- [lm_eval/models/vllm_vlms.py](lm_eval/models/vllm_vlms.py)
- [lm_eval/tasks/__init__.py](lm_eval/tasks/__init__.py)
- [lm_eval/tasks/afrobench/masakhaner/README.md](lm_eval/tasks/afrobench/masakhaner/README.md)
- [lm_eval/tasks/afrobench/masakhaner/prompt_1/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_1/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_2/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_2/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_3/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_3/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_4/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_4/masakhaner)
- [lm_eval/tasks/afrobench/masakhaner/prompt_5/masakhaner](lm_eval/tasks/afrobench/masakhaner/prompt_5/masakhaner)
- [lm_eval/tasks/arc/arc_challenge_chat.yaml](lm_eval/tasks/arc/arc_challenge_chat.yaml)
- [lm_eval/tasks/arithmetic/README.md](lm_eval/tasks/arithmetic/README.md)
- [lm_eval/tasks/bbh/cot_zeroshot/utils.py](lm_eval/tasks/bbh/cot_zeroshot/utils.py)
- [lm_eval/tasks/bbh/zeroshot/utils.py](lm_eval/tasks/bbh/zeroshot/utils.py)
- [lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml](lm_eval/tasks/llama3/instruct/mmlu/_continuation_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_default_template_yaml)
- [lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml](lm_eval/tasks/llama3/instruct/mmlu_pro/_mmlu_pro.yaml)
- [lm_eval/tasks/mmlu/flan_cot_zeroshot/utils.py](lm_eval/tasks/mmlu/flan_cot_zeroshot/utils.py)
- [lm_eval/tasks/mmlu/flan_n_shot/generative/utils.py](lm_eval/tasks/mmlu/flan_n_shot/generative/utils.py)
- [lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py](lm_eval/tasks/mmlu_prox/mmlu_prox_lite_config_generator.py)
- [lm_eval/utils.py](lm_eval/utils.py)
- [scripts/model_comparator.py](scripts/model_comparator.py)
- [scripts/zeno_visualize.py](scripts/zeno_visualize.py)
- [tests/models/test_bos_handling.py](tests/models/test_bos_handling.py)
- [tests/models/test_max_length.py](tests/models/test_max_length.py)
- [tests/models/test_openvino.py](tests/models/test_openvino.py)
- [tests/models/test_vllm_context_length.py](tests/models/test_vllm_context_length.py)
- [tests/scripts/test_zeno_visualize.py](tests/scripts/test_zeno_visualize.py)
- [tests/test_bbh_filters.py](tests/test_bbh_filters.py)
- [tests/test_cli_subcommands.py](tests/test_cli_subcommands.py)
- [tests/test_cli_utils.py](tests/test_cli_utils.py)
- [tests/test_evaluator_utils.py](tests/test_evaluator_utils.py)
- [tests/test_filters.py](tests/test_filters.py)
- [tests/test_metrics.py](tests/test_metrics.py)
- [tests/test_plugins.py](tests/test_plugins.py)
- [tests/test_prompt.py](tests/test_prompt.py)
- [tests/test_registry.py](tests/test_registry.py)
- [tests/test_samplers.py](tests/test_samplers.py)
- [tests/test_utils.py](tests/test_utils.py)

</details>



## Purpose and Scope
This glossary defines codebase-specific terms, jargon, and domain concepts used within the `lm-evaluation-harness`. It serves as a technical reference for onboarding engineers to understand the implementation details, class hierarchies, and data flows of the framework.

Sources: [lm_eval/evaluator.py:1-87](), [lm_eval/api/task.py:1-63]()

---

## Core Concepts & Data Structures

### Instance
An `Instance` is the fundamental unit of work in the evaluation pipeline. It represents a single request to a language model, containing the input prompt, metadata about the source document, and placeholders for the model's response.
*   **Code Pointer:** Defined in `[lm_eval/api/instance.py:10-38]()`.
*   **Role:** Created by a `Task` via `construct_requests`, passed to the `LM` backend for execution, and subsequently processed by `FilterEnsemble` and metrics.

### OutputType
A string-based categorization that defines the interface between a `Task` and an `LM`. It dictates how the model should process a request and what format the return value will take.
*   **Variants:**
    *   `loglikelihood`: Returns the log-probability of a specific target string given a context [lm_eval/api/task.py:52-52]().
    *   `multiple_choice`: A specialized subset of loglikelihood for picking the most likely option from discrete choices [lm_eval/api/task.py:53-53]().
    *   `loglikelihood_rolling`: Calculates the log-probability of a string by sliding a window, primarily used for calculating perplexity [lm_eval/api/task.py:54-54]().
    *   `generate_until`: Free-form text generation until a specified stop sequence is met [lm_eval/api/task.py:55-55]().
*   **Code Pointer:** `[lm_eval/api/task.py:51-56]()`.

### Registry System
A plugin architecture that allows for lazy loading and decoupled discovery of models, tasks, metrics, and filters.
*   **Mechanism:** Uses global dictionaries and decorators (e.g., `@register_model`, `@register_metric`) to map string aliases to class or function implementations.
*   **Code Pointer:** `[lm_eval/api/registry.py:1-50]()`.

### EvaluatorConfig
Configuration container managing execution parameters for evaluation runs, handling argument precedence across CLI flags, Python API parameters, and config files.
*   **Code Pointer:** `[lm_eval/config/evaluate_config.py:1-50]()`.

Sources: [lm_eval/api/instance.py:10-38](), [lm_eval/api/task.py:51-56](), [lm_eval/api/registry.py:1-50]()

---

## Task & Configuration

### ConfigurableTask
A task implementation driven primarily by a YAML configuration file rather than hardcoded Python logic. It inherits from the base `Task` class and uses `TaskConfig` to define dataset splits, prompts, and evaluation metrics.
*   **Code Pointer:** `[lm_eval/api/task.py:64-118]()`.

### doc_to_text / doc_to_target / doc_to_choice
Configuration fields (supporting Jinja2 templates, raw strings, or Python callables) that map a raw dataset document to evaluation components:
*   `doc_to_text`: Converts a document into the input prompt for the model [docs/task_guide.md:39-41]().
*   `doc_to_target`: Extracts the expected ground-truth target string or choice index [docs/task_guide.md:39-41]().
*   `doc_to_choice`: Extracts a list of string options for multiple-choice tasks [docs/task_guide.md:39-41]().
*   **Code Pointer:** `[docs/task_guide.md:35-45]()`.

### ContextSampler
Logic responsible for selecting and formatting few-shot examples from a dataset to be prepended to the evaluation prompt.
*   **Variants:** `FirstNSampler` (takes the first $N$ documents) and `ContextSampler` (random sampling).
*   **Code Pointer:** `[lm_eval/api/samplers.py:17-107]()`.

### Delimiters (`target_delimiter` / `fewshot_delimiter`)
*   `target_delimiter`: String inserted between the prompt context and the target output for the evaluated datapoint [docs/task_guide.md:42-43]().
*   `fewshot_delimiter`: String inserted between individual few-shot examples in the context [docs/task_guide.md:42-43]().
*   **Code Pointer:** `[lm_eval/api/utils.py:37-41]()`.

### TaskManager
The central registry and discovery engine for evaluation tasks, responsible for scanning directories, resolving task inheritance, and instantiating task objects.
*   **Code Pointer:** `[lm_eval/tasks/manager.py:1-50]()`.

### GroupConfig
Configuration schema used to group multiple related tasks together, enabling shared parameters, tags, and hierarchical metric aggregation.
*   **Code Pointer:** `[lm_eval/api/group.py:1-40]()`.

Sources: [lm_eval/api/task.py:64-118](), [docs/task_guide.md:35-45](), [lm_eval/api/samplers.py:17-107](), [lm_eval/tasks/manager.py:1-50]()

---

## Model Interfaces & Execution

### TemplateLM
An abstract base class that provides a standardized interface for all model backends (HFLM, vLLM, APIs). It abstracts tokenization, batching logic, and execution wrappers.
*   **Code Pointer:** `[lm_eval/api/model.py:25-150]()`.

### CachingLM
A wrapper around an `LM` instance that utilizes a SQLite database backend to store and retrieve model outputs, avoiding redundant computations for identical requests.
*   **Code Pointer:** `[lm_eval/api/model.py:37-37]()`.

### CacheHook
An object passed to an `LM` instance to intercept model requests and responses, writing them to the persistent cache store during the evaluation loop.
*   **Code Pointer:** `[lm_eval/api/model.py:37-37]()`.

### Collator
A utility helper used by model backends to group requests by context length or format for efficient batched execution.
*   **Code Pointer:** `[lm_eval/models/utils.py:34-34]()`.

### loglikelihood_rolling
An `LM` method that computes the full log-likelihood of a string using sliding context windows without truncation, optimized for perplexity calculations across document boundaries.
*   **Code Pointer:** `[lm_eval/api/model.py:58-96]()`.

### generate_until
An `LM` method that executes greedy or sampled free-form text generation until one of several specified stop sequences is encountered.
*   **Code Pointer:** `[lm_eval/api/model.py:100-111]()`.

Sources: [lm_eval/api/model.py:25-150](), [lm_eval/models/utils.py:30-45]()

---

## Evaluation Pipeline Logic

### FilterEnsemble
A collection of `Filter` objects applied sequentially or in parallel to model outputs before metric calculation (e.g., regex extraction or taking the first generated word).
*   **Code Pointer:** `[lm_eval/api/task.py:44-44]()`.

### ResultAcc / EvalAcc
Internal data structures used to store and aggregate sample results across distributed execution ranks.
*   **Code Pointer:** `[lm_eval/evaluator_utils.py:19-20]()`.

### bootstrap_stderr
A statistical bootstrapping method used to estimate the standard error of a metric by repeatedly resampling evaluation outcomes, providing confidence bounds on final scores.
*   **Code Pointer:** `[lm_eval/evaluator.py:69-70]()`.

### acc_norm
A normalization metric variant that computes accuracy where log-likelihood scores are divided by the token length of the target continuation.
*   **Code Pointer:** `[lm_eval/api/metrics.py:186-194]()`.

Sources: [lm_eval/api/task.py:44-44](), [lm_eval/evaluator_utils.py:18-25](), [lm_eval/evaluator.py:68-75](), [lm_eval/api/metrics.py:186-194]()

---

## System Architecture Diagrams

### Title: Task Configuration Data Flow
```mermaid
graph TD
    YAML["YamlConfigFile"] -->|Parsed by| TC["TaskConfig"]
    TC -->|Instantiates| CT["ConfigurableTask"]
    
    subgraph "NaturalLanguageSpace"
        Doc["RawDatasetDocument"]
    end

    subgraph "CodeEntitySpace"
        CT -->|doc_to_text| Prompt["InputPrompt"]
        CT -->|doc_to_target| Target["GoldLabel"]
        Prompt -->|construct_requests| Inst["Instance"]
    end

    Doc --> YAML
```
Sources: [lm_eval/api/task.py:64-118](), [lm_eval/api/instance.py:10-38]()

### Title: Model Execution and Caching Flow
```mermaid
graph LR
    subgraph "RequestHandling"
        Req["Instance"] --> LM["TemplateLM"]
        LM --> CH["CacheHook"]
    end

    subgraph "ExecutionLayer"
        CH -->|Query| DB[("SqliteCache")]
        DB -->|Miss| Backend["HFLM_or_VLLM"]
        Backend -->|Result| DB
        DB -->|Hit| CH
    end

    CH -->|FinalOutput| FE["FilterEnsemble"]
```
Sources: [lm_eval/api/model.py:25-150](), [lm_eval/api/instance.py:10-38]()

---

## Specialized Abbreviations & Reference Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **HFLM** | Hugging Face Language Model wrapper using `transformers`. | `[lm_eval/models/huggingface.py:62-67]()` |
| **VLLM** | High-throughput serving backend using the `vllm` library. | `[lm_eval/models/vllm_causallms.py:58-60]()` |
| **acc_norm** | Accuracy normalized by target length. | `[lm_eval/api/metrics.py:186-194]()` |
| **fewshot_as_multiturn** | Flag to format few-shot examples as separate chat turns. | `[lm_eval/evaluator.py:76-76]()` |
| **apply_chat_template** | Wraps prompts in model-specific chat templates. | `[lm_eval/api/model.py:113-129]()` |
| **Collator** | Utility to group requests for batching. | `[lm_eval/models/utils.py:34-34]()` |
| **TaskManager** | Central loader and registry for tasks. | `[lm_eval/tasks/manager.py:1-30]()` |
| **GroupConfig** | Configuration schema for task groups. | `[lm_eval/api/group.py:1-40]()` |

Sources: [lm_eval/evaluator.py:55-87](), [lm_eval/api/task.py:51-56](), [lm_eval/models/huggingface.py:62-67](), [lm_eval/api/metrics.py:186-194]()