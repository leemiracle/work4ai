<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 16 Python API Reference · fetched 2026-11-28 -->

# Python API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



This page provides an overview of EvalScope's Python API for programmatic evaluation. The API is designed for technical users who want to integrate evaluation into automated pipelines, CI/CD workflows, or custom evaluation scripts.

The API consists of three main components:
- **`run_task()`**: The primary entry point for executing evaluation tasks.
- **`TaskConfig`**: A robust configuration object for specifying evaluation parameters.
- **`DataAdapter`**: An abstract interface for implementing custom benchmark logic.

For detailed documentation:
- **[run_task Function](#16.1)** — Complete reference for the main evaluation function.
- **[TaskConfig Class](#16.2)** — All configuration fields, methods, and validation logic.
- **[DataAdapter Class](#16.3)** — Interface documentation for custom benchmark implementation.

## Quick Start

The simplest way to run an evaluation programmatically is to use the `run_task()` function with a configuration dictionary or a `TaskConfig` object.

```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

# Using a dictionary
results = run_task({
    'model': 'Qwen/Qwen2.5-0.5B-Instruct',
    'datasets': ['gsm8k', 'arc'],
    'limit': 5
})

# Using TaskConfig for better type safety
task_cfg = TaskConfig(
    model='Qwen/Qwen2.5-0.5B-Instruct',
    datasets=['gsm8k'],
    limit=5,
    generation_config={'max_tokens': 512, 'temperature': 0.7}
)
results = run_task(task_cfg)
```

Sources: [evalscope/run.py:19-26](), [evalscope/config.py:114-151]()

## API Architecture

The Python API bridges the gap between high-level user configuration and low-level execution entities like model loaders and benchmark adapters.

### System Entity Mapping
This diagram maps system concepts to the specific code entities that implement them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Run evaluation on GSM8K'"]
        ConfigIntent["'Set generation parameters'"]
        SandboxIntent["'Enable code execution'"]
    end

    subgraph "Code Entity Space"
        RunTask["run_task()<br/>evalscope/run.py"]
        TConfig["TaskConfig<br/>evalscope/config.py"]
        SConfig["SandboxTaskConfig<br/>evalscope/config.py"]
        LModel["LazyModel<br/>evalscope/api/model/lazy_model.py"]
        DEval["DefaultEvaluator<br/>evalscope/evaluator/evaluator.py"]
        DAdapter["DataAdapter<br/>evalscope/api/benchmark.py"]
    end

    UserIntent --> RunTask
    ConfigIntent --> TConfig
    SandboxIntent --> SConfig
    RunTask --> TConfig
    TConfig --> SConfig
    RunTask --> DEval
    DEval --> LModel
    DEval --> DAdapter
```

Sources: [evalscope/run.py:19-45](), [evalscope/run.py:129-153](), [evalscope/evaluator/evaluator.py:89-118](), [evalscope/config.py:81-112]()

### Programmatic Execution Flow
The internal orchestration of a `run_task` call involves several stages of initialization and routing.

```mermaid
sequenceDiagram
    participant U as User Code
    participant R as run_task (evalscope/run.py)
    participant C as TaskConfig (evalscope/config.py)
    participant E as DefaultEvaluator (evalscope/evaluator/evaluator.py)
    participant M as LazyModel (evalscope/api/model/lazy_model.py)
    participant P as ProgressTracker (evalscope/utils/tqdm_utils/progress_tracker.py)

    U->>R: call run_task(cfg)
    R->>C: parse_task_config(cfg)
    C-->>R: TaskConfig instance
    R->>R: setup_work_directory()
    R->>P: make_tracker(enabled, work_dir, ...)
    R->>M: instantiate LazyModel(task_config)
    R->>E: create_evaluator(benchmark, model)
    R->>E: evaluator.eval()
    E->>M: model.predict()
    E-->>R: res_dict
    R->>U: return results
```

Sources: [evalscope/run.py:19-45](), [evalscope/run.py:129-181](), [evalscope/evaluator/evaluator.py:147-158](), [evalscope/utils/tqdm_utils/progress_tracker.py:139-157]()

## Core API Components

### 1. Task Execution (`run_task`)
The `run_task` function is the primary API. It handles configuration parsing, environment setup (logging, seeding via `seed_everything` [evalscope/run.py:31-32]()), and dispatches the task to the appropriate backend (Native, OpenCompass, VLMEvalKit, or RAGEval).

For details, see **[run_task Function](#16.1)**.

Sources: [evalscope/run.py:19-45](), [evalscope/run.py:92-108]()

### 2. Configuration (`TaskConfig`)
`TaskConfig` is a centralized dataclass (extending `BaseArgument`) that validates and stores all evaluation parameters. It includes nested configurations like `SandboxTaskConfig` for code execution [evalscope/config.py:81-112](). It supports loading from JSON, YAML, or dictionary formats via `parse_task_config`.

For details, see **[TaskConfig Class](#16.2)**.

Sources: [evalscope/config.py:114-190](), [evalscope/run.py:25-25]()

### 3. Evaluator System
When using the `NATIVE` backend, `run_task` utilizes the `DefaultEvaluator`. It employs `LazyModel` to defer heavy model loading until the first inference request [evalscope/run.py:141-141]() and uses a progress tracker to provide real-time updates via `make_tracker` [evalscope/run.py:163-168]().

| Component | Code Reference | Role |
| :--- | :--- | :--- |
| **LazyModel** | `evalscope/api/model/lazy_model.py` | Defer model loading; manages model lifecycle. |
| **DefaultEvaluator** | `evalscope/evaluator/evaluator.py` | Orchestrates data loading, inference, and scoring. |
| **ProgressTracker** | `evalscope/utils/tqdm_utils/progress_tracker.py` | Writes progress to `progress.json`. |
| **SandboxService** | `evalscope/api/sandbox/service.py` | Manages container lifecycles for code benchmarks. |

Sources: [evalscope/evaluator/evaluator.py:89-105](), [evalscope/utils/tqdm_utils/progress_tracker.py:14-41](), [evalscope/api/sandbox/service.py:32-39]()

### 4. Backend Routing
EvalScope acts as a meta-framework that can route tasks to different specialized backends based on the `eval_backend` field in `TaskConfig`.

| Backend | Manager Class | Purpose |
| :--- | :--- | :--- |
| **Native** | `DefaultEvaluator` | Default LLM/VLM/Agent evaluation. |
| **OpenCompass** | `OpenCompassBackendManager` | Text-only evaluation via OpenCompass. |
| **VLMEvalKit** | `VLMEvalKitBackendManager` | Multimodal evaluation via VLMEvalKit. |
| **RAGEval** | `RAGEvalBackendManager` | Embedding and Reranker evaluation (MTEB). |

Sources: [evalscope/run.py:111-126](), [evalscope/run.py:36-41]()

## Common Usage Patterns

### API Model Evaluation
Programmatically evaluate an OpenAI-compatible API endpoint:

```python
from evalscope.run import run_task
from evalscope.constants import EvalType

task_cfg = {
    'model': 'qwen-plus',
    'api_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
    'api_key': 'YOUR_API_KEY',
    'eval_type': EvalType.OPENAI_API,
    'datasets': ['gsm8k'],
    'limit': 10
}
run_task(task_cfg)
```

Sources: [evalscope/constants.py:82-82](), [evalscope/config.py:153-157]()

### Multi-Task Evaluation
The `run_task` function can accept a list of configurations to execute multiple evaluations sequentially.

```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

configs = [
    TaskConfig(model='model_a', datasets=['mmlu']),
    TaskConfig(model='model_b', datasets=['mmlu'])
]
results = run_task(configs)
```

Sources: [evalscope/run.py:22-23]()

### Resuming from Cache
The API supports resuming interrupted tasks by pointing to the previous work directory using the `use_cache` parameter.

```python
run_task({
    'model': 'Qwen/Qwen2.5-0.5B-Instruct',
    'datasets': ['gsm8k'],
    'use_cache': 'outputs/20240520_100000'
})
```

Sources: [evalscope/run.py:68-70](), [evalscope/config.py:177-179]()

---

